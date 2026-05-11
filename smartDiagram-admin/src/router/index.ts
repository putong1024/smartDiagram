import { createRouter, createWebHistory } from 'vue-router'
import { ADMIN_TOKEN_KEY } from '@/constants/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/login/Login.vue'),
    },
    {
      path: '/',
      component: () => import('@/layouts/AdminLayout.vue'),
      redirect: '/dashboard',
      children: [
        {
          path: 'dashboard',
          name: 'Dashboard',
          component: () => import('@/views/dashboard/Dashboard.vue'),
          meta: { title: '仪表盘' },
        },
        {
          path: 'templates',
          name: 'Templates',
          component: () => import('@/views/templates/TemplateList.vue'),
          meta: { title: '模板管理' },
        },
        {
          path: 'users',
          name: 'Users',
          component: () => import('@/views/users/UserList.vue'),
          meta: { title: '用户管理' },
        },
        {
          path: 'assets',
          name: 'Assets',
          component: () => import('@/views/assets/AssetList.vue'),
          meta: { title: '图表资产' },
        },
        {
          path: 'settings',
          name: 'Settings',
          component: () => import('@/views/settings/SystemSettings.vue'),
          meta: { title: '系统配置' },
        },
      ],
    },
  ],
})

router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem(ADMIN_TOKEN_KEY)
  if (to.path !== '/login' && !token) {
    next('/login')
    return
  }
  next()
})

export default router
