"""
文件上传相关的视图
"""

import os
import uuid
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.conf import settings


@csrf_exempt
@require_http_methods(["POST"])
def upload_image(request):
    """上传图片"""
    try:
        if 'image' not in request.FILES:
            return JsonResponse({
                'status': 'error',
                'message': '没有选择文件'
            }, status=400)
        
        image_file = request.FILES['image']
        
        # 检查文件类型
        allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp']
        if image_file.content_type not in allowed_types:
            return JsonResponse({
                'status': 'error',
                'message': '不支持的文件类型，请上传 JPG、PNG、GIF 或 WebP 格式的图片'
            }, status=400)
        
        # 检查文件大小 (最大5MB)
        max_size = 5 * 1024 * 1024  # 5MB
        if image_file.size > max_size:
            return JsonResponse({
                'status': 'error',
                'message': '文件太大，请上传小于5MB的图片'
            }, status=400)
        
        # 生成唯一文件名
        file_ext = image_file.name.split('.')[-1].lower()
        filename = f"{uuid.uuid4().hex}.{file_ext}"
        
        # 创建保存路径
        save_path = os.path.join('images', filename)
        
        # 保存文件
        saved_path = default_storage.save(save_path, ContentFile(image_file.read()))
        
        # 生成访问URL
        file_url = request.build_absolute_uri(settings.MEDIA_URL + saved_path)
        
        return JsonResponse({
            'status': 'success',
            'data': {
                'filename': filename,
                'url': file_url,
                'size': image_file.size
            },
            'message': '图片上传成功'
        })
        
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'上传失败: {str(e)}'
        }, status=500)


def health_check(request):
    """健康检查"""
    return JsonResponse({'status': 'ok', 'service': 'upload'})