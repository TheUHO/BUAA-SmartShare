#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Seed demo data into Huawei Cloud TaurusDB using the shared db_manager.

This script:
  - does NOT touch Django DATABASES settings
  - uses raw SQL through smartshare_backend.db_manager
  - prints ASCII-only logs to avoid encoding issues
"""

import os
from datetime import datetime, timedelta

import django
from django.contrib.auth.hashers import make_password

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartshare_backend.settings')


from smartshare_backend.db_manager import get_db_manager

db = get_db_manager()


def log(message: str) -> None:
    print(message)


def disable_foreign_keys() -> None:
    db.execute_update("SET FOREIGN_KEY_CHECKS = 0;")


def enable_foreign_keys() -> None:
    db.execute_update("SET FOREIGN_KEY_CHECKS = 1;")


def clear_tables() -> None:
    log("Cleaning existing data...")
    tables = [
        "messages",
        "reviews",
        "orders",
        "items",
        "credit_logs",
        "users",
        "categories",
    ]
    for table in tables:
        db.execute_update(f"DELETE FROM {table};")
    log("Tables cleared.")


def seed_categories() -> None:
    rows = [
        (1, '数码产品', '手机、电脑、相机、平板等数码设备'),
        (2, '生活电器', '小家电、厨房用品等日用电器'),
        (3, '运动器材', '健身器材、球类、户外用品等'),
        (4, '学习用品', '书籍、文具、实验设备等'),
        (5, '交通工具', '自行车、电动车等交通工具'),
        (6, '其他', '其他类型物品'),
    ]
    sql = "REPLACE INTO categories (cid, cname, description) VALUES (%s, %s, %s);"
    db.execute_batch(sql, rows)
    log(f"Categories seeded: {len(rows)}")


def seed_users() -> None:
    now = datetime.utcnow()
    rows = [
        (1, 'admin', 'admin@buaa.edu.cn', make_password('123456'), None, 1000.00, 'admin', 100, 'https://api.dicebear.com/7.x/avataaars/svg?seed=admin', None, now, True),
        (2, 'zhangsan', 'zhangsan@buaa.edu.cn', make_password('123456'), None, 500.00, 'student', 95, 'https://api.dicebear.com/7.x/avataaars/svg?seed=zhangsan', None, now, True),
        (3, 'lisi', 'lisi@buaa.edu.cn', make_password('123456'), None, 300.00, 'student', 88, 'https://api.dicebear.com/7.x/avataaars/svg?seed=lisi', None, now, True),
        (4, 'wangwu', 'wangwu@buaa.edu.cn', make_password('123456'), None, 450.00, 'student', 92, 'https://api.dicebear.com/7.x/avataaars/svg?seed=wangwu', None, now, True),
        (5, 'zhaoliu', 'zhaoliu@buaa.edu.cn', make_password('123456'), None, 200.00, 'student', 85, 'https://api.dicebear.com/7.x/avataaars/svg?seed=zhaoliu', None, now, True),
        (6, 'sunqi', 'sunqi@buaa.edu.cn', make_password('123456'), None, 600.00, 'student', 91, 'https://api.dicebear.com/7.x/avataaars/svg?seed=sunqi', None, now, True),
        (7, 'zhouba', 'zhouba@buaa.edu.cn', make_password('123456'), None, 350.00, 'student', 87, 'https://api.dicebear.com/7.x/avataaars/svg?seed=zhouba', None, now, True),
        (8, 'wujiu', 'wujiu@buaa.edu.cn', make_password('123456'), None, 280.00, 'student', 89, 'https://api.dicebear.com/7.x/avataaars/svg?seed=wujiu', None, now, True),
    ]
    sql = (
        "REPLACE INTO users "
        "(uid, username, email, password_hash, phone, coin, role, credit_score, avatar_url, student_id, created_at, is_active) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);"
    )
    db.execute_batch(sql, rows)
    log(f"Users seeded: {len(rows)}")


def seed_items() -> None:
    now = datetime.utcnow()
    rows = [
        (1, 2, 1, 'MacBook Pro 16英寸 2023款', '性能强劲的专业级笔记本，配置: M3 Max, 36GB内存, 512GB SSD，外观全新', '沙河校区', '宿舍', 80.00, 5000.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=macbook"]', 156, 0, now, now),
        (2, 3, 1, '索尼 WH-1000XM5 降噪耳机', '业界领先的主动降噪技术，续航力超群，音质出色', '学院路校区', '图书馆', 30.00, 800.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=earphone"]', 89, 0, now, now),
        (3, 2, 1, 'iPad Pro 12.9英寸 M2', '搭载 Apple M2 芯片，支持 Apple Pencil 和 Magic Keyboard', '沙河校区', '宿舍', 50.00, 2000.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=ipad"]', 234, 0, now, now),
        (4, 3, 1, '佳能 EOS R6 专业相机', '全画幅无反相机，4500万像素，4K视频录制，完整配套', '沙河校区', '宿舍', 150.00, 8000.00, 'rented', '["https://api.dicebear.com/7.x/shapes/svg?seed=camera"]', 412, 0, now, now),
        (5, 4, 1, '华为 MateBook X Pro', '轻薄便携，性能均衡，商务办公首选', '学院路校区', '宿舍', 40.00, 2500.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=mateook"]', 98, 0, now, now),
        (6, 3, 2, 'Dyson V15 无绳吸尘器', '强力吸力，无绳设计，智能检测灰尘浓度', '沙河校区', '宿舍', 35.00, 1500.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=dyson"]', 145, 0, now, now),
        (7, 6, 2, '飞利浦空气炸锅 5L', '大容量，快速加热，低油烹饪，健康美食', '学院路校区', '宿舍', 20.00, 600.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=airfryer"]', 267, 0, now, now),
        (8, 7, 2, 'Nespresso 咖啡机', '一键式浓缩咖啡制作，专业级家用咖啡机', '学院路校区', '宿舍', 25.00, 1200.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=coffee"]', 178, 0, now, now),
        (9, 2, 2, '美的洗碗机 13套', '全自动洗碗，节能环保，大容量', '沙河校区', '宿舍', 40.00, 2000.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=dishwasher"]', 56, 0, now, now),
        (10, 2, 3, 'Peloton 动感单车', '智能健身车，内置屏幕，海量线上课程', '沙河校区', '宿舍', 60.00, 3000.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=bike"]', 234, 0, now, now),
        (11, 6, 3, 'TRX 悬挂训练系统', '便携式全身训练工具，适合各种健身水平', '沙河校区', '宿舍', 15.00, 400.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=trx"]', 112, 0, now, now),
        (12, 2, 3, '乔山跑步机', '家用电动跑步机，多种运动模式，折叠设计', '沙河校区', '宿舍', 45.00, 2500.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=treadmill"]', 189, 0, now, now),
        (13, 5, 1, 'Gopro Hero 11 运动相机', '4K 60fps 录制，防水防抖，户外探险必备', '学院路校区', '宿舍', 35.00, 1500.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=gopro"]', 276, 0, now, now),
        (14, 3, 4, '高等数学 第八版 上下册', '同济大学数学系编，大学必修教材', '学院路校区', '图书馆', 10.00, 200.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=math"]', 78, 0, now, now),
        (15, 7, 4, '数据结构 严蔚敏版', '经典教材，算法基础必读', '学院路校区', '宿舍', 12.00, 250.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=ds"]', 145, 0, now, now),
        (16, 4, 4, 'GRE 官方指南', '托福备考必备资料，最新版本', '沙河校区', '宿舍', 15.00, 300.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=gre"]', 92, 0, now, now),
        (17, 2, 4, 'Adobe Creative Cloud 订阅', '半年订阅账号，包含 PS、Pr 等全套软件', '沙河校区', '宿舍', 5.00, 50.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=adobe"]', 234, 0, now, now),
        (18, 6, 5, 'Giant Escape 3 公路自行车', '铝合金车架，21速变速，舒适骑行', '沙河校区', '宿舍', 25.00, 1000.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=bike2"]', 167, 0, now, now),
        (19, 8, 5, '小米电动滑板车 Pro2', '续航 55km，折叠便携，城市出行利器', '沙河校区', '宿舍', 30.00, 1500.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=scooter"]', 289, 0, now, now),
        (20, 5, 5, 'Brompton 折叠自行车', '便携式折叠车，英国进口，品质优秀', '学院路校区', '宿舍', 50.00, 2500.00, 'available', '["https://api.dicebear.com/7.x/shapes/svg?seed=brompton"]', 156, 0, now, now),
    ]
    sql = (
        "REPLACE INTO items "
        "(iid, owner_uid, cid, title, description, campus, location, daily_rent, deposit, status, image_urls, view_count, rent_count, created_at, updated_at) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);"
    )
    db.execute_batch(sql, rows)
    log(f"Items seeded: {len(rows)}")


def seed_orders() -> None:
    now = datetime.now(BEIJING_TZ).replace(tzinfo=None)
    rows = [
        (1, 4, 3, now + timedelta(days=1), now + timedelta(days=8), None, 'confirmed', 150.00, 8000.00, 1050.00, None, 0.00, '用于学位论文拍摄', now, now),
        (2, 1, 5, now + timedelta(days=3), now + timedelta(days=10), None, 'pending', 80.00, 5000.00, 560.00, None, 0.00, '暑期项目开发需要', now, now),
        (3, 12, 7, now + timedelta(days=5), now + timedelta(days=15), None, 'pending', 45.00, 2500.00, 450.00, None, 0.00, '健身计划', now, now),
        (4, 8, 2, now + timedelta(days=2), now + timedelta(days=12), None, 'confirmed', 25.00, 1200.00, 250.00, None, 0.00, '办公室咖啡方案', now, now),
        (5, 19, 4, now + timedelta(days=7), now + timedelta(days=14), None, 'pending', 30.00, 1500.00, 210.00, None, 0.00, '短期通勤', now, now),
    ]
    sql = (
        "REPLACE INTO orders "
        "(oid, iid, renter_uid, start_time, end_time, actual_return_time, status, daily_rent, deposit, total_rent, final_total_amount, penalty_amount, remark, created_at, updated_at) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);"
    )
    db.execute_batch(sql, rows)
    log(f"Orders seeded: {len(rows)}")


def seed_messages() -> None:
    now = datetime.now(BEIJING_TZ).replace(tzinfo=None)
    rows = [
        (1, 2, 3, '您好，MacBook 还有吗？', 'text', 1, now - timedelta(hours=2)),
        (2, 3, 2, '有的，已为您保留。', 'text', 1, now - timedelta(hours=1, minutes=50)),
        (3, 2, 5, '能租用您的电动滑板车吗？', 'text', 0, now - timedelta(hours=1)),
        (4, 5, 2, '可以的，请联系我确认细节。', 'text', 0, now - timedelta(minutes=50)),
        (5, 4, 6, '您的跑步机什么时候可用？', 'text', 1, now - timedelta(minutes=30)),
        (6, 6, 4, '下周一开始可用，每天晚上8点到10点', 'text', 1, now - timedelta(minutes=20)),
        (7, 3, 7, '咖啡机还有吗？', 'text', 0, now - timedelta(minutes=15)),
        (8, 7, 3, '有，今天可以送你。', 'text', 0, now - timedelta(minutes=10)),
    ]
    sql = (
        "REPLACE INTO messages "
        "(mid, sender_uid, receiver_uid, content, message_type, is_read, created_at) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s);"
    )
    db.execute_batch(sql, rows)
    log(f"Messages seeded: {len(rows)}")


def seed_reviews() -> None:
    now = datetime.now(BEIJING_TZ).replace(tzinfo=None)
    rows = [
        (1, 1, 3, 2, 5, '非常专业的出租体验，设备状况完美，沟通及时，推荐！', False, now),
        (2, 2, 5, 2, 4, '满意的交易，物品如描述所言，略微有些磨损但可以接受', False, now),
        (3, 3, 7, 2, 5, '优秀的房东，非常负责任，物品完好，会再次租赁', False, now),
        (4, 4, 2, 7, 5, '完美的咖啡机，设备运转正常，咖啡品质有保障', False, now),
    ]
    sql = (
        "REPLACE INTO reviews "
        "(rid, oid, reviewer_uid, reviewee_uid, rating, comment, is_anonymous, created_at) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s);"
    )
    db.execute_batch(sql, rows)
    log(f"Reviews seeded: {len(rows)}")


def seed_credit_logs() -> None:
    now = datetime.now(BEIJING_TZ).replace(tzinfo=None)
    rows = [
        (1, 2, 'reward', 5, '成功完成订单', 1, None, 90, 95, now - timedelta(days=15)),
        (2, 3, 'reward', 5, '给出租方好评', 1, None, 83, 88, now - timedelta(days=14)),
        (3, 5, 'penalty', -2, '迟到归还物品', 2, None, 87, 85, now - timedelta(days=8)),
        (4, 7, 'reward', 3, '收到好评', 4, None, 84, 87, now - timedelta(days=3)),
        (5, 6, 'reward', 4, '成功完成订单', 5, None, 87, 91, now),
    ]
    sql = (
        "REPLACE INTO credit_logs "
        "(clid, uid, type, amount, reason, related_oid, admin_uid, before_score, after_score, created_at) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s);"
    )
    db.execute_batch(sql, rows)
    log(f"Credit logs seeded: {len(rows)}")


def print_counts() -> None:
    tables = ["categories", "users", "items", "orders", "messages", "reviews", "credit_logs"]
    for table in tables:
        row = db.execute_query(f"SELECT COUNT(*) AS cnt FROM {table};", fetch_one=True)
        count = row.get("cnt", 0) if row else 0
        log(f"{table}: {count}")


def main() -> None:
    log("============================================")
    log("Seeding Huawei Cloud TaurusDB with demo data")
    log("============================================")

    disable_foreign_keys()
    clear_tables()
    seed_categories()
    seed_users()
    seed_items()
    seed_orders()
    seed_messages()
    seed_reviews()
    seed_credit_logs()
    enable_foreign_keys()

    log("Seed finished. Current row counts:")
    print_counts()
    log("Done.")


if __name__ == "__main__":
    main()
