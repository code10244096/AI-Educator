[Console]::OutputEncoding=[Text.Encoding]::UTF8
Get-CimInstance -ClassName MSPower_DeviceEnable -Namespace 'root\wmi' | Where-Object {$_.InstanceName -match '8087|0026'} | ForEach-Object { "Instance: $($_.InstanceName)"; "  AllowTurnOff(Enable): $($_.Enable)" }
