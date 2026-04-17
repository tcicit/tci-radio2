# Kurzanleitung {app_name}

## Hauptfenster-Bereiche:
Die Anwendung ist in Bereiche zur Verwaltung von Sendern, des Zeitplans und zur Steuerung der Wiedergabe unterteilt.

## Radiosender:
- Hinzufügen: Öffnet einen Dialog zur Eingabe von Name, Stream-URL und optionaler Homepage-URL eines neuen Senders. Sie können auch die Menüoption 'Datei > Online-Sender suchen...' verwenden, um Sender zu finden.
- Bearbeiten: Ermöglicht das Ändern von Name, Stream-URL und Homepage-URL des ausgewählten Senders.
- Löschen: Entfernt den ausgewählten Sender aus Ihrer Liste. Dadurch werden auch alle Zeitplaneinträge entfernt, die mit diesem Sender verknüpft sind.
- Rechtsklick auf Sender: Ein Rechtsklick auf einen Sender in der Liste öffnet ein Kontextmenü zum Kopieren der Stream- oder Homepage-URL oder zum Öffnen der Homepage in einem Webbrowser.

## Zeitplan:
- Hinzufügen: Öffnet einen Dialog zur Erstellung eines neuen Zeitplaneintrags. Sie müssen eine Startzeit (im Format HH:MM, z.B. 08:30 oder 17:00) festlegen und einen vorhandenen Sender aus Ihrer Liste auswählen. Das Radio schaltet zur angegebenen Zeit automatisch auf diesen Sender um, wenn die geplante Wiedergabe aktiv ist.
- Bearbeiten: Ermöglicht das Ändern der Zeit oder des zugewiesenen Senders für den ausgewählten Zeitplaneintrag.
- Löschen: Entfernt den ausgewählten Eintrag aus dem Zeitplan.

## Steuerung:
- Zeitplan starten/fortsetzen: Aktiviert den automatischen Zeitplan. Die Anwendung spielt den für die aktuelle Zeit vorgesehenen Sender ab und schaltet automatisch gemäß Ihrem Zeitplan um. Wenn die Wiedergabe gestoppt wurde, setzt diese Schaltfläche sie fort.
- Ausgewählten Sender manuell abspielen: Spielt sofort den Sender ab, der gerade in der Liste 'Radiosender' markiert ist, unabhängig vom Zeitplan. Wenn die geplante Wiedergabe aktiv war, wird sie möglicherweise zum nächsten geplanten Zeitpunkt oder beim erneuten Drücken von 'Zeitplan starten/fortsetzen' fortgesetzt.
- Radio stoppen: Stoppt any current audio playback and deactivates the automatic schedule. The schedule will not switch stations until 'Start/Resume Schedule' is pressed again.
- Lautstärke: Passt die Wiedergabelautstärke mit dem Schieberegler an.

## Zuletzt gespielt:
- Dieser Bereich zeigt eine Liste der neuesten Songtitel an, die vom abgespielten Stream erkannt wurden, sofern der Sender diese Informationen bereitstellt. Die Liste wird automatisch aktualisiert.

## Menüleiste:
- Datei > Online-Sender suchen...: Öffnet einen Dialog zur Suche nach Radiosendern auf radio-browser.info. Sie können nach Name, Land oder Genre suchen und ausgewählte Sender direkt zu Ihrer Liste hinzufügen.
- Datei > Beenden: Schließt die Anwendung.
- Ansicht > Thema: Ermöglicht das Ändern des visuellen Erscheinungsbilds (Thema) der Anwendung. Das ausgewählte Thema wird für zukünftige Sitzungen gespeichert.
- Ansicht > Sprache: Ermöglicht das Ändern der Anzeigesprache der Anwendung. Ein Neustart der Anwendung ist erforderlich, damit die Änderung vollständig wirksam wird. Die ausgewählte Sprache wird gespeichert.
- Hilfe > Anleitungen: Zeigt diese Hilfeinformationen an.
- Hilfe > Über {app_name}: Zeigt Informationen über die Anwendung an, einschließlich Version und Lizenz.

## Konfiguration:
Alle Ihre Sender, Zeitplaneinträge, das ausgewählte Thema und die Spracheinstellung werden automatisch in der Datei '{config_file_name}' gespeichert, die sich im Programmverzeichnis befindet. Diese Datei wird bei jedem Start der Anwendung geladen.