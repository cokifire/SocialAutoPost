@echo off
setlocal enabledelayedexpansion

REM 设置UTF-8编码并检查是否成功
chcp 65001 >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 当前系统不支持UTF-8编码，请确保Windows版本支持此功能。
    pause
    exit /b 1
)

REM 定义路径变量以提高可维护性
set "AUTOPOST_PATH=E:\Administrator\OneDrive\project\AutoPost"


echo 正在切换到AutoPost目录...
cd /d "%AUTOPOST_PATH%"

echo [DEBUG] 当前工作目录: %cd%
echo 正在运行.........
python web_ui_flask.py
if %errorlevel% neq 0 (
    echo 脚本运行出错，错误代码: %errorlevel%
    pause
    exit /b %errorlevel%
)

