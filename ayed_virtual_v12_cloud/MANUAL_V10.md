# AyED Virtual V10.0 — Manual
Prototipo de investigación UTN FRRo; no constituye un servicio institucional aprobado.

## Instalación (Windows, Python 3.10 o superior)
Descomprimir en una carpeta nueva. Abrir PowerShell allí. Ejecutar `python -m pip install -r requirements.txt`, iniciar Ollama y comprobar `ollama list`. Modelo predeterminado qwen2.5-coder:3b. Ejecutar `./iniciar_local.ps1` o generar AYED_SETUP_TOKEN con `[guid]::NewGuid().ToString()` y ejecutar `python -m streamlit run app.py --server.port 8510 --server.address 127.0.0.1`. El script muestra el token de alta inicial. Abrir http://localhost:8510. Crear docente con contraseña de 10 caracteres como mínimo. Para editar reglas definir también AYED_DOCENTE_PIN antes de iniciar.

## Docente
Crear comisión y estudiantes en Gestión docente. Configurar reglas, banco y rúbrica. En Validación comprobar índice y Ollama. En Investigación exportar datos seudonimizados; en Administración asignar grupos antes de evaluaciones y respaldar. Las copias contienen datos sensibles y deben cifrarse externamente. No compartirlas.

## Estudiante
Ingresar con cuenta asignada, seleccionar modalidad, tema y dificultad. Consultar fuentes recuperadas y verificar páginas. El tutor no sustituye al docente. Los registros de uso y participación en investigación son optativos. Cerrar sesión al terminar.

## Administrador
Usar localhost por defecto. Para pruebas privadas con cuentas ficticias usar iniciar_red.ps1. Moodle admite enlace URL, no SSO. Para producción solicitar HTTPS, revisión de acceso, privacidad, carga y aprobación institucional. La sesión se invalida al siguiente evento tras 30 minutos sin interacción con el servidor; no es cierre activo del navegador. El restablecimiento de contraseña no revoca sesiones existentes.

Migración: detener ambas versiones y respaldar; copiar bases gestion_v5.db, estadisticas_v5.db, investigacion_v7.db y su archivo .key juntos, reglas.json, banco_v9.json, indice.json y material/ si se modificaron. No mezclar cohortes con instrumentos diferentes. No sobrescribir sin copia. Para restaurar, detener el servicio y restaurar los archivos correspondientes desde un respaldo confiable. No se incluye restauración automática.

Pruebas: `python -m unittest discover -v`. El script de instalación no es un EXE. No se incluye logo oficial. La IA puede equivocarse; no ejecutar código generado sin revisión.
