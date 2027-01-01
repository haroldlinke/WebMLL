# Datei-Version: 1.01 (2027-01-01) - test_servo_anim_dm.py
# ----------------------------------------------------------------------------------------------
# Name:           test_servo_anim_dm.py
# Path:           test_servo_anim_dm.py
# Version:        1.01
# Last Update:    2027-01-01
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2027-01-01  Vorgabe der Option bei neuer und vorhandener Installation, Kennungen der Elemente mit NiceGUI 3 und 4 (Version 7.40)
#   1.00  2027-01-01  Neu: Servotyp 'Servo DM' der Servo Animation nur mit der Option 'DM Servo Einstellungen anzeigen' (Version 7.39)
# ----------------------------------------------------------------------------------------------
"""Servo Animation: wann der Servotyp Servo DM in der Auswahl steht, und dass vorhandene Zeilen ihren Typ behalten."""
import glob
import json
import os
import re
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import headless.headless_servoanim as SM  # noqa: E402
from _web import web_i18n  # noqa: E402
from _web.forms import servo_anim as FA  # noqa: E402
from mlpyproggen import DefaultConstants as DC  # noqa: E402
from mlpyproggen.configfile import ConfigFile  # noqa: E402


def spec(show_dm, config=""):
    return {"macro": "ServoAnim", "nbut": False, "config": config, "show_dm": show_dm}


def opened(show_dm, config=""):
    """(Servotyp beim Öffnen, ausgeblendete Typen)"""
    s = spec(show_dm, config)
    model = FA.load_model(s)
    return model.p["ServoType"], FA.hidden_servo_types(s, model)


class ServoDmTest(unittest.TestCase):
    def test_new_animation(self):
        self.assertEqual(opened(False), (1, (0,)))
        self.assertEqual(opened(True), (0, ()))

    def test_existing_row_keeps_its_type(self):
        for servo_type in range(4):
            macro = SM.ServoAnim("ServoAnim", params={"ServoType": servo_type}).build_macro()
            for show_dm in (False, True):
                with self.subTest(servo_type=servo_type, show_dm=show_dm):
                    hidden = () if show_dm or servo_type == 0 else (0,)
                    self.assertEqual(opened(show_dm, macro), (servo_type, hidden))
                    model = FA.load_model(spec(show_dm, macro))
                    self.assertEqual(model.build_macro(), macro)

    def test_option(self):
        seen = []

        def config(value):
            return SimpleNamespace(getConfigData=lambda key: seen.append(key) or value)
        for value, expected in ((1, True), ("1", True), (True, True), (0, False), ("0", False), ("", False), (None, False)):
            self.assertEqual(FA.show_dm_servo(config(value)), expected, value)
        self.assertEqual(set(seen), {"ShowProgramGenerator"})
        self.assertFalse(FA.show_dm_servo(None))

    def test_window_gets_the_option(self):
        for value in (0, 1):
            with mock.patch.object(FA.wd, "call_in_loop", return_value=(None, "")) as call:
                FA.UserForm_ServoAnim(SimpleNamespace(getConfigData=lambda key, v=value: v)).Show_With_Existing_Data("ServoAnim", "", 0, 0)
            self.assertEqual(call.call_args.args[1]["show_dm"], bool(value))

    def test_text_is_translated(self):
        first = FA.TEXTS["Label"].split("\n")[0]
        self.assertEqual(first, "Unterstützt die MLL-Servos Platine 510 und 512")
        rows = [row for row in web_i18n.catalog_rows() if first in row]
        self.assertEqual(len(rows), 1)


class DefaultTest(unittest.TestCase):
    """Die Option ist nur bei neuen Installationen aus, gespeicherte Einstellungen gelten weiter"""
    def value(self, saved):
        with tempfile.TemporaryDirectory() as folder:
            if saved is not None:
                with open(os.path.join(folder, "config.json"), "w", encoding="utf-8") as fh:
                    json.dump(saved, fh)
            return ConfigFile(DC.DEFAULT_CONFIG, "config.json", filedir=folder).data["ShowProgramGenerator"]

    def test_default(self):
        self.assertEqual(self.value(None), 0)
        self.assertEqual(self.value({"ShowProgramGenerator": 1}), 1)
        self.assertEqual(self.value({"ShowProgramGenerator": 0}), 0)


class ElementIdTest(unittest.TestCase):
    def test_no_fixed_prefix(self):
        """NiceGUI 4 nennt Elemente ng-<Nummer>, NiceGUI 3 c<Nummer>: nur html_id passt zu beiden"""
        for path in glob.glob(os.path.join(HERE, "_web", "forms", "*.py")):
            with open(path, encoding="utf-8") as fh:
                code = [line for line in fh if not line.lstrip().startswith("#")]
            self.assertEqual([line for line in code if re.search(r"""["']c%d["']""", line)], [], path)


if __name__ == "__main__":
    unittest.main()
