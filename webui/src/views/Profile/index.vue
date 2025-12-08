<template>
  <div class="profile-page">
    <div class="profile-container">
      <!-- 侧边导航 -->
      <div class="profile-sidebar">
        <div class="user-card">
          <el-avatar :size="80" :src="userInfo.avatar_url">
            {{ userInfo.username?.charAt(0).toUpperCase() }}
          </el-avatar>
          <h3>{{ userInfo.username }}</h3>
          <p class="user-role">{{ getRoleText(userInfo.role) }}</p>
          <div class="user-stats">
            <div class="stat-item">
              <span class="stat-value">
                <el-icon style="color: #f39c12; margin-right: 4px;"><Star /></el-icon>
                {{ userInfo.credit_score || 100 }}
              </span>
              <span class="stat-label">信用分</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ userInfo.coin || 0 }}</span>
              <span class="stat-label">智享币</span>
            </div>
          </div>
        </div>

        <el-menu
          :default-active="activeTab"
          class="profile-menu"
          @select="handleMenuSelect"
        >
          <el-menu-item index="overview">
            <el-icon><User /></el-icon>
            <span>个人信息</span>
          </el-menu-item>
          <el-menu-item index="items">
            <el-icon><ShoppingBag /></el-icon>
            <span>我的物品</span>
          </el-menu-item>
          <el-menu-item index="orders">
            <el-icon><Document /></el-icon>
            <span>订单管理</span>
          </el-menu-item>
          <el-menu-item index="favorites">
            <el-icon><Star /></el-icon>
            <span>我的收藏</span>
          </el-menu-item>
          <el-menu-item index="messages">
            <el-icon><ChatDotRound /></el-icon>
            <span>最近消息</span>
          </el-menu-item>
          <el-menu-item index="wallet">
            <el-icon><Wallet /></el-icon>
            <span>我的钱包</span>
          </el-menu-item>
          <el-menu-item index="settings">
            <el-icon><Setting /></el-icon>
            <span>账户设置</span>
          </el-menu-item>
        </el-menu>
      </div>

      <!-- 主内容区域 -->
      <div class="profile-content">
        <!-- 个人信息 -->
        <div v-if="activeTab === 'overview'" class="content-section">
          <h2 class="section-title">个人信息</h2>

          <div class="overview-content">
            <!-- 用户统计卡片 -->
            <div class="stats-cards">
              <el-row :gutter="20">
                <el-col :span="6">
                  <div class="stat-card" @click="openCard('items')" style="cursor: pointer;">
                    <div class="stat-icon" style="background: #ecf5ff; color: #409eff;">
                      <el-icon :size="24"><Goods /></el-icon>
                    </div>
                    <div class="stat-info">
                      <div class="stat-number">{{ userStats.itemCount }}</div>
                      <div class="stat-text">发布物品</div>
                    </div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="stat-card" @click="openCard('orders')" style="cursor: pointer;">
                    <div class="stat-icon" style="background: #f0f9ff; color: #67c23a;">
                      <el-icon :size="24"><Document /></el-icon>
                    </div>
                    <div class="stat-info">
                      <div class="stat-number">{{ userStats.ordersCount }}</div>
                      <div class="stat-text">租赁订单</div>
                    </div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="stat-card" @click="openCard('favorites')" style="cursor: pointer;">
                    <div class="stat-icon" style="background: #fef0f0; color: #f56c6c;">
                      <el-icon :size="24"><Star /></el-icon>
                    </div>
                    <div class="stat-info">
                      <div class="stat-number">{{ userStats.favoritesCount }}</div>
                      <div class="stat-text">收藏物品</div>
                    </div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="stat-card" @click="openCard('messages')" style="cursor: pointer;">
                    <div class="stat-icon" style="background: #fdf6ec; color: #e6a23c;">
                      <el-icon :size="24"><ChatDotRound /></el-icon>
                    </div>
                    <div class="stat-info">
                      <div class="stat-number">{{ userStats.messagesCount }}</div>
                      <div class="stat-text">未读消息</div>
                    </div>
                  </div>
                </el-col>
              </el-row>
            </div>

            <!-- 基本信息 -->
            <el-card class="info-card" header="基本信息">
              <!-- 头像上传区域 -->
              <div class="avatar-section" style="background: #f8f9fa; border: 1px solid #e4e7ed; padding: 20px; margin-bottom: 20px; border-radius: 8px;">
                <h4 style="margin: 0 0 16px 0; color: #303133; font-size: 16px;">个人头像</h4>
                <div class="avatar-upload-container" style="display: flex; align-items: center; gap: 20px;">
                  <div style="position: relative;">
                    <el-avatar
                      :size="100"
                      :src="avatarPreview || userInfo.avatar_url"
                      class="avatar-preview"
                      style="border: 2px solid #e4e7ed;"
                    >
                      {{ userInfo.username?.charAt(0).toUpperCase() }}
                    </el-avatar>
                    <!-- 预览标识 -->
                    <div v-if="avatarPreview" style="position: absolute; top: -5px; right: -5px; background: #409eff; color: white; border-radius: 50%; padding: 2px 6px; font-size: 12px;">
                      预览
                    </div>
                  </div>
                  <div class="upload-controls" style="flex: 1;">
                    <el-upload
                      ref="avatarUploader"
                      action=""
                      :auto-upload="false"
                      :show-file-list="false"
                      :on-change="handleAvatarChange"
                      accept="image/*"
                    >
                      <el-button type="primary" size="default">
                        <el-icon><Upload /></el-icon>
                        选择新头像
                      </el-button>
                    </el-upload>
                    <div v-if="avatarFile" style="display: flex; gap: 10px; margin-top: 10px;">
                      <el-button
                        type="success"
                        size="default"
                        :loading="uploading"
                        @click="uploadAvatar"
                      >
                        <el-icon v-if="!uploading"><Upload /></el-icon>
                        {{ uploading ? '上传中...' : '确认上传' }}
                      </el-button>
                      <el-button
                        type="info"
                        size="default"
                        @click="cancelAvatarUpload"
                        :disabled="uploading"
                      >
                        取消
                      </el-button>
                    </div>
                    <p style="margin: 12px 0 0 0; font-size: 12px; color: #909399;">
                      支持 JPG、PNG 格式，文件大小不超过 2MB
                    </p>
                  </div>
                </div>
              </div>

              <el-descriptions :column="2" border>
                <el-descriptions-item label="用户名">
                  {{ userInfo.username }}
                </el-descriptions-item>
                <el-descriptions-item label="邮箱">
                  {{ userInfo.email }}
                </el-descriptions-item>
                <el-descriptions-item label="用户角色">
                  <el-tag :type="getRoleType(userInfo.role)">
                    {{ getRoleText(userInfo.role) }}
                  </el-tag>
                </el-descriptions-item>
                <el-descriptions-item label="注册时间">
                  {{ formatRegistrationDate(userInfo.created_at) }}
                </el-descriptions-item>
                <el-descriptions-item label="信用分">
                  <el-rate
                    :value="Math.round((userInfo.credit_score || 100) / 20)"
                    disabled
                    show-score
                    :score-template="(userInfo.credit_score || 100) + ' 分'"
                  />
                </el-descriptions-item>
                <el-descriptions-item label="智享币">
                  <span class="coin-value">
                    <el-icon><Wallet /></el-icon>
                    {{ userInfo.coin || 0 }} 币
                  </span>
                </el-descriptions-item>
              </el-descriptions>
            </el-card>

            <!-- 最近活动 -->
            <el-card class="info-card" header="最近活动">
              <el-timeline>
                <el-timeline-item
                  v-for="activity in recentActivities"
                  :key="activity.id"
                  :timestamp="activity.time"
                  :type="activity.type"
                >
                  {{ activity.content }}
                </el-timeline-item>
              </el-timeline>
              <el-empty v-if="recentActivities.length === 0" description="暂无最近活动" :image-size="100" />
            </el-card>
          </div>
        </div>

        <!-- 我的物品 -->
        <div v-show="activeTab === 'items'" class="content-section">
          <div class="section-header-with-action">
            <h2 class="section-title">我的物品</h2>
            <el-button type="primary" :icon="Plus" @click="goToPublish">
              发布新物品
            </el-button>
          </div>

          <!-- 物品状态标签 -->
          <el-tabs v-model="itemsTab" class="items-tabs">
            <el-tab-pane label="全部" name="all">
              <span slot="label">
                全部 <el-badge :value="myItems.length" class="tab-badge" />
              </span>
            </el-tab-pane>
            <el-tab-pane label="可租赁" name="available">
              <span slot="label">
                可租赁 <el-badge :value="availableItems.length" type="success" class="tab-badge" />
              </span>
            </el-tab-pane>
            <el-tab-pane label="已租出" name="rented">
              <span slot="label">
                已租出 <el-badge :value="rentedItems.length" type="warning" class="tab-badge" />
              </span>
            </el-tab-pane>
            <el-tab-pane label="已下架" name="under_maintenance">
              <span slot="label">
                已下架 <el-badge :value="underMaintenanceItems.length" type="info" class="tab-badge" />
              </span>
            </el-tab-pane>
          </el-tabs>

          <!-- 物品列表 -->
          <div v-loading="loadingItems" class="my-items-list">
            <div v-for="item in filteredMyItems" :key="item.iid" class="my-item-card">
              <div class="item-image">
                <img :src="item.image_urls?.[0] || '/placeholder.jpg'" :alt="item.title" />
                <el-tag class="status-tag" :type="getStatusType(item.status)">
                  {{ getStatusText(item.status) }}
                </el-tag>
              </div>

              <div class="item-details">
                <h4>{{ item.title }}</h4>
                <p class="item-description">{{ item.description }}</p>

                <div class="item-meta">
                  <span class="price">¥{{ item.daily_rent }}/天</span>
                  <span class="views">
                    <el-icon><View /></el-icon>
                    {{ item.view_count || 0 }} 浏览
                  </span>
                  <span class="rents">
                    <el-icon><ShoppingCart /></el-icon>
                    {{ item.rent_count || 0 }} 次租赁
                  </span>
                </div>
              </div>

              <div class="item-actions">
                <el-button size="small" @click="viewItem(item.iid)">查看</el-button>
                <el-button size="small" @click="editItem(item.iid)">编辑</el-button>
                <el-button
                  size="small"
                  :type="item.status === 'available' ? 'warning' : 'success'"
                  @click="toggleItemStatus(item)"
                >
                  {{ item.status === 'available' ? '下架' : '上架' }}
                </el-button>
                <el-button
                  size="small"
                  type="danger"
                  @click="deleteItem(item)"
                >
                  删除
                </el-button>
              </div>
            </div>

            <el-empty
              v-if="filteredMyItems.length === 0"
              description="暂无物品"
              :image-size="120"
            >
              <el-button type="primary" @click="goToPublish">发布第一个物品</el-button>
            </el-empty>
          </div>
        </div>

        <!-- 订单管理 -->
        <div v-show="activeTab === 'orders'" class="content-section">
          <h2 class="section-title">订单管理</h2>

          <!-- 物主专属：租赁申请面板 -->
          <div v-if="userStore.isLoggedIn" style="margin-bottom:16px;">
            <el-card shadow="hover">
              <template #header>
                <div style="display:flex; justify-content:space-between; align-items:center;">
                  <div>
                    <strong>租赁申请</strong>
                    <span style="color:#909399; margin-left:8px;">(物主可批量处理)</span>
                  </div>
                  <div>
                    <el-button size="small" type="primary" @click="bulkConfirmSelected" :disabled="selectedPendingIds.length===0">批量确认</el-button>
                    <el-button size="small" type="danger" @click="bulkRejectSelected" :disabled="selectedPendingIds.length===0" style="margin-left:8px;">批量拒绝</el-button>
                  </div>
                </div>
              </template>

              <div v-if="ownerPendingRequests.length===0" style="padding:20px; text-align:center; color:#909399; font-size:14px;">暂无租赁申请</div>
              <div v-else>
                <el-checkbox-group v-model="selectedPendingIds" style="display:block; padding:12px 0;">
                  <div v-for="order in ownerPendingRequests" :key="order.oid" style="display:flex; align-items:flex-start; gap:16px; padding:16px; border:1px solid #ebeef5; background:#fafafa; margin-bottom:16px; border-radius:8px;">
                    <el-checkbox :label="order.oid" style="margin-top:6px;"></el-checkbox>
                    <img :src="getOrderItemImage(order)" :alt="order.item_title" style="width:90px; height:90px; object-fit:cover; border-radius:6px; flex-shrink:0;" />
                    <div style="flex:1; min-width:0; display:flex; flex-direction:column; gap:15px;">
                      <div style="font-weight:600; color:#303133; font-size:16px; line-height:1.0;">{{ order.item_title || order.item_name || '物品' }}</div>
                      <div style="color:#909399; font-size:14px; line-height:0.5;">订单号: #{{ order.oid }}</div>
                      <div style="color:#606266; font-size:14px; line-height:0.5;">申请人: {{ order.renter_name || order.renter_uid }}</div>
                      <div style="color:#909399; font-size:14px; line-height:0.5;">租赁时间: {{ formatDate(order.start_time) }} 至 {{ formatDate(order.end_time) }} ({{ calculateRentalDays(order.start_time, order.end_time) }}天)</div>
                      <div style="color:#E6A23C; font-size:14px; font-weight:600; padding-top:8px; margin-top:4px; border-top:1px dashed #e4e7ed; line-height:0.6;">
                        租金: ¥{{ order.total_rent }} · 押金: ¥{{ order.deposit }} · 总计: ¥{{ parseFloat(order.total_rent || 0) + parseFloat(order.deposit || 0) }}
                      </div>
                    </div>
                    <div style="display:flex; flex-direction:column; gap:10px; flex-shrink:0;">
                      <el-button size="small" type="primary" @click="confirmOrder(order)">确认</el-button>
                      <el-button size="small" type="danger" @click="cancelOrder(order)">拒绝</el-button>
                    </div>
                  </div>
                </el-checkbox-group>
              </div>
            </el-card>
          </div>

          <!-- 订单状态标签 -->
          <el-tabs v-model="ordersTab" class="orders-tabs">
            <el-tab-pane label="全部订单" name="all">
              <span slot="label">
                全部 <el-badge :value="myOrders.length" class="tab-badge" />
              </span>
            </el-tab-pane>
            <el-tab-pane label="待支付" name="pending">
              <span slot="label">
                待支付 <el-badge :value="pendingOrders.length" type="danger" class="tab-badge" />
              </span>
            </el-tab-pane>
            <el-tab-pane label="进行中" name="active">
              <span slot="label">
                进行中 <el-badge :value="activeOrders.length" type="warning" class="tab-badge" />
              </span>
            </el-tab-pane>
            <el-tab-pane label="已完成" name="completed">
              <span slot="label">
                已完成 <el-badge :value="completedOrders.length" type="success" class="tab-badge" />
              </span>
            </el-tab-pane>
            <el-tab-pane label="已取消" name="cancelled">
              <span slot="label">
                已取消 <el-badge :value="cancelledOrders.length" type="info" class="tab-badge" />
              </span>
            </el-tab-pane>
          </el-tabs>

          <!-- 订单列表 -->
          <div v-loading="loadingOrders" class="orders-list">
            <div v-for="order in filteredOrders" :key="order.oid" class="order-card">
              <div class="order-header">
                <span class="order-no">订单号: {{ order.oid }}</span>
                <el-tag :type="getOrderStatusType(order.status)">
                  {{ getOrderStatusText(order.status) }}
                </el-tag>
              </div>

              <div class="order-content">
                <div class="order-item-info">
                  <img :src="getOrderItemImage(order)" :alt="order.item_title || order.item_name" />
                  <div class="item-info">
                    <h4>{{ order.item_title || order.item_name }}</h4>
                    <p class="owner">出租方: {{ order.owner_name }}</p>
                    <p class="rental-period">
                      租赁期限: {{ formatDate(order.start_time) }} 至 {{ formatDate(order.end_time) }}
                      <span class="days">({{ calculateRentalDays(order.start_time, order.end_time) }}天)</span>
                    </p>
                  </div>
                </div>

                <div class="order-pricing">
                  <div class="price-item">
                    <span>租金</span>
                    <span class="amount">¥{{ order.total_rent }}</span>
                  </div>
                  <div class="price-item">
                    <span>押金</span>
                    <span class="amount">¥{{ order.deposit }}</span>
                  </div>
                  <div class="price-item total">
                    <span>总计</span>
                    <span class="amount">¥{{ parseFloat(order.total_rent || 0) + parseFloat(order.deposit || 0) }}</span>
                  </div>
                </div>

                <div class="order-actions">
                  <el-button size="small" @click="viewOrderDetail(order)">查看详情</el-button>
                  <!-- 如果当前用户是物主，显示确认/拒绝申请 -->
                  <el-button
                    v-if="order.status === 'pending' && userStore.userInfo?.uid === order.owner_uid"
                    size="small"
                    type="primary"
                    @click="confirmOrder(order)"
                  >
                    确认订单
                  </el-button>
                  <el-button
                    v-if="order.status === 'pending' && userStore.userInfo?.uid === order.owner_uid"
                    size="small"
                    type="danger"
                    @click="cancelOrder(order)"
                  >
                    拒绝申请
                  </el-button>
                  <!-- 否则，作为租客看到支付/取消 -->
                  <el-button
                    v-if="order.status === 'pending' && userStore.userInfo?.uid === order.renter_uid"
                    size="small"
                    type="primary"
                    @click="payOrder(order)"
                  >
                    立即支付
                  </el-button>
                  <el-button
                    v-if="order.status === 'pending' && userStore.userInfo?.uid === order.renter_uid"
                    size="small"
                    type="danger"
                    @click="cancelOrder(order)"
                  >
                    取消订单
                  </el-button>
                  <el-button
                    v-if="order.status === 'active'"
                    size="small"
                    type="success"
                    @click="completeOrder(order)"
                  >
                    确认归还
                  </el-button>
                  <el-button
                    v-if="order.status === 'completed' && !order.reviewed"
                    size="small"
                    @click="reviewOrder(order)"
                  >
                    评价
                  </el-button>
                  <el-button
                    v-if="order.status === 'active'"
                    size="small"
                    @click="contactOwner(order)"
                  >
                    联系出租方
                  </el-button>
                </div>
              </div>

              <div class="order-footer">
                <span class="create-time">创建时间: {{ formatDateTime(order.created_at) }}</span>
              </div>
            </div>

            <el-empty
              v-if="filteredOrders.length === 0"
              description="暂无订单"
              :image-size="120"
            >
              <el-button type="primary" @click="goToItems">去租赁物品</el-button>
            </el-empty>
          </div>
        </div>

        <!-- 我的收藏 -->
        <div v-if="activeTab === 'favorites'" class="content-section">
          <h2 class="section-title">我的收藏</h2>

          <div class="favorites-content">
            <div v-if="favorites.length === 0" style="text-align: center; padding: 40px;">
              <el-empty description="还没有收藏任何物品" />
            </div>

            <el-row :gutter="20" v-else>
              <el-col :span="6" v-for="item in favorites" :key="item.id" class="item-col">
                <el-card shadow="hover" class="item-card" @click="goToDetail(item.id)">
                  <template #header>
                    <div class="item-image">
                      <img v-if="item.image_url" :src="item.image_url" :alt="item.name" />
                      <div v-else class="placeholder-image">暂无图片</div>
                      <div class="favorite-badge">
                        <el-icon style="color: #f56c6c;"><Star /></el-icon>
                      </div>
                    </div>
                  </template>
                  <h4 class="item-name">{{ item.name }}</h4>
                  <div class="item-price">¥{{ item.daily_rent }}/天</div>
                  <div class="item-actions">
                    <el-button size="small" @click.stop="removeFavorite(item.id)">取消收藏</el-button>
                    <el-button type="primary" size="small" @click.stop="goToDetail(item.id)">查看详情</el-button>
                  </div>
                </el-card>
              </el-col>
            </el-row>
          </div>
        </div>

        <!-- 消息中心 -->
        <div v-if="activeTab === 'messages'" class="content-section">
          <h2 class="section-title">最近消息</h2>

          <div class="messages-content">
            <div class="messages-header" style="display:flex; justify-content:space-between; align-items:center; gap:12px;">
              <div style="display:flex; gap:12px; align-items:center;">
                <div class="messages-count">
                  <span>未读消息：<strong>{{ unreadMessageCount }}</strong></span>
                </div>
                <el-button type="success" size="small" @click="markAllReadNow">全部标为已读</el-button>
              </div>
              <el-button type="primary" size="small" @click="goToMessages">进入消息中心</el-button>
            </div>

            <div v-if="recentMessages.length === 0" style="text-align: center; padding: 40px;">
              <el-empty description="暂无消息" />
            </div>

            <div class="message-list" v-else>
              <div v-for="msg in receivedMessages" :key="msg.mid" class="message-item">
                <div class="message-content-wrapper">
                  <el-avatar :size="40" :src="msg.sender_avatar" />
                  <div class="message-details">
                    <div class="message-sender">{{ msg.other_username || msg.sender_name || '用户' }}</div>
                    <div class="message-text" v-html="renderMarkdown(msg.content)"></div>
                    <div class="message-time">{{ formatTime(msg.created_at) }}</div>
                  </div>
                  <div v-if="!msg.is_read" class="unread-badge">未读</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 我的钱包 -->
        <div v-if="activeTab === 'wallet'" class="content-section">
          <h2 class="section-title">我的钱包</h2>

          <div class="wallet-content">
            <!-- 余额展示 -->
            <el-row :gutter="20" style="margin-bottom: 20px;">
              <el-col :span="12">
                <el-card shadow="hover">
                  <div class="wallet-balance-card">
                    <div class="balance-label">当前智享币余额</div>
                    <div class="balance-amount">¥ {{ userInfo.coin || 0 }}</div>
                    <div class="balance-actions">
                      <el-button type="primary" size="small">充值</el-button>
                      <el-button size="small">提现</el-button>
                    </div>
                  </div>
                </el-card>
              </el-col>
              <el-col :span="12">
                <el-card shadow="hover">
                  <div class="wallet-stat-card">
                    <div class="stat-item">
                      <span class="stat-label">本月收入</span>
                      <span class="stat-value">¥ {{ monthlyIncome }}</span>
                    </div>
                    <div class="stat-item">
                      <span class="stat-label">本月支出</span>
                      <span class="stat-value">¥ {{ monthlyExpense }}</span>
                    </div>
                  </div>
                </el-card>
              </el-col>
            </el-row>

            <!-- 交易历史 -->
            <el-card>
              <template #header>
                <div class="card-header">
                  <span>交易历史</span>
                  <el-select v-model="walletFilter" size="small" style="width: 120px;">
                    <el-option label="全部交易" value="all" />
                    <el-option label="收入" value="income" />
                    <el-option label="支出" value="expense" />
                  </el-select>
                </div>
              </template>

              <div v-if="filteredTransactions.length === 0" style="text-align: center; padding: 20px;">
                <el-empty description="暂无交易记录" />
              </div>

              <el-table :data="paginatedTransactions" v-else>
                <el-table-column prop="description" label="交易描述" width="200" />
                <el-table-column prop="type" label="类型" width="80">
                  <template #default="{ row }">
                    <el-tag :type="row.type === 'income' ? 'success' : 'danger'">
                      {{ row.type === 'income' ? '收入' : '支出' }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="amount" label="金额" width="100">
                  <template #default="{ row }">
                    <span :style="{ color: row.type === 'income' ? '#67c23a' : '#f56c6c' }">
                      {{ row.type === 'income' ? '+' : '-' }}¥{{ row.amount }}
                    </span>
                  </template>
                </el-table-column>
                <el-table-column prop="created_at" label="时间" width="150">
                  <template #default="{ row }">
                    {{ formatDate(row.created_at) }}
                  </template>
                </el-table-column>
              </el-table>

              <div style="margin-top:12px; display:flex; justify-content:space-between; align-items:center;">
                <div style="color:#909399; font-size:13px;">共 {{ totalTransactions }} 条</div>
                <el-pagination
                  background
                  :current-page.sync="txPage"
                  :page-size="txPageSize"
                  :total="totalTransactions"
                  layout="prev, pager, next, jumper"
                />
              </div>
            </el-card>

            <!-- 信用记录 -->
            <el-card style="margin-top:16px;">
              <template #header>
                <div class="card-header">
                  <span>信用记录</span>
                </div>
              </template>

              <div v-if="creditLogs.length === 0" style="text-align: center; padding: 20px;">
                <el-empty description="暂无信用记录" />
              </div>

              <el-table :data="creditLogs.slice((creditPage-1)*creditPageSize, (creditPage-1)*creditPageSize + creditPageSize)" v-else>
                <el-table-column prop="type" label="类型" width="120">
                  <template #default="{ row }">
                    <el-tag :type="row.type === 'reward' ? 'success' : (row.type === 'penalty' ? 'danger' : 'info')">
                      {{ row.type }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="amount" label="变动值" width="120">
                  <template #default="{ row }">
                    <span :style="{ color: row.type === 'reward' ? '#67c23a' : '#f56c6c' }">{{ row.amount }}</span>
                  </template>
                </el-table-column>
                <el-table-column prop="reason" label="原因" />
                <el-table-column prop="created_at" label="时间" width="160">
                  <template #default="{ row }">
                    {{ formatDate(row.created_at) }}
                  </template>
                </el-table-column>
              </el-table>

              <div style="margin-top:12px; display:flex; justify-content:space-between; align-items:center;">
                <div style="color:#909399; font-size:13px;">共 {{ creditTotal }} 条</div>
                <el-pagination
                  background
                  :current-page="creditPage"
                  @update:current-page="creditPage = $event"
                  :page-size="creditPageSize"
                  :total="creditTotal"
                  layout="prev, pager, next, jumper"
                />
              </div>
            </el-card>
          </div>
        </div>

        <!-- 账户设置 -->
        <div v-if="activeTab === 'settings'" class="content-section">
          <h2 class="section-title">账户设置</h2>

          <div class="settings-content">
            <el-row :gutter="20">
              <el-col :span="24">
                <el-card shadow="hover">
                  <template #header>
                    <div class="card-header">安全设置</div>
                  </template>

                  <el-form>
                    <el-form-item label="邮箱">
                      <div class="setting-item">
                        <span>{{ userInfo.email || '未设置' }}</span>
                        <el-button link type="primary" @click="editEmail">编辑</el-button>
                      </div>
                    </el-form-item>

                    <el-form-item label="手机号">
                      <div class="setting-item">
                        <span>{{ userInfo.phone || '未设置' }}</span>
                        <el-button link type="primary" @click="editPhone">编辑</el-button>
                      </div>
                    </el-form-item>

                    <el-form-item label="密码">
                      <div class="setting-item">
                        <span>••••••••</span>
                        <el-button link type="primary" @click="changePassword">修改密码</el-button>
                      </div>
                    </el-form-item>
                  </el-form>
                </el-card>
              </el-col>

              <el-col :span="24">
                <el-card shadow="hover">
                  <template #header>
                    <div class="card-header">隐私设置</div>
                  </template>

                  <el-form>
                    <el-form-item label="允许他人查看我的物品">
                      <el-switch v-model="privacySettings.allowViewItems" />
                    </el-form-item>

                    <el-form-item label="允许他人发消息给我">
                      <el-switch v-model="privacySettings.allowMessage" />
                    </el-form-item>

                    <el-form-item label="显示我的评价">
                      <el-switch v-model="privacySettings.showRating" />
                    </el-form-item>

                    <el-form-item>
                      <el-button type="primary" @click="savePrivacySettings">保存设置</el-button>
                    </el-form-item>
                  </el-form>
                </el-card>
              </el-col>

              <el-col :span="24">
                <el-card shadow="hover">
                  <template #header>
                    <div class="card-header">账户操作</div>
                  </template>

                  <el-button type="danger" @click="logout">退出登录</el-button>
                </el-card>
              </el-col>
            </el-row>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  User,
  ShoppingBag,
  Document,
  Star,
  ChatDotRound,
  Wallet,
  Setting,
  Plus,
  View,
  ShoppingCart,
  TrendCharts,
  Upload,
  Goods
} from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import { uploadApi, userApi, itemApi, orderApi, reviewApi, messageApi } from '@/api'
import { renderMarkdown } from '@/utils/markdown'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

// 响应式数据
const activeTab = ref('overview')

// 头像上传相关
const avatarFile = ref(null)
const avatarPreview = ref(null) // 预览URL
const uploading = ref(false)
const avatarUploader = ref(null)

// 我的物品相关
const itemsTab = ref('all')
const loadingItems = ref(false)
const myItems = ref([])

// 加载我的物品数据
const loadMyItems = async () => {
  try {
    if (!userStore.userInfo?.uid) return

    loadingItems.value = true
    const response = await itemApi.getItemsByUser(userStore.userInfo.uid)
    myItems.value = response.data || []
  } catch (error) {
    console.error('加载我的物品失败:', error)
    ElMessage.error('加载物品数据失败')
    myItems.value = []
  } finally {
    loadingItems.value = false
  }
}

// 我的订单相关
const ordersTab = ref('all')
const loadingOrders = ref(false)
const myOrders = ref([])

// 加载我的订单数据
const loadMyOrders = async () => {
  try {
    if (!userStore.userInfo?.uid) return

    loadingOrders.value = true
    // 获取作为租客的订单
    const renterResp = await orderApi.getUserOrders(userStore.userInfo.uid, { role: 'renter' })
    const renterOrders = (renterResp && renterResp.data) ? renterResp.data : []
    // 获取作为物主的订单（租赁申请）
    const ownerResp = await orderApi.getUserOrders(userStore.userInfo.uid, { role: 'owner' })
    const ownerOrders = (ownerResp && ownerResp.data) ? ownerResp.data : []

    // 合并：将物主订单（申请）放前面，便于查看待处理申请
    myOrders.value = ownerOrders.concat(renterOrders)
  } catch (error) {
    console.error('加载我的订单失败:', error)
    ElMessage.error('加载订单数据失败')
    myOrders.value = []
  } finally {
    loadingOrders.value = false
  }
}

// 近期活动
const recentActivities = ref([])

// 收藏相关
const favorites = ref([])
const loadingFavorites = ref(false)

// 消息相关
const recentMessages = ref([])
const unreadMessageCount = ref(0)
const loadingMessages = ref(false)

// 钱包相关
const walletFilter = ref('all')
const transactions = ref([])
const monthlyIncome = ref(0)
const monthlyExpense = ref(0)
const loadingTransactions = ref(false)
// credit logs state
const creditLogs = ref([])
const creditPage = ref(1)
const creditPageSize = ref(8)
const creditTotal = ref(0)
const txPage = ref(1)
const txPageSize = ref(8)
const totalTransactions = ref(0)

const paginatedTransactions = computed(() => {
  const list = (walletFilter.value === 'all' ? transactions.value : transactions.value.filter(t => t.type === walletFilter.value)) || []
  totalTransactions.value = list.length
  const start = (txPage.value - 1) * txPageSize.value
  return list.slice(start, start + txPageSize.value)
})

// 隐私设置
const privacySettings = ref({
  allowViewItems: true,
  allowMessage: true,
  showRating: true
})

// 计算属性
const userInfo = computed(() => userStore.userInfo || {})

// 用户统计数据（基于实际加载的数据）
const userStats = computed(() => ({
  itemCount: myItems.value.length || 0,
  ordersCount: myOrders.value.length || 0,
  favoritesCount: favorites.value.length || 0,
  messagesCount: unreadMessageCount.value || 0
}))

// 物品筛选
const availableItems = computed(() => myItems.value.filter(item => item.status === 'available'))
const rentedItems = computed(() => myItems.value.filter(item => item.status === 'rented'))
const underMaintenanceItems = computed(() => myItems.value.filter(item => item.status === 'under_maintenance'))

const filteredMyItems = computed(() => {
  if (itemsTab.value === 'all') return myItems.value
  return myItems.value.filter(item => item.status === itemsTab.value)
})

// 订单筛选
const pendingOrders = computed(() => myOrders.value.filter(order => order.status === 'pending'))
const activeOrders = computed(() => myOrders.value.filter(order => order.status === 'active'))
const completedOrders = computed(() => myOrders.value.filter(order => order.status === 'completed'))
const cancelledOrders = computed(() => myOrders.value.filter(order => order.status === 'cancelled'))

const filteredOrders = computed(() => {
  if (ordersTab.value === 'all') return myOrders.value
  return myOrders.value.filter(order => order.status === ordersTab.value)
})

// 只显示接收到的消息（过滤掉自己发送的消息）
const receivedMessages = computed(() => {
  const uid = userStore.userInfo?.uid
  if (!uid) return []
  return recentMessages.value.filter(msg => msg.receiver_uid === uid)
})

// 物主的 pending 请求
const ownerPendingRequests = computed(() => {
  const uid = userStore.userInfo?.uid
  if (!uid) return []
  return myOrders.value.filter(o => o.status === 'pending' && o.owner_uid === uid)
})

const selectedPendingIds = ref([])

const bulkConfirmSelected = async () => {
  if (selectedPendingIds.value.length === 0) return
  const ids = [...selectedPendingIds.value]
  try {
    await Promise.all(ids.map(async (oid) => {
      await orderApi.confirmOrder(oid)
      // 更新本地状态
      const ord = myOrders.value.find(o => o.oid === oid)
      if (ord) ord.status = 'confirmed'
    }))
    ElMessage.success('批量确认完成')
    selectedPendingIds.value = []
  } catch (e) {
    console.error('批量确认失败', e)
    ElMessage.error('批量确认失败')
  }
}

const bulkRejectSelected = async () => {
  if (selectedPendingIds.value.length === 0) return
  const ids = [...selectedPendingIds.value]
  try {
    await Promise.all(ids.map(async (oid) => {
      await orderApi.cancelOrder(oid)
      const ord = myOrders.value.find(o => o.oid === oid)
      if (ord) ord.status = 'cancelled'
    }))
    ElMessage.success('批量拒绝完成')
    selectedPendingIds.value = []
  } catch (e) {
    console.error('批量拒绝失败', e)
    ElMessage.error('批量拒绝失败')
  }
}

// 钱包筛选的交易
const filteredTransactions = computed(() => {
  if (walletFilter.value === 'all') return transactions.value
  return transactions.value.filter(t => t.type === walletFilter.value)
})

// 辅助方法
const getRoleText = (role) => {
  const roleMap = {
    'student': '学生用户',
    'teacher': '教师用户',
    'admin': '管理员'
  }
  return roleMap[role] || '普通用户'
}

const getRoleType = (role) => {
  const typeMap = {
    'student': 'primary',
    'teacher': 'success',
    'admin': 'danger'
  }
  return typeMap[role] || 'info'
}

// 物品状态辅助函数
const getStatusType = (status) => {
  if (!status) return 'info'
  const types = {
    'available': 'success',
    'rented': 'warning',
    'under_maintenance': 'info'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  if (!status) return '未知状态'
  const texts = {
    'available': '可租赁',
    'rented': '已租出',
    'under_maintenance': '已下架'
  }
  return texts[status] || status
}

// 订单状态辅助函数
const getOrderStatusType = (status) => {
  const types = {
    'pending': 'danger',
    'active': 'warning',
    'completed': 'success',
    'cancelled': 'info'
  }
  return types[status] || ''
}

const getOrderStatusText = (status) => {
  const texts = {
    'pending': '待支付',
    'active': '进行中',
    'completed': '已完成',
    'cancelled': '已取消'
  }
  return texts[status] || status
}

// 日期格式化
const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}月${date.getDate()}日`
}

const formatDateTime = (dateTimeStr) => {
  if (!dateTimeStr) return ''
  return dateTimeStr.replace('T', ' ').substring(0, 16)
}

const formatRegistrationDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

// 计算租赁天数
const calculateRentalDays = (startTime, endTime) => {
  if (!startTime || !endTime) return 0
  const start = new Date(startTime)
  const end = new Date(endTime)
  const diffTime = Math.abs(end - start)
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))
  return diffDays || 1
}

// 获取订单物品图片
const getOrderItemImage = (order) => {
  try {
    // 尝试从 item_image_urls 获取
    if (order.item_image_urls) {
      const imageUrls = typeof order.item_image_urls === 'string' 
        ? JSON.parse(order.item_image_urls) 
        : order.item_image_urls
      if (Array.isArray(imageUrls) && imageUrls.length > 0) {
        return imageUrls[0]
      }
    }
    // 兜底尝试其他字段
    if (order.item_image) return order.item_image
    if (order.image_url) return order.image_url
  } catch (e) {
    console.warn('解析订单图片失败:', e)
  }
  // 返回占位图
  return '/placeholder.jpg'
}

// 头像上传相关函数
const handleAvatarChange = (file) => {
  // 验证文件类型
  const isImage = file.raw.type.startsWith('image/')
  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }

  // 验证文件大小 (2MB)
  const isLt2M = file.raw.size / 1024 / 1024 < 2
  if (!isLt2M) {
    ElMessage.error('图片大小不能超过 2MB!')
    return false
  }

  avatarFile.value = file.raw

  // 生成预览URL
  const reader = new FileReader()
  reader.onload = (e) => {
    avatarPreview.value = e.target.result
  }
  reader.readAsDataURL(file.raw)

  ElMessage.success('图片选择成功，点击确认上传按钮保存')
}

// 取消上传，恢复原头像
const cancelAvatarUpload = () => {
  avatarFile.value = null
  avatarPreview.value = null
  ElMessage.info('已取消头像更改')
}

const uploadAvatar = async () => {
  if (!avatarFile.value) {
    ElMessage.warning('请先选择图片')
    return
  }

  try {
    uploading.value = true

    // 使用 fetch 直接上传，避免 axios 拦截器的问题
    const formData = new FormData()
    formData.append('image', avatarFile.value)

    console.log('开始上传文件:', avatarFile.value)

    const uploadResponse = await fetch('/api/upload/image/', {
      method: 'POST',
      body: formData,
      // 不设置 Content-Type，让浏览器自动设置正确的边界
    })

    console.log('上传响应状态:', uploadResponse.status)

    if (!uploadResponse.ok) {
      const errorText = await uploadResponse.text()
      console.error('上传失败响应:', errorText)
      throw new Error(`HTTP ${uploadResponse.status}: ${errorText}`)
    }

    const uploadResult = await uploadResponse.json()
    console.log('上传响应数据:', uploadResult)

    // 检查上传响应的格式
    let imageUrl = null
    if (uploadResult && uploadResult.data && uploadResult.data.url) {
      imageUrl = uploadResult.data.url
    } else if (uploadResult && uploadResult.url) {
      imageUrl = uploadResult.url
    }

    if (imageUrl) {
      // 使用 fetch 直接调用更新用户API，避免axios拦截器问题
      const updateResponse = await fetch(`/api/users/${userStore.userInfo.uid}/update/`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          avatar_url: imageUrl
        })
      })

      console.log('更新响应状态:', updateResponse.status)

      if (updateResponse.ok) {
        const updateResult = await updateResponse.json()
        console.log('更新响应数据:', updateResult)

        // 更新本地用户信息
        userStore.updateUserInfo({ avatar_url: imageUrl })

        // 恢复预览状态
        avatarPreview.value = null
        avatarFile.value = null
        ElMessage.success('头像上传成功!')
      } else {
        const errorText = await updateResponse.text()
        console.error('更新用户信息失败:', errorText)
        ElMessage.error('更新用户信息失败')
      }
    } else {
      ElMessage.error('图片上传失败：无法获取图片URL')
    }
  } catch (error) {
    console.error('头像上传失败:', error)
    ElMessage.error('头像上传失败: ' + (error.message || '未知错误'))
  } finally {
    uploading.value = false
  }
}

// 物品相关操作
const goToPublish = () => {
  router.push('/publish')
}

const viewItem = (iid) => {
  router.push(`/items/${iid}`)
}

const editItem = (iid) => {
  router.push(`/publish?edit=${iid}`)
}

const toggleItemStatus = async (item) => {
  try {
    const action = item.status === 'available' ? '下架' : '上架'
    await ElMessageBox.confirm(`确定要${action}该物品吗?`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    // 调用API更新状态
    const newStatus = item.status === 'available' ? 'under_maintenance' : 'available'
    await itemApi.updateItem(item.iid, { status: newStatus })

    // 更新前端状态
    item.status = newStatus
    ElMessage.success(`${action}成功`)
  } catch (error) {
    if (error === 'cancel') {
      return // 用户取消
    }
    console.error('切换物品状态失败:', error)
    ElMessage.error('操作失败，请重试')
  }
}

const deleteItem = async (item) => {
  try {
    await ElMessageBox.confirm('确定要删除该物品吗? 此操作不可恢复。', '警告', {
      confirmButtonText: '确定删除',
      cancelButtonText: '取消',
      type: 'error'
    })

    // 调用API删除物品
    await itemApi.deleteItem(item.iid)

    // 从前端列表中移除
    const index = myItems.value.findIndex(i => i.iid === item.iid)
    if (index > -1) {
      myItems.value.splice(index, 1)
    }
    ElMessage.success('删除成功')
  } catch (error) {
    if (error === 'cancel') {
      return // 用户取消
    }
    console.error('删除物品失败:', error)
    ElMessage.error('删除失败，请重试')
  }
}

// 订单相关操作
const goToItems = () => {
  router.push('/items')
}

const viewOrderDetail = (order) => {
  // 跳转到订单详情页（与 Orders 页面保持一致）
  if (order && order.oid) {
    router.push(`/orders/${order.oid}`)
  }
}

const payOrder = async (order) => {
  try {
    await ElMessageBox.confirm(`确定支付 ¥${order.total_amount} 吗?`, '支付确认', {
      confirmButtonText: '确认支付',
      cancelButtonText: '取消',
      type: 'warning'
    })

    // 调用支付API执行实际扣款与物主收入结算
    const resp = await orderApi.payOrder(order.oid)
    if (resp && resp.status === 'success') {
      // 更新前端订单状态
      order.status = resp.data && resp.data.order ? resp.data.order.status : 'active'
      ElMessage.success('支付成功')
    } else {
      ElMessage.error('支付失败')
    }
  } catch {
    // 用户取消
  }
}

// 物主确认订单（在物主个人中心）
const confirmOrder = async (order) => {
  try {
    await ElMessageBox.confirm('确认该租赁申请并生成租赁订单？', '确认订单', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })

    const resp = await orderApi.confirmOrder(order.oid)
    if (resp && resp.status === 'success') {
      order.status = resp.data && resp.data.order ? resp.data.order.status : 'confirmed'
      ElMessage.success('已确认订单')
    } else {
      ElMessage.error('确认失败')
    }
  } catch (err) {
    // 取消或失败
  }
}

const cancelOrder = async (order) => {
  try {
    await ElMessageBox.confirm('确定要取消该订单吗?', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '再想想',
      type: 'warning'
    })

    // 调用API取消订单
    await orderApi.cancelOrder(order.oid)

    // 更新前端状态
    order.status = 'cancelled'
    ElMessage.success('订单已取消')
  } catch (error) {
    if (error === 'cancel') {
      return // 用户取消
    }
    console.error('取消订单失败:', error)
    ElMessage.error('取消订单失败，请重试')
  }
}

const completeOrder = async (order) => {
  try {
    await ElMessageBox.confirm('确认已归还物品并完成订单吗?', '提示', {
      confirmButtonText: '确认完成',
      cancelButtonText: '取消',
      type: 'success'
    })

    // 调用API完成订单
    await orderApi.completeReturn(order.oid)

    // 更新前端状态
    order.status = 'completed'
    ElMessage.success('订单已完成，押金将在3个工作日内退回')
  } catch (error) {
    if (error === 'cancel') {
      return // 用户取消
    }
    console.error('完成订单失败:', error)
    ElMessage.error('完成订单失败，请重试')
  }
}

const reviewOrder = async (order) => {
  try {
    // Show review rating dialog
    let rating = 5
    const { value: ratingValue } = await ElMessageBox.prompt(
      '请为本次租赁评分 (1-5 星):',
      '物品评分',
      {
        confirmButtonText: '下一步',
        cancelButtonText: '取消',
        inputType: 'text',
        inputValue: '5',
        inputValidator: (value) => {
          const num = parseInt(value)
          if (isNaN(num) || num < 1 || num > 5) {
            return '请输入 1 到 5 之间的数字'
          }
          return true
        }
      }
    )
    rating = parseInt(ratingValue)

    // Show review comment dialog
    const { value: comment } = await ElMessageBox.prompt(
      '请分享您的租赁体验:',
      '撰写评价',
      {
        confirmButtonText: '提交',
        cancelButtonText: '取消',
        inputType: 'textarea',
        inputPlaceholder: '分享您的体验...',
        inputValidator: (value) => {
          if (!value || value.trim().length === 0) {
            return '请输入评价内容'
          }
          return true
        }
      }
    )

    // Submit review to backend
    const reviewData = {
      oid: order.oid,
      reviewer_uid: userStore.userInfo.uid,
      reviewee_uid: order.owner_uid,
      rating: rating,
      comment: comment,
      is_anonymous: false
    }

    const response = await reviewApi.createReview(reviewData)
    if (response && response.status === 'success') {
      ElMessage.success('评价提交成功')
      // Update order status locally
      order.reviewed = true
    } else {
      ElMessage.error('提交评价失败')
    }
  } catch (error) {
    if (error === 'cancel') {
      return
    }
    console.error('Review submission error:', error)
    ElMessage.error('提交评价失败')
  }
}

const contactOwner = async (order) => {
  try {
    // Send a message to the owner
    const response = await messageApi.sendMessage({
      sender_uid: userStore.userInfo.uid,
      receiver_uid: order.owner_uid,
      content: `Hi, I am interested in your rental regarding order ${order.oid}. Can we discuss further?`
    })

    if (response && response.status === 'success') {
      ElMessage.success('Message sent to owner')
    }

    // Navigate to messages page
    router.push({
      path: '/messages',
      query: {
        userId: order.owner_uid,
        userName: order.owner_name || 'Owner'
      }
    })
  } catch (error) {
    console.error('Failed to contact owner:', error)
    ElMessage.error('Failed to send message')
  }
}

const handleMenuSelect = (index) => {
  activeTab.value = index
  // 更新URL
  router.push({ query: { tab: index } })
}

const openCard = (tab) => {
  // 切换到对应的个人中心页面（支持路由参数保持）
  activeTab.value = tab
  router.push({ query: { tab } })
}

// 收藏相关方法
const loadFavorites = async () => {
  try {
    loadingFavorites.value = true
    // 调用收藏API：GET /items/favorites/
    const uid = userStore.userInfo?.uid
    const response = await itemApi.getFavorites(uid)
    if (response && response.status === 'success') {
      favorites.value = response.data || []
    } else {
      favorites.value = []
    }
  } catch (error) {
    console.error('加载收藏失败:', error)
    favorites.value = []
  } finally {
    loadingFavorites.value = false
  }
}

const goToDetail = (itemId) => {
  router.push(`/items/${itemId}`)
}

const removeFavorite = async (itemId) => {
  try {
    await ElMessageBox.confirm('确认取消收藏?', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    const uid = userStore.userInfo?.uid
    if (!uid) {
      ElMessage.error('无法获取用户信息，请重新登录')
      return
    }

    // 调用后端取消收藏
    try {
      await itemApi.removeFavorite(itemId, uid)
    } catch (err) {
      console.warn('取消收藏 API 出错，继续本地移除：', err)
    }

    const index = favorites.value.findIndex(item => (item.iid || item.id) === itemId)
    if (index > -1) {
      favorites.value.splice(index, 1)
    }
    ElMessage.success('已取消收藏')
  } catch {
    // 用户取消
  }
}

// 消息相关方法
const loadRecentMessages = async () => {
  try {
    loadingMessages.value = true
    // 调用消息API：GET /messages/recent/?uid=
    const uid = userStore.userInfo?.uid
    const response = await userApi.getRecentMessages?.(uid) || { status: 'success', data: [] }
    if (response && response.status === 'success') {
      recentMessages.value = response.data || []
      // 只计算用户收到的未读消息，不包括自己发送的消息
      unreadMessageCount.value = recentMessages.value.filter(m => !m.is_read && m.receiver_uid === uid).length
    } else {
      recentMessages.value = []
      unreadMessageCount.value = 0
    }
  } catch (error) {
    console.error('加载消息失败:', error)
    recentMessages.value = []
    unreadMessageCount.value = 0
  } finally {
    loadingMessages.value = false
  }
}

const goToMessages = () => {
  try {
    const uid = userStore.userInfo?.uid
    if (uid) {
      // 在进入消息中心前，标记收到的消息为已读
      messageApi.markAllRead(uid)
        .then(res => {
          if (res && res.status === 'success') {
            unreadMessageCount.value = 0
          }
        })
        .catch(() => {})
    }
  } finally {
    router.push('/messages')
  }
}

const markAllReadNow = async () => {
  try {
    const uid = userStore.userInfo?.uid
    if (!uid) {
      ElMessage.warning('请先登录')
      return
    }

    const res = await messageApi.markAllRead(uid)
    if (res && res.status === 'success') {
      recentMessages.value = recentMessages.value.map(m => {
        if (m.receiver_uid === uid) {
          return { ...m, is_read: true }
        }
        return m
      })
      unreadMessageCount.value = 0
      ElMessage.success('已将收到的消息全部标记为已读')
      // 重新加载消息以确保数据同步
      await loadRecentMessages()
      // 触发全局未读数刷新事件
      window.dispatchEvent(new Event('refreshUnreadCount'))
    } else {
      ElMessage.error('标记已读失败')
    }
  } catch (error) {
    console.error('markAllReadNow error:', error)
    ElMessage.error('标记已读失败')
  }
}

// 钱包相关方法
const loadTransactions = async () => {
  try {
    loadingTransactions.value = true
    // 调用后端 orders -> transactions 接口
    const uid = userStore.userInfo?.uid
    const response = await userApi.getTransactionsFromOrders(uid, { limit: 200, offset: 0 })
    if (response && response.status === 'success') {
      transactions.value = response.data || []
    } else {
      transactions.value = []
    }

    // 计算本月收入和支出
    const now = new Date()
    const currentMonth = now.getMonth()
    const currentYear = now.getFullYear()

    monthlyIncome.value = transactions.value
      .filter(t => {
        const d = new Date(t.created_at)
        return t.type === 'income' && d.getMonth() === currentMonth && d.getFullYear() === currentYear
      })
      .reduce((sum, t) => sum + parseFloat(t.amount || 0), 0)

    monthlyExpense.value = transactions.value
      .filter(t => {
        const d = new Date(t.created_at)
        return t.type === 'expense' && d.getMonth() === currentMonth && d.getFullYear() === currentYear
      })
      .reduce((sum, t) => sum + parseFloat(t.amount || 0), 0)
  } catch (error) {
    console.error('加载交易记录失败:', error)
    transactions.value = []
    monthlyIncome.value = 0
    monthlyExpense.value = 0
  } finally {
    loadingTransactions.value = false
  }
}

const loadCreditLogs = async () => {
  try {
    const uid = userStore.userInfo?.uid
    if (!uid) return

    const res = await userApi.getCreditLogs(uid, { limit: 200, offset: 0 })
    if (res && res.status === 'success') {
      creditLogs.value = res.data || []
      creditTotal.value = res.count || (creditLogs.value.length)
    } else {
      creditLogs.value = []
      creditTotal.value = 0
    }
  } catch (error) {
    console.error('加载信用记录失败:', error)
    creditLogs.value = []
    creditTotal.value = 0
  }
}

// 账户设置相关方法
const editEmail = async () => {
  try {
    const { value: email } = await ElMessageBox.prompt(
      '请输入新的邮箱地址:',
      '编辑邮箱',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        inputType: 'email',
        inputValue: userInfo.value.email || '',
        inputValidator: (value) => {
          if (!value) return '请输入邮箱地址'
          const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
          if (!emailRegex.test(value)) return '邮箱格式不正确'
          return true
        }
      }
    )

    // 调用API更新邮箱
    const response = await userApi.updateUser(userInfo.value.uid, { email })
    if (response && response.status === 'success') {
      userStore.updateUserInfo({ email })
      ElMessage.success('邮箱已更新')
    } else {
      throw new Error(response?.message || '更新失败')
    }
  } catch (error) {
    if (error === 'cancel') return
    console.error('编辑邮箱失败:', error)
    ElMessage.error('邮箱更新失败，请重试')
  }
}

const editPhone = async () => {
  try {
    const { value: phone } = await ElMessageBox.prompt(
      '请输入新的手机号码:',
      '编辑手机号',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        inputType: 'text',
        inputValue: userInfo.value.phone || '',
        inputValidator: (value) => {
          if (!value) return '请输入手机号码'
          const phoneRegex = /^1[3-9]\d{9}$/
          if (!phoneRegex.test(value)) return '手机号码格式不正确'
          return true
        }
      }
    )

    // 调用API更新手机号
    const response = await userApi.updateUser(userInfo.value.uid, { phone })
    if (response && response.status === 'success') {
      userStore.updateUserInfo({ phone })
      ElMessage.success('手机号已更新')
    } else {
      throw new Error(response?.message || '更新失败')
    }
  } catch (error) {
    if (error === 'cancel') return
    console.error('编辑手机号失败:', error)
    ElMessage.error('手机号更新失败，请重试')
  }
}

const changePassword = async () => {
  try {
    // 验证原密码
    const { value: oldPassword } = await ElMessageBox.prompt(
      '请输入原密码:',
      '修改密码',
      {
        confirmButtonText: '下一步',
        cancelButtonText: '取消',
        inputType: 'password',
        inputValidator: (value) => {
          if (!value) return '请输入原密码'
          return true
        }
      }
    )

    // 输入新密码
    const { value: newPassword } = await ElMessageBox.prompt(
      '请输入新密码 (至少8位，包含数字和字母):',
      '设置新密码',
      {
        confirmButtonText: '下一步',
        cancelButtonText: '取消',
        inputType: 'password',
        inputValidator: (value) => {
          if (!value) return '请输入新密码'
          if (value.length < 8) return '密码至少8位'
          if (!/\d/.test(value)) return '密码需包含数字'
          if (!/[a-zA-Z]/.test(value)) return '密码需包含字母'
          return true
        }
      }
    )

    // 确认新密码
    const { value: confirmPassword } = await ElMessageBox.prompt(
      '请再次输入新密码以确认:',
      '确认新密码',
      {
        confirmButtonText: '确定修改',
        cancelButtonText: '取消',
        inputType: 'password',
        inputValidator: (value) => {
          if (!value) return '请再次输入新密码'
          if (value !== newPassword) return '两次输入的密码不一致'
          return true
        }
      }
    )

    // 调用API修改密码
    const response = await userApi.changePassword?.(userInfo.value.uid, {
      old_password: oldPassword,
      new_password: newPassword
    })

    if (response && response.status === 'success') {
      ElMessage.success('密码已修改，请重新登录')
      setTimeout(() => {
        userStore.logout()
        router.push('/login')
      }, 1500)
    } else {
      throw new Error(response?.message || '修改失败')
    }
  } catch (error) {
    if (error === 'cancel') return
    console.error('修改密码失败:', error)
    ElMessage.error('密码修改失败，请检查原密码是否正确')
  }
}

const savePrivacySettings = async () => {
  try {
    // 调用用户API保存隐私设置：POST /users/{uid}/privacy/
    const response = await userApi.updatePrivacy?.(userInfo.value.uid, privacySettings.value)
    if (response && response.status === 'success') {
      ElMessage.success('隐私设置已保存')
    } else {
      throw new Error(response?.message || '保存失败')
    }
  } catch (error) {
    console.error('保存隐私设置失败:', error)
    ElMessage.error('保存失败，请重试')
  }
}

const logout = async () => {
  try {
    await ElMessageBox.confirm('确定要退出登录吗?', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    userStore.logout()
    ElMessage.success('已退出登录')
    router.push('/login')
  } catch {
    // 用户取消
  }
}

// 时间格式化方法
const formatTime = (timeStr) => {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  const now = new Date()
  const diff = now - date

  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return Math.floor(diff / 60000) + '分钟前'
  if (diff < 86400000) return Math.floor(diff / 3600000) + '小时前'
  if (diff < 604800000) return Math.floor(diff / 86400000) + '天前'

  return date.toLocaleDateString('zh-CN')
}

onMounted(() => {
  console.log('=== Profile 页面调试信息 ===')
  console.log('userStore.isLoggedIn:', userStore.isLoggedIn)
  console.log('userStore.userInfo:', userStore.userInfo)
  console.log('localStorage smartshare-user:', localStorage.getItem('smartshare-user'))

  // 检查登录状态
  if (!userStore.isLoggedIn) {
    console.log('用户未登录，跳转到登录页')
    ElMessage.warning('请先登录')
    router.push('/login?redirect=/profile')
    return
  }

  // 从URL获取tab参数
  if (route.query.tab) {
    activeTab.value = route.query.tab
  }

  // 加载数据
  loadMyItems()
  loadMyOrders()
  loadFavorites()
  loadRecentMessages()
  loadTransactions()
  loadCreditLogs()

  console.log('Profile 页面加载完成')
})
</script>

<style scoped>
.profile-page {
  min-height: calc(100vh - 60px);
  background: #f5f7fa;
  padding: 20px;
}

.profile-container {
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 260px 1fr;
  gap: 20px;
}

/* 侧边栏样式 */
.profile-sidebar {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  height: fit-content;
  position: sticky;
  top: 80px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.user-card {
  padding: 24px;
  text-align: center;
  border-bottom: 1px solid #f0f0f0;
}

.user-card h3 {
  margin: 12px 0 4px;
  font-size: 18px;
  color: #303133;
}

.user-role {
  color: #909399;
  font-size: 14px;
  margin: 0;
}

.user-stats {
  display: flex;
  justify-content: space-around;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-value {
  font-size: 20px;
  font-weight: bold;
  color: #409eff;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 12px;
  color: #909399;
}

.profile-menu {
  border: none;
}

.profile-menu .el-menu-item {
  height: 48px;
  line-height: 48px;
  margin: 4px 8px;
  border-radius: 8px;
}

.profile-menu .el-menu-item.is-active {
  background-color: #ecf5ff;
  color: #409eff;
}

/* 内容区域样式 */
.profile-content {
  background: white;
  border-radius: 12px;
  padding: 24px;
  min-height: 600px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.content-section {
  animation: fadeIn 0.3s ease-in;
}

.info-card {
  margin-bottom: 30px;
}

.stats-cards {
  margin-bottom: 30px;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.section-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 20px 0;
  padding-bottom: 12px;
  border-bottom: 2px solid #f0f0f0;
}

.placeholder {
  padding: 60px 20px;
  text-align: center;
  color: #909399;
  font-size: 14px;
}

/* 概览页面样式 */
.stats-grid {
  margin-bottom: 24px;
}

.stat-card {
  background: #fff;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  padding: 20px;
  text-align: center;
  transition: box-shadow 0.3s ease;
  cursor: pointer;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  align-items: center;
  min-height: 120px;
  justify-content: center;
}

.stat-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.stat-card:nth-child(1) {
  background: #fff;
}

.stat-card:nth-child(2) {
  background: #fff;
}

.stat-card:nth-child(3) {
  background: #fff;
}

.stat-card:nth-child(4) {
  background: #fff;
}

.stat-card .el-icon {
  font-size: 32px;
  margin-bottom: 12px;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 12px;
}

.stat-info {
  text-align: center;
}

.stat-number {
  font-size: 28px;
  font-weight: bold;
  margin: 8px 0;
  color: #303133;
}

.stat-text {
  font-size: 14px;
  color: #606266;
}

/* 我的物品样式 */
.section-header-with-action {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 2px solid #f0f0f0;
}

.section-header-with-action .section-title {
  margin: 0;
  padding: 0;
  border: none;
}

.items-tabs,
.orders-tabs {
  margin-bottom: 20px;
}

.tab-badge {
  margin-left: 8px;
}

.my-items-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.my-item-card {
  display: flex;
  background: #f9f9f9;
  border-radius: 12px;
  padding: 16px;
  gap: 16px;
  transition: all 0.3s ease;
}

.my-item-card:hover {
  background: #f5f7fa;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.my-item-card .item-image {
  position: relative;
  width: 120px;
  height: 120px;
  flex-shrink: 0;
  border-radius: 8px;
  overflow: hidden;
}

.my-item-card .item-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.my-item-card .status-tag {
  position: absolute;
  top: 8px;
  right: 8px;
}

.my-item-card .item-details {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.my-item-card .item-details h4 {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: #303133;
}

.my-item-card .item-description {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #606266;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  line-clamp: 2;
  overflow: hidden;
}

.my-item-card .item-meta {
  display: flex;
  gap: 16px;
  align-items: center;
  font-size: 14px;
}

.my-item-card .item-meta .price {
  color: #f56c6c;
  font-weight: bold;
  font-size: 16px;
}

.my-item-card .item-meta .views,
.my-item-card .item-meta .rents {
  color: #909399;
  display: flex;
  align-items: center;
  gap: 4px;
}

.my-item-card .item-actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
  justify-content: center;
}

/* 订单管理样式 */
.orders-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.order-card {
  background: #f9f9f9;
  border-radius: 12px;
  padding: 16px;
  transition: all 0.3s ease;
}

.order-card:hover {
  background: #f5f7fa;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #e4e7ed;
}

.order-no {
  font-size: 14px;
  color: #606266;
  font-weight: 500;
}

.order-content {
  display: grid;
  grid-template-columns: 2fr 1fr auto;
  gap: 20px;
  align-items: center;
}

.order-item-info {
  display: flex;
  gap: 12px;
}

.order-item-info img {
  width: 100px;
  height: 100px;
  border-radius: 8px;
  object-fit: cover;
  flex-shrink: 0;
}

.order-item-info .item-info h4 {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: #303133;
}

.order-item-info .item-info p {
  margin: 4px 0;
  font-size: 13px;
  color: #909399;
}

/* 收藏页面样式 */
.favorites-content {
  padding: 20px 0;
}

.item-col {
  margin-bottom: 20px;
}

.item-card {
  cursor: pointer;
  transition: all 0.3s;
  height: 100%;
}

.item-card:hover {
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.12);
  transform: translateY(-5px);
}

.item-image {
  position: relative;
  width: 100%;
  height: 200px;
  overflow: hidden;
  background: #f5f7fa;
}

.item-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.placeholder-image {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #909399;
}

.favorite-badge {
  position: absolute;
  top: 8px;
  right: 8px;
  background: white;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.item-name {
  margin: 12px 0 8px;
  font-size: 14px;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.item-price {
  color: #f56c6c;
  font-weight: 600;
  margin-bottom: 12px;
}

.item-actions {
  display: flex;
  gap: 8px;
}

/* 消息中心样式 */
.messages-content {
  padding: 20px;
}

.messages-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f0f0f0;
}

.messages-count strong {
  color: #f56c6c;
  font-size: 18px;
}

.message-item {
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}

.message-content-wrapper {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.message-details {
  flex: 1;
  min-width: 0;
}

.message-sender {
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.message-text {
  color: #606266;
  font-size: 14px;
  margin-bottom: 4px;
  word-break: break-word;
}

.message-time {
  color: #909399;
  font-size: 12px;
}

.unread-badge {
  background: #f56c6c;
  color: white;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 12px;
  flex-shrink: 0;
}

/* 钱包页面样式 */
.wallet-content {
  padding: 20px 0;
}

/* 强制钱包两列卡片等高并垂直拉伸 */
.wallet-content .el-row {
  align-items: stretch;
}

.wallet-content .el-col > .el-card {
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.wallet-balance-card {
  text-align: center;
}

.balance-label {
  color: #909399;
  font-size: 14px;
  margin-bottom: 12px;
}

.balance-amount {
  font-size: 32px;
  font-weight: 700;
  color: #f56c6c;
  margin-bottom: 16px;
}

.balance-actions {
  display: flex;
  gap: 12px;
  justify-content: center;
}

.wallet-stat-card {
  display: flex;
  justify-content: space-around;
}

.wallet-stat-card .stat-item {
  text-align: center;
}

.wallet-stat-card .stat-label {
  color: #909399;
  font-size: 12px;
  margin-bottom: 8px;
}

.wallet-stat-card .stat-value {
  color: #f56c6c;
  font-size: 20px;
  font-weight: 600;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
  font-weight: 600;
}

/* 账户设置样式 */
.settings-content {
  padding: 20px 0;
}

.setting-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.placeholder {
  text-align: center;
  padding: 40px 20px;
  color: #909399;
  background: #f5f7fa;
  border-radius: 8px;
}

.order-item-info .rental-period {
  color: #606266 !important;
}

.order-item-info .rental-period .days {
  color: #409eff;
  font-weight: 500;
}

.order-pricing {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.order-pricing .price-item {
  display: flex;
  justify-content: space-between;
  font-size: 14px;
  color: #606266;
}

.order-pricing .price-item.total {
  padding-top: 8px;
  border-top: 1px solid #e4e7ed;
  font-weight: bold;
  color: #303133;
}

.order-pricing .amount {
  color: #f56c6c;
  font-weight: 500;
}

.order-pricing .total .amount {
  font-size: 16px;
  font-weight: bold;
}

.order-actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.order-footer {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #e4e7ed;
  font-size: 12px;
  color: #909399;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .profile-page {
    padding: 12px;
  }

  .profile-container {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .profile-sidebar {
    position: static;
  }

  .profile-content {
    padding: 16px;
  }

  .user-card {
    padding: 16px;
  }

  .my-item-card {
    flex-direction: column;
  }

  .my-item-card .item-image {
    width: 100%;
    height: 200px;
  }

  .my-item-card .item-actions {
    flex-direction: row;
    flex-wrap: wrap;
  }

  .order-content {
    grid-template-columns: 1fr;
    gap: 16px;
  }

  .order-item-info {
    flex-direction: column;
  }

  .order-item-info img {
    width: 100%;
    height: 200px;
  }

  .order-actions {
    flex-direction: row;
    flex-wrap: wrap;
  }
}

/* 头像上传样式 */
.avatar-section {
  margin-bottom: 24px;
  padding-bottom: 24px;
  border-bottom: 1px solid #e4e7ed;
}

.avatar-section h4 {
  margin: 0 0 16px 0;
  color: #303133;
  font-size: 14px;
  font-weight: 500;
}

.avatar-upload-container {
  display: flex;
  align-items: center;
  gap: 20px;
}

.avatar-preview {
  border: 2px solid #e4e7ed;
  transition: border-color 0.3s;
}

.avatar-preview:hover {
  border-color: #409eff;
}

.upload-controls {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.upload-controls .el-button {
  width: 120px;
}
</style>