from smartshare_backend.db_manager import get_db_manager
import logging
from datetime import datetime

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

def count_conversation(user1_uid, user2_uid):
    """获取两个用户之间的对话历史总数"""
    try:
        db = get_db_manager()
        sql = """
        SELECT COUNT(*) as count
        FROM messages
        WHERE (sender_uid = %s AND receiver_uid = %s)
           OR (sender_uid = %s AND receiver_uid = %s)
        """
        result = db.execute_query(sql, [user1_uid, user2_uid, user2_uid, user1_uid], fetch_one=True)
        return result['count'] if result else 0
    except Exception as e:
        logger.error(f"获取对话历史总数失败: {e}")
        return 0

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


def get_recent_messages(user_uid, limit=10, offset=0):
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
        LIMIT %s OFFSET %s
        """

        messages = db.execute_query(sql, [user_uid, user_uid, user_uid, limit, offset])
        return messages or []

    except Exception as e:
        logger.error(f"获取最近消息失败: {e}")
        return []


def count_recent_messages(user_uid):
    """
    获取用户最近的消息总数
    """
    try:
        db = get_db_manager()
        sql = "SELECT COUNT(*) as total FROM messages WHERE sender_uid = %s OR receiver_uid = %s"
        res = db.execute_query(sql, [user_uid, user_uid])
        return res[0]['total'] if res else 0
    except Exception as e:
        logger.error(f"统计最近消息失败: {e}")
        return 0


def send_system_notification(title, content, type='system', priority='normal', sender_uid=1):
    """
    发送系统通知给所有普通用户

    Args:
        title: 通知标题
        content: 通知内容
        type: 通知类型 (system, activity, maintenance, security)
        priority: 优先级 (low, normal, high)
        sender_uid: 发送者用户ID（默认为管理员ID）

    Returns:
        发送成功的用户数量
    """
    try:
        db = get_db_manager()

        # 获取所有普通用户（非管理员）
        users_sql = "SELECT uid FROM users WHERE role != 'admin'"
        users = db.execute_query(users_sql)

        if not users:
            logger.warning("没有找到普通用户")
            return 0

        # 构造系统通知消息格式（JSON格式便于解析）
        import json
        notification_data = {
            'type': 'system_notification',
            'notification_type': type,
            'title': title,
            'content': content,
            'priority': priority,
            'created_at': datetime.now().isoformat()
        }
        notification_content = json.dumps(notification_data, ensure_ascii=False)

        # 批量插入系统通知
        count = 0
        for user in users:
            try:
                mid = create_message(sender_uid, user['uid'], notification_content, 'notification')
                if mid:
                    count += 1
            except Exception as e:
                logger.error(f"向用户 {user['uid']} 发送通知失败: {e}")
                continue

        logger.info(f"系统通知发送完成，共发送给 {count} 位用户")
        return count

    except Exception as e:
        logger.error(f"发送系统通知失败: {e}")
        return 0


def get_system_notifications(user_uid, limit=20, offset=0):
    """
    获取用户的系统通知

    Args:
        user_uid: 用户ID
        limit: 限制数量
        offset: 偏移量

    Returns:
        系统通知列表
    """
    try:
        db = get_db_manager()

        sql = """
        SELECT m.*, u.username as sender_username
        FROM messages m
        LEFT JOIN users u ON m.sender_uid = u.uid
        WHERE m.receiver_uid = %s
        AND m.message_type = 'notification'
        AND (m.content LIKE '[系统通知-%]')
        ORDER BY m.created_at DESC
        LIMIT %s OFFSET %s
        """

        notifications = db.execute_query(sql, [user_uid, limit, offset])

        # 解析通知内容（JSON格式）
        import json
        for notification in notifications:
            content = notification.get('content', '')
            try:
                # 尝试解析JSON格式
                notification_data = json.loads(content)
                if notification_data.get('type') == 'system_notification':
                    # 解析成功，提取各个字段
                    notification['type'] = notification_data.get('notification_type', 'system')
                    notification['title'] = notification_data.get('title', '系统通知')
                    notification['content'] = notification_data.get('content', '')
                    notification['priority'] = notification_data.get('priority', 'normal')
                    notification['is_system_notification'] = True
                else:
                    notification['is_system_notification'] = False
            except (json.JSONDecodeError, KeyError):
                # 解析失败，不是系统通知或格式不对
                notification['is_system_notification'] = False

        return notifications or []

    except Exception as e:
        logger.error(f"获取系统通知失败: {e}")
        return []


def send_arbitration_notification(recipient_uid: int, arbitration_id: int, order_id: int, type: str, title: str, content: str) -> bool:
    """
    发送仲裁相关通知

    Args:
        recipient_uid: 接收通知的用户ID
        arbitration_id: 仲裁ID
        order_id: 订单ID
        type: 通知类型 ('arbitration_initiated', 'arbitration_resolved')
        title: 通知标题
        content: 通知内容

    Returns:
        bool: 发送成功返回True，失败返回False
    """
    try:
        db = get_db_manager()

        # 构建仲裁通知的JSON格式
        import json
        arbitration_data = {
            'type': 'arbitration_notification',
            'notification_type': type,
            'title': title,
            'content': content,
            'arbitration_id': arbitration_id,
            'order_id': order_id,
            'created_at': datetime.now().isoformat()
        }

        # 发送通知消息
        sql = """
        INSERT INTO messages (sender_uid, receiver_uid, content, message_type, is_read, created_at)
        VALUES (%s, %s, %s, %s, 0, NOW())
        """

        # 使用系统用户ID (通常为1) 作为发送者
        sender_uid = 1

        message_id = db.execute_insert(sql, (
            sender_uid,
            recipient_uid,
            json.dumps(arbitration_data, ensure_ascii=False),
            'arbitration'
        ))

        logger.info(f"发送仲裁通知 - SQL参数: sender_uid={sender_uid}, recipient_uid={recipient_uid}, message_type='arbitration'")

        if message_id and message_id > 0:
            logger.info(f"仲裁通知发送成功，消息ID: {message_id}, 接收者: {recipient_uid}")
            return True
        else:
            logger.error(f"仲裁通知发送失败，消息ID: {message_id}")
            return False

    except Exception as e:
        logger.error(f"发送仲裁通知异常: {e}")
        return False


def send_order_notification(recipient_uid: int, order_id: int, item_title: str, renter_name: str, total_amount: float) -> bool:
    """
    发送订单申请通知

    Args:
        recipient_uid: 接收通知的用户ID（物主）
        order_id: 订单ID
        item_title: 物品标题
        renter_name: 租赁者姓名
        total_amount: 总金额

    Returns:
        bool: 发送成功返回True，失败返回False
    """
    try:
        db = get_db_manager()

        # 构建订单通知的JSON格式
        import json
        order_data = {
            'type': 'order_notification',
            'notification_type': 'order_request',
            'title': '订单申请通知',
            'content': f'用户 {renter_name} 申请租赁您的物品《{item_title}》，订单号：{order_id}，总金额：{total_amount} 智享币',
            'order_id': order_id,
            'item_title': item_title,
            'renter_name': renter_name,
            'total_amount': total_amount,
            'created_at': datetime.now().isoformat()
        }

        # 发送通知消息
        sql = """
        INSERT INTO messages (sender_uid, receiver_uid, content, message_type, is_read, created_at)
        VALUES (%s, %s, %s, %s, 0, NOW())
        """

        # 使用系统用户ID (通常为1) 作为发送者
        sender_uid = 1

        message_id = db.execute_insert(sql, (
            sender_uid,
            recipient_uid,
            json.dumps(order_data, ensure_ascii=False),
            'order'
        ))

        logger.info(f"发送订单通知 - SQL参数: sender_uid={sender_uid}, recipient_uid={recipient_uid}, message_type='order'")

        if message_id and message_id > 0:
            logger.info(f"订单通知发送成功，消息ID: {message_id}, 接收者: {recipient_uid}")
            return True
        else:
            logger.error(f"订单通知发送失败，消息ID: {message_id}")
            return False

    except Exception as e:
        logger.error(f"发送订单通知异常: {e}")
        return False
