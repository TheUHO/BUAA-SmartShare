#!/usr/bin/env python3
"""
数据库连接测试脚本
用于测试华为云TaurusDB的连接
"""

import mysql.connector
import pymysql
from mysql.connector import Error

# 数据库连接配置 - 更新后的公网IP
DB_CONFIG = {
    'host': '124.70.86.207',
    'port': 3306,
    'user': 'u23373434',
    'password': 'Aa293078',
    'database': 'h_db23373434',
    'charset': 'utf8'
}

def test_mysql_connector():
    """使用mysql-connector-python测试连接"""
    print("🔍 测试 mysql-connector-python...")
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            db_info = connection.get_server_info()
            print(f"✅ mysql-connector-python 连接成功")
            print(f"   服务器版本: {db_info}")
            
            cursor = connection.cursor()
            cursor.execute("SELECT DATABASE();")
            database_name = cursor.fetchone()
            print(f"   当前数据库: {database_name[0]}")
            
            cursor.execute("SHOW TABLES;")
            tables = cursor.fetchall()
            print(f"   数据库中的表: {len(tables)} 个")
            if tables:
                for table in tables:
                    print(f"     - {table[0]}")
            else:
                print("     - 暂无表")
            
            cursor.close()
            connection.close()
            return True
            
    except Error as e:
        print(f"❌ mysql-connector-python 连接失败: {e}")
        return False

def test_pymysql():
    """使用PyMySQL测试连接"""
    print("\n🔍 测试 PyMySQL...")
    try:
        connection = pymysql.connect(**DB_CONFIG)
        print(f"✅ PyMySQL 连接成功")
        
        with connection.cursor() as cursor:
            cursor.execute("SELECT VERSION();")
            version = cursor.fetchone()
            print(f"   服务器版本: {version[0]}")
            
            cursor.execute("SELECT DATABASE();")
            database_name = cursor.fetchone()
            print(f"   当前数据库: {database_name[0]}")
            
            cursor.execute("SHOW TABLES;")
            tables = cursor.fetchall()
            print(f"   数据库中的表: {len(tables)} 个")
            if tables:
                for table in tables:
                    print(f"     - {table[0]}")
            else:
                print("     - 暂无表")
        
        connection.close()
        return True
        
    except Exception as e:
        print(f"❌ PyMySQL 连接失败: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 华为云 TaurusDB 连接测试")
    print("=" * 60)
    
    # 测试两种连接库
    mysql_connector_success = test_mysql_connector()
    pymysql_success = test_pymysql()
    
    print("\n" + "=" * 60)
    print("📊 测试结果汇总:")
    print(f"   mysql-connector-python: {'✅ 成功' if mysql_connector_success else '❌ 失败'}")
    print(f"   PyMySQL: {'✅ 成功' if pymysql_success else '❌ 失败'}")
    
    if mysql_connector_success or pymysql_success:
        print("\n🎉 数据库连接成功！可以开始开发了。")
    else:
        print("\n😞 数据库连接失败，需要检查配置。")
    
    print("=" * 60)