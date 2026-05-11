import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/login/Login.vue'),
    },
    {
      path: '/auth/callback',
      name: 'AuthCallback',
      component: () => import('@/views/login/AuthCallback.vue'),
    },
    {
      path: '/',
      component: () => import('@/layouts/WorkspaceLayout.vue'),
      redirect: '/workspace',
      children: [
        {
          path: 'workspace',
          name: 'Workspace',
          component: () => import('@/views/workspace/Workspace.vue'),
          meta: { title: '工作台' },
        },
        {
          path: 'templates',
          name: 'Templates',
          component: () => import('@/views/templates/TemplateList.vue'),
          meta: { title: '模板库' },
        },
        {
          path: 'charts',
          name: 'Charts',
          component: () => import('@/views/charts/ChartList.vue'),
          meta: { title: '我的图表' },
        },
        {
          path: 'charts/:id',
          name: 'ChartPreview',
          component: () => import('@/views/charts/ChartPreview.vue'),
          meta: { title: '图表预览' },
        },
        {
          path: 'generate/:type',
          name: 'ChartGenerate',
          component: () => import('@/views/charts/ChartGenerate.vue'),
          meta: { title: '生成图表' },
        },
        {
          path: 'profile',
          name: 'Profile',
          component: () => import('@/views/profile/Profile.vue'),
          meta: { title: '个人中心' },
        },
      ],
    },
  ],
})

router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('token')
  if (to.path !== '/login' && to.path !== '/auth/callback' && !token) {
    next('/login')
    return
  }
  next()
})

export default router
