from typing import Optional, Dict, Any, List
from smartshare_backend.db_manager import get_db_manager
import json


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
    res = db.execute_query(sql, (uid,), fetch_one=True)
    if not res:
        return None
    return res  # 返回字典，因为使用了DictCursor


def list_users(limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
    db = get_db_manager()
    sql = "SELECT uid, username, email, phone, coin, role, credit_score, avatar_url, student_id, created_at, is_active FROM users ORDER BY uid DESC LIMIT %s OFFSET %s"
    res = db.execute_query(sql, (limit, offset))
    return res if res else []


def count_users() -> int:
    """获取用户总数"""
    db = get_db_manager()
    sql = "SELECT COUNT(*) as total FROM users"
    res = db.execute_query(sql, fetch_one=True)
    return res['total'] if res else 0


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
    try:
        # 先检查用户是否存在，以便在更新0行时判断是值未变还是用户不存在
        check_sql = "SELECT uid FROM users WHERE uid = %s"
        existing = db.execute_query(check_sql, (uid,))

        result = db.execute_update(sql, tuple(params))

        # execute_update 返回受影响的行数
        # 如果是0，可能是新值和旧值相同，只要用户存在就返回True
        if result == 0:
            return len(existing) > 0
        return result > 0
    except Exception as e:
        print(f"[ERROR] update_user exception: {e}")
        return False


def update_privacy(uid: int, privacy: Dict[str, Any]) -> bool:
    """
    更新用户隐私设置，存储为 users.privacy_settings JSON 列。
    如果列不存在则尝试添加列（需要 ALTER 权限）。
    返回是否更新成功。
    """
    db = get_db_manager()
    try:
        sql = "UPDATE users SET privacy_settings = %s WHERE uid = %s"
        params = (json.dumps(privacy, ensure_ascii=False), uid)
        result = db.execute_update(sql, params)
        return result > 0
    except Exception as e:
        # 如果是因为列不存在，尝试添加列后重试
        err_msg = str(e)
        if 'Unknown column' in err_msg or '列' in err_msg:
            try:
                alter_sql = "ALTER TABLE users ADD COLUMN privacy_settings JSON"
                db.execute_update(alter_sql)
                # 重试更新
                result = db.execute_update(sql, params)
                return result > 0
            except Exception as e2:
                print(f"添加 privacy_settings 列失败: {e2}")
                return False
        print(f"更新隐私设置失败: {e}")
        return False


def delete_user(uid: int) -> bool:
    db = get_db_manager()
    sql = "DELETE FROM users WHERE uid = %s"
    result = db.execute_update(sql, (uid,))
    return result and result.get('rowcount', 0) > 0


def get_user_by_username_or_email(identifier: str) -> Optional[Dict[str, Any]]:
    """根据用户名或邮箱获取用户信息"""
    db = get_db_manager()
    sql = "SELECT uid, username, email, phone, coin, role, credit_score, avatar_url, student_id, created_at, is_active, password_hash FROM users WHERE username = %s OR email = %s"
    res = db.execute_query(sql, (identifier, identifier), fetch_one=True)
    return res if res else None


def verify_user_credentials(identifier: str, password: str) -> Optional[Dict[str, Any]]:
    """验证用户凭据，返回用户信息（不包含密码）"""
    user = get_user_by_username_or_email(identifier)
    if not user:
        return None

    # 简单的密码验证（实际项目中应该使用哈希验证）
    # 这里为了测试，我们允许一些默认密码
    stored_password = user.get('password_hash', '')

    # 测试密码验证逻辑
    if (password == '123456' or  # 默认测试密码
        password == 'admin' and user['username'] == 'admin' or  # 管理员密码
        stored_password == password):  # 直接匹配（不安全，仅用于开发）

        # 移除密码字段，返回用户信息
        user_info = user.copy()
        user_info.pop('password_hash', None)
        return user_info

    return None


def change_password(uid: int, old_password: str, new_password: str) -> bool:
    """修改用户密码"""
    try:
        # 获取用户当前密码
        db = get_db_manager()
        sql = "SELECT password_hash FROM users WHERE uid = %s AND is_active = 1"
        user = db.execute_query(sql, (uid,), fetch_one=True)

        if not user:
            print(f"DEBUG: 用户 {uid} 不存在或未激活")
            return False

        stored_password = user.get('password_hash', '')
        print(f"DEBUG: 存储的密码: '{stored_password}', 输入的旧密码: '{old_password}'")

        # 验证原密码
        # 这里使用与verify_user_credentials相同的验证逻辑
        is_old_password_correct = (
            old_password == '123456' or  # 默认测试密码
            old_password == 'admin' or  # 管理员密码（如果需要的话）
            stored_password == old_password  # 直接匹配（不安全，仅用于开发）
        )

        print(f"DEBUG: 密码验证结果: {is_old_password_correct}")
        if not is_old_password_correct:
            return False

        # 更新密码
        update_sql = "UPDATE users SET password_hash = %s WHERE uid = %s"
        affected_rows = db.execute_update(update_sql, (new_password, uid))

        print(f"DEBUG: 更新密码影响行数: {affected_rows}")
        return affected_rows > 0

    except Exception as e:
        print(f"修改密码失败: {e}")
        return False
