from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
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

@csrf_exempt
@require_http_methods(["POST"])
def send_message(request):
    """发送消息API"""
    try:
        data = json.loads(request.body)
        sender_uid = data.get('sender_uid')
        receiver_uid = data.get('receiver_uid')
        content = data.get('content')
        message_type = data.get('message_type', 'text')

        if not all([sender_uid, receiver_uid, content]):
            return JsonResponse({
                'status': 'error',
                'message': 'Missing required parameters'
            }, status=400)

        mid = message_db.create_message(sender_uid, receiver_uid, content, message_type)

        if mid:
            return JsonResponse({
                'status': 'success',
                'data': {'mid': mid},
                'message': 'Message sent successfully'
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': 'Failed to send message'
            }, status=500)

    except Exception as e:
        logger.error(f"Send message API error: {e}")
        return JsonResponse({
            'status': 'error',
            'message': 'Server error'
        }, status=500)

@require_http_methods(["GET"])
def get_conversation(request):
    """获取对话历史API"""
    try:
        user1_uid = request.GET.get('user1_uid')
        user2_uid = request.GET.get('user2_uid')
        limit = int(request.GET.get('limit', 50))
        offset = int(request.GET.get('offset', 0))

        if not all([user1_uid, user2_uid]):
            return JsonResponse({
                'status': 'error',
                'message': 'Missing required parameters'
            }, status=400)

        messages = message_db.get_conversation(int(user1_uid), int(user2_uid), limit, offset)
        total = message_db.count_conversation(int(user1_uid), int(user2_uid))
        serialized_messages = serialize_message_data(messages)

        return JsonResponse({
            'status': 'success',
            'data': {
                'messages': serialized_messages,
                'total': total
            }
        })

    except Exception as e:
        logger.error(f"Get conversation API error: {e}")
        return JsonResponse({
            'status': 'error',
            'message': 'Server error'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def send_system_notification(request):
    """发送系统通知API（仅管理员可使用）"""
    try:
        data = json.loads(request.body)
        title = data.get('title')
        content = data.get('content')
        type = data.get('type', 'system')
        priority = data.get('priority', 'normal')
        sender_uid = data.get('sender_uid')

        if not all([title, content]):
            return JsonResponse({
                'status': 'error',
                'message': '标题和内容不能为空'
            }, status=400)

        # 验证通知类型
        valid_types = ['system', 'activity', 'maintenance', 'security']
        if type not in valid_types:
            return JsonResponse({
                'status': 'error',
                'message': f'无效的通知类型，支持的类型: {", ".join(valid_types)}'
            }, status=400)

        # 验证优先级
        valid_priorities = ['low', 'normal', 'high']
        if priority not in valid_priorities:
            return JsonResponse({
                'status': 'error',
                'message': f'无效的优先级，支持的优先级: {", ".join(valid_priorities)}'
            }, status=400)

        # 发送系统通知
        recipient_count = message_db.send_system_notification(
            title, content, type, priority, sender_uid
        )

        if recipient_count > 0:
            return JsonResponse({
                'status': 'success',
                'data': {
                    'recipient_count': recipient_count,
                    'type': type,
                    'priority': priority
                },
                'message': f'系统通知已成功发送给 {recipient_count} 位用户'
            })
        else:
            return JsonResponse({
                'status': 'warning',
                'message': '没有找到接收通知的用户'
            }, status=200)

    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        logger.error(f"Send system notification API error: {e}")
        return JsonResponse({
            'status': 'error',
            'message': 'Server error'
        }, status=500)


@require_http_methods(["GET"])
def get_system_notifications(request):
    """获取用户系统通知列表"""
    try:
        user_uid = request.GET.get('user_uid')
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))

        if not user_uid:
            return JsonResponse({
                'status': 'error',
                'message': '缺少用户ID'
            }, status=400)

        notifications = message_db.get_system_notifications(int(user_uid), limit, offset)
        serialized_notifications = serialize_message_data(notifications)

        return JsonResponse({
            'status': 'success',
            'data': {
                'notifications': serialized_notifications,
                'count': len(serialized_notifications)
            }
        })

    except Exception as e:
        logger.error(f"Get system notifications API error: {e}")
        return JsonResponse({
            'status': 'error',
            'message': 'Server error'
        }, status=500)

@require_http_methods(["GET"])
def get_conversations(request):
    """获取用户对话列表API"""
    try:
        user_uid = request.GET.get('user_uid')
        limit = int(request.GET.get('limit', 20))

        if not user_uid:
            return JsonResponse({
                'status': 'error',
                'message': 'Missing user ID parameter'
            }, status=400)

        conversations = message_db.get_user_conversations(int(user_uid), limit)
        serialized_conversations = serialize_message_data(conversations)

        return JsonResponse({
            'status': 'success',
            'data': {
                'conversations': serialized_conversations,
                'count': len(serialized_conversations)
            }
        })

    except Exception as e:
        logger.error(f"Get conversations API error: {e}")
        return JsonResponse({
            'status': 'error',
            'message': 'Server error'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def mark_as_read(request):
    """标记消息已读API"""
    try:
        data = json.loads(request.body)
        sender_uid = data.get('sender_uid')
        receiver_uid = data.get('receiver_uid')

        if not all([sender_uid, receiver_uid]):
            return JsonResponse({
                'status': 'error',
                'message': 'Missing required parameters'
            }, status=400)

        affected = message_db.mark_messages_as_read(int(sender_uid), int(receiver_uid))

        # affected 为受影响的行数（整数），可能为 0（表示没有未读消息），也视为成功
        if affected is None:
            return JsonResponse({
                'status': 'error',
                'message': 'Failed to mark messages'
            }, status=500)

        return JsonResponse({
            'status': 'success',
            'updated': int(affected),
            'message': 'Messages marked as read'
        })

    except Exception as e:
        logger.error(f"Mark as read API error: {e}")
        return JsonResponse({
            'status': 'error',
            'message': 'Server error'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def mark_all_read(request):
    """将当前用户收到的所有未读消息标为已读（POST: { receiver_uid })"""
    try:
        data = json.loads(request.body)
        receiver_uid = data.get('receiver_uid') or data.get('uid')

        if not receiver_uid:
            return JsonResponse({'status': 'error', 'message': 'Missing receiver_uid'}, status=400)

        affected = message_db.mark_all_received_as_read(int(receiver_uid))

        if affected is None:
            return JsonResponse({'status': 'error', 'message': 'Failed to mark messages'}, status=500)

        # 返回 success 即使更新数为 0（没有未读消息），便于前端处理
        return JsonResponse({'status': 'success', 'updated': int(affected), 'message': 'All messages marked as read'})

    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)
    except Exception as e:
        logger.error(f"Mark all read API error: {e}")
        return JsonResponse({'status': 'error', 'message': 'Server error'}, status=500)

@require_http_methods(["GET"])
def get_unread_count(request):
    """获取未读消息数量API"""
    try:
        user_uid = request.GET.get('user_uid')

        if not user_uid:
            return JsonResponse({
                'status': 'error',
                'message': 'Missing user ID parameter'
            }, status=400)

        count = message_db.get_unread_count(int(user_uid))

        return JsonResponse({
            'status': 'success',
            'data': {'unread_count': count}
        })

    except Exception as e:
        logger.error(f"Get unread count API error: {e}")
        return JsonResponse({
            'status': 'error',
            'message': 'Server error'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def send_item_inquiry(request):
    """发送物品咨询API"""
    try:
        data = json.loads(request.body)
        sender_uid = data.get('sender_uid')
        item_id = data.get('item_id')
        item_owner_uid = data.get('item_owner_uid')
        message_content = data.get('message', 'I am interested in this item. Can I rent it?')

        if not all([sender_uid, item_id, item_owner_uid]):
            return JsonResponse({
                'status': 'error',
                'message': 'Missing required parameters'
            }, status=400)

        mid = message_db.send_item_inquiry(
            int(sender_uid),
            int(item_owner_uid),
            int(item_id),
            message_content
        )

        if mid:
            return JsonResponse({
                'status': 'success',
                'data': {'mid': mid},
                'message': 'Inquiry message sent successfully'
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': 'Failed to send message'
            }, status=500)

    except Exception as e:
        logger.error(f"Send item inquiry API error: {e}")
        return JsonResponse({
            'status': 'error',
            'message': 'Server error'
        }, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def get_recent_messages(request):
    """
    获取用户最近的消息列表（用于个人资料页面）
    """
    try:
        user_uid = request.GET.get('uid') or request.GET.get('user_uid')
        limit = int(request.GET.get('limit', 10))
        offset = int(request.GET.get('offset', 0))

        if not user_uid:
            return JsonResponse({
                'status': 'error',
                'message': 'Missing user ID'
            }, status=400)

        user_uid = int(user_uid)

        # 获取最近的消息（从消息表中获取与该用户相关的最近消息）
        messages = message_db.get_recent_messages(user_uid, limit, offset)
        total = message_db.count_recent_messages(user_uid)

        # 如果前端希望在查看最近消息时同时标记为已读，可以通过传入 mark_read=1
        mark_read_flag = request.GET.get('mark_read') or request.GET.get('mark_as_read')
        if mark_read_flag and str(mark_read_flag).lower() in ('1', 'true', 'yes'):
            try:
                message_db.mark_all_received_as_read(user_uid)
            except Exception:
                logger.exception('尝试将最近消息标记为已读时失败，但不会中断返回')

        return JsonResponse({
            'status': 'success',
            'data': serialize_message_data(messages),
            'total': total
        })

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': 'Invalid parameters'
        }, status=400)
    except Exception as e:
        logger.error(f"Get recent messages error: {e}")
        return JsonResponse({
            'status': 'error',
            'message': 'Server error'
        }, status=500)
