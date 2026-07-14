import sys
import os
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QTextEdit, QMessageBox
from PyQt6.QtCore import Qt
from src.updater import HiloActualizador
from src.telemetry import enviar_reporte_error

VERSION_ACTUAL = "1.1.0"


class VentanaPrincipal(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("El Guardián del Código - Consola SRE")
        self.resize(500, 400)
        self.init_ui()

        # Inicializar el hilo de actualizaciones (Proactivo / Background)
        self.actualizador = HiloActualizador(VERSION_ACTUAL)
        self.actualizador.progreso.connect(self.log_consola)
        self.actualizador.actualizacion_disponible.connect(self.notificar_actualizacion)
        self.actualizador.error_detectado.connect(self.mostrar_alerta_error)
        self.actualizador.finalizado.connect(self.manejar_cierre)

        # Iniciar verificación asíncrona al arrancar
        self.actualizador.start()

    def init_ui(self):
        widget_central = QWidget()
        layout = QVBoxLayout()

        # Etiquetas de estado
        self.lbl_titulo = QLabel("🛡️ OPERACIÓN CONTINUIDAD INFINITA")
        self.lbl_titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_titulo.setStyleSheet("font-weight: bold; font-size: 16px; color: #2c3e50;")

        self.lbl_version = QLabel(f"Versión del Binario Local: v{VERSION_ACTUAL}")
        self.lbl_version.setStyleSheet("font-size: 13px; color: #7f8c8d;")

        # Consola de Telemetría local
        self.txt_consola = QTextEdit()
        self.txt_consola.setReadOnly(True)
        self.txt_consola.setStyleSheet("background-color: #1e1e1e; color: #00ff00; font-family: Consolas;")

        # Botones de control
        self.btn_buscar = QPushButton("Buscar Actualizaciones Manuales")
        self.btn_buscar.clicked.connect(lambda: self.actualizador.start())

        self.btn_crash = QPushButton("💥 Simular Falla Crítica (Zero-Day para Rollback)")
        self.btn_crash.setStyleSheet("background-color: #c0392b; color: white; font-weight: bold;")
        self.btn_crash.clicked.connect(self.simular_error_critico)

        # Agregar componentes al diseño
        layout.addWidget(self.lbl_titulo)
        layout.addWidget(self.lbl_version)
        layout.addWidget(QLabel("Consola de Eventos del Sistema:"))
        layout.addWidget(self.txt_consola)
        layout.addWidget(self.btn_buscar)
        layout.addWidget(self.btn_crash)

        widget_central.setLayout(layout)
        self.setCentralWidget(widget_central)
        self.log_consola(f"Ecosistema inicializado. Rol: Arquitecto de Ciclo de Vida.")

    def log_consola(self, mensaje):
        self.txt_consola.append(f"[{datetime_now()}] {mensaje}")

    def notificar_actualizacion(self, version, url):
        respuesta = QMessageBox.question(
            self,
            "Actualización OTA Disponible",
            f"Se ha detectado la versión {version}.\n¿Desea proceder con el Hot-Swap automatizado?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if respuesta == QMessageBox.StandardButton.Yes:
            self.actualizador.descargar_e_instalar()

    def mostrar_alerta_error(self, mensaje):
        self.log_consola(f"ERROR: {mensaje}")
        QMessageBox.critical(self, "Alerta de Sistema", mensaje)

    def manejar_cierre(self, requiere_reinicio):
        if requiere_reinicio:
            self.log_consola("Liberando controladores de memoria. Reiniciando...")
            QApplication.quit()

    def simular_error_critico(self):
        self.log_consola("Inyectando error en tiempo de ejecución...")
        try:
            # Forzamos una división por cero simulando el fallo post-instalación de la v1.1.1
            resultado = 1 / 0
        except ZeroDivisionError as e:
            self.mostrar_alerta_error(f"Excepción No Manejada: {str(e)}")
            enviar_reporte_error("ZERO_DAY_CRASH", "División por cero inyectada en prueba de resiliencia.",
                                 VERSION_ACTUAL)

            # Simulación de auto-recuperación / rollback preventivo
            QMessageBox.warning(self, "Plan de Resiliencia",
                                "Fallo crítico persistente. Activando protocolo de Rollback a la última versión estable (v1.0.0).")


def datetime_now():
    from datetime import datetime
    return datetime.now().strftime("%H:%M:%S")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = VentanaPrincipal()
    ventana.show()
    sys.exit(app.exec())