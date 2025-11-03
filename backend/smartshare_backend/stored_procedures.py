"""
存储过程调用接口
为BUAA-SmartShare后端提供存储过程的Python调用接口
"""

from smartshare_backend.db_manager import get_db_manager
from datetime import datetime
from decimal import Decimal
from typing import Dict, Any, Tuple


class StoredProcedureManager:
    """存储过程管理器"""
    
    def __init__(self):
        self.db = get_db_manager()
    
    def check_and_create_rental_order(
        self,
        iid: int,
        renter_uid: int,
        start_time: datetime,
        end_time: datetime,
        daily_rent: Decimal,
        deposit: Decimal,
        remark: str = None
    ) -> Dict[str, Any]:
        """
        调用CheckAndCreateRentalOrder存储过程
        防时间冲突的安全订单创建
        
        Args:
            iid: 物品ID
            renter_uid: 租客用户ID
            start_time: 租赁开始时间
            end_time: 租赁结束时间
            daily_rent: 日租金
            deposit: 押金
            remark: 订单备注
            
        Returns:
            Dict包含:
            - result_code: 结果码 (200=成功, 404=物品不存在, 409=冲突, 400=错误, 402=余额不足)
            - order_id: 订单ID (成功时返回)
            - message: 结果消息
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # 调用存储过程
            cursor.callproc('CheckAndCreateRentalOrder', [
                iid, renter_uid, start_time, end_time,
                float(daily_rent), float(deposit), remark,
                0, 0, ''  # OUT参数占位符
            ])
            
            # 获取OUT参数结果
            cursor.execute('SELECT @_CheckAndCreateRentalOrder_7, @_CheckAndCreateRentalOrder_8, @_CheckAndCreateRentalOrder_9')
            result = cursor.fetchone()
            
            cursor.close()
            
            return {
                'result_code': result[0] if result else -1,
                'order_id': result[1] if result else -1,
                'message': result[2] if result else '调用失败'
            }
            
        except Exception as e:
            return {
                'result_code': -1,
                'order_id': -1,
                'message': f'存储过程调用失败: {str(e)}'
            }
    
    def finalize_arbitration(
        self,
        aid: int,
        admin_uid: int,
        decision: str,
        penalty_amount: Decimal,
        winner_uid: int
    ) -> Dict[str, Any]:
        """
        调用FinalizeArbitration存储过程
        处理仲裁结果
        
        Args:
            aid: 仲裁ID
            admin_uid: 管理员ID
            decision: 仲裁决定
            penalty_amount: 罚款金额
            winner_uid: 胜诉方用户ID
            
        Returns:
            Dict包含:
            - result_code: 结果码 (200=成功, 404=仲裁不存在, 409=状态错误)
            - message: 结果消息
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # 调用存储过程
            cursor.callproc('FinalizeArbitration', [
                aid, admin_uid, decision,
                float(penalty_amount), winner_uid,
                0, ''  # OUT参数占位符
            ])
            
            # 获取OUT参数结果
            cursor.execute('SELECT @_FinalizeArbitration_5, @_FinalizeArbitration_6')
            result = cursor.fetchone()
            
            cursor.close()
            
            return {
                'result_code': result[0] if result else -1,
                'message': result[1] if result else '调用失败'
            }
            
        except Exception as e:
            return {
                'result_code': -1,
                'message': f'存储过程调用失败: {str(e)}'
            }


# 全局实例
sp_manager = StoredProcedureManager()


def create_safe_rental_order(
    iid: int,
    renter_uid: int,
    start_time: datetime,
    end_time: datetime,
    daily_rent: Decimal,
    deposit: Decimal,
    remark: str = None
) -> Tuple[bool, Dict[str, Any]]:
    """
    安全创建租赁订单（高级接口）
    
    Returns:
        (success: bool, result: dict)
    """
    result = sp_manager.check_and_create_rental_order(
        iid, renter_uid, start_time, end_time,
        daily_rent, deposit, remark
    )
    
    success = result['result_code'] == 200
    return success, result


def process_arbitration_result(
    aid: int,
    admin_uid: int,
    decision: str,
    penalty_amount: Decimal,
    winner_uid: int
) -> Tuple[bool, Dict[str, Any]]:
    """
    处理仲裁结果（高级接口）
    
    Returns:
        (success: bool, result: dict)
    """
    result = sp_manager.finalize_arbitration(
        aid, admin_uid, decision, penalty_amount, winner_uid
    )
    
    success = result['result_code'] == 200
    return success, result


def create_rental_order(
    renter_uid: int,
    item_id: int,
    start_date: str,
    end_date: str,
    contact_info: str = None
) -> Dict[str, Any]:
    """
    创建租借订单（便捷接口）
    
    Args:
        renter_uid: 租客用户ID
        item_id: 物品ID
        start_date: 开始日期 (格式: 'YYYY-MM-DD')
        end_date: 结束日期 (格式: 'YYYY-MM-DD')
        contact_info: 联系信息
        
    Returns:
        包含result_code和order_id的字典
    """
    from datetime import datetime
    from decimal import Decimal
    
    # 转换日期格式
    start_time = datetime.strptime(start_date, '%Y-%m-%d')
    end_time = datetime.strptime(end_date, '%Y-%m-%d')
    
    # 获取物品信息来确定租金和押金
    db = get_db_manager()
    item_query = "SELECT daily_rent, deposit FROM items WHERE iid = %s"
    item_result = db.execute_query(item_query, (item_id,))
    
    if not item_result:
        return {"result_code": 404, "message": "物品不存在"}
    
    daily_rent = Decimal(str(item_result[0]['daily_rent']))
    deposit = Decimal(str(item_result[0]['deposit']))
    
    return sp_manager.check_and_create_rental_order(
        iid=item_id,
        renter_uid=renter_uid,
        start_time=start_time,
        end_time=end_time,
        daily_rent=daily_rent,
        deposit=deposit,
        remark=contact_info
    )


def finalize_arbitration(
    aid: int,
    admin_uid: int,
    decision: str,
    penalty_amount: float,
    winner_uid: int
) -> Dict[str, Any]:
    """
    完成仲裁处理（便捷接口）
    """
    from decimal import Decimal
    return sp_manager.finalize_arbitration(
        aid, admin_uid, decision, Decimal(str(penalty_amount)), winner_uid
    )


if __name__ == "__main__":
    """测试存储过程调用"""
    print("🧪 测试存储过程Python接口...")
    
    # 测试1: 检查存储过程是否可用
    try:
        manager = StoredProcedureManager()
        print("✅ 存储过程管理器初始化成功")
        
        # 这里可以添加更多测试用例
        print("🎉 存储过程接口测试完成！")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")