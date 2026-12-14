# AyED Virtual V22 Cloud
Base V20. Mantiene las modalidades de tutoría, materiales y solucionador docente.

## Despliegue
Subir la carpeta ayed_virtual_v22_cloud a GitHub. En Streamlit Community Cloud seleccionar app.py dentro de esa carpeta. Configurar los mismos nombres de Secrets de V20 (AYED_BACKEND, GROQ_API_KEY, AYED_MODEL, AYED_SETUP_TOKEN, AYED_DOCENTE_PIN) con credenciales privadas vigentes. No publicar secretos ni exámenes reservados.

## Cambios
- Código Python directo para declarativa y módulos; JSON estructurado para plan y rúbrica.
- Recuperación conservadora de cercas Markdown y llave final sobrante; diagnóstico de JSON inválido.
- Normalización de arreglos literales homogéneos a arreglo fijo en declarativa.
- Reconocimiento de ORDENA-EST y eliminación del cierre redundante en el plan generado.
- Patrones locales de menú y búsquedas compatibles con los nombres de V20.
- Edición del plan conserva módulos que superen la revalidación.
- Ciclos interactivos con excepciones: control menos restrictivo.

## Límites
No se ejecuta código remoto. Los controles son estáticos; los casos de prueba generados son descriptivos. No se ha probado el servicio Groq ni Streamlit desplegado. El acceso relativo con pickle exige registros de tamaño fijo; el procedimiento externo debe suministrarse. Los patrones locales no cubren todos los exámenes. Revisar el enunciado y los supuestos antes de aceptar. Ejecutar `python -m unittest discover -v` para las pruebas locales del motor.
