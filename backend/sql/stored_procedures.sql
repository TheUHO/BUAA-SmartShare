-- ==========================================
-- BUAA-SmartShare 存储过程
-- 华为云TaurusDB兼容版本
-- ==========================================

-- ==========================================
-- 1. 防时间冲突的订单创建存储过程
-- ==========================================
DROP PROCEDURE IF EXISTS CheckAndCreateRentalOrder;

DELIMITER $$
CREATE PROCEDURE CheckAndCreateRentalOrder(
    IN p_iid INT,
    IN p_renter_uid INT,
    IN p_start_time DATETIME,
    IN p_end_time DATETIME,
    IN p_daily_rent DECIMAL(10,2),
    IN p_deposit DECIMAL(10,2),
    IN p_remark TEXT,
    OUT p_result_code INT,
    OUT p_order_id INT,
    OUT p_message VARCHAR(500)
)
BEGIN
    DECLARE conflict_count INT DEFAULT 0;
    DECLARE item_status VARCHAR(20);
    DECLARE owner_id INT;
    DECLARE total_rent DECIMAL(10,2);
    DECLARE renter_balance DECIMAL(10,2);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result_code = -1;
        SET p_order_id = -1;
        SET p_message = 'SQL执行错误，订单创建失败';
    END;
    
    -- 开始事务
    START TRANSACTION;
    
    -- 1. 检查物品是否存在且可用（加锁）
    SELECT status, owner_uid INTO item_status, owner_id
    FROM items 
    WHERE iid = p_iid
    FOR UPDATE;
    
    IF item_status IS NULL THEN
        SET p_result_code = 404;
        SET p_order_id = -1;
        SET p_message = '物品不存在';
        ROLLBACK;
    ELSEIF item_status != 'available' THEN
        SET p_result_code = 409;
        SET p_order_id = -1;
        SET p_message = CONCAT('物品状态不可租借: ', item_status);
        ROLLBACK;
    ELSEIF owner_id = p_renter_uid THEN
        SET p_result_code = 400;
        SET p_order_id = -1;
        SET p_message = '不能租借自己的物品';
        ROLLBACK;
    ELSE
        -- 2. 检查时间冲突（加锁查询）
        SELECT COUNT(*) INTO conflict_count
        FROM orders 
        WHERE iid = p_iid 
          AND status IN ('confirmed', 'in_progress')
          AND start_time < p_end_time 
          AND end_time > p_start_time
        FOR UPDATE;
        
        IF conflict_count > 0 THEN
            SET p_result_code = 409;
            SET p_order_id = -1;
            SET p_message = '时间冲突：该时间段已被预订';
            ROLLBACK;
        ELSE
            -- 3. 检查租客余额
            SELECT coin INTO renter_balance
            FROM users 
            WHERE uid = p_renter_uid
            FOR UPDATE;
            
            -- 计算总租金
            SET total_rent = DATEDIFF(p_end_time, p_start_time) * p_daily_rent;
            
            IF renter_balance < (p_deposit + total_rent) THEN
                SET p_result_code = 402;
                SET p_order_id = -1;
                SET p_message = CONCAT('余额不足，需要: ', (p_deposit + total_rent), '，当前: ', renter_balance);
                ROLLBACK;
            ELSE
                -- 4. 创建订单
                INSERT INTO orders (
                    iid, renter_uid, start_time, end_time,
                    daily_rent, deposit, total_rent, remark,
                    status
                ) VALUES (
                    p_iid, p_renter_uid, p_start_time, p_end_time,
                    p_daily_rent, p_deposit, total_rent, p_remark,
                    'pending'
                );
                
                SET p_order_id = LAST_INSERT_ID();
                
                -- 5. 扣除租客押金和租金
                UPDATE users 
                SET coin = coin - (p_deposit + total_rent)
                WHERE uid = p_renter_uid;
                
                -- 6. 更新物品状态为已租出
                UPDATE items 
                SET status = 'rented', rent_count = rent_count + 1
                WHERE iid = p_iid;
                
                SET p_result_code = 200;
                SET p_message = '订单创建成功';
                COMMIT;
            END IF;
        END IF;
    END IF;
END$$
DELIMITER ;

-- ==========================================
-- 2. 仲裁结果处理存储过程
-- ==========================================
DROP PROCEDURE IF EXISTS FinalizeArbitration;

DELIMITER $$
CREATE PROCEDURE FinalizeArbitration(
    IN p_aid INT,
    IN p_admin_uid INT,
    IN p_decision TEXT,
    IN p_penalty_amount DECIMAL(10,2),
    IN p_winner_uid INT,
    OUT p_result_code INT,
    OUT p_message VARCHAR(500)
)
BEGIN
    DECLARE order_id INT;
    DECLARE applicant_id INT;
    DECLARE respondent_id INT;
    DECLARE arbitration_status VARCHAR(20);
    DECLARE order_deposit DECIMAL(10,2);
    DECLARE order_penalty DECIMAL(10,2);
    
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result_code = -1;
        SET p_message = 'SQL执行错误，仲裁处理失败';
    END;
    
    -- 开始事务
    START TRANSACTION;
    
    -- 1. 获取仲裁信息（加锁）
    SELECT oid, applicant_uid, respondent_uid, status 
    INTO order_id, applicant_id, respondent_id, arbitration_status
    FROM arbitrations 
    WHERE aid = p_aid
    FOR UPDATE;
    
    IF arbitration_status IS NULL THEN
        SET p_result_code = 404;
        SET p_message = '仲裁记录不存在';
        ROLLBACK;
    ELSEIF arbitration_status != 'processing' THEN
        SET p_result_code = 409;
        SET p_message = CONCAT('仲裁状态不允许处理: ', arbitration_status);
        ROLLBACK;
    ELSE
        -- 2. 获取订单信息
        SELECT deposit, penalty_amount 
        INTO order_deposit, order_penalty
        FROM orders 
        WHERE oid = order_id
        FOR UPDATE;
        
        -- 3. 更新仲裁记录
        UPDATE arbitrations 
        SET 
            admin_uid = p_admin_uid,
            decision = p_decision,
            penalty_amount = p_penalty_amount,
            status = 'resolved',
            resolved_at = NOW()
        WHERE aid = p_aid;
        
        -- 4. 处理资金和信用分
        IF p_winner_uid = applicant_id THEN
            -- 申请方胜利
            -- 退还押金给申请方
            UPDATE users 
            SET coin = coin + order_deposit
            WHERE uid = applicant_id;
            
            -- 被申请方承担罚款
            UPDATE users 
            SET coin = coin - p_penalty_amount
            WHERE uid = respondent_id;
            
            -- 扣除被申请方信用分
            INSERT INTO credit_logs (uid, type, amount, reason, related_oid, admin_uid, before_score, after_score)
            SELECT respondent_id, 'penalty', -20, CONCAT('仲裁败诉，订单ID: ', order_id), order_id, p_admin_uid,
                   credit_score, credit_score - 20
            FROM users WHERE uid = respondent_id;
            
            UPDATE users 
            SET credit_score = credit_score - 20
            WHERE uid = respondent_id;
            
        ELSE
            -- 被申请方胜利
            -- 押金转给被申请方
            UPDATE users 
            SET coin = coin + order_deposit
            WHERE uid = respondent_id;
            
            -- 申请方承担罚款
            UPDATE users 
            SET coin = coin - p_penalty_amount
            WHERE uid = applicant_id;
            
            -- 扣除申请方信用分
            INSERT INTO credit_logs (uid, type, amount, reason, related_oid, admin_uid, before_score, after_score)
            SELECT applicant_id, 'penalty', -10, CONCAT('仲裁败诉，订单ID: ', order_id), order_id, p_admin_uid,
                   credit_score, credit_score - 10
            FROM users WHERE uid = applicant_id;
            
            UPDATE users 
            SET credit_score = credit_score - 10
            WHERE uid = applicant_id;
        END IF;
        
        -- 5. 更新订单状态
        UPDATE orders 
        SET 
            status = 'completed',
            penalty_amount = p_penalty_amount,
            final_total_amount = total_rent + p_penalty_amount,
            actual_return_time = NOW()
        WHERE oid = order_id;
        
        SET p_result_code = 200;
        SET p_message = '仲裁处理完成';
        COMMIT;
    END IF;
END$$
DELIMITER ;