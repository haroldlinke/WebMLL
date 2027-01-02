# Datei-Version: 1.00 (2027-01-02) - test_timeline_mux_original.py
# Name: test_timeline_mux_original.py
# Path: test_timeline_mux_original.py
# Version: 1.00
# Last Update: 2027-01-02
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2027-01-02 Originale Blattkodierung für Multiplexer einschließlich Null-Endschritt und freier Bits prüfen.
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


class WorkbookRegressionTests(unittest.TestCase):  # v1.00
    setUpClass=classmethod(workbook_fixture.WorkbookTests.setUpClass.__func__)  # v1.00
    tearDownClass=classmethod(workbook_fixture.WorkbookTests.tearDownClass.__func__)  # v1.00
    setUp=workbook_fixture.WorkbookTests.setUp  # v1.00
    def prepare(self,values,bits=1,channels=1):  # v1.00
        before=read_pattern(self.page,self.ws);pattern=copy.deepcopy(before)  # v1.00
        pattern.channels,pattern.bits,pattern.maximum=channels,bits,(1<<bits)-1  # v1.00
        pattern.channel_defs=[Channel() for _ in range(channels)]  # v1.00
        pattern.steps=[Step(duration='100 ms' if i==0 else '',values=list(row)) for i,row in enumerate(values)]  # v1.00
        write_pattern(self.page,self.ws,pattern,before)  # v1.00
        return pattern  # v1.00
    def mux_code(self):  # v1.00
        view=SimpleNamespace(editor=None,page=self.page,ws=self.ws,timeline_names=lambda:[self.ws.Name],visible_names=lambda:[self.ws.Name])  # v1.00
        return list(TimelineView.mux_sheets(view))[0][2]  # v1.00
    def test_mux_uses_original_packing_including_odd_free_bits(self):  # v1.00
        from multiplexer_core import parse_pattern  # v1.00
        for bits,channels,count in [(1,1,7),(2,1,3),(3,2,5),(8,3,4)]:  # v1.00
            with self.subTest(bits=bits,channels=channels,count=count):  # v1.00
                self.prepare([['1']*channels for _ in range(count)],bits,channels)  # v1.00
                self.ws.tksheet.set_cell_data(19,4,'STALE')  # v1.00
                code=self.mux_code()  # v1.00
                self.assertEqual(code,str(self.ws.Cells(20,5).Value))  # v1.00
                self.assertEqual(len(parse_pattern(code).values),count)  # v1.00
    def test_mux_preserves_explicit_zero_end_step_and_text_values(self):  # v1.00
        from multiplexer_core import parse_pattern  # v1.00
        self.prepare([['x'],['0']],8)  # v1.00
        result=parse_pattern(self.mux_code())  # v1.00
        self.assertEqual(len(result.values),2)  # v1.00
        self.assertEqual(result.values,[ [255], [0] ])  # v1.00
    def test_original_calculation_restores_application_flags(self):  # v1.00
        from ExcelAPI import XLA_Application as X02  # v1.00
        self.prepare([['1']])  # v1.00
        before=X02.Application.EnableEvents  # v1.00
        with patch('ExcelAPI.P01_Worksheetcalc.Calc_Worksheet',side_effect=ValueError('TEST')):  # v1.00
            with self.assertRaises(ValueError):self.mux_code()  # v1.00
        self.assertEqual(X02.Application.EnableEvents,before)  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
