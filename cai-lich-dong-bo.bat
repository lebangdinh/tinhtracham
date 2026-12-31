@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo  Cai lich dong bo 07:30 va 15:00 hang ngay
echo ============================================
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0cai-lich-dong-bo.ps1"
echo.
pause
