"""
存储过程：CheckAndCreateRentalOrder
功能：防止订单时间冲突的安全订单创建
"""

# CheckAndCreateRentalOrder 存储过程的 SQL 定义
check_and_create_rental_order_sql = """
DELIMITER //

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

    -- 开始事务
    START TRANSACTION;
    
    -- 1. 检查物品是否存在且可租借
    SELECT owner_uid, status 
    INTO v_owner_uid, v_item_status
    FROM items 
    WHERE iid = p_item_id;
    
    IF v_owner_uid IS NULL THEN
        SET p_order_id = NULL;
        SET p_result_code = 1001;
        SET p_result_message = '物品不存在';
        ROLLBACK;
        LEAVE proc_end;
    END IF;
    
    IF v_item_status != 'available' THEN
        SET p_order_id = NULL;
        SET p_result_code = 1002;
        SET p_result_message = '物品当前不可租借';
        ROLLBACK;
        LEAVE proc_end;
    END IF;
    
    -- 2. 检查租借人不能是物品所有者
    IF p_renter_uid = v_owner_uid THEN
        SET p_order_id = NULL;
        SET p_result_code = 1003;
        SET p_result_message = '不能租借自己的物品';
        ROLLBACK;
        LEAVE proc_end;
    END IF;
    
    -- 3. 检查用户状态和信用分数
    SELECT status, credit_score 
    INTO v_user_status, v_user_credit_score
    FROM users 
    WHERE uid = p_renter_uid;
    
    IF v_user_status != 'active' THEN
        SET p_order_id = NULL;
        SET p_result_code = 1004;
        SET p_result_message = '用户状态异常，无法创建订单';
        ROLLBACK;
        LEAVE proc_end;
    END IF;
    
    IF v_user_credit_score < 60 THEN
        SET p_order_id = NULL;
        SET p_result_code = 1005;
        SET p_result_message = '信用分数过低，无法创建订单';
        ROLLBACK;
        LEAVE proc_end;
    END IF;
    
    -- 4. 检查时间冲突（加锁防止并发问题）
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
        LEAVE proc_end;
    END IF;
    
    -- 5. 验证日期逻辑
    IF p_start_date >= p_end_date THEN
        SET p_order_id = NULL;
        SET p_result_code = 1007;
        SET p_result_message = '结束日期必须晚于开始日期';
        ROLLBACK;
        LEAVE proc_end;
    END IF;
    
    IF p_start_date < CURDATE() THEN
        SET p_order_id = NULL;
        SET p_result_code = 1008;
        SET p_result_message = '开始日期不能早于今天';
        ROLLBACK;
        LEAVE proc_end;
    END IF;
    
    -- 6. 验证租借天数
    IF DATEDIFF(p_end_date, p_start_date) != p_rental_days THEN
        SET p_order_id = NULL;
        SET p_result_code = 1009;
        SET p_result_message = '租借天数与日期不匹配';
        ROLLBACK;
        LEAVE proc_end;
    END IF;
    
    -- 7. 验证金额
    IF p_total_amount != (p_deposit_amount + p_rental_fee) THEN
        SET p_order_id = NULL;
        SET p_result_code = 1010;
        SET p_result_message = '总金额计算错误';
        ROLLBACK;
        LEAVE proc_end;
    END IF;
    
    -- 8. 创建订单
    INSERT INTO orders (
        renter_uid, 
        item_id, 
        start_date, 
        end_date, 
        rental_days,
        deposit_amount, 
        rental_fee, 
        total_amount,
        order_status,
        created_time,
        updated_time
    ) VALUES (
        p_renter_uid,
        p_item_id,
        p_start_date,
        p_end_date,
        p_rental_days,
        p_deposit_amount,
        p_rental_fee,
        p_total_amount,
        'pending',
        NOW(),
        NOW()
    );
    
    -- 获取新创建的订单ID
    SET p_order_id = LAST_INSERT_ID();
    
    -- 9. 发送系统通知给物品所有者
    INSERT INTO user_messages (
        sender_uid,
        receiver_uid,
        content,
        message_type,
        created_time
    ) VALUES (
        NULL,  -- 系统消息
        v_owner_uid,
        CONCAT('您的物品收到新的租借申请，订单号：', p_order_id),
        'notification',
        NOW()
    );
    
    -- 10. 成功完成
    SET p_result_code = 0;
    SET p_result_message = '订单创建成功';
    
    -- 提交事务
    COMMIT;
    
    proc_end: BEGIN END;
    
END //

DELIMITER ;
"""

# 调用存储过程的 Python 函数
def call_check_and_create_rental_order(db_manager, renter_uid, item_id, start_date, end_date, 
                                      rental_days, deposit_amount, rental_fee, total_amount):
    """
    调用 CheckAndCreateRentalOrder 存储过程
    
    Args:
        db_manager: 数据库管理器实例
        renter_uid: 租借人ID
        item_id: 物品ID
        start_date: 开始日期
        end_date: 结束日期
        rental_days: 租借天数
        deposit_amount: 押金
        rental_fee: 租金
        total_amount: 总金额
        
    Returns:
        dict: 包含 order_id, result_code, result_message 的字典
    """
    try:
        sql = """
        CALL CheckAndCreateRentalOrder(
            %s, %s, %s, %s, %s, %s, %s, %s,
            @order_id, @result_code, @result_message
        )
        """
        
        # 执行存储过程
        db_manager.execute_query(sql, (
            renter_uid, item_id, start_date, end_date,
            rental_days, deposit_amount, rental_fee, total_amount
        ))
        
        # 获取输出参数
        result_sql = "SELECT @order_id as order_id, @result_code as result_code, @result_message as result_message"
        result = db_manager.execute_query(result_sql, dict_result=True)
        
        if result:
            return result[0]
        else:
            return {
                'order_id': None,
                'result_code': -1,
                'result_message': '获取存储过程结果失败'
            }
            
    except Exception as e:
        return {
            'order_id': None,
            'result_code': -1,
            'result_message': f'调用存储过程失败: {str(e)}'
        }


# 结果代码说明
RESULT_CODES = {
    0: '订单创建成功',
    1001: '物品不存在',
    1002: '物品当前不可租借',
    1003: '不能租借自己的物品',
    1004: '用户状态异常，无法创建订单',
    1005: '信用分数过低，无法创建订单',
    1006: '租借时间与现有订单冲突',
    1007: '结束日期必须晚于开始日期',
    1008: '开始日期不能早于今天',
    1009: '租借天数与日期不匹配',
    1010: '总金额计算错误',
    -1: '数据库操作失败'
}


def get_result_message(result_code):
    """根据结果代码获取说明信息"""
    return RESULT_CODES.get(result_code, '未知错误')


# 示例用法
"""
from smartshare_backend.db_manager import db_manager
from stored_procedures.check_and_create_rental_order import call_check_and_create_rental_order

# 调用存储过程创建订单
result = call_check_and_create_rental_order(
    db_manager=db_manager,
    renter_uid=1,
    item_id=101,
    start_date='2024-01-15',
    end_date='2024-01-18',
    rental_days=3,
    deposit_amount=100.00,
    rental_fee=75.00,
    total_amount=175.00
)

print(f"订单ID: {result['order_id']}")
print(f"结果代码: {result['result_code']}")
print(f"结果信息: {result['result_message']}")

if result['result_code'] == 0:
    print("订单创建成功！")
else:
    print(f"订单创建失败: {result['result_message']}")
"""