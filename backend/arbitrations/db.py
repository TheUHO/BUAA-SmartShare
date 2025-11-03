"""
Arbitrations 应用的数据库操作模块
"""

from smartshare_backend.db_manager import db_manager


def create_arbitration(order_id, complainant_uid, respondent_uid, complaint_reason, description=None):
    """创建仲裁申请"""
    try:
        sql = """
        INSERT INTO arbitrations 
        (order_id, complainant_uid, respondent_uid, complaint_reason, description, 
         status, arbitrator_uid, arbitration_result, arbitration_details, 
         created_time, updated_time)
        VALUES (%s, %s, %s, %s, %s, 'pending', NULL, NULL, NULL, NOW(), NOW())
        """
        
        return db_manager.execute_query(
            sql,
            (order_id, complainant_uid, respondent_uid, complaint_reason, description),
            return_id=True
        )
    except Exception as e:
        print(f"创建仲裁申请失败: {e}")
        return None


def get_arbitration_by_id(arbitration_id):
    """根据ID获取仲裁信息"""
    try:
        sql = """
        SELECT 
            a.arbitration_id,
            a.order_id,
            a.complainant_uid,
            a.respondent_uid,
            a.complaint_reason,
            a.description,
            a.status,
            a.arbitrator_uid,
            a.arbitration_result,
            a.arbitration_details,
            a.created_time,
            a.updated_time,
            -- 订单信息
            o.renter_uid,
            o.item_id,
            o.rental_days,
            o.total_amount,
            o.order_status,
            -- 申请人信息
            u1.username as complainant_username,
            u1.real_name as complainant_name,
            u1.phone as complainant_phone,
            -- 被申请人信息
            u2.username as respondent_username,
            u2.real_name as respondent_name,
            u2.phone as respondent_phone,
            -- 仲裁员信息
            u3.username as arbitrator_username,
            u3.real_name as arbitrator_name,
            u3.phone as arbitrator_phone,
            -- 物品信息
            i.name as item_name,
            i.description as item_description
        FROM arbitrations a
        JOIN orders o ON a.order_id = o.order_id
        JOIN users u1 ON a.complainant_uid = u1.uid
        JOIN users u2 ON a.respondent_uid = u2.uid
        LEFT JOIN users u3 ON a.arbitrator_uid = u3.uid
        LEFT JOIN items i ON o.item_id = i.iid
        WHERE a.arbitration_id = %s
        """
        
        result = db_manager.execute_query(sql, (arbitration_id,), dict_result=True)
        return result[0] if result else None
    except Exception as e:
        print(f"获取仲裁信息失败: {e}")
        return None


def list_arbitrations(limit=20, offset=0, filters=None):
    """获取仲裁列表"""
    try:
        # 构建WHERE子句
        where_conditions = []
        params = []
        
        if filters:
            if 'status' in filters:
                where_conditions.append("a.status = %s")
                params.append(filters['status'])
            
            if 'complainant_uid' in filters:
                where_conditions.append("a.complainant_uid = %s")
                params.append(filters['complainant_uid'])
            
            if 'respondent_uid' in filters:
                where_conditions.append("a.respondent_uid = %s")
                params.append(filters['respondent_uid'])
            
            if 'arbitrator_uid' in filters:
                where_conditions.append("a.arbitrator_uid = %s")
                params.append(filters['arbitrator_uid'])
            
            if 'order_id' in filters:
                where_conditions.append("a.order_id = %s")
                params.append(filters['order_id'])
            
            if 'start_date' in filters:
                where_conditions.append("DATE(a.created_time) >= %s")
                params.append(filters['start_date'])
            
            if 'end_date' in filters:
                where_conditions.append("DATE(a.created_time) <= %s")
                params.append(filters['end_date'])
        
        where_clause = " AND ".join(where_conditions) if where_conditions else "1=1"
        
        sql = f"""
        SELECT 
            a.arbitration_id,
            a.order_id,
            a.complainant_uid,
            a.respondent_uid,
            a.complaint_reason,
            a.status,
            a.arbitrator_uid,
            a.arbitration_result,
            a.created_time,
            a.updated_time,
            -- 申请人信息
            u1.username as complainant_username,
            u1.real_name as complainant_name,
            -- 被申请人信息
            u2.username as respondent_username,
            u2.real_name as respondent_name,
            -- 仲裁员信息
            u3.username as arbitrator_username,
            u3.real_name as arbitrator_name,
            -- 物品信息
            i.name as item_name
        FROM arbitrations a
        JOIN orders o ON a.order_id = o.order_id
        JOIN users u1 ON a.complainant_uid = u1.uid
        JOIN users u2 ON a.respondent_uid = u2.uid
        LEFT JOIN users u3 ON a.arbitrator_uid = u3.uid
        LEFT JOIN items i ON o.item_id = i.iid
        WHERE {where_clause}
        ORDER BY a.created_time DESC
        LIMIT %s OFFSET %s
        """
        
        params.extend([limit, offset])
        return db_manager.execute_query(sql, params, dict_result=True)
    except Exception as e:
        print(f"获取仲裁列表失败: {e}")
        return []


def assign_arbitrator(arbitration_id, arbitrator_uid):
    """分配仲裁员"""
    try:
        sql = """
        UPDATE arbitrations 
        SET arbitrator_uid = %s, status = 'processing', updated_time = NOW()
        WHERE arbitration_id = %s AND status = 'pending'
        """
        
        return db_manager.execute_query(sql, (arbitrator_uid, arbitration_id))
    except Exception as e:
        print(f"分配仲裁员失败: {e}")
        return False


def finalize_arbitration(arbitration_id, arbitration_result, arbitration_details):
    """完成仲裁（设置结果）"""
    try:
        sql = """
        UPDATE arbitrations 
        SET arbitration_result = %s, arbitration_details = %s, 
            status = 'resolved', updated_time = NOW()
        WHERE arbitration_id = %s AND status = 'processing'
        """
        
        return db_manager.execute_query(sql, (arbitration_result, arbitration_details, arbitration_id))
    except Exception as e:
        print(f"完成仲裁失败: {e}")
        return False


def update_arbitration_status(arbitration_id, status):
    """更新仲裁状态"""
    try:
        valid_statuses = ['pending', 'processing', 'resolved', 'cancelled']
        if status not in valid_statuses:
            raise ValueError(f"无效的状态值: {status}")
        
        sql = """
        UPDATE arbitrations 
        SET status = %s, updated_time = NOW()
        WHERE arbitration_id = %s
        """
        
        return db_manager.execute_query(sql, (status, arbitration_id))
    except Exception as e:
        print(f"更新仲裁状态失败: {e}")
        return False


def cancel_arbitration(arbitration_id):
    """取消仲裁申请"""
    try:
        sql = """
        UPDATE arbitrations 
        SET status = 'cancelled', updated_time = NOW()
        WHERE arbitration_id = %s AND status IN ('pending', 'processing')
        """
        
        return db_manager.execute_query(sql, (arbitration_id,))
    except Exception as e:
        print(f"取消仲裁申请失败: {e}")
        return False


def get_arbitrations_by_order(order_id):
    """根据订单获取仲裁申请"""
    try:
        sql = """
        SELECT 
            a.*,
            u1.username as complainant_username,
            u1.real_name as complainant_name,
            u2.username as respondent_username,
            u2.real_name as respondent_name,
            u3.username as arbitrator_username,
            u3.real_name as arbitrator_name
        FROM arbitrations a
        JOIN users u1 ON a.complainant_uid = u1.uid
        JOIN users u2 ON a.respondent_uid = u2.uid
        LEFT JOIN users u3 ON a.arbitrator_uid = u3.uid
        WHERE a.order_id = %s
        ORDER BY a.created_time DESC
        """
        
        return db_manager.execute_query(sql, (order_id,), dict_result=True)
    except Exception as e:
        print(f"根据订单获取仲裁申请失败: {e}")
        return []


def get_user_arbitrations(uid, role='all', limit=20, offset=0):
    """获取用户相关的仲裁（作为申请人、被申请人或仲裁员）"""
    try:
        # 构建WHERE条件
        where_conditions = []
        if role == 'complainant':
            where_conditions.append("a.complainant_uid = %s")
        elif role == 'respondent':
            where_conditions.append("a.respondent_uid = %s")
        elif role == 'arbitrator':
            where_conditions.append("a.arbitrator_uid = %s")
        else:  # all
            where_conditions.append("(a.complainant_uid = %s OR a.respondent_uid = %s OR a.arbitrator_uid = %s)")
        
        where_clause = " OR ".join(where_conditions)
        
        sql = f"""
        SELECT 
            a.arbitration_id,
            a.order_id,
            a.complainant_uid,
            a.respondent_uid,
            a.complaint_reason,
            a.status,
            a.arbitrator_uid,
            a.arbitration_result,
            a.created_time,
            a.updated_time,
            -- 申请人信息
            u1.username as complainant_username,
            u1.real_name as complainant_name,
            -- 被申请人信息
            u2.username as respondent_username,
            u2.real_name as respondent_name,
            -- 仲裁员信息
            u3.username as arbitrator_username,
            u3.real_name as arbitrator_name,
            -- 物品信息
            i.name as item_name
        FROM arbitrations a
        JOIN orders o ON a.order_id = o.order_id
        JOIN users u1 ON a.complainant_uid = u1.uid
        JOIN users u2 ON a.respondent_uid = u2.uid
        LEFT JOIN users u3 ON a.arbitrator_uid = u3.uid
        LEFT JOIN items i ON o.item_id = i.iid
        WHERE {where_clause}
        ORDER BY a.created_time DESC
        LIMIT %s OFFSET %s
        """
        
        if role == 'all':
            params = (uid, uid, uid, limit, offset)
        else:
            params = (uid, limit, offset)
        
        return db_manager.execute_query(sql, params, dict_result=True)
    except Exception as e:
        print(f"获取用户仲裁失败: {e}")
        return []


def check_can_create_arbitration(order_id, complainant_uid):
    """检查是否可以创建仲裁申请"""
    try:
        # 1. 检查订单是否存在且申请人是否有权限
        sql_order = """
        SELECT order_id, renter_uid, owner_uid, order_status
        FROM orders o
        JOIN items i ON o.item_id = i.iid
        WHERE o.order_id = %s AND (o.renter_uid = %s OR i.owner_uid = %s)
        """
        
        order_result = db_manager.execute_query(sql_order, (order_id, complainant_uid, complainant_uid), dict_result=True)
        if not order_result:
            return False, "订单不存在或您无权申请仲裁"
        
        order = order_result[0]
        
        # 2. 检查订单状态（只有已完成、已取消、超时的订单才能申请仲裁）
        if order['order_status'] not in ['completed', 'cancelled', 'timeout']:
            return False, "订单状态不允许申请仲裁"
        
        # 3. 检查是否已有待处理的仲裁
        sql_arbitration = """
        SELECT arbitration_id FROM arbitrations
        WHERE order_id = %s AND status IN ('pending', 'processing')
        """
        
        existing_arbitration = db_manager.execute_query(sql_arbitration, (order_id,), dict_result=True)
        if existing_arbitration:
            return False, "该订单已有待处理的仲裁申请"
        
        return True, "可以创建仲裁申请"
    except Exception as e:
        print(f"检查仲裁创建权限失败: {e}")
        return False, "检查权限失败"


def get_arbitration_statistics(start_date=None, end_date=None):
    """获取仲裁统计信息"""
    try:
        # 构建日期条件
        date_condition = ""
        params = []
        
        if start_date:
            date_condition += " AND DATE(created_time) >= %s"
            params.append(start_date)
        
        if end_date:
            date_condition += " AND DATE(created_time) <= %s"
            params.append(end_date)
        
        sql = f"""
        SELECT 
            COUNT(*) as total_arbitrations,
            COUNT(CASE WHEN status = 'pending' THEN 1 END) as pending_count,
            COUNT(CASE WHEN status = 'processing' THEN 1 END) as processing_count,
            COUNT(CASE WHEN status = 'resolved' THEN 1 END) as resolved_count,
            COUNT(CASE WHEN status = 'cancelled' THEN 1 END) as cancelled_count,
            COUNT(CASE WHEN arbitration_result = 'complainant_wins' THEN 1 END) as complainant_wins,
            COUNT(CASE WHEN arbitration_result = 'respondent_wins' THEN 1 END) as respondent_wins,
            COUNT(CASE WHEN arbitration_result = 'compromise' THEN 1 END) as compromise_count,
            AVG(DATEDIFF(updated_time, created_time)) as avg_resolution_days
        FROM arbitrations
        WHERE 1=1 {date_condition}
        """
        
        result = db_manager.execute_query(sql, params, dict_result=True)
        
        if result:
            stats = result[0]
            # 计算解决率
            total = stats['total_arbitrations'] or 0
            resolved = stats['resolved_count'] or 0
            stats['resolution_rate'] = round((resolved / total * 100), 2) if total > 0 else 0
            
            return stats
        else:
            return {
                'total_arbitrations': 0,
                'pending_count': 0,
                'processing_count': 0,
                'resolved_count': 0,
                'cancelled_count': 0,
                'complainant_wins': 0,
                'respondent_wins': 0,
                'compromise_count': 0,
                'avg_resolution_days': 0,
                'resolution_rate': 0
            }
    except Exception as e:
        print(f"获取仲裁统计失败: {e}")
        return None


def get_arbitrator_workload(arbitrator_uid=None, limit=20, offset=0):
    """获取仲裁员工作负载"""
    try:
        # 构建WHERE条件
        where_condition = ""
        params = []
        
        if arbitrator_uid:
            where_condition = "WHERE a.arbitrator_uid = %s"
            params.append(arbitrator_uid)
        
        sql = f"""
        SELECT 
            a.arbitrator_uid,
            u.username as arbitrator_username,
            u.real_name as arbitrator_name,
            COUNT(*) as total_cases,
            COUNT(CASE WHEN a.status = 'processing' THEN 1 END) as active_cases,
            COUNT(CASE WHEN a.status = 'resolved' THEN 1 END) as resolved_cases,
            AVG(DATEDIFF(
                CASE WHEN a.status = 'resolved' THEN a.updated_time ELSE NOW() END,
                a.created_time
            )) as avg_resolution_days
        FROM arbitrations a
        JOIN users u ON a.arbitrator_uid = u.uid
        {where_condition}
        GROUP BY a.arbitrator_uid, u.username, u.real_name
        ORDER BY total_cases DESC
        LIMIT %s OFFSET %s
        """
        
        params.extend([limit, offset])
        return db_manager.execute_query(sql, params, dict_result=True)
    except Exception as e:
        print(f"获取仲裁员工作负载失败: {e}")
        return []


def delete_arbitration(arbitration_id):
    """删除仲裁记录（仅限管理员操作）"""
    try:
        sql = "DELETE FROM arbitrations WHERE arbitration_id = %s"
        return db_manager.execute_query(sql, (arbitration_id,))
    except Exception as e:
        print(f"删除仲裁记录失败: {e}")
        return False


def get_recent_arbitrations(days=7, limit=10):
    """获取最近的仲裁申请"""
    try:
        sql = """
        SELECT 
            a.arbitration_id,
            a.order_id,
            a.complaint_reason,
            a.status,
            a.created_time,
            u1.username as complainant_username,
            u2.username as respondent_username,
            i.name as item_name
        FROM arbitrations a
        JOIN orders o ON a.order_id = o.order_id
        JOIN users u1 ON a.complainant_uid = u1.uid
        JOIN users u2 ON a.respondent_uid = u2.uid
        JOIN items i ON o.item_id = i.iid
        WHERE a.created_time >= DATE_SUB(NOW(), INTERVAL %s DAY)
        ORDER BY a.created_time DESC
        LIMIT %s
        """
        
        return db_manager.execute_query(sql, (days, limit), dict_result=True)
    except Exception as e:
        print(f"获取最近仲裁申请失败: {e}")
        return []