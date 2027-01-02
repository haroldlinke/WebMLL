# Datei-Version: 1.00 (2027-01-02) - test_zugziel_import_credentials.py
# Name: test_zugziel_import_credentials.py
# Path: test_zugziel_import_credentials.py
# Version: 1.00
# Last Update: 2027-01-02
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2027-01-02 Echten Upload-Dialog auf Erhalt der lokalen Verbindungsdaten prüfen.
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


class StationImportTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def test_real_upload_dialog_keeps_omitted_connection_settings(self):  # v1.00
        fixture=station_fixture.StationEditorTests()  # v1.00
        self.addCleanup(fixture.doCleanups)  # v1.00
        editor=fixture.editor();editor.add_hints=Mock()  # v1.00
        settings=dict(ssid='TEST-WLAN',password='TEST-PASSWORD',hostname='TEST-HOST',ota_password='TEST-OTA')  # v1.00
        editor.project['config'].update(settings)  # v1.00
        raw=data.export_project(editor.project)  # v1.00
        client=Client(ui.page('/station-upload-regression'))  # v1.00
        try:  # v1.00
            with client:  # v1.00
                editor.load_dialog()  # v1.00
                uploader=next(e for e in client.elements.values() if isinstance(e,ui.upload))  # v1.00
                event=SimpleNamespace(file=SimpleNamespace(read=AsyncMock(return_value=raw),name='station.json'))  # v1.00
                await uploader._upload_handlers[0](event)  # v1.00
            saved=editor.stations.load(editor.station_id)  # v1.00
            self.assertEqual({key:saved['config'][key] for key in settings},settings)  # v1.00
        finally:  # v1.00
            await drain();client.delete()  # v1.00

    async def test_explicit_import_settings_still_replace_local_values(self):  # v1.00
        current=data.new_project();current['config']['hostname']='ALT'  # v1.00
        incoming=data.export_project(current)  # v1.00
        import json  # v1.00
        obj=json.loads(incoming);obj['config']['hostname']='NEU'  # v1.00
        self.assertEqual(data.import_project(json.dumps(obj).encode(),current)['config']['hostname'],'NEU')  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
