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
from credits import db as credits_db
from math import ceil


def log_transaction(uid: int, direction: str, category: str, amount: float,
                    related_oid: int = None, note: str = None,
                    role: str = None, balance_after: float = None):
    """写交易流水，失败时不阻塞主流程。"""
    try:
        credits_db.create_transaction(
            uid=uid,
            direction=direction,
            category=category,
            amount=round(float(amount), 2),
            related_oid=related_oid,
            note=note,
            role=role,
            balance_after=balance_after
        )
    except Exception as e:
        print(f"记录交易流水失败: {e}")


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
        total = db.count_orders(filters=filters)

        return JsonResponse({
            'status': 'success',
            'data': orders,
            'total': total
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

        # 检查余额
        renter_uid = data['renter_uid']
        owner_uid = data['owner_uid']
        total_deduct = data['total_rent'] + data['deposit']
        renter_user = user_db.get_user_by_id(renter_uid)
        if not renter_user or renter_user['coin'] < total_deduct:
            return JsonResponse({
                'status': 'error',
                'message': '余额不足，无法创建订单'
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
            # 自动扣款
            renter_balance = renter_user['coin']
            owner_user = user_db.get_user_by_id(owner_uid)
            owner_balance = owner_user['coin'] if owner_user else 0
            # deduct
            user_db.update_user(renter_uid, {'coin': renter_balance - total_deduct})
            user_db.update_user(owner_uid, {'coin': owner_balance + data['total_rent']})
            # update order
            db.update_order(order_id, {'deposit_frozen': data['deposit']})
            # log transactions
            log_transaction(renter_uid, 'expense', 'rent_payment', data['total_rent'], order_id, f'租金支付 - 订单 {order_id}', role='renter')
            log_transaction(renter_uid, 'expense', 'deposit_freeze', data['deposit'], order_id, f'押金冻结 - 订单 {order_id}', role='renter')
            log_transaction(owner_uid, 'income', 'rent_income', data['total_rent'], order_id, f'租金收入 - 订单 {order_id}', role='owner')

            # 发送订单申请通知给物主
            try:
                from messages.db import send_order_notification
                order = db.get_order_by_id(order_id)
                if order:
                    send_order_notification(
                        recipient_uid=owner_uid,
                        order_id=order_id,
                        item_title=order.get('item_title', '物品'),
                        renter_name=renter_user.get('username', '用户'),
                        total_amount=total_deduct
                    )
                    print(f"已向物主 {owner_uid} 发送订单申请通知")
            except Exception as e:
                print(f"发送订单申请通知失败: {e}")

            renter_coin_after = renter_balance - total_deduct
            owner_coin_after = owner_balance + data['total_rent']
            return JsonResponse({
                'status': 'success',
                'message': '订单创建并支付成功',
                'data': order,
                'balances': {
                    'renter_coin': renter_coin_after,
                    'owner_coin': owner_coin_after
                }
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
            order = db.get_order_by_id(oid)
            if not order:
                return JsonResponse({'status': 'error', 'message': '订单不存在'}, status=404)

            current_status = order.get('status')
            if current_status not in ['pending', 'confirmed']:
                return JsonResponse({'status': 'error', 'message': f'状态{current_status}下无法取消'}, status=400)

            renter_uid = order.get('renter_uid')
            owner_uid = order.get('owner_uid') or None

            st = order.get('start_time')
            et = order.get('end_time')
            if isinstance(st, str):
                st = datetime.fromisoformat(st.replace('Z', '+00:00'))
            if isinstance(et, str):
                et = datetime.fromisoformat(et.replace('Z', '+00:00'))
            rental_days = (et - st).days if (et and st) else 1
            if rental_days <= 0:
                rental_days = 1

            daily_rent = float(order.get('daily_rent', 0))
            rent_amount = daily_rent * rental_days
            deposit_frozen = float(order.get('deposit_frozen') or order.get('deposit') or 0)

            renter = user_db.get_user_by_id(renter_uid)
            owner = user_db.get_user_by_id(owner_uid) if owner_uid else None
            renter_coin = float(renter.get('coin', 0)) if renter else 0
            owner_coin = float(owner.get('coin', 0)) if owner else 0

            new_renter_coin = renter_coin + rent_amount + deposit_frozen
            user_db.update_user(renter_uid, {'coin': new_renter_coin})

            if owner_uid:
                new_owner_coin = max(0.0, owner_coin - rent_amount)
                user_db.update_user(owner_uid, {'coin': new_owner_coin})
                if rent_amount > 0:
                    log_transaction(
                        uid=owner_uid,
                        direction='expense',
                        category='rent_reversal',
                        amount=rent_amount,
                        related_oid=oid,
                        note='订单取消退回租金',
                        role='owner',
                        balance_after=new_owner_coin
                    )

            if rent_amount > 0:
                log_transaction(
                    uid=renter_uid,
                    direction='income',
                    category='rent_refund',
                    amount=rent_amount,
                    related_oid=oid,
                    note='订单取消退租金',
                    role='renter',
                    balance_after=new_renter_coin - deposit_frozen
                )
            if deposit_frozen > 0:
                log_transaction(
                    uid=renter_uid,
                    direction='income',
                    category='deposit_refund',
                    amount=deposit_frozen,
                    related_oid=oid,
                    note='订单取消退押金',
                    role='renter',
                    balance_after=new_renter_coin
                )

            success = db.update_order(oid, {'status': 'cancelled', 'deposit_frozen': 0})

        elif action == 'confirm':
            success = db.confirm_order(oid)
        elif action == 'start':
            success = db.start_order(oid)
        elif action == 'complete':
            penalty = data.get('penalty_amount', 0.0)
            success = db.complete_order(oid, penalty_amount=penalty)
            if success:
                # 结算押金与按实际天数调整收益
                order = db.get_order_by_id(oid)
                renter_uid = order.get('renter_uid')
                owner_uid = order.get('owner_uid') or None

                # 解析时间
                st = order.get('start_time')
                et = order.get('end_time')
                ar = order.get('actual_return_time')
                if isinstance(st, str):
                    st = datetime.fromisoformat(st.replace('Z', '+00:00'))
                if isinstance(et, str):
                    et = datetime.fromisoformat(et.replace('Z', '+00:00'))
                if isinstance(ar, str):
                    ar = datetime.fromisoformat(ar.replace('Z', '+00:00'))

                # 修复：如果没有actual_return_time，使用当前时间作为实际归还时间
                if not ar:
                    ar = datetime.now()

                ordered_days = ((et - st).days if (et and st) else 1)
                # 使用实际归还时间计算实际使用天数
                actual_days = ((ar - st).days if (ar and st) else ordered_days)
                if actual_days <= 0:
                    actual_days = 1

                daily_rent = float(order.get('daily_rent', 0))
                deposit_frozen = float(order.get('deposit_frozen', order.get('deposit', 0) or 0))
                penalty_amount = float(order.get('penalty_amount', 0) or 0)

                owner = user_db.get_user_by_id(owner_uid) if owner_uid else None
                renter = user_db.get_user_by_id(renter_uid)
                owner_coin = float(owner.get('coin', 0)) if owner else 0
                renter_coin = float(renter.get('coin', 0)) if renter else 0

                ordered_income = daily_rent * max(1, ordered_days)
                actual_income = daily_rent * max(1, actual_days)
                diff = ordered_income - actual_income
                if diff > 0 and owner_uid:
                    # 退回差额给租客（减少物主收入）
                    new_owner_coin = max(0, owner_coin - diff)
                    user_db.update_user(owner_uid, {'coin': new_owner_coin})
                    renter_coin += diff
                    log_transaction(
                        uid=owner_uid,
                        direction='expense',
                        category='settlement_adjustment',
                        amount=diff,
                        related_oid=oid,
                        note='按实际天数结算扣减',
                        role='owner',
                        balance_after=new_owner_coin
                    )
                    log_transaction(
                        uid=renter_uid,
                        direction='income',
                        category='settlement_adjustment',
                        amount=diff,
                        related_oid=oid,
                        note='按实际天数结算返还',
                        role='renter'
                    )

                # 退还押金（扣除罚金）
                refund_deposit = max(0.0, deposit_frozen - penalty_amount)
                renter_coin += refund_deposit
                user_db.update_user(renter_uid, {'coin': renter_coin})
                if refund_deposit > 0:
                    log_transaction(
                        uid=renter_uid,
                        direction='income',
                        category='deposit_refund',
                        amount=refund_deposit,
                        related_oid=oid,
                        note='订单完成退还押金',
                        role='renter',
                        balance_after=renter_coin
                    )
                # 信用分：按时/提前归还加分，逾期扣分
                credit_change = 0
                try:
                    if ar and et:
                        delta = ar - et
                        if delta.total_seconds() <= 0:
                            credit_change = 5
                            credits_db.add_reward_for_order(renter_uid, oid, reward_amount=5, reason='按时/提前归还')
                        else:
                            late_days = max(1, ceil(delta.total_seconds() / 86400))
                            credit_change = -10 * late_days
                            credits_db.add_penalty_for_order(renter_uid, oid, penalty_amount=10 * late_days, reason='逾期归还')
                    # 更新用户信用分到数据库
                    current_credit_score = renter.get('credit_score', 100) if renter else 100
                    new_credit_score = max(0, current_credit_score + credit_change)
                    user_db.update_user(renter_uid, {'credit_score': new_credit_score})
                except Exception as e:
                    print(f"记录信用分失败: {e}")
                db.update_order(oid, {'deposit_frozen': 0})
        else:
            return JsonResponse({
                'status': 'error',
                'message': '无效的action'
            }, status=400)

        if success:
            order = db.get_order_by_id(oid)
            response_data = {
                'status': 'success',
                'message': f'订单{action}成功',
                'data': order
            }
            if action == 'complete':
                renter_coin_after = user_db.get_user_by_id(renter_uid)['coin']
                owner_coin_after = user_db.get_user_by_id(owner_uid)['coin'] if owner_uid else None
                credit_score = user_db.get_user_by_id(renter_uid)['credit_score']
                response_data['balances'] = {
                    'renter_coin': renter_coin_after,
                    'owner_coin': owner_coin_after
                }
                response_data['credit_score'] = credit_score
            elif action == 'cancel':
                renter_coin_after = user_db.get_user_by_id(renter_uid)['coin']
                owner_coin_after = user_db.get_user_by_id(owner_uid)['coin'] if owner_uid else None
                response_data['balances'] = {
                    'renter_coin': renter_coin_after,
                    'owner_coin': owner_coin_after
                }
            return JsonResponse(response_data)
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

        # 获取总数
        filter_field = 'renter_uid' if role == 'renter' else 'owner_uid'
        total = db.count_orders(filters={filter_field: uid})

        return JsonResponse({
            'status': 'success',
            'data': orders,
            'total': total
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

        # 检查订单状态是否可以支付（初始即待确认，无 payment_required 阶段）
        if order.get('status') not in ['pending']:
            return JsonResponse({
                'status': 'error',
                'message': f'订单当前状态({order.get("status")})无法支付'
            }, status=400)

        renter_uid = order.get('renter_uid')
        amount = float(order.get('total_rent', 0))
        deposit_amount = float(order.get('deposit', 0))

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

        # 检查余额是否足够
        # 支付需要覆盖租金与押金冻结
        total_needed = amount + deposit_amount
        if user_coin < total_needed:
            return JsonResponse({
                'status': 'error',
                'message': f'平台货币不足，需要{total_needed}，当前余额{user_coin}',
                'current_coin': user_coin,
                'required': total_needed
            }, status=400)

        # 扣除租户的平台货币：租金+押金冻结
        new_coin_renter = user_coin - total_needed
        user_db.update_user(renter_uid, {'coin': new_coin_renter})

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
                user_db.update_user(owner_uid, {'coin': new_coin_owner})
            except Exception as e:
                # 不阻塞支付成功，但记录错误
                print(f"更新物主余额失败: {e}")

        # 更新订单状态为待确认，并记录押金冻结
        success = db.update_order(oid, {'status': 'pending', 'deposit_frozen': deposit_amount})

        if success:
            # 记录交易流水：租客支出（租金+押金冻结），物主收入（租金）
            log_transaction(
                uid=renter_uid,
                direction='expense',
                category='rent_payment',
                amount=amount,
                related_oid=oid,
                note='租金支付',
                role='renter',
                balance_after=new_coin_renter
            )
            if deposit_amount > 0:
                log_transaction(
                    uid=renter_uid,
                    direction='expense',
                    category='deposit_freeze',
                    amount=deposit_amount,
                    related_oid=oid,
                    note='押金冻结',
                    role='renter'
                )
            if owner_uid:
                log_transaction(
                    uid=owner_uid,
                    direction='income',
                    category='rent_income',
                    amount=owner_receive,
                    related_oid=oid,
                    note='租金收入',
                    role='owner',
                    balance_after=new_coin_owner
                )

            updated_order = db.get_order_by_id(oid)
            return JsonResponse({
                'status': 'success',
                'message': '支付成功，等待物主确认',
                'data': {
                    'order': updated_order,
                    'payment': {
                        'amount': amount,
                        'deposit_frozen': deposit_amount,
                        'renter_coin_after': new_coin_renter,
                        'owner_coin_after': new_coin_owner
                    }
                },
                'balances': {
                    'renter_coin': new_coin_renter,
                    'owner_coin': new_coin_owner
                }
            })
        else:
            # 支付失败则回滚
            # 回滚：恢复租客与物主余额
            user_db.update_user(renter_uid, {'coin': user_coin})
            user_db.update_user(owner_uid, {'coin': owner_coin})

            return JsonResponse({
                'status': 'error',
                'message': '支付处理失败'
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
                    'can_pay': order.get('status') in ['pending']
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
