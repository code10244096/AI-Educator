[Console]::OutputEncoding=[Text.Encoding]::UTF8
$dev = Get-PnpDevice -InstanceId 'USB\VID_8087&PID_0026\5&87FF8B0&0&10'
"Status: $($dev.Status)"
try {
  Disable-PnpDevice -InstanceId $dev.InstanceId -Confirm:$false -ErrorAction Stop
  Start-Sleep -Seconds 2
  Enable-PnpDevice -InstanceId $dev.InstanceId -Confirm:$false -ErrorAction Stop
  Start-Sleep -Seconds 4
  $dev2 = Get-PnpDevice -InstanceId $dev.InstanceId
  "After restart: $($dev2.Status), Problem: $($dev2.Problem)"
} catch {
  "Enable/Disable failed: $($_.Exception.Message)"
}
