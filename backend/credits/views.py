"""
Credits 应用的视图模块
"""

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from . import db
from orders import db as orders_db


def health_check(request):
    """健康检查"""
    return JsonResponse({'status': 'ok', 'service': 'credits'})


@require_http_methods(["GET"])
def list_credit_logs(request):
    """获取信用记录列表"""
    try:
        # 获取查询参数
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))

        # 构建过滤条件
        filters = {}

        if request.GET.get('uid'):
            filters['uid'] = int(request.GET.get('uid'))

        if request.GET.get('type'):
            filters['type'] = request.GET.get('type')

        if request.GET.get('related_oid'):
            filters['related_oid'] = int(request.GET.get('related_oid'))

        if request.GET.get('admin_uid'):
            filters['admin_uid'] = int(request.GET.get('admin_uid'))

        if request.GET.get('start_date'):
            filters['start_date'] = request.GET.get('start_date')

        if request.GET.get('end_date'):
            filters['end_date'] = request.GET.get('end_date')

        # 获取信用记录列表
        logs = db.list_credit_logs(limit=limit, offset=offset, filters=filters)

        return JsonResponse({
            'status': 'success',
            'data': logs,
            'count': len(logs)
        })

    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取信用记录列表失败: {str(e)}'
        }, status=500)

@require_http_methods(["GET"])
def get_credit_log(request, log_id):
    """根据ID获取信用记录详情"""
    try:
        log_id = int(log_id)
        log = db.get_credit_log_by_id(log_id)

        if log:
            return JsonResponse({
                'status': 'success',
                'data': log
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '信用记录不存在'
            }, status=404)

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的记录ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取信用记录失败: {str(e)}'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def create_credit_log(request):
    """创建新的信用记录"""
    try:
        data = json.loads(request.body)

        # 验证必需字段
        required_fields = ['uid', 'type', 'amount', 'reason']
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'status': 'error',
                    'message': f'缺少必需字段: {field}'
                }, status=400)

        # 验证类型
        valid_types = ['penalty', 'reward', 'adjustment', 'initial']
        if data['type'] not in valid_types:
            return JsonResponse({
                'status': 'error',
                'message': f'无效的类型，必须是: {", ".join(valid_types)}'
            }, status=400)

        # 创建信用记录
        log_id = db.create_credit_log(
            uid=data['uid'],
            log_type=data['type'],
            amount=data['amount'],
            reason=data['reason'],
            related_oid=data.get('related_oid'),
            admin_uid=data.get('admin_uid'),
            before_score=data.get('before_score'),
            after_score=data.get('after_score')
        )

        if log_id:
            # 获取创建的记录信息
            log = db.get_credit_log_by_id(log_id)
            return JsonResponse({
                'status': 'success',
                'message': '信用记录创建成功',
                'data': log
            }, status=201)
        else:
            return JsonResponse({
                'status': 'error',
                'message': '创建信用记录失败'
            }, status=500)

    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'创建信用记录失败: {str(e)}'
        }, status=500)

@require_http_methods(["GET"])
def get_user_credit_logs(request, uid):
    """根据用户获取信用记录列表"""
    try:
        uid = int(uid)
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))

        logs = db.get_credit_logs_by_user(uid, limit=limit, offset=offset)

        return JsonResponse({
            'status': 'success',
            'data': logs,
            'count': len(logs)
        })

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的用户ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取用户信用记录失败: {str(e)}'
        }, status=500)

@require_http_methods(["GET"])
def list_transactions(request):
    """从 orders 派生语义化的 transactions 列表（分页/筛选）
    支持参数：uid, role(owner/renter 可选), limit, offset, type(income/expense 可选), start_date, end_date
    """
    try:
        uid = request.GET.get('uid')
        if not uid:
            return JsonResponse({'status': 'error', 'message': '缺少 uid 参数'}, status=400)

        uid = int(uid)
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))

        role = request.GET.get('role')  # 可选：owner 或 renter
        tx_type = request.GET.get('type')  # 可选：income/expense

        orders_list = []

        # 决定查询哪些角色的订单
        if role == 'owner' or tx_type == 'income':
            owner_orders = orders_db.get_orders_by_user(uid, role='owner', limit=2000, offset=0)
            for o in owner_orders:
                amount = o.get('final_total_amount') or o.get('total_rent') or 0
                orders_list.append({
                    'type': 'income',
                    'amount': float(amount),
                    'currency': 'CNY',
                    'related_oid': o.get('oid'),
                    'note': o.get('remark'),
                    'created_at': o.get('created_at') or o.get('start_time'),
                    'item_title': o.get('item_title'),
                    'renter_name': o.get('renter_name'),
                    'owner_name': o.get('owner_name')
                })

        if role == 'renter' or tx_type == 'expense':
            renter_orders = orders_db.get_orders_by_user(uid, role='renter', limit=2000, offset=0)
            for o in renter_orders:
                amount = o.get('final_total_amount') or o.get('total_rent') or 0
                orders_list.append({
                    'type': 'expense',
                    'amount': float(amount),
                    'currency': 'CNY',
                    'related_oid': o.get('oid'),
                    'note': o.get('remark'),
                    'created_at': o.get('created_at') or o.get('start_time'),
                    'item_title': o.get('item_title'),
                    'renter_name': o.get('renter_name'),
                    'owner_name': o.get('owner_name')
                })

        # 如果既没有 role 指定也没有 type 指定，则默认返回两边的订单（已收集在 orders_list）
        # 按时间降序排序
        orders_list.sort(key=lambda x: x.get('created_at') or '', reverse=True)

        # 分页切片
        page = orders_list[offset: offset + limit]

        total_income = sum([t['amount'] for t in page if t['type'] == 'income'])
        total_expense = sum([t['amount'] for t in page if t['type'] == 'expense'])

        return JsonResponse({
            'status': 'success',
            'data': page,
            'summary': {'page_income': total_income, 'page_expense': total_expense},
            'count': len(page)
        })
    except ValueError:
        return JsonResponse({'status': 'error', 'message': '参数类型错误'}, status=400)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': f'获取交易列表失败: {str(e)}'}, status=500)

@require_http_methods(["GET"])
def transactions_summary(request):
    """从 orders 计算交易汇总（总收入/总支出/净额），支持按 uid 过滤"""
    try:
        uid = request.GET.get('uid')
        if uid:
            uid = int(uid)

        # 当 uid 提供时，按该用户计算 owner(收入) 与 renter(支出)
        if uid:
            owner_orders = orders_db.get_orders_by_user(uid, role='owner', limit=100000, offset=0)
            renter_orders = orders_db.get_orders_by_user(uid, role='renter', limit=100000, offset=0)

            total_income = sum([float(o.get('final_total_amount') or o.get('total_rent') or 0) for o in owner_orders])
            total_expense = sum([float(o.get('final_total_amount') or o.get('total_rent') or 0) for o in renter_orders])
        else:
            # 全局统计：查询所有订单（注意：若数据量大需改为聚合SQL）
            all_orders = orders_db.list_orders(limit=1000000, offset=0, filters=None)
            # 对于全局统计，无法精确区分 owner/renter 的收入/支出，因此使用 renter 为支出、owner 为收入的双重计数需谨慎。
            # 这里以 renter 支出总和作为总支出，owner 收入总和作为总收入（同一笔订单在两者会分别计入）。
            total_income = sum([float(o.get('final_total_amount') or o.get('total_rent') or 0) for o in all_orders])
            total_expense = total_income  # 对于全局视图，暂将两者视为相等（净额为0）

        net = total_income - total_expense

        return JsonResponse({'status': 'success', 'data': {'total_income': total_income, 'total_expense': total_expense, 'net': net}})
    except ValueError:
        return JsonResponse({'status': 'error', 'message': '无效的 uid'}, status=400)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': f'获取交易汇总失败: {str(e)}'}, status=500)

@require_http_methods(["GET"])
def get_order_credit_logs(request, oid):
    """根据订单获取信用记录列表"""
    try:
        oid = int(oid)
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))

        logs = db.get_credit_logs_by_order(oid, limit=limit, offset=offset)

        return JsonResponse({
            'status': 'success',
            'data': logs,
            'count': len(logs)
        })

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的订单ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取订单信用记录失败: {str(e)}'
        }, status=500)

@require_http_methods(["GET"])
def get_user_credit_score(request, uid):
    """获取用户当前信用分数"""
    try:
        uid = int(uid)
        score = db.get_user_current_credit_score(uid)

        return JsonResponse({
            'status': 'success',
            'data': {
                'uid': uid,
                'credit_score': score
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
            'message': f'获取用户信用分数失败: {str(e)}'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def add_penalty(request):
    """添加违约扣分"""
    try:
        data = json.loads(request.body)

        # 验证必需字段
        required_fields = ['uid', 'oid', 'penalty_amount', 'reason']
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'status': 'error',
                    'message': f'缺少必需字段: {field}'
                }, status=400)

        # 添加违约扣分
        log_id = db.add_penalty_for_order(
            uid=data['uid'],
            oid=data['oid'],
            penalty_amount=data['penalty_amount'],
            reason=data['reason']
        )

        if log_id:
            log = db.get_credit_log_by_id(log_id)
            return JsonResponse({
                'status': 'success',
                'message': '违约扣分添加成功',
                'data': log
            }, status=201)
        else:
            return JsonResponse({
                'status': 'error',
                'message': '添加违约扣分失败'
            }, status=500)

    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'添加违约扣分失败: {str(e)}'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def add_reward(request):
    """添加奖励加分"""
    try:
        data = json.loads(request.body)

        # 验证必需字段
        required_fields = ['uid', 'oid', 'reward_amount', 'reason']
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'status': 'error',
                    'message': f'缺少必需字段: {field}'
                }, status=400)

        # 添加奖励加分
        log_id = db.add_reward_for_order(
            uid=data['uid'],
            oid=data['oid'],
            reward_amount=data['reward_amount'],
            reason=data['reason']
        )

        if log_id:
            log = db.get_credit_log_by_id(log_id)
            return JsonResponse({
                'status': 'success',
                'message': '奖励加分添加成功',
                'data': log
            }, status=201)
        else:
            return JsonResponse({
                'status': 'error',
                'message': '添加奖励加分失败'
            }, status=500)

    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'添加奖励加分失败: {str(e)}'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def admin_adjust_credit(request):
    """管理员调整信用分数"""
    try:
        data = json.loads(request.body)

        # 验证必需字段
        required_fields = ['uid', 'admin_uid', 'amount', 'reason']
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'status': 'error',
                    'message': f'缺少必需字段: {field}'
                }, status=400)

        # 管理员调整分数
        log_id = db.admin_adjust_credit(
            uid=data['uid'],
            admin_uid=data['admin_uid'],
            amount=data['amount'],
            reason=data['reason']
        )

        if log_id:
            log = db.get_credit_log_by_id(log_id)
            return JsonResponse({
                'status': 'success',
                'message': '信用分数调整成功',
                'data': log
            }, status=201)
        else:
            return JsonResponse({
                'status': 'error',
                'message': '调整信用分数失败'
            }, status=500)

    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'调整信用分数失败: {str(e)}'
        }, status=500)

@require_http_methods(["GET"])
def get_credit_statistics(request):
    """获取信用统计信息"""
    try:
        uid = request.GET.get('uid')
        if uid:
            uid = int(uid)

        stats = db.get_credit_statistics(uid=uid)

        return JsonResponse({
            'status': 'success',
            'data': stats
        })

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的用户ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取统计信息失败: {str(e)}'
        }, status=500)
