"""
User_Messages 应用的视图模块
"""

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from . import db


def health_check(request):
    """健康检查"""
    return JsonResponse({'status': 'ok', 'service': 'user_messages'})


@require_http_methods(["GET"])
def list_messages(request):
    """获取消息列表"""
    try:
        # 获取查询参数
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))
        
        # 构建过滤条件
        filters = {}
        
        if request.GET.get('sender_uid'):
            filters['sender_uid'] = int(request.GET.get('sender_uid'))
        
        if request.GET.get('receiver_uid'):
            filters['receiver_uid'] = int(request.GET.get('receiver_uid'))
        
        if request.GET.get('message_type'):
            filters['message_type'] = request.GET.get('message_type')
        
        if request.GET.get('is_read'):
            filters['is_read'] = request.GET.get('is_read').lower() == 'true'
        
        if request.GET.get('start_date'):
            filters['start_date'] = request.GET.get('start_date')
        
        if request.GET.get('end_date'):
            filters['end_date'] = request.GET.get('end_date')
        
        # 获取消息列表
        messages = db.list_messages(limit=limit, offset=offset, filters=filters)
        
        return JsonResponse({
            'status': 'success',
            'data': messages,
            'count': len(messages)
        })
        
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取消息列表失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_message(request, mid):
    """根据ID获取消息详情"""
    try:
        mid = int(mid)
        message = db.get_message_by_id(mid)
        
        if message:
            return JsonResponse({
                'status': 'success',
                'data': message
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '消息不存在'
            }, status=404)
            
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的消息ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取消息失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def create_message(request):
    """创建新消息"""
    try:
        data = json.loads(request.body)
        
        # 验证必需字段
        required_fields = ['sender_uid', 'receiver_uid', 'content']
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'status': 'error',
                    'message': f'缺少必需字段: {field}'
                }, status=400)
        
        # 验证消息类型
        message_type = data.get('message_type', 'text')
        valid_types = ['text', 'notification']
        if message_type not in valid_types:
            return JsonResponse({
                'status': 'error',
                'message': f'无效的消息类型，必须是: {", ".join(valid_types)}'
            }, status=400)
        
        # 创建消息
        message_id = db.create_message(
            sender_uid=data['sender_uid'],
            receiver_uid=data['receiver_uid'],
            content=data['content'],
            message_type=message_type
        )
        
        if message_id:
            # 获取创建的消息信息
            message = db.get_message_by_id(message_id)
            return JsonResponse({
                'status': 'success',
                'message': '消息发送成功',
                'data': message
            }, status=201)
        else:
            return JsonResponse({
                'status': 'error',
                'message': '发送消息失败'
            }, status=500)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'发送消息失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_message(request, mid):
    """删除消息"""
    try:
        mid = int(mid)
        
        # 检查消息是否存在
        if not db.get_message_by_id(mid):
            return JsonResponse({
                'status': 'error',
                'message': '消息不存在'
            }, status=404)
        
        # 删除消息
        success = db.delete_message(mid)
        
        if success:
            return JsonResponse({
                'status': 'success',
                'message': '消息删除成功'
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '删除消息失败'
            }, status=500)
            
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的消息ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'删除消息失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_user_messages(request, uid):
    """根据用户获取消息列表"""
    try:
        uid = int(uid)
        role = request.GET.get('role', 'all')  # 'sender', 'receiver', 'all'
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))
        
        messages = db.get_user_messages(uid, role=role, limit=limit, offset=offset)
        
        return JsonResponse({
            'status': 'success',
            'data': messages,
            'count': len(messages)
        })
        
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的用户ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取用户消息失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_conversation(request, uid1, uid2):
    """获取两个用户之间的对话"""
    try:
        uid1 = int(uid1)
        uid2 = int(uid2)
        limit = int(request.GET.get('limit', 50))
        offset = int(request.GET.get('offset', 0))
        
        conversation = db.get_conversation(uid1, uid2, limit=limit, offset=offset)
        
        return JsonResponse({
            'status': 'success',
            'data': conversation,
            'count': len(conversation)
        })
        
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的用户ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取对话失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_conversation_list(request, uid):
    """获取用户的对话列表"""
    try:
        uid = int(uid)
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))
        
        conversations = db.get_conversation_list(uid, limit=limit, offset=offset)
        
        return JsonResponse({
            'status': 'success',
            'data': conversations,
            'count': len(conversations)
        })
        
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的用户ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取对话列表失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def mark_message_read(request, mid):
    """标记消息为已读"""
    try:
        mid = int(mid)
        
        # 检查消息是否存在
        if not db.get_message_by_id(mid):
            return JsonResponse({
                'status': 'error',
                'message': '消息不存在'
            }, status=404)
        
        # 标记为已读
        success = db.mark_message_as_read(mid)
        
        if success:
            message = db.get_message_by_id(mid)
            return JsonResponse({
                'status': 'success',
                'message': '消息已标记为已读',
                'data': message
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '标记消息已读失败'
            }, status=500)
            
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的消息ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'标记消息已读失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def mark_conversation_read(request):
    """标记对话为已读"""
    try:
        data = json.loads(request.body)
        
        # 验证必需字段
        required_fields = ['receiver_uid', 'sender_uid']
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'status': 'error',
                    'message': f'缺少必需字段: {field}'
                }, status=400)
        
        # 标记对话为已读
        success = db.mark_conversation_as_read(
            receiver_uid=data['receiver_uid'],
            sender_uid=data['sender_uid']
        )
        
        if success:
            return JsonResponse({
                'status': 'success',
                'message': '对话已标记为已读'
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '标记对话已读失败'
            }, status=500)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'标记对话已读失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def bulk_mark_read(request):
    """批量标记消息为已读"""
    try:
        data = json.loads(request.body)
        
        # 验证必需字段
        required_fields = ['receiver_uid', 'message_ids']
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'status': 'error',
                    'message': f'缺少必需字段: {field}'
                }, status=400)
        
        # 批量标记为已读
        success = db.bulk_mark_as_read(
            receiver_uid=data['receiver_uid'],
            message_ids=data['message_ids']
        )
        
        if success:
            return JsonResponse({
                'status': 'success',
                'message': '消息已批量标记为已读'
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '批量标记消息已读失败'
            }, status=500)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'批量标记消息已读失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_unread_count(request, uid):
    """获取未读消息数量"""
    try:
        uid = int(uid)
        sender_uid = request.GET.get('sender_uid')
        if sender_uid:
            sender_uid = int(sender_uid)
        
        unread_count = db.get_unread_count(uid, sender_uid=sender_uid)
        
        return JsonResponse({
            'status': 'success',
            'data': {
                'uid': uid,
                'sender_uid': sender_uid,
                'unread_count': unread_count
            }
        })
        
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的用户ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取未读消息数量失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def send_notification(request):
    """发送系统通知"""
    try:
        data = json.loads(request.body)
        
        # 验证必需字段
        required_fields = ['receiver_uid', 'content']
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'status': 'error',
                    'message': f'缺少必需字段: {field}'
                }, status=400)
        
        # 发送系统通知
        message_id = db.send_system_notification(
            receiver_uid=data['receiver_uid'],
            content=data['content']
        )
        
        if message_id:
            message = db.get_message_by_id(message_id)
            return JsonResponse({
                'status': 'success',
                'message': '系统通知发送成功',
                'data': message
            }, status=201)
        else:
            return JsonResponse({
                'status': 'error',
                'message': '发送系统通知失败'
            }, status=500)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'发送系统通知失败: {str(e)}'
        }, status=500)
