import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  // 用户端路由
  {
    path: '/',
    name: 'Index',
    component: () => import('@/views/user/Index.vue')
  },
  {
    path: '/data-browse',
    name: 'DataBrowse',
    component: () => import('@/views/user/DataBrowse.vue')
  },
  {
    path: '/crisis-alert',
    name: 'CrisisAlert',
    component: () => import('@/views/user/CrisisAlert.vue')
  },
  {
    path: '/simulation',
    name: 'Simulation',
    component: () => import('@/views/user/Simulation.vue')
  },
  {
    path: '/history-replay',
    name: 'HistoryReplay',
    component: () => import('@/views/user/HistoryReplay.vue')
  },
  {
    path: '/knowledge',
    name: 'Knowledge',
    component: () => import('@/views/user/Knowledge.vue')
  },
  {
    path: '/knowledge/:id',
    name: 'KnowledgeDetail',
    component: () => import('@/views/user/KnowledgeDetail.vue')
  },
  // 管理端路由
  {
    path: '/admin',
    name: 'AdminLogin',
    component: () => import('@/views/admin/Login.vue')
  },
  {
    path: '/admin/layout',
    name: 'AdminLayout',
    component: () => import('@/views/admin/Layout.vue'),
    meta: { requiresAdmin: true },
    children: [
      {
        path: '',
        redirect: '/admin/layout/dashboard'
      },
      {
        path: 'dashboard',
        name: 'AdminDashboard',
        component: () => import('@/views/admin/Dashboard.vue')
      },
      {
        path: 'datasource',
        name: 'AdminDataSource',
        component: () => import('@/views/admin/DataSource.vue')
      },
      {
        path: 'knowledge',
        name: 'AdminKnowledgeManage',
        component: () => import('@/views/admin/KnowledgeManage.vue')
      },
      {
        path: 'knowledge/edit/:id?',
        name: 'AdminKnowledgeEdit',
        component: () => import('@/views/admin/KnowledgeEdit.vue')
      },
      {
        path: 'model',
        name: 'AdminModelManage',
        component: () => import('@/views/admin/ModelManage.vue')
      },
      {
        path: 'config',
        name: 'AdminSystemConfig',
        component: () => import('@/views/admin/SystemConfig.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  if (to.matched.some(record => record.meta.requiresAdmin)) {
    const token = sessionStorage.getItem('admin_token')
    if (token) {
      next()
    } else {
      next({
        name: 'AdminLogin',
        query: { redirect: to.fullPath }
      })
    }
  } else {
    next()
  }
})

export default router
