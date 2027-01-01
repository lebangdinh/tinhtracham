@echo off
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
echo ============================================
echo  Day tool + data len GitHub tinhtracham
echo  (lan dau Git se hoi dang nhap GitHub)
echo ============================================
where python >nul 2>nul
if %errorlevel% neq 0 (
  echo May chua co Python trong PATH. Cai Python va tick "Add python.exe to PATH".
  pause
  exit /b 1
)
python day-len-github.py --setup
echo.
echo Tu lan sau, moi lan dong bo thu 2/thu 6 07:30 hoac chay tay may tu day len GitHub.
pause
