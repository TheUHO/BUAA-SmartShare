"""
触发器功能测试脚本
测试UpdateCreditScore触发器的各种场景
"""

from smartshare_backend.db_manager import get_db_manager
from datetime import datetime, timedelta
from decimal import Decimal

def test_credit_score_trigger():
    """测试信用分触发器功能"""
    print("🧪 测试UpdateCreditScore触发器功能...")
    
    db = get_db_manager()
    
    try:
        # 1. 准备测试数据
        print("\n📝 准备测试数据...")
        
        # 创建测试用户
        test_users = [
            ("test_renter", "renter@test.com", "hash1", "student", 1000.00, 100),
            ("test_owner", "owner@test.com", "hash2", "student", 500.00, 100)
        ]
        
        user_ids = {}
        for username, email, password, role, coin, credit in test_users:
            try:
                uid = db.execute_insert(
                    "INSERT INTO users (username, email, password_hash, role, coin, credit_score) VALUES (%s, %s, %s, %s, %s, %s)",
                    (username, email, password, role, coin, credit)
                )
                user_ids[username] = uid
                print(f"   ✅ 创建用户: {username} (ID: {uid})")
            except:
                # 用户可能已存在，获取ID
                result = db.execute_query("SELECT uid FROM users WHERE username = %s", (username,))
                if result:
                    user_ids[username] = result[0]['uid']
                    print(f"   ℹ️ 用户已存在: {username} (ID: {user_ids[username]})")
        
        # 创建测试物品
        try:
            item_id = db.execute_insert(
                """INSERT INTO items (owner_uid, cid, title, description, campus, location, daily_rent, deposit, status)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (user_ids["test_owner"], 1, "测试物品", "触发器测试用物品", "学院路校区", "测试地点", 50.0, 200.0, "available")
            )
            print(f"   ✅ 创建测试物品 (ID: {item_id})")
        except:
            # 物品可能已存在
            result = db.execute_query("SELECT iid FROM items WHERE title = %s", ("测试物品",))
            if result:
                item_id = result[0]['iid']
                print(f"   ℹ️ 测试物品已存在 (ID: {item_id})")
        
        # 创建测试订单
        start_time = datetime.now() + timedelta(days=1)
        end_time = start_time + timedelta(days=3)
        
        order_id = db.execute_insert(
            """INSERT INTO orders (iid, renter_uid, start_time, end_time, daily_rent, deposit, total_rent, status)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (item_id, user_ids["test_renter"], start_time, end_time, 50.0, 200.0, 150.0, "pending")
        )
        print(f"   ✅ 创建测试订单 (ID: {order_id})")
        
        # 2. 测试触发器场景
        print("\n🔄 测试触发器场景...")
        
        def get_credit_scores():
            renter_score = db.execute_query("SELECT credit_score FROM users WHERE uid = %s", (user_ids["test_renter"],))[0]['credit_score']
            owner_score = db.execute_query("SELECT credit_score FROM users WHERE uid = %s", (user_ids["test_owner"],))[0]['credit_score']
            return renter_score, owner_score
        
        def get_credit_logs_count():
            return db.execute_query("SELECT COUNT(*) as count FROM credit_logs")[0]['count']
        
        initial_renter_score, initial_owner_score = get_credit_scores()
        initial_log_count = get_credit_logs_count()
        
        print(f"   初始信用分 - 租客: {initial_renter_score}, 物主: {initial_owner_score}")
        print(f"   初始日志数量: {initial_log_count}")
        
        # 场景1: 订单完成
        print("\n   📋 场景1: 订单完成测试")
        db.execute_update(
            "UPDATE orders SET status = 'completed', actual_return_time = %s WHERE oid = %s",
            (end_time - timedelta(hours=2), order_id)  # 按时归还
        )
        
        new_renter_score, new_owner_score = get_credit_scores()
        new_log_count = get_credit_logs_count()
        
        renter_change = new_renter_score - initial_renter_score
        owner_change = new_owner_score - initial_owner_score
        log_increase = new_log_count - initial_log_count
        
        print(f"   租客信用分变化: {initial_renter_score} → {new_renter_score} (变化: +{renter_change})")
        print(f"   物主信用分变化: {initial_owner_score} → {new_owner_score} (变化: +{owner_change})")
        print(f"   新增信用日志: {log_increase} 条")
        
        if renter_change > 0 and owner_change > 0:
            print("   ✅ 订单完成触发器工作正常")
        else:
            print("   ⚠️ 触发器可能未正确执行")
        
        # 验证信用日志
        recent_logs = db.execute_query(
            "SELECT * FROM credit_logs WHERE related_oid = %s ORDER BY created_at DESC",
            (order_id,)
        )
        print(f"   📊 相关信用日志: {len(recent_logs)} 条")
        for log in recent_logs:
            print(f"      - 用户{log['uid']}: {log['type']} {log['amount']}分, 原因: {log['reason']}")
        
        # 场景2: 重置并测试取消
        print("\n   📋 场景2: 订单取消测试")
        
        # 创建新订单用于取消测试
        cancel_order_id = db.execute_insert(
            """INSERT INTO orders (iid, renter_uid, start_time, end_time, daily_rent, deposit, total_rent, status)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (item_id, user_ids["test_renter"], start_time + timedelta(days=7), end_time + timedelta(days=7), 50.0, 200.0, 150.0, "confirmed")
        )
        
        before_cancel_score = db.execute_query("SELECT credit_score FROM users WHERE uid = %s", (user_ids["test_renter"],))[0]['credit_score']
        
        # 从confirmed状态取消订单
        db.execute_update("UPDATE orders SET status = 'cancelled' WHERE oid = %s", (cancel_order_id,))
        
        after_cancel_score = db.execute_query("SELECT credit_score FROM users WHERE uid = %s", (user_ids["test_renter"],))[0]['credit_score']
        cancel_change = after_cancel_score - before_cancel_score
        
        print(f"   取消订单信用分变化: {before_cancel_score} → {after_cancel_score} (变化: {cancel_change})")
        
        if cancel_change < 0:
            print("   ✅ 订单取消扣分触发器工作正常")
        else:
            print("   ⚠️ 取消订单扣分可能未生效")
        
        print("\n🎉 触发器功能测试完成！")
        
        # 清理测试数据
        print("\n🧹 清理测试数据...")
        db.execute_update("DELETE FROM credit_logs WHERE related_oid IN (%s, %s)", (order_id, cancel_order_id))
        db.execute_update("DELETE FROM orders WHERE oid IN (%s, %s)", (order_id, cancel_order_id))
        db.execute_update("DELETE FROM items WHERE iid = %s", (item_id,))
        db.execute_update("DELETE FROM users WHERE username IN ('test_renter', 'test_owner')")
        print("   ✅ 测试数据清理完成")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        print(f"详细错误: {traceback.format_exc()}")
        return False

if __name__ == "__main__":
    test_credit_score_trigger()