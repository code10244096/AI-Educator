[Console]::OutputEncoding=[Text.Encoding]::UTF8
foreach ($s in 'bthserv','BTAGService','BthAvctpSvc') {
  try {
    Restart-Service $s -Force -ErrorAction Stop
    "$s restarted OK"
  } catch { "$s failed: $($_.Exception.Message)" }
}
Start-Sleep 3
Get-PnpDevice -InstanceId 'USB\VID_8087&PID_0026\5&87FF8B0&0&10' | Select-Object Status, Problem | Format-Table -AutoSize
