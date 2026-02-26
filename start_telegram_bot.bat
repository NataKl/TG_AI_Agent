@echo off
cd /d "%~dp0"
echo ============================================================
echo           Запуск Telegram бота AI-агента
echo ============================================================
echo.
call venv\Scripts\activate.bat
python agent/telegram_bot.py
pause
