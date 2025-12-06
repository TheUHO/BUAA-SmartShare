from django.urls import path
from . import views

urlpatterns = [
    path('send/', views.send_message, name='send_message'),
    path('conversation/', views.get_conversation, name='get_conversation'),
    path('conversations/', views.get_conversations, name='get_conversations'),
    path('mark-read/', views.mark_as_read, name='mark_as_read'),
    path('mark-all-read/', views.mark_all_read, name='mark_all_read'),
    path('unread-count/', views.get_unread_count, name='get_unread_count'),
    path('inquiry/', views.send_item_inquiry, name='send_item_inquiry'),
    path('recent/', views.get_recent_messages, name='get_recent_messages'),
]