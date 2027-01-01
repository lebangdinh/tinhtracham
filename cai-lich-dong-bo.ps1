# Cai lich dong bo tool tra gop: thu 2 va thu 6 hang tuan luc 07:30.
# Ngoai lich nay anh van chay tay bat cu luc nao bang chay-dong-bo.bat.
# Dung schtasks + XML de bat StartWhenAvailable (may tat dung gio thi
# mo may + dang nhap Windows xong se chay bu ngay).
$ErrorActionPreference = 'Stop'

$folder = Split-Path -Parent $MyInvocation.MyCommand.Path
$runner = Join-Path $folder 'dong-bo-tu-dong.bat'
if (-not (Test-Path $runner)) {
    Write-Host "LOI: Khong thay file dong-bo-tu-dong.bat trong thu muc tool."
    exit 1
}

$taskName = 'Tool Tra Gop - Dong Bo Thu 2 Thu 6 0730'
# Lich cu phai xoa het, nhat la lich 1 lan/ngay 07:30, de khong con
# chay hang ngay nua (anh chot 01/01/2027 17:03: chi thu 2 + thu 6
# hoac chay tay vi moi lan chay lau).
$oldTaskNames = @('Tool Tra Gop - Dong Bo 0730', 'Tool Tra Gop - Dong Bo 0730 1500', 'Dong bo gia tra gop')

function Escape-Xml([string]$s) {
    return [System.Security.SecurityElement]::Escape($s)
}

# StartBoundary: moc thu 2/thu 6 07:30 tiep theo trong tuong lai
# (tranh vua cai xong lich da chay ngay vi StartWhenAvailable, va
# de ngay bat dau khop mot trong hai ngay chay trong tuan).
function Start-Boundary([string]$time) {
    $now = Get-Date
    for ($i = 0; $i -le 7; $i++) {
        $candidate = Get-Date ($now.AddDays($i).ToString('yyyy-MM-dd') + 'T' + $time)
        # DayOfWeek: Sunday=0, Monday=1, ..., Friday=5
        if (([int]$candidate.DayOfWeek -in @(1, 5)) -and ($candidate -gt $now)) {
            return $candidate.ToString('yyyy-MM-dd') + 'T' + $time
        }
    }
    throw 'Khong tinh duoc moc thu 2/thu 6 tiep theo.'
}

$cmd = Escape-Xml 'cmd.exe'
$args = Escape-Xml ('/c "' + $runner + '"')
$workdir = Escape-Xml $folder
$start0730 = Start-Boundary '07:30:00'

$xml = @"
<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>Dong bo du lieu tool tinh tra gop thu 2 va thu 6 hang tuan luc 07:30. May tat dung gio thi mo may va dang nhap Windows xong se chay bu. Ngoai lich nay chay tay bang chay-dong-bo.bat.</Description>
  </RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>$start0730</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByWeek>
        <WeeksInterval>1</WeeksInterval>
        <DaysOfWeek><Monday /><Friday /></DaysOfWeek>
      </ScheduleByWeek>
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
    <ExecutionTimeLimit>PT12H</ExecutionTimeLimit>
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

# Xoa lich cu (1 lan/ngay 07:30, ban 07:30+15:00 va lich tao tay)
# de chi con lich thu 2 + thu 6 07:30.
# Tam ha ErrorActionPreference khi hoi/xoa lich cu: lich cu khong ton tai
# la binh thuong, khong de schtasks in loi do va dung script nhu ban truoc.
$deleteFailed = @()
$previousErrorActionPreference = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
foreach ($oldTaskName in $oldTaskNames) {
    & schtasks.exe /Query /TN $oldTaskName > $null 2> $null
    if ($LASTEXITCODE -eq 0) {
        & schtasks.exe /Delete /TN $oldTaskName /F > $null 2> $null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "Da xoa lich cu '$oldTaskName' de chi con dong bo thu 2 + thu 6 07:30."
        } else {
            $deleteFailed += $oldTaskName
        }
    }
}
$ErrorActionPreference = $previousErrorActionPreference
if ($deleteFailed.Count -gt 0) {
    Write-Host "LOI: Chua xoa duoc lich cu: $($deleteFailed -join ', '). Anh chup man hinh nay gui em xem nhe."
    exit 1
}

Write-Host ""
Write-Host "Cai lich thanh cong: dong bo thu 2 va thu 6 hang tuan luc 07:30."
Write-Host "Cac ngay khac khong tu dong bo. Muon cap nhat ngay thi bam dup chay-dong-bo.bat (chay tay)."
Write-Host "Lan chay tiep theo xem o dong Next Run Time ben duoi."
Write-Host "May tat dung gio thi mo may va dang nhap Windows xong se chay bu ngay."
Write-Host "May dang ngu (sleep) thi lich se danh thuc may de chay."
Write-Host "Neu lan chay truoc chua xong thi khong chay chong len."
Write-Host "Loi thi tu thu lai toi da 2 lan, cach nhau 15 phut."
Write-Host "Nhat ky moi lan chay ghi vao file dong-bo.log trong thu muc tool."
Write-Host "Luu y: lich chi chay khi da dang nhap Windows."
Write-Host ""
& schtasks.exe /Query /TN $taskName /FO LIST
exit 0
