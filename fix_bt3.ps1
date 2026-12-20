[Console]::OutputEncoding=[Text.Encoding]::UTF8
$id = 'USB\VID_8087&PID_0026\5&87FF8B0&0&10'
$log = 'E:\AI-Educator\bt_fix3.txt'
"Started $(Get-Date -Format o)" | Out-File $log

# 1) remove + rescan
pnputil /remove-device "$id" /force *>&1 | Out-File $log -Append
Start-Sleep -Seconds 5
pnputil /scan-devices *>&1 | Out-File $log -Append
Start-Sleep -Seconds 8
$d = Get-PnpDevice -InstanceId $id -ErrorAction SilentlyContinue
"1) After remove+scan: $($d.Status) / $($d.Problem)" | Out-File $log -Append

if ($d.Status -ne 'OK') {
  pnputil /disable-device "$id" *>&1 | Out-File $log -Append
  Start-Sleep -Seconds 3
  pnputil /enable-device "$id" *>&1 | Out-File $log -Append
  Start-Sleep -Seconds 6
  $d = Get-PnpDevice -InstanceId $id
  "1b) After disable+enable: $($d.Status) / $($d.Problem)" | Out-File $log -Append
}

# 2) power management WMI
try {
  $all = Get-CimInstance -ClassName MSPower_DeviceEnable -Namespace 'root\wmi'
  "2) MSPower instances total: $($all.Count)" | Out-File $log -Append
  $p = $all | Where-Object { $_.InstanceName -match 'VID_8087|BTHUSB' }
  if ($p) {
    foreach ($x in $p) { $x.Enable = $false; Set-CimInstance -InputObject $x }
    "2) Power-off disabled for: $(($p.InstanceName) -join '; ')" | Out-File $log -Append
  } else {
    "2) No match. Sample names:" | Out-File $log -Append
    ($all.InstanceName | Select-Object -First 40) -join "`n" | Out-File $log -Append
  }
} catch { "2) WMI failed: $($_.Exception.Message)" | Out-File $log -Append }

# 3) registry selective suspend
$base = 'HKLM:\SYSTEM\CurrentControlSet\Enum\USB\VID_8087&PID_0026'
if (Test-Path $base) {
  Get-ChildItem $base | ForEach-Object {
    $pm = Join-Path $_.PSPath 'Device Parameters'
    if (Test-Path $pm) {
      Set-ItemProperty -Path $pm -Name 'SelectiveSuspendEnabled' -Value 0 -Type DWord
      $v = (Get-ItemProperty -Path $pm -Name SelectiveSuspendEnabled).SelectiveSuspendEnabled
      "3) $($_.PSChildName) -> SelectiveSuspendEnabled=$v" | Out-File $log -Append
    } else {
      "3) No Device Parameters under $($_.PSChildName)" | Out-File $log -Append
    }
  }
} else { "3) Registry path not found" | Out-File $log -Append }
"Done" | Out-File $log -Append
