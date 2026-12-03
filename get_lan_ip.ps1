$ErrorActionPreference = 'SilentlyContinue'
Get-NetIPAddress -AddressFamily IPv4 -AddressState Preferred |
    Where-Object { $_.IPAddress -notmatch '^(127\.|169\.254\.)' -and $_.InterfaceAlias -notmatch 'Loopback' } |
    Sort-Object InterfaceIndex |
    ForEach-Object { Write-Output $_.IPAddress }
