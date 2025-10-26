"""
Arbitrations 应用的视图模块
"""

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from . import db


def health_check(request):
    """健康检查"""
    return JsonResponse({'status': 'ok', 'service': 'arbitrations'})


@require_http_methods(["GET"])
def list_arbitrations(request):
    """获取仲裁列表"""
    try:
        # 获取查询参数
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))
        
        # 构建过滤条件
        filters = {}
        
        if request.GET.get('status'):
            filters['status'] = request.GET.get('status')
        
        if request.GET.get('complainant_uid'):
            filters['complainant_uid'] = int(request.GET.get('complainant_uid'))
        
        if request.GET.get('respondent_uid'):
            filters['respondent_uid'] = int(request.GET.get('respondent_uid'))
        
        if request.GET.get('arbitrator_uid'):
            filters['arbitrator_uid'] = int(request.GET.get('arbitrator_uid'))
        
        if request.GET.get('order_id'):
            filters['order_id'] = int(request.GET.get('order_id'))
        
        if request.GET.get('start_date'):
            filters['start_date'] = request.GET.get('start_date')
        
        if request.GET.get('end_date'):
            filters['end_date'] = request.GET.get('end_date')
        
        # 获取仲裁列表
        arbitrations = db.list_arbitrations(limit=limit, offset=offset, filters=filters)
        
        return JsonResponse({
            'status': 'success',
            'data': arbitrations,
            'count': len(arbitrations)
        })
        
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取仲裁列表失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_arbitration(request, arbitration_id):
    """根据ID获取仲裁详情"""
    try:
        arbitration_id = int(arbitration_id)
        arbitration = db.get_arbitration_by_id(arbitration_id)
        
        if arbitration:
            return JsonResponse({
                'status': 'success',
                'data': arbitration
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '仲裁不存在'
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
@require_http_methods(["POST"])
def create_arbitration(request):
    """创建仲裁申请"""
    try:
        data = json.loads(request.body)
        
        # 验证必需字段
        required_fields = ['order_id', 'complainant_uid', 'respondent_uid', 'complaint_reason']
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'status': 'error',
                    'message': f'缺少必需字段: {field}'
                }, status=400)
        
        # 检查是否可以创建仲裁
        can_create, message = db.check_can_create_arbitration(
            data['order_id'], 
            data['complainant_uid']
        )
        
        if not can_create:
            return JsonResponse({
                'status': 'error',
                'message': message
            }, status=400)
        
        # 创建仲裁申请
        arbitration_id = db.create_arbitration(
            order_id=data['order_id'],
            complainant_uid=data['complainant_uid'],
            respondent_uid=data['respondent_uid'],
            complaint_reason=data['complaint_reason'],
            description=data.get('description')
        )
        
        if arbitration_id:
            # 获取创建的仲裁信息
            arbitration = db.get_arbitration_by_id(arbitration_id)
            return JsonResponse({
                'status': 'success',
                'message': '仲裁申请创建成功',
                'data': arbitration
            }, status=201)
        else:
            return JsonResponse({
                'status': 'error',
                'message': '创建仲裁申请失败'
            }, status=500)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'创建仲裁申请失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["PUT"])
def assign_arbitrator(request, arbitration_id):
    """分配仲裁员"""
    try:
        arbitration_id = int(arbitration_id)
        data = json.loads(request.body)
        
        # 验证必需字段
        if 'arbitrator_uid' not in data:
            return JsonResponse({
                'status': 'error',
                'message': '缺少仲裁员ID'
            }, status=400)
        
        # 检查仲裁是否存在
        arbitration = db.get_arbitration_by_id(arbitration_id)
        if not arbitration:
            return JsonResponse({
                'status': 'error',
                'message': '仲裁不存在'
            }, status=404)
        
        # 检查仲裁状态
        if arbitration['status'] != 'pending':
            return JsonResponse({
                'status': 'error',
                'message': '仲裁状态不允许分配仲裁员'
            }, status=400)
        
        # 分配仲裁员
        success = db.assign_arbitrator(arbitration_id, data['arbitrator_uid'])
        
        if success:
            # 获取更新后的仲裁信息
            arbitration = db.get_arbitration_by_id(arbitration_id)
            return JsonResponse({
                'status': 'success',
                'message': '仲裁员分配成功',
                'data': arbitration
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '分配仲裁员失败'
            }, status=500)
            
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的仲裁ID'
        }, status=400)
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'分配仲裁员失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["PUT"])
def finalize_arbitration(request, arbitration_id):
    """完成仲裁（设置结果）"""
    try:
        arbitration_id = int(arbitration_id)
        data = json.loads(request.body)
        
        # 验证必需字段
        required_fields = ['arbitration_result', 'arbitration_details']
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'status': 'error',
                    'message': f'缺少必需字段: {field}'
                }, status=400)
        
        # 验证仲裁结果
        valid_results = ['complainant_wins', 'respondent_wins', 'compromise']
        if data['arbitration_result'] not in valid_results:
            return JsonResponse({
                'status': 'error',
                'message': f'无效的仲裁结果，必须是: {", ".join(valid_results)}'
            }, status=400)
        
        # 检查仲裁是否存在
        arbitration = db.get_arbitration_by_id(arbitration_id)
        if not arbitration:
            return JsonResponse({
                'status': 'error',
                'message': '仲裁不存在'
            }, status=404)
        
        # 检查仲裁状态
        if arbitration['status'] != 'processing':
            return JsonResponse({
                'status': 'error',
                'message': '仲裁状态不允许设置结果'
            }, status=400)
        
        # 完成仲裁
        success = db.finalize_arbitration(
            arbitration_id, 
            data['arbitration_result'], 
            data['arbitration_details']
        )
        
        if success:
            # 获取更新后的仲裁信息
            arbitration = db.get_arbitration_by_id(arbitration_id)
            return JsonResponse({
                'status': 'success',
                'message': '仲裁结果设置成功',
                'data': arbitration
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '设置仲裁结果失败'
            }, status=500)
            
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的仲裁ID'
        }, status=400)
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'完成仲裁失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["PUT"])
def update_arbitration_status(request, arbitration_id):
    """更新仲裁状态"""
    try:
        arbitration_id = int(arbitration_id)
        data = json.loads(request.body)
        
        # 验证必需字段
        if 'status' not in data:
            return JsonResponse({
                'status': 'error',
                'message': '缺少状态字段'
            }, status=400)
        
        # 更新状态
        success = db.update_arbitration_status(arbitration_id, data['status'])
        
        if success:
            # 获取更新后的仲裁信息
            arbitration = db.get_arbitration_by_id(arbitration_id)
            return JsonResponse({
                'status': 'success',
                'message': '仲裁状态更新成功',
                'data': arbitration
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '更新仲裁状态失败'
            }, status=500)
            
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的仲裁ID'
        }, status=400)
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的JSON数据'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'更新仲裁状态失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["DELETE"])
def cancel_arbitration(request, arbitration_id):
    """取消仲裁申请"""
    try:
        arbitration_id = int(arbitration_id)
        
        # 检查仲裁是否存在
        arbitration = db.get_arbitration_by_id(arbitration_id)
        if not arbitration:
            return JsonResponse({
                'status': 'error',
                'message': '仲裁不存在'
            }, status=404)
        
        # 检查是否可以取消
        if arbitration['status'] not in ['pending', 'processing']:
            return JsonResponse({
                'status': 'error',
                'message': '仲裁状态不允许取消'
            }, status=400)
        
        # 取消仲裁
        success = db.cancel_arbitration(arbitration_id)
        
        if success:
            return JsonResponse({
                'status': 'success',
                'message': '仲裁申请已取消'
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '取消仲裁申请失败'
            }, status=500)
            
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的仲裁ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'取消仲裁申请失败: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_arbitration(request, arbitration_id):
    """删除仲裁记录（管理员操作）"""
    try:
        arbitration_id = int(arbitration_id)
        
        # 检查仲裁是否存在
        if not db.get_arbitration_by_id(arbitration_id):
            return JsonResponse({
                'status': 'error',
                'message': '仲裁不存在'
            }, status=404)
        
        # 删除仲裁
        success = db.delete_arbitration(arbitration_id)
        
        if success:
            return JsonResponse({
                'status': 'success',
                'message': '仲裁记录删除成功'
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '删除仲裁记录失败'
            }, status=500)
            
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的仲裁ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'删除仲裁记录失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_arbitrations_by_order(request, order_id):
    """根据订单获取仲裁申请"""
    try:
        order_id = int(order_id)
        arbitrations = db.get_arbitrations_by_order(order_id)
        
        return JsonResponse({
            'status': 'success',
            'data': arbitrations,
            'count': len(arbitrations)
        })
        
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的订单ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取订单仲裁失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_user_arbitrations(request, uid):
    """获取用户相关的仲裁"""
    try:
        uid = int(uid)
        role = request.GET.get('role', 'all')  # 'complainant', 'respondent', 'arbitrator', 'all'
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))
        
        arbitrations = db.get_user_arbitrations(uid, role=role, limit=limit, offset=offset)
        
        return JsonResponse({
            'status': 'success',
            'data': arbitrations,
            'count': len(arbitrations)
        })
        
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的用户ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取用户仲裁失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_arbitration_statistics(request):
    """获取仲裁统计信息"""
    try:
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        
        statistics = db.get_arbitration_statistics(start_date=start_date, end_date=end_date)
        
        if statistics is not None:
            return JsonResponse({
                'status': 'success',
                'data': statistics
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': '获取统计信息失败'
            }, status=500)
            
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取仲裁统计失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_arbitrator_workload(request):
    """获取仲裁员工作负载"""
    try:
        arbitrator_uid = request.GET.get('arbitrator_uid')
        if arbitrator_uid:
            arbitrator_uid = int(arbitrator_uid)
        
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))
        
        workload = db.get_arbitrator_workload(
            arbitrator_uid=arbitrator_uid, 
            limit=limit, 
            offset=offset
        )
        
        return JsonResponse({
            'status': 'success',
            'data': workload,
            'count': len(workload)
        })
        
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的仲裁员ID'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取仲裁员工作负载失败: {str(e)}'
        }, status=500)


@require_http_methods(["GET"])
def get_recent_arbitrations(request):
    """获取最近的仲裁申请"""
    try:
        days = int(request.GET.get('days', 7))
        limit = int(request.GET.get('limit', 10))
        
        arbitrations = db.get_recent_arbitrations(days=days, limit=limit)
        
        return JsonResponse({
            'status': 'success',
            'data': arbitrations,
            'count': len(arbitrations)
        })
        
    except ValueError:
        return JsonResponse({
            'status': 'error',
            'message': '无效的参数'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'获取最近仲裁失败: {str(e)}'
        }, status=500)
