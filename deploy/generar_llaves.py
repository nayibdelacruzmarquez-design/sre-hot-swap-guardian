import os
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization


def generar_par_llaves():
    print("[🛡️ Guardián] Generando par de llaves criptográficas RSA para distribución segura...")

    # Generar llave privada
    llave_privada = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    # Guardar llave privada en archivo
    with open("deploy/private_key.pem", "wb") as f:
        f.write(
            llave_privada.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=serialization.NoEncryption()
            )
        )

    # Generar y guardar llave pública
    llave_publica = llave_privada.public_key()
    with open("deploy/public_key.pem", "wb") as f:
        f.write(
            llave_publica.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )

    print("[✓] Llaves generadas con éxito en la carpeta 'deploy/'.")


if __name__ == "__main__":
    # Asegurar que existe la carpeta deploy
    os.makedirs("deploy", exist_ok=True)
    generar_par_llaves()