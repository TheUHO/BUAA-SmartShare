"""
Items 应用的视图模块
"""

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
import decimal
import datetime
from . import db
from smartshare_backend.db_manager import db_manager
import traceback


def serialize_item_data(items):
    """序列化物品数据，处理Decimal和datetime类型"""
    if not items:
        return []

    serialized_items = []
    for item in items:
        serialized_item = {}
        for key, value in item.items():
            if isinstance(value, decimal.Decimal):
                serialized_item[key] = float(value)
            elif isinstance(value, datetime.datetime):
                serialized_item[key] = value.isoformat()
            elif isinstance(value, datetime.date):
                serialized_item[key] = value.isoformat()
            else:
                serialized_item[key] = value
        serialized_items.append(serialized_item)

    return serialized_items


def health_check(request):
    """健康检查"""
    return JsonResponse({'status': 'ok', 'service': 'items'})


@require_http_methods(["GET"])
def list_items(request):
    """获取物品列表"""
    try:
        # 获取查询参数
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))
        # 支持驼峰和下划线两种命名方式
        sort_by = request.GET.get('sortBy') or request.GET.get('sort_by', 'created_at')
        sort_order = request.GET.get('sortOrder') or request.GET.get('sort_order', 'desc')

        # 构建过滤条件
        filters = {}

        if request.GET.get('cid'):
            filters['cid'] = int(request.GET.get('cid'))

        if request.GET.get('campus'):
            filters['campus'] = request.GET.get('campus')

        if request.GET.get('status'):
            filters['status'] = request.GET.get('status')

        if request.GET.get('owner_uid'):
            filters['owner_uid'] = int(request.GET.get('owner_uid'))

        if request.GET.get('min_rent'):
            filters['min_rent'] = float(request.GET.get('min_rent'))

        if request.GET.get('max_rent'):
            filters['max_rent'] = float(request.GET.get('max_rent'))

        if request.GET.get('search'):
            filters['search'] = request.GET.get('search')

        # 获取物品列表
        items = db.list_items(limit=limit, offset=offset, filters=filters,
                              sort_by=sort_by, sort_order=sort_order)

        # 获取总数
        total = db.count_items(filters=filters)

        # 序列化数据
        serialized_items = serialize_item_data(items)

        return JsonResponse({
            'status': 'success',
            'data': serialized_items,
            'total': total,
            'count': len(serialized_items)
        })

    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取物品列表失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_item(request, iid):
    """根据ID获取物品详情"""
    try:
        iid = int(iid)
        item = db.get_item_by_id(iid)

        if item:
            # 增加浏览次数
            db.increment_view_count(iid)

            # 序列化单个物品数据
            serialized_item = serialize_item_data([item])[0] if item else None

            return JsonResponse({
                'status': 'success',
                'data': serialized_item
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '物品不存在'
            }, status=404)

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的物品ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取物品失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def create_item(request):
    """创建新物品"""
    try:
        data = json.loads(request.body)

        # 验证必需字段
        required_fields = ['owner_uid', 'cid', 'title', 'campus', 'daily_rent', 'deposit']
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'status': 'error',
                    'message': f'缺少必需字段: {field}'
                }, status=400)

        # 创建物品
        item_id = db.create_item(
            owner_uid=data['owner_uid'],
            cid=data['cid'],
            title=data['title'],
            description=data.get('description', ''),
            campus=data['campus'],
            location=data.get('location', ''),
            daily_rent=data['daily_rent'],
            deposit=data['deposit'],
            image_urls=data.get('image_urls', [])
        )

        if item_id:
            # 获取创建的物品信息
            item = db.get_item_by_id(item_id)
            return JsonResponse({
                'status': 'success',
                'message': '物品创建成功',
                'data': item
            }, status=201)
        else:
            return JsonResponse({
                'status': 'error',
                'message': '创建物品失败'
            }, status=500)

    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'创建物品失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["PUT"])
@csrf_exempt
@require_http_methods(["PUT", "POST"])
def update_item(request, iid):
    """更新物品信息"""
    try:
        iid = int(iid)
        data = json.loads(request.body)

        print(f"更新物品请求: ID={iid}, 数据={data}")

        # 检查物品是否存在
        existing_item = db.get_item_by_id(iid)
        if not existing_item:
            return JsonResponse({
                'status': 'error',
                'message': '物品不存在'
            }, status=404)

        print(f"找到现有物品: {existing_item}")

        # 更新物品
        success = db.update_item(iid, data)

        if success:
            # 获取更新后的物品信息
            item = db.get_item_by_id(iid)
            return JsonResponse({
                'status': 'success',
                'message': '物品更新成功',
                'data': item
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '更新物品失败'
            }, status=500)

    except ValueError as e:
        print(f"ValueError: {e}")
        return JsonResponse({
            'status': 'error',
            'message': '无效的物品ID'
        }, status=400)
    except json.JSONDecodeError as e:
        print(f"JSON解码错误: {e}")
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        print(f"更新物品异常: {e}")
        import traceback
        traceback.print_exc()
        return JsonResponse({
            'status': 'error',
            'message': f'更新物品失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_item(request, iid):
    """删除物品（软删除）"""
    try:
        iid = int(iid)

        # 检查物品是否存在
        existing = db.get_item_by_id(iid)
        if not existing:
            return JsonResponse({
                'status': 'error',
                'message': '物品不存在'
            }, status=404)

        # 执行软删除：直接使用 db_manager 执行更新并捕获受影响行数
        try:
            sql = "UPDATE items SET status = 'removed' WHERE iid = %s"
            rowcount = db_manager.execute_update(sql, (iid,))
        except Exception as inner_e:
            traceback.print_exc()
            return JsonResponse({
                'status': 'error',
                'message': f'删除物品失败: {str(inner_e)}'
            }, status=500)

        if rowcount and rowcount > 0:
            return JsonResponse({
                'status': 'success',
                'message': '物品删除成功'
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '删除物品失败'
            }, status=500)

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的物品ID'
        }, status=400)
    except Exception as e:
        traceback.print_exc()
        return JsonResponse({
            'status': 'error',
            'message': f'删除物品失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_items_by_category(request, cid):
    """根据分类获取物品列表"""
    try:
        cid = int(cid)
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))

        items = db.get_items_by_category(cid, limit=limit, offset=offset)

        return JsonResponse({
            'status': 'success',
            'data': items,
            'count': len(items)
        })

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的分类ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取分类物品失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_items_by_owner(request, owner_uid):
    """根据所有者获取物品列表"""
    try:
        owner_uid = int(owner_uid)
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))
        status = request.GET.get('status')

        items = db.get_items_by_owner(owner_uid, limit=limit, offset=offset, status=status)
        total = db.count_items(filters={'owner_uid': owner_uid, 'status': status})

        return JsonResponse({
            'status': 'success',
            'data': items,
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
            'message': f'获取用户物品失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def update_item_rating(request, iid):
    """更新物品评分"""
    try:
        iid = int(iid)

        # 检查物品是否存在
        if not db.get_item_by_id(iid):
            return JsonResponse({
                'status': 'error',
                'message': '物品不存在'
            }, status=404)

        # 更新评分
        success = db.update_rating(iid)

        if success:
            # 获取更新后的物品信息
            item = db.get_item_by_id(iid)
            return JsonResponse({
                'status': 'success',
                'message': '评分更新成功',
                'data': {
                    'iid': iid,
                    'avg_rating': item.get('avg_rating', 0.00)
                }
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '更新评分失败'
            }, status=500)

    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的物品ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
                'status': 'error',
                'message': f'更新评分失败: {str(e)}'
            }, status=500)


# ==========================================
# 收藏功能视图
# ==========================================

@require_http_methods(["GET"])
def get_favorites(request):
    """
    获取用户的收藏列表
    """
    try:
        # 从请求头或参数获取用户ID
        user_uid = request.GET.get('uid') or request.GET.get('user_uid')

        if not user_uid:
            return JsonResponse({
                'status': 'error',
                'message': '缺少用户ID'
            }, status=400)

        user_uid = int(user_uid)
        limit = int(request.GET.get('limit', 50))
        offset = int(request.GET.get('offset', 0))

        favorites = db.get_user_favorites(user_uid, limit, offset)
        total = db.count_user_favorites(user_uid)

        # 将后端字段映射为前端 Profile 页面期望的字段名
        serialized = []
        raw = serialize_item_data(favorites)
        for it in raw:
            # image_urls 可能是数组或 JSON 字符串，serialize_item_data 已处理为列表
            image_url = None
            if it.get('image_urls') and isinstance(it.get('image_urls'), (list, tuple)) and len(it.get('image_urls')) > 0:
                image_url = it.get('image_urls')[0]

            mapped = {
                'id': it.get('iid') or it.get('id'),
                'iid': it.get('iid'),
                'name': it.get('title') or it.get('iname') or it.get('name'),
                'daily_rent': it.get('daily_rent') or it.get('rent_price') or it.get('rent_price_day') or it.get('rent_price'),
                'daily_rent_display': float(it.get('daily_rent') or it.get('daily_rent_display') or 0),
                'image_url': image_url,
                'status': it.get('status'),
                'owner_uid': it.get('owner_uid'),
                'owner_name': it.get('owner_name') or it.get('owner')
            }
            serialized.append(mapped)

        return JsonResponse({
            'status': 'success',
            'data': serialized,
            'total': total
        })
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的参数'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取收藏失败: {str(e)}'
        }, status=500)


@require_http_methods(["POST"])
@csrf_exempt
def add_favorite(request, iid):
    """
    添加收藏
    """
    try:
        data = json.loads(request.body) if request.body else {}
        user_uid = data.get('uid') or request.GET.get('uid') or data.get('user_uid')

        if not user_uid:
            return JsonResponse({
                'status': 'error',
                'message': '缺少用户ID'
            }, status=400)

        user_uid = int(user_uid)

        # 检查物品是否存在
        item = db.get_item_by_id(iid)
        if not item:
            return JsonResponse({
                'status': 'error',
                'message': '物品不存在'
            }, status=404)

        # 添加收藏（已存储在 users.favorites 字段）
        success = db.add_favorite(user_uid, iid)

        if success:
            return JsonResponse({
                'status': 'success',
                'message': '收藏成功'
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '收藏失败'
            }, status=500)
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的参数'
        }, status=400)
    except Exception as e:
        print(f"收藏出错: {e}")
        traceback.print_exc()
        return JsonResponse({
            'status': 'error',
            'message': f'收藏失败: {str(e)}'
        }, status=500)


@require_http_methods(["DELETE"])
@csrf_exempt
def remove_favorite(request, iid):
    """
    移除收藏
    """
    try:
        data = json.loads(request.body) if request.body else {}
        user_uid = data.get('uid') or request.GET.get('uid') or data.get('user_uid')

        if not user_uid:
            return JsonResponse({
                'status': 'error',
                'message': '缺少用户ID'
            }, status=400)

        user_uid = int(user_uid)

        # 移除收藏
        success = db.remove_favorite(user_uid, iid)

        if success:
            return JsonResponse({
                'status': 'success',
                'message': '已取消收藏'
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '取消收藏失败'
            }, status=500)
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的参数'
        }, status=400)
    except Exception as e:
        print(f"取消收藏出错: {e}")
        traceback.print_exc()
        return JsonResponse({
            'status': 'error',
            'message': f'操作失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def check_favorite(request, iid):
    """
    检查是否已收藏
    """
    try:
        user_uid = request.GET.get('uid') or request.GET.get('user_uid')

        if not user_uid:
            return JsonResponse({
                'status': 'error',
                'message': '缺少用户ID'
            }, status=400)

        user_uid = int(user_uid)

        # 检查收藏状态
        is_favorited = db.check_favorite(user_uid, iid)

        return JsonResponse({
            'status': 'success',
            'data': {
                'is_favorited': is_favorited
            }
        })
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的参数'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'检查收藏失败: {str(e)}'
        }, status=500)
