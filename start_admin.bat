@echo off
chcp 65001 >nul
title Zapret Manager (Admin)

:: Проверка прав администратора
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo Запрос прав администратора...
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

:: Если права есть — запускаем приложение
cd /d "%~dp0"
python main.py
pause