"""
Reviews 应用的视图模块
"""

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from . import db


def health_check(request):
    """健康检查"""
    return JsonResponse({'status': 'ok', 'service': 'reviews'})


@require_http_methods(["GET"])
def list_reviews(request):
    """获取评论列表"""
    try:
        # 获取查询参数
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))

        # 构建过滤条件
        filters = {}

        if request.GET.get('reviewer_uid'):
            filters['reviewer_uid'] = int(request.GET.get('reviewer_uid'))

        if request.GET.get('reviewee_uid'):
            filters['reviewee_uid'] = int(request.GET.get('reviewee_uid'))

        if request.GET.get('rating'):
            filters['rating'] = int(request.GET.get('rating'))

        if request.GET.get('min_rating'):
            filters['min_rating'] = int(request.GET.get('min_rating'))

        if request.GET.get('max_rating'):
            filters['max_rating'] = int(request.GET.get('max_rating'))

        if request.GET.get('item_id'):
            filters['item_id'] = int(request.GET.get('item_id'))

        if request.GET.get('is_anonymous'):
            filters['is_anonymous'] = request.GET.get('is_anonymous').lower() == 'true'

        # 获取评论列表
        reviews = db.list_reviews(limit=limit, offset=offset, filters=filters)

        return JsonResponse({
            'status': 'success',
            'data': reviews,
            'count': len(reviews)
        })

    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取评论列表失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_review(request, rid):
    """根据ID获取评论详情"""
    try:
        rid = int(rid)
        review = db.get_review_by_id(rid)

        if review:
            return JsonResponse({
                'status': 'success',
                'data': review
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '评论不存在'
            }, status=404)

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的评论ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取评论失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_review_by_order(request, oid):
    """根据订单ID获取评论"""
    try:
        oid = int(oid)
        review = db.get_review_by_order(oid)

        if review:
            return JsonResponse({
                'status': 'success',
                'data': review
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '该订单暂无评论'
            }, status=404)

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的订单ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取订单评论失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def create_review(request):
    """创建新评论"""
    try:
        data = json.loads(request.body)

        # 验证必需字段
        required_fields = ['oid', 'reviewer_uid', 'reviewee_uid', 'rating']
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'status': 'error',
                    'message': f'缺少必需字段: {field}'
                }, status=400)

        # 验证评分范围
        if data['rating'] < 1 or data['rating'] > 5:
            return JsonResponse({
                'status': 'error',
                'message': '评分必须在1-5之间'
            }, status=400)

        # 检查是否可以评价该订单
        check_result = db.check_can_review_order(data['oid'], data['reviewer_uid'])

        # 处理新的返回值格式 (can_review, reason)
        if isinstance(check_result, tuple):
            can_review, reason = check_result
        else:
            # 兼容旧格式
            can_review = check_result
            reason = "无法评价该订单"

        if not can_review:
            print(f"[create_review] 评价失败 - 订单: {data['oid']}, 原因: {reason}")
            return JsonResponse({
                'status': 'error',
                'message': reason
            }, status=400)

        # 创建评论
        review_id = db.create_review(
            oid=data['oid'],
            reviewer_uid=data['reviewer_uid'],
            reviewee_uid=data['reviewee_uid'],
            rating=data['rating'],
            comment=data.get('comment'),
            is_anonymous=data.get('is_anonymous', False)
        )

        if review_id:
            print(f"[create_review] 创建成功 - 评论ID: {review_id}")
            return JsonResponse({
                'status': 'success',
                'message': '评论创建成功',
                'data': {
                    'rid': review_id
                }
            }, status=201)
        else:
            return JsonResponse({
                'status': 'error',
                'message': '创建评论失败'
            }, status=500)

    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        print(f"[create_review] 异常: {e}")
        import traceback
        traceback.print_exc()
        return JsonResponse({
            'status': 'error',
            'message': f'创建评论失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["PUT"])
def update_review(request, rid):
    """更新评论信息"""
    try:
        rid = int(rid)
        data = json.loads(request.body)

        # 检查评论是否存在
        if not db.get_review_by_id(rid):
            return JsonResponse({
                'status': 'error',
                'message': '评论不存在'
            }, status=404)

        # 验证评分范围（如果提供）
        if 'rating' in data and (data['rating'] < 1 or data['rating'] > 5):
            return JsonResponse({
                'status': 'error',
                'message': '评分必须在1-5之间'
            }, status=400)

        # 更新评论
        success = db.update_review(rid, data)

        if success:
            # 获取更新后的评论信息
            review = db.get_review_by_id(rid)
            return JsonResponse({
                'status': 'success',
                'message': '评论更新成功',
                'data': review
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '更新评论失败'
            }, status=500)

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的评论ID'
        }, status=400)
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'更新评论失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_review(request, rid):
    """删除评论"""
    try:
        rid = int(rid)

        # 检查评论是否存在
        if not db.get_review_by_id(rid):
            return JsonResponse({
                'status': 'error',
                'message': '评论不存在'
            }, status=404)

        # 删除评论
        success = db.delete_review(rid)

        if success:
            return JsonResponse({
                'status': 'success',
                'message': '评论删除成功'
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '删除评论失败'
            }, status=500)

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的评论ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'删除评论失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_user_reviews(request, uid):
    """根据用户获取评论列表"""
    try:
        uid = int(uid)
        role = request.GET.get('role', 'all')  # 'reviewer', 'reviewee', 'all'
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))

        reviews = db.get_reviews_by_user(uid, role=role, limit=limit, offset=offset)

        return JsonResponse({
            'status': 'success',
            'data': reviews,
            'count': len(reviews)
        })

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的用户ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取用户评论失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_item_reviews(request, item_id):
    """根据物品获取评论列表"""
    try:
        item_id = int(item_id)
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))

        reviews = db.get_reviews_by_item(item_id, limit=limit, offset=offset)

        return JsonResponse({
            'status': 'success',
            'data': reviews,
            'count': len(reviews)
        })

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的物品ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取物品评论失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_user_rating_statistics(request, uid):
    """获取用户评分统计"""
    try:
        uid = int(uid)
        stats = db.get_user_rating_statistics(uid)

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
            'message': f'获取用户评分统计失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_item_rating_statistics(request, item_id):
    """获取物品评分统计"""
    try:
        item_id = int(item_id)
        stats = db.get_item_rating_statistics(item_id)

        return JsonResponse({
            'status': 'success',
            'data': stats
        })

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的物品ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取物品评分统计失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def check_can_review(request, oid):
    """检查是否可以评价订单"""
    try:
        oid = int(oid)
        reviewer_uid = int(request.GET.get('reviewer_uid'))

        check_result = db.check_can_review_order(oid, reviewer_uid)

        # 处理新的返回值格式 (can_review, reason)
        if isinstance(check_result, tuple):
            can_review, reason = check_result
        else:
            # 兼容旧格式
            can_review = check_result
            reason = "无法评价该订单"

        return JsonResponse({
            'status': 'success',
            'data': {
                'can_review': can_review,
                'reason': reason,
                'oid': oid,
                'reviewer_uid': reviewer_uid
            }
        })

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的订单ID或用户ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'检查评价权限失败: {str(e)}'
        }, status=500)
