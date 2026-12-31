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
python sync.py >>"%LOG%" 2>&1
set "RC=%errorlevel%"
echo [%DATE% %TIME%] Ket thuc dong bo, ma loi=%RC%>>"%LOG%"
exit /b %RC%
