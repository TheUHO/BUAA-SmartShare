"""
Upload URLs
"""

from django.urls import path
from . import views

app_name = 'upload'

urlpatterns = [
    path('health/', views.health_check, name='health'),
    path('image/', views.upload_image, name='upload_image'),
]