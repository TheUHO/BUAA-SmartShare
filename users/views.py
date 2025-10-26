from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
import json

from . import db as user_db

# Create your views here.


def health(request):
	return JsonResponse({'status': 'ok'})


def list_users(request):
	if request.method != 'GET':
		return JsonResponse({'error': 'Method not allowed'}, status=405)
	params = request.GET
	limit = int(params.get('limit', 50))
	offset = int(params.get('offset', 0))
	users = user_db.list_users(limit=limit, offset=offset)
	return JsonResponse({'users': users})


def retrieve_user(request, uid):
	if request.method != 'GET':
		return JsonResponse({'error': 'Method not allowed'}, status=405)
	user = user_db.get_user_by_id(int(uid))
	if not user:
		return JsonResponse({'error': 'User not found'}, status=404)
	return JsonResponse(user)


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
	if request.method not in ('PUT', 'PATCH'):
		return JsonResponse({'error': 'Method not allowed'}, status=405)
	try:
		payload = json.loads(request.body.decode('utf-8'))
	except Exception:
		return JsonResponse({'error': 'Invalid JSON'}, status=400)
	success = user_db.update_user(int(uid), payload)
	if success:
		return JsonResponse({'status': 'ok'})
	return JsonResponse({'error': 'Update failed'}, status=500)


@csrf_exempt
def delete_user_view(request, uid):
	if request.method != 'DELETE':
		return JsonResponse({'error': 'Method not allowed'}, status=405)
	success = user_db.delete_user(int(uid))
	if success:
		return JsonResponse({'status': 'deleted'})
	return JsonResponse({'error': 'Delete failed'}, status=500)
