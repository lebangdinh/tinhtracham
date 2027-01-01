@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo  Cai lich dong bo thu 2 va thu 6 hang tuan luc 07:30
echo  (ngay khac chay tay bang chay-dong-bo.bat)
echo ============================================
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0cai-lich-dong-bo.ps1"
echo.
pause
