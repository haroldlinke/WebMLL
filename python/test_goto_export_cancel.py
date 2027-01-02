# Datei-Version: 1.00 (2027-01-02) - test_goto_export_cancel.py
# Name: test_goto_export_cancel.py
# Path: test_goto_export_cancel.py
# Version: 1.00
# Last Update: 2027-01-02
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2027-01-02 Abbruch und gültige Auswahl der originalen Goto-Aktivierung prüfen.
import asyncio  # v1.00
import math  # v1.00
import copy  # v1.00
import os  # v1.00
import tempfile  # v1.00
import unittest  # v1.00
import atexit  # v1.00
from pathlib import Path  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import AsyncMock,Mock,patch  # v1.00

_DATA=tempfile.TemporaryDirectory(ignore_cleanup_errors=True)  # v1.00
atexit.register(_DATA.cleanup)  # v1.00
os.environ['MLL_DATA_DIR']=_DATA.name  # v1.00
os.environ['MLL_HEADLESS']='1'  # v1.00
from nicegui import Client,ui  # v1.00
from _web.timeline_editor import TimelineEditor,Pattern,Step,Channel  # v1.00
from _web.web_timeline import TimelineView  # v1.00
from _web.timeline_bridge import read_pattern,write_pattern  # v1.00
from headless import headless_zugziel as data  # v1.00
from test_editor_waiting import drain  # v1.00
import test_timeline_v37 as workbook_fixture  # v1.00
import test_zugziel_stations as station_fixture  # v1.00


class GotoCancelTests(unittest.TestCase):  # v1.00
    def run_selection(self,selected):  # v1.00
        from pattgen import M13_Goto_Act as goto  # v1.00
        state={'activation':''}  # v1.00
        fake=SimpleNamespace(ActiveWorkbook=SimpleNamespace(Name='Original'),Range=lambda name:state['activation'],activate_workbook=Mock(),Application=SimpleNamespace(RoundUp=lambda number,digits:math.ceil(number)))  # v1.00
        graph=SimpleNamespace(Goto_Mode_is_Active=lambda:True,Draw_All_Arrows=Mock(),Goto_Start_Points=2)  # v1.00
        def accepted():state['activation']='Nothing';return True  # v1.00
        selector=Mock(side_effect=accepted if selected is True else [selected,AssertionError('Dialog erneut geöffnet')])  # v1.00
        with patch.object(goto,'X02',fake),patch.object(goto.PG,'ThisWorkbook',Mock()),patch.object(goto.pattgen,'M06_Goto_Graph',graph),patch.object(goto,'Select_Goto_Activation',selector):  # v1.00
            result=goto.Get_Additional_Goto_Activation_Macro('',0,0)  # v1.00
        self.assertEqual(selector.call_count,1)  # v1.00
        fake.activate_workbook.assert_called_with('Original')  # v1.00
        return result  # v1.00

    def test_cancel_none_and_false_stop_immediately(self):  # v1.00
        for value in (None,False):  # v1.00
            with self.subTest(value=value):  # v1.00
                result=self.run_selection(value)  # v1.00
                self.assertFalse(result[0]);self.assertEqual(result[1],'ABORT')  # v1.00

    def test_valid_selection_remains_supported(self):  # v1.00
        result=self.run_selection(True)  # v1.00
        self.assertTrue(result[0]);self.assertEqual(result[1],'')  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
