@echo off
chcp 65001 >nul
title Zapret Manager
echo Запуск Zapret Manager...
cd /d "%~dp0"
python main.py
pause