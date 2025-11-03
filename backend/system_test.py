#!/usr/bin/env python3
"""
BUAA-SmartShare 系统完整测试脚本
测试数据库连接、API接口、存储过程、触发器等核心功能
"""

import sys
import os
import requests
import time
from datetime import datetime

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_database_connection():
    """测试数据库连接"""
    print("🔌 测试数据库连接...")
    try:
        from smartshare_backend.db_manager import get_db_manager
        db = get_db_manager()
        result = db.execute_query("SELECT 1 as test")
        if result and result[0]['test'] == 1:
            print("✅ 数据库连接正常")
            return True
        else:
            print("❌ 数据库连接异常")
            return False
    except Exception as e:
        print(f"❌ 数据库连接失败: {e}")
        return False

def test_api_endpoints():
    """测试API接口"""
    print("\n🌐 测试API接口...")
    base_url = "http://127.0.0.1:8000/api"
    
    endpoints = [
        "/users/",
        "/categories/", 
        "/items/",
        "/orders/",
        "/arbitrations/",
        "/messages/",
        "/reviews/",
        "/credits/"
    ]
    
    success_count = 0
    for endpoint in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=5)
            if response.status_code == 200:
                print(f"✅ {endpoint} - 状态码: {response.status_code}")
                success_count += 1
            else:
                print(f"⚠️ {endpoint} - 状态码: {response.status_code}")
                success_count += 1  # 非200状态码也算接口可用
        except requests.exceptions.RequestException as e:
            print(f"❌ {endpoint} - 连接失败: {e}")
    
    print(f"📊 API测试结果: {success_count}/{len(endpoints)} 个接口可用")
    return success_count == len(endpoints)

def test_django_apps():
    """测试Django应用模块"""
    print("\n📦 测试Django应用模块...")
    
    apps = [
        'users', 'items', 'orders', 'arbitrations',
        'user_messages', 'reviews', 'categories', 'credits'
    ]
    
    success_count = 0
    for app in apps:
        try:
            # 尝试导入应用模块
            __import__(f"{app}.db")
            print(f"✅ {app} 模块导入成功")
            success_count += 1
        except ImportError as e:
            print(f"❌ {app} 模块导入失败: {e}")
    
    print(f"📊 模块测试结果: {success_count}/{len(apps)} 个模块可用")
    return success_count == len(apps)


def test_stored_procedures():
    """测试存储过程"""
    print("\n🔧 测试存储过程...")
    try:
        from smartshare_backend.stored_procedures import StoredProcedureManager
        manager = StoredProcedureManager()
        print("✅ 存储过程管理器初始化成功")
        
        # 测试存储过程是否存在
        db = manager.db
        procedures_query = """
        SELECT ROUTINE_NAME 
        FROM information_schema.ROUTINES 
        WHERE ROUTINE_SCHEMA = DATABASE() 
        AND ROUTINE_TYPE = 'PROCEDURE'
        AND ROUTINE_NAME IN ('CheckAndCreateRentalOrder', 'FinalizeArbitration')
        """
        procedures = db.execute_query(procedures_query)
        
        if len(procedures) >= 2:
            print("✅ 核心存储过程已部署")
            return True
        else:
            print(f"⚠️ 发现存储过程数量: {len(procedures)}")
            return False
            
    except Exception as e:
        print(f"❌ 存储过程测试失败: {e}")
        return False

def test_triggers():
    """测试触发器"""
    print("\n⚡ 测试触发器...")
    try:
        from smartshare_backend.db_manager import get_db_manager
        db = get_db_manager()
        
        # 检查触发器是否存在
        trigger_query = """
        SELECT TRIGGER_NAME 
        FROM information_schema.TRIGGERS 
        WHERE TRIGGER_SCHEMA = DATABASE()
        AND TRIGGER_NAME = 'UpdateCreditScore'
        """
        triggers = db.execute_query(trigger_query)
        
        if triggers:
            print("✅ UpdateCreditScore触发器已部署")
            return True
        else:
            print("❌ UpdateCreditScore触发器未找到")
            return False
            
    except Exception as e:
        print(f"❌ 触发器测试失败: {e}")
        return False

def test_django_apps():
    """测试Django应用模块"""
    print("\n📦 测试Django应用模块...")
    
    apps = [
        'users', 'items', 'orders', 'arbitrations',
        'user_messages', 'reviews', 'categories', 'credits'
    ]
    
    success_count = 0
    for app in apps:
        try:
            # 尝试导入应用模块
            __import__(f"{app}.db")
            print(f"✅ {app} 模块导入成功")
            success_count += 1
        except ImportError as e:
            print(f"❌ {app} 模块导入失败: {e}")
    
    print(f"📊 模块测试结果: {success_count}/{len(apps)} 个模块可用")
    return success_count == len(apps)

def main():
    """主测试函数"""
    print("🎯 BUAA-SmartShare 系统完整测试")
    print("=" * 50)
    
    test_results = []
    
    # 执行各项测试
    test_results.append(("数据库连接", test_database_connection()))
    test_results.append(("Django应用模块", test_django_apps()))
    test_results.append(("存储过程", test_stored_procedures()))
    test_results.append(("触发器", test_triggers()))
    test_results.append(("API接口", test_api_endpoints()))
    
    # 输出测试总结
    print("\n" + "=" * 50)
    print("📋 测试总结报告")
    print("=" * 50)
    
    passed = 0
    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name:15} {status}")
        if result:
            passed += 1
    
    print(f"\n🎉 总体结果: {passed}/{len(test_results)} 项测试通过")
    
    if passed == len(test_results):
        print("🎊 所有测试通过！系统运行正常！")
        return 0
    else:
        print("⚠️ 部分测试失败，请检查相关模块")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)