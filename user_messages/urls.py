"""
User_Messages 应用的 URL 配置
"""

from django.urls import path
from . import views

app_name = 'user_messages'

urlpatterns = [
    # 健康检查
    path('health/', views.health_check, name='health_check'),
    
    # 消息基础操作
    path('', views.list_messages, name='list_messages'),
    path('create/', views.create_message, name='create_message'),
    path('<int:mid>/', views.get_message, name='get_message'),
    path('<int:mid>/delete/', views.delete_message, name='delete_message'),
    
    # 用户消息相关
    path('user/<int:uid>/', views.get_user_messages, name='get_user_messages'),
    path('user/<int:uid>/unread-count/', views.get_unread_count, name='get_unread_count'),
    
    # 对话管理
    path('conversation/<int:uid1>/<int:uid2>/', views.get_conversation, name='get_conversation'),
    path('conversations/<int:uid>/', views.get_conversation_list, name='get_conversation_list'),
    
    # 已读状态管理
    path('<int:mid>/read/', views.mark_message_read, name='mark_message_read'),
    path('conversations/read/', views.mark_conversation_read, name='mark_conversation_read'),
    path('bulk-read/', views.bulk_mark_read, name='bulk_mark_read'),
    
    # 系统通知
    path('notifications/send/', views.send_notification, name='send_notification'),
]