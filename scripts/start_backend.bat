@echo off
chcp 65001 >nul
rem 启动 Flask 后端（端口 5000）
cd /d "%~dp0..\backend"
..\.venv\Scripts\python.exe wsgi.py
