# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['src/main.py'],                 # El punto de entrada principal (la GUI)
    pathex=[],
    binaries=[],
    datas=[
        ('deploy/public_key.pem', 'deploy'),   # Incluye la llave pública para validación OTA
        ('bootstrap/loader.py', 'bootstrap'),   # Incluye el cargador para el Hot-Swap
    ],
    hiddenimports=[
        'cryptography',
        'requests',
        'PyQt6'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ElGuardianDelCodigo',       # Nombre del ejecutable generado
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,                     # En modo consola=True para poder ver los prints de la telemetría local durante tus pruebas
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)