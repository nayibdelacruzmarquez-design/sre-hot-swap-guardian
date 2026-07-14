# El Guardián del Código - Consola SRE (v1.1.0)

Sistema de simulación de actualizaciones continuas en caliente (Hot-Swap) con mitigación de riesgos y validación criptográfica en entornos Windows.

## 🚀 Arquitectura del Sistema
*   `src/main.py`: Interfaz gráfica SRE principal (PyQt6).
*   `src/utils/security.py`: Módulo de integridad (SHA-256) y firmas RSA.
*   `bootstrap/loader.py`: Orquestador del Hot-Swap y reinicio desapegado.

## ⚡ Ejecución Rápida
1. Asegurar el servidor local de despliegue:
   python -m http.server 8000 --directory deploy
2. Firmar el paquete de actualización en `deploy/`:
   python deploy/firmar_paquete.py
3. Levantar la aplicación base (v1.0.0):
   python -m src.main

## 📊 Evidencias
Todos los archivos finales y pruebas de ejecución han sido consolidados estrictamente en la siguiente ruta del proyecto:
📂 `doc/demostracion_P8M8/`

Dentro de este directorio se encuentran los siguientes entregables:
1. `captura_exito.png` — Captura de pantalla de la interfaz SRE actualizada con éxito a la versión 1.1.0.
2. `Reporte_Continuidad_Infinita.pdf` — El documento PDF compilado con los resultados de la simulación.
3. `Bitacora_Guardian.pdf` / Documentación técnica oficial del Guardián del Código.
