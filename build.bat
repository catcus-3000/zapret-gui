@echo off
chcp 65001 >nul
title Сборка Zapret GUI
cd /d "%~dp0"

echo Устанавливаю зависимости...
pip install customtkinter pystray Pillow

echo.
echo Собираю ZapretGUI.exe...
echo.

set ICONFLAG=
if exist "assets\icon.ico" set ICONFLAG=--icon "assets\icon.ico"

python -m PyInstaller --noconfirm --onefile --windowed --uac-admin --name ZapretGUI %ICONFLAG% --add-data "assets;assets" main.py

if exist "dist\ZapretGUI.exe" (
    copy /Y "dist\ZapretGUI.exe" "%~dp0ZapretGUI.exe" >nul
    echo.
    echo ============================================
    echo ГОТОВО! ZapretGUI.exe создан.
    echo ============================================
) else (
    echo.
    echo ============================================
    echo ОШИБКА СБОРКИ - посмотри текст выше.
    echo ============================================
)
pause