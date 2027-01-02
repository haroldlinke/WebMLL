# Datei-Version: 1.00 (2027-01-02) - test_write_timeout_z21.py
# ----------------------------------------------------------------------------------------------
# Name:           test_write_timeout_z21.py
# Path:           test_write_timeout_z21.py
# Version:        1.00
# Last Update:    2027-01-02
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2027-01-02  Neu: 'Write timeout' beim Übertragen der Konfiguration, während der Sendethread (Z21-Abfrage ?*) auf denselben Anschluss schreibt
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_write_timeout_z21.py

Der Ersatzanschluss meldet wie pyserial unter Windows 'Write timeout', sobald zwei Threads zugleich schreiben. Der Sendethread ist der echte aus _web/web_serial.py."""
import threading
import time
import types
import unittest

from _web import web_serial
from _web.web_z21 import Z21Simulator
from headless import headless_dyn_config as DC


class OverlappedPort:
    """Schreiben dauert einige Millisekunden, zwei Schreiber zugleich scheitern"""
    is_open = True

    def __init__(self, on_line):
        self.on_line, self.busy, self.overlaps, self.polls = on_line, False, 0, 0

    def write(self, data):
        if self.busy:
            self.overlaps += 1
            raise OSError("Write timeout")
        self.busy = True
        time.sleep(0.003)
        self.busy = False
        text = data.decode("ascii")
        self.polls += text.count("?*")
        self.on_line(text)
        return len(data)

    def flush(self):
        pass


class Controller(web_serial.SerialMixin):
    def getConfigData(self, _key):
        return 272

    def _connection_lost(self, port):
        self.lost = True


def make_controller():
    ctrl = Controller()
    ctrl._serial_init()
    ctrl.lost, ctrl.received = False, 0
    ctrl.ARDUINO_startmessage = "LEDs_AutoProg Ver 3: ESP32 3.6.0 01.01.27 20:33,262,0,0,0,0,0,0,1,0,9"  # ESP32: ganze Zeile in einem Schreibvorgang

    def answer(line):
        if not line.startswith("~MLLCFG "):
            return
        word = line.split()
        if word[1] == "BEGIN":
            text = "READY"
        elif word[1] == "DATA":
            ctrl.received = int(word[2]) + len(word[3]) // 2
            text = "ACK %d" % ctrl.received
        else:
            text = "OK"
        # wie das Gerät: die Antwort kommt erst einige Millisekunden nach dem Schreiben, dazwischen ist die Sperre frei
        threading.Timer(0.005, ctrl.cfg_lines.put, args=("~MLLCFG " + text + "\n",)).start()
    ctrl.arduino = OverlappedPort(answer)
    return ctrl


class WriteTimeoutTests(unittest.TestCase):
    def test_sendethread_und_uebertragung_zugleich(self):
        ctrl = make_controller()
        stop = threading.Event()

        def poll():
            while not stop.wait(0.01):                       # viel dichter als in Wirklichkeit (100 ms), aber ohne die Leitung zu überlasten
                ctrl.send_to_ARDUINO("?*\n")
        thread = threading.Thread(target=poll, daemon=True)
        link = DC.SharedLink(ctrl)
        thread.start()
        try:
            DC.send_blob(link, bytes(5000))
        finally:
            stop.set()
            thread.join()
            link.close()
        self.assertEqual(ctrl.received, 5000)
        self.assertGreater(ctrl.arduino.polls, 0)                # es wurde wirklich zugleich gesendet
        self.assertEqual(ctrl.arduino.overlaps, 0)
        self.assertFalse(ctrl.lost)

    def test_belegte_sperre_meldet_fehler(self):
        ctrl = make_controller()
        link = DC.SharedLink(ctrl)
        link.WRITE_LOCK_TIMEOUT = 0.05
        ready, stop = threading.Event(), threading.Event()

        def hold():
            with ctrl._write_lock:
                ready.set()
                stop.wait(5)
        thread = threading.Thread(target=hold, daemon=True)
        thread.start()
        ready.wait(5)
        try:
            with self.assertRaises(DC.DynConfigError):
                link.send("~MLLCFG INFO")
        finally:
            stop.set()
            thread.join()

    def test_z21_abfrage_pausiert(self):
        sent = []
        ctrl = types.SimpleNamespace(cfg_lines=object(), send_to_ARDUINO=sent.append)
        server = types.SimpleNamespace(ctrl=ctrl, poll_count=0, rmbus_interval=lambda: 0.005, _connected=lambda: True,
                                       core=types.SimpleNamespace(client_RMBUS_GETDATA_dict={"client": 1}))
        stop = threading.Event()
        thread = threading.Thread(target=Z21Simulator._poll_loop, args=(server, stop), daemon=True)
        thread.start()
        time.sleep(0.05)
        self.assertEqual(sent, [])                               # während der Übertragung keine Abfrage
        ctrl.cfg_lines = None
        end = time.time() + 2
        while not sent and time.time() < end:
            time.sleep(0.005)
        stop.set()
        thread.join()
        self.assertTrue(sent)                                    # danach geht es weiter


if __name__ == "__main__":
    unittest.main()
