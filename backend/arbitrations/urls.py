"""
Arbitrations 应用的 URL 配置
"""

from django.urls import path
from . import views

app_name = 'arbitrations'

urlpatterns = [
    # 健康检查
    path('health/', views.health_check, name='health_check'),
    
    # 仲裁基础操作
    path('', views.list_arbitrations, name='list_arbitrations'),
    path('create/', views.create_arbitration, name='create_arbitration'),
    path('<int:arbitration_id>/', views.get_arbitration, name='get_arbitration'),
    path('<int:arbitration_id>/delete/', views.delete_arbitration, name='delete_arbitration'),
    
    # 仲裁流程管理
    path('<int:arbitration_id>/assign/', views.assign_arbitrator, name='assign_arbitrator'),
    path('<int:arbitration_id>/finalize/', views.finalize_arbitration, name='finalize_arbitration'),
    path('<int:arbitration_id>/status/', views.update_arbitration_status, name='update_arbitration_status'),
    path('<int:arbitration_id>/cancel/', views.cancel_arbitration, name='cancel_arbitration'),
    
    # 关联查询
    path('order/<int:order_id>/', views.get_arbitrations_by_order, name='get_arbitrations_by_order'),
    path('user/<int:uid>/', views.get_user_arbitrations, name='get_user_arbitrations'),
    
    # 统计分析
    path('statistics/', views.get_arbitration_statistics, name='get_arbitration_statistics'),
    path('workload/', views.get_arbitrator_workload, name='get_arbitrator_workload'),
    path('recent/', views.get_recent_arbitrations, name='get_recent_arbitrations'),
]