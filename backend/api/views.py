from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework.decorators import api_view
from rest_framework.response import Response
import json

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
    """测试登录接口"""
    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        # 简单的测试验证
        if username == 'test' and password == '123456':
            return Response({
                'status': 'success',
                'message': '登录成功',
                'data': {
                    'user': {
                        'id': 1,
                        'username': 'test',
                        'email': 'test@buaa.edu.cn',
                        'avatar': '/static/images/avatar.jpg'
                    },
                    'token': 'test_token_123456'
                }
            })
        else:
            return Response({
                'status': 'error',
                'message': '用户名或密码错误'
            }, status=400)
            
    except Exception as e:
        return Response({
            'status': 'error',
            'message': '请求格式错误'
        }, status=400)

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