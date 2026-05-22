import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue')
  },
  {
    path: '/',
    component: () => import('@/components/Layout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '工作台', breadcrumb: ['工作台', '首页'] }
      },
      {
        path: 'projects',
        name: 'Projects',
        component: () => import('@/views/Projects.vue'),
        meta: { title: '项目管理', breadcrumb: ['工作台', '项目管理'] }
      },
      {
        path: 'modules',
        name: 'Modules',
        component: () => import('@/views/Modules.vue'),
        meta: { title: '模块管理', breadcrumb: ['工作台', '模块管理'] }
      },
      {
        path: 'testcases',
        name: 'TestCases',
        component: () => import('@/views/TestCases.vue'),
        meta: { title: '测试用例', breadcrumb: ['工作台', '测试用例'] }
      },
      {
        path: 'executions',
        name: 'Executions',
        component: () => import('@/views/Executions.vue'),
        meta: { title: '执行记录', breadcrumb: ['工作台', '执行记录'] }
      },
      {
        path: 'executions/:id',
        name: 'ExecutionDetail',
        component: () => import('@/views/ExecutionDetail.vue'),
        meta: { title: '执行详情', breadcrumb: ['工作台', '执行记录', '执行详情'] }
      },
      {
        path: 'defects',
        name: 'Defects',
        component: () => import('@/views/Defects.vue'),
        meta: { title: '缺陷管理', breadcrumb: ['工作台', '缺陷管理'] }
      },
      {
        path: 'defects/:id',
        name: 'DefectDetail',
        component: () => import('@/views/DefectDetail.vue'),
        meta: { title: '缺陷详情', breadcrumb: ['工作台', '缺陷管理', '缺陷详情'] }
      },
      {
        path: 'statistics',
        name: 'Statistics',
        component: () => import('@/views/Statistics.vue'),
        meta: { title: '统计报表', breadcrumb: ['工作台', '统计报表'] }
      },
      {
        path: 'settings',
        name: 'Settings',
        component: () => import('@/views/Settings.vue'),
        meta: { title: '系统设置', breadcrumb: ['工作台', '系统设置'] }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation guard
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (to.path !== '/login' && !token) {
    next('/login')
  } else {
    next()
  }
})

export default router
