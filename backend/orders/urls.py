"""
Orders 应用的URL配置
"""

from django.urls import path
from . import views

urlpatterns = [
    # 健康检查
    path('health/', views.health_check, name='orders_health'),

    # 订单列表和创建
    path('', views.list_orders, name='list_orders'),
    path('create/', views.create_order, name='create_order'),

    # 特定订单操作
    path('<int:oid>/', views.get_order, name='get_order'),
    path('<int:oid>/status/', views.update_order_status, name='update_order_status'),

    # 支付相关
    path('<int:oid>/pay/', views.pay_order, name='pay_order'),
    path('<int:oid>/payment-info/', views.get_order_payment_info, name='get_order_payment_info'),
    path('<int:oid>/refund/', views.refund_order, name='refund_order'),

    # 用户订单
    path('user/<int:uid>/', views.get_user_orders, name='get_user_orders'),
]