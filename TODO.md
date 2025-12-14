# 账号注册/登陆
- [ ] 注册时，用户名和邮箱分别填写，但是登录时二者合一。导致占位符“请输入用户名或邮箱”总有一处不符合
- [ ] 用户协议
- [ ] 隐私政策
- [ ] 微信/qq登陆
- [ ] 帮助中心
- [ ] 联系我们
- [ ] 意见反馈
- [x] 账户设置-显示的手机号和邮箱不是后端的正确数据，而且修改这两个内容的时候可以修改后端数据，但前端会错误地显示修改失败，前端字段也没有更新
- [ ] 账户设置-修改密码失败
    ```
    Failed to load resource: the 3000/api/users/6/change-password/:1 server responded with a status of 404 (Not Found)
    request.js:41 API 请求错误:
    AxiosError
    (anonymous)	@	request.js:41
    index.vue:2028 修改密码失败:
    AxiosError
    changePassword	@	index.vue:2028
    ```
- [ ] 账户设置-隐私设置只是前端支持，实际上后端还不支持


# 业务功能

## 租用
- [x] 确认租用的弹窗中所有东西堆在一起，没有换行
- [x] 【立即修复】物品列表中物品的租赁次数显示有误，有被成功租赁过的物品显示0次租赁（购物车图标后面的数字） (已修复：更新数据库中所有物品的rent_count字段)
- [x] 确认租用后报错（只不过我的订单里正常出现了这条新订单，物品拥有者也成功看到了这条租赁申请）：
    ```
    Failed to load resource: the server responded with a status of 500 (Internal Server Error)
    request.js:45 API 请求错误:
    AxiosError
    (anonymous)	@	request.js:45
    index.vue:533 自动支付失败，订单已创建:
    AxiosError
    handleRent	@	index.vue:533
    lockdown-install.js:1 SES_UNCAUGHT_EXCEPTION: null
    (anonymous)	@	lockdown-install.js:1
    ```
- [x] 现在租赁申请成功后卡片依然直接显示已确认而非待确认，虽然显示“订单已支付成功！等待出租方确认。”但实际上并没有扣款也不是显示待确认，请理清发起和支付订单的逻辑，初始状态就是pending，然后自动扣款，如果成功则等待物主确认。
- [x] 添加押金冻结/退还的字段与接口，并在完成时结算（如果提前归还按照实际使用时长计算最终金额，完成退还）
- [x] 为支付订单和退还押金等生成交易流水，完善相关接口和前端显示
- [x] 我的租赁界面：已支付订单不再显示“立即支付”按钮，显示租金已支付与押金冻结的真实金额
- [x] 修改订单创建时自动扣款租金和押金
- [x] 修复信用分更新到前端显示
- [x] 修复评价创建400错误
- [x] 确保余额和信用分数据库更新
- [x] Profile页面余额和信用分及时刷新
- [x] 完成订单后刷新交易历史和信用记录
- [x] 信用分在完成订单时写入数据库
- [x] 租赁订单未扣除押金，押金应该随支付时冻结，应该显示在用户实际应扣款，但不应该增加到物主账户余额中，相当于是平台代管，等订单完成后再退还给租赁者，目前的实现不会扣除用户余额（个人中心有流水显示，但钱包为扣除）
- [x] http://localhost:3000/orders/具体id 页面打开后，图片不会显示
- [x] 在我的租赁界面（orders/my-rentals）页面，处理警告

## 订单管理
- [x] 个人中心-全部订单中能显示订单状态、订单号、订单创建时间和出租方等信息，但是其他的信息显示失败（e.g.租赁期限、租金、押金、总计等），可能是接口的名称没对齐？
- [x] 个人中心-订单管理中的各个订单的物品图片加载失败
- [x] 个人中心-租赁申请中每条其他用户租赁本用户的申请显示的信息不够全面
- [x] 个人中心-全部订单中订单状态有的枚举类是显示英文，如“in_progress”“confirmed”，有的正常显示中文，如“已取消”。统一为中文
- [x] 租赁期限的计算认为区间是一端开一端闭，如“租赁期限: 12月26日 至 12月27日 (1天)”，评估合适与否。如果不合适，改为两端都闭
- [x] 一方面，在个人中心的侧边栏“收到的申请”，用于处理他人租赁本用户的请求；另一方面，在webui/src/views/Layout/index.vue 文件中的菜单栏，按我刚刚规划的进行拆分，区分我作为物主开启的租赁订单（注意不是收到的申请，而是已经confirmed之后的订单）和我作为租赁者租赁别人的订单/未确认订单的请求这两种，在侧边栏加一个栏目（适当修改栏目名称）
- [x] webui/src/views/Orders/index.vue中我新增了"已确认"的分类，表示confirmed状态的订单。现在63行使用的是warning这个type，土黄色配色。改为配色是蓝色的type，如果没有则新增 (已修复：将type="warning"改为type="primary")
- [x] “我的出租”中的进行中的订单筛选有误，有进行中的订单但没显示出来
- [x] 个人中心-“我的物品”中的已租出的订单筛选有误，有被租借的物品但没显示出来
- [x] 个人中心页面（http://localhost:3000/profile?tab=overview）跳转到我的订单（http://localhost:3000/profile?tab=my-rentals）错误，应该直接路由到http://localhost:3000/orders/my-rentals。
- [x] 订单完成后进行评价返回500错误：
    ```
    订单状态: completed, 租客: 5, 物主: 2, 当前用户: 5
    订单 45 可以被用户 5 评价
    创建评论失败: 'int' object has no attribute 'get'
    Internal Server Error: /api/reviews/create/
    ```

## 物品管理
- [x] 下架、删除操作时检查是否有订单正在进行
- [x] webui/src/views/Profile/index.vue 中"查看"的按钮比"编辑""下架"水平方向更靠左，虽然宽度已经统一了 (已修复：统一使用action-btn类，添加margin: 0和对齐样式)
- [x] 清理webui/src/views/Profile/index.vue中不再使用的代码，比如pendingOrders等（因为我们已经把订单从个人中心中移除了）
- [x] 物品界面（/items/具体id）中，出租方信息的头像和实际不符，请修复这个问题

## 聊天
- [x] 对话列表中每条对话显示的不是最新一条消息