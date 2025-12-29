# consumers.py - Updated with better error handling
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth import get_user_model
from channels.db import database_sync_to_async
from .models import ChatMessage
from channels.exceptions import DenyConnection

User = get_user_model()

class ChatConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        print("CONNECT HIT")
        
        # Get user from scope
        self.user = self.scope["user"]
        print("USER:", self.user, self.user.is_authenticated if self.user else "Anonymous")

        if not self.user.is_authenticated:
            print("CLOSING: ANONYMOUS USER")
            await self.close(code=4001)
            return

        try:
            self.other_user_id = self.scope['url_route']['kwargs']['user_id']
            
            # Validate other user exists
            other_user = await self.get_user(self.other_user_id)
            if not other_user:
                await self.close(code=4004)
                return
            
            # Check if users can chat based on your business logic
            if not await self.can_chat_with(self.user, other_user):
                await self.close(code=4003)
                return

            # Create room name
            user_ids = sorted([str(self.user.id), str(self.other_user_id)])
            self.room_name = f"chat_{user_ids[0]}_{user_ids[1]}"

            # Join room group
            await self.channel_layer.group_add(self.room_name, self.channel_name)
            print(f"GROUP ADDED: {self.room_name}")

            await self.accept()
            print("SOCKET ACCEPTED")
            
        except Exception as e:
            print(f"Connection error: {e}")
            await self.close(code=4002)

    async def disconnect(self, close_code):
        print(f"DISCONNECT HIT - Code: {close_code}")
        if hasattr(self, 'room_name'):
            await self.channel_layer.group_discard(self.room_name, self.channel_name)

    async def receive(self, text_data):
        print("RECEIVE CALLED")
        try:
            data = json.loads(text_data)
            message = data.get('message', '').strip()
            
            if not message:
                return

            print(f"SENDING: {message}")
            
            receiver = await self.get_user(self.other_user_id)
            if not receiver:
                return

            # Save message to database
            saved_message = await self.save_message(self.user, receiver, message)
            
            # Send to room group
            await self.channel_layer.group_send(
                self.room_name,
                {
                    'type': 'chat_message',
                    'message': message,
                    'sender_id': self.user.id,
                    'sender_email': self.user.email,
                    'timestamp': saved_message.timestamp.isoformat() if saved_message else None,
                }
            )
            
        except json.JSONDecodeError:
            print("Invalid JSON received")
        except Exception as e:
            print(f"Error in receive: {e}")

    async def chat_message(self, event):
        """Receive message from room group"""
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'sender': event['sender_email'],
            'sender_id': event['sender_id'],
            'timestamp': event.get('timestamp'),
        }))

    @database_sync_to_async
    def get_user(self, user_id):
        try:
            return User.objects.get(id=user_id)
        except User.DoesNotExist:
            return None

    @database_sync_to_async
    def save_message(self, sender, receiver, message):
        return ChatMessage.objects.create(
            sender=sender, 
            receiver=receiver, 
            message=message
        )

    @database_sync_to_async
    def can_chat_with(self, user1, user2):
        """Add your business logic here for who can chat with whom"""
        # Example: Trainer can chat with their members and vice versa
        if user1.role == 'trainer' and user2.role == 'member':
            return user2.assigned_trainer == user1
        elif user1.role == 'member' and user2.role == 'trainer':
            return user1.assigned_trainer == user2
        elif user1.role == 'admin' or user2.role == 'admin':
            return True  # Admin can chat with anyone
        # Add other rules as needed
        return False