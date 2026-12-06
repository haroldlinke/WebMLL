Datei-Version: 1.13 (2026-12-06) - TIMELINE_V37.md
Gilt für Original-Version 6.13 (2026-12-05)

# Timeline-Editor v37 in WebMLL

## HSV-Anzeige im Timeline Editor2 (2026-12-06)

Bei „HSV-Werte statt RGB-Werte verwenden: Ein“ steht an jeder Kanalnummer H (Farbton), S (Sättigung) oder V (Helligkeit). Vorhandene Kanalnamen bleiben erhalten. Die Wertefelder zeigen Zahlen: x erscheint als Höchstwert der eingestellten Bitauflösung, leere Werte als 0. Das Umschalten allein ändert diese gespeicherten Werte nicht.

Bei eingeschalteter grafischer Anzeige zeigt jede vollständige HSV-Gruppe die resultierende Farbe als Hintergrund und Farbstreifen; der Hinweis nennt H/S/V auf 0–255 skaliert. Unvollständige Gruppen erhalten keine Mischung. Die Vorschau verwendet Standard-HSV (colorsys), sie ist eine Orientierung und bildet die FastLED-Regenbogenkennlinie der Hardware nicht exakt nach. Die RGB-Farbauswahl bleibt im HSV-Modus deaktiviert. Zur RGB-Ansicht zurückschalten stellt die bisherige Darstellung wieder her.

Komponenten: timeline_editor.py 1.04, webmobaledlib.py 6.17 (zentrale VERSION bleibt 6.13), test_timeline_cells.py 1.02; neue Texte in sieben Sprachen. 55 automatisierte Tests erfolgreich. Browserprüfung: HSV einschalten, H/S/V-Beschriftung, Zahlen statt x und Farbstreifen sichtbar. Hardwarevergleich nicht ausgeführt. Nach Installation Anwendung neu starten und Browser neu laden.


## Korrektur: LED-Farbdialog nach Fokuswechsel (2026-12-06)

Beim Verlassen einer Werte-Zelle wurde die gesamte Tabelle samt Kontextmenüs gelöscht. Jetzt werden nur die vorhandenen Grafikflächen aktualisiert, sodass der Menüaufruf erhalten bleibt. Komponenten: timeline_editor.py 1.03, timeline_cells.py 1.01, webmobaledlib.py 6.16; zentrale Version weiterhin 6.13.

Geprüft: 53 automatisierte Tests; im isolierten Windows-Testbrowser eine Zelle bearbeiten, auf einer anderen rechts klicken, LED-Farbe wählen, Dialog öffnen und Rot übernehmen (255/leer/leer, leere Werte entsprechen 0). Firefox am Benutzer-PC war durch die Browserzugriffsbeschränkung nicht direkt prüfbar. Anwendung nach Installation neu starten.


## Timeline Editor2: Zellmenü und RGB-Farbauswahl (2026-12-06)

Rechtsklick auf eine Werte-Zelle bietet wieder Zelle bearbeiten, Kopieren, Ausschneiden, Einfügen, Löschen und LED-Farbe wählen. Die Farbe schreibt die drei RGB-Kanäle im gewählten Schritt; bei 4 Bit ergibt Weiß 15/15/15. Die Anzeige zusammen/separat ändert daran nichts. Vollständige RGB-Gruppen werden anhand des Startkanals bestimmt; im HSV-Modus ist die RGB-Farbauswahl deaktiviert. Kanalbezeichnungen behalten ihre getrennte Zeilenfarbe.

Technik: timeline_editor.py 1.02, neues timeline_cells.py 1.00, webmobaledlib.py Komponente 6.15 mit Mindestversionen; zentrale VERSION bleibt 6.13. Vier neue Texte sind in allen sieben Sprachen enthalten. Ein Fokuswechsel beim Menüöffnen wird vermieden. Zwischenablage unterstützt tabulatorgetrennte Blöcke und intern kopierte Werte als Rückfall. Rückgängig/Wiederholen berücksichtigt Menüänderungen.

Geprüft: 52 automatisierte Tests einschließlich Bitauflösung 1–8, RGB-Gruppen, HSV-Schutz, Einfügen, Undo/Redo, Originalberechnung und PCF-Speichern/Laden. Im isolierten Windows-Browser: alle sechs Menüeinträge, Farbdialog und Weiß als 255/255/255 bei 8 Bit. Hardware und externe Systemzwischenablage auf weiteren Plattformen wurden nicht geprüft.

Prüfschritte: Werte-Zelle rechts anklicken; Weiß wählen und drei passende Kanalwerte kontrollieren; mit 16 Helligkeitswerten 15/15/15 erwarten; Speichern und neu laden; Kopieren, Ausschneiden, Einfügen und Löschen prüfen. Nach Installation Anwendung neu starten und Browser neu laden.


Quelle: TimelineEditor_v37_komplett.zip des Anwenders. Branch: feature/timeline-editor-v37 auf Original 8fc9472 (6.13). Die zentrale VERSION bleibt 6.13; webmobaledlib.py trägt als angepasste Komponente Version 6.17. Der Beitrag bleibt vom M08-Branch unabhängig.

Der angebundene Editor steht im vorhandenen optionalen Reiter Timeline Editor2. Die ursprüngliche Tabellenansicht Timeline Editor bleibt erhalten. Beide verwenden dieselbe Pattern-Arbeitsmappe und deren Datei-, Berechnungs- und Gerätefunktionen. Unser Editor verwendet die Originalansicht intern zusätzlich für ihre Dialoge und Aktionen. Es gibt keinen zweiten Server. Die Originaldemo /timeline2 bleibt als eigenständige Testseite erhalten.

Die Ergebnisanzeige stammt aus der Originalberechnung. Bestehende, nicht dargestellte Einstellungen werden erhalten. Spaltenoperationen und Goto-Ziele verwenden die mitgelieferte v37-Logik. Fehlerhafte Zeiten verhindern Vorschau/Export. Konflikte mit einer zwischenzeitlich geänderten Arbeitsmappe laden den Editor neu. Einbindung und Versionsmarkierungen stehen in den betroffenen Dateien; die Dateitabelle steht im obersten HOC_intern-Eintrag.

## Test-Werkzeugleiste 1.02

Die sechs Aktionen stehen in der gewünschten Reihenfolge: Timeline übertragen (Export zu ProgGen), Timeline abrufen (Import von ProgGen), Timeline simulieren (Test Pattern), Timeline löschen, Neue Timeline (bisheriges Neues Blatt) und Optionen. Neue Timeline bleibt eine benannte Kopie der aktuellen Seite. Blattauswahl, Bild einfügen und Spezialmodus bleiben unverändert. Vorläufige grüne/rote Pfeile ersetzen die noch nicht endgültigen ersten beiden Symbole; die anderen vier sind vorhandene Originalsymbole. Die Originalfunktion für Werkzeugschaltflächen und PGIconSize werden wiederverwendet. Löschen erfordert Bestätigung und schützt Main/Hilfsseiten.

25 Timeline-/Werkzeugleisten-Tests unter Windows erfolgreich. Im Browser wurden Symbolanzeige, Neue Timeline, Simulation und Abbrechen der Löschrückfrage geprüft; eine echte Löschung wurde im Browser nicht ausgeführt. Neue Texte sind in allen sieben Sprachen vorhanden. Auch unter Debian sind alle 25 Tests erfolgreich. Syntax und Paketprüfliste sind in Ordnung. Nach Installation bestehen unter Windows und Debian jeweils alle 50 kombinierten Timeline-/M08-Tests; M08 bleibt unverändert.

## Basis 6.13 (2026-12-06)

Der Beitrag ist auf Original 6.13 aktualisiert und wird im vorhandenen optionalen Reiter Timeline Editor2 angezeigt. Timeline Editor bleibt als Originalansicht erhalten. Beide verwenden dieselbe Pattern-Arbeitsmappe. Die eigenständige Originaldemo /timeline2 bleibt verfügbar. Einschalten: Programm Einstellungen → Spezialeinstellungen → Timeline Editor2 anzeigen (außerhalb des Anfänger-Modus). Alle bisherigen Beiträge sind erhalten.

## Kontextmenü und Beschreibung 1.09

Rechtsklick am unteren Reiter bietet Umbenennen, Duplizieren, Verschieben, Timeline verstecken, Versteckte Timelines und Reiterfarbe. Spaltenbreiten übertragen entfällt. Mindestens eine Timeline bleibt sichtbar; Main und Hilfsblätter bleiben geschützt. Beschreibung bearbeiten bietet Speichern/Abbrechen und nutzt die Originalspeicherung. Reiterfarben und der UI-Kontext beim Neuaufbau wurden korrigiert. 40 Tests auf Windows/Debian erfolgreich; Menü, Umbenennen, Beschreibung speichern, Verstecken/Wiedereinblenden und rote Reiterfarbe im Browser geprüft.

## Bedienung 1.08

Blattreiter stehen unter dem Editor; oben entfällt die Blattauswahl. Die Blattanzeige folgt wieder der Originaleinstellung zum Ein-/Ausblenden. Spezialmodus und der Löschbereich unter Optionen entfallen, Timeline löschen und Bild-Kontextmenüs bleiben erhalten. 34 Tests sowie Blattwechsel und bereinigter Optionsdialog im Browser geprüft.

## Bildskalierung 1.07

Bilder werden proportional auf eine Schrittspaltenbreite skaliert. Zentrierung und Reihenfolge bleiben erhalten. Vorhandene Bilder werden ebenfalls angepasst; die Originaldateien und gespeicherten Bildmaße bleiben unverändert.

## Blattauswahl 1.06

Interne Hilfsblätter werden unabhängig von ShowHiddentables ausgeblendet. Main und Daten-Timelines bleiben auswählbar. Alte Hilfsblatt-Auswahlen werden vor dem Einlesen abgefangen. 34 Timeline-Tests unter Windows erfolgreich.

## Einfüge-Icon 1.05

Das Kamera-Plus ohne Beschriftung steht unter der LED-Tabelle. Es beginnt unter Spalte 2 und folgt nach jedem Einfügen rechts hinter der Bildreihe; Löschen rückt es zurück. Oben entfällt der zusätzliche Einfügeknopf.

## Bilder bearbeiten 1.04

Kamera-Plus fügt neue Bilder unter der Tabelle ab Spalte 2 nach rechts ein. Breite Bilder halten Abstand. Rechtsklick bietet Bild ersetzen (gleicher Platz) oder Bild löschen (nach Rückfrage); danach rückt die Reihe zusammen. Abbrechen verändert nichts, Bilddateien bleiben bestehen. 31 Tests unter Windows/Debian erfolgreich; Menü, Rückfrage, Dateiauswahl und Abbrechen im Browser geprüft. Bestätigtes Löschen und tatsächlicher Ersatz-Upload im Browser sowie Touch bleiben zu prüfen.

## Gelieferte Symbole 1.03

Die Platzhalter wurden durch Buttons_TL.png ersetzt: links grüner Uploadpfeil, rechts roter Downloadpfeil. Die Originaldatei bleibt unverändert, nur der angezeigte Bildausschnitt unterscheidet sich. Funktionen und Übersetzungen bleiben erhalten. Symbole werden als separates Ergänzungspaket geliefert. Bei manueller Installation zuerst das Symbolpaket und anschließend das Änderungspaket entpacken.

## Bildkorrektur 1.01

Die Bildreihe steht wieder mittig unter Spalten 2, 4, 6 usw., alle Bilder auf gleicher Höhe mit einer Zeile Abstand zur letzten LED. Die Tabelle und die Bildreihe verwenden denselben horizontalen Bildlauf. Bildgrößen und gespeicherte Daten bleiben erhalten; ein erneuter Import ist nicht nötig. 19 Timeline-Tests unter Windows und Debian sowie Browserprüfung mit den zehn Originalbildern von HS 5 Plus 2812 2020 erfolgreich.

## Prüfung

16 Regressionstests unter Windows und Debian erfolgreich; ursprünglicher HeadlessSheet-Selbsttest erfolgreich. Die Tests enthalten die acht mitgelieferten Excel-Bitpack-Referenzen, zehn Goto-Fälle sowie echten PCF-Dateirundlauf mit Werten, Zeiten und Farben. 119 Texte wurden mit dem echten Übersetzer in allen sieben Sprachen geprüft.

Im Browser wurden der eingebettete Editor und die vollständige WebMLL-Seite geprüft. Geänderter Name und LED-Wert blieben nach Neuladen erhalten. Einstellungen ließen sich einklappen; die originale Test-Pattern-Vorschau wurde geöffnet und abgespielt. Syntax und Prüfliste werden vor Auslieferung geprüft.

Nach dem Einspielen: 41 kombinierte Timeline-/M08-Tests unter Windows und 41 unter Debian erfolgreich; die Prüflisten beider Installationen sind in Ordnung. M08 bleibt unverändert.

Offen bleiben Hardware, alle alten Dateisammlungen, alle Spezial-/Charlieplexing-Kombinationen, vollständiger Dunkelmodus-/Touch-Test sowie macOS/Raspberry Pi/iPad. Der vorläufige Datenbyte-Hinweis ist keine verbindliche Flash-Speicherberechnung. Eine Browser-Neuladung prüft die laufende Arbeitsmappe; dauerhafte Speicherung ist zusätzlich über den echten Dateirundlauf getestet.

## Änderungspakete und Rückkehr

Das kleine Updatepaket führt den bisherigen Timeline-Beitrag auf Basis 6.05 zu 6.13. Das kumulative Paket enthält nur die Timeline-Ergänzungen gegenüber dem offiziellen Stand 6.13. Die unveränderten Symbole liegen separat in Timeline_Symbole.zip. Sie enthalten nur geänderte Dateien unter python/ und die neue Prüfliste. Dokumentation liegt unter python/Feature_Dokumentation/Timeline_v37/. Keine Symbole, Nutzertabellen oder Zugangsdaten werden mitgeliefert. Kein vollständiges Release.

Vor dem Einspielen werden ersetzte Programmdateien und die Prüfliste gesichert. Zur Rückkehr diese Sicherung wiederherstellen und die Anwendung neu starten. Nutzerdaten werden nicht ersetzt. Nach dem Update muss WebMLL neu gestartet und die Browserseite neu geladen werden.
