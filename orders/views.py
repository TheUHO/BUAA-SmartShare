"""
Orders 应用的视图模块
"""

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from datetime import datetime
from . import db


def health_check(request):
    """健康检查"""
    return JsonResponse({'status': 'ok', 'service': 'orders'})


@require_http_methods(["GET"])
def list_orders(request):
    """获取订单列表"""
    try:
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))
        
        filters = {}
        if request.GET.get('renter_uid'):
            filters['renter_uid'] = int(request.GET.get('renter_uid'))
        if request.GET.get('owner_uid'):
            filters['owner_uid'] = int(request.GET.get('owner_uid'))
        if request.GET.get('iid'):
            filters['iid'] = int(request.GET.get('iid'))
        if request.GET.get('status'):
            filters['status'] = request.GET.get('status')
        
        orders = db.list_orders(limit=limit, offset=offset, filters=filters)
        
        return JsonResponse({
            'status': 'success',
            'data': orders,
            'count': len(orders)
        })
        
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取订单列表失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_order(request, oid):
    """根据ID获取订单详情"""
    try:
        oid = int(oid)
        order = db.get_order_by_id(oid)
        
        if order:
            return JsonResponse({
                'status': 'success',
                'data': order
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '订单不存在'
            }, status=404)
            
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的订单ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取订单失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def create_order(request):
    """创建新订单"""
    try:
        data = json.loads(request.body)
        
        required_fields = ['iid', 'renter_uid', 'owner_uid', 'start_time', 'end_time', 
                          'daily_rent', 'deposit', 'total_rent']
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'status': 'error',
                    'message': f'缺少必需字段: {field}'
                }, status=400)
        
        # 解析时间
        start_time = datetime.fromisoformat(data['start_time'].replace('Z', '+00:00'))
        end_time = datetime.fromisoformat(data['end_time'].replace('Z', '+00:00'))
        
        # 检查时间冲突
        if db.check_time_conflict(data['iid'], start_time, end_time):
            return JsonResponse({
                'status': 'error',
                'message': '该时间段已被预订'
            }, status=409)
        
        order_id = db.create_order(
            iid=data['iid'],
            renter_uid=data['renter_uid'],
            owner_uid=data['owner_uid'],
            start_time=start_time,
            end_time=end_time,
            daily_rent=data['daily_rent'],
            deposit=data['deposit'],
            total_rent=data['total_rent'],
            remark=data.get('remark')
        )
        
        if order_id:
            order = db.get_order_by_id(order_id)
            return JsonResponse({
                'status': 'success',
                'message': '订单创建成功',
                'data': order
            }, status=201)
        else:
            return JsonResponse({
                'status': 'error',
                'message': '创建订单失败'
            }, status=500)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'创建订单失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def update_order_status(request, oid):
    """更新订单状态"""
    try:
        oid = int(oid)
        data = json.loads(request.body)
        
        action = data.get('action')
        if not action:
            return JsonResponse({
                'status': 'error',
                'message': '缺少action字段'
            }, status=400)
        
        success = False
        if action == 'cancel':
            success = db.cancel_order(oid)
        elif action == 'confirm':
            success = db.confirm_order(oid)
        elif action == 'start':
            success = db.start_order(oid)
        elif action == 'complete':
            penalty = data.get('penalty_amount', 0.0)
            success = db.complete_order(oid, penalty_amount=penalty)
        else:
            return JsonResponse({
                'status': 'error',
                'message': '无效的action'
            }, status=400)
        
        if success:
            order = db.get_order_by_id(oid)
            return JsonResponse({
                'status': 'success',
                'message': f'订单{action}成功',
                'data': order
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': f'订单{action}失败'
            }, status=500)
            
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的订单ID'
        }, status=400)
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'更新订单状态失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_user_orders(request, uid):
    """获取用户的订单列表"""
    try:
        uid = int(uid)
        role = request.GET.get('role', 'renter')  # renter 或 owner
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))
        
        orders = db.get_orders_by_user(uid, role=role, limit=limit, offset=offset)
        
        return JsonResponse({
            'status': 'success',
            'data': orders,
            'count': len(orders)
        })
        
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的用户ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取用户订单失败: {str(e)}'
        }, status=500)
