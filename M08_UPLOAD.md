Datei-Version: 1.02 (2026-12-07) - M08_UPLOAD.md
Gilt für Original-Version 6.20 (2026-12-07)

# Gemeinsamer Build und Upload über M08

Basis ist main 504ce224 (6.20). Der Branch heißt feature/m08-upload-6.20 und basiert auf 6.20. Der frühere Branchname feature/m08-upload-6.05 wurde auf Wunsch des Anwenders ersetzt. Die zentrale Programmversion wird für diesen Beitrag nicht eigenständig erhöht.


## Beitrag M08 auf aktueller Basis 6.20 (2026-12-07)

Basis: main 504ce224 (Release V3.6.0-6.20). Die zentrale VERSION und die Hauptprogrammversion bleiben 6.20. Die bereits in main enthaltenen Timeline-Änderungen werden nicht erneut als Beitrag geliefert. Die aktuellen Korrekturen für Zeilenmarkierung, Duplizieren und Icon-Spalte bleiben erhalten.

Programmgenerator, Timeline-Direktübertragung und ESP32-Minimalfirmware verwenden die gemeinsamen M08-/PlatformIO-Adapter. Nano alt/neu/Full und Uno behalten USB und vorhandene HEX-Dateien; Pico behält die Originalentscheidung picotool/mbed, Bootmodus erst nach erfolgreichem Build; ESP32 behält USB/WLAN-Auswahl und einen gemeinsamen Build. Schnelle Konfiguration, Prozessabbruch, Fortschritt, Pfade mit Leerzeichen/Umlauten und Passwortmaskierung bleiben erhalten. Mindestversionen der gemeinsamen Module sind im Hauptprogramm ergänzt.

| Datei | Version | Änderung gegenüber main 6.20 |
|---|---|---|
| proggen/M08_ARDUINO.py | 1.47 | Gemeinsame Build-/Uploadadapter und Pico-Schrittkette |
| headless/headless_upload.py | 1.06 | Gemeinsamer Prozessunterbau |
| headless/headless_esp32_ota.py | 1.20 | OTA-Adapter |
| mlpyproggen/Prog_Generator.py | 1.16 | Gemeinsame Prozessausführung |
| proggen/M07_COM_Port.py | 1.23 | Gemeinsame Zielauswahl |
| proggen/M42_Dyn_Config.py | 1.16 | AVR-Werkzeugpfade aus M08 |
| _web/web_esp32_ota.py | 1.14 | USB-Ziele im vorhandenen Auswahlfenster |
| LEDs_AutoProg/ESP32Extensions.h | 1.05 | Gespeichertes WLAN erneut verbinden |
| webmobaledlib.py | 6.20 | Adapter-Aufrufe und Mindestversionen, keine eigene Releasezählung |
| test_m08_upload.py | 1.07 | Firmwareversion gegen aktuelle VERSION prüfen |

Tests: 147 Windows-Softwaretests erfolgreich (M08, Konfiguration, ESP32-Pfade, Pico, Timeline und Ansichten). Isolierter Linux-Branchtest: 147 Tests erfolgreich, davon ein plattformspezifischer Test übersprungen. Die laufende VM-Installation wurde dabei nicht verändert. Hardware-Upload, reale USB-/WLAN-Wiederverbindung, macOS, Raspberry Pi und Tablet nicht geprüft.

Vorhandene M08-Laufzeitdateien werden gegenüber 6.05 nicht neu entworfen, sondern mit der aktuellen Basis zusammengeführt. Beitrag und Dokumentation enthalten keine Zugangsdaten oder Nutzertabellen.
