$ErrorActionPreference = 'Stop'
foreach ($port in 5555..5565) {
    $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Any, $port)
    try {
        $listener.Start()
        $listener.Stop()
        Write-Output $port
        exit 0
    }
    catch {
        try { $listener.Stop() } catch { }
    }
}
exit 1
