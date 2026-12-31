@echo off
chcp 65001 >nul
rem 启动 Vue3 前端开发服务器（端口 5173，/api 代理到 5000）
cd /d "%~dp0..\frontend"
npm run dev
