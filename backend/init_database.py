#!/usr/bin/env python3
"""
数据库初始化脚本
执行建表SQL并测试连接
"""

import os
import sys
import django
from django.conf import settings

# 动态获取项目根目录路径
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = SCRIPT_DIR  # 当前脚本就在项目根目录

# 设置Django配置
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartshare_backend.settings')
sys.path.insert(0, PROJECT_ROOT)  # 使用insert确保优先级
django.setup()

from smartshare_backend.db_manager import get_db_manager

def execute_sql_file(file_path):
    """执行SQL文件"""
    db = get_db_manager()

    # 测试连接（db_manager 提供 test_connection）
    if not db.test_connection():
        print("❌ 数据库连接失败")
        return False

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            raw = f.read()

        # 简单预处理：移除以 -- 开头的注释行和空行，避免分割错误
        lines = []
        in_block_comment = False
        for line in raw.splitlines():
            stripped = line.strip()
            if stripped.startswith('/*'):
                in_block_comment = True
                continue
            if in_block_comment:
                if '*/' in stripped:
                    in_block_comment = False
                continue
            if stripped.startswith('--') or not stripped:
                continue
            lines.append(line)

        sql_content = '\n'.join(lines)

        # 分割SQL语句（按分号），并过滤掉纯注释或空语句
        sql_statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]

        success_count = 0
        for i, sql in enumerate(sql_statements):
            # 使用 db_manager 的 execute_query / execute_update 执行
            try:
                if sql.strip().upper().startswith('SELECT') or sql.strip().upper().startswith('SHOW') or sql.strip().upper().startswith('DESC'):
                    result = db.execute_query(sql)
                    success_count += 1
                    print(f"✅ SQL {i+1}: 查询成功")
                    if result:
                        print(f"   结果: {result}")
                else:
                    result = db.execute_update(sql)
                    # 对于 DDL / 非查询语句，execute_update 返回受影响行数（可能为0），仍视为成功
                    success_count += 1
                    print(f"✅ SQL {i+1}: 执行成功，影响 {result} 行")
            except Exception as ex:
                print(f"❌ SQL {i+1}: 执行失败: {ex}")

        print(f"\n📊 执行统计: {success_count}/{len(sql_statements)} 条SQL成功")
        return success_count == len(sql_statements)

    except Exception as e:
        print(f"❌ 执行SQL文件失败: {e}")
        return False
    finally:
        try:
            db.close_connection()
        except Exception:
            pass

def test_tables():
    """测试表是否创建成功"""
    db = get_db_manager()

    if not db.test_connection():
        return False

    try:
        # 获取所有表名
        rows = db.execute_query("SHOW TABLES")
        tables = []
        if rows:
            # 不同驱动返回的列名可能不同，取每行的第一个值
            for r in rows:
                if isinstance(r, dict):
                    tables.append(list(r.values())[0])
                else:
                    tables.append(r[0])

        print(f"\n📋 数据库中的表（共{len(tables)}个）:")
        expected_tables = ['users', 'categories', 'items', 'orders', 'credit_logs',
                          'reviews', 'messages', 'arbitrations']

        for table in expected_tables:
            if table in tables:
                print(f"  ✅ {table}")
                # 获取表结构
                try:
                    structure = db.execute_query(f"DESCRIBE {table}")
                    print(f"     字段数: {len(structure) if structure else 0}")
                except Exception:
                    print(f"     无法获取表结构信息")
            else:
                print(f"  ❌ {table} (缺失)")

        return all(table in tables for table in expected_tables)

    except Exception as e:
        print(f"❌ 测试表失败: {e}")
        return False
    finally:
        try:
            db.close_connection()
        except Exception:
            pass

if __name__ == "__main__":
    print("🚀 开始初始化SmartShare数据库...")
    print("=" * 60)

    # 使用相对路径
    sql_file = os.path.join(PROJECT_ROOT, "sql", "create_tables.sql")

    if not os.path.exists(sql_file):
        print(f"❌ SQL文件不存在: {sql_file}")
        sys.exit(1)

    # 执行建表脚本
    print("📝 执行建表SQL脚本...")
    if execute_sql_file(sql_file):
        print("\n✅ 建表脚本执行成功！")
    else:
        print("\n❌ 建表脚本执行失败！")
        sys.exit(1)

    # 测试表结构
    print("\n🔍 验证表结构...")
    if test_tables():
        print("\n🎉 数据库初始化完成！所有表创建成功。")
    else:
        print("\n⚠️ 部分表创建失败，请检查。")

    print("=" * 60)