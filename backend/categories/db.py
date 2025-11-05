"""
Categories 应用的原生SQL数据库操作模块
"""

from smartshare_backend.db_manager import get_db_manager
from typing import List, Dict, Optional, Any


def create_category(cname: str, description: str = None, parent_id: int = None,
                   icon_url: str = None, sort_order: int = 0) -> Optional[int]:
    """
    创建新分类
    
    Args:
        cname: 分类名称
        description: 分类描述
        parent_id: 父分类ID（支持层级分类）
        icon_url: 分类图标URL
        sort_order: 排序权重
    
    Returns:
        新创建分类的ID，失败返回None
    """
    try:
        sql = """
        INSERT INTO categories (cname, description, parent_id, icon_url, sort_order)
        VALUES (%s, %s, %s, %s, %s)
        """
        
        result = get_db_manager().execute_update(sql, (
            cname, description, parent_id, icon_url, sort_order
        ))
        
        if result and result.get('rowcount', 0) > 0:
            return result.get('lastrowid')
        
        return None
        
    except Exception as e:
        print(f"创建分类失败: {e}")
        return None


def get_category_by_id(cid: int) -> Optional[Dict[str, Any]]:
    """
    根据ID获取分类信息
    
    Args:
        cid: 分类ID
    
    Returns:
        分类信息字典，未找到返回None
    """
    try:
        sql = """
        SELECT c.*, p.cname as parent_name,
               (SELECT COUNT(*) FROM categories WHERE parent_id = c.cid) as child_count,
               (SELECT COUNT(*) FROM items WHERE cid = c.cid) as item_count
        FROM categories c
        LEFT JOIN categories p ON c.parent_id = p.cid
        WHERE c.cid = %s
        """
        
        result = get_db_manager().execute_query(sql, (cid,))
        
        if result and len(result) > 0:
            return result[0]
        
        return None
        
    except Exception as e:
        print(f"获取分类失败: {e}")
        return None


def list_categories(limit: int = 50, offset: int = 0, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    """
    获取分类列表
    
    Args:
        limit: 限制条数
        offset: 偏移量
        filters: 过滤条件字典，支持：
            - parent_id: 父分类ID（None表示根分类）
            - is_active: 是否启用
            - search: 搜索关键词（分类名称、描述）
    
    Returns:
        分类列表
    """
    try:
        # 构建WHERE条件
        where_conditions = []
        params = []
        
        if filters:
            if 'parent_id' in filters:
                if filters['parent_id'] is None:
                    where_conditions.append("c.parent_id IS NULL")
                else:
                    where_conditions.append("c.parent_id = %s")
                    params.append(filters['parent_id'])
            
            if filters.get('is_active') is not None:
                where_conditions.append("c.is_active = %s")
                params.append(filters['is_active'])
            
            if filters.get('search'):
                where_conditions.append("(c.cname LIKE %s OR c.description LIKE %s)")
                search_pattern = f"%{filters['search']}%"
                params.extend([search_pattern, search_pattern])
        
        where_clause = ""
        if where_conditions:
            where_clause = "WHERE " + " AND ".join(where_conditions)
        
        sql = f"""
        SELECT c.*, p.cname as parent_name,
               (SELECT COUNT(*) FROM categories WHERE parent_id = c.cid) as child_count,
               (SELECT COUNT(*) FROM items WHERE cid = c.cid) as item_count
        FROM categories c
        LEFT JOIN categories p ON c.parent_id = p.cid
        {where_clause}
        ORDER BY c.sort_order, c.cname
        LIMIT %s OFFSET %s
        """
        
        params.extend([limit, offset])
        result = get_db_manager().execute_query(sql, params)
        
        return result
        
    except Exception as e:
        print(f"获取分类列表失败: {e}")
        return []


def update_category(cid: int, updates: Dict[str, Any]) -> bool:
    """
    更新分类信息
    
    Args:
        cid: 分类ID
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
        
        allowed_fields = ['cname', 'description', 'parent_id', 'icon_url', 'sort_order', 'is_active']
        
        for field, value in updates.items():
            if field in allowed_fields:
                set_clauses.append(f"{field} = %s")
                params.append(value)
        
        if not set_clauses:
            return False
        
        sql = f"UPDATE categories SET {', '.join(set_clauses)} WHERE cid = %s"
        params.append(cid)
        
        result = get_db_manager().execute_update(sql, params)
        return result and result.get('rowcount', 0) > 0
        
    except Exception as e:
        print(f"更新分类失败: {e}")
        return False


def delete_category(cid: int) -> bool:
    """
    删除分类（软删除，设置为非活跃状态）
    
    Args:
        cid: 分类ID
    
    Returns:
        是否删除成功
    """
    try:
        sql = "UPDATE categories SET is_active = FALSE WHERE cid = %s"
        result = get_db_manager().execute_update(sql, (cid,))
        return result and result.get('rowcount', 0) > 0
        
    except Exception as e:
        print(f"删除分类失败: {e}")
        return False


def get_root_categories() -> List[Dict[str, Any]]:
    """
    获取根分类列表（没有父分类的分类）
    
    Returns:
        根分类列表
    """
    return list_categories(filters={'parent_id': None, 'is_active': True})


def get_child_categories(parent_id: int) -> List[Dict[str, Any]]:
    """
    获取指定分类的子分类
    
    Args:
        parent_id: 父分类ID
    
    Returns:
        子分类列表
    """
    return list_categories(filters={'parent_id': parent_id, 'is_active': True})


def get_category_tree(root_id: int = None) -> List[Dict[str, Any]]:
    """
    获取分类树结构
    
    Args:
        root_id: 根分类ID，None表示获取所有根分类的树
    
    Returns:
        分类树列表
    """
    try:
        if root_id is None:
            # 获取所有根分类
            root_categories = get_root_categories()
        else:
            # 获取指定分类及其子分类
            root_category = get_category_by_id(root_id)
            if not root_category:
                return []
            root_categories = [root_category]
        
        def build_tree(categories):
            """递归构建分类树"""
            for category in categories:
                cid = category['cid']
                children = get_child_categories(cid)
                category['children'] = build_tree(children) if children else []
            return categories
        
        return build_tree(root_categories)
        
    except Exception as e:
        print(f"获取分类树失败: {e}")
        return []


def get_category_path(cid: int) -> List[Dict[str, Any]]:
    """
    获取分类的完整路径（从根分类到当前分类）
    
    Args:
        cid: 分类ID
    
    Returns:
        分类路径列表，按从根到当前的顺序
    """
    try:
        path = []
        current_id = cid
        
        while current_id:
            category = get_category_by_id(current_id)
            if not category:
                break
            
            path.insert(0, category)  # 插入到开头
            current_id = category.get('parent_id')
        
        return path
        
    except Exception as e:
        print(f"获取分类路径失败: {e}")
        return []


def move_category(cid: int, new_parent_id: int = None) -> bool:
    """
    移动分类到新的父分类下
    
    Args:
        cid: 要移动的分类ID
        new_parent_id: 新的父分类ID，None表示移动到根级别
    
    Returns:
        是否移动成功
    """
    try:
        # 检查是否会创建循环引用
        if new_parent_id:
            path = get_category_path(new_parent_id)
            for category in path:
                if category['cid'] == cid:
                    print("错误：不能将分类移动到其子分类下")
                    return False
        
        return update_category(cid, {'parent_id': new_parent_id})
        
    except Exception as e:
        print(f"移动分类失败: {e}")
        return False


def reorder_categories(category_orders: List[Dict[str, int]]) -> bool:
    """
    批量调整分类排序
    
    Args:
        category_orders: 分类排序列表，每个元素包含 {'cid': 分类ID, 'sort_order': 排序值}
    
    Returns:
        是否调整成功
    """
    try:
        for item in category_orders:
            cid = item.get('cid')
            sort_order = item.get('sort_order')
            if cid and sort_order is not None:
                if not update_category(cid, {'sort_order': sort_order}):
                    return False
        
        return True
        
    except Exception as e:
        print(f"调整分类排序失败: {e}")
        return False