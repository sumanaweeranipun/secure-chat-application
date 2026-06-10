$ErrorActionPreference = "Stop"

$python = "python"

& $python -m pip show pyinstaller *> $null
if ($LASTEXITCODE -ne 0) {
    & $python -m pip install pyinstaller
}

& $python -m PyInstaller `
    --noconfirm `
    --clean `
    --onefile `
    --name ChatServer `
    --add-data "data\chat.db;data" `
    --add-data "security\certs\server.crt;security\certs" `
    --add-data "security\certs\server.key;security\certs" `
    run_server.py

& $python -m PyInstaller `
    --noconfirm `
    --clean `
    --onefile `
    --windowed `
    --name ChatClient `
    --add-data "security\certs\server.crt;security\certs" `
    run_client.py

Write-Host ""
Write-Host "Build complete."
Write-Host "Server EXE: dist\ChatServer.exe"
Write-Host "Client EXE: dist\ChatClient.exe"
