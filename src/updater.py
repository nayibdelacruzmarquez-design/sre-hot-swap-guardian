import os
import requests
import subprocess
import sys
from PyQt6.QtCore import QThread, pyqtSignal
from src.utils.security import verificar_sha256, verificar_firma_digital
from src.telemetry import enviar_reporte_error

URL_METADATA = "http://localhost:8000/metadata.json"


class HiloActualizador(QThread):
    # Señales para comunicar el progreso a la interfaz GUI
    progreso = pyqtSignal(str)
    actualizacion_disponible = pyqtSignal(str, str)  # version, url
    error_detectado = pyqtSignal(str)
    finalizado = pyqtSignal(bool)

    def __init__(self, version_actual):
        super().__init__()
        self.version_actual = version_actual

    def run(self):
        self.progreso.emit("Buscando actualizaciones en el servidor remoto...")
        try:
            # 1. Consultar el archivo metadata.json del servidor local
            respuesta = requests.get(URL_METADATA, timeout=5)
            if respuesta.status_code != 200:
                self.error_detectado.emit("No se pudo conectar al servidor de actualizaciones.")
                return

            info_remota = respuesta.json()
            version_remota = info_remota["version"]

            # 2. Comparación SemVer simplificada
            if version_remota != self.version_actual:
                self.progreso.emit(f"¡Nueva versión detectada! v{version_remota}")
                self.actualizacion_disponible.emit(version_remota, info_remota["url"])

                # Guardamos los metadatos para la fase de instalación
                self.info_remota = info_remota
            else:
                self.progreso.emit("La aplicación se encuentra en la última versión estable.")
                self.finalizado.emit(False)

        except Exception as e:
            self.error_detectado.emit(f"Error de red en telemetría/OTA: {str(e)}")

    def descargar_e_instalar(self):
        self.progreso.emit("Iniciando descarga del parche de producción...")
        ruta_descarga = "update_package.zip"

        try:
            # Descargar archivo zip
            url_zip = self.info_remota["url"]
            # En la simulación local, si es localhost leemos el archivo local directo para no fallar
            if "localhost" in url_zip:
                nombre_archivo = url_zip.split("/")[-1]
                ruta_origen_simulado = f"deploy/{nombre_archivo}"
                if os.path.exists(ruta_origen_simulado):
                    import shutil
                    shutil.copy2(ruta_origen_simulado, ruta_descarga)
            else:
                r = requests.get(url_zip, stream=True)
                with open(ruta_descarga, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)

            self.progreso.emit("Verificando integridad del binario (SHA-256)...")
            # Desafío Hacker Ético: Validar integridad
            if not verificar_sha256(ruta_descarga, self.info_remota["sha256"]):
                self.error_detectado.emit("¡PELIGRO! El archivo descargado está adulterado (Hash incorrecto).")
                enviar_reporte_error("INTEGRITY_VIOLATION", "El checksum SHA-256 no coincide.", self.version_actual)
                if os.path.exists(ruta_descarga): os.remove(ruta_descarga)
                return

            self.progreso.emit("Validando firmas criptográficas de la actualización...")
            if not verificar_firma_digital(ruta_descarga, self.info_remota["signature"]):
                self.error_detectado.emit(
                    "¡RECHAZADO! La firma digital no es válida o proviene de un autor desconocido.")
                enviar_reporte_error("SIGNATURE_INVALID", "Firma criptográfica RSA corrupta.", self.version_actual)
                if os.path.exists(ruta_descarga): os.remove(ruta_descarga)
                return

            self.progreso.emit("Lanzando Bootstrapper independiente para Hot-Swap...")
            # Llamar al script Loader pasándole la ruta del zip
            subprocess.Popen([sys.executable, "bootstrap/loader.py", ruta_descarga])

            # Cerramos la app principal inmediatamente para liberar los archivos
            self.finalizado.emit(True)

        except Exception as e:
            self.error_detectado.emit(f"Fallo crítico en despliegue: {str(e)}")
            enviar_reporte_error("DEPLOYMENT_FAILURE", str(e), self.version_actual)