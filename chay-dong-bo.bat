@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo  Dong bo gia TopZone + The Gioi Di Dong cho tool tinh tra gop
echo ============================================
where python >nul 2>nul
if %errorlevel% neq 0 (
  echo.
  echo May chua co Python. Anh cai giup em nhe:
  echo   1. Vao https://www.python.org/downloads/
  echo   2. Tai Python ban moi nhat cho Windows, mo file cai dat
  echo   3. TICK o "Add python.exe to PATH" o man hinh dau tien
  echo   4. Bam Install Now, cai xong thi bam dup file nay lai
  echo.
  pause
  exit /b 1
)
python --version
echo Dang quet gia TopZone, The Gioi Di Dong (Da Nang), chi giu goi 0%% lai suat. Dien May Xanh dang tam bo...
python sync.py %*
echo.
if %errorlevel% equ 0 (
  echo Xong! Mo file index.html trong cung thu muc de dung tool (data.js da san sang).
) else (
  echo Co loi, anh chup man hinh nay gui em xem nhe.
)
pause
