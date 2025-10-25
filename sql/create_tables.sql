-- ==========================================
-- 智享北航数据库建表脚本
-- SmartShare BUAA Database DDL
-- ==========================================

-- 设置字符集和排序规则
SET NAMES utf8;
SET character_set_client = utf8;

-- 删除已存在的表（按照外键依赖顺序）
DROP TABLE IF EXISTS arbitrations;
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS messages;
DROP TABLE IF EXISTS credit_logs;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS items;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS users;

-- ==========================================
-- 1. 用户表 (User)
-- ==========================================
CREATE TABLE users (
    uid INT PRIMARY KEY AUTO_INCREMENT COMMENT '用户ID',
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
    email VARCHAR(100) NOT NULL UNIQUE COMMENT '邮箱',
    password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希',
    phone VARCHAR(20) COMMENT '手机号',
    role ENUM('student', 'admin') DEFAULT 'student' NOT NULL COMMENT '角色：学生/管理员',
    campus VARCHAR(50) NOT NULL COMMENT '校区',
    credit_score INT DEFAULT 100 NOT NULL COMMENT '信用积分',
    avatar_url VARCHAR(500) COMMENT '头像链接',
    real_name VARCHAR(50) COMMENT '真实姓名',
    student_id VARCHAR(20) COMMENT '学号',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否激活',
    
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_campus (campus),
    INDEX idx_credit_score (credit_score),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='用户表';

-- ==========================================
-- 2. 分类表 (Category)
-- ==========================================
CREATE TABLE categories (
    cid INT PRIMARY KEY AUTO_INCREMENT COMMENT '分类ID',
    cname VARCHAR(100) NOT NULL UNIQUE COMMENT '分类名称',
    description TEXT COMMENT '分类描述',
    parent_id INT COMMENT '父分类ID（支持层级分类）',
    icon_url VARCHAR(500) COMMENT '分类图标',
    sort_order INT DEFAULT 0 COMMENT '排序权重',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    INDEX idx_cname (cname),
    INDEX idx_parent_id (parent_id),
    INDEX idx_sort_order (sort_order),
    FOREIGN KEY (parent_id) REFERENCES categories(cid) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='物品分类表';

-- ==========================================
-- 3. 物品表 (Item)
-- ==========================================
CREATE TABLE items (
    iid INT PRIMARY KEY AUTO_INCREMENT COMMENT '物品ID',
    owner_uid INT NOT NULL COMMENT '所有者用户ID',
    cid INT NOT NULL COMMENT '分类ID',
    title VARCHAR(200) NOT NULL COMMENT '物品标题',
    description TEXT COMMENT '物品描述',
    campus VARCHAR(50) NOT NULL COMMENT '所在校区',
    location VARCHAR(200) COMMENT '具体位置',
    daily_rent DECIMAL(10,2) NOT NULL COMMENT '日租金',
    deposit DECIMAL(10,2) NOT NULL COMMENT '押金',
    condition_desc TEXT COMMENT '物品状况描述',
    image_urls JSON COMMENT '物品图片链接数组',
    tags VARCHAR(500) COMMENT '标签（逗号分隔）',
    is_available BOOLEAN DEFAULT TRUE COMMENT '是否可出租',
    view_count INT DEFAULT 0 COMMENT '浏览次数',
    rent_count INT DEFAULT 0 COMMENT '租借次数',
    avg_rating DECIMAL(3,2) DEFAULT 0.00 COMMENT '平均评分',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_owner_uid (owner_uid),
    INDEX idx_cid (cid),
    INDEX idx_campus (campus),
    INDEX idx_title (title),
    INDEX idx_daily_rent (daily_rent),
    INDEX idx_is_available (is_available),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (owner_uid) REFERENCES users(uid) ON DELETE CASCADE,
    FOREIGN KEY (cid) REFERENCES categories(cid) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='物品表';

-- ==========================================
-- 4. 租赁订单表 (Order)
-- ==========================================
CREATE TABLE orders (
    oid INT PRIMARY KEY AUTO_INCREMENT COMMENT '订单ID',
    iid INT NOT NULL COMMENT '物品ID',
    renter_uid INT NOT NULL COMMENT '租客用户ID',
    owner_uid INT NOT NULL COMMENT '物主用户ID',
    start_time DATETIME NOT NULL COMMENT '租赁开始时间',
    end_time DATETIME NOT NULL COMMENT '租赁结束时间',
    actual_return_time DATETIME COMMENT '实际归还时间',
    status ENUM('pending', 'confirmed', 'in_progress', 'completed', 'cancelled', 'dispute') 
           DEFAULT 'pending' NOT NULL COMMENT '订单状态',
    daily_rent DECIMAL(10,2) NOT NULL COMMENT '日租金（订单时的价格）',
    deposit DECIMAL(10,2) NOT NULL COMMENT '押金',
    total_rent DECIMAL(10,2) NOT NULL COMMENT '总租金',
    final_total_amount DECIMAL(10,2) COMMENT '最终结算金额（包含罚款等）',
    penalty_amount DECIMAL(10,2) DEFAULT 0.00 COMMENT '罚款金额',
    remark TEXT COMMENT '订单备注',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_iid (iid),
    INDEX idx_renter_uid (renter_uid),
    INDEX idx_owner_uid (owner_uid),
    INDEX idx_start_time (start_time),
    INDEX idx_end_time (end_time),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at),
    -- 核心复合索引：防止时间冲突
    INDEX idx_item_time (iid, start_time, end_time),
    FOREIGN KEY (iid) REFERENCES items(iid) ON DELETE CASCADE,
    FOREIGN KEY (renter_uid) REFERENCES users(uid) ON DELETE CASCADE,
    FOREIGN KEY (owner_uid) REFERENCES users(uid) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='租赁订单表';

-- ==========================================
-- 5. 信用变动记录表 (CreditLog)
-- ==========================================
CREATE TABLE credit_logs (
    clid INT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    uid INT NOT NULL COMMENT '用户ID',
    type ENUM('penalty', 'reward', 'adjustment', 'initial') NOT NULL COMMENT '变动类型',
    amount INT NOT NULL COMMENT '变动值（正数为增加，负数为扣除）',
    reason VARCHAR(500) COMMENT '变动原因',
    related_oid INT COMMENT '关联订单ID',
    admin_uid INT COMMENT '操作管理员ID（如果是管理员操作）',
    before_score INT NOT NULL COMMENT '变动前积分',
    after_score INT NOT NULL COMMENT '变动后积分',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '记录时间',
    
    INDEX idx_uid (uid),
    INDEX idx_type (type),
    INDEX idx_related_oid (related_oid),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (uid) REFERENCES users(uid) ON DELETE CASCADE,
    FOREIGN KEY (related_oid) REFERENCES orders(oid) ON DELETE SET NULL,
    FOREIGN KEY (admin_uid) REFERENCES users(uid) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='信用变动记录表';

-- ==========================================
-- 6. 评论与评分表 (Review)
-- ==========================================
CREATE TABLE reviews (
    rid INT PRIMARY KEY AUTO_INCREMENT COMMENT '评论ID',
    oid INT NOT NULL UNIQUE COMMENT '订单ID（一个订单只能有一个评价）',
    reviewer_uid INT NOT NULL COMMENT '评价者用户ID',
    reviewee_uid INT NOT NULL COMMENT '被评价者用户ID',
    rating INT NOT NULL CHECK (rating >= 1 AND rating <= 5) COMMENT '评分（1-5星）',
    comment TEXT COMMENT '评论内容',
    review_type ENUM('renter_to_owner', 'owner_to_renter') NOT NULL COMMENT '评价类型',
    is_anonymous BOOLEAN DEFAULT FALSE COMMENT '是否匿名评价',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '评价时间',
    
    INDEX idx_oid (oid),
    INDEX idx_reviewer_uid (reviewer_uid),
    INDEX idx_reviewee_uid (reviewee_uid),
    INDEX idx_rating (rating),
    INDEX idx_review_type (review_type),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (oid) REFERENCES orders(oid) ON DELETE CASCADE,
    FOREIGN KEY (reviewer_uid) REFERENCES users(uid) ON DELETE CASCADE,
    FOREIGN KEY (reviewee_uid) REFERENCES users(uid) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='评论与评分表';

-- ==========================================
-- 7. 消息表 (Message)
-- ==========================================
CREATE TABLE messages (
    mid INT PRIMARY KEY AUTO_INCREMENT COMMENT '消息ID',
    sender_uid INT NOT NULL COMMENT '发送者用户ID',
    receiver_uid INT NOT NULL COMMENT '接收者用户ID',
    related_oid INT COMMENT '关联订单ID',
    content TEXT NOT NULL COMMENT '消息内容',
    message_type ENUM('text', 'system', 'notification') DEFAULT 'text' COMMENT '消息类型',
    is_read BOOLEAN DEFAULT FALSE COMMENT '是否已读',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '发送时间',
    read_at TIMESTAMP NULL COMMENT '阅读时间',
    
    INDEX idx_sender_uid (sender_uid),
    INDEX idx_receiver_uid (receiver_uid),
    INDEX idx_related_oid (related_oid),
    INDEX idx_is_read (is_read),
    INDEX idx_created_at (created_at),
    INDEX idx_conversation (sender_uid, receiver_uid, created_at),
    FOREIGN KEY (sender_uid) REFERENCES users(uid) ON DELETE CASCADE,
    FOREIGN KEY (receiver_uid) REFERENCES users(uid) ON DELETE CASCADE,
    FOREIGN KEY (related_oid) REFERENCES orders(oid) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='消息表';

-- ==========================================
-- 8. 仲裁记录表 (Arbitration)
-- ==========================================
CREATE TABLE arbitrations (
    aid INT PRIMARY KEY AUTO_INCREMENT COMMENT '仲裁ID',
    oid INT NOT NULL UNIQUE COMMENT '订单ID',
    applicant_uid INT NOT NULL COMMENT '申请仲裁的用户ID',
    respondent_uid INT NOT NULL COMMENT '被申请仲裁的用户ID',
    admin_uid INT COMMENT '处理仲裁的管理员ID',
    dispute_reason TEXT NOT NULL COMMENT '争议原因',
    evidence_urls JSON COMMENT '证据图片链接数组',
    decision TEXT COMMENT '仲裁决定',
    penalty_amount DECIMAL(10,2) DEFAULT 0.00 COMMENT '罚款金额',
    status ENUM('pending', 'processing', 'resolved', 'closed') DEFAULT 'pending' COMMENT '仲裁状态',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '申请时间',
    processed_at TIMESTAMP NULL COMMENT '处理时间',
    resolved_at TIMESTAMP NULL COMMENT '解决时间',
    
    INDEX idx_oid (oid),
    INDEX idx_applicant_uid (applicant_uid),
    INDEX idx_respondent_uid (respondent_uid),
    INDEX idx_admin_uid (admin_uid),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (oid) REFERENCES orders(oid) ON DELETE CASCADE,
    FOREIGN KEY (applicant_uid) REFERENCES users(uid) ON DELETE CASCADE,
    FOREIGN KEY (respondent_uid) REFERENCES users(uid) ON DELETE CASCADE,
    FOREIGN KEY (admin_uid) REFERENCES users(uid) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='仲裁记录表';

-- ==========================================
-- 插入初始数据
-- ==========================================

-- 插入默认分类
INSERT INTO categories (cname, description) VALUES 
('数码产品', '手机、电脑、相机、平板等数码设备'),
('生活电器', '小家电、厨房用品等'),
('运动器材', '健身器材、球类、户外用品等'),
('学习用品', '书籍、文具、实验设备等'),
('交通工具', '自行车、电动车等'),
('其他', '其他类型物品');

-- 插入测试管理员账户
INSERT INTO users (username, email, password_hash, role, campus, real_name) VALUES 
('admin', 'admin@buaa.edu.cn', 'admin_hash_placeholder', 'admin', '学院路校区', '系统管理员');

-- ==========================================
-- 建表完成提示
-- ==========================================
SELECT 'SmartShare BUAA 数据库表创建完成！' as message;