#!/usr/bin/env python3
"""
简单的API测试脚本
"""

import os
import sys
import subprocess
import time
import urllib.request
import json

def test_apis():
    """测试API端点"""
    print("测试API端点...")
    
    # 启动Django服务器
    print("启动Django服务器...")
    
    # 使用子进程启动服务器
    server_proc = subprocess.Popen([
        sys.executable, 'manage.py', 'runserver', '8000'
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    # 等待服务器启动
    time.sleep(5)
    
    try:
        # 测试API端点
        endpoints = [
            'http://localhost:8000/api/users/health/',
            'http://localhost:8000/api/items/health/',
            'http://localhost:8000/api/categories/health/',
            'http://localhost:8000/api/orders/health/',
        ]
        
        for endpoint in endpoints:
            try:
                with urllib.request.urlopen(endpoint, timeout=5) as response:
                    data = json.loads(response.read().decode())
                    print(f"✅ {endpoint}: {data}")
            except Exception as e:
                print(f"❌ {endpoint}: {e}")
        
        # 测试数据API
        try:
            with urllib.request.urlopen('http://localhost:8000/api/items/?limit=3', timeout=5) as response:
                data = json.loads(response.read().decode())
                print(f"✅ 物品列表API: 返回 {data.get('count', 0)} 个物品")
        except Exception as e:
            print(f"❌ 物品列表API: {e}")
                
    finally:
        # 停止服务器
        server_proc.terminate()
        server_proc.wait()
        print("服务器已停止")

if __name__ == "__main__":
    print("SmartShare API 测试")
    print("=" * 40)
    
    # 设置Django环境
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartshare_backend.settings')
    
    # 切换到项目目录
    os.chdir('/Users/fdjask1/Documents/BUAA/DB/BUAA-SmartShare')
    
    test_apis()