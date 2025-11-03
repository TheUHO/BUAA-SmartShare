"""
Categories 应用的视图模块
"""

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from . import db


def health_check(request):
    """健康检查"""
    return JsonResponse({'status': 'ok', 'service': 'categories'})


@require_http_methods(["GET"])
def list_categories(request):
    """获取分类列表"""
    try:
        # 获取查询参数
        limit = int(request.GET.get('limit', 50))
        offset = int(request.GET.get('offset', 0))
        
        # 构建过滤条件
        filters = {}
        
        if 'parent_id' in request.GET:
            parent_id = request.GET.get('parent_id')
            if parent_id == 'null' or parent_id == '':
                filters['parent_id'] = None
            else:
                filters['parent_id'] = int(parent_id)
        
        if request.GET.get('is_active'):
            filters['is_active'] = request.GET.get('is_active').lower() == 'true'
        
        if request.GET.get('search'):
            filters['search'] = request.GET.get('search')
        
        # 获取分类列表
        categories = db.list_categories(limit=limit, offset=offset, filters=filters)
        
        return JsonResponse({
            'status': 'success',
            'data': categories,
            'count': len(categories)
        })
        
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取分类列表失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_category(request, cid):
    """根据ID获取分类详情"""
    try:
        cid = int(cid)
        category = db.get_category_by_id(cid)
        
        if category:
            return JsonResponse({
                'status': 'success',
                'data': category
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '分类不存在'
            }, status=404)
            
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的分类ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取分类失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def create_category(request):
    """创建新分类"""
    try:
        data = json.loads(request.body)
        
        # 验证必需字段
        if 'cname' not in data:
            return JsonResponse({
                'status': 'error',
                'message': '缺少必需字段: cname'
            }, status=400)
        
        # 创建分类
        category_id = db.create_category(
            cname=data['cname'],
            description=data.get('description'),
            parent_id=data.get('parent_id'),
            icon_url=data.get('icon_url'),
            sort_order=data.get('sort_order', 0)
        )
        
        if category_id:
            # 获取创建的分类信息
            category = db.get_category_by_id(category_id)
            return JsonResponse({
                'status': 'success',
                'message': '分类创建成功',
                'data': category
            }, status=201)
        else:
            return JsonResponse({
                'status': 'error',
                'message': '创建分类失败'
            }, status=500)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'创建分类失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["PUT"])
def update_category(request, cid):
    """更新分类信息"""
    try:
        cid = int(cid)
        data = json.loads(request.body)
        
        # 检查分类是否存在
        if not db.get_category_by_id(cid):
            return JsonResponse({
                'status': 'error',
                'message': '分类不存在'
            }, status=404)
        
        # 更新分类
        success = db.update_category(cid, data)
        
        if success:
            # 获取更新后的分类信息
            category = db.get_category_by_id(cid)
            return JsonResponse({
                'status': 'success',
                'message': '分类更新成功',
                'data': category
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '更新分类失败'
            }, status=500)
            
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的分类ID'
        }, status=400)
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'更新分类失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_category(request, cid):
    """删除分类（软删除）"""
    try:
        cid = int(cid)
        
        # 检查分类是否存在
        if not db.get_category_by_id(cid):
            return JsonResponse({
                'status': 'error',
                'message': '分类不存在'
            }, status=404)
        
        # 删除分类
        success = db.delete_category(cid)
        
        if success:
            return JsonResponse({
                'status': 'success',
                'message': '分类删除成功'
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '删除分类失败'
            }, status=500)
            
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的分类ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'删除分类失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_root_categories(request):
    """获取根分类列表"""
    try:
        categories = db.get_root_categories()
        
        return JsonResponse({
            'status': 'success',
            'data': categories,
            'count': len(categories)
        })
        
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取根分类失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_child_categories(request, parent_id):
    """获取指定分类的子分类"""
    try:
        parent_id = int(parent_id)
        categories = db.get_child_categories(parent_id)
        
        return JsonResponse({
            'status': 'success',
            'data': categories,
            'count': len(categories)
        })
        
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的父分类ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取子分类失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_category_tree(request):
    """获取分类树结构"""
    try:
        root_id = request.GET.get('root_id')
        if root_id:
            root_id = int(root_id)
        else:
            root_id = None
        
        tree = db.get_category_tree(root_id)
        
        return JsonResponse({
            'status': 'success',
            'data': tree
        })
        
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的根分类ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取分类树失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_category_path(request, cid):
    """获取分类的完整路径"""
    try:
        cid = int(cid)
        path = db.get_category_path(cid)
        
        return JsonResponse({
            'status': 'success',
            'data': path
        })
        
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的分类ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取分类路径失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def move_category(request, cid):
    """移动分类到新的父分类下"""
    try:
        cid = int(cid)
        data = json.loads(request.body)
        
        new_parent_id = data.get('parent_id')
        
        # 检查分类是否存在
        if not db.get_category_by_id(cid):
            return JsonResponse({
                'status': 'error',
                'message': '分类不存在'
            }, status=404)
        
        # 移动分类
        success = db.move_category(cid, new_parent_id)
        
        if success:
            # 获取更新后的分类信息
            category = db.get_category_by_id(cid)
            return JsonResponse({
                'status': 'success',
                'message': '分类移动成功',
                'data': category
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '移动分类失败'
            }, status=500)
            
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的分类ID'
        }, status=400)
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'移动分类失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def reorder_categories(request):
    """批量调整分类排序"""
    try:
        data = json.loads(request.body)
        
        if 'orders' not in data:
            return JsonResponse({
                'status': 'error',
                'message': '缺少必需字段: orders'
            }, status=400)
        
        # 调整排序
        success = db.reorder_categories(data['orders'])
        
        if success:
            return JsonResponse({
                'status': 'success',
                'message': '分类排序调整成功'
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '调整分类排序失败'
            }, status=500)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'调整分类排序失败: {str(e)}'
        }, status=500)
