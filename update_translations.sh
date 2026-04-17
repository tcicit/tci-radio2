#!/bin/bash

# --- Konfiguration ---
# Annahme: Dieses Skript wird aus dem Hauptverzeichnis deines Projekts ausgeführt.
PROJECT_ROOT_DIR=$(pwd)

# Domain-Name für gettext (aus deiner config.py)
APP_NAME_DOMAIN="tciradio"

# Verzeichnis für die Übersetzungsdateien
LOCALE_DIR="${PROJECT_ROOT_DIR}/locale"

# Name der .pot-Vorlagendatei
POT_FILE="${LOCALE_DIR}/${APP_NAME_DOMAIN}.pot"

# Python-Dateien, die nach übersetzbaren Strings durchsucht werden sollen
# Pfade sind relativ zum PROJECT_ROOT_DIR
PYTHON_FILES=(
    "tci_radio.py"
    "dialogs.py"
    "player.py"
    "config.py"
)

# Metadaten für die .pot Datei (optional, aber empfohlen)
PACKAGE_NAME="${APP_NAME_DOMAIN}"
PACKAGE_VERSION="1.3" # Entspricht deiner APP_VERSION
COPYRIGHT_HOLDER="Dein Name / Deine Organisation" # Anpassen
MSGID_BUGS_ADDRESS="deine-email@example.com"    # Anpassen

# --- Hilfsfunktionen ---
ensure_dir_exists() {
    if [ ! -d "$1" ]; then
        echo "Erstelle Verzeichnis: $1"
        mkdir -p "$1"
        if [ $? -ne 0 ]; then
            echo "FEHLER: Konnte Verzeichnis $1 nicht erstellen."
            exit 1
        fi
    fi
}

# --- Schritt 1: Strings aus Python-Dateien extrahieren (.pot-Datei erstellen) ---
echo "-----------------------------------------------------------------------"
echo "Schritt 1: Extrahiere Strings und erstelle/aktualisiere ${POT_FILE}..."
echo "-----------------------------------------------------------------------"

# Stelle sicher, dass das Haupt-Locale-Verzeichnis existiert
ensure_dir_exists "${LOCALE_DIR}"

# Erstelle eine Liste der existierenden Python-Dateien für xgettext
file_list_for_xgettext=""
for py_file in "${PYTHON_FILES[@]}"; do
    if [ -f "${PROJECT_ROOT_DIR}/${py_file}" ]; then
        file_list_for_xgettext+=" ${py_file}" # Pfad relativ zum PROJECT_ROOT_DIR
    else
        echo "WARNUNG: Datei ${PROJECT_ROOT_DIR}/${py_file} nicht gefunden und wird übersprungen."
    fi
done

if [ -z "$file_list_for_xgettext" ]; then
    echo "FEHLER: Keine Python-Dateien zum Verarbeiten gefunden. Skript wird beendet."
    exit 1
fi

xgettext --language=Python --keyword=_ --add-comments=TRANSLATORS: \
    --package-name="${PACKAGE_NAME}" --package-version="${PACKAGE_VERSION}" \
    --copyright-holder="${COPYRIGHT_HOLDER}" \
    --msgid-bugs-address="${MSGID_BUGS_ADDRESS}" \
    --from-code=UTF-8 -o "${POT_FILE}" ${file_list_for_xgettext}

if [ $? -ne 0 ]; then
    echo "FEHLER: xgettext konnte die .pot-Datei nicht erstellen/aktualisieren."
    exit 1
else
    echo ".pot-Datei erfolgreich erstellt/aktualisiert: ${POT_FILE}"
fi

# --- Schritt 2: .po-Dateien für jede Sprache aktualisieren/erstellen und kompilieren ---
echo ""
echo "-----------------------------------------------------------------------"
echo "Schritt 2: Aktualisiere/Erstelle .po-Dateien und kompiliere .mo-Dateien..."
echo "-----------------------------------------------------------------------"

# Sprachen dynamisch aus dem locale-Verzeichnis ermitteln
# Geht davon aus, dass Sprachverzeichnisse direkt unter LOCALE_DIR liegen (z.B. locale/en, locale/de)
AVAILABLE_LANGUAGES=()
if [ -d "$LOCALE_DIR" ]; then
    for lang_dir_path in "$LOCALE_DIR"/*/; do
        if [ -d "$lang_dir_path" ]; then # Prüft, ob es wirklich ein Verzeichnis ist
            lang_code=$(basename "$lang_dir_path")
            # Wir erwarten eine Struktur wie locale/de/LC_MESSAGES/
            # oder zumindest locale/de/, wo wir dann LC_MESSAGES erstellen
            AVAILABLE_LANGUAGES+=("$lang_code")
        fi
    done
fi

if [ ${#AVAILABLE_LANGUAGES[@]} -eq 0 ]; then
    echo "INFO: Keine bestehenden Sprachverzeichnisse (z.B. en, de) im Ordner ${LOCALE_DIR} gefunden."
    echo "Du musst Sprachverzeichnisse manuell anlegen und dann 'msginit' für jede neue Sprache ausführen, z.B.:"
    echo "  mkdir -p ${LOCALE_DIR}/de/LC_MESSAGES"
    echo "  msginit --locale=de --input=${POT_FILE} --output-file=${LOCALE_DIR}/de/LC_MESSAGES/${APP_NAME_DOMAIN}.po"
    echo "Skript wird beendet, da keine Sprachen zum Verarbeiten gefunden wurden."
    exit 0
fi

echo "Gefundene Sprachen zum Verarbeiten: ${AVAILABLE_LANGUAGES[@]}"

for lang in "${AVAILABLE_LANGUAGES[@]}"; do
    PO_SUBDIR="${LOCALE_DIR}/${lang}/LC_MESSAGES"
    PO_FILE="${PO_SUBDIR}/${APP_NAME_DOMAIN}.po"
    MO_FILE="${PO_SUBDIR}/${APP_NAME_DOMAIN}.mo"

    echo ""
    echo "--- Verarbeite Sprache: ${lang} ---"

    # Stelle sicher, dass das Verzeichnis für die .po/.mo-Datei existiert
    ensure_dir_exists "${PO_SUBDIR}"

    if [ -f "${PO_FILE}" ]; then
        echo "Aktualisiere ${PO_FILE} mit msgmerge..."
        msgmerge --update --backup=none "${PO_FILE}" "${POT_FILE}"
        if [ $? -ne 0 ]; then
            echo "FEHLER: msgmerge konnte ${PO_FILE} nicht aktualisieren."
            continue # Nächste Sprache
        else
            echo "${PO_FILE} erfolgreich aktualisiert."
        fi
    else
        echo "${PO_FILE} nicht gefunden. Erstelle eine neue .po-Datei mit msginit..."
        msginit --locale=${lang} --input="${POT_FILE}" --output-file="${PO_FILE}" --no-translator
        if [ $? -ne 0 ]; then
            echo "FEHLER: msginit konnte ${PO_FILE} nicht erstellen."
            continue # Nächste Sprache
        else
            echo "${PO_FILE} erfolgreich mit msginit erstellt."
            echo "WICHTIG: Bitte fülle die Übersetzerinformationen im Header von ${PO_FILE} aus."
        fi
    fi

    # .mo-Datei kompilieren
    echo "Kompiliere ${PO_FILE} zu ${MO_FILE}..."
    msgfmt "${PO_FILE}" -o "${MO_FILE}"
    if [ $? -ne 0 ]; then
        echo "WARNUNG: msgfmt konnte ${PO_FILE} nicht zu .mo kompilieren."
    else
        echo ".mo-Datei erfolgreich erstellt/aktualisiert: ${MO_FILE}"
    fi
done

echo ""
echo "-----------------------------------------------------------------------"
echo "Internationalisierungs-Update abgeschlossen."
echo "Vergiss nicht, die .po-Dateien zu übersetzen und die Änderungen zu committen."
echo "-----------------------------------------------------------------------"
