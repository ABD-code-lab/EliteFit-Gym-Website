# views.py - Updated
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from .models import ChatMessage

User = get_user_model()

@login_required
def chat_view(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    
    # Check if current user can chat with other user
    can_chat = False
    
    if request.user.role == 'admin' or other_user.role == 'admin':
        can_chat = True
    elif request.user.role == 'trainer' and other_user.role == 'member':
        can_chat = other_user.assigned_trainer == request.user
    elif request.user.role == 'member' and other_user.role == 'trainer':
        can_chat = request.user.assigned_trainer == other_user
    
    if not can_chat:
        return render(request, 'chat/access_denied.html', {
            'message': 'You are not allowed to chat with this user'
        })

    messages = ChatMessage.objects.filter(
        sender__in=[request.user, other_user],
        receiver__in=[request.user, other_user]
    ).order_by('timestamp')

    return render(request, 'chat/chat.html', {
        'other_user': other_user,
        'messages': messages,
        'current_user_id': request.user.id,
        'current_user_email': request.user.email,
    })

def MyMembersForChat (req):
    return render (req, 'chat/chat_page_for_trainer.html')