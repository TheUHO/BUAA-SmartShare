"""
Credits 应用的URL配置
"""

from django.urls import path
from . import views

urlpatterns = [
    # 健康检查
    path('health/', views.health_check, name='credits_health'),

    # 信用记录列表和创建
    path('', views.list_credit_logs, name='list_credit_logs'),
    path('create/', views.create_credit_log, name='create_credit_log'),

    # 特定记录操作
    path('<int:log_id>/', views.get_credit_log, name='get_credit_log'),

    # 用户相关
    path('user/<int:uid>/', views.get_user_credit_logs, name='get_user_credit_logs'),
    path('user/<int:uid>/score/', views.get_user_credit_score, name='get_user_credit_score'),

    # 订单相关
    path('order/<int:oid>/', views.get_order_credit_logs, name='get_order_credit_logs'),

    # 信用操作
    path('penalty/', views.add_penalty, name='add_penalty'),
    path('reward/', views.add_reward, name='add_reward'),
    path('adjust/', views.admin_adjust_credit, name='admin_adjust_credit'),

    # 统计
    path('statistics/', views.get_credit_statistics, name='get_credit_statistics'),
    # 语义化交易流水（平台币）
    path('transactions/', views.list_transactions, name='list_transactions'),
    path('transactions/summary/', views.transactions_summary, name='transactions_summary'),
]