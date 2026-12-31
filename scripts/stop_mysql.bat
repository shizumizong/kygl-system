@echo off
rem 停止本地 MySQL（仅停止本工作区的 mysqld 进程）
taskkill /F /IM mysqld.exe >nul 2>&1
echo MySQL 已停止
