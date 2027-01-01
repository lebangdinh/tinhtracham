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
rem Giu may luon thuc trong luc dong bo: khong tu ngu/tat man hinh.
rem Dong bo xong tao file tin hieu de tien trinh giu thuc tu tat.
set "WAKE_STOP=%TEMP%\tool-tra-gop-giu-thuc-%RANDOM%-%RANDOM%.stop"
if exist "%WAKE_STOP%" del "%WAKE_STOP%" >nul 2>nul
start "Giu may thuc - dang dong bo" /min python giu_may_thuc.py --stop-file "%WAKE_STOP%" --max-hours 12 --quiet
echo Da bat giu may thuc trong luc dong bo (dong bo xong tu tat).
echo Dang quet gia TopZone, The Gioi Di Dong (Da Nang), chi giu goi 0%% lai suat. Dien May Xanh dang tam bo...
python sync.py %*
set "RC=%errorlevel%"
type nul > "%WAKE_STOP%"
echo.
if %RC% equ 0 (
  echo Xong! Mo file index.html trong cung thu muc de dung tool (data.js da san sang).
) else (
  echo Co loi, anh chup man hinh nay gui em xem nhe.
)
pause
exit /b %RC%
