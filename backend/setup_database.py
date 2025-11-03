"""
数据库初始化脚本
用于创建存储过程和触发器
"""

import sys
import os

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Django 环境配置
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartshare_backend.settings')
import django
django.setup()

from smartshare_backend.db_manager import db_manager
from stored_procedures.check_and_create_rental_order import call_check_and_create_rental_order
from stored_procedures.finalize_arbitration import call_finalize_arbitration, call_adjust_user_credit
from triggers.update_credit_score import (
    create_credit_score_triggers,
    check_credit_score_triggers,
    recalculate_all_credit_scores,
    drop_credit_score_triggers
)


def create_check_and_create_rental_order_procedure():
    """创建 CheckAndCreateRentalOrder 存储过程"""
    try:
        # 删除已存在的存储过程
        drop_sql = "DROP PROCEDURE IF EXISTS CheckAndCreateRentalOrder"
        db_manager.execute_query(drop_sql)
        
        # 创建存储过程
        create_sql = """
        CREATE PROCEDURE CheckAndCreateRentalOrder(
            IN p_renter_uid INT,
            IN p_item_id INT, 
            IN p_start_date DATE,
            IN p_end_date DATE,
            IN p_rental_days INT,
            IN p_deposit_amount DECIMAL(10,2),
            IN p_rental_fee DECIMAL(10,2),
            IN p_total_amount DECIMAL(10,2),
            OUT p_order_id INT,
            OUT p_result_code INT,
            OUT p_result_message VARCHAR(255)
        )
        BEGIN
            DECLARE v_owner_uid INT;
            DECLARE v_item_status VARCHAR(20);
            DECLARE v_conflict_count INT DEFAULT 0;
            DECLARE v_user_status VARCHAR(20);
            DECLARE v_user_credit_score INT;
            DECLARE EXIT HANDLER FOR SQLEXCEPTION 
            BEGIN
                ROLLBACK;
                SET p_order_id = NULL;
                SET p_result_code = -1;
                SET p_result_message = '数据库操作失败，订单创建失败';
            END;

            START TRANSACTION;
            
            -- 检查物品是否存在且可租借
            SELECT owner_uid, status 
            INTO v_owner_uid, v_item_status
            FROM items 
            WHERE iid = p_item_id;
            
            IF v_owner_uid IS NULL THEN
                SET p_order_id = NULL;
                SET p_result_code = 1001;
                SET p_result_message = '物品不存在';
                ROLLBACK;
                LEAVE proc_label;
            END IF;
            
            IF v_item_status != 'available' THEN
                SET p_order_id = NULL;
                SET p_result_code = 1002;
                SET p_result_message = '物品当前不可租借';
                ROLLBACK;
                LEAVE proc_label;
            END IF;
            
            -- 检查租借人不能是物品所有者
            IF p_renter_uid = v_owner_uid THEN
                SET p_order_id = NULL;
                SET p_result_code = 1003;
                SET p_result_message = '不能租借自己的物品';
                ROLLBACK;
                LEAVE proc_label;
            END IF;
            
            -- 检查用户状态和信用分数
            SELECT status, credit_score 
            INTO v_user_status, v_user_credit_score
            FROM users 
            WHERE uid = p_renter_uid;
            
            IF v_user_status != 'active' THEN
                SET p_order_id = NULL;
                SET p_result_code = 1004;
                SET p_result_message = '用户状态异常，无法创建订单';
                ROLLBACK;
                LEAVE proc_label;
            END IF;
            
            IF v_user_credit_score < 60 THEN
                SET p_order_id = NULL;
                SET p_result_code = 1005;
                SET p_result_message = '信用分数过低，无法创建订单';
                ROLLBACK;
                LEAVE proc_label;
            END IF;
            
            -- 检查时间冲突
            SELECT COUNT(*) 
            INTO v_conflict_count
            FROM orders 
            WHERE item_id = p_item_id 
                AND order_status IN ('confirmed', 'in_progress', 'pending')
                AND NOT (p_end_date < start_date OR p_start_date > end_date)
            FOR UPDATE;
            
            IF v_conflict_count > 0 THEN
                SET p_order_id = NULL;
                SET p_result_code = 1006;
                SET p_result_message = '租借时间与现有订单冲突';
                ROLLBACK;
                LEAVE proc_label;
            END IF;
            
            -- 创建订单
            INSERT INTO orders (
                renter_uid, item_id, start_date, end_date, rental_days,
                deposit_amount, rental_fee, total_amount,
                order_status, created_time, updated_time
            ) VALUES (
                p_renter_uid, p_item_id, p_start_date, p_end_date, p_rental_days,
                p_deposit_amount, p_rental_fee, p_total_amount,
                'pending', NOW(), NOW()
            );
            
            SET p_order_id = LAST_INSERT_ID();
            SET p_result_code = 0;
            SET p_result_message = '订单创建成功';
            
            COMMIT;
            
            proc_label: BEGIN END;
            
        END
        """
        
        db_manager.execute_query(create_sql)
        print("✅ CheckAndCreateRentalOrder 存储过程创建成功")
        return True
        
    except Exception as e:
        print(f"❌ 创建 CheckAndCreateRentalOrder 存储过程失败: {e}")
        return False


def create_finalize_arbitration_procedure():
    """创建 FinalizeArbitration 存储过程"""
    try:
        # 先创建辅助存储过程 AdjustUserCredit
        drop_adjust_sql = "DROP PROCEDURE IF EXISTS AdjustUserCredit"
        db_manager.execute_query(drop_adjust_sql)
        
        create_adjust_sql = """
        CREATE PROCEDURE AdjustUserCredit(
            IN p_uid INT,
            IN p_change_amount INT,
            IN p_change_type VARCHAR(50),
            IN p_description TEXT
        )
        BEGIN
            DECLARE v_current_score INT;
            
            SELECT credit_score INTO v_current_score FROM users WHERE uid = p_uid;
            
            INSERT INTO credits (
                uid, change_amount, before_score, after_score,
                change_type, description, created_time
            ) VALUES (
                p_uid, p_change_amount, v_current_score, v_current_score + p_change_amount,
                p_change_type, p_description, NOW()
            );
            
            UPDATE users 
            SET credit_score = GREATEST(0, LEAST(100, credit_score + p_change_amount)),
                updated_time = NOW()
            WHERE uid = p_uid;
            
        END
        """
        
        db_manager.execute_query(create_adjust_sql)
        print("✅ AdjustUserCredit 辅助存储过程创建成功")
        
        # 创建主存储过程
        drop_sql = "DROP PROCEDURE IF EXISTS FinalizeArbitration"
        db_manager.execute_query(drop_sql)
        
        create_sql = """
        CREATE PROCEDURE FinalizeArbitration(
            IN p_arbitration_id INT,
            IN p_arbitration_result VARCHAR(50),
            IN p_arbitration_details TEXT,
            IN p_arbitrator_uid INT,
            OUT p_result_code INT,
            OUT p_result_message VARCHAR(255)
        )
        BEGIN
            DECLARE v_order_id INT;
            DECLARE v_complainant_uid INT;
            DECLARE v_respondent_uid INT;
            DECLARE v_arbitration_status VARCHAR(20);
            DECLARE v_renter_uid INT;
            DECLARE v_owner_uid INT;
            DECLARE v_item_id INT;
            
            DECLARE EXIT HANDLER FOR SQLEXCEPTION 
            BEGIN
                ROLLBACK;
                SET p_result_code = -1;
                SET p_result_message = '数据库操作失败，仲裁处理失败';
            END;

            START TRANSACTION;
            
            -- 检查仲裁是否存在且状态正确
            SELECT a.order_id, a.complainant_uid, a.respondent_uid, a.status,
                   o.renter_uid, o.item_id
            INTO v_order_id, v_complainant_uid, v_respondent_uid, v_arbitration_status,
                 v_renter_uid, v_item_id
            FROM arbitrations a
            JOIN orders o ON a.order_id = o.order_id
            WHERE a.arbitration_id = p_arbitration_id;
            
            IF v_order_id IS NULL THEN
                SET p_result_code = 2001;
                SET p_result_message = '仲裁不存在';
                ROLLBACK;
                LEAVE proc_label;
            END IF;
            
            IF v_arbitration_status != 'processing' THEN
                SET p_result_code = 2002;
                SET p_result_message = '仲裁状态不允许设置结果';
                ROLLBACK;
                LEAVE proc_label;
            END IF;
            
            -- 获取物品所有者
            SELECT owner_uid INTO v_owner_uid FROM items WHERE iid = v_item_id;
            
            -- 更新仲裁状态和结果
            UPDATE arbitrations 
            SET arbitration_result = p_arbitration_result,
                arbitration_details = p_arbitration_details,
                status = 'resolved',
                updated_time = NOW()
            WHERE arbitration_id = p_arbitration_id;
            
            -- 根据仲裁结果调整信用分
            CASE p_arbitration_result
                WHEN 'complainant_wins' THEN
                    IF v_complainant_uid = v_renter_uid THEN
                        CALL AdjustUserCredit(v_owner_uid, -10, 'arbitration_penalty', CONCAT('仲裁败诉，订单ID：', v_order_id));
                        CALL AdjustUserCredit(v_renter_uid, 5, 'arbitration_reward', CONCAT('仲裁胜诉，订单ID：', v_order_id));
                    ELSE
                        CALL AdjustUserCredit(v_renter_uid, -10, 'arbitration_penalty', CONCAT('仲裁败诉，订单ID：', v_order_id));
                        CALL AdjustUserCredit(v_owner_uid, 5, 'arbitration_reward', CONCAT('仲裁胜诉，订单ID：', v_order_id));
                    END IF;
                WHEN 'respondent_wins' THEN
                    IF v_respondent_uid = v_renter_uid THEN
                        CALL AdjustUserCredit(v_owner_uid, -10, 'arbitration_penalty', CONCAT('仲裁败诉，订单ID：', v_order_id));
                        CALL AdjustUserCredit(v_renter_uid, 5, 'arbitration_reward', CONCAT('仲裁胜诉，订单ID：', v_order_id));
                    ELSE
                        CALL AdjustUserCredit(v_renter_uid, -10, 'arbitration_penalty', CONCAT('仲裁败诉，订单ID：', v_order_id));
                        CALL AdjustUserCredit(v_owner_uid, 5, 'arbitration_reward', CONCAT('仲裁胜诉，订单ID：', v_order_id));
                    END IF;
                WHEN 'compromise' THEN
                    CALL AdjustUserCredit(v_renter_uid, -3, 'arbitration_compromise', CONCAT('仲裁和解，订单ID：', v_order_id));
                    CALL AdjustUserCredit(v_owner_uid, -3, 'arbitration_compromise', CONCAT('仲裁和解，订单ID：', v_order_id));
            END CASE;
            
            -- 给仲裁员奖励
            CALL AdjustUserCredit(p_arbitrator_uid, 10, 'arbitration_service', CONCAT('完成仲裁服务，仲裁ID：', p_arbitration_id));
            
            -- 更新订单状态
            UPDATE orders 
            SET order_status = 'arbitration_resolved', updated_time = NOW()
            WHERE order_id = v_order_id;
            
            SET p_result_code = 0;
            SET p_result_message = '仲裁结果处理成功';
            
            COMMIT;
            
            proc_label: BEGIN END;
            
        END
        """
        
        db_manager.execute_query(create_sql)
        print("✅ FinalizeArbitration 存储过程创建成功")
        return True
        
    except Exception as e:
        print(f"❌ 创建 FinalizeArbitration 存储过程失败: {e}")
        return False


def initialize_database():
    """初始化数据库：创建存储过程和触发器"""
    print("🚀 开始初始化数据库...")
    
    success_count = 0
    total_count = 3
    
    # 1. 创建 CheckAndCreateRentalOrder 存储过程
    print("\n📝 创建 CheckAndCreateRentalOrder 存储过程...")
    if create_check_and_create_rental_order_procedure():
        success_count += 1
    
    # 2. 创建 FinalizeArbitration 存储过程
    print("\n📝 创建 FinalizeArbitration 存储过程...")
    if create_finalize_arbitration_procedure():
        success_count += 1
    
    # 3. 创建信用分数触发器
    print("\n📝 创建信用分数触发器...")
    if create_credit_score_triggers(db_manager):
        success_count += 1
        
        # 重新计算所有用户信用分数
        print("🔄 重新计算所有用户信用分数...")
        recalculate_all_credit_scores(db_manager)
    
    # 总结
    print(f"\n✨ 数据库初始化完成！成功创建 {success_count}/{total_count} 个组件")
    
    if success_count == total_count:
        print("🎉 所有组件创建成功！")
        return True
    else:
        print("⚠️ 部分组件创建失败，请检查错误信息")
        return False


def check_database_setup():
    """检查数据库设置状态"""
    print("🔍 检查数据库设置状态...")
    
    try:
        # 检查存储过程
        proc_sql = """
        SELECT ROUTINE_NAME 
        FROM INFORMATION_SCHEMA.ROUTINES 
        WHERE ROUTINE_SCHEMA = DATABASE() 
            AND ROUTINE_TYPE = 'PROCEDURE'
            AND ROUTINE_NAME IN ('CheckAndCreateRentalOrder', 'FinalizeArbitration', 'AdjustUserCredit')
        """
        
        procedures = db_manager.execute_query(proc_sql, dict_result=True)
        proc_names = [row['ROUTINE_NAME'] for row in procedures] if procedures else []
        
        print(f"📋 存储过程状态:")
        print(f"  - CheckAndCreateRentalOrder: {'✅' if 'CheckAndCreateRentalOrder' in proc_names else '❌'}")
        print(f"  - FinalizeArbitration: {'✅' if 'FinalizeArbitration' in proc_names else '❌'}")
        print(f"  - AdjustUserCredit: {'✅' if 'AdjustUserCredit' in proc_names else '❌'}")
        
        # 检查触发器
        trigger_status = check_credit_score_triggers(db_manager)
        print(f"⚡ 触发器状态:")
        print(f"  - UpdateCreditScore: {'✅' if trigger_status['UpdateCreditScore'] else '❌'}")
        print(f"  - UpdateCreditScoreOnUpdate: {'✅' if trigger_status['UpdateCreditScoreOnUpdate'] else '❌'}")
        print(f"  - UpdateCreditScoreOnDelete: {'✅' if trigger_status['UpdateCreditScoreOnDelete'] else '❌'}")
        
        return len(proc_names) == 3 and trigger_status['all_exist']
        
    except Exception as e:
        print(f"❌ 检查数据库设置失败: {e}")
        return False


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='数据库初始化脚本')
    parser.add_argument('--init', action='store_true', help='初始化数据库')
    parser.add_argument('--check', action='store_true', help='检查数据库设置')
    
    args = parser.parse_args()
    
    if args.init:
        initialize_database()
    elif args.check:
        check_database_setup()
    else:
        print("使用 --init 初始化数据库，或 --check 检查状态")