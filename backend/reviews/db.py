"""
Reviews 应用的原生SQL数据库操作模块
"""

from smartshare_backend.db_manager import db_manager
from typing import List, Dict, Optional, Any


def create_review(oid: int, reviewer_uid: int, reviewee_uid: int, rating: int,
                 comment: str = None, is_anonymous: bool = False) -> Optional[int]:
    """
    创建评论

    Args:
        oid: 订单ID
        reviewer_uid: 评价者用户ID
        reviewee_uid: 被评价者用户ID
        rating: 评分（1-5）
        comment: 评论内容
        is_anonymous: 是否匿名

    Returns:
        新创建评论的ID，失败返回None
    """
    try:
        # 验证评分范围
        if rating < 1 or rating > 5:
            print("评分必须在1-5之间")
            return None

        sql = """
        INSERT INTO reviews (oid, reviewer_uid, reviewee_uid, rating, comment, is_anonymous)
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        result = db_manager.execute_update(sql, (
            oid, reviewer_uid, reviewee_uid, rating, comment, is_anonymous
        ))

        # 处理两种可能的返回格式
        if isinstance(result, dict):
            # 返回字典格式
            if result and result.get('rowcount', 0) > 0:
                return result.get('lastrowid')
        elif isinstance(result, int) and result > 0:
            # 直接返回行数或ID
            return result

        return None

    except Exception as e:
        print(f"创建评论失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def get_review_by_id(rid: int) -> Optional[Dict[str, Any]]:
    """
    根据ID获取评论信息

    Args:
        rid: 评论ID

    Returns:
        评论信息字典，未找到返回None
    """
    try:
        sql = """
        SELECT r.*,
               reviewer.username as reviewer_name,
               reviewer.avatar_url as reviewer_avatar,
               reviewee.username as reviewee_name,
               reviewee.avatar_url as reviewee_avatar,
               o.iid as item_id,
               i.title as item_title
        FROM reviews r
        LEFT JOIN users reviewer ON r.reviewer_uid = reviewer.uid
        LEFT JOIN users reviewee ON r.reviewee_uid = reviewee.uid
        LEFT JOIN orders o ON r.oid = o.oid
        LEFT JOIN items i ON o.iid = i.iid
        WHERE r.rid = %s
        """

        result = db_manager.execute_query(sql, (rid,))

        if result and len(result) > 0:
            return result[0]

        return None

    except Exception as e:
        print(f"获取评论失败: {e}")
        return None


def get_review_by_order(oid: int) -> Optional[Dict[str, Any]]:
    """
    根据订单ID获取评论信息

    Args:
        oid: 订单ID

    Returns:
        评论信息字典，未找到返回None
    """
    try:
        sql = """
        SELECT r.*,
               reviewer.username as reviewer_name,
               reviewer.avatar_url as reviewer_avatar,
               reviewee.username as reviewee_name,
               reviewee.avatar_url as reviewee_avatar,
               o.iid as item_id,
               i.title as item_title
        FROM reviews r
        LEFT JOIN users reviewer ON r.reviewer_uid = reviewer.uid
        LEFT JOIN users reviewee ON r.reviewee_uid = reviewee.uid
        LEFT JOIN orders o ON r.oid = o.oid
        LEFT JOIN items i ON o.iid = i.iid
        WHERE r.oid = %s
        """

        result = db_manager.execute_query(sql, (oid,))

        if result and len(result) > 0:
            return result[0]

        return None

    except Exception as e:
        print(f"获取订单评论失败: {e}")
        return None


def list_reviews(limit: int = 20, offset: int = 0, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    """
    获取评论列表

    Args:
        limit: 限制条数
        offset: 偏移量
        filters: 过滤条件字典，支持：
            - reviewer_uid: 评价者ID
            - reviewee_uid: 被评价者ID
            - rating: 评分
            - min_rating: 最小评分
            - max_rating: 最大评分
            - item_id: 物品ID
            - is_anonymous: 是否匿名

    Returns:
        评论列表
    """
    try:
        # 构建WHERE条件
        where_conditions = []
        params = []

        if filters:
            if filters.get('reviewer_uid'):
                where_conditions.append("r.reviewer_uid = %s")
                params.append(filters['reviewer_uid'])

            if filters.get('reviewee_uid'):
                where_conditions.append("r.reviewee_uid = %s")
                params.append(filters['reviewee_uid'])

            if filters.get('rating'):
                where_conditions.append("r.rating = %s")
                params.append(filters['rating'])

            if filters.get('min_rating'):
                where_conditions.append("r.rating >= %s")
                params.append(filters['min_rating'])

            if filters.get('max_rating'):
                where_conditions.append("r.rating <= %s")
                params.append(filters['max_rating'])

            if filters.get('item_id'):
                where_conditions.append("o.iid = %s")
                params.append(filters['item_id'])

            if filters.get('is_anonymous') is not None:
                where_conditions.append("r.is_anonymous = %s")
                params.append(filters['is_anonymous'])

        where_clause = ""
        if where_conditions:
            where_clause = "WHERE " + " AND ".join(where_conditions)

        sql = f"""
        SELECT r.*,
               reviewer.username as reviewer_name,
               reviewer.avatar_url as reviewer_avatar,
               reviewee.username as reviewee_name,
               reviewee.avatar_url as reviewee_avatar,
               o.iid as item_id,
               i.title as item_title
        FROM reviews r
        LEFT JOIN users reviewer ON r.reviewer_uid = reviewer.uid
        LEFT JOIN users reviewee ON r.reviewee_uid = reviewee.uid
        LEFT JOIN orders o ON r.oid = o.oid
        LEFT JOIN items i ON o.iid = i.iid
        {where_clause}
        ORDER BY r.created_at DESC
        LIMIT %s OFFSET %s
        """

        params.extend([limit, offset])
        result = db_manager.execute_query(sql, params)

        return result

    except Exception as e:
        print(f"获取评论列表失败: {e}")
        return []


def get_reviews_by_user(uid: int, role: str = 'all', limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
    """
    根据用户获取评论列表

    Args:
        uid: 用户ID
        role: 角色 ('reviewer', 'reviewee', 'all')
        limit: 限制条数
        offset: 偏移量

    Returns:
        评论列表
    """
    try:
        filters = {}

        if role == 'reviewer':
            filters['reviewer_uid'] = uid
        elif role == 'reviewee':
            filters['reviewee_uid'] = uid
        elif role == 'all':
            # 需要特殊处理，用户既可能是评价者也可能是被评价者
            sql = """
            SELECT r.*,
                   reviewer.username as reviewer_name,
                   reviewer.avatar_url as reviewer_avatar,
                   reviewee.username as reviewee_name,
                   reviewee.avatar_url as reviewee_avatar,
                   o.iid as item_id,
                   i.title as item_title
            FROM reviews r
            LEFT JOIN users reviewer ON r.reviewer_uid = reviewer.uid
            LEFT JOIN users reviewee ON r.reviewee_uid = reviewee.uid
            LEFT JOIN orders o ON r.oid = o.oid
            LEFT JOIN items i ON o.iid = i.iid
            WHERE (r.reviewer_uid = %s OR r.reviewee_uid = %s)
            ORDER BY r.created_at DESC
            LIMIT %s OFFSET %s
            """

            result = db_manager.execute_query(sql, (uid, uid, limit, offset))
            return result

        return list_reviews(limit=limit, offset=offset, filters=filters)

    except Exception as e:
        print(f"获取用户评论失败: {e}")
        return []


def get_reviews_by_item(item_id: int, limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
    """
    根据物品获取评论列表

    Args:
        item_id: 物品ID
        limit: 限制条数
        offset: 偏移量

    Returns:
        评论列表
    """
    return list_reviews(limit=limit, offset=offset, filters={'item_id': item_id})


def update_review(rid: int, updates: Dict[str, Any]) -> bool:
    """
    更新评论信息

    Args:
        rid: 评论ID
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

        allowed_fields = ['rating', 'comment', 'is_anonymous']

        for field, value in updates.items():
            if field in allowed_fields:
                if field == 'rating' and (value < 1 or value > 5):
                    print("评分必须在1-5之间")
                    return False
                set_clauses.append(f"{field} = %s")
                params.append(value)

        if not set_clauses:
            return False

        sql = f"UPDATE reviews SET {', '.join(set_clauses)} WHERE rid = %s"
        params.append(rid)

        result = db_manager.execute_update(sql, params)
        return result and result.get('rowcount', 0) > 0

    except Exception as e:
        print(f"更新评论失败: {e}")
        return False


def delete_review(rid: int) -> bool:
    """
    删除评论

    Args:
        rid: 评论ID

    Returns:
        是否删除成功
    """
    try:
        sql = "DELETE FROM reviews WHERE rid = %s"
        result = db_manager.execute_update(sql, (rid,))
        return result and result.get('rowcount', 0) > 0

    except Exception as e:
        print(f"删除评论失败: {e}")
        return False


def check_can_review_order(oid: int, reviewer_uid: int) -> tuple:
    """
    检查是否可以评价订单

    Args:
        oid: 订单ID
        reviewer_uid: 评价者ID

    Returns:
        (True/False, reason_message)
    """
    try:
        # 检查订单是否存在且已完成，通过JOIN获取物品的owner_uid
        sql = """
        SELECT o.status, o.renter_uid, i.owner_uid
        FROM orders o
        LEFT JOIN items i ON o.iid = i.iid
        WHERE o.oid = %s
        """

        result = db_manager.execute_query(sql, (oid,))

        if not result or len(result) == 0:
            print(f"订单 {oid} 不存在")
            return False, "订单不存在"

        order = result[0]
        owner_uid = order.get('owner_uid')
        print(f"订单状态: {order['status']}, 租客: {order['renter_uid']}, 物主: {owner_uid}, 当前用户: {reviewer_uid}")

        # 检查订单状态
        if order['status'] != 'completed':
            print(f"订单状态为 {order['status']}，无法评价")
            return False, f"订单状态为 {order['status']}，只有已完成的订单才能评价"

        # 检查用户是否是订单参与者
        if reviewer_uid not in [order['renter_uid'], owner_uid]:
            print(f"用户 {reviewer_uid} 不是订单参与者")
            return False, "只有订单的租客或物主才能评价"

        # 检查是否已经评价过
        existing_review = get_review_by_order(oid)
        if existing_review:
            print(f"订单 {oid} 已被评价")
            return False, "该订单已有评价，无法重复评价"

        print(f"订单 {oid} 可以被用户 {reviewer_uid} 评价")
        return True, "可以评价"

    except Exception as e:
        print(f"检查评价权限失败: {e}")
        return False, f"检查权限出错: {str(e)}"


def get_user_rating_statistics(uid: int) -> Dict[str, Any]:
    """
    获取用户评分统计

    Args:
        uid: 用户ID

    Returns:
        统计信息字典
    """
    try:
        sql = """
        SELECT
            COUNT(*) as total_reviews,
            AVG(rating) as avg_rating,
            SUM(CASE WHEN rating = 5 THEN 1 ELSE 0 END) as five_star_count,
            SUM(CASE WHEN rating = 4 THEN 1 ELSE 0 END) as four_star_count,
            SUM(CASE WHEN rating = 3 THEN 1 ELSE 0 END) as three_star_count,
            SUM(CASE WHEN rating = 2 THEN 1 ELSE 0 END) as two_star_count,
            SUM(CASE WHEN rating = 1 THEN 1 ELSE 0 END) as one_star_count
        FROM reviews
        WHERE reviewee_uid = %s
        """

        result = db_manager.execute_query(sql, (uid,))

        if result and len(result) > 0:
            stats = result[0]
            # 添加评分分布百分比
            total = stats['total_reviews']
            if total > 0:
                stats['five_star_percentage'] = round((stats['five_star_count'] / total) * 100, 2)
                stats['four_star_percentage'] = round((stats['four_star_count'] / total) * 100, 2)
                stats['three_star_percentage'] = round((stats['three_star_count'] / total) * 100, 2)
                stats['two_star_percentage'] = round((stats['two_star_count'] / total) * 100, 2)
                stats['one_star_percentage'] = round((stats['one_star_count'] / total) * 100, 2)
            else:
                stats['five_star_percentage'] = 0
                stats['four_star_percentage'] = 0
                stats['three_star_percentage'] = 0
                stats['two_star_percentage'] = 0
                stats['one_star_percentage'] = 0

            return stats

        return {
            'total_reviews': 0,
            'avg_rating': 0,
            'five_star_count': 0,
            'four_star_count': 0,
            'three_star_count': 0,
            'two_star_count': 0,
            'one_star_count': 0,
            'five_star_percentage': 0,
            'four_star_percentage': 0,
            'three_star_percentage': 0,
            'two_star_percentage': 0,
            'one_star_percentage': 0
        }

    except Exception as e:
        print(f"获取用户评分统计失败: {e}")
        return {}


def get_item_rating_statistics(item_id: int) -> Dict[str, Any]:
    """
    获取物品评分统计

    Args:
        item_id: 物品ID

    Returns:
        统计信息字典
    """
    try:
        sql = """
        SELECT
            COUNT(*) as total_reviews,
            AVG(rating) as avg_rating,
            SUM(CASE WHEN rating = 5 THEN 1 ELSE 0 END) as five_star_count,
            SUM(CASE WHEN rating = 4 THEN 1 ELSE 0 END) as four_star_count,
            SUM(CASE WHEN rating = 3 THEN 1 ELSE 0 END) as three_star_count,
            SUM(CASE WHEN rating = 2 THEN 1 ELSE 0 END) as two_star_count,
            SUM(CASE WHEN rating = 1 THEN 1 ELSE 0 END) as one_star_count
        FROM reviews r
        JOIN orders o ON r.oid = o.oid
        WHERE o.iid = %s
        """

        result = db_manager.execute_query(sql, (item_id,))

        if result and len(result) > 0:
            return result[0]

        return {
            'total_reviews': 0,
            'avg_rating': 0,
            'five_star_count': 0,
            'four_star_count': 0,
            'three_star_count': 0,
            'two_star_count': 0,
            'one_star_count': 0
        }

    except Exception as e:
        print(f"获取物品评分统计失败: {e}")
        return {}