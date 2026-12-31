/**
 * vite 总配置文件（沿用 vue3-teach 的配置方式：从 .env 读取端口，接口地址由 VITE_API_URL 注入）
 */
import { defineConfig, loadEnv } from 'vite';
import vue from '@vitejs/plugin-vue';
import { resolve } from 'path';

const pathResolve = (dir: string): string => resolve(__dirname, '.', dir);

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd());
  const { VITE_PORT, VITE_OPEN } = env;

  return {
    plugins: [vue()],
    resolve: {
      alias: {
        '/@': pathResolve('src'),
        '@': pathResolve('src'),
      },
    },
    server: {
      host: '127.0.0.1',
      port: Number(VITE_PORT) || 5173,
      open: VITE_OPEN === 'true',
      proxy: {
        // 开发环境代理：/api -> Flask 后端
        '/api': {
          target: 'http://127.0.0.1:5000',
          changeOrigin: true,
        },
      },
    },
    build: {
      outDir: 'dist',
      chunkSizeWarningLimit: 1600,
    },
  };
});
