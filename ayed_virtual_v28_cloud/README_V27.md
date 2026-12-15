# AyED Virtual V27 piloto
Base V26. 60 reglas, conservando identificadores anteriores (047 y 048 no se reasignan). Ocho nuevas familias de controles heurísticos con ejemplos positivos y negativos en test_v27.py. Se normalizan dependencias con firmas completas. Corrección manual/IA disponible incluso si el control estático pasa. El patrón principal de tortas admite menú integrado; no calcula tamaños porque usa recorridos secuenciales: otros módulos no deben asumir tamaño fijo.

Pruebas: python -m unittest test_v27 test_v26. No ejecuta código generado ni archivos pickle aportados. No se certifica lógica funcional ni despliegue. Las reglas restantes requieren controles previos o revisión docente; los nuevos controles son heurísticos y específicos en parte al caso tortas. No se implementó importación normativa ni motor de pruebas funcionales general. Exportar normativa y memoria antes de reiniciar Cloud.

GitHub: carpeta ayed_virtual_v27_cloud; Streamlit main file ayed_virtual_v27_cloud/app.py. Configurar secretos fuera del repositorio. Revisar derechos de publicación del material.
