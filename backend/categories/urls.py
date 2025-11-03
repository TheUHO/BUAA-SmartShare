"""
Categories 应用的URL配置
"""

from django.urls import path
from . import views

urlpatterns = [
    # 健康检查
    path('health/', views.health_check, name='categories_health'),
    
    # 分类列表和创建
    path('', views.list_categories, name='list_categories'),
    path('create/', views.create_category, name='create_category'),
    
    # 特定分类操作
    path('<int:cid>/', views.get_category, name='get_category'),
    path('<int:cid>/update/', views.update_category, name='update_category'),
    path('<int:cid>/delete/', views.delete_category, name='delete_category'),
    path('<int:cid>/path/', views.get_category_path, name='get_category_path'),
    path('<int:cid>/move/', views.move_category, name='move_category'),
    
    # 层级结构相关
    path('roots/', views.get_root_categories, name='get_root_categories'),
    path('<int:parent_id>/children/', views.get_child_categories, name='get_child_categories'),
    path('tree/', views.get_category_tree, name='get_category_tree'),
    
    # 批量操作
    path('reorder/', views.reorder_categories, name='reorder_categories'),
]