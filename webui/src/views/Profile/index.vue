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
            <span>交易信息</span>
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
                  <div class="stat-card" @click="openCard('my-rentals')" style="cursor: pointer;">
                    <div class="stat-icon" style="background: #f0f9ff; color: #67c23a;">
                      <el-icon :size="24"><Document /></el-icon>
                    </div>
                    <div class="stat-info">
                      <div class="stat-number">{{ userStats.rentCount }}</div>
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
                    :model-value="userInfo.credit_score >= 100 ? 5 : userInfo.credit_score / 20"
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
            <el-tab-pane label="全部" name="all" />
            <el-tab-pane label="可租赁" name="available" />
            <el-tab-pane label="已租出" name="rented" />
            <el-tab-pane label="已下架" name="under_maintenance" />
          </el-tabs>

          <!-- 物品列表 -->
          <div v-loading="loadingItems" class="my-items-list">
            <div v-for="item in myItems" :key="item.iid" class="my-item-card">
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
                <el-button size="small" @click="viewItem(item.iid)" class="action-btn">查看</el-button>
                <el-button size="small" @click="editItem(item.iid)" class="action-btn">编辑</el-button>
                <el-button
                  size="small"
                  :type="item.status === 'available' ? 'warning' : (item.status === 'rented' ? 'info' : 'success')"
                  @click="toggleItemStatus(item)"
                  :disabled="item.status === 'rented'"
                  class="action-btn"
                >
                  {{ item.status === 'available' ? '下架' : (item.status === 'rented' ? '已租出' : '上架') }}
                </el-button>
                <el-button
                  size="small"
                  type="danger"
                  @click="deleteItem(item)"
                  :disabled="item.status === 'rented'"
                  class="action-btn"
                >
                  删除
                </el-button>
              </div>
            </div>

            <div class="pagination-container" v-if="itemsTotal > 0" style="margin-top: 20px; display: flex; justify-content: center;">
              <el-pagination
                v-model:current-page="itemsPage"
                :page-size="itemsPageSize"
                :total="itemsTotal"
                layout="prev, pager, next"
                @current-change="handleItemsPageChange"
              />
            </div>

            <el-empty
              v-if="myItems.length === 0"
              description="暂无物品"
              :image-size="120"
            >
              <el-button type="primary" @click="goToPublish">发布第一个物品</el-button>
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

            <div class="pagination-container" v-if="favoritesTotal > 0" style="margin-top: 20px; display: flex; justify-content: center;">
              <el-pagination
                v-model:current-page="favoritesPage"
                :page-size="favoritesPageSize"
                :total="favoritesTotal"
                layout="prev, pager, next"
                @current-change="handleFavoritesPageChange"
              />
            </div>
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
                  <el-avatar :size="40" :src="msg.sender_avatar || msg.receiver_avatar">
                  {{ (msg.other_username || msg.sender_name || msg.sender_username || '用户').charAt(0).toUpperCase() }}
                </el-avatar>
                  <div class="message-details">
                    <div class="message-sender">{{ getMessageSender(msg) }}</div>
                    <div class="message-text" v-html="formatMessageContent(msg)"></div>
                    <div class="message-time">{{ formatTime(msg.created_at) }}</div>
                  </div>
                  <div v-if="!msg.is_read" class="unread-badge">未读</div>
                </div>
              </div>
            </div>

            <div class="pagination-container" v-if="messagesTotal > 0" style="margin-top: 20px; display: flex; justify-content: center;">
              <el-pagination
                v-model:current-page="messagesPage"
                :page-size="messagesPageSize"
                :total="messagesTotal"
                layout="prev, pager, next"
                @current-change="handleMessagesPageChange"
              />
            </div>
          </div>
        </div>

        <!-- 交易信息 -->
        <div v-if="activeTab === 'wallet'" class="content-section">
          <h2 class="section-title">交易信息</h2>

          <div class="wallet-content">
            <!-- 余额展示 -->
            <el-row :gutter="20" style="margin-bottom: 20px;">
              <el-col :span="12">
                <div class="wallet-balance-inline">
                  <div class="row-top">
                    <div class="id-box">账户 ID: {{ userInfo.uid || '—' }}</div>
                    <div class="card-brand">智享 • BUAA</div>
                  </div>

                  <div class="row-middle">
                    <div class="balance-main">
                      <div class="balance-sub">可用余额</div>
                      <div class="balance-amount">¥ {{ formatCurrency(userInfo.coin || 0) }}</div>
                    </div>
                  </div>

                  <div class="row-bottom">
                    <div class="net-earn">本月净收益：<strong>¥{{ formatCurrency(monthlyIncome - monthlyExpense) }}</strong></div>
                    <div class="card-actions">
                      <el-button type="primary" size="small">充值</el-button>
                      <el-button type="default" size="small">提现</el-button>
                    </div>
                  </div>
                </div>
              </el-col>
              <el-col :span="12">
                <div class="wallet-stats-wrapper">
                  <div class="small-stat-card income">
                    <div class="card-left">
                      <el-icon class="card-icon"><TrendCharts /></el-icon>
                    </div>
                    <div class="card-right">
                      <div class="card-label">本月收入</div>
                      <div class="card-value">¥ {{ formatCurrency(monthlyIncome) }}</div>
                    </div>
                  </div>

                  <div class="small-stat-card expense">
                    <div class="card-left">
                      <el-icon class="card-icon"><ShoppingCart /></el-icon>
                    </div>
                    <div class="card-right">
                      <div class="card-label">本月支出</div>
                      <div class="card-value">¥ {{ formatCurrency(monthlyExpense) }}</div>
                    </div>
                  </div>
                </div>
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

              <div v-if="transactions.length === 0" style="text-align: center; padding: 20px;">
                <el-empty description="暂无交易记录" />
              </div>

              <el-table :data="transactions" v-else v-loading="loadingTransactions">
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
                  :current-page="txPage"
                  @update:current-page="handleTxPageChange"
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
                  <el-select v-model="creditFilter" size="small" style="width: 150px; margin-left: 12px;">
                    <el-option label="全部记录" value="all" />
                    <el-option label="增加记录" value="reward" />
                    <el-option label="减少记录" value="penalty" />
                  </el-select>
                </div>
              </template>

              <div v-if="creditLogs.length === 0" style="text-align: center; padding: 20px;">
                <el-empty description="暂无信用记录" />
              </div>

              <el-table :data="creditLogs" v-else>
                <el-table-column prop="type" label="类型" width="120">
                  <template #default="{ row }">
                    <el-tag :type="row.type === 'reward' ? 'success' : (row.type === 'penalty' ? 'danger' : 'info')">
                      {{ getCreditTypeText(row.type) }}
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
                  @update:current-page="handleCreditPageChange"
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

                    <el-form-item label="学号">
                      <div class="setting-item">
                        <span>{{ userInfo.student_id || '未设置' }}</span>
                        <el-button link type="primary" @click="editStudentId">编辑</el-button>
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

              <!-- 隐私设置卡片已关闭 -->
              <!-- <el-col :span="24">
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
              </el-col> -->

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
import { ref, computed, onMounted, onActivated, watch } from 'vue'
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
  Goods,
  Bell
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
const itemsPage = ref(1)
const itemsPageSize = ref(5)
const itemsTotal = ref(0)

// 加载我的物品数据
const loadMyItems = async () => {
  try {
    if (!userStore.userInfo?.uid) return

    loadingItems.value = true
    const response = await itemApi.getItemsByUser(userStore.userInfo.uid, {
      limit: itemsPageSize.value,
      offset: (itemsPage.value - 1) * itemsPageSize.value,
      status: itemsTab.value === 'all' ? null : itemsTab.value
    })
    myItems.value = response.data || []
    itemsTotal.value = response.total || 0
  } catch (error) {
    console.error('加载我的物品失败:', error)
    ElMessage.error('加载物品数据失败')
    myItems.value = []
    itemsTotal.value = 0
  } finally {
    loadingItems.value = false
  }
}

// 监听标签切换
watch(itemsTab, () => {
  itemsPage.value = 1
  loadMyItems()
})

const handleItemsPageChange = (page) => {
  itemsPage.value = page
  loadMyItems()
}

const handleItemsSizeChange = (size) => {
  itemsPageSize.value = size
  itemsPage.value = 1
  loadMyItems()
}

// 我的订单相关（仅用于统计数据）
const loadingOrders = ref(false)
const myOrders = ref([])
const myRenterOrders = ref([])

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
    myRenterOrders.value = renterOrders
  } catch (error) {
    console.error('加载我的订单失败:', error)
    ElMessage.error('加载订单数据失败')
    myOrders.value = []
  } finally {
    loadingOrders.value = false
  }
}


// 收藏相关
const favorites = ref([])
const loadingFavorites = ref(false)
const favoritesPage = ref(1)
const favoritesPageSize = ref(8)
const favoritesTotal = ref(0)

const handleFavoritesPageChange = (page) => {
  favoritesPage.value = page
  loadFavorites()
}

// 消息相关
const recentMessages = ref([])
const unreadMessageCount = ref(0)
const loadingMessages = ref(false)
const messagesPage = ref(1)
const messagesPageSize = ref(5)
const messagesTotal = ref(0)

const handleMessagesPageChange = (page) => {
  messagesPage.value = page
  loadRecentMessages()
}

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
const creditFilter = ref('all')
const txPage = ref(1)
const txPageSize = ref(8)
const totalTransactions = ref(0)

// 监听钱包筛选切换
watch(walletFilter, () => {
  txPage.value = 1
  loadTransactions()
})

// 监听信用记录筛选切换
watch(creditFilter, () => {
  creditPage.value = 1
  loadCreditLogs()
})

const handleTxPageChange = (page) => {
  txPage.value = page
  loadTransactions()
}

const handleCreditPageChange = (page) => {
  creditPage.value = page
  loadCreditLogs()
}

// 隐私设置（已关闭）
// const privacySettings = ref({
//   allowViewItems: true,
//   allowMessage: true,
//   showRating: true
// })

// 计算属性
const userInfo = computed(() => userStore.userInfo || {})

// 用户统计数据（基于实际加载的数据）
const userStats = computed(() => ({
  itemCount: itemsTotal.value || 0,
  rentCount: myRenterOrders.value.length || 0,
  favoritesCount: favoritesTotal.value || 0,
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

// 只显示接收到的消息（过滤掉自己发送的消息）
const receivedMessages = computed(() => {
  const uid = userStore.userInfo?.uid
  if (!uid) return []
  return recentMessages.value.filter(msg => msg.receiver_uid === uid)
})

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

// 格式化金额为保留两位小数的字符串
const formatCurrency = (val) => {
  const n = parseFloat(val) || 0
  return n.toFixed(2)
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
    'pending': '待确认',
    'payment_required': '待确认',
    'confirmed': '已确认',
    'active': '进行中',
    'in_progress': '进行中',
    'completed': '已完成',
    'cancelled': '已取消',
    'rejected': '已拒绝'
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

// 计算租赁天数（闭区间，包括开始和结束日）
const calculateRentalDays = (startTime, endTime) => {
  if (!startTime || !endTime) return 0
  const start = new Date(startTime)
  const end = new Date(endTime)
  // 设置为当天零点，确保计算日期差值
  start.setHours(0, 0, 0, 0)
  end.setHours(0, 0, 0, 0)
  const diffTime = end - start
  const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24))
  // 闭区间：如果开始和结束是同一天，也算 1 天
  return diffDays + 1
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
    // 已租出的物品不允许切换状态
    if (item.status === 'rented') {
      ElMessage.warning('该物品正在租借中，无法修改状态')
      return
    }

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
    // 已租出的物品不允许删除
    if (item.status === 'rented') {
      ElMessage.warning('该物品正在租借中，无法删除')
      return
    }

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
      const renterCoin = resp.balances?.renter_coin ?? resp.data?.payment?.renter_coin_after
      if (typeof renterCoin === 'number') {
        userStore.updateUserCoin(renterCoin)
      }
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
    const resp = await orderApi.completeReturn(order.oid)
    console.log('[completeOrder] 订单完成响应:', resp)

    // 更新前端状态
    order.status = 'completed'
    const renterCoin = resp?.balances?.renter_coin
    if (typeof renterCoin === 'number') {
      userStore.updateUserCoin(renterCoin)
    }
    const newCreditScore = resp?.credit_score
    if (typeof newCreditScore === 'number') {
      userStore.updateUserInfo({ credit_score: newCreditScore })
    }
    ElMessage.success('订单已完成，押金已结算退回')

    // 立即且等待刷新用户信息，确保前后端同步
    console.log('[completeOrder] 开始刷新用户信息...')
    try {
      await userStore.refreshUserInfo()
      console.log('[completeOrder] 用户信息刷新成功，当前硬币数:', userStore.userInfo.coin)
    } catch (refreshError) {
      console.error('[completeOrder] 用户信息刷新失败:', refreshError)
    }

    // 刷新交易记录和信用分日志
    loadTransactions()
    loadCreditLogs()
    loadMyOrders()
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
    // 先获取最新订单状态，确保订单已完成
    const orderResponse = await orderApi.getOrderById(order.oid)
    const latestOrder = orderResponse?.data
    console.log('获取的订单信息:', latestOrder)
    if (!latestOrder || latestOrder.status !== 'completed') {
      ElMessage.error('只能评价已完成的订单')
      return
    }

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
    const isRenter = userStore.userInfo.uid === order.renter_uid
    const reviewee_uid = isRenter ? order.owner_uid : order.renter_uid

    // 检查reviewee_uid是否有效
    if (!reviewee_uid) {
      ElMessage.error('无法确定被评价方，请刷新后重试')
      return
    }

    const reviewData = {
      oid: order.oid,
      reviewer_uid: userStore.userInfo.uid,
      reviewee_uid: reviewee_uid,
      rating: rating,
      comment: comment,
      is_anonymous: false
    }

    console.log('提交评价数据:', reviewData)
    const response = await reviewApi.createReview(reviewData)
    console.log('评价API响应:', response)
    if (response && response.status === 'success') {
      ElMessage.success('评价提交成功')
      // Update order status locally
      order.reviewed = true
      // 延迟后刷新数据
      setTimeout(() => {
        loadMyOrders()
      }, 500)
    } else {
      console.error('评价失败，响应:', response)
      ElMessage.error('提交评价失败: ' + (response?.message || '未知错误'))
    }
  } catch (error) {
    if (error === 'cancel') {
      return
    }
    console.error('Review submission error:', error)
    console.log('错误详情:', error.response?.data)
    console.log('错误状态码:', error.response?.status)
    console.log('完整错误对象:', {
      data: error.response?.data,
      status: error.response?.status,
      statusText: error.response?.statusText
    })
    const errorMsg = error.response?.data?.message || error.message || '未知错误'
    ElMessage.error('提交评价失败: ' + errorMsg)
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

const contactRenter = async (order) => {
  try {
    // Send a message to the renter
    const response = await messageApi.sendMessage({
      sender_uid: userStore.userInfo.uid,
      receiver_uid: order.renter_uid,
      content: `Hi, regarding your rental order ${order.oid}, please feel free to contact me if you have any questions.`
    })

    if (response && response.status === 'success') {
      ElMessage.success('已发送消息给租客')
    }

    // Navigate to messages page
    router.push({
      path: '/messages',
      query: {
        userId: order.renter_uid,
        userName: order.renter_name || 'Renter'
      }
    })
  } catch (error) {
    console.error('Failed to contact renter:', error)
    ElMessage.error('发送消息失败')
  }
}

const handleMenuSelect = (index) => {
  activeTab.value = index
  // 更新URL
  router.push({ query: { tab: index } })
}

// 重新加载用户信息（确保获取最新数据）
const refreshUserInfo = async () => {
  try {
    // 调用 userStore 的刷新方法，这样可以确保所有使用 userStore 的地方都同步更新
    await userStore.refreshUserInfo()
    console.log('刷新用户信息成功')
  } catch (error) {
    console.error('刷新用户信息失败:', error)
  }
}

const openCard = (tab) => {
  // 切换到对应的个人中心页面（支持路由参数保持）
  if (tab === 'my-rentals') {
    // 直接跳转到订单页的“我的租赁”标签，避免个人中心路由错误
    router.push('/orders/my-rentals')
    return
  }

  activeTab.value = tab
  router.push({ query: { tab } })
}

// 收藏相关方法
const loadFavorites = async () => {
  try {
    loadingFavorites.value = true
    // 调用收藏API：GET /items/favorites/
    const uid = userStore.userInfo?.uid
    const response = await itemApi.getFavorites(uid, {
      limit: favoritesPageSize.value,
      offset: (favoritesPage.value - 1) * favoritesPageSize.value
    })
    if (response && response.status === 'success') {
      favorites.value = response.data || []
      favoritesTotal.value = response.total || 0
    } else {
      favorites.value = []
      favoritesTotal.value = 0
    }
  } catch (error) {
    console.error('加载收藏失败:', error)
    favorites.value = []
    favoritesTotal.value = 0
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
    const response = await userApi.getRecentMessages?.(uid, {
      limit: messagesPageSize.value,
      offset: (messagesPage.value - 1) * messagesPageSize.value
    }) || { status: 'success', data: [], total: 0 }
    if (response && response.status === 'success') {
      recentMessages.value = response.data || []
      messagesTotal.value = response.total || 0
      // 只计算用户收到的未读消息，不包括自己发送的消息
      unreadMessageCount.value = recentMessages.value.filter(m => !m.is_read && m.receiver_uid === uid).length
    } else {
      recentMessages.value = []
      messagesTotal.value = 0
      unreadMessageCount.value = 0
    }
  } catch (error) {
    console.error('加载消息失败:', error)
    recentMessages.value = []
    messagesTotal.value = 0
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
    const response = await userApi.getTransactionsFromOrders(uid, {
      limit: txPageSize.value,
      offset: (txPage.value - 1) * txPageSize.value,
      type: walletFilter.value === 'all' ? null : walletFilter.value
    })
    if (response && response.status === 'success') {
      transactions.value = response.data || []
      totalTransactions.value = response.total || 0

      // 更新本月统计数据
      if (response.summary) {
        monthlyIncome.value = parseFloat(response.summary.total_income || 0)
        monthlyExpense.value = parseFloat(response.summary.total_expense || 0)
      }
    } else {
      transactions.value = []
      totalTransactions.value = 0
    }
  } catch (error) {
    console.error('加载交易记录失败:', error)
    transactions.value = []
    totalTransactions.value = 0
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

    const res = await userApi.getCreditLogs(uid, {
      limit: creditPageSize.value,
      offset: (creditPage.value - 1) * creditPageSize.value,
      type: creditFilter.value === 'all' ? null : creditFilter.value
    })
    if (res && res.status === 'success') {
      creditLogs.value = res.data || []
      creditTotal.value = res.total || 0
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
    console.log('[DEBUG] 更新邮箱响应:', response)
    console.log('[DEBUG] 响应类型:', typeof response)
    console.log('[DEBUG] 响应内容:', JSON.stringify(response))

    if (response && response.status === 'success') {
      // 更新本地状态
      userStore.updateUserInfo({ email })
      // 重新加载用户信息确保同步
      await refreshUserInfo()
      ElMessage.success('邮箱已更新')
    } else {
      const errorMsg = response?.message || '邮箱更新失败'
      console.error('[ERROR] 更新失败:', errorMsg, '完整响应:', response)
      ElMessage.error(errorMsg)
      throw new Error(errorMsg)
    }
  } catch (error) {
    if (error === 'cancel') return
    console.error('编辑邮箱异常:', error)
    ElMessage.error(error.message || '邮箱更新失败，请重试')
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
    console.log('[DEBUG] 更新手机号响应:', response)
    console.log('[DEBUG] 响应类型:', typeof response)
    console.log('[DEBUG] 响应内容:', JSON.stringify(response))

    if (response && response.status === 'success') {
      // 更新本地状态
      userStore.updateUserInfo({ phone })
      // 重新加载用户信息确保同步
      await refreshUserInfo()
      ElMessage.success('手机号已更新')
    } else {
      const errorMsg = response?.message || '手机号更新失败'
      console.error('[ERROR] 更新失败:', errorMsg, '完整响应:', response)
      ElMessage.error(errorMsg)
      throw new Error(errorMsg)
    }
  } catch (error) {
    if (error === 'cancel') return
    console.error('编辑手机号异常:', error)
    ElMessage.error(error.message || '手机号更新失败，请重试')
  }
}

const editStudentId = async () => {
  try {
    const { value: studentId } = await ElMessageBox.prompt(
      '请输入您的学号:',
      '编辑学号',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        inputType: 'text',
        inputValue: userInfo.value.student_id || '',
        inputValidator: (value) => {
          if (!value) return '请输入学号'
          // 简单的学号格式验证（可根据实际需求调整）
          const studentIdRegex = /^[a-zA-Z0-9]+$/
          if (!studentIdRegex.test(value)) return '学号只能包含字母和数字'
          return true
        }
      }
    )

    // 调用API更新学号
    const response = await userApi.updateUser(userInfo.value.uid, { student_id: studentId })
    console.log('[DEBUG] 更新学号响应:', response)
    console.log('[DEBUG] 响应类型:', typeof response)
    console.log('[DEBUG] 响应内容:', JSON.stringify(response))

    if (response && response.status === 'success') {
      // 更新本地状态
      userStore.updateUserInfo({ student_id: studentId })
      // 重新加载用户信息确保同步
      await refreshUserInfo()
      ElMessage.success('学号已更新')
    } else {
      const errorMsg = response?.message || '学号更新失败'
      console.error('[ERROR] 更新失败:', errorMsg, '完整响应:', response)
      ElMessage.error(errorMsg)
      throw new Error(errorMsg)
    }
  } catch (error) {
    if (error === 'cancel') return
    console.error('编辑学号异常:', error)
    ElMessage.error(error.message || '学号更新失败，请重试')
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

// 隐私设置保存功能（已关闭）
// const savePrivacySettings = async () => {
//   try {
//     // 调用用户API保存隐私设置：POST /users/{uid}/privacy/
//     const response = await userApi.updatePrivacy?.(userInfo.value.uid, privacySettings.value)
//     if (response && response.status === 'success') {
//       ElMessage.success('隐私设置已保存')
//     } else {
//       throw new Error(response?.message || '保存失败')
//     }
//   } catch (error) {
//     console.error('保存隐私设置失败:', error)
//     ElMessage.error('保存失败，请重试')
//   }
// }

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

// 信用记录类型中文转换
const getCreditTypeText = (type) => {
  const typeMap = {
    'penalty': '扣除',
    'reward': '增加',
    'adjustment': '调整',
    'initial': '初始'
  }
  return typeMap[type] || type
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

// 判断是否为系统通知
const isSystemNotification = (message) => {
  return message.message_type === 'notification' ||
         message.message_type === 'arbitration' ||
         message.message_type === 'order' ||
         (message.content && (
           message.content.includes('"type": "system_notification"') ||
           message.content.includes('"type": "arbitration_notification"') ||
           message.content.includes('"type": "order_notification"')
         ))
}


// 解析系统通知数据
const getNotificationData = (content) => {
  try {
    const parsed = JSON.parse(content)
    if (parsed.type === 'system_notification') {
      return {
        title: parsed.title || '系统通知',
        content: parsed.content || '',
        type: parsed.notification_type || 'system',
        priority: parsed.priority || 'normal'
      }
    } else if (parsed.type === 'arbitration_notification') {
      return {
        title: parsed.title || '仲裁通知',
        content: parsed.content || '',
        type: parsed.notification_type || 'arbitration',
        arbitration_id: parsed.arbitration_id,
        order_id: parsed.order_id,
        priority: 'normal'
      }
    } else if (parsed.type === 'order_notification') {
      return {
        title: parsed.title || '订单通知',
        content: parsed.content || '',
        type: parsed.notification_type || 'order',
        order_id: parsed.order_id,
        item_title: parsed.item_title,
        renter_name: parsed.renter_name,
        total_amount: parsed.total_amount,
        priority: 'normal'
      }
    }
  } catch (e) {
    // 解析失败
  }
  return null
}

// 格式化消息内容（处理系统通知）
const formatMessageContent = (message) => {
  // 检查是否为系统通知
  if (isSystemNotification(message)) {
    const notifData = getNotificationData(message.content)
    if (notifData) {
      // 系统通知显示为卡片样式
      const typeColors = {
        'system': '#409EFF',
        'activity': '#67C23A',
        'maintenance': '#E6A23C',
        'security': '#F56C6C',
        'arbitration': '#E6A23C',
        'arbitration_initiated': '#F39C12',
        'arbitration_resolved': '#67C23A'
      }
      const color = typeColors[notifData.type] || typeColors['arbitration']

      // 仲裁通知的特殊处理
      if (notifData.type === 'arbitration' || notifData.type === 'arbitration_initiated' || notifData.type === 'arbitration_resolved') {
        const badgeText = notifData.type === 'arbitration_initiated' ? '仲裁申请' : '仲裁结果'
        const badgeColor = notifData.type === 'arbitration_initiated' ? '#F39C12' : '#67C23A'
        const icon = notifData.type === 'arbitration_initiated' ? '⚠️' : '✅'

        return `<div class="arbitration-notification-card" style="border-left: 4px solid ${color}; padding: 16px; margin: 12px 0; background: #fef9e7; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
          <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
            <div style="display: flex; align-items: center; gap: 8px;">
              <span style="font-size: 20px;">${icon}</span>
              <span style="background: ${badgeColor}; color: white; padding: 4px 12px; border-radius: 16px; font-size: 13px; font-weight: 600;">
                ${badgeText}
              </span>
              <span style="font-weight: 600; color: #303133; font-size: 16px;">${notifData.title}</span>
            </div>
            <span style="font-size: 12px; color: #909399;">${formatTime(message.created_at)}</span>
          </div>
          <div style="color: #606266; line-height: 1.6; margin-bottom: 12px;">${(notifData.content || '').replace(/\n/g, '<br>')}</div>
          <div style="display: flex; gap: 12px; align-items: center;">
            ${notifData.order_id ? `<span style="font-size: 13px; color: #909399;">订单号: #${notifData.order_id}</span>` : ''}
            ${notifData.arbitration_id ? `<span style="font-size: 13px; color: #909399;">仲裁号: #${notifData.arbitration_id}</span>` : ''}
          </div>
        </div>`
      }

      // 订单通知的特殊处理
      if (notifData.type === 'order' || notifData.type === 'order_request') {
        const badgeColor = '#409EFF'
        const icon = '📋'

        return `<div class="order-notification-card" style="border-left: 4px solid ${color}; padding: 16px; margin: 12px 0; background: #ecf5ff; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
          <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
            <div style="display: flex; align-items: center; gap: 8px;">
              <span style="font-size: 20px;">${icon}</span>
              <span style="background: ${badgeColor}; color: white; padding: 4px 12px; border-radius: 16px; font-size: 13px; font-weight: 600;">
                订单申请
              </span>
              <span style="font-weight: 600; color: #303133; font-size: 16px;">${notifData.title}</span>
            </div>
            <span style="font-size: 12px; color: #909399;">${formatTime(message.created_at)}</span>
          </div>
          <div style="color: #606266; line-height: 1.6; margin-bottom: 12px;">${(notifData.content || '').replace(/\n/g, '<br>')}</div>
          <div style="display: flex; gap: 12px; align-items: center; justify-content: space-between;">
            <div style="display: flex; gap: 12px; align-items: center;">
              ${notifData.order_id ? `<span style="font-size: 13px; color: #909399;">订单号: #${notifData.order_id}</span>` : ''}
              ${notifData.total_amount ? `<span style="font-size: 13px; color: #909399;">金额: ${notifData.total_amount} 智享币</span>` : ''}
            </div>
            ${notifData.order_id ? `<a href="/orders/${notifData.order_id}" style="background: #409EFF; color: white; padding: 6px 12px; border-radius: 16px; font-size: 12px; text-decoration: none; font-weight: 600;">查看订单</a>` : ''}
          </div>
        </div>`
      } else {
        // 普通系统通知
        return `<div class="system-notification-card" style="border-left: 4px solid ${color}; padding: 12px; margin: 8px 0; background: #f9f9f9; border-radius: 4px;">
          <div style="font-weight: bold; color: #303133; margin-bottom: 8px;">
            <span style="background: ${color}; color: white; padding: 2px 8px; border-radius: 12px; font-size: 12px; margin-right: 8px;">
              ${notifData.type === 'system' ? '系统' : notifData.type === 'activity' ? '活动' : notifData.type === 'maintenance' ? '维护' : '安全'}
            </span>
            ${notifData.title}
          </div>
          <div style="color: #606266; line-height: 1.5; white-space: pre-wrap;">${notifData.content || ''}</div>
        </div>`
      }
    }
  }

  // 检查是否为卡片消息
  try {
    const parsed = typeof message.content === 'string' ? JSON.parse(message.content) : message.content
    if (parsed && parsed.type === 'card') {
      const card = parsed
      const img = card.data.image || (card.data.image_urls && card.data.image_urls[0]) || ''
      const title = card.data.title || card.data.item_title || (card.data.oid ? ('订单 ' + card.data.oid) : '')
      const desc = card.data.description || ''
      const meta = card.card_type === 'item' ? ('日租: ¥' + (card.data.daily_rent || '-')) : ('状态: ' + (card.data.status || '-') + ' 押金: ¥' + (card.data.deposit || '-') + ' 总计: ¥' + (card.data.total_rent || '-'))

      // 点击跳转：物品详情 / 订单详情
      const itemLink = card.data.iid ? `/items/${card.data.iid}` : '#'
      const orderLink = card.data.oid ? `/orders/${card.data.oid}` : '#'
      const badgeText = card.card_type === 'item' ? '物品' : '订单'
      const badgeColor = card.card_type === 'item' ? '#409EFF' : '#67C23A'
      return `<div class="system-notification-card" style="padding:12px;margin:8px 0;background:#fff;border-radius:8px;border:1px solid #eef3fb;display:flex;align-items:center;gap:12px;max-width:680px;margin-right:auto;">
        <a href="${itemLink}" style="width:110px;flex-shrink:0;display:flex;align-items:center;justify-content:center">
          <img src="${img || '/placeholder.jpg'}" style="width:100%;height:80px;object-fit:cover;border-radius:6px" />
        </a>
        <div style="flex:1">
          <div style="font-weight:600;color:#303133;margin-bottom:6px"><a href="${itemLink}" style="color:inherit;text-decoration:none">${title}</a></div>
          <div style="color:#606266;line-height:1.4;white-space:pre-wrap">${desc}</div>
          <div style="color:#909399;font-size:12px;margin-top:8px">${meta}</div>
        </div>
        <div style="min-width:140px;text-align:right;color:#c0c4cc;font-size:12px">${formatTime(message.created_at)}<div style="margin-top:8px">${card.card_type === 'order' ? `<a href="${orderLink}" style="display:inline-block;padding:6px 10px;border-radius:6px;background:${badgeColor};color:#fff;text-decoration:none">查看订单</a>` : `<a href="${itemLink}" style="display:inline-block;padding:6px 10px;border-radius:6px;background:${badgeColor};color:#fff;text-decoration:none">查看物品</a>`}</div></div>
      </div>`
    }
  } catch (e) {
    // 解析失败，继续走 markdown 渲染
  }

  // 普通消息使用原有的markdown渲染
  return renderMarkdown(message.content)
}


// 获取消息发送者名称
const getMessageSender = (message) => {
  // 优先使用 other_username（这是消息API中提供的对话对方用户名）
  if (message.other_username) {
    return message.other_username
  }

  // 其次使用 sender_name
  if (message.sender_name) {
    return message.sender_name
  }

  // 最后使用 sender_username
  if (message.sender_username) {
    return message.sender_username
  }

  return '用户'
}

onMounted(async () => {
  console.log('=== Profile 页面 onMounted ===')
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

  // 初始化页面数据
  await initializeProfilePage()

  console.log('Profile 页面加载完成')
})

// 每次激活该组件（返回该页面）时都刷新数据
onActivated(async () => {
  console.log('=== Profile 页面 onActivated ===')

  if (!userStore.isLoggedIn) {
    return
  }

  // 刷新用户信息以确保与后端同步
  await refreshUserInfo()

  // 刷新其他关键数据
  await loadTransactions()
  await loadCreditLogs()
  await loadMyOrders()
})

// 初始化页面所有数据
const initializeProfilePage = async () => {
  // 刷新用户信息以确保获取最新的 phone 和 email
  await refreshUserInfo()

  // 从URL获取tab参数
  if (route.query.tab) {
    activeTab.value = route.query.tab
  }

  // 加载所有数据
  loadMyItems()
  loadMyOrders()
  loadFavorites()
  loadRecentMessages()
  loadTransactions()
  loadCreditLogs()
}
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

.wallet-balance-card {
  padding: 18px;
}

.wallet-balance-card.bank-style {
  background: linear-gradient(135deg, #4f93ff, #67c23a);
  color: white;
  border-radius: 10px;
}

.wallet-balance-card .balance-top {
  display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;
}
.wallet-balance-card .balance-label { font-size:14px; opacity:0.95 }
.wallet-balance-card .balance-chip { background: rgba(255,255,255,0.12); padding:4px 8px; border-radius:12px; font-size:12px }
.wallet-balance-card .balance-amount { font-size:24px; font-weight:700; margin-bottom:10px }
.wallet-balance-card .balance-actions { display:flex; gap:8px }

.balance-card-container { padding: 0 }

/* Enhanced bank-style visuals */
.wallet-balance-card.enhanced { padding: 18px 20px; border-radius: 14px; box-shadow: 0 6px 14px rgba(0,0,0,0.06); overflow: hidden; background: linear-gradient(90deg,#5fb0f6 0%, #4fc08a 100%); }
.wallet-balance-card.enhanced .card-top { display:flex; justify-content:space-between; align-items:center; margin-bottom:12px }
.wallet-balance-card.enhanced .card-chip { width:44px; height:28px; background: rgba(255,255,255,0.12); border-radius:4px }
.wallet-balance-card.enhanced .card-brand { font-size:13px; opacity:0.95 }
.wallet-balance-card.enhanced .balance-main { display:flex; flex-direction:column; gap:4px }
.wallet-balance-card.enhanced .balance-amount { font-size:28px; font-weight:800 }
.wallet-balance-card.enhanced .balance-sub { font-size:12px; opacity:0.95 }
.wallet-balance-card.enhanced .card-meta { display:flex; justify-content:space-between; align-items:center; margin-top:14px; gap:12px }
.wallet-balance-card.enhanced .card-number { font-size:12px; opacity:0.95 }
.wallet-balance-card.enhanced .card-actions .el-button { margin-left:8px }
.wallet-balance-card.enhanced .card-footer { margin-top:12px; font-size:12px; opacity:0.95 }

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
  padding: 18px;
  border-radius: 14px;
  color: #fff;
  background: linear-gradient(135deg,#6db8ff 0,#5aa7ff 50%,#3e7ce6 100%);
}
.wallet-balance-card.enhanced .row-top{display:flex;justify-content:space-between;align-items:center}
.wallet-balance-card.enhanced .row-top .id-box{background:rgba(255,255,255,0.12);padding:8px;border-radius:8px;font-size:13px;font-weight:600}
.wallet-balance-card.enhanced .row-top .card-brand{font-weight:600}
.wallet-balance-card.enhanced .row-middle{padding:8px 0}
.wallet-balance-card.enhanced .balance-main{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:84px}
.wallet-balance-card.enhanced .balance-amount{font-size:30px;font-weight:800}
.wallet-balance-card.enhanced .balance-sub{font-size:12px;opacity:0.95;margin-bottom:6px}
.wallet-balance-card.enhanced .row-bottom{display:flex;justify-content:space-between;align-items:center}
.wallet-balance-card.enhanced .net-earn{font-size:13px;opacity:0.95}
.wallet-balance-card.enhanced .card-actions{display:flex;gap:8px}

.stat-card {
  background: #fff;
  border: 1px ;
  border-radius: 8px;
  padding: 20px;
  text-align: center;
  transition: box-shadow 0.18s ease, transform 0.12s ease;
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

/* Inline balance column (no card box) */
.wallet-balance-inline{
  padding: 18px 20px;
  border-radius: 12px;
  color: #fff;
  background: linear-gradient(90deg,#5fb0f6 0%, #4fc08a 100%);
}
.wallet-balance-inline .row-top{display:flex;justify-content:space-between;align-items:center}
.wallet-balance-inline .id-box{background:rgba(255,255,255,0.12);padding:8px;border-radius:8px;font-size:13px;font-weight:600}
.wallet-balance-inline .card-brand{font-weight:600}
.wallet-balance-inline .row-middle{padding:8px 0}
.wallet-balance-inline .balance-main{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:84px}
.wallet-balance-inline .balance-amount{font-size:30px;font-weight:800}
.wallet-balance-inline .balance-sub{font-size:12px;opacity:0.95;margin-bottom:6px}
.wallet-balance-inline .row-bottom{display:flex;justify-content:space-between;align-items:center}
.wallet-balance-inline .net-earn{font-size:13px;opacity:0.95}
.wallet-balance-inline .card-actions{display:flex;gap:8px}

/* Right-side stat card styling */
.wallet-stat-card{
  display:flex;align-items:center;justify-content:space-between;padding:14px;border-radius:12px;gap:12px;background:#fff;box-shadow:0 6px 14px rgba(0,0,0,0.04)
}
.wallet-stat-card .stat-item{flex:1;text-align:center}
.wallet-stat-card .divider-vertical{width:1px;height:48px;background:#f2f2f2;border-radius:2px}
.wallet-stat-card .stat-label{font-size:13px;color:#909399}
.wallet-stat-card .stat-value{font-size:18px;font-weight:700;color:#303133;margin-top:6px}

/* New small stat cards for income/expense */
.wallet-stats-wrapper{display:flex;flex-direction:column;gap:12px;max-width:420px;margin-right:auto}
.small-stat-card{width:50%;min-height: 92px;display:flex;gap:20px;align-items:center;padding:12px;border-radius:12px;color:#fff;box-shadow:0 6px 14px rgba(0,0,0,0.04)}
.small-stat-card .card-left{width:56px;height:56px;border-radius:10px;display:flex;align-items:center;justify-content:center;background:rgba(255,255,255,0.12)}
.small-stat-card .card-icon{font-size:24px;color:#fff}
.small-stat-card .card-right{flex:1}
.small-stat-card .card-label{font-size:13px;opacity:0.95}
.small-stat-card .card-value{font-size:20px;font-weight:800;margin-top:4px}
.small-stat-card .card-note{font-size:12px;color:rgba(255,255,255,0.85);margin-top:6px}
.small-stat-card .muted{opacity:0.85;font-weight:600}
.small-stat-card.income{background:linear-gradient(90deg,#67c23a, #4fc08a)}
.small-stat-card.expense{background:linear-gradient(90deg,#f56c6c, #ff8a65)}

@media (max-width: 720px){
  .wallet-stats-wrapper{flex-direction:column}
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
  width: 60px;
  flex-shrink: 0;
}

.my-item-card .action-btn {
  width: 60px !important;
  margin: 0 !important;
  text-align: center;
  display: block;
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