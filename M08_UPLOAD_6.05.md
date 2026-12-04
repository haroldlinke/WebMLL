Datei-Version: 1.00 (2026-12-04) - M08_UPLOAD_6.05.md
Gilt für Original-Version 6.05 (2026-12-03)

# Gemeinsamer Build und Upload über M08

Der Beitrag baut auf Original-Git 468870b91f8c434ee4b82669f3e6445896b07282 und dem identischen Release V3.6.0-6.05 auf. Die Programmvariable VERSION bleibt 6.05. Die einzelnen Dateiversionen werden erhöht; der Maintainer vergibt die spätere Releaseversion.

## Verhalten

Programmgenerator, Timeline/Patterngenerator und ESP32-Erstfirmware nutzen die M08-Adapter und denselben PlatformIO-/Prozessunterbau. Die vorhandene USB/WLAN-Auswahl bleibt bestehen. USB verwendet die originale Anschluss- und Boarderkennung; der eingetragene WLAN-Hostname ergänzt die Auswahl. Es wird keine neue automatische Netzwerksuche eingeführt.

Nano alt/neu/Full und Uno bleiben USB-Geräte. Vorhandene Nano-HEX-Dateien werden unverändert mit dem bisherigen Verfahren übertragen. Pico behält die Originalentscheidung zwischen picotool und mbed. Beim mbed-Verfahren wird zuerst kompiliert, dann der Bootmodus ausgelöst und zuletzt ohne COM-Portangabe über das Laufwerk hochgeladen. Die ESP32-Firmware wird einmal gebaut und anschließend mit dem gewählten Protokoll übertragen. Die optionale Arduino-Entwicklungsumgebung bleibt ein eigener Compileradapter.

Die Fortschrittsanzeige behält read1, UTF-8, ANSI und Wagenrücklauf bei. Abbruch/Zeitüberschreitung beenden den Prozessbaum. Ein abgebrochener Build oder ein Abbruch zwischen Pico-Schritten löst keinen nachfolgenden Upload aus. Nur Kompilieren überträgt nichts. Geheimnisse stehen nicht in PlatformIO-Befehlsargumenten und werden in der Ausgabe maskiert. Temporäre Protokolldateien werden nach dem Vorgang entfernt.

Die Korrekturen des Originals für NanoFull unter Linux, Pico-Treiber, PlatformIO-Kernordner, Geräteidentität und schnelle Konfiguration über eine passende vorhandene EFFECT-Verbindung bleiben erhalten.

## Prüfungen

- Windows: 140 Softwaretests erfolgreich; anschließend 25 M08-Tests nach abschließender Bereinigung erneut erfolgreich.
- Debian-VM: 139 Tests erfolgreich, davon 7 Tests plattformbedingt ausgelassen. Ein weiterer unveränderter Originaltest simuliert Windows-Laufwerke mit os.path und ist deshalb nur unter Windows gewertet (`test_windows_drive_folder_wins_when_present`).
- Windows und Debian: echter Backend-Start mit jeweils frischem Datenordner erfolgreich.
- Echter Übersetzer für DE/EN/NL/FR/IT/ES/DA geprüft.
- Syntaxprüfung aller geänderten Python-Dateien erfolgreich. Änderungspakete werden gegen das Original-ZIP aufgebaut; die Prüfliste der zusammengesetzten Testinstallation wird neu erzeugt und vollständig geprüft.

Noch offen: echte Uploads, WLAN-Einrichtung, Neustart und Wiederverbinden an Nano/Pico/ESP32; macOS/Raspberry Pi; Browser-/Tablet-Bedienung. Die Softwaretests ersetzen diese Hardwareprüfung nicht. Die konkrete Prüfliste steht in install/BETATEST_Checkliste.md.

## Pakete und Rückkehr

Das kleine und das kumulative Änderungspaket basieren beide auf Original 6.05, da dies der erste Stand des neu aufgebauten Beitrags auf dieser Basis ist. Sie enthalten ausschließlich geänderte Dateien unter python/, die aktualisierte Prüfliste und diese Dokumentation mit beiden HOC-Dateien unter python/Feature_Dokumentation/. Es wird kein vollständiges Release veröffentlicht. Symbole, Nutzertabellen und Zugangsdaten sind nicht enthalten.

Vor dem Einspielen die Anwendung beenden und eine Sicherung der ersetzten Programmdateien anlegen. Nutzerdaten werden nicht verändert. Zur Rückkehr die gesicherten Programmdateien und die zugehörige Prüfliste wiederherstellen. Der Quellcodebeitrag enthält keine neue release_manifest.json; Release-Metadaten führt der Maintainer.

Die vollständige Datei-/Versionstabelle steht im obersten Beitrag von HOC_intern.md.
