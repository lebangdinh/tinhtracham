@echo off
chcp 65001 >nul
echo ============================================
echo  Xoa lich dong bo tu dong
echo ============================================
schtasks /Delete /TN "Tool Tra Gop - Dong Bo 0730 1500" /F
if %errorlevel% equ 0 (
  echo Da xoa lich. Tool van dung binh thuong, dong bo tay bang chay-dong-bo.bat.
) else (
  echo Khong thay lich de xoa, hoac lich da bi xoa truoc do.
)
echo.
pause
