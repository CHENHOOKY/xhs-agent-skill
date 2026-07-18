@echo off
REM === 小红书 Agent - Chrome 启动脚本 ===
REM 关闭现有 Chrome，然后以加载 XHS Bridge 扩展的方式重新打开

set EXT_PATH=C:\Users\HOOKY\Documents\Codex\2026-07-18\new-chat\xhs-agent\extension
set CHROME=C:\Program Files\Google\Chrome\Application\chrome.exe

echo 正在关闭 Chrome...
taskkill /F /IM chrome.exe >nul 2>&1
timeout /t 2 /nobreak >nul

echo 正在启动带 XHS Bridge 扩展的 Chrome...
start "" "%CHROME%" --load-extension="%EXT_PATH%" --restore-last-session

timeout /t 3 /nobreak >nul
echo.
echo ================================
echo Chrome 已启动！
echo 请检查工具栏是否有 XHS Bridge 图标（拼图按钮）
echo ================================
pause
