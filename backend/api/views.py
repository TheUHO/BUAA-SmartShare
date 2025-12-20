from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework.decorators import api_view
from rest_framework.response import Response
import json
import logging

logger = logging.getLogger(__name__)

@api_view(['GET'])
def api_status(request):
    """API状态检查接口"""
    return Response({
        'status': 'success',
        'message': '后端API连接正常',
        'timestamp': '2024-01-01 12:00:00'
    })

@api_view(['GET'])
def test_items(request):
    """测试物品列表接口"""
    mock_items = [
        {
            'id': 1,
            'name': '二手iPhone 14',
            'price': 5999.00,
            'category': '电子产品',
            'condition': '九成新',
            'location': '北京市海淀区',
            'seller': '张同学',
            'images': ['/static/images/iphone.jpg'],
            'created_at': '2024-01-01 10:00:00'
        },
        {
            'id': 2,
            'name': '大学教材 高等数学',
            'price': 25.00,
            'category': '图书教材',
            'condition': '八成新',
            'location': '北京市海淀区',
            'seller': '李同学',
            'images': ['/static/images/book.jpg'],
            'created_at': '2024-01-01 11:00:00'
        }
    ]

    return Response({
        'status': 'success',
        'data': {
            'items': mock_items,
            'total': len(mock_items)
        }
    })

@api_view(['POST'])
def test_login(request):
    """用户登录接口 - 连接真实数据库"""
    try:
        data = json.loads(request.body)
        username = data.get('username', '').strip()
        password = data.get('password', '').strip()

        if not username or not password:
            return Response({
                'status': 'error',
                'message': '用户名和密码不能为空'
            }, status=400)

        # 导入用户数据库模块
        from users.db import verify_user_credentials

        # 验证用户凭据
        user_info = verify_user_credentials(username, password)

        if user_info:
            # 检查用户是否被封禁
            if not user_info.get('is_active', True):
                return Response({
                    'status': 'error',
                    'message': '您的账户已被封禁，请联系管理员'
                }, status=403)

            # 登录成功，生成token
            import time
            token = f"token_{user_info['uid']}_{int(time.time())}"

            # 转换 Decimal 类型为 float（JSON序列化兼容）
            if 'coin' in user_info and user_info['coin']:
                user_info['coin'] = float(user_info['coin'])

            return Response({
                'status': 'success',
                'message': '登录成功',
                'data': {
                    'user': {
                        'uid': user_info['uid'],
                        'username': user_info['username'],
                        'email': user_info['email'],
                        'role': user_info['role'],
                        'credit_score': user_info['credit_score'],
                        'coin': user_info.get('coin', 0),
                        'avatar_url': user_info.get('avatar_url'),
                        'created_at': user_info['created_at'].isoformat() if user_info.get('created_at') else None
                    },
                    'token': token
                }
            })
        else:
            return Response({
                'status': 'error',
                'message': '用户名或密码错误'
            }, status=400)

    except Exception as e:
        logger.error(f"登录API错误: {e}")
        return Response({
            'status': 'error',
            'message': '服务器内部错误'
        }, status=500)

@api_view(['GET'])
def test_user_info(request):
    """测试用户信息接口"""
    mock_user = {
        'id': 1,
        'username': 'test',
        'email': 'test@buaa.edu.cn',
        'phone': '138****5678',
        'real_name': '测试用户',
        'student_id': '2021****',
        'avatar': '/static/images/avatar.jpg',
        'credit_score': 85,
        'total_trades': 12,
        'successful_trades': 11,
        'member_since': '2023-09-01',
        'last_login': '2024-01-01 12:00:00'
    }

    return Response({
        'status': 'success',
        'data': mock_user
    })

@api_view(['GET'])
def test_categories(request):
    """测试分类接口"""
    # 基于用户提供的真实分类数据
    mock_categories = [
        {'cid': 1, 'cname': '数码产品', 'description': '手机、电脑、相机、平板等数码设备'},
        {'cid': 2, 'cname': '生活电器', 'description': '小家电、厨房用品等'},
        {'cid': 3, 'cname': '运动器材', 'description': '健身器材、球类、户外用品等'},
        {'cid': 4, 'cname': '学习用品', 'description': '书籍、文具、实验设备等'},
        {'cid': 5, 'cname': '交通工具', 'description': '自行车、电动车等'},
        {'cid': 6, 'cname': '其他', 'description': '其他类型物品'}
    ]

    return Response({
        'status': 'success',
        'data': mock_categories,
        'count': len(mock_categories)
    })

@api_view(['GET'])
def test_items(request):
    """测试物品接口 - 使用真实数据库数据"""
    try:
        from items import db as items_db

        # 获取查询参数
        limit = int(request.GET.get('limit', 20))
        offset = int(request.GET.get('offset', 0))
        search = request.GET.get('search', '')
        cid = request.GET.get('cid')

        # 构建过滤条件
        filters = {}
        if search:
            filters['search'] = search
        if cid:
            filters['cid'] = int(cid)

        # 获取物品数据
        items = items_db.list_items(limit=limit, offset=offset, filters=filters)

        # 序列化数据
        from items.views import serialize_item_data
        serialized_items = serialize_item_data(items)

        return Response({
            'status': 'success',
            'data': serialized_items,
            'count': len(serialized_items),
            'debug': {
                'limit': limit,
                'offset': offset,
                'search': search,
                'cid': cid,
                'filters': filters
            }
        })

    except Exception as e:
        import traceback
        return Response({
            'status': 'error',
            'message': f'获取物品失败: {str(e)}',
            'debug': {
                'traceback': traceback.format_exc()
            }
        }, status=500)