# Cai lich dong bo tool tra gop: 07:30 va 15:00 hang ngay.
# Dung schtasks + XML de bat StartWhenAvailable (may tat dung gio thi
# mo may + dang nhap Windows xong se chay bu ngay).
$ErrorActionPreference = 'Stop'

$folder = Split-Path -Parent $MyInvocation.MyCommand.Path
$runner = Join-Path $folder 'dong-bo-tu-dong.bat'
if (-not (Test-Path $runner)) {
    Write-Host "LOI: Khong thay file dong-bo-tu-dong.bat trong thu muc tool."
    exit 1
}

$taskName = 'Tool Tra Gop - Dong Bo 0730 1500'
$oldTaskName = 'Dong bo gia tra gop'

function Escape-Xml([string]$s) {
    return [System.Security.SecurityElement]::Escape($s)
}

# StartBoundary: hom nay neu gio sap toi, ngay mai neu gio da qua
# (tranh vua cai xong lich da chay ngay vi StartWhenAvailable).
function Start-Boundary([string]$time) {
    $now = Get-Date
    $today = Get-Date ($now.ToString('yyyy-MM-dd') + 'T' + $time)
    if ($today -gt $now) { $d = $now } else { $d = $now.AddDays(1) }
    return $d.ToString('yyyy-MM-dd') + 'T' + $time
}

$cmd = Escape-Xml 'cmd.exe'
$args = Escape-Xml ('/c "' + $runner + '"')
$workdir = Escape-Xml $folder
$start0730 = Start-Boundary '07:30:00'
$start1500 = Start-Boundary '15:00:00'

$xml = @"
<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>Dong bo du lieu tool tinh tra gop luc 07:30 va 15:00 hang ngay. May tat dung gio thi mo may va dang nhap Windows xong se chay bu.</Description>
  </RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>$start0730</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByDay><DaysInterval>1</DaysInterval></ScheduleByDay>
    </CalendarTrigger>
    <CalendarTrigger>
      <StartBoundary>$start1500</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByDay><DaysInterval>1</DaysInterval></ScheduleByDay>
    </CalendarTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>LeastPrivilege</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <RunOnlyIfIdle>false</RunOnlyIfIdle>
    <RestartOnFailure>
      <Interval>PT15M</Interval>
      <Count>2</Count>
    </RestartOnFailure>
    <WakeToRun>true</WakeToRun>
    <ExecutionTimeLimit>PT6H</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>$cmd</Command>
      <Arguments>$args</Arguments>
      <WorkingDirectory>$workdir</WorkingDirectory>
    </Exec>
  </Actions>
</Task>
"@

$xmlFile = Join-Path $env:TEMP 'tool-tra-gop-lich-dong-bo.xml'
# schtasks doc XML dang Unicode (UTF-16LE)
[System.IO.File]::WriteAllText($xmlFile, $xml, [System.Text.Encoding]::Unicode)

& schtasks.exe /Create /TN $taskName /XML $xmlFile /F
if ($LASTEXITCODE -ne 0) {
    Write-Host "LOI: Khong cai duoc lich (ma loi $LASTEXITCODE). Anh chup man hinh nay gui em xem nhe."
    exit $LASTEXITCODE
}

# Xoa lich cu 07:30 (neu anh da tao tay theo huong dan cu) de khong chay trung.
& schtasks.exe /Query /TN $oldTaskName > $null 2>&1
if ($LASTEXITCODE -eq 0) {
    & schtasks.exe /Delete /TN $oldTaskName /F > $null
    Write-Host "Da xoa lich cu '$oldTaskName' de tranh chay trung."
}

Write-Host ""
Write-Host "Cai lich thanh cong: dong bo luc 07:30 va 15:00 hang ngay."
Write-Host "May tat dung gio thi mo may va dang nhap Windows xong se chay bu ngay."
Write-Host "May dang ngu (sleep) thi lich se danh thuc may de chay."
Write-Host "Neu lan chay truoc chua xong thi lan sau khong chay chong len."
Write-Host "Loi thi tu thu lai toi da 2 lan, cach nhau 15 phut."
Write-Host "Nhat ky moi lan chay ghi vao file dong-bo.log trong thu muc tool."
Write-Host "Luu y: lich chi chay khi da dang nhap Windows."
Write-Host ""
& schtasks.exe /Query /TN $taskName /FO LIST
exit 0
