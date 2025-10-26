#!/usr/bin/env python3
"""
原生SQL数据库管理器
严格按照课程要求，不使用Django ORM，所有数据库操作都使用原生SQL
"""

import pymysql
import mysql.connector
from mysql.connector import Error
from django.conf import settings
import json
from datetime import datetime
from decimal import Decimal


class RawSQLManager:
    """
    原生SQL数据库管理器
    负责所有数据库连接和SQL执行
    """
    
    def __init__(self, use_pymysql=True):
        """
        初始化数据库管理器
        
        Args:
            use_pymysql (bool): 是否使用PyMySQL，默认True，False则使用mysql-connector-python
        """
        self.use_pymysql = use_pymysql
        self.db_config = settings.TAURUS_DB_CONFIG
        self.connection = None
    
    def connect(self):
        """建立数据库连接"""
        try:
            if self.use_pymysql:
                self.connection = pymysql.connect(
                    cursorclass=pymysql.cursors.DictCursor,
                    **self.db_config
                )
                print("✅ PyMySQL 连接成功")
            else:
                self.connection = mysql.connector.connect(**self.db_config)
                print("✅ mysql-connector-python 连接成功")
            return True
        except Exception as e:
            print(f"❌ 数据库连接失败: {e}")
            return False
    
    def disconnect(self):
        """关闭数据库连接"""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def execute_query(self, sql, params=None, fetch_all=True):
        """
        执行查询SQL语句
        
        Args:
            sql (str): SQL查询语句
            params (tuple/list): SQL参数
            fetch_all (bool): True返回所有结果，False返回单条结果
            
        Returns:
            查询结果或None
        """
        if not self.connection:
            if not self.connect():
                return None
        
        try:
            if self.use_pymysql:
                with self.connection.cursor() as cursor:
                    cursor.execute(sql, params)
                    if fetch_all:
                        result = cursor.fetchall()
                    else:
                        result = cursor.fetchone()
                    return result
            else:
                cursor = self.connection.cursor(dictionary=True)
                cursor.execute(sql, params)
                if fetch_all:
                    result = cursor.fetchall()
                else:
                    result = cursor.fetchone()
                cursor.close()
                return result
        except Exception as e:
            print(f"❌ 查询执行失败: {e}")
            print(f"SQL: {sql}")
            print(f"参数: {params}")
            return None
    
    def execute_update(self, sql, params=None):
        """
        执行更新SQL语句（INSERT, UPDATE, DELETE）
        
        Args:
            sql (str): SQL更新语句
            params (tuple/list): SQL参数
            
        Returns:
            dict: 包含 rowcount 和 lastrowid 的字典，失败返回None
        """
        if not self.connection:
            if not self.connect():
                return None
        
        try:
            if self.use_pymysql:
                with self.connection.cursor() as cursor:
                    affected_rows = cursor.execute(sql, params)
                    self.connection.commit()
                    return {
                        'rowcount': affected_rows,
                        'lastrowid': cursor.lastrowid
                    }
            else:
                cursor = self.connection.cursor(dictionary=True)
                cursor.execute(sql, params)
                affected_rows = cursor.rowcount
                last_row_id = cursor.lastrowid
                self.connection.commit()
                cursor.close()
                return {
                    'rowcount': affected_rows,
                    'lastrowid': last_row_id
                }
        except Exception as e:
            print(f"❌ 更新执行失败: {e}")
            print(f"SQL: {sql}")
            print(f"参数: {params}")
            if self.connection:
                self.connection.rollback()
            return None
    
    def execute_transaction(self, sql_list):
        """
        执行事务（多条SQL语句）
        
        Args:
            sql_list (list): SQL语句和参数的列表，格式：[(sql, params), ...]
            
        Returns:
            成功返回True，失败返回False
        """
        if not self.connection:
            if not self.connect():
                return False
        
        try:
            if self.use_pymysql:
                self.connection.begin()
                with self.connection.cursor() as cursor:
                    for sql, params in sql_list:
                        cursor.execute(sql, params)
                self.connection.commit()
            else:
                self.connection.start_transaction()
                cursor = self.connection.cursor()
                for sql, params in sql_list:
                    cursor.execute(sql, params)
                self.connection.commit()
                cursor.close()
            
            print(f"✅ 事务执行成功，共 {len(sql_list)} 条SQL")
            return True
        except Exception as e:
            print(f"❌ 事务执行失败: {e}")
            if self.connection:
                self.connection.rollback()
            return False
    
    def call_procedure(self, proc_name, params=None):
        """
        调用存储过程
        
        Args:
            proc_name (str): 存储过程名称
            params (tuple/list): 参数
            
        Returns:
            存储过程结果
        """
        if not self.connection:
            if not self.connect():
                return None
        
        try:
            if self.use_pymysql:
                with self.connection.cursor() as cursor:
                    cursor.callproc(proc_name, params)
                    result = cursor.fetchall()
                    return result
            else:
                cursor = self.connection.cursor()
                cursor.callproc(proc_name, params)
                result = cursor.fetchall()
                cursor.close()
                return result
        except Exception as e:
            print(f"❌ 存储过程调用失败: {e}")
            return None
    
    def get_table_structure(self, table_name):
        """获取表结构信息"""
        sql = f"DESCRIBE {table_name}"
        return self.execute_query(sql)
    
    def get_all_tables(self):
        """获取所有表名"""
        sql = "SHOW TABLES"
        result = self.execute_query(sql)
        if result:
            return [row[0] for row in result]
        return []
    
    def convert_to_json_serializable(self, obj):
        """
        将数据库查询结果转换为JSON可序列化的格式
        """
        if isinstance(obj, list):
            return [self.convert_to_json_serializable(item) for item in obj]
        elif isinstance(obj, tuple):
            return [self.convert_to_json_serializable(item) for item in obj]
        elif isinstance(obj, datetime):
            return obj.isoformat()
        elif isinstance(obj, Decimal):
            return float(obj)
        else:
            return obj


# 全局数据库管理器实例
db_manager = RawSQLManager()


def get_db_manager():
    """获取数据库管理器实例"""
    return db_manager