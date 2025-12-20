import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Layout',
    component: () => import('@/views/Layout/index.vue'),
    redirect: '/home',
    children: [
      {
        path: '/home',
        name: 'Home',
        component: () => import('@/views/Home/safe.vue'),
        meta: {
          title: '首页',
          icon: 'House'
        }
      },
      {
        path: '/items',
        name: 'Items',
        component: () => import('@/views/Items/index.vue'),
        meta: {
          title: '物品列表',
          icon: 'Goods'
        }
      },
      {
        path: '/items/:id',
        name: 'ItemDetail',
        component: () => import('@/views/ItemDetail/index.vue'),
        meta: {
          title: '物品详情',
          hidden: true
        }
      },
      {
        path: '/orders',
        name: 'Orders',
        redirect: '/orders/my-rentals',
        meta: {
          title: '订单管理',
          icon: 'Document'
        },
        children: [
          {
            path: 'my-rentals',
            name: 'MyRentals',
            component: () => import('@/views/Orders/index.vue'),
            meta: {
              title: '我的租赁',
              tab: 'my-rentals'
            }
          },
          {
            path: 'my-leases',
            name: 'MyLeases',
            component: () => import('@/views/Orders/index.vue'),
            meta: {
              title: '我的出租',
              tab: 'my-leases'
            }
          },
          {
            path: 'rental-requests',
            name: 'RentalRequests',
            component: () => import('@/views/Orders/index.vue'),
            meta: {
              title: '收到的申请',
              tab: 'rental-requests'
            }
          }
        ]
      },
      {
        path: '/orders/:oid',
        name: 'OrderDetail',
        component: () => import('@/views/Orders/OrderDetail.vue'),
        meta: {
          title: '订单详情',
          hidden: true
        }
      },
      {
        path: '/orders/:oid/pay',
        name: 'OrderPay',
        component: () => import('@/views/Orders/Pay.vue'),
        meta: {
          title: '订单支付',
          hidden: true
        }
      },
      {
        path: '/test-upload',
        name: 'TestUpload',
        component: () => import('@/views/TestUpload.vue'),
        meta: {
          title: '图片上传测试',
          icon: 'Upload',
          hidden: false  // 设为 false 让它显示在菜单中，方便测试
        }
      },
      {
        path: '/messages',
        name: 'Messages',
        component: () => import('@/views/Messages/index.vue'),
        meta: {
          title: '消息中心',
          icon: 'ChatLineRound'
        }
      },
      {
        path: '/profile',
        name: 'Profile',
        component: () => import('@/views/Profile/index.vue'),
        meta: {
          title: '个人中心',
          icon: 'User'
        }
      },
      {
        path: '/my-items',
        name: 'MyItems',
        component: () => import('@/views/Profile/MyItems.vue'),
        meta: {
          title: '我的物品',
          icon: 'Box'
        }
      },
      {
        path: '/publish',
        name: 'Publish',
        component: () => import('@/views/Publish/index.vue'),
        meta: {
          title: '发布物品',
          icon: 'Plus'
        }
      },
      {
        path: '/test/upload',
        name: 'TestUpload',
        component: () => import('@/views/Test/ImageUpload.vue'),
        meta: {
          title: '图片上传测试',
          hidden: true
        }
      },
      {
        path: '/admin/notifications',
        name: 'AdminNotifications',
        component: () => import('@/views/Admin/NotificationPublish.vue'),
        meta: {
          title: '发布通知',
          hidden: true,
          requiresAuth: true,
          requiresAdmin: true
        }
      },
      {
        path: '/admin/arbitrations',
        name: 'AdminArbitrations',
        component: () => import('@/views/Admin/ArbitrationManagement.vue'),
        meta: {
          title: '处理仲裁',
          hidden: true,
          requiresAuth: true,
          requiresAdmin: true
        }
      }
      ,{
        path: '/admin/users',
        name: 'AdminUsers',
        component: () => import('@/views/Admin/UserManagement.vue'),
        meta: {
          title: '用户管理',
          hidden: true,
          requiresAuth: true,
          requiresAdmin: true
        }
      },
      {
        path: '/admin/items',
        name: 'AdminItems',
        component: () => import('@/views/Admin/ItemManagement.vue'),
        meta: {
          title: '物品管理',
          hidden: true,
          requiresAuth: true,
          requiresAdmin: true
        }
      }
    ]
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login/index.vue'),
    meta: {
      title: '登录',
      hidden: true
    }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register/index.vue'),
    meta: {
      title: '注册',
      hidden: true
    }
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/Error/404.vue'),
    meta: {
      title: '页面不存在',
      hidden: true
    }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    } else {
      return { top: 0 }
    }
  }
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 设置页面标题
  if (to.meta.title) {
    document.title = `${to.meta.title} - 智享北航`
  }

  // 这里可以添加权限验证逻辑
  next()
})

export default router