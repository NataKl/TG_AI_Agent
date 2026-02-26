@echo off
cd /d "%~dp0"
echo ============================================================
echo           Просмотр логов AI-агента
echo ============================================================
echo.
echo Выберите действие:
echo   1 - Просмотреть последние 50 строк (agent.log)
echo   2 - Просмотреть все логи (agent.log)
echo   3 - Найти ошибки (ERROR)
echo   4 - Очистить логи
echo   5 - Выход
echo.
set /p choice="Ваш выбор (1-5): "

if "%choice%"=="1" (
    powershell -Command "Get-Content agent_logs/agent.log -Tail 50"
    pause
) else if "%choice%"=="2" (
    type agent_logs\agent.log
    pause
) else if "%choice%"=="3" (
    powershell -Command "Select-String -Path agent_logs/agent.log -Pattern 'ERROR'"
    pause
) else if "%choice%"=="4" (
    del /Q agent_logs\*.log 2>nul
    echo Логи очищены!
    pause
) else if "%choice%"=="5" (
    exit
)
