$ErrorActionPreference = 'Continue'
Set-Location 'E:\AI-Educator'
$prompt = [System.IO.File]::ReadAllText($args[0], [System.Text.Encoding]::UTF8)
$log = $args[1]
& 'C:\Users\18321\AppData\Roaming\Cursor\User\globalStorage\anysphere.cursor-agent-worker\agent-cli\.local\share\cursor-agent\versions\2026.10.22-27dcf5f\cursor-agent.cmd' -p $prompt --output-format text --force 2>&1 |
    Out-File -FilePath $log -Encoding utf8
Add-Content -Path $log -Value "CURSOR_EXIT=$LASTEXITCODE"
