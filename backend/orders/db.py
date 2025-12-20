"""
Orders 应用的原生SQL数据库操作模块
"""

from smartshare_backend.db_manager import db_manager
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from decimal import Decimal


def create_order(iid: int, renter_uid: int, start_time: datetime,
                end_time: datetime, daily_rent: Decimal, deposit: Decimal,
                total_rent: Decimal, remark: str = None, owner_uid: int = None) -> Optional[int]:
    """
    创建新订单（符合3NF，不冗余存储owner_uid）。
    为兼容前端/视图层可能传入的 `owner_uid` 参数，本函数接受该参数但不在 orders 表中冗余存储。

    Args:
        iid: 物品ID
        renter_uid: 租客用户ID
        start_time: 租赁开始时间
        end_time: 租赁结束时间
        daily_rent: 日租金
        deposit: 押金
        total_rent: 总租金
        remark: 订单备注

    Returns:
        新创建订单的ID，失败返回None
    """
    try:
        sql = """
        INSERT INTO orders (iid, renter_uid, start_time, end_time,
                   daily_rent, deposit, total_rent, remark, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        # 初始状态设置为待确认，并自动扣款，支付成功后由物主确认
        result = db_manager.execute_insert(sql, (
            iid, renter_uid, start_time, end_time,
            daily_rent, deposit, total_rent, remark, 'pending'
        ))

        return result

    except Exception as e:
        print(f"创建订单失败: {e}")
        return None


def get_order_by_id(oid: int) -> Optional[Dict[str, Any]]:
    """
    根据ID获取订单信息

    Args:
        oid: 订单ID

    Returns:
        订单信息字典，未找到返回None
    """
    try:

        sql = """
        SELECT o.*,
               i.title as item_title, i.campus as item_campus, i.owner_uid as owner_uid,
               i.image_urls as item_image_urls,
               r.username as renter_name, r.phone as renter_phone,
               ow.username as owner_name, ow.phone as owner_phone
        FROM orders o
        LEFT JOIN items i ON o.iid = i.iid
        LEFT JOIN users r ON o.renter_uid = r.uid
        LEFT JOIN users ow ON i.owner_uid = ow.uid
        WHERE o.oid = %s
        """

        result = db_manager.execute_query(sql, (oid,))

        if result and len(result) > 0:
            return result[0]

        return None

    except Exception as e:
        print(f"获取订单失败: {e}")
        return None


def list_orders(limit: int = 20, offset: int = 0, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    """
    获取订单列表

    Args:
        limit: 限制条数
        offset: 偏移量
        filters: 过滤条件字典，支持：
            - renter_uid: 租客ID
            - owner_uid: 物主ID（通过items表获取）
            - iid: 物品ID
            - status: 订单状态
            - start_date: 开始日期（筛选时间范围）
            - end_date: 结束日期

    Returns:
        订单列表
    """
    try:
        # 构建WHERE条件
        where_conditions = []
        params = []

        if filters:
            if filters.get('renter_uid'):
                where_conditions.append("o.renter_uid = %s")
                params.append(filters['renter_uid'])

            if filters.get('owner_uid'):
                where_conditions.append("i.owner_uid = %s")
                params.append(filters['owner_uid'])

            if filters.get('iid'):
                where_conditions.append("o.iid = %s")
                params.append(filters['iid'])

            if filters.get('status'):
                where_conditions.append("o.status = %s")
                params.append(filters['status'])

            if filters.get('start_date'):
                where_conditions.append("o.start_time >= %s")
                params.append(filters['start_date'])

            if filters.get('end_date'):
                where_conditions.append("o.end_time <= %s")
                params.append(filters['end_date'])

        where_clause = ""
        if where_conditions:
            where_clause = "WHERE " + " AND ".join(where_conditions)

        sql = f"""
        SELECT o.*,
               i.title as item_title, i.campus as item_campus, i.owner_uid as owner_uid,
               i.image_urls as item_image_urls,
               r.username as renter_name,
               ow.username as owner_name
        FROM orders o
        LEFT JOIN items i ON o.iid = i.iid
        LEFT JOIN users r ON o.renter_uid = r.uid
        LEFT JOIN users ow ON i.owner_uid = ow.uid
        {where_clause}
        ORDER BY o.created_at DESC
        LIMIT %s OFFSET %s
        """

        params.extend([limit, offset])
        result = db_manager.execute_query(sql, params)

        return result

    except Exception as e:
        print(f"获取订单列表失败: {e}")
        return []


def count_orders(filters: Dict[str, Any] = None) -> int:
    """
    获取订单总数
    """
    try:
        where_conditions = []
        params = []

        if filters:
            if filters.get('renter_uid'):
                where_conditions.append("o.renter_uid = %s")
                params.append(filters['renter_uid'])

            if filters.get('owner_uid'):
                where_conditions.append("i.owner_uid = %s")
                params.append(filters['owner_uid'])

            if filters.get('iid'):
                where_conditions.append("o.iid = %s")
                params.append(filters['iid'])

            if filters.get('status'):
                where_conditions.append("o.status = %s")
                params.append(filters['status'])

        where_clause = ""
        join_sql = ""
        if filters and filters.get('owner_uid'):
            join_sql = "LEFT JOIN items i ON o.iid = i.iid"

        if where_conditions:
            where_clause = "WHERE " + " AND ".join(where_conditions)

        sql = f"SELECT COUNT(*) as count FROM orders o {join_sql} {where_clause}"
        result = db_manager.execute_query(sql, tuple(params), fetch_one=True)
        return result['count'] if result else 0
    except Exception as e:
        print(f"获取订单总数失败: {e}")
        return 0


def update_order(oid: int, updates: Dict[str, Any]) -> bool:
    """
    更新订单信息

    Args:
        oid: 订单ID
        updates: 更新数据字典

    Returns:
        是否更新成功
    """
    try:
        if not updates:
            return False

        # 构建SET子句
        set_clauses = []
        params = []

        allowed_fields = ['status', 'actual_return_time', 'final_total_amount',
             'penalty_amount', 'remark', 'deposit_frozen']

        for field, value in updates.items():
            if field in allowed_fields:
                set_clauses.append(f"{field} = %s")
                params.append(value)

        if not set_clauses:
            return False

        sql = f"UPDATE orders SET {', '.join(set_clauses)} WHERE oid = %s"
        params.append(oid)

        try:
            result = db_manager.execute_update(sql, params)
            return result and result > 0
        except Exception as e:
            msg = str(e)
            # 若因列不存在导致失败，则尝试添加列后重试一次
            if 'Unknown column' in msg and 'deposit_frozen' in msg:
                try:
                    db_manager.execute_update("ALTER TABLE orders ADD COLUMN deposit_frozen DECIMAL(12,2) DEFAULT 0")
                    result = db_manager.execute_update(sql, params)
                    return result and result > 0
                except Exception as e2:
                    print(f"添加列 deposit_frozen 失败: {e2}")
                    return False
            raise

    except Exception as e:
        print(f"更新订单失败: {e}")
        return False


def check_time_conflict(iid: int, start_time: datetime, end_time: datetime,
                       exclude_oid: int = None) -> bool:
    """
    检查时间冲突

    Args:
        iid: 物品ID
        start_time: 开始时间
        end_time: 结束时间
        exclude_oid: 排除的订单ID（用于更新时）

    Returns:
        是否存在冲突（True表示冲突）
    """
    try:
        sql = """
        SELECT COUNT(*) as conflict_count
        FROM orders
        WHERE iid = %s
        AND status NOT IN ('cancelled')
        AND NOT (end_time <= %s OR start_time >= %s)
        """

        params = [iid, start_time, end_time]

        if exclude_oid:
            sql += " AND oid != %s"
            params.append(exclude_oid)

        result = db_manager.execute_query(sql, params)

        if result and len(result) > 0:
            return result[0]['conflict_count'] > 0

        return False

    except Exception as e:
        print(f"检查时间冲突失败: {e}")
        return True  # 出错时认为有冲突，更安全


def get_orders_by_user(uid: int, role: str = 'renter', limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
    """
    根据用户获取订单列表

    Args:
        uid: 用户ID
        role: 角色（renter租客 或 owner物主）
        limit: 限制条数
        offset: 偏移量

    Returns:
        订单列表
    """
    # 通过items表获取owner_uid
    filter_field = 'renter_uid' if role == 'renter' else 'owner_uid'
    return list_orders(limit=limit, offset=offset, filters={filter_field: uid})


def cancel_order(oid: int) -> bool:
    """
    取消订单

    Args:
        oid: 订单ID

    Returns:
        是否取消成功
    """
    return update_order(oid, {'status': 'cancelled'})


def confirm_order(oid: int) -> bool:
    """
    确认订单

    Args:
        oid: 订单ID

    Returns:
        是否确认成功
    """
    return update_order(oid, {'status': 'confirmed'})


def start_order(oid: int) -> bool:
    """
    开始租赁

    Args:
        oid: 订单ID

    Returns:
        是否开始成功
    """
    return update_order(oid, {'status': 'in_progress'})


def complete_order(oid: int, actual_return_time: datetime = None,
                  penalty_amount: float = 0.0) -> bool:
    """
    完成订单

    Args:
        oid: 订单ID
        actual_return_time: 实际归还时间
        penalty_amount: 罚款金额

    Returns:
        是否完成成功
    """
    if actual_return_time is None:
        actual_return_time = datetime.now()

    updates = {
        'status': 'completed',
        'actual_return_time': actual_return_time,
        'penalty_amount': penalty_amount
    }

    # 如果有罚款，需要计算最终金额
    if penalty_amount > 0:
        order = get_order_by_id(oid)
        if order:
            total_amount = order['total_rent'] + order['deposit'] + penalty_amount
            updates['final_total_amount'] = total_amount

    return update_order(oid, updates)
