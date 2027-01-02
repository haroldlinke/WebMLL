# Datei-Version: 1.00 (2027-01-02) - test_timeline_excel_description.py
# Name: test_timeline_excel_description.py
# Path: test_timeline_excel_description.py
# Version: 1.00
# Last Update: 2027-01-02
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2027-01-02 Klartext im Excel-Export und erhaltenes HTML im Studio-Format prüfen.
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
    def test_excel_description_is_plain_but_studio_export_retains_formatting(self):  # v1.00
        self.prepare([['1']])  # v1.00
        html='<div><b>Bahnhof</b><br>Gleis &amp; Zug<ul><li>Eintrag</li></ul></div>'  # v1.00
        self.page.set_description(self.ws,html)  # v1.00
        legacy,_=self.page.save_for_download(self.ws,excel_charset=True)  # v1.00
        old=Path(legacy).read_bytes().decode(self.page.file_encoding(legacy))  # v1.00
        self.assertNotIn('<b>Bahnhof</b>',old);self.assertNotIn('<li>',old)  # v1.00
        self.assertIn('Bahnhof',old);self.assertIn('Gleis & Zug',old);self.assertIn('- Eintrag',old)  # v1.00
        modern,_=self.page.save_for_download(self.ws,excel_charset=False)  # v1.00
        self.assertIn(html,Path(modern).read_text(encoding='utf-8-sig'))  # v1.00
    def test_plain_descriptions_and_entities(self):  # v1.00
        from headless.headless_pattgen import excel_description_text  # v1.00
        self.assertEqual(excel_description_text('Wert < 100; **Notiz**'),'Wert < 100; **Notiz**')  # v1.00
        self.assertEqual(excel_description_text('Kontakt <info@example.com>'),'Kontakt <info@example.com>')  # v1.00
        self.assertEqual(excel_description_text('<div>&lt;Signal&gt; &amp; Zug</div>'),'<Signal> & Zug')  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
