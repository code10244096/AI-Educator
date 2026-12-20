[Console]::OutputEncoding=[Text.Encoding]::UTF8
$id = 'USB\VID_8087&PID_0026\5&87FF8B0&0&10'
$log = "$env:TEMP\bt_fix2.txt"

# 1) 先恢复蓝牙
pnputil /disable-device "$id" | Out-Null
Start-Sleep -Seconds 3
pnputil /enable-device "$id" | Out-Null
Start-Sleep -Seconds 5
$d = Get-PnpDevice -InstanceId $id
"1) Adapter after restart: $($d.Status) / $($d.Problem)" | Out-File $log

# 2) 关闭"允许计算机关闭此设备以节约电源"
try {
  $p = Get-CimInstance -ClassName MSPower_DeviceEnable -Namespace 'root\wmi' | Where-Object {$_.InstanceName -match '8087'}
  if ($p) {
    foreach ($x in $p) { $x.Enable = $false; Set-CimInstance -InputObject $x }
    "2) Power management: turned OFF for $($p.Count) instance(s)" | Out-File $log -Append
  } else { "2) No MSPower_DeviceEnable instance matched" | Out-File $log -Append }
} catch { "2) Failed: $($_.Exception.Message)" | Out-File $log -Append }

# 3) 注册表关闭蓝牙选择性暂停
$base = 'HKLM:\SYSTEM\CurrentControlSet\Enum\USB\VID_8087&PID_0026'
Get-ChildItem $base -ErrorAction SilentlyContinue | ForEach-Object {
  $devKey = $_.PSPath
  $pm = Join-Path $devKey 'Device Parameters'
  if (Test-Path $pm) {
    Set-ItemProperty -Path $pm -Name 'SelectiveSuspendEnabled' -Value 0 -Type DWord -ErrorAction SilentlyContinue
    Set-ItemProperty -Path $pm -Name 'SelectiveSuspendSupported' -Value 0 -Type DWord -ErrorAction SilentlyContinue
    "3) Registry SelectiveSuspend disabled: $pm" | Out-File $log -Append
  }
}
"Done" | Out-File $log -Append
