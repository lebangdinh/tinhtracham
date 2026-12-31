@echo off
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
echo ============================================
echo  Mo tool tinh tra gop (may chu cuc bo)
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
echo Dang mo tool tai http://127.0.0.1:8765 ...
echo Tren trang tool co nut "Dong bo du lieu" de quet du lieu moi.
echo Giu cua so nay mo khi dung tool. Dong cua so nay la tat may chu.
echo.
python server.py
echo.
echo May chu da dung. Anh bam dup file nay de mo lai nhe.
pause
