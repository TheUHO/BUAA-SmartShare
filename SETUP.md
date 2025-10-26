# SmartShare BUAA 项目使用指南

## 环境配置

### 1. 克隆项目
```bash
git clone https://github.com/fdJasK1/BUAA-SmartShare.git
cd BUAA-SmartShare
```

### 2. 创建Conda环境
```bash
# 创建Python 3.9环境
conda create -n buaa-smartshare python=3.9 -y

# 激活环境
conda activate buaa-smartshare

# 安装依赖
pip install -r requirements.txt
```

### 3. 数据库初始化
```bash
# 执行建表脚本
python init_database.py
```

## 项目架构

### 核心设计原则
- ✅ **使用Django框架**：路由、视图、模板等基础功能
- ❌ **不使用Django ORM**：所有数据库操作使用原生SQL
- ✅ **双数据库架构**：
  - Django内置功能使用SQLite
  - 业务数据存储在华为云TaurusDB

### 目录结构
```
BUAA-SmartShare/
├── smartshare_backend/          # Django项目配置
│   ├── settings.py             # 数据库配置
│   ├── db_manager.py           # 原生SQL管理器
│   └── urls.py                 # 主路由配置
├── sql/                        # SQL脚本
│   └── create_tables.sql       # 建表脚本
├── users/                      # 用户管理应用
├── items/                      # 物品管理应用
├── categories/                 # 分类管理应用
├── orders/                     # 订单管理应用
├── credits/                    # 信用管理应用
├── reviews/                    # 评价管理应用
├── user_messages/              # 消息管理应用
├── arbitrations/               # 仲裁管理应用
├── init_database.py            # 数据库初始化脚本
├── test_db_connection.py       # 数据库连接测试
└── requirements.txt            # 项目依赖
```

## 开发规范

### 1. 数据库操作
```python
from smartshare_backend.db_manager import get_db_manager

# 获取数据库管理器
db = get_db_manager()

# 连接数据库
db.connect()

# 执行查询
result = db.execute_query("SELECT * FROM users WHERE uid = %s", (user_id,))

# 执行更新
affected_rows = db.execute_update("INSERT INTO users (...) VALUES (...)", params)

# 执行事务
success = db.execute_transaction([
    ("INSERT INTO orders (...) VALUES (...)", params1),
    ("UPDATE users SET credit_score = %s WHERE uid = %s", params2)
])

# 关闭连接
db.disconnect()
```

### 2. 视图编写示例
```python
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from smartshare_backend.db_manager import get_db_manager
import json

@csrf_exempt
def get_user(request, user_id):
    if request.method == 'GET':
        db = get_db_manager()
        db.connect()
        
        result = db.execute_query(
            "SELECT uid, username, email, campus, credit_score FROM users WHERE uid = %s",
            (user_id,),
            fetch_all=False
        )
        
        db.disconnect()
        
        if result:
            user_data = {
                'uid': result[0],
                'username': result[1],
                'email': result[2],
                'campus': result[3],
                'credit_score': result[4]
            }
            return JsonResponse(user_data)
        else:
            return JsonResponse({'error': 'User not found'}, status=404)
```

## 协作开发

### 数据库配置
- 项目使用华为云TaurusDB
- 连接信息在`smartshare_backend/settings.py`中的`TAURUS_DB_CONFIG`
- 如需修改数据库连接，只需更新该配置

### 代码提交注意事项
1. 确保`init_database.py`使用相对路径（已修复）
2. 不要提交个人的数据库密码和敏感信息
3. 新增SQL脚本放在`sql/`目录下
4. 所有数据库操作必须使用原生SQL

### 分工建议
- **同学A**: users, items, categories, reviews, user_messages
- **同学B**: orders, credits, arbitrations + 核心存储过程和触发器

## 常用命令

```bash
# 激活环境
conda activate buaa-smartshare

# 测试数据库连接
python test_db_connection.py

# 初始化数据库
python init_database.py

# 启动Django开发服务器
python manage.py runserver

# 创建新的应用
python manage.py startapp app_name
```

## 课程要求实现清单

### DDL (数据定义)
- [x] 创建8个基本表
- [x] 定义主键、外键、约束
- [ ] 创建索引优化

### 存储过程
- [ ] P1: 租赁时间冲突检测与创建 (CheckAndCreateRentalOrder)
- [ ] P2: 仲裁结果处理与结算 (FinalizeArbitration)

### 触发器
- [ ] T1: 信用积分自动更新 (UpdateCreditScore)

### DML操作
- [ ] 所有8个实体的CRUD操作
- [ ] 复杂查询（多表连接、统计）

### 高级功能
- [ ] 事务处理
- [ ] 异常处理
- [ ] 性能优化

## 问题排查

### 常见问题
1. **Django导入错误**: 确保激活了正确的conda环境
2. **数据库连接失败**: 检查网络和数据库配置
3. **应用名称冲突**: 已将messages重命名为user_messages
4. **路径问题**: 使用相对路径，避免硬编码个人路径

### 联系方式
如有问题请及时沟通，确保项目进度。