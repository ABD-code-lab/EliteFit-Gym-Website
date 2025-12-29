# urls.py in your chat app
from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('chat/<int:user_id>/', views.chat_view, name='chat'),
    path('my-members-for-chat/', views.MyMembersForChat, name='my-members-for-chat')
]