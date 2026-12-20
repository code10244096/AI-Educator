[Console]::OutputEncoding=[Text.Encoding]::UTF8
Get-WinEvent -FilterHashtable @{LogName='System'; StartTime=(Get-Date).AddDays(-4)} -ErrorAction SilentlyContinue |
  Where-Object {$_.ProviderName -match 'BTHUSB|BTHPORT|Kernel-Power|Microsoft-Windows-Kernel-Power' -or $_.Message -match 'Bluetooth|蓝牙'} |
  Select-Object -First 15 TimeCreated, Id, ProviderName, LevelDisplayName,
    @{n='Msg'; e={ if ($_.Message) { $_.Message.Split("`n")[0].Substring(0, [Math]::Min(120, $_.Message.Split("`n")[0].Length)) } }} |
  Format-Table -AutoSize -Wrap
