# AyED Virtual V11 Cloud — demostración

1. Crear repositorio privado GitHub. Subir el contenido de esta carpeta (no el ZIP). Incluir .streamlit/config.toml, no secretos ni bases de datos. Obtener autorización para alojar los apuntes y enviarlos al proveedor antes de usar IA externa.
2. Crear cuenta en https://console.groq.com/ y una API key; comprobar cuota gratuita y modelo disponible. No activar facturación si se desea costo cero.
3. Entrar a https://share.streamlit.io/ con GitHub, Create app, seleccionar repositorio, rama main, archivo app.py. Elegir Python 3.11 si disponible. En Advanced settings / Secrets introducir:

```toml
AYED_BACKEND = "groq"
GROQ_API_KEY = "REEMPLAZAR"
AYED_MODEL = "llama-3.1-8b-instant"
AYED_SETUP_TOKEN = "REEMPLAZAR_CON_TOKEN_ALEATORIO_LARGO"
AYED_DOCENTE_PIN = "REEMPLAZAR_CON_OTRA_CLAVE"
```

4. Deploy. Mantener aplicación privada, invitar únicamente evaluadores. Crear administrador con el token y contraseña propia. Probar con usuarios ficticios. Si el modelo no está disponible, cambiar AYED_MODEL por uno habilitado en la consola Groq.
5. La base SQLite y los archivos añadidos pueden perderse al reiniciar o redesplegar. Descargar respaldos de prueba. No almacenar datos reales ni resultados de investigación en este alojamiento. No publicar los PDF sin permiso. Groq recibe consultas, historial breve y fragmentos recuperados. No se garantiza cuota, disponibilidad ni equivalencia con Qwen. No se ha desplegado ni auditado esta versión.
6. Para modo local, no configurar AYED_BACKEND=groq ni GROQ_API_KEY; iniciar Ollama y ejecutar python -m streamlit run app.py --server.port 8511. Conserva el modelo local predeterminado. No migrar bases de datos reales a la nube.
