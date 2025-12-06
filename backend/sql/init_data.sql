-- ============================================================================
-- BUAA SmartShare 初始数据脚本
-- 用于在 MySQL 数据库中创建测试用户、物品、订单和其他数据
-- ============================================================================

-- 禁用外键检查，方便重新初始化数据
SET FOREIGN_KEY_CHECKS = 0;

-- ============================================================================
-- 1. 清空现有表数据（可选，如需保留数据请注释）
-- ============================================================================
-- TRUNCATE TABLE orders;
-- TRUNCATE TABLE reviews;
-- TRUNCATE TABLE messages;
-- TRUNCATE TABLE user_messages;
-- TRUNCATE TABLE items;
-- TRUNCATE TABLE credit_logs;
-- TRUNCATE TABLE users;
-- TRUNCATE TABLE categories;

-- ============================================================================
-- 2. 插入分类数据
-- ============================================================================
INSERT INTO categories (cid, cname, description, created_at) VALUES
(1, '数码产品', '手机、电脑、相机、平板等数码设备', NOW()),
(2, '生活电器', '小家电、厨房用品等日用电器', NOW()),
(3, '运动器材', '健身器材、球类、户外用品等', NOW()),
(4, '学习用品', '书籍、文具、实验设备等', NOW()),
(5, '交通工具', '自行车、电动车等交通工具', NOW()),
(6, '其他', '其他类型物品', NOW());

-- ============================================================================
-- 3. 插入用户数据（初始密码均为 123456 的哈希值）
-- ============================================================================
INSERT INTO users (uid, username, email, password, role, credit_score, coin, avatar_url, campus, created_at) VALUES
(1, 'admin', 'admin@buaa.edu.cn', 'pbkdf2_sha256$390000$...$admin_hash', 'admin', 100, 1000.00, 'https://api.dicebear.com/7.x/avataaars/svg?seed=admin', '沙河校区', NOW()),
(2, 'zhangsan', 'zhangsan@buaa.edu.cn', 'pbkdf2_sha256$390000$...$hash2', 'user', 95, 500.00, 'https://api.dicebear.com/7.x/avataaars/svg?seed=zhangsan', '沙河校区', NOW()),
(3, 'lisi', 'lisi@buaa.edu.cn', 'pbkdf2_sha256$390000$...$hash3', 'user', 88, 300.00, 'https://api.dicebear.com/7.x/avataaars/svg?seed=lisi', '学院路校区', NOW()),
(4, 'wangwu', 'wangwu@buaa.edu.cn', 'pbkdf2_sha256$390000$...$hash4', 'user', 92, 450.00, 'https://api.dicebear.com/7.x/avataaars/svg?seed=wangwu', '沙河校区', NOW()),
(5, 'zhaoliu', 'zhaoliu@buaa.edu.cn', 'pbkdf2_sha256$390000$...$hash5', 'user', 85, 200.00, 'https://api.dicebear.com/7.x/avataaars/svg?seed=zhaoliu', '学院路校区', NOW()),
(6, 'sunqi', 'sunqi@buaa.edu.cn', 'pbkdf2_sha256$390000$...$hash6', 'user', 91, 600.00, 'https://api.dicebear.com/7.x/avataaars/svg?seed=sunqi', '沙河校区', NOW()),
(7, 'zhou ba', 'zhouba@buaa.edu.cn', 'pbkdf2_sha256$390000$...$hash7', 'user', 87, 350.00, 'https://api.dicebear.com/7.x/avataaars/svg?seed=zhouba', '学院路校区', NOW()),
(8, 'wu jiu', 'wujiu@buaa.edu.cn', 'pbkdf2_sha256$390000$...$hash8', 'user', 89, 280.00, 'https://api.dicebear.com/7.x/avataaars/svg?seed=wujiu', '沙河校区', NOW());

-- ============================================================================
-- 4. 插入物品数据
-- ============================================================================
INSERT INTO items (iid, title, description, category_id, owner_uid, daily_rent, deposit, status, condition, location, campus, view_count, created_at) VALUES
-- 数码产品
(1, 'MacBook Pro 16英寸 2023款', '性能强劲的专业级笔记本，配置: M3 Max, 36GB内存, 512GB SSD，外观全新', 1, 2, 80.00, 5000.00, 'available', '全新', '宿舍', '沙河校区', 156, NOW()),
(2, '索尼 WH-1000XM5 降噪耳机', '业界领先的主动降噪技术，续航力超群，音质出色', 1, 3, 30.00, 800.00, 'available', '九成新', '图书馆', '学院路校区', 89, NOW()),
(3, 'iPad Pro 12.9英寸 M2', '搭载 Apple M2 芯片，支持 Apple Pencil 和 Magic Keyboard', 1, 4, 50.00, 2000.00, 'available', '八成新', '宿舍', '沙河校区', 234, NOW()),
(4, '佳能 EOS R6 专业相机', '全画幅无反相机，4500万像素，4K视频录制，完整配套', 1, 2, 150.00, 8000.00, 'rented', '九成新', '宿舍', '沙河校区', 412, NOW()),
(5, '华为 MateBook X Pro', '轻薄便携，性能均衡，商务办公首选', 1, 5, 40.00, 2500.00, 'available', '九成新', '宿舍', '学院路校区', 98, NOW()),

-- 生活电器
(6, 'Dyson V15 无绳吸尘器', '强力吸力，无绳设计，智能检测灰尘浓度', 2, 6, 35.00, 1500.00, 'available', '八成新', '宿舍', '沙河校区', 145, NOW()),
(7, '飞利浦空气炸锅 5L', '大容量，快速加热，低油烹饪，健康美食', 2, 3, 20.00, 600.00, 'available', '九成新', '宿舍', '学院路校区', 267, NOW()),
(8, 'Nespresso 咖啡机', '一键式浓缩咖啡制作，专业级家用咖啡机', 2, 7, 25.00, 1200.00, 'available', '全新', '宿舍', '学院路校区', 178, NOW()),
(9, '美的洗碗机 13套', '全自动洗碗，节能环保，大容量', 2, 4, 40.00, 2000.00, 'available', '八成新', '宿舍', '沙河校区', 56, NOW()),

-- 运动器材
(10, 'Peloton 动感单车', '智能健身车，内置屏幕，海量线上课程', 3, 8, 60.00, 3000.00, 'available', '八成新', '宿舍', '沙河校区', 234, NOW()),
(11, 'TRX 悬挂训练系统', '便携式全身训练工具，适合各种健身水平', 3, 6, 15.00, 400.00, 'available', '九成新', '宿舍', '沙河校区', 112, NOW()),
(12, '乔山跑步机', '家用电动跑步机，多种运动模式，折叠设计', 3, 2, 45.00, 2500.00, 'available', '八成新', '宿舍', '沙河校区', 189, NOW()),
(13, 'Gopro Hero 11 运动相机', '4K 60fps 录制，防水防抖，户外探险必备', 1, 5, 35.00, 1500.00, 'available', '九成新', '宿舍', '学院路校区', 276, NOW()),

-- 学习用品
(14, '高等数学 第八版 上下册', '同济大学数学系编，大学必修教材', 4, 3, 10.00, 200.00, 'available', '八成新', '图书馆', '学院路校区', 78, NOW()),
(15, '数据结构 严蔚敏版', '经典教材，算法基础必读', 4, 7, 12.00, 250.00, 'available', '九成新', '宿舍', '学院路校区', 145, NOW()),
(16, 'GRE 官方指南', '托福备考必备资料，最新版本', 4, 4, 15.00, 300.00, 'available', '七成新', '宿舍', '沙河校区', 92, NOW()),
(17, 'Adobe Creative Cloud 订阅', '半年订阅账号，包含 PS、Pr 等全套软件', 4, 2, 5.00, 50.00, 'available', '全新', '宿舍', '沙河校区', 234, NOW()),

-- 交通工具
(18, 'Giant Escape 3 公路自行车', '铝合金车架，21速变速，舒适骑行', 5, 6, 25.00, 1000.00, 'available', '八成新', '宿舍', '沙河校区', 167, NOW()),
(19, '小米电动滑板车 Pro2', '续航 55km，折叠便携，城市出行利器', 5, 8, 30.00, 1500.00, 'available', '九成新', '宿舍', '沙河校区', 289, NOW()),
(20, 'Brompton 折叠自行车', '便携式折叠车，英国进口，品质优秀', 5, 5, 50.00, 2500.00, 'available', '九成新', '宿舍', '学院路校区', 156, NOW());

-- ============================================================================
-- 5. 插入订单数据
-- ============================================================================
INSERT INTO orders (oid, iid, renter_uid, owner_uid, start_time, end_time, daily_rent, deposit, total_rent, status, remark, created_at) VALUES
(1, 4, 3, 2, DATE_ADD(NOW(), INTERVAL 1 DAY), DATE_ADD(NOW(), INTERVAL 8 DAY), 150.00, 8000.00, 1050.00, 'confirmed', '用于学位论文撍影', NOW()),
(2, 1, 5, 2, DATE_ADD(NOW(), INTERVAL 3 DAY), DATE_ADD(NOW(), INTERVAL 10 DAY), 80.00, 5000.00, 560.00, 'pending', '暑期项目开发需要', NOW()),
(3, 12, 7, 2, DATE_ADD(NOW(), INTERVAL 5 DAY), DATE_ADD(NOW(), INTERVAL 15 DAY), 45.00, 2500.00, 450.00, 'pending', '健身计划', NOW()),
(4, 8, 2, 7, DATE_ADD(NOW(), INTERVAL 2 DAY), DATE_ADD(NOW(), INTERVAL 12 DAY), 25.00, 1200.00, 250.00, 'confirmed', '办公室咖啡方案', NOW()),
(5, 19, 4, 8, DATE_ADD(NOW(), INTERVAL 7 DAY), DATE_ADD(NOW(), INTERVAL 14 DAY), 30.00, 1500.00, 210.00, 'pending', '短期通勤', NOW());

-- ============================================================================
-- 6. 插入消息数据
-- ============================================================================
INSERT INTO messages (mid, sender_uid, receiver_uid, content, message_type, is_read, created_at) VALUES
(1, 2, 3, '您好，MacBook 还有吗？', 'text', 1, DATE_SUB(NOW(), INTERVAL 2 HOUR)),
(2, 3, 2, '有的，已为您保留。', 'text', 1, DATE_SUB(NOW(), INTERVAL 1 HOUR 50 MINUTE)),
(3, 2, 5, '能租用您的电动滑板车吗？', 'text', 0, DATE_SUB(NOW(), INTERVAL 1 HOUR)),
(4, 5, 2, '可以的，请联系我确认细节。', 'text', 0, DATE_SUB(NOW(), INTERVAL 50 MINUTE)),
(5, 4, 6, '您的跑步机什么时候可用？', 'text', 1, DATE_SUB(NOW(), INTERVAL 30 MINUTE)),
(6, 6, 4, '下周一开始可用，每天晚上8点到10点', 'text', 1, DATE_SUB(NOW(), INTERVAL 20 MINUTE)),
(7, 3, 7, '咖啡机还有吗？', 'text', 0, DATE_SUB(NOW(), INTERVAL 15 MINUTE)),
(8, 7, 3, '有，今天可以送你。', 'text', 0, DATE_SUB(NOW(), INTERVAL 10 MINUTE));

-- ============================================================================
-- 7. 插入评价数据
-- ============================================================================
INSERT INTO reviews (rid, oid, renter_uid, owner_uid, rating, title, content, created_at) VALUES
(1, 1, 3, 2, 5, '非常专业的出租体验', '设备状况完美，沟通及时，推荐！', DATE_SUB(NOW(), INTERVAL 15 DAY)),
(2, 2, 5, 2, 4, '满意的交易', '物品如描述所言，略微有些磨损但可以接受', DATE_SUB(NOW(), INTERVAL 8 DAY)),
(3, 3, 7, 2, 5, '优秀的房东', '非常负责任，物品完好，会再次租赁', DATE_SUB(NOW(), INTERVAL 5 DAY)),
(4, 4, 2, 7, 5, '完美的咖啡机', '设备运转正常，咖啡品质有保障', DATE_SUB(NOW(), INTERVAL 3 DAY));

-- ============================================================================
-- 8. 插入信用积分记录
-- ============================================================================
INSERT INTO credit_logs (clid, user_uid, change_amount, reason, transaction_type, related_table, related_id, created_at) VALUES
(1, 2, 5, '成功完成订单', 'order_completed', 'orders', 1, DATE_SUB(NOW(), INTERVAL 15 DAY)),
(2, 3, 5, '给出租方好评', 'review_given', 'reviews', 1, DATE_SUB(NOW(), INTERVAL 14 DAY)),
(3, 5, -2, '迟到归还物品', 'late_return', 'orders', 2, DATE_SUB(NOW(), INTERVAL 8 DAY)),
(4, 7, 3, '收到好评', 'review_received', 'reviews', 4, DATE_SUB(NOW(), INTERVAL 3 DAY)),
(5, 6, 4, '成功完成订单', 'order_completed', 'orders', 5, NOW());

-- ============================================================================
-- 9. 恢复外键检查
-- ============================================================================
SET FOREIGN_KEY_CHECKS = 1;

-- ============================================================================
-- 完成信息
-- ============================================================================
-- 这个脚本创建了以下测试数据：
-- - 8 个用户（1个管理员，7个普通用户）
-- - 6 个分类
-- - 20 个物品
-- - 5 个订单
-- - 8 条消息记录
-- - 4 条评价记录
-- - 5 条信用积分变动记录
-- ============================================================================
