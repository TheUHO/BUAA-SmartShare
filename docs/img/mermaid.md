1. 总体数据流图
```mermaid
graph TD
    %% 外部实体（External Entities）
    E1[普通用户] -->|注册/登录/物品操作<br>/订单/评价| P[智享北航平台<br>核心系统]
    E2[管理员] -->|管理/仲裁/审核| P


    %% 核心数据存储（Data Stores）
    D1[users<br>用户表]
    D2[items<br>物品表]
    D3[orders<br>订单表]
    D4[arbitrations<br>仲裁表]
    D5[categories<br>分类表]

    %% 反馈数据流
    P -->|反馈/通知/数据展示| E1
    P -->|数据统计| E2

    %% 系统与存储的交互
    P -->|写入/读取用户数据| D1
    P -->|写入/读取物品数据| D2
    P -->|写入/读取订单数据| D3
    P -->|写入/读取仲裁数据| D4
    P -->|写入/读取分类数据| D5



    %% 样式优化
    classDef external fill:#e6f7ff,stroke:#1890ff,stroke-width:2px;
    classDef process fill:#f0f9ff,stroke:#2f54eb,stroke-width:2px;
    classDef store fill:#fff2e8,stroke:#fa8c16,stroke-width:2px;
    class E1,E2 external;
    class P process;
    class D1,D2,D3,D4,D5 store;
```
2. 物品租赁数据流图
```mermaid
graph TD
    %% 外部实体
    E[用户]

    %% 处理过程（按业务流程顺序）
    P1[创建物品<br>]
    P2[搜索物品<br>]
    P3[创建订单<br>]
    P4[自动支付/押金、租金扣减]
    P5[物主确认订单]
    P6[提交评价]
    P7[申请仲裁（出现争议）]

    %% 数据存储
    D1[users 用户表]
    D2[items 物品表]
    D3[orders 订单表]
    D4[reviews 评价表]
    D5[arbitrations 仲裁表]

    %% 数据流闭环
    E -->|1.物品信息| P1
    P1 -->|2.写入物品数据| D2

    E -->|3.筛选条件| P2
    D2 -->|4.物品列表| P2
    P2 -->|5.展示结果| E

    E -->|6.订单参数（物品/时间）| P3
    D1 -->|7.验证用户身份| P3
    D2 -->|8.验证物品状态| P3
    P3 -->|9.生成待确认订单（pending）| D3

    %% 下单后自动发起支付，扣减平台币并标记为已支付但等待物主确认
    E -->|10.自动支付| P4
    D1 -->|11.扣减平台币| P4
    P4 -->|12.订单等待物主确认| D3

    %% 物主审核并确认订单后，订单状态变为 confirmed
    E -->|订单确认通知| P5
    P5 -->|13.物主确认订单（confirmed）| D3

    %% 订单完成后用户可提交评价
    D3 -->|14.订单完成通知| P6
    E -->|15.评价内容| P6
    P6 -->|16.写入评价数据| D4

    %% 若订单存在争议，用户/物主可在订单结束后发起仲裁申请
    D3 -->|17.订单出现争议| P7
    E -->|18.发起仲裁（原因+证据）| P7
    P7 -->|19.写入仲裁申请（pending）| D5

    %% 样式优化
    classDef external fill:#e6f7ff,stroke:#1890ff,stroke-width:2px;
    classDef process fill:#f0f9ff,stroke:#2f54eb,stroke-width:2px;
    classDef store fill:#fff2e8,stroke:#fa8c16,stroke-width:2px;
    class E external;
    class P1,P2,P3,P4,P5,P6,P7 process;
    class D1,D2,D3,D4,D5 store;
```
3. 纠纷仲裁数据流图
```mermaid
graph TD
    %% 外部实体
    E1["用户"]
    E2["管理员"]

    %% 处理过程
    P1[申请仲裁<br>（提交争议原因+证据）]
    P2[订单状态更新<br>（completed→dispute）]
    P3[处理仲裁<br>（审核证据+判定责任）]
    P4[设置信用分奖惩]
    P5[更新订单结算<br>（添加罚款金额）]
    P6[更新信用记录]

    %% 数据存储
    D1[orders<br>订单表]
    D2[arbitrations<br>仲裁表]
    D3[credit_logs<br>信用变动表]
    D4[users<br>用户表]

    %% 数据流
    E1 -->|1.争议原因+证据| P1
    P1 -->|2.写入仲裁申请（pending状态）| D2
    P1 -->|3.发送申请通知给对方| E1
    P1 -->|4.触发状态更新| P2
    P2 -->|5.更新订单状态（completed→dispute）| D1

    D2 -->|6.待处理仲裁列表| E2
    E2 -->|7.仲裁决定+罚款金额| P3
    P3 -->|8.设置双方信用分变化| P4

    P4 -->|9.信用分变化数据| P6
    P6 -->|10.写入信用变动记录| D3
    D3 -->|11.更新用户credit_score| D4

    P3 -->|12.罚款数据| P5
    P5 -->|13.更新订单final_total_amount/penalty_amount| D1

    P3 -->|14.更新仲裁状态（pending→resolved）| D2

    %% 反馈数据流
    P3 -->|15.发送结果通知给双方| E1
    P5 -->|16.订单结算结果| E1

    %% 样式优化
    classDef external fill:#e6f7ff,stroke:#1890ff,stroke-width:2px;
    classDef process fill:#f0f9ff,stroke:#2f54eb,stroke-width:2px;
    classDef store fill:#fff2e8,stroke:#fa8c16,stroke-width:2px;
    class E1,E2 external;
    class P1,P2,P3,P4,P5,P6 process;
    class D1,D2,D3,D4 store;
```
4. 用户管理数据流图
```mermaid
graph TD
    %% 外部实体
    E1[用户]
    E2[管理员]

    %% 处理过程（分用户操作+管理员操作）
    P1[用户注册<br>（填写用户名/邮箱/密码）]
    P2[用户登录<br>（验证账号密码）]
    P3[修改个人信息<br>（手机号/头像/密码等）]
    P4[管理员查询用户<br>（查看所有用户数据）]
    P5[管理员封禁/解封<br>（修改用户激活状态）]

    %% 数据存储
    D[users<br>用户表]

    %% 用户操作数据流
    E1 -->|1.注册信息| P1
    P1 -->|2.写入用户数据（is_active=true）| D

    E1 -->|3.账号密码| P2
    D -->|4.验证密码哈希| P2
    P2 -->|5.登录结果（成功/失败）| E1

    E1 -->|6.新个人信息| P3
    P3 -->|7.更新用户数据| D
    P3 -->|8.修改结果通知| E1

    %% 管理员操作数据流
    E2 -->|9.查询指令| P4
    D -->|10.用户列表| P4
    P4 -->|11.展示用户数据| E2

    E2 -->|12.操作指令（封禁/解封）| P5
    P5 -->|13.更新is_active状态| D
    P5 -->|14.操作结果通知| E2

    %% 样式优化
    classDef external fill:#e6f7ff,stroke:#1890ff,stroke-width:2px;
    classDef process fill:#f0f9ff,stroke:#2f54eb,stroke-width:2px;
    classDef store fill:#fff2e8,stroke:#fa8c16,stroke-width:2px;
    class E1,E2 external;
    class P1,P2,P3,P4,P5 process;
    class D store;
```