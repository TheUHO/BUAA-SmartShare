"""
触发器：UpdateCreditScore
功能：自动更新用户信用分数
"""

# UpdateCreditScore 触发器的 SQL 定义
update_credit_score_trigger_sql = """
-- 创建触发器：在 credits 表插入新记录后自动更新用户信用分数
DELIMITER //

CREATE TRIGGER UpdateCreditScore
AFTER INSERT ON credits
FOR EACH ROW
BEGIN
    DECLARE v_current_score INT;
    DECLARE v_new_score INT;
    
    -- 获取用户当前信用分数
    SELECT credit_score INTO v_current_score 
    FROM users 
    WHERE uid = NEW.uid;
    
    -- 计算新的信用分数（确保在 0-100 范围内）
    SET v_new_score = GREATEST(0, LEAST(100, v_current_score + NEW.change_amount));
    
    -- 更新用户表中的信用分数
    UPDATE users 
    SET credit_score = v_new_score,
        updated_time = NOW()
    WHERE uid = NEW.uid;
    
    -- 更新 credits 表中的 after_score 字段（如果为空的话）
    IF NEW.after_score IS NULL OR NEW.after_score = 0 THEN
        UPDATE credits 
        SET after_score = v_new_score
        WHERE credit_id = NEW.credit_id;
    END IF;
    
END //

DELIMITER ;


-- 创建触发器：在 credits 表更新记录后自动更新用户信用分数
DELIMITER //

CREATE TRIGGER UpdateCreditScoreOnUpdate
AFTER UPDATE ON credits
FOR EACH ROW
BEGIN
    DECLARE v_current_score INT;
    DECLARE v_new_score INT;
    DECLARE v_score_diff INT;
    
    -- 只有当 change_amount 发生变化时才执行
    IF OLD.change_amount != NEW.change_amount THEN
        
        -- 获取用户当前信用分数
        SELECT credit_score INTO v_current_score 
        FROM users 
        WHERE uid = NEW.uid;
        
        -- 计算分数差异
        SET v_score_diff = NEW.change_amount - OLD.change_amount;
        
        -- 计算新的信用分数（确保在 0-100 范围内）
        SET v_new_score = GREATEST(0, LEAST(100, v_current_score + v_score_diff));
        
        -- 更新用户表中的信用分数
        UPDATE users 
        SET credit_score = v_new_score,
            updated_time = NOW()
        WHERE uid = NEW.uid;
        
        -- 更新 after_score
        UPDATE credits 
        SET after_score = v_new_score
        WHERE credit_id = NEW.credit_id;
        
    END IF;
    
END //

DELIMITER ;


-- 创建触发器：在 credits 表删除记录后自动重新计算用户信用分数
DELIMITER //

CREATE TRIGGER UpdateCreditScoreOnDelete
AFTER DELETE ON credits
FOR EACH ROW
BEGIN
    DECLARE v_total_score INT DEFAULT 100;  -- 基础分数
    
    -- 重新计算用户的总信用分数
    SELECT 100 + COALESCE(SUM(change_amount), 0) INTO v_total_score
    FROM credits
    WHERE uid = OLD.uid;
    
    -- 确保分数在 0-100 范围内
    SET v_total_score = GREATEST(0, LEAST(100, v_total_score));
    
    -- 更新用户表中的信用分数
    UPDATE users 
    SET credit_score = v_total_score,
        updated_time = NOW()
    WHERE uid = OLD.uid;
    
END //

DELIMITER ;
"""

# 创建触发器的 Python 函数
def create_credit_score_triggers(db_manager):
    """
    创建信用分数自动更新触发器
    
    Args:
        db_manager: 数据库管理器实例
        
    Returns:
        bool: 是否成功创建触发器
    """
    try:
        # 分别执行每个触发器的创建语句
        triggers = [
            """
            DROP TRIGGER IF EXISTS UpdateCreditScore;
            """,
            """
            CREATE TRIGGER UpdateCreditScore
            AFTER INSERT ON credits
            FOR EACH ROW
            BEGIN
                DECLARE v_current_score INT;
                DECLARE v_new_score INT;
                
                SELECT credit_score INTO v_current_score 
                FROM users 
                WHERE uid = NEW.uid;
                
                SET v_new_score = GREATEST(0, LEAST(100, v_current_score + NEW.change_amount));
                
                UPDATE users 
                SET credit_score = v_new_score,
                    updated_time = NOW()
                WHERE uid = NEW.uid;
                
                IF NEW.after_score IS NULL OR NEW.after_score = 0 THEN
                    UPDATE credits 
                    SET after_score = v_new_score
                    WHERE credit_id = NEW.credit_id;
                END IF;
                
            END;
            """,
            """
            DROP TRIGGER IF EXISTS UpdateCreditScoreOnUpdate;
            """,
            """
            CREATE TRIGGER UpdateCreditScoreOnUpdate
            AFTER UPDATE ON credits
            FOR EACH ROW
            BEGIN
                DECLARE v_current_score INT;
                DECLARE v_new_score INT;
                DECLARE v_score_diff INT;
                
                IF OLD.change_amount != NEW.change_amount THEN
                    
                    SELECT credit_score INTO v_current_score 
                    FROM users 
                    WHERE uid = NEW.uid;
                    
                    SET v_score_diff = NEW.change_amount - OLD.change_amount;
                    SET v_new_score = GREATEST(0, LEAST(100, v_current_score + v_score_diff));
                    
                    UPDATE users 
                    SET credit_score = v_new_score,
                        updated_time = NOW()
                    WHERE uid = NEW.uid;
                    
                    UPDATE credits 
                    SET after_score = v_new_score
                    WHERE credit_id = NEW.credit_id;
                    
                END IF;
                
            END;
            """,
            """
            DROP TRIGGER IF EXISTS UpdateCreditScoreOnDelete;
            """,
            """
            CREATE TRIGGER UpdateCreditScoreOnDelete
            AFTER DELETE ON credits
            FOR EACH ROW
            BEGIN
                DECLARE v_total_score INT DEFAULT 100;
                
                SELECT 100 + COALESCE(SUM(change_amount), 0) INTO v_total_score
                FROM credits
                WHERE uid = OLD.uid;
                
                SET v_total_score = GREATEST(0, LEAST(100, v_total_score));
                
                UPDATE users 
                SET credit_score = v_total_score,
                    updated_time = NOW()
                WHERE uid = OLD.uid;
                
            END;
            """
        ]
        
        # 执行每个语句
        for trigger_sql in triggers:
            db_manager.execute_query(trigger_sql.strip())
        
        print("信用分数触发器创建成功")
        return True
        
    except Exception as e:
        print(f"创建信用分数触发器失败: {e}")
        return False


# 删除触发器的函数
def drop_credit_score_triggers(db_manager):
    """
    删除信用分数触发器
    
    Args:
        db_manager: 数据库管理器实例
        
    Returns:
        bool: 是否成功删除触发器
    """
    try:
        triggers_to_drop = [
            "DROP TRIGGER IF EXISTS UpdateCreditScore",
            "DROP TRIGGER IF EXISTS UpdateCreditScoreOnUpdate", 
            "DROP TRIGGER IF EXISTS UpdateCreditScoreOnDelete"
        ]
        
        for drop_sql in triggers_to_drop:
            db_manager.execute_query(drop_sql)
        
        print("信用分数触发器删除成功")
        return True
        
    except Exception as e:
        print(f"删除信用分数触发器失败: {e}")
        return False


# 检查触发器是否存在的函数
def check_credit_score_triggers(db_manager):
    """
    检查信用分数触发器是否存在
    
    Args:
        db_manager: 数据库管理器实例
        
    Returns:
        dict: 各个触发器的存在状态
    """
    try:
        sql = """
        SELECT TRIGGER_NAME 
        FROM INFORMATION_SCHEMA.TRIGGERS 
        WHERE TRIGGER_SCHEMA = DATABASE() 
            AND TRIGGER_NAME IN ('UpdateCreditScore', 'UpdateCreditScoreOnUpdate', 'UpdateCreditScoreOnDelete')
        """
        
        result = db_manager.execute_query(sql, dict_result=True)
        existing_triggers = [row['TRIGGER_NAME'] for row in result] if result else []
        
        return {
            'UpdateCreditScore': 'UpdateCreditScore' in existing_triggers,
            'UpdateCreditScoreOnUpdate': 'UpdateCreditScoreOnUpdate' in existing_triggers,
            'UpdateCreditScoreOnDelete': 'UpdateCreditScoreOnDelete' in existing_triggers,
            'all_exist': len(existing_triggers) == 3
        }
        
    except Exception as e:
        print(f"检查触发器状态失败: {e}")
        return {
            'UpdateCreditScore': False,
            'UpdateCreditScoreOnUpdate': False,
            'UpdateCreditScoreOnDelete': False,
            'all_exist': False
        }


# 重新计算所有用户信用分数的函数
def recalculate_all_credit_scores(db_manager):
    """
    重新计算所有用户的信用分数
    （在创建触发器后，用于确保数据一致性）
    
    Args:
        db_manager: 数据库管理器实例
        
    Returns:
        bool: 是否成功重新计算
    """
    try:
        sql = """
        UPDATE users u 
        SET credit_score = GREATEST(0, LEAST(100, 
            100 + COALESCE((
                SELECT SUM(c.change_amount) 
                FROM credits c 
                WHERE c.uid = u.uid
            ), 0)
        )),
        updated_time = NOW()
        """
        
        result = db_manager.execute_query(sql)
        
        if result:
            print("所有用户信用分数重新计算完成")
            return True
        else:
            print("重新计算用户信用分数失败")
            return False
            
    except Exception as e:
        print(f"重新计算用户信用分数失败: {e}")
        return False


# 示例用法
"""
from smartshare_backend.db_manager import db_manager
from triggers.update_credit_score import (
    create_credit_score_triggers, 
    check_credit_score_triggers,
    recalculate_all_credit_scores
)

# 创建触发器
success = create_credit_score_triggers(db_manager)
if success:
    print("触发器创建成功")
    
    # 检查触发器状态
    status = check_credit_score_triggers(db_manager)
    print(f"触发器状态: {status}")
    
    # 重新计算所有用户信用分数
    recalculate_success = recalculate_all_credit_scores(db_manager)
    if recalculate_success:
        print("信用分数重新计算完成")
else:
    print("触发器创建失败")
"""