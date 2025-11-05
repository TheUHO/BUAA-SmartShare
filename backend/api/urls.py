from django.urls import path
from . import views

urlpatterns = [
    path('status/', views.api_status, name='api_status'),
    path('items/', views.test_items, name='test_items'),
    path('login/', views.test_login, name='test_login'),
    path('user/info/', views.test_user_info, name='test_user_info'),
    path('categories/', views.test_categories, name='test_categories'),
]