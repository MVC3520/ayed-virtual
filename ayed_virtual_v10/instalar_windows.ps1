Set-Location $PSScriptRoot
python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Error instalando dependencias' }
Write-Host 'Instalación terminada. Ejecutá iniciar_local.ps1.'
