@echo off
chcp 65001 >nul
rem 启动本地 MySQL（端口 3306，工作区独立实例）
cd /d "%~dp0..\tools"
start "" /b "%~dp0..\tools\mysql-8.0.46-winx64\bin\mysqld.exe" --defaults-file="%~dp0..\tools\my.ini" --console
echo MySQL 启动中... 端口 3306，数据目录 tools\mysql-data
timeout /t 2 >nul
