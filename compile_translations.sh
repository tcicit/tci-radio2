#!/bin/bash

# Skript zum Kompilieren von .po-Dateien zu .mo-Dateien
# für das tci-radio Projekt.

# Definiere das Hauptverzeichnis des Projekts
PROJECT_ROOT="$(dirname "$(realpath "$0")")"
LOCALE_DIR="${PROJECT_ROOT}/locale"

echo "Starte Kompilierung der .po-Dateien..."
echo "Projekt-Stammverzeichnis: ${PROJECT_ROOT}"
echo "Locale-Verzeichnis: ${LOCALE_DIR}"

# Überprüfe, ob msgfmt installiert ist
if ! command -v msgfmt &> /dev/null
then
    echo "Fehler: Der Befehl 'msgfmt' wurde nicht gefunden."
    echo "Bitte installiere das Paket 'gettext' (z.B. sudo apt-get install gettext)."
    exit 1
fi

# Finde alle .po-Dateien und kompiliere sie
find "${LOCALE_DIR}" -name "*.po" -print0 | while IFS= read -r -d $'\0' po_file; do
    echo "Verarbeite Datei: ${po_file}"
    # Erstelle den Namen der .mo-Datei (gleicher Pfad, andere Endung)
    mo_file="${po_file%.po}.mo"
    msgfmt -v -o "${mo_file}" "${po_file}"
    if [ $? -eq 0 ]; then
        echo "Erfolgreich kompiliert: ${po_file} -> ${mo_file}"
    else
        echo "Fehler beim Kompilieren von ${po_file}"
    fi
done

echo "Kompilierung abgeschlossen."