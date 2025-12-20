from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
import json

from . import db as user_db
import json

# Create your views here.


def health(request):
	return JsonResponse({'status': 'ok'})


def list_users(request):
	if request.method != 'GET':
		return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)
	params = request.GET
	limit = int(params.get('limit', 50))
	offset = int(params.get('offset', 0))
	users = user_db.list_users(limit=limit, offset=offset)
	total = user_db.count_users()
	return JsonResponse({
		'status': 'success',
		'data': users,
		'total': total
	})


def retrieve_user(request, uid):
	if request.method != 'GET':
		return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)
	user = user_db.get_user_by_id(int(uid))
	if not user:
		return JsonResponse({'status': 'error', 'message': 'User not found'}, status=404)
	return JsonResponse({
		'status': 'success',
		'data': user
	})


@csrf_exempt
def create_user_view(request):
	if request.method != 'POST':
		return JsonResponse({'error': 'Method not allowed'}, status=405)
	try:
		payload = json.loads(request.body.decode('utf-8'))
	except Exception:
		return JsonResponse({'error': 'Invalid JSON'}, status=400)
	username = payload.get('username')
	email = payload.get('email')
	password_hash = payload.get('password_hash', 'pwd_placeholder')
	if not username or not email:
		return JsonResponse({'error': 'username and email required'}, status=400)
	uid = user_db.create_user(username, email, password_hash)
	if uid > 0:
		return JsonResponse({'uid': uid}, status=201)
	return JsonResponse({'error': 'Create failed'}, status=500)


@csrf_exempt
def update_user_view(request, uid):
	"""更新用户信息"""
	if request.method != 'PUT':
		return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)
	try:
		payload = json.loads(request.body.decode('utf-8'))
	except Exception as e:
		return JsonResponse({'status': 'error', 'message': f'Invalid JSON: {str(e)}'}, status=400)

	try:
		uid = int(uid)
		# 获取用户是否存在
		user = user_db.get_user_by_id(uid)
		if not user:
			return JsonResponse({'status': 'error', 'message': 'User not found'}, status=404)

		# 准备更新数据（只允许更新特定字段）
		allowed_fields = {'username', 'email', 'phone', 'avatar_url', 'coin', 'credit_score', 'student_id', 'is_active', 'role'}
		updates = {}
		for key, value in payload.items():
			if key in allowed_fields:
				updates[key] = value

		if not updates:
			return JsonResponse({'status': 'error', 'message': 'No valid fields to update'}, status=400)

		# 执行更新
		success = user_db.update_user(uid, updates)

		if success:
			# 返回更新后的用户信息
			updated_user = user_db.get_user_by_id(uid)
			return JsonResponse({
				'status': 'success',
				'message': '用户信息更新成功',
				'data': updated_user
			})
		else:
			return JsonResponse({'status': 'error', 'message': 'Update failed'}, status=500)

	except ValueError as e:
		return JsonResponse({'status': 'error', 'message': f'Invalid user ID: {str(e)}'}, status=400)
	except Exception as e:
		return JsonResponse({'status': 'error', 'message': f'Update failed: {str(e)}'}, status=500)


@csrf_exempt
def delete_user_view(request, uid):
	"""删除用户"""
	if request.method != 'DELETE':
		return JsonResponse({'error': 'Method not allowed'}, status=405)
	try:
		uid = int(uid)
		user = user_db.get_user_by_id(uid)
		if not user:
			return JsonResponse({'error': 'User not found'}, status=404)

		success = user_db.delete_user(uid)
		if success:
			return JsonResponse({'status': 'success', 'message': 'User deleted'})
		else:
			return JsonResponse({'status': 'error', 'message': 'Delete failed'}, status=500)

	except ValueError:
		return JsonResponse({'error': 'Invalid user ID'}, status=400)
	except Exception as e:
		return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


@csrf_exempt
def delete_user_view(request, uid):
	if request.method != 'DELETE':
		return JsonResponse({'error': 'Method not allowed'}, status=405)
	success = user_db.delete_user(int(uid))
	if success:
		return JsonResponse({'status': 'deleted'})
	return JsonResponse({'error': 'Delete failed'}, status=500)


@csrf_exempt
def update_privacy_view(request, uid):
	"""更新用户隐私设置，POST /users/<uid>/privacy/"""
	if request.method != 'POST':
		return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)
	try:
		payload = json.loads(request.body.decode('utf-8'))
	except Exception:
		return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)

	try:
		uid = int(uid)
		user = user_db.get_user_by_id(uid)
		if not user:
			return JsonResponse({'status': 'error', 'message': 'User not found'}, status=404)

		# 只接受特定隐私字段
		allowed = {'allowViewItems', 'allowMessage', 'showRating'}
		privacy = {k: bool(v) for k, v in payload.items() if k in allowed}

		if not privacy:
			return JsonResponse({'status': 'error', 'message': 'No valid privacy fields'}, status=400)

		success = user_db.update_privacy(uid, privacy)
		if success:
			return JsonResponse({'status': 'success', 'message': '隐私设置已保存', 'data': privacy})
		return JsonResponse({'status': 'error', 'message': '保存隐私设置失败'}, status=500)

	except ValueError:
		return JsonResponse({'status': 'error', 'message': 'Invalid user ID'}, status=400)
	except Exception as e:
		return JsonResponse({'status': 'error', 'message': f'保存失败: {str(e)}'}, status=500)


@csrf_exempt
def change_password_view(request, uid):
	"""修改用户密码，POST /users/<uid>/change-password/"""
	if request.method != 'POST':
		return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)

	try:
		# 打印调试信息
		print(f"Request body: {request.body}")
		payload = json.loads(request.body.decode('utf-8'))
		print(f"Parsed payload: {payload}")
	except Exception as e:
		print(f"JSON解析错误: {e}")
		return JsonResponse({'status': 'error', 'message': f'Invalid JSON: {str(e)}'}, status=400)

	try:
		uid = int(uid)
		old_password = payload.get('old_password')
		new_password = payload.get('new_password')

		print(f"DEBUG: uid={uid}, old_password='{old_password}', new_password='{new_password}'")

		if not old_password or not new_password:
			print("DEBUG: 密码为空验证失败")
			return JsonResponse({'status': 'error', 'message': '原密码和新密码不能为空'}, status=400)

		# 验证新密码长度
		if len(new_password) < 6:
			print(f"DEBUG: 新密码长度验证失败: {len(new_password)} < 6")
			return JsonResponse({'status': 'error', 'message': '新密码长度不能少于6位'}, status=400)

		print("DEBUG: 开始调用数据库层修改密码")
		# 调用数据库层修改密码
		success = user_db.change_password(uid, old_password, new_password)
		print(f"DEBUG: 数据库层返回结果: {success}")

		if success:
			return JsonResponse({'status': 'success', 'message': '密码修改成功'})
		elif success is False:
			print("DEBUG: 原密码错误")
			return JsonResponse({'status': 'error', 'message': '原密码错误'}, status=400)
		else:
			print("DEBUG: 修改密码失败")
			return JsonResponse({'status': 'error', 'message': '修改密码失败'}, status=500)

	except ValueError as e:
		print(f"DEBUG: ValueError: {e}")
		return JsonResponse({'status': 'error', 'message': 'Invalid user ID'}, status=400)
	except Exception as e:
		print(f"DEBUG: Exception: {e}")
		return JsonResponse({'status': 'error', 'message': f'修改密码失败: {str(e)}'}, status=500)
