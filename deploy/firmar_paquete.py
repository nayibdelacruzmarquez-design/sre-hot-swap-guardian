import json
import hashlib
import os
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization


def calcular_sha256(ruta_archivo):
    sha256_hash = hashlib.sha256()
    with open(ruta_archivo, "rb") as f:
        for bloque in iter(lambda: f.read(4096), b""):
            sha256_hash.update(bloque)
    return sha256_hash.hexdigest()


def firmar_datos(ruta_archivo, ruta_llave_privada):
    # Leer el archivo a firmar (el zip de actualización)
    with open(ruta_archivo, "rb") as f:
        datos = f.read()

    # Leer la llave privada
    with open(ruta_llave_privada, "rb") as f:
        llave_privada = serialization.load_pem_private_key(
            f.read(),
            password=None
        )

    # Firmar digitalmente los datos del zip
    firma = llave_privada.sign(
        datos,
        padding.PKCS1v15(),
        hashes.SHA256()
    )
    return firma.hex()


def preparar_manifiesto_actualizacion(version, archivo_zip):
    ruta_zip = f"deploy/{archivo_zip}"
    if not os.path.exists(ruta_zip):
        print(f"[❌ Error] No se encontró el paquete {ruta_zip} para firmar.")
        return

    print(f"[⚙️ ALM] Firmando digitalmente la versión {version}...")

    # 1. Calcular Checksum SHA-256
    checksum = calcular_sha256(ruta_zip)

    # 2. Generar Firma Digital Criptográfica
    firma_hex = firmar_datos(ruta_zip, "deploy/private_key.pem")

    # 3. Estructurar el metadata.json (Manifiesto de Producción)
    manifiesto = {
        "version": version,
        "url": f"http://localhost:8000/{archivo_zip}",  # Simulación de servidor local
        "sha256": checksum,
        "signature": firma_hex
    }

    with open("deploy/metadata.json", "w") as f:
        json.dump(manifiesto, f, indent=4)

    print(f"[✓] Manifiesto metadata.json generado de forma segura para la versión {version}.")


if __name__ == "__main__":
    # Nota: Este script se ejecutará más adelante cuando empaquetemos una actualización.
    # Por ahora, dejamos la estructura lista.
    print("[ℹ️ Info] Script de firmado preparado para recibir paquetes v1.1.0.")