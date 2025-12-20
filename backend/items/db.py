"""
Items 应用的原生SQL数据库操作模块
"""

from smartshare_backend.db_manager import db_manager
import json
from decimal import Decimal
from typing import List, Dict, Optional, Any


def create_item(owner_uid: int, cid: int, title: str, description: str,
                campus: str, location: str, daily_rent: float, deposit: float,
                image_urls: List[str] = None) -> Optional[int]:
    """
    创建新物品

    Args:
        owner_uid: 所有者用户ID
        cid: 分类ID
        title: 物品标题
        description: 物品描述
        campus: 所在校区
        location: 具体位置
        daily_rent: 日租金
        deposit: 押金
        image_urls: 物品图片链接列表

    Returns:
        新创建物品的ID，失败返回None
    """
    try:
        # 将图片链接列表转换为JSON字符串
        image_urls_json = json.dumps(image_urls) if image_urls else None

        sql = """
        INSERT INTO items (owner_uid, cid, title, description, campus, location,
                          daily_rent, deposit, image_urls)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        result = db_manager.execute_insert(sql, (
            owner_uid, cid, title, description, campus, location,
            daily_rent, deposit, image_urls_json
        ))

        return result

    except Exception as e:
        print(f"创建物品失败: {e}")
        return None


def get_item_by_id(iid: int) -> Optional[Dict[str, Any]]:
    """
    根据ID获取物品信息

    Args:
        iid: 物品ID

    Returns:
        物品信息字典，未找到返回None
    """
    try:
        sql = """
        SELECT i.*, c.cname as category_name, u.username as owner_name
        FROM items i
        LEFT JOIN categories c ON i.cid = c.cid
        LEFT JOIN users u ON i.owner_uid = u.uid
        WHERE i.iid = %s
        """

        result = db_manager.execute_query(sql, (iid,))

        if result and len(result) > 0:
            item = result[0]
            # 处理JSON字段
            if item.get('image_urls'):
                try:
                    item['image_urls'] = json.loads(item['image_urls'])
                except:
                    item['image_urls'] = []
            else:
                item['image_urls'] = []

            return item

        return None

    except Exception as e:
        print(f"获取物品失败: {e}")
        return None


def list_items(limit: int = 20, offset: int = 0, filters: Dict[str, Any] = None,
                sort_by: str = 'created_at', sort_order: str = 'desc') -> List[Dict[str, Any]]:
    """
    获取物品列表

    Args:
        limit: 限制条数
        offset: 偏移量
        filters: 过滤条件字典，支持：
            - cid: 分类ID
            - campus: 校区
            - status: 状态
            - owner_uid: 所有者ID
            - min_rent: 最小日租金
            - max_rent: 最大日租金
            - search: 搜索关键词（标题、描述）
        sort_by: 排序字段，支持：created_at, view_count, rent_count, daily_rent, title
        sort_order: 排序方向，asc 或 desc

    Returns:
        物品列表
    """
    try:
        # 构建WHERE条件
        where_conditions = []
        params = []

        if filters:
            if filters.get('cid'):
                where_conditions.append("i.cid = %s")
                params.append(filters['cid'])

            if filters.get('campus'):
                where_conditions.append("i.campus = %s")
                params.append(filters['campus'])

            if filters.get('status'):
                where_conditions.append("i.status = %s")
                params.append(filters['status'])

            if filters.get('owner_uid'):
                where_conditions.append("i.owner_uid = %s")
                params.append(filters['owner_uid'])

            if filters.get('min_rent'):
                where_conditions.append("i.daily_rent >= %s")
                params.append(filters['min_rent'])

            if filters.get('max_rent'):
                where_conditions.append("i.daily_rent <= %s")
                params.append(filters['max_rent'])

            if filters.get('search'):
                where_conditions.append("(i.title LIKE %s OR i.description LIKE %s)")
                search_pattern = f"%{filters['search']}%"
                params.extend([search_pattern, search_pattern])

        where_clause = ""
        if where_conditions:
            where_clause = "WHERE " + " AND ".join(where_conditions)

        # 默认排除被标记为 removed 的物品，除非明确传入 status 过滤
        if not filters or 'status' not in (filters or {}):
            if where_clause:
                where_clause += " AND i.status != 'removed'"
            else:
                where_clause = "WHERE i.status != 'removed'"

        # 验证排序字段，防止SQL注入
        allowed_sort_fields = {
            'created_at', 'view_count', 'rent_count', 'daily_rent', 'title'
        }
        if sort_by not in allowed_sort_fields:
            sort_by = 'created_at'

        # 验证排序方向
        sort_order = sort_order.lower()
        if sort_order not in ('asc', 'desc'):
            sort_order = 'desc'

        sql = f"""
        SELECT i.*, c.cname as category_name, u.username as owner_name
        FROM items i
        LEFT JOIN categories c ON i.cid = c.cid
        LEFT JOIN users u ON i.owner_uid = u.uid
        {where_clause}
        ORDER BY i.{sort_by} {sort_order.upper()}
        LIMIT %s OFFSET %s
        """

        params.extend([limit, offset])
        result = db_manager.execute_query(sql, params)

        # 处理JSON字段
        for item in result:
            if item.get('image_urls'):
                try:
                    item['image_urls'] = json.loads(item['image_urls'])
                except:
                    item['image_urls'] = []
            else:
                item['image_urls'] = []

        return result

    except Exception as e:
        print(f"获取物品列表失败: {e}")
        return []


def count_items(filters: Dict[str, Any] = None) -> int:
    """
    获取物品总数

    Args:
        filters: 过滤条件字典

    Returns:
        物品总数
    """
    try:
        # 构建WHERE条件
        where_conditions = []
        params = []

        if filters:
            if filters.get('cid'):
                where_conditions.append("cid = %s")
                params.append(filters['cid'])

            if filters.get('campus'):
                where_conditions.append("campus = %s")
                params.append(filters['campus'])

            if filters.get('status'):
                where_conditions.append("status = %s")
                params.append(filters['status'])

            if filters.get('owner_uid'):
                where_conditions.append("owner_uid = %s")
                params.append(filters['owner_uid'])

            if filters.get('min_rent'):
                where_conditions.append("daily_rent >= %s")
                params.append(filters['min_rent'])

            if filters.get('max_rent'):
                where_conditions.append("daily_rent <= %s")
                params.append(filters['max_rent'])

            if filters.get('search'):
                where_conditions.append("(title LIKE %s OR description LIKE %s)")
                search_pattern = f"%{filters['search']}%"
                params.extend([search_pattern, search_pattern])

        where_clause = ""
        if where_conditions:
            where_clause = "WHERE " + " AND ".join(where_conditions)

        # 默认排除被标记为 removed 的物品
        if not filters or 'status' not in (filters or {}):
            if where_clause:
                where_clause += " AND status != 'removed'"
            else:
                where_clause = "WHERE status != 'removed'"

        sql = f"SELECT COUNT(*) as total FROM items {where_clause}"
        result = db_manager.execute_query(sql, params, fetch_one=True)

        return result['total'] if result else 0

    except Exception as e:
        print(f"获取物品总数失败: {e}")
        return 0
        return []


def update_item(iid: int, updates: Dict[str, Any]) -> bool:
    """
    更新物品信息

    Args:
        iid: 物品ID
        updates: 更新数据字典

    Returns:
        是否更新成功
    """
    try:
        print(f"[DEBUG] update_item: iid={iid}, updates={updates}")

        if not updates:
            print("[DEBUG] 没有更新数据")
            return False

        # 构建SET子句
        set_clauses = []
        params = []

        allowed_fields = ['title', 'description', 'campus', 'location',
                         'daily_rent', 'deposit', 'status', 'image_urls', 'cid']

        for field, value in updates.items():
            if field in allowed_fields:
                set_clauses.append(f"{field} = %s")
                if field == 'image_urls' and isinstance(value, list):
                    # 将列表转换为JSON字符串
                    params.append(json.dumps(value))
                else:
                    params.append(value)
            else:
                print(f"[DEBUG] 跳过不允许的字段: {field}")

        if not set_clauses:
            print("[DEBUG] 没有有效的更新字段")
            return False

        sql = f"UPDATE items SET {', '.join(set_clauses)} WHERE iid = %s"
        params.append(iid)

        print(f"[DEBUG] SQL: {sql}")
        print(f"[DEBUG] 参数: {params}")

        result = db_manager.execute_update(sql, params)
        print(f"[DEBUG] 更新结果: {result}")
        return result > 0

    except Exception as e:
        print(f"更新物品失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def delete_item(iid: int) -> bool:
    """
    删除物品（软删除，设置状态为removed）

    Args:
        iid: 物品ID

    Returns:
        是否删除成功
    """
    try:
        sql = "UPDATE items SET status = 'removed' WHERE iid = %s"
        result = db_manager.execute_update(sql, (iid,))
        # db_manager.execute_update 返回受影响行数（int），直接判断 > 0
        return bool(result and result > 0)
    except Exception as e:
        print(f"删除物品失败: {e}")
        return False


def increment_view_count(iid: int) -> bool:
    """
    增加物品浏览次数

    Args:
        iid: 物品ID

    Returns:
        是否更新成功
    """
    try:
        sql = "UPDATE items SET view_count = view_count + 1 WHERE iid = %s"
        result = db_manager.execute_update(sql, (iid,))
        return result and result.get('rowcount', 0) > 0

    except Exception as e:
        print(f"更新浏览次数失败: {e}")
        return False


def update_rating(iid: int) -> bool:
    """
    更新物品平均评分（基于reviews表计算）

    Args:
        iid: 物品ID

    Returns:
        是否更新成功
    """
    try:
        sql = """
        UPDATE items
        SET avg_rating = (
            SELECT COALESCE(AVG(rating), 0.00)
            FROM reviews
            WHERE target_type = 'item' AND target_id = %s
        )
        WHERE iid = %s
        """

        result = db_manager.execute_update(sql, (iid, iid))
        return result and result.get('rowcount', 0) > 0

    except Exception as e:
        print(f"更新平均评分失败: {e}")
        return False


def get_items_by_category(cid: int, limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
    """
    根据分类获取物品列表

    Args:
        cid: 分类ID
        limit: 限制条数
        offset: 偏移量

    Returns:
        物品列表
    """
    return list_items(limit=limit, offset=offset, filters={'cid': cid, 'status': 'available'})


def get_items_by_owner(owner_uid: int, limit: int = 20, offset: int = 0, status: str = None) -> List[Dict[str, Any]]:
    """
    根据所有者获取物品列表

    Args:
        owner_uid: 所有者用户ID
        limit: 限制条数
        offset: 偏移量
        status: 状态过滤

    Returns:
        物品列表
    """
    filters = {'owner_uid': owner_uid}
    if status and status != 'all':
        filters['status'] = status
    return list_items(limit=limit, offset=offset, filters=filters)


# ==========================================
# 收藏功能相关的数据库操作
# ==========================================

def add_favorite(uid: int, iid: int) -> bool:
    """
    添加收藏

    Args:
        uid: 用户ID
        iid: 物品ID

    Returns:
        是否成功
    """
    try:
        # 读取 users.favorites JSON 字段，解析、更新、写回
        sql = "SELECT favorites FROM users WHERE uid = %s LIMIT 1"
        res = db_manager.execute_query(sql, (uid,))
        favs = []
        if res and len(res) > 0 and res[0].get('favorites'):
            try:
                favs = json.loads(res[0].get('favorites'))
            except Exception:
                favs = []

        if iid in favs:
            return True

        favs.append(iid)
        update_sql = "UPDATE users SET favorites = %s WHERE uid = %s"
        try:
            db_manager.execute_update(update_sql, (json.dumps(favs), uid))
        except Exception as e:
            # 如果 users 表中没有 favorites 列，尝试自动添加该列并重试
            msg = str(e).lower()
            if 'unknown column' in msg or 'doesn\'t have a column' in msg or 'invalid column name' in msg:
                try:
                    alter_sql = "ALTER TABLE users ADD COLUMN favorites JSON"
                    db_manager.execute_update(alter_sql)
                    db_manager.execute_update(update_sql, (json.dumps(favs), uid))
                except Exception as e2:
                    print(f"尝试创建 favorites 列并更新失败: {e2}")
                    return False
            else:
                print(f"添加收藏时SQL执行失败: {e}")
                return False

        return True
    except Exception as e:
        print(f"添加收藏失败: {e}")
        return False


def remove_favorite(uid: int, iid: int) -> bool:
    """
    移除收藏

    Args:
        uid: 用户ID
        iid: 物品ID

    Returns:
        是否成功
    """
    try:
        sql = "SELECT favorites FROM users WHERE uid = %s LIMIT 1"
        res = db_manager.execute_query(sql, (uid,))
        favs = []
        if res and len(res) > 0 and res[0].get('favorites'):
            try:
                favs = json.loads(res[0].get('favorites'))
            except Exception:
                favs = []

        if iid in favs:
            favs = [x for x in favs if x != iid]
            update_sql = "UPDATE users SET favorites = %s WHERE uid = %s"
            db_manager.execute_update(update_sql, (json.dumps(favs), uid))
            return True
        return False
    except Exception as e:
        print(f"移除收藏失败: {e}")
        return False


def check_favorite(uid: int, iid: int) -> bool:
    """
    检查是否已收藏

    Args:
        uid: 用户ID
        iid: 物品ID

    Returns:
        是否已收藏
    """
    try:
        sql = "SELECT favorites FROM users WHERE uid = %s LIMIT 1"
        res = db_manager.execute_query(sql, (uid,))
        if not res or len(res) == 0:
            return False
        favs_raw = res[0].get('favorites')
        if not favs_raw:
            return False
        try:
            favs = json.loads(favs_raw)
        except Exception:
            favs = []
        return iid in favs
    except Exception as e:
        print(f"检查收藏失败: {e}")
        return False


def get_user_favorites(uid: int, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
    """
    获取用户的收藏列表

    Args:
        uid: 用户ID
        limit: 限制条数
        offset: 偏移量

    Returns:
        收藏的物品列表
    """
    try:
        # 读取用户 favorites 列表并按偏移/限制返回对应 items
        sql = "SELECT favorites FROM users WHERE uid = %s LIMIT 1"
        res = db_manager.execute_query(sql, (uid,))
        favs = []
        if res and len(res) > 0 and res[0].get('favorites'):
            try:
                favs = json.loads(res[0].get('favorites'))
            except Exception:
                favs = []

        if not favs:
            return []

        # slice according to offset/limit
        sliced = favs[offset: offset + limit]
        if not sliced:
            return []

        # build placeholders
        placeholders = ','.join(['%s'] * len(sliced))
        sql = f"""
        SELECT i.*, c.cname as category_name, u.username as owner_name, u.avatar_url as owner_avatar
        FROM items i
        LEFT JOIN categories c ON i.cid = c.cid
        LEFT JOIN users u ON i.owner_uid = u.uid
        WHERE i.iid IN ({placeholders})
        ORDER BY FIELD(i.iid, {placeholders})
        """
        params = sliced + sliced
        result = db_manager.execute_query(sql, params)

        # 处理JSON字段
        for item in result:
            if item.get('image_urls'):
                try:
                    item['image_urls'] = json.loads(item['image_urls'])
                except:
                    item['image_urls'] = []
            else:
                item['image_urls'] = []

        return result
    except Exception as e:
        print(f"获取收藏列表失败: {e}")
        return []


def count_user_favorites(uid: int) -> int:
    """
    获取用户的收藏总数
    """
    try:
        sql = "SELECT favorites FROM users WHERE uid = %s LIMIT 1"
        res = db_manager.execute_query(sql, (uid,))
        if res and len(res) > 0 and res[0].get('favorites'):
            try:
                favs = json.loads(res[0].get('favorites'))
                return len(favs)
            except Exception:
                return 0
        return 0
    except Exception as e:
        print(f"Error counting user favorites: {e}")
        return 0
