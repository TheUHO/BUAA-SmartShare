from django.urls import path
from . import views

urlpatterns = [
    path('', views.list_users, name='list_users'),
    path('health/', views.health, name='users_health'),
    path('create/', views.create_user_view, name='create_user'),
    path('<int:uid>/', views.retrieve_user, name='retrieve_user'),
    path('<int:uid>/update/', views.update_user_view, name='update_user'),
    path('<int:uid>/privacy/', views.update_privacy_view, name='update_privacy'),
    path('<int:uid>/change-password/', views.change_password_view, name='change_password'),
    path('<int:uid>/delete/', views.delete_user_view, name='delete_user'),
]
