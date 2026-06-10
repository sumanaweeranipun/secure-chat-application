param(
    [string]$Hostname = "192.168.0.101",  # Server IP - CHANGE TO MATCH YOUR SERVER
    [int]$Port = 6000,
    [string]$CertificatePath = "security/certs/server.crt"  # Relative to script location
)

function Test-TlsConnection {
    param($hostname, $port, $certPath)
    
    Write-Host "Testing TLS connection to $hostname:$port`n" -ForegroundColor Cyan
    
    $tcpClient = New-Object System.Net.Sockets.TcpClient
    $tcpClient.ReceiveTimeout = 5000  # 5 second timeout
    
    try {
        # Establish TCP connection
        $tcpClient.Connect($hostname, $port)
        Write-Host "✓ TCP connection established" -ForegroundColor Green
        
        # Set up SSL stream
        $sslStream = New-Object System.Net.Security.SslStream(
            $tcpClient.GetStream(),
            $false,  // Leave inner stream open
            { $true }  // Accept any certificate for initial test (change for validation)
        )
        
        # Perform TLS handshake
        $sslStream.AuthenticateAsClient($hostname)
        
        Write-Host "`n✓ TLS handshake successful!" -ForegroundColor Green
        Write-Host "  TLS Version: $($sslStream.SslProtocol)"
        Write-Host "  Cipher Suite: $($sslStream.CipherAlgorithm) - $($sslStream.HashAlgorithm)"
        Write-Host "  Key Exchange: $($sslStream.KeyExchangeAlgorithm)"
        
        # Optional: Validate certificate against provided file
        if (Test-Path $certPath) {
            Write-Host "`nValidating against certificate at $certPath..." -ForegroundColor Cyan
            $cert = $sslStream.RemoteCertificate
            if ($cert) {
                # Load expected certificate
                $expectedCert = New-Object System.Security.Cryptography.X509Certificates.X509Certificate2($certPath)
                
                # Compare thumbprints (simplest validation)
                if ($cert.Thumbprint -eq $expectedCert.Thumbprint) {
                    Write-Host "✓ Certificate matches expected certificate" -ForegroundColor Green
                } else {
                    Write-Host "✗ Certificate mismatch!" -ForegroundColor Red
                    Write-Host "  Expected: $($expectedCert.Thumbprint)"
                    Write-Host "  Received: $($cert.Thumbprint)"
                }
            }
        } else {
            Write-Host "`n⚠ Certificate file not found at $certPath - skipping validation" -ForegroundColor Yellow
        }
        
        $sslStream.Close()
        return $true
    }
    catch [System.IO.IOException] {
        if ($_.Exception.Message -like "*connection*refused*") {
            Write-Host "✗ Connection refused - is the server running and reachable?" -ForegroundColor Red
        } elseif ($_.Exception.Message -like "*timeout*") {
            Write-Host "✗ Connection timeout - check network/firewall" -ForegroundColor Red
        } else {
            Write-Host "✗ Network error: $($_.Exception.Message)" -ForegroundColor Red
        }
        return $false
    }
    catch {
        Write-Host "✗ TLS handshake failed: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
    finally {
        if ($tcpClient.Connected) { $tcpClient.Close() }
    }
}

# Run the test
$result = Test-TlsConnection -hostname $Hostname -port $Port -certPath $CertificatePath
exit if ($result) { 0 } else { 1 }