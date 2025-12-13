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


## 物品管理
- [x] 下架、删除操作时检查是否有订单正在进行
- [x] webui/src/views/Profile/index.vue 中"查看"的按钮比"编辑""下架"水平方向更靠左，虽然宽度已经统一了 (已修复：统一使用action-btn类，添加margin: 0和对齐样式)
- [x] 清理webui/src/views/Profile/index.vue中不再使用的代码，比如pendingOrders等（因为我们已经把订单从个人中心中移除了）


## 聊天
- [x] 对话列表中每条对话显示的不是最新一条消息