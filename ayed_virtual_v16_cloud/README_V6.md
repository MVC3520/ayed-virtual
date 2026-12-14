# AyED Virtual V6.0
Prototipo multiusuario en red privada e integración Moodle mediante recurso URL (no LTI ni SSO).

## Instalación
Descomprimir en carpeta independiente. `python -m pip install -r requirements.txt`. Ollama debe estar iniciado con qwen2.5-coder:3b. En PowerShell ejecutar `./iniciar_local.ps1` (si la política institucional no permite scripts, usar los comandos manuales siguientes).

```powershell
$env:AYED_SETUP_TOKEN = [guid]::NewGuid().ToString()
Write-Host $env:AYED_SETUP_TOKEN
python -m streamlit run app.py --server.port 8506 --server.address 127.0.0.1
```
Crear administrador con el token mostrado. Para editar reglas, definir AYED_DOCENTE_PIN antes de iniciar. No compartir tokens.

## Migración opcional
Detener ambas versiones y respaldar la V5. Copiar gestion_v5.db, estadisticas_v5.db y reglas.json si existen desde la carpeta V5 a la V6 antes de iniciar. Se conservan nombres y esquema de base. No copiar archivos mientras se escriben.

## Prueba de red
Con autorización de Redes, usar `./iniciar_red.ps1` después de crear administrador. Alternativa manual: `python -m streamlit run app.py --server.port 8506 --server.address 0.0.0.0`. Consultar IPv4 con ipconfig. Desde otro equipo de la misma red autorizada abrir http://IP_DEL_SERVIDOR:8506. No abrir puertos en el router ni exponer Ollama. HTTP no cifra credenciales: usar exclusivamente cuentas ficticias para pruebas. Para uso real solicitar HTTPS mediante proxy inverso institucional, controles de acceso y revisión de privacidad. No desactivar firewall.

## Moodle
Con permisos de edición, agregar actividad o recurso URL, nombre AyED Virtual, URL HTTPS institucional asignada por Redes. Preferir apertura en ventana nueva. Cada usuario usa su cuenta AyED. No hay sincronización de matrícula, SSO, LTI, calificaciones ni plugin Moodle. El servidor debe ser alcanzable desde los equipos de estudiantes. AYED_PUBLIC_URL permite mostrar la dirección en el panel docente.

## Capacidad
Una generación Ollama por vez por proceso, espera máxima 120 s; correcciones pueden volver a entrar en cola. No se ha medido carga real. El i3/16 GB es adecuado para piloto pequeño, no para garantizar una comisión completa. SQLite local; no ejecutar múltiples réplicas. Los datos identificados requieren consentimiento y política institucional. No se guardan textos de consultas en las bases, aunque se mantienen en la sesión.

## Pruebas
`python -m unittest discover` para motor y gestión. Validar dos navegadores con cuentas ficticias, separación de sesiones, cola y acceso URL. El README.md anterior queda como referencia de V5.
