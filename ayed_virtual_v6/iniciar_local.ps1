Set-Location $PSScriptRoot
if (-not $env:AYED_SETUP_TOKEN) { $env:AYED_SETUP_TOKEN = [guid]::NewGuid().ToString(); Write-Host "Token de instalación: $env:AYED_SETUP_TOKEN" }
python -m streamlit run app.py --server.port 8506 --server.address 127.0.0.1
