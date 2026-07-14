import os
import sys
import time
import zipfile
import shutil
import subprocess


def ejecutar_hot_swap(ruta_zip, carpeta_destino):
    print("\n[🤖 Bootstrapper] Iniciando proceso de Hot-Swap de archivos...")
    print("[🤖 Bootstrapper] Esperando el cierre completo de la app principal...")
    time.sleep(2)

    if not os.path.exists(ruta_zip):
        print(f"[❌ Error] El paquete de actualización no se encuentra en: {ruta_zip}")
        return False

    try:
        carpeta_temporal = "temp_update"
        if os.path.exists(carpeta_temporal):
            shutil.rmtree(carpeta_temporal)
        os.makedirs(carpeta_temporal)

        print("[🤖 Bootstrapper] Descomprimiendo archivos de actualización...")
        with zipfile.ZipFile(ruta_zip, 'r') as zip_ref:
            zip_ref.extractall(carpeta_temporal)

        print("[🤖 Bootstrapper] Reemplazando binarios y lógica en el cliente...")
        for root, dirs, files in os.walk(carpeta_temporal):
            for file in files:
                archivo_origen = os.path.join(root, file)
                ruta_relativa = os.path.relpath(archivo_origen, carpeta_temporal)
                archivo_destino = os.path.join(carpeta_destino, ruta_relativa)

                os.makedirs(os.path.dirname(archivo_destino), exist_ok=True)
                shutil.copy2(archivo_origen, archivo_destino)

        print("[🧹 Limpia-Caminos] Removiendo archivos temporales de actualización...")
        shutil.rmtree(carpeta_temporal)
        if os.path.exists(ruta_zip):
            os.remove(ruta_zip)

        print("[✓] Proceso de Hot-Swap completado con éxito.")
        return True

    except Exception as e:
        print(f"[❌ FALSO ARRANQUE] Error crítico durante la actualización: {e}")
        return False


def reiniciar_aplicacion():
    print("[🤖 Bootstrapper] Reiniciando la aplicación en su nueva versión...\n")

    env = os.environ.copy()
    env["PYTHONPATH"] = os.getcwd()

    # Bandera específica de Windows para desapegar el nuevo proceso del padre
    DETACHED_PROCESS = 0x00000008

    subprocess.Popen(
        [sys.executable, "-m", "src.main"],
        env=env,
        creationflags=DETACHED_PROCESS,
        close_fds=True
    )

    # Pequeña pausa para asegurar la inicialización en el SO antes de salir
    time.sleep(0.5)
    sys.exit(0)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        zip_actualizacion = sys.argv[1]
        exito = ejecutar_hot_swap(zip_actualizacion, "src")
        if exito:
            reiniciar_aplicacion()
        else:
            print("[❌ Rollback Alert] Reintentando levantar la versión base debido a un fallo...")
            reiniciar_aplicacion()
    else:
        print("[❌ Error] El Bootstrapper requiere la ruta del archivo .zip para operar.")