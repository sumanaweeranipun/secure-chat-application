$hostname = "10.107.78.52"; $port = 6000; $certPath = "security/certs/server.crt"; 
$tcpClient = New-Object System.Net.Sockets.TcpClient; $tcpClient.ReceiveTimeout = 5000; 
try { $tcpClient.Connect($hostname, $port); Write-Host "✓ TCP connection established" -ForegroundColor Green; 
$sslStream = New-Object System.Net.Security.SslStream($tcpClient.GetStream(), $false, { $true }); 
$sslStream.AuthenticateAsClient($hostname); 
Write-Host "`n✓ TLS handshake successful!" -ForegroundColor Green; 
Write-Host "  TLS Version: $($sslStream.SslProtocol)"; 
Write-Host "  Cipher Suite: $($sslStream.CipherAlgorithm) - $($sslStream.HashAlgorithm)"; 
Write-Host "  Key Exchange: $($sslStream.KeyExchangeAlgorithm)"; 
if (Test-Path $certPath) { 
    Write-Host "`nValidating certificate..." -ForegroundColor Cyan; 
    $cert = $sslStream.RemoteCertificate; 
    if ($cert) { 
        $expectedCert = New-Object System.Security.Cryptography.X509Certificates.X509Certificate2($certPath); 
        if ($cert.Thumbprint -eq $expectedCert.Thumbprint) { 
            Write-Host "✓ Certificate matches expected certificate" -ForegroundColor Green 
        } else { 
            Write-Host "✗ Certificate mismatch!" -ForegroundColor Red 
        } 
    } 
}; 
$sslStream.Close(); 
exit 0 
} catch { 
    Write-Host "✗ Error: $($_.Exception.Message)" -ForegroundColor Red; 
    exit 1 
} finally { 
    if ($tcpClient.Connected) { $tcpClient.Close() } 
}