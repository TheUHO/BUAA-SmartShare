#!/usr/bin/env python3
"""
BUAA-SmartShare 数据库管理器
连接华为云TaurusDB，使用原生SQL操作
严格按照课程要求，不使用Django ORM
"""

import pymysql
import threading
import time
import logging
from datetime import datetime
from decimal import Decimal
from contextlib import contextmanager

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 华为云TaurusDB连接配置
DB_CONFIG = {
    'host': '124.70.86.207',
    'port': 3306,
    'user': 'u23373434',
    'password': 'Aa293078',
    'database': 'h_db23373434',
    'charset': 'utf8',
    'connect_timeout': 15,
    'read_timeout': 30,
    'write_timeout': 30,
    'autocommit': False,
    'cursorclass': pymysql.cursors.DictCursor
}

class DatabaseManager:
    """
    华为云TaurusDB数据库管理器
    支持连接池、事务管理、错误处理
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.initialized = True
            self._local = threading.local()
            self.test_connection()
    
    def get_connection(self):
        """获取数据库连接（线程安全）"""
        if not hasattr(self._local, 'connection') or self._local.connection is None:
            try:
                self._local.connection = pymysql.connect(**DB_CONFIG)
                logger.info("数据库连接创建成功")
            except Exception as e:
                logger.error(f"数据库连接失败: {e}")
                raise
        return self._local.connection
    
    def close_connection(self):
        """关闭当前线程的数据库连接"""
        if hasattr(self._local, 'connection') and self._local.connection:
            self._local.connection.close()
            self._local.connection = None
            logger.info("数据库连接已关闭")
    
    def test_connection(self):
        """测试数据库连接"""
        try:
            conn = self.get_connection()
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
            logger.info("数据库连接测试成功")
            return True
        except Exception as e:
            logger.error(f"数据库连接测试失败: {e}")
            return False
    
    @contextmanager
    def get_cursor(self, commit=True):
        """
        获取游标的上下文管理器
        自动处理事务提交/回滚
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            yield cursor
            if commit:
                conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"SQL执行错误: {e}")
            raise
        finally:
            cursor.close()
    
    def execute_query(self, sql, params=None, fetch_one=False, fetch_all=True):
        """
        执行查询SQL
        :param sql: SQL语句
        :param params: 参数
        :param fetch_one: 是否只获取一条记录
        :param fetch_all: 是否获取所有记录
        :return: 查询结果
        """
        try:
            with self.get_cursor(commit=False) as cursor:
                cursor.execute(sql, params)
                
                if fetch_one:
                    return cursor.fetchone()
                elif fetch_all:
                    return cursor.fetchall()
                else:
                    return cursor.rowcount
        except Exception as e:
            logger.error(f"查询执行失败: {sql}, 参数: {params}, 错误: {e}")
            raise
    
    def execute_update(self, sql, params=None):
        """
        执行更新SQL（INSERT, UPDATE, DELETE）
        :param sql: SQL语句
        :param params: 参数
        :return: 受影响的行数
        """
        try:
            print(f"[DEBUG] execute_update - SQL: {sql}")
            print(f"[DEBUG] execute_update - Params: {params}")
            with self.get_cursor(commit=True) as cursor:
                result = cursor.execute(sql, params)
                rowcount = cursor.rowcount
                print(f"[DEBUG] execute_update - Execute result: {result}, Rowcount: {rowcount}")
                
            # 强制确保提交
            conn = self.get_connection()
            if not conn.get_autocommit():
                print(f"[DEBUG] execute_update - 手动提交事务")
                conn.commit()
                
            return rowcount
        except Exception as e:
            logger.error(f"更新执行失败: {sql}, 参数: {params}, 错误: {e}")
            print(f"[ERROR] execute_update - Exception: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def execute_insert(self, sql, params=None):
        """
        执行插入SQL
        :param sql: SQL语句
        :param params: 参数
        :return: 新插入记录的ID
        """
        try:
            with self.get_cursor(commit=True) as cursor:
                cursor.execute(sql, params)
                return cursor.lastrowid
        except Exception as e:
            logger.error(f"插入执行失败: {sql}, 参数: {params}, 错误: {e}")
            raise
    
    def execute_batch(self, sql, params_list):
        """
        批量执行SQL
        :param sql: SQL语句
        :param params_list: 参数列表
        :return: 受影响的总行数
        """
        try:
            with self.get_cursor(commit=True) as cursor:
                cursor.executemany(sql, params_list)
                return cursor.rowcount
        except Exception as e:
            logger.error(f"批量执行失败: {sql}, 错误: {e}")
            raise
    
    def call_procedure(self, proc_name, params=None):
        """
        调用存储过程
        :param proc_name: 存储过程名称
        :param params: 参数列表
        :return: 存储过程结果
        """
        try:
            with self.get_cursor(commit=True) as cursor:
                cursor.callproc(proc_name, params or [])
                # 获取结果集
                results = []
                for result in cursor.stored_results():
                    results.append(result.fetchall())
                return results
        except Exception as e:
            logger.error(f"存储过程调用失败: {proc_name}, 参数: {params}, 错误: {e}")
            raise
    
    def begin_transaction(self):
        """开始事务"""
        conn = self.get_connection()
        conn.begin()
    
    def commit_transaction(self):
        """提交事务"""
        conn = self.get_connection()
        conn.commit()
    
    def rollback_transaction(self):
        """回滚事务"""
        conn = self.get_connection()
        conn.rollback()
    
    @contextmanager
    def transaction(self):
        """事务上下文管理器"""
        self.begin_transaction()
        try:
            yield
            self.commit_transaction()
        except Exception as e:
            self.rollback_transaction()
            logger.error(f"事务回滚: {e}")
            raise

# 全局数据库管理器实例
db_manager = DatabaseManager()

def get_db_manager():
    """获取数据库管理器实例"""
    return db_manager

# 兼容性函数（保持与旧代码的兼容）
def execute_query(sql, params=None):
    """执行查询"""
    return db_manager.execute_query(sql, params)

def execute_update(sql, params=None):
    """执行更新"""
    return db_manager.execute_update(sql, params)

def execute_insert(sql, params=None):
    """执行插入"""
    return db_manager.execute_insert(sql, params)

if __name__ == "__main__":
    # 测试数据库连接
    print("🔧 测试华为云TaurusDB连接...")
    
    try:
        # 测试基本连接
        manager = get_db_manager()
        print("✅ 数据库连接成功")
        
        # 测试查询
        tables = manager.execute_query("SHOW TABLES")
        print(f"✅ 数据库包含 {len(tables)} 张表:")
        for table in tables:
            print(f"   - {list(table.values())[0]}")
        
        # 测试用户表查询
        users = manager.execute_query("SELECT COUNT(*) as count FROM users")
        print(f"✅ 用户表包含 {users[0]['count']} 条记录")
        
        print("🎉 数据库管理器测试完成！")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")