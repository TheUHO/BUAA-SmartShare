from smartshare_backend.db_manager import get_db_manager
import logging

logger = logging.getLogger(__name__)

def create_message(sender_uid, receiver_uid, content, message_type='text'):
    """创建新消息"""
    try:
        db = get_db_manager()

        sql = """
        INSERT INTO messages (sender_uid, receiver_uid, content, message_type, is_read, created_at)
        VALUES (%s, %s, %s, %s, 0, NOW())
        """

        mid = db.execute_insert(sql, [sender_uid, receiver_uid, content, message_type])

        if mid > 0:
            logger.info(f"消息创建成功，ID: {mid}")
            return mid
        else:
            logger.error("消息创建失败")
            return None

    except Exception as e:
        logger.error(f"创建消息失败: {e}")
        return None

def get_conversation(user1_uid, user2_uid, limit=50, offset=0):
    """获取两个用户之间的对话历史"""
    try:
        db = get_db_manager()

        sql = """
        SELECT m.*,
               u1.username as sender_username,
               u2.username as receiver_username
        FROM messages m
        LEFT JOIN users u1 ON m.sender_uid = u1.uid
        LEFT JOIN users u2 ON m.receiver_uid = u2.uid
        WHERE (m.sender_uid = %s AND m.receiver_uid = %s)
           OR (m.sender_uid = %s AND m.receiver_uid = %s)
        ORDER BY m.created_at DESC
        LIMIT %s OFFSET %s
        """

        messages = db.execute_query(sql, [user1_uid, user2_uid, user2_uid, user1_uid, limit, offset])
        return messages or []

    except Exception as e:
        logger.error(f"获取对话历史失败: {e}")
        return []

def get_user_conversations(user_uid, limit=20):
    """获取用户的所有对话列表"""
    try:
        db = get_db_manager()

        sql = """
        SELECT
            other_user_uid,
            other_username,
            other_avatar_url,
            last_message,
            last_message_time,
            unread_count
        FROM (
            SELECT
                CASE
                    WHEN m.sender_uid = %s THEN m.receiver_uid
                    ELSE m.sender_uid
                END as other_user_uid,
                CASE
                    WHEN m.sender_uid = %s THEN u2.username
                    ELSE u1.username
                END as other_username,
                CASE
                    WHEN m.sender_uid = %s THEN u2.avatar_url
                    ELSE u1.avatar_url
                END as other_avatar_url,
                m.content as last_message,
                m.created_at as last_message_time,
                (
                    SELECT COUNT(*)
                    FROM messages m2
                    WHERE m2.receiver_uid = %s
                    AND m2.is_read = 0
                    AND m2.sender_uid = CASE
                        WHEN m.sender_uid = %s THEN m.receiver_uid
                        ELSE m.sender_uid
                    END
                ) as unread_count,
                ROW_NUMBER() OVER (
                    PARTITION BY CASE
                        WHEN m.sender_uid = %s THEN m.receiver_uid
                        ELSE m.sender_uid
                    END
                    ORDER BY m.created_at DESC
                ) as rn
            FROM messages m
            LEFT JOIN users u1 ON m.sender_uid = u1.uid
            LEFT JOIN users u2 ON m.receiver_uid = u2.uid
            WHERE m.sender_uid = %s OR m.receiver_uid = %s
        ) subq
        WHERE rn = 1
        ORDER BY last_message_time DESC
        LIMIT %s
        """

        conversations = db.execute_query(sql, [user_uid, user_uid, user_uid, user_uid, user_uid, user_uid, user_uid, user_uid, limit])
        return conversations or []

    except Exception as e:
        logger.error(f"获取对话列表失败: {e}")
        return []

def mark_messages_as_read(sender_uid, receiver_uid):
    """标记消息为已读"""
    try:
        db = get_db_manager()

        sql = """
        UPDATE messages
        SET is_read = 1, read_at = NOW()
        WHERE sender_uid = %s AND receiver_uid = %s AND is_read = 0
        """

        affected_rows = db.execute_update(sql, [sender_uid, receiver_uid])
        logger.info(f"标记 {affected_rows} 条消息为已读")
        # 返回受影响行数（整数），调用方可根据此值判断是否有更新
        return affected_rows

    except Exception as e:
        logger.error(f"标记消息已读失败: {e}")
        return False


def mark_all_received_as_read(user_uid):
    """将某用户收到的所有未读消息标记为已读"""
    try:
        db = get_db_manager()

        sql = """
        UPDATE messages
        SET is_read = 1, read_at = NOW()
        WHERE receiver_uid = %s AND is_read = 0
        """

        affected_rows = db.execute_update(sql, [user_uid])
        logger.info(f"标记用户 {user_uid} 的 {affected_rows} 条收到的消息为已读")
        # 返回受影响行数（整数），0 也表示成功但无可更新记录
        return affected_rows

    except Exception as e:
        logger.error(f"标记所有收到的消息已读失败: {e}")
        return False

def get_unread_count(user_uid):
    """获取用户未读消息数量"""
    try:
        db = get_db_manager()

        sql = """
        SELECT COUNT(*) as count
        FROM messages
        WHERE receiver_uid = %s AND is_read = 0
        """

        result = db.execute_query(sql, [user_uid])
        return result[0]['count'] if result else 0

    except Exception as e:
        logger.error(f"获取未读消息数量失败: {e}")
        return 0

def send_item_inquiry(sender_uid, item_owner_uid, item_id, message_content):
    """发送物品咨询消息"""
    try:
        # 构造包含物品信息的消息内容
        full_message = f"[物品咨询] 关于物品ID:{item_id}\n{message_content}"

        return create_message(sender_uid, item_owner_uid, full_message, 'text')

    except Exception as e:
        logger.error(f"发送物品咨询失败: {e}")
        return None


def get_recent_messages(user_uid, limit=10):
    """
    获取用户最近的消息列表
    """
    try:
        db = get_db_manager()

        sql = """
        SELECT m.*,
               CASE
                   WHEN m.sender_uid = %s THEN u2.username
                   ELSE u1.username
               END as other_username,
               u1.avatar_url as sender_avatar,
               u2.avatar_url as receiver_avatar
        FROM messages m
        LEFT JOIN users u1 ON m.sender_uid = u1.uid
        LEFT JOIN users u2 ON m.receiver_uid = u2.uid
        WHERE m.sender_uid = %s OR m.receiver_uid = %s
        ORDER BY m.created_at DESC
        LIMIT %s
        """

        messages = db.execute_query(sql, [user_uid, user_uid, user_uid, limit])
        return messages or []

    except Exception as e:
        logger.error(f"获取最近消息失败: {e}")
        return []
