"""
Orders 应用的视图模块
"""

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from datetime import datetime
from . import db
from users import db as user_db
from smartshare_backend.db_manager import get_db_manager


def health_check(request):
    """健康检查"""
    return JsonResponse({'status': 'ok', 'service': 'orders'})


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


@csrf_exempt
@require_http_methods(["POST"])
def pay_order(request, oid):
    """支付订单（使用平台货币）"""
    try:
        oid = int(oid)
        data = json.loads(request.body)

        # 获取订单详情
        order = db.get_order_by_id(oid)
        if not order:
            return JsonResponse({
                'status': 'error',
                'message': '订单不存在'
            }, status=404)

        # 检查订单状态是否可以支付
        if order.get('status') not in ['pending', 'payment_required']:
            return JsonResponse({
                'status': 'error',
                'message': f'订单当前状态({order.get("status")})无法支付'
            }, status=400)

        renter_uid = order.get('renter_uid')
        
        # 修复：扣除押金+租金，而不是只扣除租金
        deposit = float(order.get('deposit', 0))
        total_rent = float(order.get('total_rent', 0))
        amount = deposit + total_rent  # 总扣款金额 = 押金 + 租金

        # 确保我们有 owner_uid（有时 order 中未包含，需要从 items 表查）
        owner_uid = order.get('owner_uid') or None
        if not owner_uid:
            try:
                mgr = get_db_manager()
                row = mgr.execute_query("SELECT owner_uid FROM items WHERE iid = %s", (order.get('iid'),), fetch_one=True)
                if row:
                    owner_uid = row.get('owner_uid')
            except Exception:
                owner_uid = None

        # 获取租户余额
        user = user_db.get_user_by_id(renter_uid)
        if not user:
            return JsonResponse({
                'status': 'error',
                'message': '用户不存在'
            }, status=404)

        user_coin = float(user.get('coin', 0))
        
        print(f"[DEBUG] 支付订单 {oid}")
        print(f"[DEBUG] 租户ID: {renter_uid}, 当前余额: {user_coin}")
        print(f"[DEBUG] 押金: {deposit}, 租金: {total_rent}, 总扣款: {amount}")

        # 检查余额是否足够
        if user_coin < amount:
            return JsonResponse({
                'status': 'error',
                'message': f'平台货币不足，需要{amount}（押金{deposit}+租金{total_rent}），当前余额{user_coin}',
                'current_coin': user_coin,
                'required': amount,
                'deposit': deposit,
                'rent': total_rent
            }, status=400)

        # 扣除租户的平台货币
        new_coin_renter = user_coin - amount
        print(f"[DEBUG] 扣款前余额: {user_coin}, 扣款后余额: {new_coin_renter}")
        
        update_result = user_db.update_user(renter_uid, {'coin': new_coin_renter})
        print(f"[DEBUG] 更新租户余额结果: {update_result}")
        
        # 验证更新是否成功
        updated_user = user_db.get_user_by_id(renter_uid)
        actual_coin = float(updated_user.get('coin', 0)) if updated_user else 0
        print(f"[DEBUG] 更新后实际余额: {actual_coin}")
        
        if abs(actual_coin - new_coin_renter) > 0.01:
            print(f"[ERROR] 余额更新失败！期望: {new_coin_renter}, 实际: {actual_coin}")
            return JsonResponse({
                'status': 'error',
                'message': f'余额更新失败，请联系管理员。期望余额: {new_coin_renter}, 实际余额: {actual_coin}'
            }, status=500)

        # 增加物主的平台货币（仅计租金部分，押金暂不计入）
        owner = user_db.get_user_by_id(owner_uid) if owner_uid else None
        owner_coin = float(owner.get('coin', 0)) if owner else 0
        daily_rent = float(order.get('daily_rent', 0))

        # 兼容 start_time/end_time 可能为字符串或 datetime
        try:
            st = order.get('start_time')
            et = order.get('end_time')
            if isinstance(st, str):
                st = datetime.fromisoformat(st.replace('Z', '+00:00'))
            if isinstance(et, str):
                et = datetime.fromisoformat(et.replace('Z', '+00:00'))
            rental_days = (et - st).days if (et and st) else 1
            if rental_days <= 0:
                rental_days = 1
        except Exception:
            rental_days = 1

        owner_receive = daily_rent * rental_days

        new_coin_owner = owner_coin + owner_receive
        if owner_uid:
            try:
                print(f"[DEBUG] 物主ID: {owner_uid}, 当前余额: {owner_coin}, 增加: {owner_receive}, 新余额: {new_coin_owner}")
                owner_update_result = user_db.update_user(owner_uid, {'coin': new_coin_owner})
                print(f"[DEBUG] 更新物主余额结果: {owner_update_result}")
            except Exception as e:
                # 不阻塞支付成功，但记录错误
                print(f"[ERROR] 更新物主余额失败: {e}")

        # 修复：支付后不自动确认订单，保持pending状态等待物主确认
        # 只需要更新支付时间，不改变订单状态
        try:
            mgr = get_db_manager()
            # 可以记录支付时间，但不改变status
            mgr.execute_update(
                "UPDATE orders SET updated_at = NOW() WHERE oid = %s",
                (oid,)
            )
        except Exception as e:
            print(f"更新订单时间失败: {e}")

        # 获取更新后的订单信息
        updated_order = db.get_order_by_id(oid)
        
        return JsonResponse({
            'status': 'success',
            'message': '支付成功，等待物主确认',
            'data': {
                'order': updated_order,
                'payment': {
                    'total_amount': amount,
                    'deposit': deposit,
                    'rent': total_rent,
                    'renter_coin_after': new_coin_renter,
                    'owner_coin_after': new_coin_owner
                }
            }
        })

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
            'message': f'支付失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_order_payment_info(request, oid):
    """获取订单支付信息"""
    try:
        oid = int(oid)
        order = db.get_order_by_id(oid)

        if not order:
            return JsonResponse({
                'status': 'error',
                'message': '订单不存在'
            }, status=404)

        renter = user_db.get_user_by_id(order.get('renter_uid'))

        return JsonResponse({
            'status': 'success',
            'data': {
                'order': order,
                'renter_coin': float(renter.get('coin', 0)) if renter else 0,
                'payment_info': {
                    'daily_rent': order.get('daily_rent', 0),
                    'deposit': order.get('deposit', 0),
                    'total_rent': order.get('total_rent', 0),
                    'can_pay': order.get('status') in ['pending', 'payment_required']
                }
            }
        })

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的订单ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取支付信息失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def refund_order(request, oid):
    """退款操作（订单取消时退款）"""
    try:
        oid = int(oid)
        order = db.get_order_by_id(oid)

        if not order:
            return JsonResponse({
                'status': 'error',
                'message': '订单不存在'
            }, status=404)

        # 只有待支付、待确认的订单可以退款
        if order.get('status') not in ['pending', 'payment_required', 'confirmed']:
            return JsonResponse({
                'status': 'error',
                'message': f'订单状态{order.get("status")}无法退款'
            }, status=400)

        renter_uid = order.get('renter_uid')
        owner_uid = order.get('owner_uid')
        refund_amount = order.get('total_rent', 0)

        # 退款给租户
        renter = user_db.get_user_by_id(renter_uid)
        renter_coin = float(renter.get('coin', 0)) if renter else 0
        new_renter_coin = renter_coin + refund_amount
        user_db.update_user(renter_uid, {'coin': new_renter_coin})

        # 如果物主已收到收益，也需要扣除
        owner = user_db.get_user_by_id(owner_uid)
        owner_coin = float(owner.get('coin', 0)) if owner else 0
        daily_rent = order.get('daily_rent', 0)
        rental_days = (order.get('end_time') - order.get('start_time')).days if order.get('end_time') and order.get('start_time') else 1
        owner_deduct = daily_rent * rental_days

        if owner_coin >= owner_deduct:
            new_owner_coin = owner_coin - owner_deduct
            user_db.update_user(owner_uid, {'coin': new_owner_coin})

        return JsonResponse({
            'status': 'success',
            'message': '退款成功',
            'data': {
                'refund_amount': refund_amount,
                'renter_coin_after': new_renter_coin
            }
        })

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
            'message': f'退款失败: {str(e)}'
        }, status=500)
