import axios from 'axios';
import { ElMessage } from 'element-plus';
import { Session } from '/@/utils/storage';

// 配置新建一个 axios 实例（沿用 vue3-teach 的 src/utils/request.ts 写法）
const service = axios.create({
  baseURL: import.meta.env.VITE_API_URL as string,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

// 添加请求拦截器：自动携带 JWT（请求头 AUTH-TOKEN）
service.interceptors.request.use(
  (config) => {
    if (Session.get('token')) {
      config.headers = config.headers || ({} as any);
      (config.headers as any)['AUTH-TOKEN'] = `${Session.get('token')}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// 添加响应拦截器：统一处理业务码与 HTTP 错误
service.interceptors.response.use(
  (response) => {
    const res = response.data;
    if (res && res.code && res.code !== 200) {
      if (res.code === 401 || res.code === 4001) {
        // token 过期或未登录：清空缓存并回到登录页（hash 路由）
        Session.clear();
        if (!window.location.hash.startsWith('#/login')) {
          window.location.hash = '#/login';
        }
        ElMessage.error(res.msg || '你已被登出，请重新登录');
      } else if (res.code === 403 || res.code === 400) {
        ElMessage.error(res.msg || '操作失败');
      } else {
        ElMessage.error(res.msg || '操作失败');
      }
      return Promise.reject(new Error(res.msg || '操作失败'));
    }
    return res;
  },
  (error) => {
    const status = error.response?.status;
    const data = error.response?.data;
    let msg = data?.msg || data?.message || '';
    if (!msg) {
      if (status === 401) msg = '你已被登出，请重新登录';
      else if (status === 403) msg = '权限不足，无法执行该操作';
      else if (status === 404) msg = '请求的资源不存在';
      else if (status === 413) msg = '上传文件过大';
      else if (error.message?.includes('timeout')) msg = '网络超时';
      else if (error.message === 'Network Error') msg = '网络连接错误，请检查后端服务是否启动';
      else msg = '操作失败，请稍后重试';
    }
    if (status === 401 || data?.code === 401) {
      Session.clear();
      if (!window.location.hash.startsWith('#/login')) {
        window.location.hash = '#/login';
      }
    }
    ElMessage.error(msg);
    return Promise.reject(new Error(msg));
  }
);

// 导出 axios 实例
export default service;
