"""
仲裁功能数据库操作模块
"""

from typing import Optional, Dict, Any, List
from datetime import datetime
import logging
import json
from decimal import Decimal
from smartshare_backend.db_manager import get_db_manager

# 添加日志
logger = logging.getLogger(__name__)


def create_arbitration(oid: int, applicant_uid: int, respondent_uid: int,
                     dispute_reason: str, evidence_urls: List[str] = None) -> Optional[int]:
    """
    创建仲裁申请

    Args:
        oid: 订单ID
        applicant_uid: 申请人用户ID
        respondent_uid: 被申请人用户ID
        dispute_reason: 争议原因
        evidence_urls: 证据图片链接数组

    Returns:
        仲裁ID，失败返回None
    """
    try:
        logger.info("=== 开始创建仲裁记录 ===")
        logger.info(f"参数 - oid: {oid}, applicant_uid: {applicant_uid}, respondent_uid: {respondent_uid}")
        logger.info(f"争议原因: {dispute_reason}")
        logger.info(f"证据URLs: {evidence_urls}")

        db = get_db_manager()
        logger.info("数据库连接成功")

        # 检查订单是否已完成
        logger.info("检查订单状态...")
        order_sql = "SELECT status FROM orders WHERE oid = %s"
        order_result = db.execute_query(order_sql, (oid,), fetch_one=True)

        if not order_result:
            logger.error(f"订单 {oid} 不存在")
            return None

        logger.info(f"订单状态: {order_result['status']}")
        if order_result['status'] != 'completed':
            logger.error(f"订单 {oid} 状态为 {order_result['status']}，不是已完成状态，无法发起仲裁")
            return None

        # 检查该订单是否已有仲裁
        logger.info("检查是否已有仲裁记录...")
        existing_sql = "SELECT aid FROM arbitrations WHERE oid = %s"
        existing_result = db.execute_query(existing_sql, (oid,), fetch_one=True)

        if existing_result:
            logger.error(f"订单 {oid} 已有仲裁记录: {existing_result['aid']}")
            return None

        # 自动分配一个管理员
        logger.info("分配管理员...")
        admin_sql = """
        SELECT uid FROM users
        WHERE role = 'admin'
        ORDER BY RAND()
        LIMIT 1
        """
        admin_result = db.execute_query(admin_sql, fetch_one=True)
        admin_uid = admin_result['uid'] if admin_result else None
        logger.info(f"分配的管理员: {admin_uid}")

        # 创建仲裁记录
        logger.info("插入仲裁记录...")
        sql = """
        INSERT INTO arbitrations (oid, applicant_uid, respondent_uid, admin_uid, dispute_reason, evidence_urls)
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        evidence_json = json.dumps(evidence_urls, ensure_ascii=False) if evidence_urls else None
        logger.info(f"证据JSON: {evidence_json}")

        aid = db.execute_insert(sql, (oid, applicant_uid, respondent_uid, admin_uid, dispute_reason, evidence_json))
        logger.info(f"插入结果 - aid: {aid}")

        if aid and aid > 0:
            # 将订单状态改为dispute
            logger.info("更新订单状态为dispute...")
            update_order_sql = "UPDATE orders SET status = 'dispute' WHERE oid = %s"
            try:
                update_result = db.execute_update(update_order_sql, (oid,))
                logger.info(f"订单状态更新结果: {update_result}")
                if update_result <= 0:
                    logger.warning(f"订单状态更新失败，订单 {oid} 可能不存在")
            except Exception as order_update_error:
                logger.error(f"更新订单状态异常: {order_update_error}")
                # 继续执行，不阻止仲裁创建

            # 发送仲裁通知给被申请人
            try:
                from messages.db import send_arbitration_notification

                # 获取申请人信息
                try:
                    user_sql = "SELECT username FROM users WHERE uid = %s"
                    applicant_result = db.execute_query(user_sql, (applicant_uid,), fetch_one=True)
                    applicant_name = applicant_result['username'] if applicant_result else f'用户{applicant_uid}'
                except Exception as e:
                    logger.warning(f"获取申请人信息失败: {e}")
                    applicant_name = f'用户{applicant_uid}'

                # 构建更详细的通知内容
                content = f'用户【{applicant_name}】(ID: {applicant_uid})发起了仲裁申请'
                content += f'\n\n订单号：{oid}'
                content += f'\n争议原因：{dispute_reason}'
                content += f'\n\n请您查看并准备相关证据材料。'

                send_arbitration_notification(
                    recipient_uid=respondent_uid,
                    arbitration_id=aid,
                    order_id=oid,
                    type='arbitration_initiated',
                    title='仲裁申请通知',
                    content=content
                )
                logger.info(f"已向用户 {respondent_uid} 发送详细的仲裁申请通知")
            except Exception as e:
                logger.error(f"发送仲裁通知失败: {e}")

            logger.info(f"仲裁创建成功，ID: {aid}，分配给管理员: {admin_uid}")
            return aid
        else:
            logger.error(f"仲裁创建失败 - insert返回: {aid}")
            return None

    except Exception as e:
        logger.error(f"创建仲裁异常: {e}", exc_info=True)
        return None


def get_arbitration_by_id(aid: int) -> Optional[Dict[str, Any]]:
    """
    根据仲裁ID获取仲裁详情

    Args:
        aid: 仲裁ID

    Returns:
        仲裁详情字典，未找到返回None
    """
    try:
        db = get_db_manager()

        sql = """
        SELECT a.*,
               o.iid, o.start_time, o.end_time, o.total_rent, o.deposit,
               u1.username as applicant_name,
               u2.username as respondent_name,
               u3.username as admin_name
        FROM arbitrations a
        LEFT JOIN orders o ON a.oid = o.oid
        LEFT JOIN users u1 ON a.applicant_uid = u1.uid
        LEFT JOIN users u2 ON a.respondent_uid = u2.uid
        LEFT JOIN users u3 ON a.admin_uid = u3.uid
        WHERE a.aid = %s
        """

        result = db.execute_query(sql, (aid,), fetch_one=True)

        # 如果仲裁存在且已解决，获取信用分变动信息
        if result and result.get('status') == 'resolved':
            try:
                from credits.db import get_credit_changes_by_arbitration
                credit_changes = get_credit_changes_by_arbitration(
                    oid=result['oid'],
                    applicant_uid=result['applicant_uid'],
                    respondent_uid=result['respondent_uid']
                )
                print(f"仲裁 {aid} 信用分变动查询结果: oid={result['oid']}, applicant={result['applicant_uid']}, respondent={result['respondent_uid']}")
                print(f"信用分变动数据: {credit_changes}")
                result['credit_changes'] = credit_changes
            except Exception as e:
                print(f"获取信用分变动失败: {e}")
                result['credit_changes'] = {'applicant': None, 'respondent': None}

        return result

    except Exception as e:
        print(f"获取仲裁详情失败: {e}")
        return None


def get_arbitrations_by_admin(admin_uid: int, status: str = None, limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
    """
    获取管理员负责的仲裁列表

    Args:
        admin_uid: 管理员用户ID
        status: 筛选状态，None表示不筛选
        limit: 限制数量
        offset: 偏移量

    Returns:
        仲裁列表
    """
    try:
        db = get_db_manager()

        where_clause = ""  # 移除管理员筛选条件，管理员应该能看到所有仲裁
        params = []

        if status:
            where_clause += f" WHERE a.status = %s"
            params.append(status)

        sql = f"""
        SELECT a.*,
               o.iid, o.start_time, o.end_time, o.total_rent, o.deposit,
               u1.username as applicant_name,
               u2.username as respondent_name
        FROM arbitrations a
        LEFT JOIN orders o ON a.oid = o.oid
        LEFT JOIN users u1 ON a.applicant_uid = u1.uid
        LEFT JOIN users u2 ON a.respondent_uid = u2.uid
        {where_clause}
        ORDER BY a.created_at DESC
        LIMIT %s OFFSET %s
        """

        params.extend([limit, offset])
        result = db.execute_query(sql, tuple(params))
        print(f"DEBUG: 管理员仲裁查询SQL: {sql}")
        print(f"DEBUG: 管理员仲裁查询参数: {tuple(params)}")
        print(f"DEBUG: 查询结果数量: {len(result) if result else 0}")
        return result or []

    except Exception as e:
        print(f"获取仲裁列表失败: {e}")
        return []


def count_arbitrations(status: str = None) -> int:
    """
    获取仲裁总数
    """
    try:
        db = get_db_manager()
        where_clause = ""
        params = []
        if status:
            where_clause = " WHERE status = %s"
            params.append(status)

        sql = f"SELECT COUNT(*) as count FROM arbitrations {where_clause}"
        result = db.execute_query(sql, tuple(params), fetch_one=True)
        return result['count'] if result else 0
    except Exception as e:
        print(f"获取仲裁总数失败: {e}")
        return 0


def get_arbitrations_by_user(user_uid: int, role: str = 'all', limit: int = 10, offset: int = 0) -> List[Dict[str, Any]]:
    """
    获取用户相关的仲裁列表

    Args:
        user_uid: 用户ID
        role: 用户角色 ('applicant'申请人, 'respondent'被申请人, 'all'全部)
        limit: 限制数量
        offset: 偏移量

    Returns:
        仲裁列表
    """
    try:
        db = get_db_manager()

        if role == 'applicant':
            where_clause = "WHERE a.applicant_uid = %s"
            params = [user_uid]
        elif role == 'respondent':
            where_clause = "WHERE a.respondent_uid = %s"
            params = [user_uid]
        else:  # all
            where_clause = "WHERE a.applicant_uid = %s OR a.respondent_uid = %s"
            params = [user_uid, user_uid]

        sql = f"""
        SELECT a.*,
               o.iid, o.start_time, o.end_time,
               u1.username as applicant_name,
               u2.username as respondent_name
        FROM arbitrations a
        LEFT JOIN orders o ON a.oid = o.oid
        LEFT JOIN users u1 ON a.applicant_uid = u1.uid
        LEFT JOIN users u2 ON a.respondent_uid = u2.uid
        {where_clause}
        ORDER BY a.created_at DESC
        LIMIT %s OFFSET %s
        """

        params.extend([limit, offset])
        result = db.execute_query(sql, tuple(params))
        return result or []

    except Exception as e:
        print(f"获取用户仲裁列表失败: {e}")
        return []


def count_user_arbitrations(user_uid: int, role: str = 'all') -> int:
    """
    获取用户相关的仲裁总数
    """
    try:
        db = get_db_manager()
        if role == 'applicant':
            where_clause = "WHERE applicant_uid = %s"
            params = [user_uid]
        elif role == 'respondent':
            where_clause = "WHERE respondent_uid = %s"
            params = [user_uid]
        else:  # all
            where_clause = "WHERE applicant_uid = %s OR respondent_uid = %s"
            params = [user_uid, user_uid]

        sql = f"SELECT COUNT(*) as count FROM arbitrations {where_clause}"
        result = db.execute_query(sql, tuple(params), fetch_one=True)
        return result['count'] if result else 0
    except Exception as e:
        print(f"获取用户仲裁总数失败: {e}")
        return 0


def resolve_arbitration(aid: int, admin_uid: int, decision: str,
                        penalty_amount: float = 0.0, penalized_user_uid: int = None,
                        applicant_credit_change: int = 0, respondent_credit_change: int = 0) -> bool:
    """
    解决仲裁

    Args:
        aid: 仲裁ID
        admin_uid: 处理的管理员ID
        decision: 仲裁决定
        penalty_amount: 罚款金额
        penalized_user_uid: 被罚款的用户ID
        applicant_credit_change: 申请方信用分变化（正数为奖励，负数为惩罚）
        respondent_credit_change: 被申请方信用分变化（正数为奖励，负数为惩罚）

    Returns:
        是否解决成功
    """
    try:
        db = get_db_manager()

        # 检查仲裁是否存在且状态为pending或processing
        arbitration = get_arbitration_by_id(aid)
        if not arbitration:
            print(f"仲裁 {aid} 不存在")
            return False

        # 直接使用数据库中的状态值，不做复杂处理
        current_status = arbitration['status']
        print(f"仲裁 {aid} 当前状态: '{current_status}'")

        if current_status not in ['pending', 'processing']:
            print(f"仲裁 {aid} 状态为 '{current_status}'，无法解决")
            return False

        # 确保有管理员ID
        if not admin_uid:
            # 如果没有传入管理员ID，检查仲裁记录中是否已有管理员
            if arbitration.get('admin_uid'):
                admin_uid = arbitration['admin_uid']
                logger.info(f"使用仲裁记录中的管理员ID: {admin_uid}")
            else:
                # 如果仲裁记录中也没有管理员，分配一个
                admin_sql = """
                SELECT uid FROM users
                WHERE role = 'admin'
                ORDER BY RAND()
                LIMIT 1
                """
                admin_result = db.execute_query(admin_sql, fetch_one=True)
                admin_uid = admin_result['uid'] if admin_result else 1  # 如果没有找到管理员，使用默认ID 1
                logger.info(f"自动分配管理员ID: {admin_uid}")

        # 开始事务
        try:
            # 更新仲裁状态
            update_sql = """
            UPDATE arbitrations
            SET status = 'resolved',
                admin_uid = %s,
                decision = %s,
                penalty_amount = %s,
                resolved_at = NOW()
            WHERE aid = %s
            """
            db.execute_update(update_sql, (admin_uid, decision, penalty_amount, aid))

            # 如果有罚款，执行罚款操作
            if penalty_amount > 0 and penalized_user_uid:
                # 扣除被罚方智享币
                user_sql = "UPDATE users SET coin = coin - %s WHERE uid = %s"
                db.execute_update(user_sql, (penalty_amount, penalized_user_uid))

                # 给申请方100%补偿（全部罚款金额）
                compensation_amount = penalty_amount  # 100%赔偿
                applicant_uid = arbitration['applicant_uid']

                # 给申请方增加智享币
                applicant_reward_sql = "UPDATE users SET coin = coin + %s WHERE uid = %s"
                db.execute_update(applicant_reward_sql, (compensation_amount, applicant_uid))

                print(f"用户 {penalized_user_uid} 被罚款 {penalty_amount} 智享币")
                print(f"申请方 {applicant_uid} 获得补偿 {compensation_amount} 智享币")

            # 处理信用分变化（由管理员手动设置）
            applicant_uid = arbitration['applicant_uid']
            respondent_uid = arbitration['respondent_uid']

            # 处理申请方信用分变化
            if applicant_credit_change != 0:
                applicant_info = db.execute_query("SELECT credit_score FROM users WHERE uid = %s", (applicant_uid,), fetch_one=True)
                applicant_before_score = applicant_info['credit_score'] if applicant_info else 100
                applicant_after_score = applicant_before_score + applicant_credit_change

                # 更新用户信用分
                db.execute_update("UPDATE users SET credit_score = credit_score + %s WHERE uid = %s", (applicant_credit_change, applicant_uid))

                # 添加信用记录
                credit_type = 'reward' if applicant_credit_change > 0 else 'penalty'
                credit_reason = '仲裁胜诉奖励' if applicant_credit_change > 0 else '仲裁败诉惩罚'

                applicant_credit_sql = """
                INSERT INTO credit_logs (uid, type, amount, reason, related_oid, admin_uid, before_score, after_score, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
                """
                db.execute_update(applicant_credit_sql, (applicant_uid, credit_type, applicant_credit_change, credit_reason, arbitration['oid'], admin_uid, applicant_before_score, applicant_after_score))

                print(f"申请方 {applicant_uid} 信用分变化: {applicant_credit_change:+d} ({credit_reason})")

            # 处理被申请方信用分变化
            if respondent_credit_change != 0:
                respondent_info = db.execute_query("SELECT credit_score FROM users WHERE uid = %s", (respondent_uid,), fetch_one=True)
                respondent_before_score = respondent_info['credit_score'] if respondent_info else 100
                respondent_after_score = respondent_before_score + respondent_credit_change

                # 更新用户信用分
                db.execute_update("UPDATE users SET credit_score = credit_score + %s WHERE uid = %s", (respondent_credit_change, respondent_uid))

                # 添加信用记录
                credit_type = 'reward' if respondent_credit_change > 0 else 'penalty'
                credit_reason = '仲裁胜诉奖励' if respondent_credit_change > 0 else '仲裁败诉惩罚'

                respondent_credit_sql = """
                INSERT INTO credit_logs (uid, type, amount, reason, related_oid, admin_uid, before_score, after_score, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
                """
                db.execute_update(respondent_credit_sql, (respondent_uid, credit_type, respondent_credit_change, credit_reason, arbitration['oid'], admin_uid, respondent_before_score, respondent_after_score))

                print(f"被申请方 {respondent_uid} 信用分变化: {respondent_credit_change:+d} ({credit_reason})")

            print(f"管理员 {admin_uid} 处理仲裁完成（无报酬）")

            # 更新订单的penalty_amount和final_total_amount
            # 先获取订单信息和物主信息
            order_sql = """
                SELECT o.total_rent, o.renter_uid, i.owner_uid
                FROM orders o
                LEFT JOIN items i ON o.iid = i.iid
                WHERE o.oid = %s
                """
            order_info = db.execute_query(order_sql, (arbitration['oid'],), fetch_one=True)

            if order_info:
                # 确定被罚方角色
                # 将总租金转换为float类型进行计算
                total_rent = float(order_info['total_rent'])

                if penalized_user_uid == order_info['owner_uid']:
                    # 被罚方是物主，从租金中扣除罚款
                    final_total = total_rent - penalty_amount
                    penalty_description = "物主罚款，从租金中扣除"
                else:
                    # 被罚方是租赁方，在租金基础上加上罚款
                    final_total = total_rent + penalty_amount
                    penalty_description = "租赁方罚款，增加额外费用"

                # 更新订单表
                update_order_sql = """
                    UPDATE orders
                    SET penalty_amount = %s,
                        final_total_amount = %s,
                        updated_at = NOW()
                WHERE oid = %s
                """
                db.execute_update(update_order_sql, (penalty_amount, final_total, arbitration['oid']))

                print(f"订单 {arbitration['oid']} 更新：penalty_amount={penalty_amount}, final_total_amount={final_total} ({penalty_description})")

            # 订单状态保持为dispute，不进行状态变更
            logger.info(f"仲裁已解决，订单 {arbitration['oid']} 状态保持为dispute")

            # 发送仲裁解决通知给双方用户
            try:
                from messages.db import send_arbitration_notification

                # 构建更详细的通知内容
                order_id = arbitration["oid"]
                content = f'仲裁已处理完成，订单号：{order_id}'
                content += f'\n\n仲裁决定：{decision}'

                # 如果有罚款信息，添加到通知中
                if penalty_amount > 0 and penalized_user_uid:
                    try:
                        penalized_sql = "SELECT username FROM users WHERE uid = %s"
                        penalized_result = db.execute_query(penalized_sql, (penalized_user_uid,), fetch_one=True)
                        penalized_name = penalized_result['username'] if penalized_result else f'用户{penalized_user_uid}'
                        content += f'\n\n罚款信息：{penalized_name} 被罚款 {penalty_amount} 智享币'

                        # 添加补偿信息
                        compensation_amount = penalty_amount  # 100%赔偿
                        applicant_sql = "SELECT username FROM users WHERE uid = %s"
                        applicant_result = db.execute_query(applicant_sql, (arbitration['applicant_uid'],), fetch_one=True)
                        applicant_uid = arbitration['applicant_uid']
                        applicant_name = applicant_result['username'] if applicant_result else f'用户{applicant_uid}'
                        content += f'\n补偿信息：{applicant_name} 获得全额补偿 {compensation_amount} 智享币'
                    except Exception as e:
                        logger.warning(f"获取罚款相关信息失败: {e}")

                # 发送给申请人
                send_arbitration_notification(
                    recipient_uid=arbitration['applicant_uid'],
                    arbitration_id=aid,
                    order_id=arbitration['oid'],
                    type='arbitration_resolved',
                    title='仲裁结果通知',
                    content=content
                )

                # 发送给被申请人
                send_arbitration_notification(
                    recipient_uid=arbitration['respondent_uid'],
                    arbitration_id=aid,
                    order_id=arbitration['oid'],
                    type='arbitration_resolved',
                    title='仲裁结果通知',
                    content=content
                )

                logger.info(f"已向双方用户发送详细的仲裁解决通知")
            except Exception as e:
                logger.error(f"发送仲裁解决通知失败: {e}")

            print(f"仲裁 {aid} 解决成功")
            return True

        except Exception as e:
            print(f"解决仲裁时发生错误: {e}")
            # 这里应该回滚事务，但简化的DB Manager可能不支持
            return False

    except Exception as e:
        print(f"解决仲裁失败: {e}")
        return False


def get_pending_arbitrations(limit: int = 50) -> List[Dict[str, Any]]:
    """
    获取待处理的仲裁列表

    Args:
        limit: 限制数量

    Returns:
        待处理仲裁列表
    """
    try:
        db = get_db_manager()

        sql = """
        SELECT a.*,
               o.iid, o.start_time, o.end_time,
               u1.username as applicant_name,
               u2.username as respondent_name
        FROM arbitrations a
        LEFT JOIN orders o ON a.oid = o.oid
        LEFT JOIN users u1 ON a.applicant_uid = u1.uid
        LEFT JOIN users u2 ON a.respondent_uid = u2.uid
        WHERE a.status = 'pending'
        ORDER BY a.created_at ASC
        LIMIT %s
        """

        result = db.execute_query(sql, (limit,))
        return result or []

    except Exception as e:
        print(f"获取待处理仲裁失败: {e}")
        return []


def assign_arbitration_to_admin(aid: int, admin_uid: int) -> bool:
    """
    将仲裁分配给管理员

    Args:
        aid: 仲裁ID
        admin_uid: 管理员用户ID

    Returns:
        是否分配成功
    """
    try:
        db = get_db_manager()

        sql = """
        UPDATE arbitrations
        SET admin_uid = %s, status = 'processing'
        WHERE aid = %s AND status = 'pending'
        """

        result = db.execute_update(sql, (admin_uid, aid))
        return result > 0

    except Exception as e:
        print(f"分配仲裁失败: {e}")
        return False