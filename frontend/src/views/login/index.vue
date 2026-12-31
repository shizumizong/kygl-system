<template>
  <div class="login-page">
    <div class="bg-blob blob-1"></div>
    <div class="bg-blob blob-2"></div>

    <div class="login-card">
      <section class="brand-panel">
        <div class="brand-top">
          <div class="brand-mark">
            <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
              <path d="M12 3 2 8l10 5 10-5-10-5Z" />
              <path d="M6 10.5V16c0 1.7 2.7 3 6 3s6-1.3 6-3v-5.5" />
              <path d="M22 8v6" />
            </svg>
          </div>
          <span>信息工程学院 · 工程案例</span>
        </div>

        <div class="brand-main">
          <h1>科研项目<br />管理系统</h1>
          <p>Research Project Management Platform</p>
          <div class="feature-list">
            <div class="feature-item">
              <span class="dot"><el-icon><Folder /></el-icon></span>
              <div>
                <b>科研项目全生命周期管理</b>
                <small>立项、经费、进度与结题材料一站式维护</small>
              </div>
            </div>
            <div class="feature-item">
              <span class="dot"><el-icon><Document /></el-icon></span>
              <div>
                <b>项目与论文成果双向关联</b>
                <small>项目详情自动汇总关联论文，代表性成果一目了然</small>
              </div>
            </div>
            <div class="feature-item">
              <span class="dot"><el-icon><DataAnalysis /></el-icon></span>
              <div>
                <b>实时数据看板与可视化分析</b>
                <small>近五年论文趋势、类别分布与负责人排行实时统计</small>
              </div>
            </div>
          </div>
        </div>

        <div class="brand-foot">Vue 3 · Vite · Element Plus · Flask · MySQL · JWT</div>
      </section>

      <section class="form-panel">
        <div class="form-head">
          <h2>欢迎登录</h2>
          <p>请使用系统账号进入科研项目管理工作台</p>
        </div>

        <el-form ref="formRef" :model="form" :rules="rules" size="large" @submit.prevent="onSubmit">
          <el-form-item prop="username">
            <el-input v-model="form.username" placeholder="请输入用户名" clearable autocomplete="off" @keyup.enter="onSubmit">
              <template #prefix>
                <el-icon><User /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          <el-form-item prop="password">
            <el-input
              v-model="form.password"
              :type="showPwd ? 'text' : 'password'"
              placeholder="请输入密码"
              autocomplete="off"
              @keyup.enter="onSubmit"
            >
              <template #prefix>
                <el-icon><Lock /></el-icon>
              </template>
              <template #suffix>
                <el-icon class="pwd-eye" @click="showPwd = !showPwd">
                  <View v-if="!showPwd" />
                  <Hide v-else />
                </el-icon>
              </template>
            </el-input>
          </el-form-item>

          <el-button class="submit-btn" type="primary" :loading="loading" @click="onSubmit">
            {{ loading ? '正在登录...' : '登 录' }}
          </el-button>
        </el-form>

        <div class="demo-box">
          <div class="demo-title">演示账号（点击快速填充）</div>
          <div class="demo-list">
            <button
              v-for="acc in demoAccounts"
              :key="acc.username"
              type="button"
              class="demo-chip"
              @click="fillAccount(acc)"
            >
              <span class="chip-role">{{ acc.role }}</span>
              <span>{{ acc.username }} / {{ acc.password }}</span>
            </button>
          </div>
        </div>

        <div class="form-foot">© 2026 信息工程学院 科研项目管理系统</div>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import type { FormInstance, FormRules } from 'element-plus';
import { login } from '/@/api/auth';
import { setAuth } from '/@/utils/auth';

const router = useRouter();
const route = useRoute();
const formRef = ref<FormInstance>();
const loading = ref(false);
const showPwd = ref(false);

const form = reactive({ username: '', password: '' });

const rules: FormRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
};

const demoAccounts = [
  { role: '管理员', username: 'admin', password: 'admin123' },
  { role: '科研人员', username: 'zhangsan', password: '123456' },
];

function fillAccount(acc: { username: string; password: string }) {
  form.username = acc.username;
  form.password = acc.password;
}

async function onSubmit() {
  if (!formRef.value) return;
  try {
    await formRef.value.validate();
  } catch (e) {
    return;
  }
  loading.value = true;
  try {
    const res: any = await login({ username: form.username.trim(), password: form.password });
    const d = res.data;
    setAuth(d.token, {
      userId: d.user.userId,
      username: d.user.username,
      nickName: d.user.nickName,
      deptName: d.user.deptName,
      roles: d.roles || [],
      roleNames: d.user.roleNames || [],
      permissions: d.permissions || [],
    });
    ElMessage.success('登录成功，欢迎回来');
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/dashboard';
    router.replace(redirect.startsWith('/') ? redirect : '/dashboard');
  } catch (e) {
    // 拦截器已提示错误
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
.login-page {
  position: relative;
  min-height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 28px;
  background: #edf1fa;
  overflow: hidden;
}

.bg-blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(10px);
  opacity: 0.55;
  pointer-events: none;
}

.blob-1 {
  width: 520px;
  height: 520px;
  left: -140px;
  top: -160px;
  background: radial-gradient(circle, #cfd9ff 0%, rgba(207, 217, 255, 0) 70%);
}

.blob-2 {
  width: 560px;
  height: 560px;
  right: -180px;
  bottom: -220px;
  background: radial-gradient(circle, #d7e6ff 0%, rgba(215, 230, 255, 0) 70%);
}

.login-card {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 980px;
  min-height: 580px;
  display: flex;
  border-radius: 24px;
  overflow: hidden;
  background: #ffffff;
  box-shadow: 0 30px 70px rgba(23, 43, 99, 0.16);
}

/* 左侧品牌区 */
.brand-panel {
  width: 47%;
  padding: 36px 38px 30px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  color: #fff;
  background:
    radial-gradient(420px 300px at 85% 8%, rgba(120, 145, 255, 0.5), transparent 62%),
    radial-gradient(360px 360px at 0% 100%, rgba(64, 196, 255, 0.26), transparent 60%),
    linear-gradient(150deg, #17275a 0%, #243f9e 52%, #3556e8 100%);
}

.brand-top {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 12px;
  letter-spacing: 0.6px;
  color: #c9d5ff;
}

.brand-mark {
  width: 42px;
  height: 42px;
  border-radius: 13px;
  display: grid;
  place-items: center;
  background: rgba(255, 255, 255, 0.14);
  border: 1px solid rgba(255, 255, 255, 0.24);
  backdrop-filter: blur(6px);
}

.brand-main h1 {
  margin: 0;
  font-size: 38px;
  line-height: 1.25;
  letter-spacing: 1px;
  font-weight: 800;
}

.brand-main > p {
  margin: 12px 0 30px;
  font-size: 12px;
  letter-spacing: 1.4px;
  color: #a9bcff;
  text-transform: uppercase;
}

.feature-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.feature-item {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.feature-item .dot {
  width: 34px;
  height: 34px;
  flex-shrink: 0;
  border-radius: 10px;
  display: grid;
  place-items: center;
  background: rgba(255, 255, 255, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.18);
  color: #dfe6ff;
  font-size: 16px;
}

.feature-item b {
  display: block;
  font-size: 13.5px;
  font-weight: 600;
  color: #ffffff;
}

.feature-item small {
  display: block;
  margin-top: 3px;
  font-size: 12px;
  color: #b5c4f5;
  line-height: 1.5;
}

.brand-foot {
  font-size: 11px;
  letter-spacing: 0.4px;
  color: #9db0ea;
}

/* 右侧表单区 */
.form-panel {
  flex: 1;
  padding: 54px 52px 30px;
  display: flex;
  flex-direction: column;
}

.form-head h2 {
  margin: 0;
  font-size: 26px;
  font-weight: 700;
  color: var(--ink);
}

.form-head p {
  margin: 8px 0 30px;
  font-size: 13px;
  color: var(--ink-3);
}

.form-panel :deep(.el-input__wrapper) {
  padding: 4px 14px;
  border-radius: 11px;
  box-shadow: 0 0 0 1px #dfe5f2 inset;
  background: #fbfcff;
}

.form-panel :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 1.5px var(--primary) inset;
  background: #fff;
}

.form-panel :deep(.el-input__inner) {
  height: 42px;
}

.pwd-eye {
  cursor: pointer;
  color: #98a4bf;
}

.submit-btn {
  width: 100%;
  height: 46px;
  margin-top: 6px;
  border-radius: 11px;
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 2px;
}

.demo-box {
  margin-top: 26px;
  padding: 14px 16px;
  border-radius: 12px;
  background: #f6f8fd;
  border: 1px dashed #dbe2f2;
}

.demo-title {
  font-size: 12px;
  color: var(--ink-3);
  margin-bottom: 9px;
}

.demo-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.demo-chip {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 5px 10px;
  border-radius: 8px;
  border: 1px solid #dde4f4;
  background: #fff;
  font-size: 12px;
  color: #4a5878;
  cursor: pointer;
  transition: all 0.16s ease;
}

.demo-chip:hover {
  border-color: var(--primary);
  color: var(--primary);
  box-shadow: 0 4px 10px rgba(53, 86, 232, 0.12);
}

.chip-role {
  padding: 1px 6px;
  border-radius: 5px;
  background: var(--primary-soft);
  color: var(--primary);
  font-size: 11px;
  font-weight: 600;
}

.form-foot {
  margin-top: auto;
  padding-top: 22px;
  text-align: center;
  font-size: 11.5px;
  color: #a7b0c5;
}

@media (max-width: 860px) {
  .login-card {
    max-width: 460px;
  }
  .brand-panel {
    display: none;
  }
  .form-panel {
    padding: 38px 30px 26px;
  }
}
</style>
