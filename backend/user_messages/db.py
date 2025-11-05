"""
User_Messages 应用的原生SQL数据库操作模块
"""

from smartshare_backend.db_manager import get_db_manager
from typing import List, Dict, Optional, Any
from datetime import datetime


def create_message(sender_uid: int, receiver_uid: int, content: str,
                  message_type: str = 'text') -> Optional[int]:
    """
    创建消息
    
    Args:
        sender_uid: 发送者用户ID
        receiver_uid: 接收者用户ID
        content: 消息内容
        message_type: 消息类型 ('text', 'notification')
    
    Returns:
        新创建消息的ID，失败返回None
    """
    try:
        # 验证消息类型
        valid_types = ['text', 'notification']
        if message_type not in valid_types:
            print(f"无效的消息类型，必须是: {', '.join(valid_types)}")
            return None
        
        sql = """
        INSERT INTO messages (sender_uid, receiver_uid, content, message_type)
        VALUES (%s, %s, %s, %s)
        """
        
        db_manager = get_db_manager()
        db_manager = get_db_manager()
        result = db_manager.execute_update(sql, (
            sender_uid, receiver_uid, content, message_type
        ))
        
        if result and result.get('rowcount', 0) > 0:
            return result.get('lastrowid')
        
        return None
        
    except Exception as e:
        print(f"创建消息失败: {e}")
        return None


def get_message_by_id(mid: int) -> Optional[Dict[str, Any]]:
    """
    根据ID获取消息信息
    
    Args:
        mid: 消息ID
    
    Returns:
        消息信息字典，未找到返回None
    """
    try:
        sql = """
        SELECT m.*, 
               sender.username as sender_name,
               receiver.username as receiver_name
        FROM messages m
        LEFT JOIN users sender ON m.sender_uid = sender.uid
        LEFT JOIN users receiver ON m.receiver_uid = receiver.uid
        WHERE m.mid = %s
        """
        
        db_manager = get_db_manager()
        db_manager = get_db_manager()
        result = db_manager.execute_query(sql, (mid,))
        
        if result and len(result) > 0:
            return result[0]
        
        return None
        
    except Exception as e:
        print(f"获取消息失败: {e}")
        return None


def list_messages(limit: int = 20, offset: int = 0, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    """
    获取消息列表
    
    Args:
        limit: 限制条数
        offset: 偏移量
        filters: 过滤条件字典，支持：
            - sender_uid: 发送者ID
            - receiver_uid: 接收者ID
            - message_type: 消息类型
            - is_read: 是否已读
            - start_date: 开始日期
            - end_date: 结束日期
    
    Returns:
        消息列表
    """
    try:
        # 构建WHERE条件
        where_conditions = []
        params = []
        
        if filters:
            if filters.get('sender_uid'):
                where_conditions.append("m.sender_uid = %s")
                params.append(filters['sender_uid'])
            
            if filters.get('receiver_uid'):
                where_conditions.append("m.receiver_uid = %s")
                params.append(filters['receiver_uid'])
            
            if filters.get('message_type'):
                where_conditions.append("m.message_type = %s")
                params.append(filters['message_type'])
            
            if filters.get('is_read') is not None:
                where_conditions.append("m.is_read = %s")
                params.append(filters['is_read'])
            
            if filters.get('start_date'):
                where_conditions.append("m.created_at >= %s")
                params.append(filters['start_date'])
            
            if filters.get('end_date'):
                where_conditions.append("m.created_at <= %s")
                params.append(filters['end_date'])
        
        where_clause = ""
        if where_conditions:
            where_clause = "WHERE " + " AND ".join(where_conditions)
        
        sql = f"""
        SELECT m.*, 
               sender.username as sender_name,
               receiver.username as receiver_name
        FROM messages m
        LEFT JOIN users sender ON m.sender_uid = sender.uid
        LEFT JOIN users receiver ON m.receiver_uid = receiver.uid
        {where_clause}
        ORDER BY m.created_at DESC
        LIMIT %s OFFSET %s
        """
        
        params.extend([limit, offset])
        db_manager = get_db_manager()
        result = db_manager.execute_query(sql, params)
        
        return result
        
    except Exception as e:
        print(f"获取消息列表失败: {e}")
        return []


def get_user_messages(uid: int, role: str = 'all', limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
    """
    根据用户获取消息列表
    
    Args:
        uid: 用户ID
        role: 角色 ('sender', 'receiver', 'all')
        limit: 限制条数
        offset: 偏移量
    
    Returns:
        消息列表
    """
    try:
        filters = {}
        
        if role == 'sender':
            filters['sender_uid'] = uid
        elif role == 'receiver':
            filters['receiver_uid'] = uid
        elif role == 'all':
            # 需要特殊处理，用户既可能是发送者也可能是接收者
            sql = """
            SELECT m.*, 
                   sender.username as sender_name,
                   receiver.username as receiver_name
            FROM messages m
            LEFT JOIN users sender ON m.sender_uid = sender.uid
            LEFT JOIN users receiver ON m.receiver_uid = receiver.uid
            WHERE (m.sender_uid = %s OR m.receiver_uid = %s)
            ORDER BY m.created_at DESC
            LIMIT %s OFFSET %s
            """
            
            db_manager = get_db_manager()
            result = db_manager.execute_query(sql, (uid, uid, limit, offset))
            return result
        
        return list_messages(limit=limit, offset=offset, filters=filters)
        
    except Exception as e:
        print(f"获取用户消息失败: {e}")
        return []


def get_conversation(uid1: int, uid2: int, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
    """
    获取两个用户之间的对话
    
    Args:
        uid1: 用户1 ID
        uid2: 用户2 ID
        limit: 限制条数
        offset: 偏移量
    
    Returns:
        对话消息列表
    """
    try:
        sql = """
        SELECT m.*, 
               sender.username as sender_name,
               sender.avatar_url as sender_avatar,
               receiver.username as receiver_name,
               receiver.avatar_url as receiver_avatar
        FROM messages m
        LEFT JOIN users sender ON m.sender_uid = sender.uid
        LEFT JOIN users receiver ON m.receiver_uid = receiver.uid
        WHERE (
            (m.sender_uid = %s AND m.receiver_uid = %s) OR
            (m.sender_uid = %s AND m.receiver_uid = %s)
        )
        ORDER BY m.created_at ASC
        LIMIT %s OFFSET %s
        """
        
        db_manager = get_db_manager()
        result = db_manager.execute_query(sql, (uid1, uid2, uid2, uid1, limit, offset))
        return result
        
    except Exception as e:
        print(f"获取对话失败: {e}")
        return []


def mark_message_as_read(mid: int) -> bool:
    """
    标记消息为已读
    
    Args:
        mid: 消息ID
    
    Returns:
        是否标记成功
    """
    try:
        sql = """
        UPDATE messages 
        SET is_read = TRUE, read_at = CURRENT_TIMESTAMP 
        WHERE mid = %s AND is_read = FALSE
        """
        
        db_manager = get_db_manager()
        result = db_manager.execute_update(sql, (mid,))
        return result and result.get('rowcount', 0) > 0
        
    except Exception as e:
        print(f"标记消息已读失败: {e}")
        return False


def mark_conversation_as_read(receiver_uid: int, sender_uid: int) -> bool:
    """
    标记对话中接收者的所有未读消息为已读
    
    Args:
        receiver_uid: 接收者ID
        sender_uid: 发送者ID
    
    Returns:
        是否标记成功
    """
    try:
        sql = """
        UPDATE messages 
        SET is_read = TRUE, read_at = CURRENT_TIMESTAMP 
        WHERE receiver_uid = %s AND sender_uid = %s AND is_read = FALSE
        """
        
        db_manager = get_db_manager()
        result = db_manager.execute_update(sql, (receiver_uid, sender_uid))
        return result is not None
        
    except Exception as e:
        print(f"标记对话已读失败: {e}")
        return False


def delete_message(mid: int) -> bool:
    """
    删除消息
    
    Args:
        mid: 消息ID
    
    Returns:
        是否删除成功
    """
    try:
        sql = "DELETE FROM messages WHERE mid = %s"
        db_manager = get_db_manager()
        result = db_manager.execute_update(sql, (mid,))
        return result and result.get('rowcount', 0) > 0
        
    except Exception as e:
        print(f"删除消息失败: {e}")
        return False


def get_unread_count(uid: int, sender_uid: int = None) -> int:
    """
    获取未读消息数量
    
    Args:
        uid: 用户ID
        sender_uid: 特定发送者ID（可选）
    
    Returns:
        未读消息数量
    """
    try:
        if sender_uid:
            # 获取特定发送者的未读消息数量
            sql = """
            SELECT COUNT(*) as count 
            FROM messages 
            WHERE receiver_uid = %s AND sender_uid = %s AND is_read = FALSE
            """
            params = (uid, sender_uid)
        else:
            # 获取所有未读消息数量
            sql = """
            SELECT COUNT(*) as count 
            FROM messages 
            WHERE receiver_uid = %s AND is_read = FALSE
            """
            params = (uid,)
        
        db_manager = get_db_manager()
        result = db_manager.execute_query(sql, params)
        
        if result and len(result) > 0:
            return result[0]['count']
        
        return 0
        
    except Exception as e:
        print(f"获取未读消息数量失败: {e}")
        return 0


def get_conversation_list(uid: int, limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
    """
    获取用户的对话列表（每个对话伙伴的最新消息）
    
    Args:
        uid: 用户ID
        limit: 限制条数
        offset: 偏移量
    
    Returns:
        对话列表
    """
    try:
        sql = """
        SELECT 
            m.*,
            sender.username as sender_name,
            sender.avatar_url as sender_avatar,
            receiver.username as receiver_name,
            receiver.avatar_url as receiver_avatar,
            CASE 
                WHEN m.sender_uid = %s THEN m.receiver_uid 
                ELSE m.sender_uid 
            END as conversation_partner_uid,
            CASE 
                WHEN m.sender_uid = %s THEN receiver.username 
                ELSE sender.username 
            END as conversation_partner_name,
            CASE 
                WHEN m.sender_uid = %s THEN receiver.avatar_url 
                ELSE sender.avatar_url 
            END as conversation_partner_avatar,
            (SELECT COUNT(*) 
             FROM messages m2 
             WHERE m2.receiver_uid = %s 
             AND m2.sender_uid = CASE 
                 WHEN m.sender_uid = %s THEN m.receiver_uid 
                 ELSE m.sender_uid 
             END
             AND m2.is_read = FALSE) as unread_count
        FROM messages m
        LEFT JOIN users sender ON m.sender_uid = sender.uid
        LEFT JOIN users receiver ON m.receiver_uid = receiver.uid
        WHERE m.mid IN (
            SELECT MAX(m3.mid)
            FROM messages m3
            WHERE (m3.sender_uid = %s OR m3.receiver_uid = %s)
            GROUP BY 
                CASE 
                    WHEN m3.sender_uid = %s THEN m3.receiver_uid 
                    ELSE m3.sender_uid 
                END
        )
        ORDER BY m.created_at DESC
        LIMIT %s OFFSET %s
        """
        
        db_manager = get_db_manager()
        result = db_manager.execute_query(sql, (uid, uid, uid, uid, uid, uid, uid, uid, limit, offset))
        return result
        
    except Exception as e:
        print(f"获取对话列表失败: {e}")
        return []


def send_system_notification(receiver_uid: int, content: str) -> Optional[int]:
    """
    发送系统通知
    
    Args:
        receiver_uid: 接收者ID
        content: 通知内容
    
    Returns:
        新创建消息的ID，失败返回None
    """
    # 使用系统用户ID 0 或 1 作为发送者
    return create_message(
        sender_uid=1,  # 假设管理员用户ID为1
        receiver_uid=receiver_uid,
        content=content,
        message_type='notification'
    )


def bulk_mark_as_read(receiver_uid: int, message_ids: List[int]) -> bool:
    """
    批量标记消息为已读
    
    Args:
        receiver_uid: 接收者ID
        message_ids: 消息ID列表
    
    Returns:
        是否标记成功
    """
    try:
        if not message_ids:
            return True
        
        # 构建IN子句
        placeholders = ','.join(['%s'] * len(message_ids))
        sql = f"""
        UPDATE messages 
        SET is_read = TRUE, read_at = CURRENT_TIMESTAMP 
        WHERE receiver_uid = %s AND mid IN ({placeholders}) AND is_read = FALSE
        """
        
        params = [receiver_uid] + message_ids
        db_manager = get_db_manager()
        result = db_manager.execute_update(sql, params)
        return result is not None
        
    except Exception as e:
        print(f"批量标记消息已读失败: {e}")
        return False