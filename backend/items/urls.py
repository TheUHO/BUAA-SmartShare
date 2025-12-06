"""
Items 应用的URL配置
"""

from django.urls import path
from . import views

urlpatterns = [
    # 健康检查
    path('health/', views.health_check, name='items_health'),

    # 物品列表和创建
    path('', views.list_items, name='list_items'),
    path('create/', views.create_item, name='create_item'),

    # 特定物品操作
    path('<int:iid>/', views.get_item, name='get_item'),
    path('<int:iid>/update/', views.update_item, name='update_item'),
    path('<int:iid>/delete/', views.delete_item, name='delete_item'),
    path('<int:iid>/rating/', views.update_item_rating, name='update_item_rating'),

    # 分类和所有者相关
    path('category/<int:cid>/', views.get_items_by_category, name='get_items_by_category'),
    path('owner/<int:owner_uid>/', views.get_items_by_owner, name='get_items_by_owner'),

    # 收藏功能
    path('favorites/', views.get_favorites, name='get_favorites'),
    path('favorites/<int:iid>/add/', views.add_favorite, name='add_favorite'),
    path('favorites/<int:iid>/remove/', views.remove_favorite, name='remove_favorite'),
    path('favorites/<int:iid>/check/', views.check_favorite, name='check_favorite'),
]