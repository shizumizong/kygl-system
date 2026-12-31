<template>
  <div class="layout" :class="{ collapsed }">
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-mark">
          <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 3 2 8l10 5 10-5-10-5Z" />
            <path d="M6 10.5V16c0 1.7 2.7 3 6 3s6-1.3 6-3v-5.5" />
            <path d="M22 8v6" />
          </svg>
        </div>
        <div class="brand-text" v-show="!collapsed">
          <b>科研项目管理系统</b>
          <span>RESEARCH MANAGEMENT</span>
        </div>
      </div>

      <div class="menu-label" v-show="!collapsed">工作台</div>
      <nav class="menu">
        <router-link
          v-for="m in menus"
          :key="m.path"
          :to="m.path"
          class="menu-item"
          :class="{ active: isActive(m.path) }"
          :title="collapsed ? m.title : ''"
        >
          <el-icon :size="18"><component :is="m.icon" /></el-icon>
          <span v-show="!collapsed">{{ m.title }}</span>
          <i v-if="isActive(m.path)" class="active-bar"></i>
        </router-link>
      </nav>

      <div class="sidebar-foot" v-show="!collapsed">
        <div class="foot-card">
          <div class="foot-title">当前身份</div>
          <div class="foot-role">{{ roleLabel }}</div>
          <div class="foot-desc">{{ user?.deptName || '信息工程学院' }}</div>
        </div>
        <div class="copyright">© 2026 科研项目管理系统 v1.0</div>
      </div>
    </aside>

    <div class="main">
      <header class="topbar">
        <div class="top-left">
          <button class="icon-btn" @click="collapsed = !collapsed" :title="collapsed ? '展开菜单' : '收起菜单'">
            <el-icon :size="18"><Expand v-if="collapsed" /><Fold v-else /></el-icon>
          </button>
          <div class="crumbs">
            <span>科研项目管理系统</span>
            <em>/</em>
            <b>{{ currentTitle }}</b>
          </div>
        </div>
        <div class="top-right">
          <el-tooltip content="刷新当前页面" placement="bottom">
            <button class="icon-btn" @click="reload">
              <el-icon :size="17"><Refresh /></el-icon>
            </button>
          </el-tooltip>
          <span class="divider"></span>
          <el-dropdown trigger="click" @command="onCommand">
            <div class="user-trigger">
              <span class="avatar">{{ initial }}</span>
              <span class="u-text">
                <b>{{ user?.nickName || user?.username || '未登录' }}</b>
                <small>{{ roleLabel }} · {{ user?.deptName || '信息工程学院' }}</small>
              </span>
              <el-icon class="arrow"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item disabled>账号：{{ user?.username }}</el-dropdown-item>
                <el-dropdown-item disabled>角色：{{ roleLabel }}</el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>

      <main class="content">
        <router-view v-slot="{ Component }">
          <transition name="fade-slide" mode="out-in">
            <component :is="Component" :key="route.fullPath" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage, ElMessageBox } from 'element-plus';
import { getUser, hasPerm, clearAuth } from '/@/utils/auth';
import { logout } from '/@/api/auth';

const route = useRoute();
const router = useRouter();
const collapsed = ref(false);
const user = ref(getUser());

const allMenus = [
  { path: '/dashboard', title: '首页看板', icon: 'DataBoard', perm: 'dashboard:view' },
  { path: '/projects', title: '科研项目', icon: 'Folder', perm: 'project:list' },
  { path: '/papers', title: '论文管理', icon: 'Document', perm: 'paper:list' },
  { path: '/logs', title: '操作日志', icon: 'Tickets', perm: 'log:list' },
];

const menus = computed(() => allMenus.filter((m) => hasPerm(m.perm)));
const currentTitle = computed(() => (route.meta?.title as string) || '首页看板');
const initial = computed(() => {
  const name = user.value?.nickName || user.value?.username || 'U';
  return name.slice(0, 1).toUpperCase();
});
const roleLabel = computed(() => {
  const roles = user.value?.roles || [];
  if (roles.includes('admin')) return '超级管理员';
  return '科研人员';
});

function isActive(path: string) {
  const active = (route.meta?.activeMenu as string) || route.path;
  return active === path || active.startsWith(path + '/');
}

function reload() {
  router.go(0);
}

async function onCommand(cmd: string) {
  if (cmd !== 'logout') return;
  try {
    await ElMessageBox.confirm('确定要退出当前账号吗？', '退出登录', {
      type: 'warning',
      confirmButtonText: '退出',
      cancelButtonText: '取消',
    });
  } catch (e) {
    return;
  }
  try {
    await logout();
  } catch (e) {
    // 忽略退出接口异常，仍清理本地登录态
  }
  clearAuth();
  ElMessage.success('已安全退出');
  router.replace('/login');
}
</script>

<style scoped>
.layout {
  display: flex;
  height: 100%;
  background: var(--bg);
}

/* 侧边栏 */
.sidebar {
  width: 236px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  background: linear-gradient(180deg, #101c3a 0%, #162a54 55%, #14244a 100%);
  color: #cbd5ec;
  transition: width 0.22s ease;
  position: relative;
  z-index: 5;
  overflow: hidden;
}

.layout.collapsed .sidebar {
  width: 78px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 22px 18px 20px;
  white-space: nowrap;
}

.brand-mark {
  width: 40px;
  height: 40px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  border-radius: 12px;
  background: linear-gradient(135deg, #5b7cff, #3556e8);
  color: #fff;
  box-shadow: 0 8px 18px rgba(53, 86, 232, 0.35);
}

.brand-text {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
}

.brand-text b {
  font-size: 16px;
  color: #ffffff;
  letter-spacing: 0.5px;
}

.brand-text span {
  margin-top: 4px;
  font-size: 9.5px;
  letter-spacing: 1.6px;
  color: #7f90b8;
}

.menu-label {
  padding: 8px 22px 8px;
  font-size: 11px;
  letter-spacing: 1.4px;
  color: #66779f;
}

.menu {
  flex: 1;
  padding: 2px 12px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.menu-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 11px;
  height: 44px;
  padding: 0 14px;
  border-radius: 10px;
  color: #aebbd8;
  font-size: 14px;
  transition: background 0.18s ease, color 0.18s ease;
  white-space: nowrap;
}

.layout.collapsed .menu-item {
  justify-content: center;
  padding: 0;
}

.menu-item:hover {
  background: rgba(255, 255, 255, 0.07);
  color: #ffffff;
}

.menu-item.active {
  background: linear-gradient(90deg, rgba(91, 124, 255, 0.9), rgba(53, 86, 232, 0.85));
  color: #fff;
  box-shadow: 0 8px 18px rgba(24, 44, 100, 0.35);
}

.active-bar {
  position: absolute;
  right: 10px;
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #ffffff;
}

.sidebar-foot {
  padding: 14px 14px 18px;
}

.foot-card {
  border-radius: 12px;
  padding: 12px 14px;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.foot-title {
  font-size: 11px;
  color: #7f90b8;
  letter-spacing: 1px;
}

.foot-role {
  margin-top: 5px;
  font-size: 14px;
  font-weight: 600;
  color: #ffffff;
}

.foot-desc {
  margin-top: 2px;
  font-size: 12px;
  color: #9fb0d4;
}

.copyright {
  margin-top: 12px;
  text-align: center;
  font-size: 10.5px;
  color: #5e6f96;
}

/* 主区域 */
.main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.topbar {
  height: 64px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 26px;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--line);
}

.top-left {
  display: flex;
  align-items: center;
  gap: 14px;
}

.icon-btn {
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  border-radius: 10px;
  border: 1px solid transparent;
  background: transparent;
  color: #5b6785;
  cursor: pointer;
  transition: all 0.18s ease;
}

.icon-btn:hover {
  background: var(--primary-soft);
  color: var(--primary);
}

.crumbs {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: var(--ink-3);
}

.crumbs em {
  font-style: normal;
  color: #c3cade;
}

.crumbs b {
  font-weight: 600;
  color: var(--ink);
}

.top-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.divider {
  width: 1px;
  height: 22px;
  background: var(--line);
  margin: 0 6px;
}

.user-trigger {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 5px 8px 5px 6px;
  border-radius: 12px;
  cursor: pointer;
  transition: background 0.18s ease;
  outline: none;
}

.user-trigger:hover {
  background: #f4f6fc;
}

.avatar {
  width: 36px;
  height: 36px;
  border-radius: 11px;
  display: grid;
  place-items: center;
  font-weight: 700;
  color: #fff;
  background: linear-gradient(135deg, #5b7cff, #3556e8);
  box-shadow: 0 4px 10px rgba(53, 86, 232, 0.25);
}

.u-text {
  display: flex;
  flex-direction: column;
  line-height: 1.25;
}

.u-text b {
  font-size: 13px;
  color: var(--ink);
}

.u-text small {
  font-size: 11px;
  color: var(--ink-3);
}

.arrow {
  color: var(--ink-3);
  font-size: 12px;
}

.content {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 22px 26px 30px;
}

/* 路由切换动画 */
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: opacity 0.18s ease, transform 0.18s ease;
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(8px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}

@media (max-width: 900px) {
  .sidebar {
    width: 78px;
  }
  .brand-text,
  .menu-label,
  .sidebar-foot {
    display: none !important;
  }
  .menu-item {
    justify-content: center;
    padding: 0;
  }
  .menu-item span {
    display: none;
  }
  .content {
    padding: 16px;
  }
  .crumbs span,
  .crumbs em {
    display: none;
  }
  .u-text {
    display: none;
  }
}
</style>
