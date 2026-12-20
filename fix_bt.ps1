$id = 'USB\VID_8087&PID_0026\5&87FF8B0&0&10'
$log = "$env:TEMP\bt_fix_result.txt"
"Starting $(Get-Date -Format o)" | Out-File $log
pnputil /disable-device "$id" *>&1 | Out-File $log -Append
Start-Sleep -Seconds 3
pnputil /enable-device "$id" *>&1 | Out-File $log -Append
Start-Sleep -Seconds 5
$d = Get-PnpDevice -InstanceId $id
"Status: $($d.Status), Problem: $($d.Problem)" | Out-File $log -Append
