# AyED Virtual V5.0 — UTN FRRo
Prototipo local. Descomprimir conservando la carpeta ayed_virtual_v4. Desde PowerShell:

    cd "$HOME\Desktop\ayed_virtual\ayed_virtual_v4"
    python -m pip install -r requirements.txt
    ollama list
    python -m streamlit run app.py --server.port 8505 --server.address 127.0.0.1

Abrir http://localhost:8505. Ollama debe estar iniciado. No requiere API paga. Para habilitar edición docente, antes de ejecutar Streamlit: `$env:AYED_DOCENTE_PIN = Read-Host 'Clave docente'`. La clave protege la edición en la interfaz, no es autenticación multiusuario. No publicar en red sin controles adicionales.

Biblioteca: 14 PDF originales e índice JSON preconstruido con fragmentos de texto por página. Recuperación léxica ponderada, sin embeddings. Las imágenes y diagramas no se interpretan automáticamente. Los bloques temáticos son una clasificación propuesta, no la planificación oficial. Las referencias F1–F3 corresponden en orden a los fragmentos recuperados visibles debajo de cada respuesta. No garantizan que cada afirmación esté respaldada. El ZIP de imágenes no se incorpora. No se requiere descargar otro modelo.

Reglas: se permite inicializar arreglos fijos mediante multiplicación de una lista de un elemento y acceder por índice. Las comprensiones se bloquean por defecto (aunque el apunte muestra una alternativa para matrices); el docente puede cambiarlo. El AST es heurístico, no prueba semántica ni sandbox; nunca ejecuta código del alumno. No detecta todas las infracciones ni código fuera de bloques Markdown. Los ejemplos de los apuntes pueden contener errores; verificar con el docente. Para pickle, usar solo archivos confiables y comprobar tamaños de registros antes de calcular offsets.

Simulador: conversación guiada con retroalimentación orientativa, no calificación oficial ni examen cronometrado. Valoraciones y estadísticas solo con consentimiento; SQLite local, sin texto de consultas. Exportación XLSX desde Indicadores. El historial de chat permanece en memoria de sesión. La fecha se registra en UTC. No se migran estadísticas V3. No incluye logo oficial separado. Para desactivar telemetría Streamlit: configurar [browser] gatherUsageStats=false en ~/.streamlit/config.toml.

Pruebas: python -m unittest test_motor.py. Verificar Ollama, consultar arreglos, revisar código con append, buscar seek, generar parcial, valorar y exportar. El rendimiento depende del equipo; contexto 4096 y salida 550 tokens. Si falta RAM, reducir num_ctx en motor.py a 2048 (puede truncar contexto).

## V5.0 — Gestión académica
Iniciar con `python -m streamlit run app.py --server.port 8505 --server.address 127.0.0.1`.
En el primer inicio crear el administrador docente (contraseña de 10 caracteres como mínimo). Luego ingresar, crear una comisión y un usuario estudiante en Gestión docente. Cerrar sesión y probar el acceso estudiante. La configuración de restricciones conserva el PIN AYED_DOCENTE_PIN de V4. Los registros individuales y diagnósticos requieren autorización separada. No se guardan textos de consultas. Los datos identificados se almacenan localmente en gestion_v5.db; proteger el archivo y las exportaciones. No publicar en red: falta endurecimiento de seguridad, recuperación de contraseña, gestión de materiales y pruebas concurrentes. No migra datos anteriores. El diagnóstico de cuatro preguntas es ilustrativo y no constituye evaluación oficial.

# V10.0
Consultar MANUAL_V10.md y PROTOCOLO_PILOTO.md. Puerto 8510.
