"""
简化的消息API视图
"""
from rest_framework.decorators import api_view
from rest_framework.response import Response
from smartshare_backend.db_manager import get_db_manager
import json
import logging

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
            if hasattr(value, 'isoformat'):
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
        
        db = get_db_manager()
        sql = """
        INSERT INTO messages (sender_uid, receiver_uid, content, message_type, is_read, created_at)
        VALUES (%s, %s, %s, %s, 0, NOW())
        """
        
        mid = db.execute_insert(sql, [sender_uid, receiver_uid, content, message_type])
        
        if mid > 0:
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
            'message': f'服务器内部错误: {str(e)}'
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
        
        db = get_db_manager()
        sql = """
        SELECT m.*, 
               u1.username as sender_username,
               u2.username as receiver_username
        FROM messages m
        LEFT JOIN users u1 ON m.sender_uid = u1.uid
        LEFT JOIN users u2 ON m.receiver_uid = u2.uid
        WHERE (m.sender_uid = %s AND m.receiver_uid = %s) 
           OR (m.sender_uid = %s AND m.receiver_uid = %s)
        ORDER BY m.created_at ASC
        LIMIT %s OFFSET %s
        """
        
        messages = db.execute_query(sql, [user1_uid, user2_uid, user2_uid, user1_uid, limit, offset])
        serialized_messages = serialize_message_data(messages or [])
        
        return Response({
            'status': 'success',
            'data': serialized_messages  # 直接返回消息数组
        })
        
    except Exception as e:
        logger.error(f"获取对话历史API错误: {e}")
        return Response({
            'status': 'error',
            'message': f'服务器内部错误: {str(e)}'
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
        
        db = get_db_manager()
        sql = """
        SELECT COUNT(*) as unread_count
        FROM messages
        WHERE receiver_uid = %s AND is_read = 0
        """
        
        result = db.execute_query(sql, [user_uid])
        unread_count = result[0]['unread_count'] if result else 0
        
        return Response({
            'status': 'success',
            'data': {
                'unread_count': unread_count
            }
        })
        
    except Exception as e:
        logger.error(f"获取未读消息数量API错误: {e}")
        return Response({
            'status': 'error',
            'message': f'服务器内部错误: {str(e)}'
        }, status=500)

@api_view(['POST'])
def mark_as_read(request):
    """标记消息为已读API"""
    try:
        data = json.loads(request.body)
        mid = data.get('mid')
        
        if not mid:
            return Response({
                'status': 'error',
                'message': '缺少消息ID参数'
            }, status=400)
        
        db = get_db_manager()
        sql = """
        UPDATE messages 
        SET is_read = 1, read_at = NOW()
        WHERE mid = %s
        """
        
        result = db.execute_update(sql, [mid])
        
        if result > 0:
            return Response({
                'status': 'success',
                'message': '消息已标记为已读'
            })
        else:
            return Response({
                'status': 'error',
                'message': '消息不存在'
            }, status=404)
            
    except Exception as e:
        logger.error(f"标记消息已读API错误: {e}")
        return Response({
            'status': 'error',
            'message': f'服务器内部错误: {str(e)}'
        }, status=500)

@api_view(['GET'])
def get_conversation_list(request):
    """获取用户对话列表API"""
    try:
        user_uid = request.GET.get('user_uid')
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))
        
        if not user_uid:
            return Response({
                'status': 'error',
                'message': '缺少用户ID参数'
            }, status=400)
        
        # 使用数据库函数获取对话列表
        from user_messages.db import get_conversation_list
        conversations = get_conversation_list(int(user_uid), limit, offset)
        
        # 序列化数据
        serialized_conversations = serialize_message_data(conversations or [])
        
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
            'message': f'服务器内部错误: {str(e)}'
        }, status=500)

@api_view(['POST'])
def mark_as_read(request):
    """标记消息为已读API"""
    try:
        data = request.data
        receiver_uid = data.get('receiver_uid')
        sender_uid = data.get('sender_uid')
        
        if not all([receiver_uid, sender_uid]):
            return Response({
                'status': 'error',
                'message': '缺少必要参数'
            }, status=400)
        
        # 导入数据库函数
        from user_messages.db import mark_conversation_as_read
        
        # 标记对话为已读
        success = mark_conversation_as_read(int(receiver_uid), int(sender_uid))
        
        if success:
            return Response({
                'status': 'success',
                'message': '标记为已读成功'
            })
        else:
            return Response({
                'status': 'error',
                'message': '标记为已读失败'
            }, status=400)
            
    except Exception as e:
        logger.error(f"标记已读API错误: {e}")
        return Response({
            'status': 'error',
            'message': f'服务器内部错误: {str(e)}'
        }, status=500)