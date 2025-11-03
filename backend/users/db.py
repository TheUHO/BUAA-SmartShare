from typing import Optional, Dict, Any, List
from smartshare_backend.db_manager import get_db_manager


def create_user(username: str, email: str, password_hash: str, role: str = 'student',
                phone: Optional[str] = None, coin: float = 0.0,
                credit_score: int = 100, avatar_url: Optional[str] = None,
                student_id: Optional[str] = None) -> int:
    """创建用户，返回新用户的 uid（失败返回 -1）"""
    db = get_db_manager()
    sql = ("INSERT INTO users (username, email, password_hash, phone, coin, role, credit_score, avatar_url, student_id)"
           " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)")
    params = (username, email, password_hash, phone, coin, role, credit_score, avatar_url, student_id)
    result = db.execute_update(sql, params)
    if result and result.get('rowcount', 0) > 0:
        return result.get('lastrowid', -1)
    return -1


def get_user_by_id(uid: int) -> Optional[Dict[str, Any]]:
    db = get_db_manager()
    sql = "SELECT uid, username, email, phone, coin, role, credit_score, avatar_url, student_id, created_at, is_active FROM users WHERE uid = %s"
    res = db.execute_query(sql, (uid,), fetch_all=False)
    if not res:
        return None
    fields = ['uid', 'username', 'email', 'phone', 'coin', 'role', 'credit_score', 'avatar_url', 'student_id', 'created_at', 'is_active']
    return dict(zip(fields, res))


def list_users(limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
    db = get_db_manager()
    sql = "SELECT uid, username, email, phone, coin, role, credit_score, avatar_url, student_id, created_at, is_active FROM users ORDER BY uid DESC LIMIT %s OFFSET %s"
    res = db.execute_query(sql, (limit, offset))
    fields = ['uid', 'username', 'email', 'phone', 'coin', 'role', 'credit_score', 'avatar_url', 'student_id', 'created_at', 'is_active']
    return [dict(zip(fields, row)) for row in res] if res else []


def update_user(uid: int, updates: Dict[str, Any]) -> bool:
    """更新用户字段，updates为字段->值的字典"""
    if not updates:
        return False
    allowed = {'username', 'email', 'password_hash', 'phone', 'coin', 'role', 'credit_score', 'avatar_url', 'student_id', 'is_active'}
    sets = []
    params = []
    for k, v in updates.items():
        if k in allowed:
            sets.append(f"{k} = %s")
            params.append(v)
    if not sets:
        return False
    params.append(uid)
    sql = f"UPDATE users SET {', '.join(sets)} WHERE uid = %s"
    db = get_db_manager()
    result = db.execute_update(sql, tuple(params))
    return result and result.get('rowcount', 0) > 0


def delete_user(uid: int) -> bool:
    db = get_db_manager()
    sql = "DELETE FROM users WHERE uid = %s"
    result = db.execute_update(sql, (uid,))
    return result and result.get('rowcount', 0) > 0
