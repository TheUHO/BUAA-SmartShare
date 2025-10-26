# 数据库系统原理大作业题目设计

## 题目名称

**智享北航：基于高一致性事务的校园闲置资产共享租赁平台**

SmartShare BUAA: A High-Consistency Transaction Platform for Campus Idle Asset Leasing
---

## 技术路线与开发环境

报告要求,核心任务,关键产出
功能设计,详细需求分析、功能定义,系统功能结构图、功能子功能列表、数据流图 (DFD)、数据元素表。
概念设计,抽象模型构建,包含所有 8 个实体和 M:N 关系的完整 E-R 图。
逻辑设计,规范化、模式定义,定义所有 8 个关系模式，并证明所有模式满足 3NF。
物理设计,性能优化基础,"确定存取方法；定义所有关键索引（例如 Order 表上的 IID, StartTime, EndTime 复合索引，User 表的 CreditScore 索引）。"

**后端数据库管理系统：** 华为云 **GaussDB**

---

## 作业内容说明

### 1. 应用环境与背景精细描述

共享经济是伴随数字经济变革而发展出的一种创新商业形态，随着同学们学习生活和活动的多样化，校园内产生了大量的**低频使用、高价值**物品（如数码产品、家电、运动器材等）。这些物品通常价格昂贵，且学生使用周期短，导致资源闲置率高，为了更好地整合和再利用闲置资源，提高资源配置效率，我们提出了“智享北航：基于高一致性事务的校园闲置资产共享租赁平台”这一构想。本项目旨在构建一个校园内部的 C2C（Customer-to-Customer）共享租赁平台，通过精确管理**物品资产**和**租赁时间**，并引入**信用体系**和**仲裁机制**来保障交易安全。系统核心需解决的业务难题包括：

1.  **时间冲突与原子性控制：** 确保同一物品在任何时间段内只能被租借一次，这是共享系统的核心内容。
2.  **复杂状态流转与资金结算：** 订单流程涉及押金支付、租金支付、退款、罚款计算等多个环节。通过设计**订单状态机**和**合并后的资金记录**，确保每笔交易有迹可循。
3.  **异常处理机制：** 针对物品损坏、迟还等纠纷，设立独立的**仲裁实体**，确保公平公正地记录惩罚并更新用户信用分，形成业务闭环。

### 2. 核心实体 (8 个)

本项目管理和操作以下 **8 个核心实体**，完全符合题目要求：

| 序号 | 实体名称 (Entity) | 英文简称    | 关键属性（中文/英文）                                        | 关键属性说明                       |
| :--- | :---------------- | :---------- | :----------------------------------------------------------- | :--------------------------------- |
| 1    | **用户**          | User        | **UID** (用户ID), **Role** (角色), **Campus** (校区), **CreditScore** (信用积分) | 权限控制和信用系统基础。           |
| 2    | **物品**          | Item        | **IID** (物品ID), OwnerUID (所有者ID), **CID** (分类ID), **Campus** (校区), **ImageURLs** (图片链接) | 核心资产数据，支持多维搜索。       |
| 3    | **分类**          | Category    | **CID** (分类ID), CName (分类名称)                           | 物品的类型化管理。                 |
| 4    | **租赁订单**      | Order       | **OID** (订单ID), IID (物品ID), RenterUID (租客ID), **StartTime** (起始时间), **Status** (状态), **FinalTotalAmount** (最终结算金额) | **核心事务记录**，合并了交易流水。 |
| 5    | **信用变动记录**  | CreditLog   | **CLID** (记录ID), UID (用户ID), Type (变动类型), Amount (变动值), **RelatedOID** (关联订单ID) | 用户的奖惩历史日志。               |
| 6    | **评论与评分**    | Review      | **RID** (评论ID), OID (订单ID), Rating (评分), Comment (评论内容) | 交易双方的反馈机制。               |
| 7    | **消息**          | Message     | **MID** (消息ID), SenderUID (发送者ID), **RelatedOID** (关联订单ID), Content (内容) | 实现租客与物主间的**私信功能**。   |
| 8    | **仲裁记录**      | Arbitration | **AID** (仲裁ID), OID (订单ID), AdminUID (管理员ID), **Decision** (仲裁结论), **PenaltyAmount** (罚款金额) | 处理订单的 `DISPUTE` 异常状态。    |


实体之间的关系：
联系名称,参与实体,联系类型,关键业务逻辑体现
拥有 (Owns),User → Item,1:M,资产归属关系。
租赁 (Rents),Order → Item,M:1,时间冲突检测的基础。
驱动 (Drives),Order → Arbitration,1:1,异常订单进入仲裁流程。
记录 (Logs),User → CreditLog,1:M,触发器实现信用积分实时更新。
评价 (Comments),Review → Order,1:1,评价必须关联到唯一的已完成订单。
归属 (BelongsTo),Item → Category,M:1,实现分类搜索和管理。
通知/私信,Message → User,M:1,用户接收消息（私信），用于协商和通知。


## 数据库连接

**数据库类型：** 华为云 TaurusDB (MySQL 兼容)

**连接信息：**
- **数据库实例：** h_db23373434
- **服务器地址：** 124.70.86.207:3306
- **用户名：** u23373434
- **密码：** Aa293078
- **字符集：** utf8
- **排序规则：** utf8_general_ci

**架构配置：**
- 主库：Taurusdb-9cde_node02
- 备库：Taurusdb-9cde_node01（只读节点）


## Django 后端工作

SQL 实现类型,功能描述,核心实体,关键逻辑/语法
DDL (定义),创建所有 8 个基本表,所有 8 个实体,"CREATE TABLE，定义所有 PRIMARY KEY, FOREIGN KEY, NOT NULL 约束。"
触发器 (T1),信用积分自动更新,"CreditLog, User",CREATE TRIGGER ... AFTER INSERT ON CreditLog FOR EACH ROW ... UPDATE User SET CreditScore = ...
存储过程 (P1),租赁时间冲突检测与创建,"Order, Item",START TRANSACTION;，使用 SELECT ... FOR UPDATE 检查时间冲突，若无则 INSERT INTO Order ...，COMMIT/ROLLBACK;。
存储过程 (P2),仲裁结果处理与结算,"Arbitration, Order, CreditLog",处理 DISPUTE 状态，计算 PenaltyAmount，原子性地更新 Order 状态，并 INSERT INTO CreditLog。
DML (增删改查),所有基本操作,所有 8 个实体,"原生 SQL SELECT, INSERT, UPDATE, DELETE 语句，确保每位同学至少负责 3-4 个实体的 CRUD 接口。"
复杂查询,物品搜索、营收统计,"Item, Order, User","使用 JOIN, GROUP BY, WHERE CampusName = ... 实现多条件、多表连接的统计和查询。"