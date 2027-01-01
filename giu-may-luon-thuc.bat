@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Giu may luon thuc - Tinh Tra Cham ICT
echo ============================================
echo  GIU MAY LUON THUC - Tinh Tra Cham ICT
echo ============================================
echo Bam dup file nay la may khong tu ngu, khong tu tat man hinh nua,
echo de dong bo chay lien tuc ke ca khi anh khong dung may.
echo Dong bo xong: bam Enter trong cua so nay (hoac dong cua so)
echo la may tro lai binh thuong.
echo.
where python >nul 2>nul
if %errorlevel% neq 0 (
  echo May chua co Python. Anh cai Python va tick "Add python.exe to PATH"
  echo roi bam dup file nay lai nhe.
  pause
  exit /b 1
)
python giu_may_thuc.py
pause
