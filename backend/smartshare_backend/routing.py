"""
WebSocket routing configuration for Django Channels
"""
from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/messages/(?P<user_id>\d+)/$', consumers.MessageConsumer.as_asgi()),
]
