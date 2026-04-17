# -*- mode: python ; coding: utf-8 -*-


# TciRadio.spec
a = Analysis(
    ['/home/tci/Dokumente/Entwicklung/Python/tci-radio2/tci_radio.py'],
    pathex=['/home/tci/Dokumente/Entwicklung/Python/tci-radio2'], # Pfad zu deinem Projekt
    binaries=[
        # Beispiel für Linux, Pfad anpassen!
        # ('/usr/lib/x86_64-linux-gnu/libmpv.so.2', '.')
    ],
    datas=[
        ('/home/tci/Dokumente/Entwicklung/Python/tci-radio2/radio_icon.png', '.')
        # Testweise die Verzeichnisse auskommentieren
        # ('/home/tci/Dokumente/Entwicklung/Python/tci-radio2/docs', 'docs'),
        # ('/home/tci/Dokumente/Entwicklung/Python/tci-radio2/locale', 'locale')
    ],
    hiddenimports=[
        'ttkbootstrap.themes',
        'ttkbootstrap.dialogs',
        'babel.numbers',
        # 'markdown',
        # 'tkinterhtml',
        # 'requests',
        # 'pkg_resources.py2_warn' # Manchmal benötigt
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,  # Übergib Binärdateien aus der Analyse
    # a.zipfiles,  # Sollte durch das pyz-Objekt abgedeckt sein, da a.zipfiles = a.zipped_data
    a.datas,     # Übergib Daten-Dateien aus der Analyse
    name='TciRadio',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # False für --windowed
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='/home/tci/Dokumente/Entwicklung/Python/tci-radio2/radio_icon.png',
)

# Für den onedir-Modus definieren wir hier das COLLECT-Objekt.
# Dieses Objekt wird das Hauptziel des Builds und erstellt ein Verzeichnis.
coll = COLLECT(
    exe,  # Das oben definierte EXE-Objekt
    # Die folgenden Argumente sind jetzt Teil des exe-Objekts und müssen hier nicht wiederholt werden.
    # a.binaries,
    # a.zipfiles,
    # a.datas,
    strip=False, # Als Keyword-Argument für COLLECT
    upx=True,    # Als Keyword-Argument für COLLECT
    name='TciRadio' # Als Keyword-Argument für COLLECT (Name des Ausgabeordners)
)
