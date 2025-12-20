"""
Credits 应用的视图模块
"""

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from . import db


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
        total = db.count_credit_logs(filters=filters)

        return JsonResponse({
            'status': 'success',
            'data': logs,
            'total': total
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
    """交易流水列表（真实持久化表）。"""
    try:
        uid = request.GET.get('uid')
        if not uid:
            return JsonResponse({'status': 'error', 'message': '缺少 uid 参数'}, status=400)

        uid = int(uid)
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))
        role = request.GET.get('role')
        tx_type = request.GET.get('type')  # income / expense
        category = request.GET.get('category')

        filters = {'uid': uid}
        if role:
            filters['role'] = role
        if tx_type:
            filters['direction'] = tx_type
        if category:
            filters['category'] = category
        if request.GET.get('start_date'):
            filters['start_date'] = request.GET.get('start_date')
        if request.GET.get('end_date'):
            filters['end_date'] = request.GET.get('end_date')
        if request.GET.get('related_oid'):
            filters['related_oid'] = int(request.GET.get('related_oid'))

        tx_list = db.list_transactions(limit=limit, offset=offset, filters=filters)
        total = db.count_transactions(filters=filters)
        summary = db.transactions_summary(uid=uid)

        page_income = sum([float(t.get('amount') or 0) for t in tx_list if t.get('type') == 'income'])
        page_expense = sum([float(t.get('amount') or 0) for t in tx_list if t.get('type') == 'expense'])

        return JsonResponse({
            'status': 'success',
            'data': tx_list,
            'total': total,
            'summary': {
                'page_income': page_income,
                'page_expense': page_expense,
                'total_income': summary.get('total_income', 0),
                'total_expense': summary.get('total_expense', 0),
                'net': summary.get('net', 0)
            },
            'count': len(tx_list)
        })
    except ValueError:
        return JsonResponse({'status': 'error', 'message': '参数类型错误'}, status=400)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': f'获取交易列表失败: {str(e)}'}, status=500)

@require_http_methods(["GET"])
def transactions_summary(request):
    """交易流水汇总（真实表）。"""
    try:
        uid = request.GET.get('uid')
        uid_int = int(uid) if uid else None
        data = db.transactions_summary(uid_int)
        return JsonResponse({'status': 'success', 'data': data})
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
