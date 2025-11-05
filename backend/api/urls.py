from django.urls import path
from . import views
from . import message_views

urlpatterns = [
    path('status/', views.api_status, name='api_status'),
    path('items/', views.test_items, name='test_items'),
    path('login/', views.test_login, name='test_login'),
    path('user/info/', views.test_user_info, name='test_user_info'),
    path('categories/', views.test_categories, name='test_categories'),
    
    # 消息相关API
    path('messages/send/', message_views.send_message, name='send_message'),
    path('messages/conversation/', message_views.get_conversation, name='get_conversation'),
    path('messages/conversations/', message_views.get_conversation_list, name='get_conversation_list'),
    path('messages/unread-count/', message_views.get_unread_count, name='get_unread_count'),
    path('messages/mark-read/', message_views.mark_as_read, name='mark_as_read'),
]