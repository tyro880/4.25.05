import { createRouter, createWebHistory } from 'vue-router'
import { ElMessage } from 'element-plus'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/Register.vue'),
    meta: { title: '注册' }
  },
  {
    path: '/',
    component: () => import('../views/user/UserLayout.vue'),
    redirect: '/map',
    children: [
      {
        path: 'map',
        name: 'Map',
        component: () => import('../views/user/Map.vue'),
        meta: { title: '地图找车' }
      },
      {
        path: 'ride',
        name: 'Ride',
        component: () => import('../views/user/Ride.vue'),
        meta: { title: '扫码用车' }
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('../views/user/Profile.vue'),
        meta: { title: '个人中心' }
      }
    ]
  },
  {
    path: '/admin',
    component: () => import('../views/admin/AdminLayout.vue'),
    redirect: '/admin/bikes',
    children: [
      {
        path: 'bikes',
        name: 'AdminBikes',
        component: () => import('../views/admin/BikeManagement.vue'),
        meta: { title: '车辆管理', requiresAdmin: true }
      },
      {
        path: 'orders',
        name: 'AdminOrders',
        component: () => import('../views/admin/OrderManagement.vue'),
        meta: { title: '订单管理', requiresAdmin: true }
      },
      {
        path: 'users',
        name: 'AdminUsers',
        component: () => import('../views/admin/UserManagement.vue'),
        meta: { title: '用户管理', requiresAdmin: true }
      },
      {
        path: 'repair-tickets',
        name: 'AdminRepairTickets',
        component: () => import('../views/admin/RepairTicketManagement.vue'),
        meta: { title: '报修工单', requiresAdmin: true }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 共享自行车` : '共享自行车管理系统'
  
  const user = JSON.parse(localStorage.getItem('user') || 'null')
  
  const publicPaths = ['/login', '/register']
  if (!publicPaths.includes(to.path) && !user) {
    ElMessage.warning('请先登录')
    next('/login')
    return
  }
  
  if (to.meta.requiresAdmin && user && !user.is_admin) {
    ElMessage.error('无权限访问')
    next('/')
    return
  }
  
  next()
})

export default router
