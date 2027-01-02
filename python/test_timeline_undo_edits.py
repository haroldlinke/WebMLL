# Datei-Version: 1.01 (2027-01-02) - test_timeline_undo_edits.py
# Name: test_timeline_undo_edits.py
# Path: test_timeline_undo_edits.py
# Version: 1.01
# Last Update: 2027-01-02
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.01  2027-01-02  Goto mit Sprungziel: je Änderung genau ein Schritt zurück.
#   1.00 2027-01-02 Getippte Werte, Redo und konsistente Einstellkarten nach Rückgängig prüfen.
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
from _web.timeline_editor import GotoActivation,TimelineEditor,Pattern,Step,Channel  # v1.00
from _web.web_timeline import TimelineView  # v1.00
from _web.timeline_bridge import read_pattern,write_pattern  # v1.00
from headless import headless_zugziel as data  # v1.00
from test_editor_waiting import drain  # v1.00
import test_timeline_v37 as workbook_fixture  # v1.00
import test_zugziel_stations as station_fixture  # v1.00


class UndoRegressionTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def asyncSetUp(self):  # v1.00
        self.client=Client(ui.page('/timeline-undo-regression'))  # v1.00
        with self.client:  # v1.00
            self.editor=TimelineEditor(Pattern(name='ALT',channels=1,maximum=255,steps=[Step(duration='100 ms',values=['0'])]),on_change=Mock())  # v1.00
        await drain()  # v1.00

    async def asyncTearDown(self):  # v1.00
        await drain();self.client.delete()  # v1.00

    async def test_typed_values_have_undo_redo_and_new_edits_clear_redo(self):  # v1.00
        e=self.editor  # v1.00
        with self.client:  # v1.00
            e.changed(lambda event:e.set_step(0,0,event.value))(SimpleNamespace(value='12'))  # v1.00
            e.changed(lambda event:e.set_step(0,0,event.value))(SimpleNamespace(value='255'))  # v1.00
            e.undo_edit()  # v1.00
        await drain();self.assertEqual(e.pattern.steps[0].values,['12'])  # v1.00
        with self.client:e.redo_edit()  # v1.00
        await drain();self.assertEqual(e.pattern.steps[0].values,['255'])  # v1.00
        with self.client:  # v1.00
            e.undo_edit();e.changed(lambda event:e.set_step(0,0,'7'))(SimpleNamespace(value='7'))  # v1.00
        await drain();self.assertFalse(e.editor_history.redo_stack)  # v1.00
        with self.client:e.redo_edit()  # v1.00
        await drain();self.assertEqual(e.pattern.steps[0].values,['7'])  # v1.00

    async def test_settings_and_cards_stay_in_sync_across_undo(self):  # v1.00
        e=self.editor  # v1.00
        with self.client:  # v1.00
            e.insert_column(1)  # v1.00
            e.changed(lambda event:setattr(e.pattern,'maximum',64))(None)  # v1.00
            e.changed(lambda event:setattr(e.pattern,'name','NEU'))(None)  # v1.00
            e.changed(lambda event:e.set_channels(2))(None)  # v1.00
        await drain()  # v1.00
        for expected_channels,expected_name,expected_maximum in [(1,'NEU',64),(1,'ALT',64),(1,'ALT',255)]:  # v1.00
            with self.client:e.undo_edit()  # v1.00
            await drain()  # v1.00
            self.assertEqual((e.pattern.channels,e.pattern.name,e.pattern.maximum),(expected_channels,expected_name,expected_maximum))  # v1.00
            self.assertEqual(e.channel_input.value,e.pattern.channels)  # v1.00
            names=[el for el in self.client.elements.values() if isinstance(el,ui.input) and el._props.get('label')=='Makroname']  # v1.00
            self.assertEqual(len(names),1);self.assertEqual(names[0].value,e.pattern.name)  # v1.00
        with self.client:e.undo_edit()  # v1.00
        await drain();self.assertEqual(len(e.pattern.steps),1)  # v1.00

    async def test_noop_and_invalid_input_do_not_create_undo_steps(self):  # v1.00
        e=self.editor;before=len(e.editor_history.undo_stack)  # v1.00
        with self.client:  # v1.00
            e.changed(lambda event:e.set_step(0,0,'0'))(None)  # v1.00
            self.assertFalse(e.set_duration_input(0,'nonsense'))  # v1.00
        await drain();self.assertEqual(len(e.editor_history.undo_stack),before)  # v1.00

    async def test_goto_targets_need_one_undo_per_edit(self):  # v1.01
        steps=[Step(duration='100 ms',goto='S',values=['0']),Step(goto='SP',values=['0']),Step(goto='G1',values=['0'])]
        with self.client:
            e=TimelineEditor(Pattern(name='GOTO',channels=1,goto_mode=GotoActivation.BUTTONS,steps=steps),on_change=Mock())
        await drain()
        with self.client:e.insert_column(1)
        await drain();self.assertEqual(len(e.editor_history.undo_stack),1)
        with self.client:e.undo_edit()
        await drain();self.assertEqual(len(e.pattern.steps),3)

if __name__=='__main__':unittest.main()  # v1.00
