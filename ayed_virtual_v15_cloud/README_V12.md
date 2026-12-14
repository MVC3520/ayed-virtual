# AyED Virtual V12.0 Cloud
Prototipo. Conserva los módulos de V11 y los 14 PDF. No publicar material sin autorización.

## Despliegue paralelo recomendado
Descomprimir en una carpeta nueva `ayed_virtual_v12_cloud` dentro del repositorio local. No sobrescribir V11. Revisar archivos antes de subir; no incluir secretos ni bases de datos. Preferir repositorio privado. Crear otra app en Streamlit con main file path `ayed_virtual_v12_cloud/app.py`, rama main, URL distinta. Configurar Secrets (usar valores propios, nunca publicar):
```toml
AYED_BACKEND = "groq"
GROQ_API_KEY = "REEMPLAZAR"
AYED_MODEL = "openai/gpt-oss-20b"
AYED_SETUP_TOKEN = "REEMPLAZAR_CON_TOKEN_ALEATORIO"
AYED_DOCENTE_PIN = "REEMPLAZAR_CON_PIN_PRIVADO"
```
Crear administrador ficticio. SQLite sigue siendo temporal en Cloud; no migrar datos reales. Si se usa el mismo repositorio público, verificar permisos de todos los materiales antes de subir.

## Local
Desde esta carpeta: `python -m pip install -r requirements.txt`, iniciar Ollama, descargar `qwen2.5-coder:3b`, definir AYED_BACKEND=ollama, AYED_MODEL=qwen2.5-coder:3b y AYED_SETUP_TOKEN privado en el entorno, ejecutar `python -m streamlit run app.py`.

## Cambios
- Corrección de colisión de variable de excepción con pestaña; GPT-OSS con 4096 tokens y razonamiento bajo.
- Regla configurable de una sola instrucción return por función, separada de retorno de tuplas.
- Plantilla propuesta de matriz para consulta de regresión exacta; ejemplos de matriz y búsqueda en instrucciones del tutor.
- Instrucciones sobre pickle, tamaño serializado, parámetros y preguntas inequívocas. No garantizan exactitud semántica.
- Referencias con identificador, nombre y página PDF; no se verifica pertinencia semántica automáticamente.
- 13 pruebas unitarias locales, incluida llamada HTTP simulada; no se probó API real ni despliegue.
- Supabase, logo oficial y aprobación docente de ejemplos quedan pendientes. No ejecutar código generado en servidor.

Pruebas: `python -m unittest discover -v`. Repetir las seis consultas de V11 y comparar resultados; verificar citas con PDF original. Los manuales anteriores se conservan como antecedentes; esta guía prevalece.
