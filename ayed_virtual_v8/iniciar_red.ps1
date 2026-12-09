Set-Location $PSScriptRoot
if (-not (Test-Path gestion_v5.db)) { throw 'Inicialice primero el administrador en modo local.' }
python -c "import gestion; gestion.init(); assert gestion.has_teacher()"
if ($LASTEXITCODE -ne 0) { throw 'No hay administrador configurado.' }
Write-Host 'Solo red privada autorizada. HTTP sin cifrado: usar cuentas ficticias para pruebas.'
python -m streamlit run app.py --server.port 8508 --server.address 0.0.0.0
