"""
仲裁功能视图模块
"""

from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
import json
import logging

# 添加日志
logger = logging.getLogger(__name__)

from . import db as arbitration_db
from orders import db as order_db
from users import db as user_db


def health_check(request):
    """健康检查"""
    return JsonResponse({'status': 'ok', 'module': 'arbitrations'})


@csrf_exempt
def create_arbitration_view(request):
    """
    创建仲裁申请
    POST /api/arbitrations/create/
    """
    logger.info("=== 开始创建仲裁申请 ===")

    if request.method != 'POST':
        logger.error(f"请求方法错误: {request.method}")
        return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)

    try:
        logger.info(f"请求体: {request.body}")
        data = json.loads(request.body.decode('utf-8'))
        logger.info(f"解析后的数据: {data}")

        # 验证必需字段
        required_fields = ['oid', 'applicant_uid', 'respondent_uid', 'dispute_reason']
        for field in required_fields:
            if field not in data or not data[field]:
                logger.error(f"缺少必需字段: {field}")
                return JsonResponse({
                    'status': 'error',
                    'message': f'缺少必需字段: {field}'
                }, status=400)

        oid = data['oid']
        applicant_uid = data['applicant_uid']
        respondent_uid = data['respondent_uid']
        dispute_reason = data['dispute_reason']
        evidence_urls = data.get('evidence_urls', [])

        logger.info(f"仲裁参数 - oid: {oid}, applicant_uid: {applicant_uid}, respondent_uid: {respondent_uid}")
        logger.info(f"争议原因: {dispute_reason}")
        logger.info(f"证据数量: {len(evidence_urls)}")

        # 验证用户权限
        logger.info("开始查询订单信息...")
        order = order_db.get_order_by_id(oid)

        if not order:
            logger.error(f"订单不存在: oid={oid}")
            return JsonResponse({
                'status': 'error',
                'message': '订单不存在'
            }, status=404)

        logger.info(f"查询到的订单信息: {order}")

        # 检查申请人是否是订单的参与者
        # get_order_by_id 已经通过 JOIN 返回了 owner_uid
        if (applicant_uid != order['renter_uid'] and
            applicant_uid != order['owner_uid']):
            logger.error(f"权限检查失败 - 申请人: {applicant_uid}, 租客: {order['renter_uid']}, 物主: {order['owner_uid']}")
            return JsonResponse({
                'status': 'error',
                'message': '您不是订单的参与者，无法申请仲裁'
            }, status=403)

        # 如果没有指定被申请人，自动确定
        if respondent_uid == 'auto':
            logger.info("自动确定被申请人...")
            if applicant_uid == order['renter_uid']:
                respondent_uid = order['owner_uid']
                logger.info(f"申请人是租客，被申请人设为物主: {respondent_uid}")
            else:
                respondent_uid = order['renter_uid']
                logger.info(f"申请人是物主，被申请人设为租客: {respondent_uid}")

        logger.info("开始创建仲裁...")
        # 创建仲裁
        aid = arbitration_db.create_arbitration(
            oid=oid,
            applicant_uid=applicant_uid,
            respondent_uid=respondent_uid,
            dispute_reason=dispute_reason,
            evidence_urls=evidence_urls
        )

        logger.info(f"仲裁创建结果 - aid: {aid}")

        if aid:
            # 获取创建的仲裁详情
            logger.info("获取仲裁详情...")
            arbitration = arbitration_db.get_arbitration_by_id(aid)
            logger.info(f"仲裁详情: {arbitration}")

            return JsonResponse({
                'status': 'success',
                'message': '仲裁申请创建成功',
                'data': arbitration
            })
        else:
            logger.error("创建仲裁返回None")
            return JsonResponse({
                'status': 'error',
                'message': '创建仲裁申请失败'
            }, status=500)

    except json.JSONDecodeError as e:
        logger.error(f"JSON解析错误: {e}")
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        logger.error(f"创建仲裁申请异常: {e}", exc_info=True)
        return JsonResponse({
            'status': 'error',
            'message': f'创建仲裁申请失败: {str(e)}'
        }, status=500)


@csrf_exempt
def get_arbitration_view(request, aid):
    """
    获取仲裁详情
    GET /api/arbitrations/<aid>/
    """
    if request.method != 'GET':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)

    try:
        arbitration = arbitration_db.get_arbitration_by_id(int(aid))

        if arbitration:
            return JsonResponse({
                'status': 'success',
                'data': arbitration
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '仲裁记录不存在'
            }, status=404)

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的仲裁ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取仲裁详情失败: {str(e)}'
        }, status=500)


@csrf_exempt
def resolve_arbitration_view(request, aid):
    """
    解决仲裁
    POST /api/arbitrations/<aid>/resolve/
    """
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)

    try:
        data = json.loads(request.body.decode('utf-8'))

        # 验证必需字段
        if 'decision' not in data or not data['decision']:
            return JsonResponse({
                'status': 'error',
                'message': '缺少仲裁决定'
            }, status=400)

        decision = data['decision']
        admin_uid = data.get('admin_uid')
        penalty_amount = float(data.get('penalty_amount', 0.0))
        penalized_user_uid = data.get('penalized_user_uid')
        applicant_credit_change = int(data.get('applicant_credit_change', 0))
        respondent_credit_change = int(data.get('respondent_credit_change', 0))

        # 解决仲裁
        success = arbitration_db.resolve_arbitration(
            aid=int(aid),
            admin_uid=admin_uid,
            decision=decision,
            penalty_amount=penalty_amount,
            penalized_user_uid=penalized_user_uid,
            applicant_credit_change=applicant_credit_change,
            respondent_credit_change=respondent_credit_change
        )

        if success:
            # 获取仲裁详情以便发送通知
            arbitration = arbitration_db.get_arbitration_by_id(int(aid))

            return JsonResponse({
                'status': 'success',
                'message': '仲裁解决成功',
                'data': {
                    'aid': aid,
                    'decision': decision,
                    'penalty_amount': penalty_amount
                }
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '解决仲裁失败'
            }, status=500)

    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的仲裁ID或数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'解决仲裁失败: {str(e)}'
        }, status=500)


def list_arbitrations_view(request):
    """
    获取仲裁列表
    GET /api/arbitrations/
    """
    if request.method != 'GET':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)

    try:
        # 获取查询参数
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))
        status = request.GET.get('status')
        admin_uid = request.GET.get('admin_uid')
        user_uid = request.GET.get('user_uid')
        role = request.GET.get('role', 'all')

        arbitrations = []
        total = 0

        if admin_uid:
            # 获取管理员负责的仲裁
            arbitrations = arbitration_db.get_arbitrations_by_admin(
                admin_uid=int(admin_uid),
                status=status,
                limit=limit,
                offset=offset
            )
            total = arbitration_db.count_arbitrations(status=status)
        elif user_uid:
            # 获取用户相关的仲裁
            arbitrations = arbitration_db.get_arbitrations_by_user(
                user_uid=int(user_uid),
                role=role,
                limit=limit,
                offset=offset
            )
            total = arbitration_db.count_user_arbitrations(user_uid=int(user_uid), role=role)
        else:
            # 获取待处理的仲裁
            if status == 'pending':
                arbitrations = arbitration_db.get_pending_arbitrations(limit=limit)
                total = arbitration_db.count_arbitrations(status='pending')
            else:
                arbitrations = []
                total = 0

        return JsonResponse({
            'status': 'success',
            'data': arbitrations,
            'total': total
        })

    except ValueError as e:
        return JsonResponse({
            'status': 'error',
            'message': f'无效的参数: {str(e)}'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取仲裁列表失败: {str(e)}'
        }, status=500)


@csrf_exempt
def assign_arbitration_view(request, aid):
    """
    分配仲裁给管理员
    POST /api/arbitrations/<aid>/assign/
    """
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)

    try:
        data = json.loads(request.body.decode('utf-8'))
        admin_uid = data.get('admin_uid')

        if not admin_uid:
            return JsonResponse({
                'status': 'error',
                'message': '缺少管理员ID'
            }, status=400)

        success = arbitration_db.assign_arbitration_to_admin(
            aid=int(aid),
            admin_uid=int(admin_uid)
        )

        if success:
            return JsonResponse({
                'status': 'success',
                'message': '仲裁分配成功',
                'data': {
                    'aid': aid,
                    'admin_uid': admin_uid
                }
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '分配仲裁失败'
            }, status=500)

    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的仲裁ID或管理员ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'分配仲裁失败: {str(e)}'
        }, status=500)