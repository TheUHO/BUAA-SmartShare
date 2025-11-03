-- ==========================================
-- BUAA-SmartShare 触发器
-- 华为云TaurusDB兼容版本
-- ==========================================

-- ==========================================
-- UpdateCreditScore 触发器
-- 功能：订单状态变化时自动更新用户信用分
-- ==========================================

-- 清理可能存在的旧触发器
DROP TRIGGER IF EXISTS UpdateCreditScore;

DELIMITER $$
CREATE TRIGGER UpdateCreditScore
    AFTER UPDATE ON orders
    FOR EACH ROW
BEGIN
    DECLARE renter_before_score INT DEFAULT 0;
    DECLARE owner_before_score INT DEFAULT 0;
    DECLARE renter_score_change INT DEFAULT 0;
    DECLARE owner_score_change INT DEFAULT 0;
    DECLARE item_owner_id INT;
    DECLARE change_reason VARCHAR(500);
    
    -- 获取物品所有者ID
    SELECT owner_uid INTO item_owner_id 
    FROM items 
    WHERE iid = NEW.iid;
    
    -- 只在状态发生变化时处理
    IF OLD.status != NEW.status THEN
        
        -- 获取租客和物主的当前信用分
        SELECT credit_score INTO renter_before_score 
        FROM users 
        WHERE uid = NEW.renter_uid;
        
        SELECT credit_score INTO owner_before_score 
        FROM users 
        WHERE uid = item_owner_id;
        
        -- 根据新状态调整信用分
        CASE NEW.status
            
            -- 订单完成：双方都获得奖励
            WHEN 'completed' THEN
                SET renter_score_change = 5;
                SET owner_score_change = 3;
                SET change_reason = CONCAT('订单完成奖励，订单ID: ', NEW.oid);
                
                -- 检查是否按时归还
                IF NEW.actual_return_time <= NEW.end_time THEN
                    SET renter_score_change = renter_score_change + 2; -- 按时归还额外奖励
                    SET change_reason = CONCAT(change_reason, ' (按时归还)');
                END IF;
            
            -- 订单取消：根据取消时机和原因扣分
            WHEN 'cancelled' THEN
                -- 如果是从confirmed状态取消，扣除租客信用分
                IF OLD.status = 'confirmed' THEN
                    SET renter_score_change = -10;
                    SET change_reason = CONCAT('订单取消扣分，订单ID: ', NEW.oid);
                -- 如果是从pending状态取消，通常不扣分
                ELSE
                    SET renter_score_change = 0;
                END IF;
                SET owner_score_change = 0;
            
            -- 进入争议状态：暂不调整，等仲裁结果
            WHEN 'dispute' THEN
                SET renter_score_change = 0;
                SET owner_score_change = 0;
                SET change_reason = CONCAT('订单进入争议，订单ID: ', NEW.oid);
            
            -- 其他状态变化：通常不调整信用分
            ELSE
                SET renter_score_change = 0;
                SET owner_score_change = 0;
        END CASE;
        
        -- 更新租客信用分
        IF renter_score_change != 0 THEN
            -- 记录信用变动日志
            INSERT INTO credit_logs (
                uid, type, amount, reason, related_oid, 
                before_score, after_score
            ) VALUES (
                NEW.renter_uid, 
                CASE WHEN renter_score_change > 0 THEN 'reward' ELSE 'penalty' END,
                renter_score_change, 
                change_reason, 
                NEW.oid,
                renter_before_score, 
                renter_before_score + renter_score_change
            );
            
            -- 更新用户表的信用分
            UPDATE users 
            SET credit_score = credit_score + renter_score_change
            WHERE uid = NEW.renter_uid;
        END IF;
        
        -- 更新物主信用分
        IF owner_score_change != 0 THEN
            -- 记录信用变动日志
            INSERT INTO credit_logs (
                uid, type, amount, reason, related_oid, 
                before_score, after_score
            ) VALUES (
                item_owner_id, 
                CASE WHEN owner_score_change > 0 THEN 'reward' ELSE 'penalty' END,
                owner_score_change, 
                change_reason, 
                NEW.oid,
                owner_before_score, 
                owner_before_score + owner_score_change
            );
            
            -- 更新用户表的信用分
            UPDATE users 
            SET credit_score = credit_score + owner_score_change
            WHERE uid = item_owner_id;
        END IF;
        
    END IF;
    
    -- 处理逾期情况
    IF NEW.status = 'in_progress' AND NOW() > NEW.end_time THEN
        -- 订单逾期，扣除租客信用分
        INSERT INTO credit_logs (
            uid, type, amount, reason, related_oid, 
            before_score, after_score
        ) VALUES (
            NEW.renter_uid, 
            'penalty',
            -15, 
            CONCAT('订单逾期扣分，订单ID: ', NEW.oid), 
            NEW.oid,
            (SELECT credit_score FROM users WHERE uid = NEW.renter_uid), 
            (SELECT credit_score FROM users WHERE uid = NEW.renter_uid) - 15
        );
        
        UPDATE users 
        SET credit_score = credit_score - 15
        WHERE uid = NEW.renter_uid;
    END IF;
    
END$$
DELIMITER ;

-- ==========================================
-- 触发器创建完成提示
-- ==========================================
SELECT 'UpdateCreditScore 触发器创建完成！' as message;