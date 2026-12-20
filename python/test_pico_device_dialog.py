# Datei-Version: 1.04 (2026-12-20) - test_pico_device_dialog.py
# ----------------------------------------------------------------------------------------------
# Name:           test_pico_device_dialog.py
# Path:           test_pico_device_dialog.py
# Version:        1.04
# Last Update:    2026-12-20
# Author:         Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.04  2026-12-20  'Andere MobaLedLib Geraete' (Zugzielanzeiger, Servo-Module) erscheinen ohne 'Unbekannte Ports anzeigen' nur mit derselben Hardware wie das Blatt; mit dem Kontrollkaestchen auch die anderer Hardware in der Gruppe 'MobaLedLib Geraete mit anderer Plattform' (waehlbar, OK fragt Sicherheit und Typ); _apply_group bleibt (web_form_comport 1.63). Zeilen mit '# v1.04'
#   1.03  2026-12-20  Eigene ZZA-Plattform und Bild in der Gerätesuche prüfen (Pull Request 247); Bild SoundServo_image.jpg für MLL512V1 (Pull Request 250). Zeilen mit '# v1.03'
#   1.02  2026-11-30  Schreibweise LichtMaschine statt Lichtmaschine in allen Texten und Ausgaben (webmobaledlib 5.74). Zeilen mit '# v5.74'
#   1.01  2026-11-27  Normaler Modus (web_form_comport 1.52): nur Geraete des Typs des Blattes; platforms der Lichtmaschinen_prop.json 1.06 enthaelt auch AM328, ESP32, PICO;
#                     load_platforms liefert auch defaultDevice (web_startpage 1.14). Zeilen mit '# v1.01'
#   1.00  2026-11-26  Neu: Geraeteauswahl fuer die Firmware-Installation des Pico (web_form_comport 1.45, _fw_mode): nur Pico-Geraete, auch unbekannte und andere MobaLedLib Geraete
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_pico_device_dialog.py

Prueft die Regeln der Geraeteauswahl im Firmware-Modus ohne Browser: Liste (nur Pico-Geraete, Servo-Module waehlbar), Blatt und Build Optionen bleiben unveraendert.
Die Anschlussliste des Rechners wird ersetzt, es wird kein Anschluss geoeffnet."""
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
os.environ["MLL_DATA_DIR"] = tempfile.mkdtemp(prefix="mll_test_")
sys.path.insert(0, ROOT)
os.chdir(ROOT)


def port(device, vid, desc, pid=0x0001, serial=""):
    return SimpleNamespace(device=device, description=desc, hwid="USB VID:PID=%04X:%04X" % (vid, pid), vid=vid, pid=pid, serial_number=serial)


PORTS = [port("COM3", 0x1A86, "USB-SERIAL CH340 (COM3)", 0x7523),                 # Nano
         port("COM4", 0x10C4, "Silicon Labs CP210x USB to UART Bridge (COM4)", 0xEA60),  # ESP32
         port("COM5", 0x2E8A, "USB Serial Device (COM5)", 0x000A, "E661"),         # Pico
         port("COM6", 0x2E8A, "USB Serial Device (COM6)", 0x000A, "E662"),         # Pico, spaeter als Servo-Modul erkannt
         port("COM7", 0x0403, "FTDI Geraet (COM7)", 0x6001),                        # FTDI: gilt als Nano
         port("COM8", 0x1234, "Mystery Device (COM8)", 0x0001)]                    # keinem Typ zuzuordnen


class FirmwareDeviceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import no_tk
        no_tk.install()
        from headless.headless_app_controller import HeadlessAppController
        import userdata
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        cls.wb = HeadlessProgGeneratorPage(ctrl).workbook
        import proggen.F00_mainbuttons as F00
        import proggen.M07_COM_Port as M07
        import proggen.M07_COM_Port_New as M07New
        cls.F00, cls.M07, cls.M07New = F00, M07, M07New

    def setUp(self):
        self.form = self.F00.Select_COM_Port_UserForm
        self.original = self.M07.portlist.comports
        self.M07.portlist.comports = lambda include_links=False: list(PORTS)
        self.saved = (self.M07New.Ident_Send_Keepalive, self.M07New._Ident_Post)
        self.M07New.Ident_Send_Keepalive = lambda *a, **k: None
        self.M07New._Ident_Post = lambda *a, **k: None
        self.form._info_refresh = lambda *a, **k: None                        # keine Abfrage ueber die Anschluesse
        self.form._info, self.form._boot, self.form._boot_busy = {}, {}, set()
        self.form._rows, self.form._sel_dev, self.form._prev_devs, self.form._old_comport = [], None, None, None
        self.form._stored_port = ""
        self.form._show_unknown = False
        self.form._fw_platform, self.form._sel_user = "", False
        self.form._fw_mode = True

    def tearDown(self):
        self.form._fw_mode = False
        self.M07.portlist.comports = self.original
        self.M07New.Ident_Send_Keepalive, self.M07New._Ident_Post = self.saved
        self.M07.SERVO_PORTS.pop("COM6", None)
        self.form.__dict__.pop("_sheet_group", None)  # v1.04: Blatt wieder aus der Arbeitsmappe

    def test_only_pico_devices_are_listed(self):
        self.form._compute_new()
        self.assertEqual([r["dev"] for r in self.form._rows], ["COM5", "COM6"])        # Nano, ESP32 und das unbekannte Geraet fehlen
        self.assertEqual({r["typ"] for r in self.form._rows}, {"Pico"})

    def test_unknown_ports_with_checkbox(self):
        self.form._show_unknown = True                                                 # Kontrollkaestchen eingeschaltet
        self.form._compute_new()
        rows = {r["dev"]: r["typ"] for r in self.form._rows}
        self.assertEqual(rows, {"COM5": "Pico", "COM6": "Pico", "COM8": "unbekannt"})  # Nano und ESP32 bleiben ausgeschlossen
        self.assertTrue(all(self.form._is_selectable(r) for r in self.form._rows))

    def test_no_image_for_other_mobaledlib_devices(self):
        self.M07.SERVO_PORTS["COM6"] = "Servo"
        self.form._compute_new()
        self.form._sel_dev = "COM5"
        self.assertTrue(self.form._board_view()["image"])                              # Pico: Bild
        self.form._sel_dev = "COM6"
        self.assertEqual(self.form._board_view()["image"], "")                         # Andere MobaLedLib Geraete: kein Bild

    def test_device_with_same_platform_as_firmware_is_preferred(self):
        self.form._fw_platform = "MLL512V1"
        self.form._info["COM6"] = (0, {"kind": "servo", "type": "PICOSERVO", "ver": "1.0", "platform": "MLL512V1"}, 1)
        self.form._info["COM5"] = (0, {"platform": "PICO", "ver": "1.0"}, 1)
        self.form._compute_new()
        self.assertEqual(self.form._sel_dev, "COM6")                                   # COM5 waere sonst die erste Zeile
        self.form._sel_dev, self.form._sel_user = "COM5", True                         # eigene Wahl des Anwenders bleibt
        self.form._compute_new()
        self.assertEqual(self.form._sel_dev, "COM5")

    def test_without_platform_the_first_device_is_selected(self):
        self.form._fw_platform = ""
        self.form._info["COM6"] = (0, {"kind": "servo", "type": "PICOSERVO", "ver": "1.0", "platform": "MLL512V1"}, 1)
        self.form._compute_new()
        self.assertEqual(self.form._sel_dev, "COM5")

    def test_identity_string_is_parsed_tolerantly(self):
        kv = self.M07New._Kv
        for typ in ("PICOSERVO", "PICOSOUND", "PICO2X3"):                              # die Zeilen der Geraete
            self.assertEqual(kv("~MLLINFO type=%s platform=MLL512V1 ver=1.1\r\n" % typ, "~MLLINFO "),
                             {"type": typ, "platform": "MLL512V1", "ver": "1.1"})
        base = {"type": "PICOSERVO", "platform": "MLL512V1", "ver": "1.1"}
        cases = [
            "~MLLINFO type=PICOSERVO platform=MLL512V1 ver=1.1 neu=abc",               # unbekannter Schluessel wird ignoriert
            "~MLLINFO neu=abc type=PICOSERVO platform=MLL512V1 ver=1.1 nochmehr=1=2",
            "~MLLINFO type=PICOSERVO platform=MLL512V1 ver=1.1 allein",                # Eintrag ohne =
            "~MLLINFO TYPE=picoservo Platform=MLL512V1 VER=1.1",                       # Gross-/Kleinschreibung
            "~MLLINFO type=\"PICOSERVO\" platform='MLL512V1' ver=1.1",                  # Anfuehrungszeichen
            "~MLLINFO type=PICOSERVO,platform=MLL512V1;ver=1.1",                       # Komma und Semikolon
            "rst:0x1 (POWERON) ~MLLINFO   type=PICOSERVO   platform=MLL512V1\tver=1.1\x00",   # Zeichen davor, mehrere Trenner, Steuerzeichen
            "~MLLINFO type = PICOSERVO platform = MLL512V1 ver = 1.1",                 # Leerzeichen um das =
        ]
        for line in cases:
            got = kv(line, "~MLLINFO ")
            for key, value in base.items():
                self.assertEqual(got.get(key), value, line)
        self.assertIsNone(kv("~MLLINFO", "~MLLINFO "))                                  # Echo des Befehls ohne Angaben
        self.assertEqual(kv("~MLLINFO ", "~MLLINFO "), {})
        self.assertEqual(self.M07New.Parse_Kv("a=1 a=2"), {"a": "1"})                  # doppelter Schluessel: der erste gilt
        self.assertEqual(self.M07New.Parse_Kv(None), {})

    def test_allowed_protocols_come_from_the_machine_list(self):
        from _web import web_startpage as SP
        self.assertEqual(SP.protocols_for_platform("PICO"), ["DCC"])                     # PicoZero und MoLLi: nur DCC
        self.assertEqual(SP.protocols_for_platform("ESP32"), ["DCC", "LNet", "CAN", "Selectrix"])
        self.assertEqual(SP.protocols_for_platform("AM328"), ["DCC", "LNet", "CAN", "Selectrix"])   # Classic: alle (Mini nur DCC), Vereinigung
        self.assertIsNone(SP.protocols_for_platform("MLL512V1"))                         # kein Lichtmaschinen-Eintrag (isCentral aus)
        self.assertIsNone(SP.protocols_for_platform(None))

    def test_missing_or_empty_image_is_detected(self):
        from _web import web_startpage as SP
        self.assertTrue(SP.image_exists(ROOT, "LED_image.png"))
        self.assertFalse(SP.image_exists(ROOT, ""))                                     # leer: leeres Bild
        self.assertFalse(SP.image_exists(ROOT, None))
        self.assertFalse(SP.image_exists(ROOT, "gibt_es_nicht.png"))                   # Datei fehlt: leeres Bild
        self.assertFalse(SP.image_exists(ROOT, "../csv/Lichtmaschinen_prop.json"))     # nur Dateien aus dem Ordner images

    def test_devices_and_platforms_are_separate_lists(self):
        from _web import web_startpage as SP
        machines = SP.load_machines(ROOT)
        # self.assertEqual([m["key"] for m in machines], ["Classic", "Mini", "Pro", "PicoZero", "MoLLi"])   # nur Lichtmaschinen  # v1.01 (entfallen)
        import json  # v1.01
        with open(os.path.join(ROOT, "csv", "Lichtmaschinen_prop.json"), encoding="utf-8") as fh:  # v1.01
            data = json.load(fh)  # v1.01
        self.assertEqual([m["key"] for m in machines], [d["key"] for d in data["devices"]])  # v1.01: nur Lichtmaschinen (devices), auch mit weiteren Eintraegen (Uno)
        self.assertTrue({"Classic", "Mini", "Pro", "PicoZero", "MoLLi"} <= {m["key"] for m in machines})  # v1.01
        self.assertTrue(all("isCentral" not in m for m in machines))
        platforms = {m["platform"]: m for m in SP.load_platforms(ROOT)}
        # self.assertEqual(set(platforms), {"MLL512V1", "MLLS88GWV1"})  # v1.01 (entfallen)
        # self.assertEqual(set(platforms), {"AM328", "ESP32", "PICO", "MLL512V1", "MLLS88GWV1"})  # v1.01: Lichtmaschinen_prop.json 1.06 nennt auch die Plattformen der Lichtmaschinen (Namen der Gruppen in den Hardware Optionen)  # v1.03 (entfallen)
        self.assertEqual(set(platforms), {"AM328", "ESP32", "PICO", "MLL512V1", "MLLS88GWV1", "ZZA"})  # v1.03
        for entry in platforms.values():
            # self.assertEqual(set(entry), {"platform", "name", "text", "image"})  # v1.01 (entfallen)
            self.assertEqual(set(entry), {"platform", "name", "text", "image", "defaultDevice", "sortPriority"})  # v1.01: web_startpage 1.14, 1.15
        self.assertIn("Selectrix", SP.supported_protocols("Classic"))                    # Feld protocols (frueher centrals)
        self.assertNotIn("Selectrix", SP.supported_protocols("PicoZero"))
        self.assertEqual(SP.machine_for_port_type("Pico"), "PicoZero")

    def test_platform_name_and_image(self):
        import json
        import tempfile
        from _web import web_startpage as SP
        with tempfile.TemporaryDirectory() as base:
            os.makedirs(os.path.join(base, "csv"))
            os.makedirs(os.path.join(base, "images"))
            open(os.path.join(base, "images", "mit.png"), "wb").write(b"x")
            data = {"devices": [{"key": "A", "name": "LichtMaschine A", "platform": "PICO", "board": "Pico", "protocols": ["DCC"]}],  # v5.74
                    "platforms": [{"platform": "P1", "name": "Mit Bild", "image": "mit.png"}, {"platform": "P2", "name": "Ohne Bild", "image": ""},
                                  {"platform": "P3", "name": "Datei fehlt", "image": "fehlt.png"}]}
            with open(os.path.join(base, "csv", "Lichtmaschinen_prop.json"), "w", encoding="utf-8") as fh:
                json.dump(data, fh)
            self.assertEqual(SP.platform_name("P1", base), "Mit Bild")
            self.assertEqual(SP.platform_name("p2", base), "Ohne Bild")                  # Gross-/Kleinschreibung egal
            self.assertEqual(SP.platform_name("PICO", base), "LichtMaschine A")          # nicht in platforms: die devices  # v5.74
            self.assertIsNone(SP.platform_name("UNBEKANNT", base))
            self.assertEqual(SP.platform_image("P1", base), "mit.png")
            self.assertIsNone(SP.platform_image("P2", base))                             # kein Bild eingetragen
            self.assertIsNone(SP.platform_image("P3", base))                             # Datei nicht gefunden
            self.assertIsNone(SP.platform_image("PICO", base))                           # devices haben hier kein Plattform-Bild
            self.assertIsNone(SP.platform_image("", base))

    def test_sound_servo_platform_has_image(self):  # v1.03
        from _web import web_startpage as SP  # v1.03
        self.assertEqual(SP.platform_image("MLL512V1"), "SoundServo_image.jpg")    # Lichtmaschinen_prop.json, platforms: Sound/Servo/2x3  # v1.03

    def test_dialog_image_comes_from_platforms_when_available(self):
        from _web import web_startpage as SP
        original = SP.platform_image
        SP.platform_image = lambda plat, base_dir=None: "PICO_image.png" if plat == "MLL512V1" else None
        try:
            self.form._compute_new()
            self.form._info["COM6"] = (0, {"kind": "servo", "type": "PICOSERVO", "ver": "1.0", "platform": "MLL512V1"}, 1)
            self.M07.SERVO_PORTS["COM6"] = "1.0"
            self.form._compute_new()
            self.form._sel_dev = "COM6"
            self.assertEqual(self.form._board_view()["image"], "/mll_images/PICO_image.png")       # Bild der Plattform, auch bei 'Andere MobaLedLib Geraete'
            self.form._info["COM6"] = (0, {"kind": "servo", "type": "PICOSERVO", "ver": "1.0", "platform": "UNBEKANNT"}, 1)
            self.assertEqual(self.form._board_view()["image"], "")                                  # kein Bild bekannt: wie bisher keines
            self.form._sel_dev = "COM5"
            self.assertTrue(self.form._board_view()["image"])                                       # Pico: Bild des Boards
        finally:
            SP.platform_image = original

    def test_zza_platform_image_in_device_search_and_selection_with_confirmation(self):  # v1.03  # v1.04
        self.M07.SERVO_PORTS["COM6"] = "1.03"  # v1.03
        self.form._info["COM6"] = (0, {"kind": "other", "type": "ZUGZIELANZEIGER", "ver": "1.03", "platform": "ZZA"}, 1)  # v1.03
        self.form._compute_new()  # v1.03
        self.form._sel_dev = "COM6"  # v1.03
        self.assertEqual(self.form._device_platform("COM6"), "ZZA")  # v1.03
        self.assertEqual(self.form._board_view()["image"], "/mll_images/ZZA_image.png")  # v1.03
        self.form._fw_mode = False  # v1.03
        row = self.form._row("COM6")  # v1.04
        self.assertTrue(self.form._is_selectable(row))  # v1.04: waehlbar, OK fragt nach
        self.assertTrue(self.form._needs_confirm(row))  # v1.04: OK fragt 'Anderes MobaLedLib Geraet verwenden?'
        self.form._sheet_group = lambda: "Pro"  # v1.04: COM6 hat Pico-Hardware: anderer Typ, OK fragt zusaetzlich den Typ der LichtMaschine
        self.assertTrue(self.form._is_other_type(row))  # v1.04
        self.assertTrue(self.form._not_auto(row))  # v1.04: nie von selbst gewaehlt
        self.form._sheet_group = lambda: "Pico"  # v1.04: gleiche Hardware: keine Typabfrage
        self.assertFalse(self.form._is_other_type(row))  # v1.04

    def test_other_mobaledlib_devices_same_hardware_always_other_hardware_with_the_box(self):  # v1.04
        self.form._fw_mode = False  # v1.04: LichtMaschine
        self.M07.SERVO_PORTS["COM4"] = "1.03"  # v1.04: ZZA am ESP32 (CP210x)
        self.M07.SERVO_PORTS["COM5"] = "1.0"  # v1.04: Servo-Modul am Pico
        self.form._info["COM4"] = (0, {"kind": "other", "type": "ZUGZIELANZEIGER", "ver": "1.03", "platform": "ZZA"}, 1)  # v1.04
        self.form._info["COM5"] = (0, {"kind": "servo", "type": "PICOSERVO", "ver": "1.0", "platform": "MLL512V1"}, 1)  # v1.04
        try:  # v1.04
            for sheet, same, other in (("Pro", "COM4", "COM5"), ("Pico", "COM5", "COM4")):  # v1.04
                self.form._sheet_group = lambda sheet=sheet: sheet  # v1.04
                self.form._show_unknown = False  # v1.04
                self.form._compute_new()  # v1.04
                groups = {r["dev"]: r["group"] for r in self.form._rows}  # v1.04
                self.assertEqual(groups.get(same), "Servo", sheet)  # v1.04: gleiche Hardware: 'Andere MobaLedLib Geraete'
                self.assertNotIn(other, groups, sheet)  # v1.04: ohne Kontrollkaestchen kein Geraet anderer Hardware
                self.form._show_unknown = True  # v1.04
                self.form._compute_new()  # v1.04
                rows = {r["dev"]: r for r in self.form._rows}  # v1.04
                self.assertEqual(rows[other]["group"], "Fremd", sheet)  # v1.04: mit dem Kontrollkaestchen in 'MobaLedLib Geraete mit anderer Plattform'
                self.assertEqual(rows[other]["typ"], "Servo")  # v1.04
                self.assertTrue(self.form._is_selectable(rows[other]))  # v1.04: in ProgGen waehlbar
                self.assertTrue(self.form._needs_confirm(rows[other]) and self.form._is_other_type(rows[other]))  # v1.04: Sicherheit und Typ
                self.assertNotIn(self.form._sel_dev, (other,))  # v1.04: nie von selbst gewaehlt
        finally:  # v1.04
            self.M07.SERVO_PORTS.pop("COM4", None)  # v1.04
            self.M07.SERVO_PORTS.pop("COM5", None)  # v1.04

    def test_identified_devices_of_other_hardware_are_grouped_and_listed_last(self):  # v1.04
        self.form._fw_mode = False  # v1.04
        self.form._sheet_group = lambda: "Pro"  # v1.04
        self.form._show_unknown = True  # v1.04
        self.form._compute_new()  # v1.04
        order = [(r["group"] if "group" in r else r["typ"], r["dev"]) for r in self.form._rows]  # v1.04
        groups = [g for g, _d in order]  # v1.04
        self.assertEqual(groups[0], "Pro")  # v1.04: der Typ des Blatts zuerst
        self.assertLess(groups.index("Fremd"), groups.index("unbekannt"))  # v1.04
        self.assertEqual(sorted({d for g, d in order if g == "Fremd"}), ["COM3", "COM5", "COM6", "COM7"])  # v1.04: Nano (COM3, COM7) und Pico (COM5, COM6)

    def test_ok_with_confirmed_zza_registers_it_for_the_upload(self):  # v1.04
        import asyncio  # v1.04
        from headless import headless_firmware_identity as ID  # v1.04
        self.form._fw_mode = False  # v1.04
        self.M07.SERVO_PORTS["COM6"] = "1.03"  # v1.04
        self.form._info["COM6"] = (0, {"kind": "other", "type": "ZUGZIELANZEIGER", "ver": "1.03", "platform": "ZZA"}, 1)  # v1.04
        self.form._sheet_group = lambda: "Pico"  # v1.04: COM6 hat Pico-Hardware (VID 2E8A)
        self.form._compute_new()  # v1.04
        self.form._sel_dev = "COM6"  # v1.04
        saved = (self.form._apply_nano_bootloader, self.form._apply_esp32_chip)  # v1.04
        self.form._apply_nano_bootloader = lambda *a, **k: None  # v1.04
        self.form._apply_esp32_chip = lambda *a, **k: None  # v1.04
        ID._CONFIRMED.clear()  # v1.04
        try:  # v1.04
            asyncio.run(self.form._before_accept(self.form._row("COM6")))  # v1.04
            self.assertTrue(ID.is_confirmed_foreign("com6", "LICHTMASCHINE", "ZUGZIELANZEIGER"))  # v1.04
            self.assertFalse(ID.is_confirmed_foreign("COM6", "LICHTMASCHINE", "PICOSERVO"))  # v1.04: andere Firmware: wieder gesperrt
        finally:  # v1.04
            self.form._apply_nano_bootloader, self.form._apply_esp32_chip = saved  # v1.04
            ID._CONFIRMED.clear()  # v1.04

    def test_other_mobaledlib_devices_are_selectable(self):
        self.M07.SERVO_PORTS["COM6"] = "Servo"                                         # als Servo-Modul erkannt
        self.form._compute_new()
        rows = {r["dev"]: r for r in self.form._rows}
        self.assertEqual(rows["COM6"]["typ"], "Servo")
        self.assertTrue(self.form._is_selectable(rows["COM6"]))
        self.form._fw_mode = False
        self.assertTrue(self.form._is_selectable(rows["COM6"]))                        # v1.04: auch als Lichtmaschine waehlbar (OK fragt nach)

    def test_stored_port_that_is_gone_is_not_listed(self):
        self.form._stored_port = "COM9"
        self.form._compute_new()
        self.assertNotIn("COM9", [r["dev"] for r in self.form._rows])

    def test_sheet_is_not_touched(self):
        self.assertEqual(self.form._sheet_group(), "Pico")  # Firmware-Auswahl: kein Blatt, alle Geraete gelten als Pico
        self.assertFalse(self.form._apply_group("Classic"))
        self.assertFalse(self.form._apply_group("Pro"))

    def test_placeholder_port_is_no_device(self):
        for value in ("COM?", "NO DEVICE", "999", "-3", "", None):
            self.assertEqual(self.form._norm_port(value), "", value)
        self.assertEqual(self.form._norm_port("COM3"), "COM3")
        self.form._fw_mode = False
        self.M07.portlist.comports = lambda include_links=False: []           # kein Geraet angeschlossen
        self.form._stored_port = self.form._norm_port("COM?")
        self.form._compute_new()
        self.assertEqual(self.form._rows, [])                                 # keine Zeile COM?
        self.assertIsNone(self.form._sel_dev)                                 # nichts gewaehlt

    def test_normal_mode_is_unchanged(self):
        self.form._fw_mode = False
        self.form._compute_new()
        devs = [r["dev"] for r in self.form._rows]
        self.assertIn("COM3", devs)
        # self.assertIn("COM4", devs)  # v1.01 (entfallen: web_form_comport 1.52 zeigt nur Geraete des Typs des Blattes)
        # self.assertIn("COM5", devs)  # v1.01 (entfallen)
        self.assertNotIn("COM4", devs)  # v1.01: ESP32 und Pico fehlen bei einem Classic-Blatt
        self.assertNotIn("COM5", devs)  # v1.01


if __name__ == "__main__":
    unittest.main(verbosity=2)
