@echo off
chcp 65001 >nul
echo ============================================
echo  Xoa lich dong bo tu dong
echo ============================================
set FOUND=0
schtasks /Delete /TN "Tool Tra Gop - Dong Bo Thu 2 Thu 6 0730" /F >nul 2>nul
if %errorlevel% equ 0 set FOUND=1
schtasks /Delete /TN "Tool Tra Gop - Dong Bo 0730" /F >nul 2>nul
if %errorlevel% equ 0 set FOUND=1
schtasks /Delete /TN "Tool Tra Gop - Dong Bo 0730 1500" /F >nul 2>nul
if %errorlevel% equ 0 set FOUND=1
schtasks /Delete /TN "Dong bo gia tra gop" /F >nul 2>nul
if %errorlevel% equ 0 set FOUND=1
if "%FOUND%"=="1" (
  echo Da xoa lich. Tool van dung binh thuong, dong bo tay bang chay-dong-bo.bat.
) else (
  echo Khong thay lich de xoa, hoac lich da bi xoa truoc do.
)
echo.
pause
