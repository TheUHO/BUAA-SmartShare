"""
Credits 应用的原生SQL数据库操作模块
"""

from smartshare_backend.db_manager import db_manager
from typing import List, Dict, Optional, Any
from datetime import datetime

_TRANSACTIONS_TABLE_READY = False


def ensure_transactions_table():
    """确保 transactions 表存在（幂等）。"""
    global _TRANSACTIONS_TABLE_READY
    if _TRANSACTIONS_TABLE_READY:
        return
    sql = """
    CREATE TABLE IF NOT EXISTS transactions (
        id BIGINT AUTO_INCREMENT PRIMARY KEY,
        uid INT NOT NULL,
        role VARCHAR(20) DEFAULT NULL,
        direction VARCHAR(16) NOT NULL,
        category VARCHAR(50) NOT NULL,
        amount DECIMAL(12,2) NOT NULL,
        related_oid INT NULL,
        note VARCHAR(255) DEFAULT NULL,
        balance_after DECIMAL(14,2) DEFAULT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_uid_created (uid, created_at),
        INDEX idx_related_oid (related_oid)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8;
    """
    try:
        db_manager.execute_update(sql)
        _TRANSACTIONS_TABLE_READY = True
    except Exception as e:
        print(f"创建 transactions 表失败: {e}")


def create_transaction(uid: int, direction: str, category: str, amount: float,
                      related_oid: int = None, note: str = None,
                      role: str = None, balance_after: float = None) -> Optional[int]:
    """写入一条交易流水。"""
    ensure_transactions_table()
    try:
        sql = (
            "INSERT INTO transactions (uid, role, direction, category, amount, "
            "related_oid, note, balance_after) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
        )
        return db_manager.execute_insert(sql, (
            uid, role, direction, category, amount, related_oid, note, balance_after
        ))
    except Exception as e:
        print(f"创建交易流水失败: {e}")
        return None


def list_transactions(limit: int = 20, offset: int = 0, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    """按条件列出交易流水。"""
    ensure_transactions_table()
    try:
        where_conditions = []
        params = []

        if filters:
            if filters.get('uid') is not None:
                where_conditions.append("uid = %s")
                params.append(filters['uid'])
            if filters.get('role'):
                where_conditions.append("role = %s")
                params.append(filters['role'])
            if filters.get('direction'):
                where_conditions.append("direction = %s")
                params.append(filters['direction'])
            if filters.get('category'):
                where_conditions.append("category = %s")
                params.append(filters['category'])
            if filters.get('related_oid'):
                where_conditions.append("related_oid = %s")
                params.append(filters['related_oid'])
            if filters.get('start_date'):
                where_conditions.append("created_at >= %s")
                params.append(filters['start_date'])
            if filters.get('end_date'):
                where_conditions.append("created_at <= %s")
                params.append(filters['end_date'])

        where_clause = f"WHERE {' AND '.join(where_conditions)}" if where_conditions else ""

        sql = f"""
        SELECT id, uid, role, direction as type, category, amount, related_oid,
               note as description, balance_after, created_at
        FROM transactions
        {where_clause}
        ORDER BY created_at DESC
        LIMIT %s OFFSET %s
        """
        params.extend([limit, offset])
        return db_manager.execute_query(sql, params)
    except Exception as e:
        print(f"获取交易流水失败: {e}")
        return []


def count_transactions(filters: Dict[str, Any] = None) -> int:
    """获取交易流水总数。"""
    ensure_transactions_table()
    try:
        where_conditions = []
        params = []

        if filters:
            if filters.get('uid') is not None:
                where_conditions.append("uid = %s")
                params.append(filters['uid'])
            if filters.get('role'):
                where_conditions.append("role = %s")
                params.append(filters['role'])
            if filters.get('direction'):
                where_conditions.append("direction = %s")
                params.append(filters['direction'])
            if filters.get('category'):
                where_conditions.append("category = %s")
                params.append(filters['category'])
            if filters.get('related_oid'):
                where_conditions.append("related_oid = %s")
                params.append(filters['related_oid'])
            if filters.get('start_date'):
                where_conditions.append("created_at >= %s")
                params.append(filters['start_date'])
            if filters.get('end_date'):
                where_conditions.append("created_at <= %s")
                params.append(filters['end_date'])

        where_clause = f"WHERE {' AND '.join(where_conditions)}" if where_conditions else ""

        sql = f"SELECT COUNT(*) as count FROM transactions {where_clause}"
        result = db_manager.execute_query(sql, params, fetch_one=True)
        return result['count'] if result else 0
    except Exception as e:
        print(f"获取交易流水总数失败: {e}")
        return 0


def transactions_summary(uid: int = None) -> Dict[str, float]:
    """汇总收入/支出。"""
    ensure_transactions_table()
    try:
        where_clause = ""
        params = []
        if uid is not None:
            where_clause = "WHERE uid = %s"
            params.append(uid)

        sql = f"""
        SELECT
            SUM(CASE WHEN direction = 'income' THEN amount ELSE 0 END) AS total_income,
            SUM(CASE WHEN direction = 'expense' THEN amount ELSE 0 END) AS total_expense
        FROM transactions
        {where_clause}
        """
        res = db_manager.execute_query(sql, params)
        if res and len(res) > 0:
            row = res[0]
            income = float(row.get('total_income') or 0)
            expense = float(row.get('total_expense') or 0)
            return {
                'total_income': income,
                'total_expense': expense,
                'net': income - expense
            }
        return {'total_income': 0.0, 'total_expense': 0.0, 'net': 0.0}
    except Exception as e:
        print(f"计算交易汇总失败: {e}")
        return {'total_income': 0.0, 'total_expense': 0.0, 'net': 0.0}


def create_credit_log(uid: int, log_type: str, amount: int, reason: str,
                     related_oid: int = None, admin_uid: int = None,
                     before_score: int = None, after_score: int = None) -> Optional[int]:
    """
    创建信用变动记录

    Args:
        uid: 用户ID
        log_type: 变动类型 ('penalty', 'reward', 'adjustment', 'initial')
        amount: 变动值（正数为增加，负数为扣除）
        reason: 变动原因
        related_oid: 关联订单ID
        admin_uid: 操作管理员ID
        before_score: 变动前积分
        after_score: 变动后积分

    Returns:
        新创建记录的ID，失败返回None
    """
    try:
        # 如果没有提供before_score和after_score，则自动计算
        if before_score is None:
            current_score = get_user_current_credit_score(uid)
            before_score = current_score
            after_score = current_score + amount

        sql = """
        INSERT INTO credit_logs (uid, type, amount, reason, related_oid, admin_uid,
                                before_score, after_score)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """

        result = db_manager.execute_update(sql, (
            uid, log_type, amount, reason, related_oid, admin_uid,
            before_score, after_score
        ))

        if result and result.get('rowcount', 0) > 0:
            # 更新用户信用分数
            update_user_credit_score(uid, after_score)
            return result.get('lastrowid')

        return None

    except Exception as e:
        print(f"创建信用记录失败: {e}")
        return None


def get_credit_log_by_id(log_id: int) -> Optional[Dict[str, Any]]:
    """
    根据ID获取信用记录

    Args:
        log_id: 记录ID

    Returns:
        信用记录字典，未找到返回None
    """
    try:
        sql = """
        SELECT cl.*, u.username, o.oid as order_number,
               admin.username as admin_name
        FROM credit_logs cl
        LEFT JOIN users u ON cl.uid = u.uid
        LEFT JOIN orders o ON cl.related_oid = o.oid
        LEFT JOIN users admin ON cl.admin_uid = admin.uid
        WHERE cl.id = %s
        """

        result = db_manager.execute_query(sql, (log_id,))

        if result and len(result) > 0:
            return result[0]

        return None

    except Exception as e:
        print(f"获取信用记录失败: {e}")
        return None


def list_credit_logs(limit: int = 20, offset: int = 0, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    """
    获取信用记录列表

    Args:
        limit: 限制条数
        offset: 偏移量
        filters: 过滤条件字典，支持：
            - uid: 用户ID
            - type: 变动类型
            - related_oid: 关联订单ID
            - admin_uid: 操作管理员ID
            - start_date: 开始日期
            - end_date: 结束日期

    Returns:
        信用记录列表
    """
    try:
        # 构建WHERE条件
        where_conditions = []
        params = []

        if filters:
            if filters.get('uid'):
                where_conditions.append("cl.uid = %s")
                params.append(filters['uid'])

            if filters.get('type'):
                where_conditions.append("cl.type = %s")
                params.append(filters['type'])

            if filters.get('related_oid'):
                where_conditions.append("cl.related_oid = %s")
                params.append(filters['related_oid'])

            if filters.get('admin_uid'):
                where_conditions.append("cl.admin_uid = %s")
                params.append(filters['admin_uid'])

            if filters.get('start_date'):
                where_conditions.append("cl.created_at >= %s")
                params.append(filters['start_date'])

            if filters.get('end_date'):
                where_conditions.append("cl.created_at <= %s")
                params.append(filters['end_date'])

        where_clause = ""
        if where_conditions:
            where_clause = "WHERE " + " AND ".join(where_conditions)

        sql = f"""
        SELECT cl.*, u.username, o.oid as order_number,
               admin.username as admin_name
        FROM credit_logs cl
        LEFT JOIN users u ON cl.uid = u.uid
        LEFT JOIN orders o ON cl.related_oid = o.oid
        LEFT JOIN users admin ON cl.admin_uid = admin.uid
        {where_clause}
        ORDER BY cl.created_at DESC
        LIMIT %s OFFSET %s
        """

        params.extend([limit, offset])
        result = db_manager.execute_query(sql, params)

        return result

    except Exception as e:
        print(f"获取信用记录列表失败: {e}")
        return []


def count_credit_logs(filters: Dict[str, Any] = None) -> int:
    """
    获取信用记录总数
    """
    try:
        where_conditions = []
        params = []

        if filters:
            if filters.get('uid'):
                where_conditions.append("cl.uid = %s")
                params.append(filters['uid'])
            if filters.get('type'):
                where_conditions.append("cl.type = %s")
                params.append(filters['type'])
            if filters.get('related_oid'):
                where_conditions.append("cl.related_oid = %s")
                params.append(filters['related_oid'])
            if filters.get('admin_uid'):
                where_conditions.append("cl.admin_uid = %s")
                params.append(filters['admin_uid'])
            if filters.get('start_date'):
                where_conditions.append("cl.created_at >= %s")
                params.append(filters['start_date'])
            if filters.get('end_date'):
                where_conditions.append("cl.created_at <= %s")
                params.append(filters['end_date'])

        where_clause = ""
        if where_conditions:
            where_clause = "WHERE " + " AND ".join(where_conditions)

        sql = f"SELECT COUNT(*) as count FROM credit_logs cl {where_clause}"
        result = db_manager.execute_query(sql, params, fetch_one=True)
        return result['count'] if result else 0
    except Exception as e:
        print(f"获取信用记录总数失败: {e}")
        return 0


def get_credit_logs_by_user(uid: int, limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
    """
    根据用户获取信用记录列表

    Args:
        uid: 用户ID
        limit: 限制条数
        offset: 偏移量

    Returns:
        信用记录列表
    """
    return list_credit_logs(limit=limit, offset=offset, filters={'uid': uid})


def get_credit_logs_by_order(oid: int, limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
    """
    根据订单获取信用记录列表

    Args:
        oid: 订单ID
        limit: 限制条数
        offset: 偏移量

    Returns:
        信用记录列表
    """
    return list_credit_logs(limit=limit, offset=offset, filters={'related_oid': oid})


def get_user_current_credit_score(uid: int) -> int:
    """
    获取用户当前信用分数

    Args:
        uid: 用户ID

    Returns:
        当前信用分数
    """
    try:
        sql = "SELECT credit_score FROM users WHERE uid = %s"
        result = db_manager.execute_query(sql, (uid,))

        if result and len(result) > 0:
            return result[0]['credit_score']

        return 100  # 默认分数

    except Exception as e:
        print(f"获取用户信用分数失败: {e}")
        return 100


def update_user_credit_score(uid: int, new_score: int) -> bool:
    """
    更新用户信用分数

    Args:
        uid: 用户ID
        new_score: 新的信用分数

    Returns:
        是否更新成功
    """
    try:
        # 确保分数在合理范围内
        new_score = max(0, min(1000, new_score))

        sql = "UPDATE users SET credit_score = %s WHERE uid = %s"
        result = db_manager.execute_update(sql, (new_score, uid))
        return result and result.get('rowcount', 0) > 0

    except Exception as e:
        print(f"更新用户信用分数失败: {e}")
        return False


def add_penalty_for_order(uid: int, oid: int, penalty_amount: int, reason: str) -> Optional[int]:
    """
    为订单添加违约扣分

    Args:
        uid: 用户ID
        oid: 订单ID
        penalty_amount: 扣分数量（正数）
        reason: 扣分原因

    Returns:
        新创建记录的ID，失败返回None
    """
    return create_credit_log(
        uid=uid,
        log_type='penalty',
        amount=-abs(penalty_amount),  # 确保是负数
        reason=reason,
        related_oid=oid
    )


def add_reward_for_order(uid: int, oid: int, reward_amount: int, reason: str) -> Optional[int]:
    """
    为订单添加奖励加分

    Args:
        uid: 用户ID
        oid: 订单ID
        reward_amount: 加分数量（正数）
        reason: 加分原因

    Returns:
        新创建记录的ID，失败返回None
    """
    return create_credit_log(
        uid=uid,
        log_type='reward',
        amount=abs(reward_amount),  # 确保是正数
        reason=reason,
        related_oid=oid
    )


def admin_adjust_credit(uid: int, admin_uid: int, amount: int, reason: str) -> Optional[int]:
    """
    管理员调整用户信用分数

    Args:
        uid: 用户ID
        admin_uid: 管理员ID
        amount: 调整数量（可正可负）
        reason: 调整原因

    Returns:
        新创建记录的ID，失败返回None
    """
    return create_credit_log(
        uid=uid,
        log_type='adjustment',
        amount=amount,
        reason=reason,
        admin_uid=admin_uid
    )


def get_credit_statistics(uid: int = None) -> Dict[str, Any]:
    """
    获取信用统计信息

    Args:
        uid: 用户ID（可选，为None时获取全局统计）

    Returns:
        统计信息字典
    """
    try:
        if uid:
            # 用户个人统计
            sql = """
            SELECT
                COUNT(*) as total_logs,
                SUM(CASE WHEN type = 'penalty' THEN 1 ELSE 0 END) as penalty_count,
                SUM(CASE WHEN type = 'reward' THEN 1 ELSE 0 END) as reward_count,
                SUM(CASE WHEN type = 'adjustment' THEN 1 ELSE 0 END) as adjustment_count,
                SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END) as total_gained,
                SUM(CASE WHEN amount < 0 THEN ABS(amount) ELSE 0 END) as total_lost,
                (SELECT credit_score FROM users WHERE uid = %s) as current_score
            FROM credit_logs
            WHERE uid = %s
            """
            params = (uid, uid)
        else:
            # 全局统计
            sql = """
            SELECT
                COUNT(*) as total_logs,
                SUM(CASE WHEN type = 'penalty' THEN 1 ELSE 0 END) as penalty_count,
                SUM(CASE WHEN type = 'reward' THEN 1 ELSE 0 END) as reward_count,
                SUM(CASE WHEN type = 'adjustment' THEN 1 ELSE 0 END) as adjustment_count,
                SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END) as total_gained,
                SUM(CASE WHEN amount < 0 THEN ABS(amount) ELSE 0 END) as total_lost,
                (SELECT AVG(credit_score) FROM users) as avg_score
            FROM credit_logs
            """
            params = ()

        result = db_manager.execute_query(sql, params)

        if result and len(result) > 0:
            return result[0]

        return {}

    except Exception as e:
        print(f"获取信用统计失败: {e}")
        return {}


def get_credit_changes_by_arbitration(oid: int, applicant_uid: int, respondent_uid: int) -> Dict[str, Any]:
    """
    根据订单号和双方用户ID获取仲裁相关的信用分变动

    Args:
        oid: 订单ID
        applicant_uid: 申请人用户ID
        respondent_uid: 被申请人用户ID

    Returns:
        包含双方信用分变动的字典
    """
    try:
        sql = """
        SELECT uid, type, amount, reason, before_score, after_score, created_at
        FROM credit_logs
        WHERE related_oid = %s
        AND uid IN (%s, %s)
        AND reason IN ('仲裁胜诉奖励', '仲裁败诉惩罚')
        ORDER BY created_at DESC
        """

        result = db_manager.execute_query(sql, (oid, applicant_uid, respondent_uid))

        print(f"SQL查询结果: {result}")

        credit_changes = {
            'applicant': None,
            'respondent': None
        }

        if result:
            for record in result:
                print(f"处理记录: uid={record['uid']}, amount={record['amount']}, reason={record['reason']}")
                if record['uid'] == applicant_uid:
                    credit_changes['applicant'] = record
                    print(f"分配给申请方: {record}")
                elif record['uid'] == respondent_uid:
                    credit_changes['respondent'] = record
                    print(f"分配给被申请方: {record}")

        print(f"最终信用分变动: {credit_changes}")
        return credit_changes

    except Exception as e:
        print(f"获取仲裁信用分变动失败: {e}")
        return {
            'applicant': None,
            'respondent': None
        }
