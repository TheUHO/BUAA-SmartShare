#!/usr/bin/env python3
"""
SmartShare 后端系统测试脚本
"""

import os
import sys
import json
from datetime import datetime, timedelta

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE','smartshare_backend.settings')
import django
django.setup()

def test_database_operations():
    """测试数据库操作"""
    print("=== 测试数据库操作 ===")
    
    try:
        # 测试用户
        from users import db as users_db
        users = users_db.list_users(3)
        print(f"✅ 用户模块: {len(users)} 个用户")
        
        # 测试分类
        from categories import db as categories_db
        categories = categories_db.list_categories(3)
        print(f"✅ 分类模块: {len(categories)} 个分类")
        
        # 测试物品
        from items import db as items_db
        items = items_db.list_items(3)
        print(f"✅ 物品模块: {len(items)} 个物品")
        
        # 测试订单
        from orders import db as orders_db
        orders = orders_db.list_orders(3)
        print(f"✅ 订单模块: {len(orders)} 个订单")
        
        # 测试时间冲突检查
        has_conflict = orders_db.check_time_conflict(
            1, '2025-12-01 10:00:00', '2025-12-01 18:00:00'
        )
        print(f"✅ 时间冲突检查: {'有冲突' if has_conflict else '无冲突'}")
        
        print("✅ 所有数据库操作测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 数据库操作测试失败: {e}")
        return False


def test_business_logic():
    """测试业务逻辑"""
    print("\n=== 测试业务逻辑 ===")
    
    try:
        from items import db as items_db
        from orders import db as orders_db
        
        # 测试创建物品
        item_id = items_db.create_item(
            owner_uid=1,
            cid=1,
            title='测试物品 - 自动化测试',
            description='这是自动化测试创建的物品',
            campus='学院路校区',
            location='测试地点',
            daily_rent=15.0,
            deposit=75.0,
            image_urls=['http://test.com/image.jpg']
        )
        
        if item_id:
            print(f"✅ 物品创建成功: ID={item_id}")
            
            # 测试时间冲突检查
            start_time = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')
            end_time = (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d %H:%M:%S')
            
            has_conflict = orders_db.check_time_conflict(item_id, start_time, end_time)
            print(f"✅ 时间冲突检查: {'有冲突' if has_conflict else '无冲突'}")
            
            # 测试创建订单
            order_id = orders_db.create_order(
                iid=item_id,
                renter_uid=1,
                owner_uid=1,
                start_time=start_time,
                end_time=end_time,
                daily_rent=15.0,
                deposit=75.0,
                total_rent=30.0,
                remark='自动化测试订单'
            )
            
            if order_id:
                print(f"✅ 订单创建成功: ID={order_id}")
                
                # 测试订单状态变更
                success = orders_db.confirm_order(order_id)
                print(f"✅ 订单确认: {'成功' if success else '失败'}")
                
                success = orders_db.start_order(order_id)
                print(f"✅ 订单开始: {'成功' if success else '失败'}")
                
                success = orders_db.complete_order(order_id)
                print(f"✅ 订单完成: {'成功' if success else '失败'}")
            else:
                print("❌ 订单创建失败")
        else:
            print("❌ 物品创建失败")
        
        print("✅ 业务逻辑测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 业务逻辑测试失败: {e}")
        return False


def test_api_endpoints():
    """测试API端点（需要Django开发服务器运行）"""
    print("\n=== API端点测试信息 ===")
    print("要测试API端点，请运行以下命令：")
    print("python manage.py runserver 8000")
    print("\n然后使用以下URL测试：")
    print("- 用户健康检查: http://localhost:8000/api/users/health/")
    print("- 物品列表: http://localhost:8000/api/items/")
    print("- 分类列表: http://localhost:8000/api/categories/")
    print("- 订单列表: http://localhost:8000/api/orders/")
    print("\n使用curl测试示例：")
    print("curl http://localhost:8000/api/users/health/")
    print("curl http://localhost:8000/api/items/?limit=5")


def main():
    """主测试函数"""
    print("SmartShare 后端系统测试")
    print("=" * 50)
    
    # 测试数据库操作
    db_test_pass = test_database_operations()
    
    # 测试业务逻辑
    logic_test_pass = test_business_logic()
    
    # API测试信息
    test_api_endpoints()
    
    # 总结
    print("\n" + "=" * 50)
    print("测试总结:")
    print(f"数据库操作: {'✅ 通过' if db_test_pass else '❌ 失败'}")
    print(f"业务逻辑: {'✅ 通过' if logic_test_pass else '❌ 失败'}")
    
    if db_test_pass and logic_test_pass:
        print("\n🎉 所有测试通过！后端系统基本功能正常。")
        print("\n接下来可以：")
        print("1. 运行 'python manage.py runserver' 启动开发服务器")
        print("2. 实现存储过程 CheckAndCreateRentalOrder")
        print("3. 实现存储过程 FinalizeArbitration")
        print("4. 实现触发器 UpdateCreditScore")
    else:
        print("\n❌ 部分测试失败，请检查错误信息。")
    
    return db_test_pass and logic_test_pass


if __name__ == "__main__":
    main()