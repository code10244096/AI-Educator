[Console]::OutputEncoding=[Text.Encoding]::UTF8
Get-PnpDevice -InstanceId 'USB\VID_8087&PID_0026\5&87FF8B0&0&10' | Get-PnpDeviceProperty -KeyName DEVPKEY_Device_DriverVersion, DEVPKEY_Device_DriverDate, DEVPKEY_Device_DriverProvider | Format-Table KeyName, Data -AutoSize
$cur = Get-CimInstance -ClassName MSPower_DeviceEnable -Namespace 'root\wmi' -ErrorAction SilentlyContinue | Where-Object {$_.InstanceName -like '*VID_8087&PID_0026*'}
if ($cur) { "Power management allow-turn-off: $($cur.Enable)" }
