"""
仲裁功能的URL配置
"""

from django.urls import path
from . import views

app_name = 'arbitrations'

urlpatterns = [
    # 健康检查
    path('health/', views.health_check, name='health_check'),

    # 仲裁列表和创建
    path('', views.list_arbitrations_view, name='list_arbitrations'),
    path('create/', views.create_arbitration_view, name='create_arbitration'),

    # 特定仲裁操作
    path('<int:aid>/', views.get_arbitration_view, name='get_arbitration'),
    path('<int:aid>/resolve/', views.resolve_arbitration_view, name='resolve_arbitration'),
    path('<int:aid>/assign/', views.assign_arbitration_view, name='assign_arbitration'),
]