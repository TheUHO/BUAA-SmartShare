"""
Reviews 应用的URL配置
"""

from django.urls import path
from . import views

urlpatterns = [
    # 健康检查
    path('health/', views.health_check, name='reviews_health'),
    
    # 评论列表和创建
    path('', views.list_reviews, name='list_reviews'),
    path('create/', views.create_review, name='create_review'),
    
    # 特定评论操作
    path('<int:rid>/', views.get_review, name='get_review'),
    path('<int:rid>/update/', views.update_review, name='update_review'),
    path('<int:rid>/delete/', views.delete_review, name='delete_review'),
    
    # 订单评论
    path('order/<int:oid>/', views.get_review_by_order, name='get_review_by_order'),
    path('order/<int:oid>/check/', views.check_can_review, name='check_can_review'),
    
    # 用户相关
    path('user/<int:uid>/', views.get_user_reviews, name='get_user_reviews'),
    path('user/<int:uid>/statistics/', views.get_user_rating_statistics, name='get_user_rating_statistics'),
    
    # 物品相关
    path('item/<int:item_id>/', views.get_item_reviews, name='get_item_reviews'),
    path('item/<int:item_id>/statistics/', views.get_item_rating_statistics, name='get_item_rating_statistics'),
]