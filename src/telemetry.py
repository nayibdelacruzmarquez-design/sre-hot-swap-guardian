import os
import json
from datetime import datetime

LOG_REMOTO_SIMULADO = "deploy/servidor_telemetria.json"


def enviar_reporte_error(tipo_error, mensaje, version_app):
    """Simula la telemetría enviando un reporte JSON al servidor central."""
    os.makedirs("deploy", exist_ok=True)

    registro = {
        "timestamp": datetime.now().isoformat(),
        "version": version_app,
        "tipo": tipo_error,
        "mensaje": mensaje,
        "estado_sistema": "CRITICAL_CRASH"
    }

    # Leer registros existentes
    alertas = []
    if os.path.exists(LOG_REMOTO_SIMULADO):
        try:
            with open(LOG_REMOTO_SIMULADO, "r") as f:
                alertas = json.load(f)
        except json.JSONDecodeError:
            alertas = []

    alertas.append(registro)

    with open(LOG_REMOTO_SIMULADO, "w") as f:
        json.dump(alertas, f, indent=4)

    print(f"[📡 Telemetría] Alerta enviada al servidor central: {tipo_error} en v{version_app}")