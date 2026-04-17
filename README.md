# TCI Radio Player

TCI Radio Player is a desktop application for playing internet radio streams and managing a list of stations as well as a schedule.

![screenshot](screenshot.png)

## Features

*   Playing internet radio streams (via MPV)
*   Managing a list of radio stations (Add, Edit, Delete)
*   Creating and managing a schedule for automatic station changes
*   Display of "Recently Played Songs" (if provided by the stream)
*   Multilingual user interface (English, German)
*   Configurable settings

## Prerequisites

*   Python 3.x
*   MPV Player (libmpv)
    *   **Linux (Debian/Ubuntu):** `sudo apt-get install libmpv-dev`
    *   **Linux (Fedora):** `sudo dnf install libmpv-devel`
    *   **macOS (Homebrew):** `brew install mpv`
    *   **Windows:** MPV DLL (`mpv-1.dll` or similar) must be in the system PATH or in the application directory.

## Installation

1.  Clone this repository:
    ```bash
    git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY_NAME.git
    cd YOUR_REPOSITORY_NAME
    ```
2.  (Optional, but recommended) Create and activate a virtual environment:
    ```bash
    python -m venv venv
    source venv/bin/activate  # Linux/macOS
    # venv\Scripts\activate  # Windows
    ```
3.  Install the dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

Run the main script:
```bash
python tci_radio.py
```

## License

This project is licensed under the MIT License.

---

# TCI Radio Player

TCI Radio Player ist eine Desktop-Anwendung zum Abspielen von Internetradio-Streams und zum Verwalten einer Senderliste sowie eines Sendeplans.

## Funktionen

*   Abspielen von Internetradio-Streams (über MPV)
*   Verwalten einer Liste von Radiosendern (Hinzufügen, Bearbeiten, Löschen)
*   Erstellen und Verwalten eines Sendeplans für automatische Senderwechsel
*   Anzeige von "Recently Played Songs" (falls vom Stream bereitgestellt)
*   Mehrsprachige Benutzeroberfläche (Englisch, Deutsch)
*   Konfigurierbare Einstellungen

## Voraussetzungen

*   Python 3.x
*   MPV Player (libmpv)
    *   **Linux (Debian/Ubuntu):** `sudo apt-get install libmpv-dev`
    *   **Linux (Fedora):** `sudo dnf install libmpv-devel`
    *   **macOS (Homebrew):** `brew install mpv`
    *   **Windows:** MPV DLL (`mpv-1.dll` oder ähnlich) muss im System PATH oder im Anwendungsverzeichnis sein.

## Installation

1.  Klone dieses Repository:
    ```bash
    git clone https://github.com/DEIN_BENUTZERNAME/DEIN_REPOSITORY_NAME.git
    cd DEIN_REPOSITORY_NAME
    ```
2.  (Optional, aber empfohlen) Erstelle und aktiviere eine virtuelle Umgebung:
    ```bash
    python -m venv venv
    source venv/bin/activate  # Linux/macOS
    # venv\Scripts\activate  # Windows
    ```
3.  Installiere die Abhängigkeiten:
    ```bash
    pip install -r requirements.txt
    ```

## Benutzung

Führe das Hauptskript aus:
```bash
python tci_radio.py
```

## Lizenz

Dieses Projekt ist lizenziert unter der MIT-Lizenz.
