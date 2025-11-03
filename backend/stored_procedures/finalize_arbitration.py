"""
存储过程：FinalizeArbitration
功能：处理仲裁结果的复杂业务逻辑
"""

# FinalizeArbitration 存储过程的 SQL 定义
finalize_arbitration_sql = """
DELIMITER //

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
    DECLARE v_order_status VARCHAR(20);
    DECLARE v_renter_uid INT;
    DECLARE v_owner_uid INT;
    DECLARE v_item_id INT;
    DECLARE v_total_amount DECIMAL(10,2);
    DECLARE v_deposit_amount DECIMAL(10,2);
    
    DECLARE EXIT HANDLER FOR SQLEXCEPTION 
    BEGIN
        ROLLBACK;
        SET p_result_code = -1;
        SET p_result_message = '数据库操作失败，仲裁处理失败';
    END;

    -- 开始事务
    START TRANSACTION;
    
    -- 1. 检查仲裁是否存在且状态正确
    SELECT a.order_id, a.complainant_uid, a.respondent_uid, a.status,
           o.order_status, o.renter_uid, o.total_amount, o.deposit_amount, o.item_id
    INTO v_order_id, v_complainant_uid, v_respondent_uid, v_arbitration_status,
         v_order_status, v_renter_uid, v_total_amount, v_deposit_amount, v_item_id
    FROM arbitrations a
    JOIN orders o ON a.order_id = o.order_id
    WHERE a.arbitration_id = p_arbitration_id;
    
    IF v_order_id IS NULL THEN
        SET p_result_code = 2001;
        SET p_result_message = '仲裁不存在';
        ROLLBACK;
        LEAVE proc_end;
    END IF;
    
    IF v_arbitration_status != 'processing' THEN
        SET p_result_code = 2002;
        SET p_result_message = '仲裁状态不允许设置结果';
        ROLLBACK;
        LEAVE proc_end;
    END IF;
    
    -- 2. 验证仲裁结果
    IF p_arbitration_result NOT IN ('complainant_wins', 'respondent_wins', 'compromise') THEN
        SET p_result_code = 2003;
        SET p_result_message = '无效的仲裁结果';
        ROLLBACK;
        LEAVE proc_end;
    END IF;
    
    -- 3. 获取物品所有者
    SELECT owner_uid INTO v_owner_uid FROM items WHERE iid = v_item_id;
    
    -- 4. 更新仲裁状态和结果
    UPDATE arbitrations 
    SET arbitration_result = p_arbitration_result,
        arbitration_details = p_arbitration_details,
        status = 'resolved',
        updated_time = NOW()
    WHERE arbitration_id = p_arbitration_id;
    
    -- 5. 根据仲裁结果执行相应操作
    CASE p_arbitration_result
        WHEN 'complainant_wins' THEN
            -- 申请人胜诉
            IF v_complainant_uid = v_renter_uid THEN
                -- 租借人胜诉：给物品所有者减信用分，订单标记为有争议完成
                CALL AdjustUserCredit(v_owner_uid, -10, 'arbitration_penalty', CONCAT('仲裁败诉，订单ID：', v_order_id));
                CALL AdjustUserCredit(v_renter_uid, 5, 'arbitration_reward', CONCAT('仲裁胜诉，订单ID：', v_order_id));
                
                -- 发送通知
                INSERT INTO user_messages (sender_uid, receiver_uid, content, message_type, created_time) VALUES
                (NULL, v_owner_uid, CONCAT('仲裁结果：您在订单', v_order_id, '的仲裁中败诉，信用分数已调整'), 'notification', NOW()),
                (NULL, v_renter_uid, CONCAT('仲裁结果：您在订单', v_order_id, '的仲裁中胜诉，信用分数已调整'), 'notification', NOW());
                
            ELSE
                -- 物品所有者胜诉：给租借人减信用分
                CALL AdjustUserCredit(v_renter_uid, -10, 'arbitration_penalty', CONCAT('仲裁败诉，订单ID：', v_order_id));
                CALL AdjustUserCredit(v_owner_uid, 5, 'arbitration_reward', CONCAT('仲裁胜诉，订单ID：', v_order_id));
                
                -- 发送通知
                INSERT INTO user_messages (sender_uid, receiver_uid, content, message_type, created_time) VALUES
                (NULL, v_renter_uid, CONCAT('仲裁结果：您在订单', v_order_id, '的仲裁中败诉，信用分数已调整'), 'notification', NOW()),
                (NULL, v_owner_uid, CONCAT('仲裁结果：您在订单', v_order_id, '的仲裁中胜诉，信用分数已调整'), 'notification', NOW());
            END IF;
            
        WHEN 'respondent_wins' THEN
            -- 被申请人胜诉
            IF v_respondent_uid = v_renter_uid THEN
                -- 租借人胜诉
                CALL AdjustUserCredit(v_owner_uid, -10, 'arbitration_penalty', CONCAT('仲裁败诉，订单ID：', v_order_id));
                CALL AdjustUserCredit(v_renter_uid, 5, 'arbitration_reward', CONCAT('仲裁胜诉，订单ID：', v_order_id));
                
                -- 发送通知
                INSERT INTO user_messages (sender_uid, receiver_uid, content, message_type, created_time) VALUES
                (NULL, v_owner_uid, CONCAT('仲裁结果：您在订单', v_order_id, '的仲裁中败诉，信用分数已调整'), 'notification', NOW()),
                (NULL, v_renter_uid, CONCAT('仲裁结果：您在订单', v_order_id, '的仲裁中胜诉，信用分数已调整'), 'notification', NOW());
                
            ELSE
                -- 物品所有者胜诉
                CALL AdjustUserCredit(v_renter_uid, -10, 'arbitration_penalty', CONCAT('仲裁败诉，订单ID：', v_order_id));
                CALL AdjustUserCredit(v_owner_uid, 5, 'arbitration_reward', CONCAT('仲裁胜诉，订单ID：', v_order_id));
                
                -- 发送通知
                INSERT INTO user_messages (sender_uid, receiver_uid, content, message_type, created_time) VALUES
                (NULL, v_renter_uid, CONCAT('仲裁结果：您在订单', v_order_id, '的仲裁中败诉，信用分数已调整'), 'notification', NOW()),
                (NULL, v_owner_uid, CONCAT('仲裁结果：您在订单', v_order_id, '的仲裁中胜诉，信用分数已调整'), 'notification', NOW());
            END IF;
            
        WHEN 'compromise' THEN
            -- 和解：双方都有一定责任，适度调整信用分
            CALL AdjustUserCredit(v_renter_uid, -3, 'arbitration_compromise', CONCAT('仲裁和解，订单ID：', v_order_id));
            CALL AdjustUserCredit(v_owner_uid, -3, 'arbitration_compromise', CONCAT('仲裁和解，订单ID：', v_order_id));
            
            -- 发送通知
            INSERT INTO user_messages (sender_uid, receiver_uid, content, message_type, created_time) VALUES
            (NULL, v_renter_uid, CONCAT('仲裁结果：订单', v_order_id, '达成和解，信用分数已调整'), 'notification', NOW()),
            (NULL, v_owner_uid, CONCAT('仲裁结果：订单', v_order_id, '达成和解，信用分数已调整'), 'notification', NOW());
            
    END CASE;
    
    -- 6. 给仲裁员增加信用分奖励
    CALL AdjustUserCredit(p_arbitrator_uid, 10, 'arbitration_service', CONCAT('完成仲裁服务，仲裁ID：', p_arbitration_id));
    
    -- 发送通知给仲裁员
    INSERT INTO user_messages (sender_uid, receiver_uid, content, message_type, created_time) VALUES
    (NULL, p_arbitrator_uid, CONCAT('感谢您完成仲裁ID：', p_arbitration_id, '的仲裁工作，您的信用分数已增加'), 'notification', NOW());
    
    -- 7. 更新订单状态为仲裁完成
    UPDATE orders 
    SET order_status = 'arbitration_resolved',
        updated_time = NOW()
    WHERE order_id = v_order_id;
    
    -- 8. 成功完成
    SET p_result_code = 0;
    SET p_result_message = '仲裁结果处理成功';
    
    -- 提交事务
    COMMIT;
    
    proc_end: BEGIN END;
    
END //

DELIMITER ;


-- 辅助存储过程：调整用户信用分
DELIMITER //

CREATE PROCEDURE AdjustUserCredit(
    IN p_uid INT,
    IN p_change_amount INT,
    IN p_change_type VARCHAR(50),
    IN p_description TEXT
)
BEGIN
    DECLARE v_current_score INT;
    
    -- 获取当前信用分数
    SELECT credit_score INTO v_current_score FROM users WHERE uid = p_uid;
    
    -- 插入信用变动记录
    INSERT INTO credits (
        uid, 
        change_amount, 
        before_score, 
        after_score,
        change_type,
        description,
        created_time
    ) VALUES (
        p_uid,
        p_change_amount,
        v_current_score,
        v_current_score + p_change_amount,
        p_change_type,
        p_description,
        NOW()
    );
    
    -- 更新用户信用分数
    UPDATE users 
    SET credit_score = GREATEST(0, LEAST(100, credit_score + p_change_amount)),
        updated_time = NOW()
    WHERE uid = p_uid;
    
END //

DELIMITER ;
"""

# 调用存储过程的 Python 函数
def call_finalize_arbitration(db_manager, arbitration_id, arbitration_result, 
                            arbitration_details, arbitrator_uid):
    """
    调用 FinalizeArbitration 存储过程
    
    Args:
        db_manager: 数据库管理器实例
        arbitration_id: 仲裁ID
        arbitration_result: 仲裁结果 ('complainant_wins', 'respondent_wins', 'compromise')
        arbitration_details: 仲裁详情
        arbitrator_uid: 仲裁员ID
        
    Returns:
        dict: 包含 result_code, result_message 的字典
    """
    try:
        sql = """
        CALL FinalizeArbitration(
            %s, %s, %s, %s,
            @result_code, @result_message
        )
        """
        
        # 执行存储过程
        db_manager.execute_query(sql, (
            arbitration_id, arbitration_result, arbitration_details, arbitrator_uid
        ))
        
        # 获取输出参数
        result_sql = "SELECT @result_code as result_code, @result_message as result_message"
        result = db_manager.execute_query(result_sql, dict_result=True)
        
        if result:
            return result[0]
        else:
            return {
                'result_code': -1,
                'result_message': '获取存储过程结果失败'
            }
            
    except Exception as e:
        return {
            'result_code': -1,
            'result_message': f'调用存储过程失败: {str(e)}'
        }


# 调用辅助存储过程的函数
def call_adjust_user_credit(db_manager, uid, change_amount, change_type, description):
    """
    调用 AdjustUserCredit 存储过程
    
    Args:
        db_manager: 数据库管理器实例
        uid: 用户ID
        change_amount: 变动金额
        change_type: 变动类型
        description: 描述
        
    Returns:
        bool: 是否成功
    """
    try:
        sql = "CALL AdjustUserCredit(%s, %s, %s, %s)"
        return db_manager.execute_query(sql, (uid, change_amount, change_type, description))
    except Exception as e:
        print(f"调用 AdjustUserCredit 失败: {e}")
        return False


# 结果代码说明
FINALIZE_RESULT_CODES = {
    0: '仲裁结果处理成功',
    2001: '仲裁不存在',
    2002: '仲裁状态不允许设置结果',
    2003: '无效的仲裁结果',
    -1: '数据库操作失败'
}


def get_finalize_result_message(result_code):
    """根据结果代码获取说明信息"""
    return FINALIZE_RESULT_CODES.get(result_code, '未知错误')


# 示例用法
"""
from smartshare_backend.db_manager import db_manager
from stored_procedures.finalize_arbitration import call_finalize_arbitration

# 调用存储过程处理仲裁结果
result = call_finalize_arbitration(
    db_manager=db_manager,
    arbitration_id=1,
    arbitration_result='complainant_wins',
    arbitration_details='经过详细调查，申请人的申请理由成立...',
    arbitrator_uid=5
)

print(f"结果代码: {result['result_code']}")
print(f"结果信息: {result['result_message']}")

if result['result_code'] == 0:
    print("仲裁结果处理成功！")
else:
    print(f"仲裁结果处理失败: {result['result_message']}")
"""