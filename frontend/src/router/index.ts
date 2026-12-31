import { createRouter, createWebHashHistory, RouteRecordRaw } from 'vue-router';
import { ElMessage } from 'element-plus';
import { getToken, hasPerm } from '/@/utils/auth';

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('/@/views/login/index.vue'),
    meta: { title: '登录' },
  },
  {
    path: '/',
    component: () => import('/@/layout/index.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('/@/views/dashboard/index.vue'),
        meta: { title: '首页看板', icon: 'DataBoard', perm: 'dashboard:view' },
      },
      {
        path: 'projects',
        name: 'Projects',
        component: () => import('/@/views/project/index.vue'),
        meta: { title: '科研项目', icon: 'Folder', perm: 'project:list' },
      },
      {
        path: 'projects/:id',
        name: 'ProjectDetail',
        component: () => import('/@/views/project/detail.vue'),
        meta: { title: '项目详情', activeMenu: '/projects', perm: 'project:list' },
      },
      {
        path: 'papers',
        name: 'Papers',
        component: () => import('/@/views/paper/index.vue'),
        meta: { title: '论文管理', icon: 'Document', perm: 'paper:list' },
      },
      {
        path: 'logs',
        name: 'Logs',
        component: () => import('/@/views/log/index.vue'),
        meta: { title: '操作日志', icon: 'Tickets', perm: 'log:list' },
      },
    ],
  },
  { path: '/:pathMatch(.*)*', redirect: '/dashboard' },
];

const router = createRouter({
  history: createWebHashHistory(),
  routes,
});

router.beforeEach((to, _from, next) => {
  const title = (to.meta?.title as string) || '';
  document.title = title ? `${title} - 科研项目管理系统` : '科研项目管理系统';

  const token = getToken();
  if (to.path === '/login') {
    if (token) next('/dashboard');
    else next();
    return;
  }
  if (!token) {
    next({ path: '/login', query: { redirect: to.fullPath } });
    return;
  }
  const perm = to.meta?.perm as string | undefined;
  if (perm && !hasPerm(perm)) {
    ElMessage.warning('当前账号无权访问该页面');
    next('/dashboard');
    return;
  }
  next();
});

export default router;
