@echo off
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
set "LOG=%~dp0dong-bo.log"
echo.>>"%LOG%"
echo ============================================================>>"%LOG%"
echo [%DATE% %TIME%] Bat dau dong bo tu dong>>"%LOG%"
where python >nul 2>nul
if %errorlevel% neq 0 (
  echo [%DATE% %TIME%] LOI: May chua co Python trong PATH. Cai Python va tick "Add python.exe to PATH".>>"%LOG%"
  exit /b 1
)
rem Giu may luon thuc trong luc dong bo: khong tu ngu/tat man hinh.
set "WAKE_STOP=%TEMP%\tool-tra-gop-giu-thuc-%RANDOM%-%RANDOM%.stop"
if exist "%WAKE_STOP%" del "%WAKE_STOP%" >nul 2>nul
start "Giu may thuc - dang dong bo" /min python giu_may_thuc.py --stop-file "%WAKE_STOP%" --max-hours 12 --quiet
echo [%DATE% %TIME%] Da bat giu may thuc trong luc dong bo>>"%LOG%"
python sync.py >>"%LOG%" 2>&1
set "RC=%errorlevel%"
type nul > "%WAKE_STOP%"
echo [%DATE% %TIME%] Ket thuc dong bo, ma loi=%RC%>>"%LOG%"
exit /b %RC%
