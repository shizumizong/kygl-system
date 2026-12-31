@echo off
chcp 65001 >nul
rem 初始化/重置数据库：建表 + 基础数据 + 演示数据
cd /d "%~dp0..\backend"
..\.venv\Scripts\python.exe manage.py reset --demo
pause
