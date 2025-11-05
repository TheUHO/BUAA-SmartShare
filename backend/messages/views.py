from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from rest_framework.response import Response
import json
import logging

from . import db as message_db

logger = logging.getLogger(__name__)

def serialize_datetime(obj):
    """序列化日期时间对象"""
    if hasattr(obj, 'isoformat'):
        return obj.isoformat()
    return str(obj)

def serialize_message_data(data):
    """序列化消息数据"""
    if isinstance(data, list):
        return [serialize_message_data(item) for item in data]
    elif isinstance(data, dict):
        result = {}
        for key, value in data.items():
            if hasattr(value, 'isoformat'):  # datetime objects
                result[key] = serialize_datetime(value)
            else:
                result[key] = value
        return result
    return data

@api_view(['POST'])
def send_message(request):
    """发送消息API"""
    try:
        data = json.loads(request.body)
        sender_uid = data.get('sender_uid')
        receiver_uid = data.get('receiver_uid')
        content = data.get('content')
        message_type = data.get('message_type', 'text')
        
        if not all([sender_uid, receiver_uid, content]):
            return Response({
                'status': 'error',
                'message': '缺少必要参数'
            }, status=400)
        
        mid = message_db.create_message(sender_uid, receiver_uid, content, message_type)
        
        if mid:
            return Response({
                'status': 'success',
                'data': {'mid': mid},
                'message': '消息发送成功'
            })
        else:
            return Response({
                'status': 'error',
                'message': '消息发送失败'
            }, status=500)
            
    except Exception as e:
        logger.error(f"发送消息API错误: {e}")
        return Response({
            'status': 'error',
            'message': '服务器内部错误'
        }, status=500)

@api_view(['GET'])
def get_conversation(request):
    """获取对话历史API"""
    try:
        user1_uid = request.GET.get('user1_uid')
        user2_uid = request.GET.get('user2_uid')
        limit = int(request.GET.get('limit', 50))
        offset = int(request.GET.get('offset', 0))
        
        if not all([user1_uid, user2_uid]):
            return Response({
                'status': 'error',
                'message': '缺少必要参数'
            }, status=400)
        
        messages = message_db.get_conversation(int(user1_uid), int(user2_uid), limit, offset)
        serialized_messages = serialize_message_data(messages)
        
        return Response({
            'status': 'success',
            'data': {
                'messages': serialized_messages,
                'count': len(serialized_messages)
            }
        })
        
    except Exception as e:
        logger.error(f"获取对话历史API错误: {e}")
        return Response({
            'status': 'error',
            'message': '服务器内部错误'
        }, status=500)

@api_view(['GET'])
def get_conversations(request):
    """获取用户对话列表API"""
    try:
        user_uid = request.GET.get('user_uid')
        limit = int(request.GET.get('limit', 20))
        
        if not user_uid:
            return Response({
                'status': 'error',
                'message': '缺少用户ID参数'
            }, status=400)
        
        conversations = message_db.get_user_conversations(int(user_uid), limit)
        serialized_conversations = serialize_message_data(conversations)
        
        return Response({
            'status': 'success',
            'data': {
                'conversations': serialized_conversations,
                'count': len(serialized_conversations)
            }
        })
        
    except Exception as e:
        logger.error(f"获取对话列表API错误: {e}")
        return Response({
            'status': 'error',
            'message': '服务器内部错误'
        }, status=500)

@api_view(['POST'])
def mark_as_read(request):
    """标记消息已读API"""
    try:
        data = json.loads(request.body)
        sender_uid = data.get('sender_uid')
        receiver_uid = data.get('receiver_uid')
        
        if not all([sender_uid, receiver_uid]):
            return Response({
                'status': 'error',
                'message': '缺少必要参数'
            }, status=400)
        
        success = message_db.mark_messages_as_read(int(sender_uid), int(receiver_uid))
        
        if success:
            return Response({
                'status': 'success',
                'message': '消息已标记为已读'
            })
        else:
            return Response({
                'status': 'error',
                'message': '标记失败'
            }, status=500)
            
    except Exception as e:
        logger.error(f"标记消息已读API错误: {e}")
        return Response({
            'status': 'error',
            'message': '服务器内部错误'
        }, status=500)

@api_view(['GET'])
def get_unread_count(request):
    """获取未读消息数量API"""
    try:
        user_uid = request.GET.get('user_uid')
        
        if not user_uid:
            return Response({
                'status': 'error',
                'message': '缺少用户ID参数'
            }, status=400)
        
        count = message_db.get_unread_count(int(user_uid))
        
        return Response({
            'status': 'success',
            'data': {'unread_count': count}
        })
        
    except Exception as e:
        logger.error(f"获取未读消息数量API错误: {e}")
        return Response({
            'status': 'error',
            'message': '服务器内部错误'
        }, status=500)

@api_view(['POST'])
def send_item_inquiry(request):
    """发送物品咨询API"""
    try:
        data = json.loads(request.body)
        sender_uid = data.get('sender_uid')
        item_id = data.get('item_id')
        item_owner_uid = data.get('item_owner_uid')
        message_content = data.get('message', '我对这个物品感兴趣，请问还可以租借吗？')
        
        if not all([sender_uid, item_id, item_owner_uid]):
            return Response({
                'status': 'error',
                'message': '缺少必要参数'
            }, status=400)
        
        mid = message_db.send_item_inquiry(
            int(sender_uid), 
            int(item_owner_uid), 
            int(item_id), 
            message_content
        )
        
        if mid:
            return Response({
                'status': 'success',
                'data': {'mid': mid},
                'message': '咨询消息发送成功'
            })
        else:
            return Response({
                'status': 'error',
                'message': '消息发送失败'
            }, status=500)
            
    except Exception as e:
        logger.error(f"发送物品咨询API错误: {e}")
        return Response({
            'status': 'error',
            'message': '服务器内部错误'
        }, status=500)