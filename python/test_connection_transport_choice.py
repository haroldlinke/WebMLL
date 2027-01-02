# Datei-Version: 1.01 (2027-01-02) - test_connection_transport_choice.py
# Name:           test_connection_transport_choice.py
# Path:           test_connection_transport_choice.py
# Version:        1.01
# Last Update:    2027-01-02
# Author:         moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2027-01-02  Das alte Passwort des Geräts überschreibt nicht das Passwort des Blatts, ein fehlendes wird gespeichert.
#   1.00  2027-01-02  Issue 603: USB/WLAN wechseln, Abbruch, Upload-Sperre und gespeicherte Wahl prüfen.
import atexit  # v1.00
import asyncio  # v1.00
import copy  # v1.00
import json  # v1.00
import os  # v1.00
import tempfile  # v1.00
import unittest  # v1.00
from pathlib import Path  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import AsyncMock, Mock, patch  # v1.00

_DATA = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)  # v1.00
atexit.register(_DATA.cleanup)  # v1.00
os.environ['MLL_DATA_DIR'] = _DATA.name  # v1.00
os.environ['MLL_HEADLESS'] = '1'  # v1.00
from _web.main import connection as CON  # v1.00
from headless import headless_esp32_ota as OTA  # v1.00
from nicegui import Client, ui  # v1.00


class ConnectionChoiceTests(unittest.TestCase):  # v1.00
    def setUp(self):  # v1.00
        self.sheet = SimpleNamespace(esp32_wlan=dict(wifi=True, ota=True, hostname='test603', address='192.0.2.1', transport='usb', device='AABBCCDDEEFF'))  # v1.00
        self.events = []  # v1.00
        self.open = True  # v1.00
        self.success = True  # v1.00
        self.ctrl = SimpleNamespace(is_connection_open=lambda: self.open, connecting=False, disconnect=self.disconnect, connect=self.usb, connect_esp32=self.wlan)  # v1.00
        self.page = SimpleNamespace(ctrl=self.ctrl, state={'ws': self.sheet, 'busy': False})  # v1.00
        self.page.commands = SimpleNamespace(run_command=self.run_command)  # v1.00
        self.con = CON.Connection(self.page)  # v1.00
        self.con.wlan_board = lambda: True  # v1.00
        self.con.usb_port_missing = lambda: False  # v1.00
        self.con.wlan_connected_to = lambda host: False  # v1.00
        self.con.after_connect = Mock()  # v1.00
        self.notes = Mock()  # v1.00
        self.auth = AsyncMock(side_effect=lambda host, password: password)  # v1.00
        for item in (patch.object(OTA, 'sheet_provider', lambda: self.page.state['ws']),  # v1.00
                     patch.object(OTA, '_read_store', return_value={'passwords': {'test603': 'pw'}}),  # v1.00
                     patch.object(OTA, '_read_area_defaults', return_value={}),  # v1.00
                     patch.object(CON, 'upload_running', return_value=False),  # v1.00
                     patch.object(CON, 'ui', SimpleNamespace(notify=self.notes)),  # v1.00
                     patch.object(CON.web_esp32_ota, 'device_password', self.auth)):  # v1.00
            item.start()  # v1.00
            self.addCleanup(item.stop)  # v1.00

    def run_command(self, command, label):  # v1.00
        async def handler():  # v1.00
            command()  # v1.00
        return handler  # v1.00

    def disconnect(self):  # v1.00
        self.events.append('disconnect')  # v1.00
        self.open = False  # v1.00

    def usb(self, *, wlan):  # v1.00
        self.assertIs(wlan, False)  # v1.00
        self.events.append('usb')  # v1.00
        self.open = self.success  # v1.00

    def wlan(self, host, password):  # v1.00
        self.assertEqual((host, password), ('192.0.2.1', 'pw'))  # v1.00
        self.events.append('wlan')  # v1.00
        self.open = self.success  # v1.00

    def test_switch_both_ways_and_remember_shared_upload_choice(self):  # v1.00
        original = copy.deepcopy(self.sheet.esp32_wlan)  # v1.00
        for transport in ('wlan', 'usb'):  # v1.00
            asyncio.run(self.con.connect_arduino(transport))  # v1.00
            self.assertEqual(self.events[-2:], ['disconnect', transport])  # v1.00
            self.assertEqual(OTA.transport_of(OTA.load_settings()), transport)  # v1.00
            self.assertEqual(self.sheet.esp32_wlan, original | {'transport': transport})  # v1.00
        self.assertNotIn('password', self.sheet.esp32_wlan)  # v1.00

    def test_normal_button_uses_the_last_choice(self):  # v1.00
        for transport in ('usb', 'wlan'):  # v1.00
            self.sheet.esp32_wlan['transport'] = transport  # v1.00
            self.open = False  # v1.00
            asyncio.run(self.con.connect_from_header())  # v1.00
            self.assertEqual(self.events[-1], transport)  # v1.00

    def test_menu_offers_only_the_other_transport(self):  # v1.00
        client = Client(ui.page('/connection-menu-test'))  # v1.00
        self.addCleanup(client.delete)  # v1.00
        with client:  # v1.00
            with ui.menu() as menu:  # v1.00
                with ui.menu_item() as item:  # v1.00
                    label = ui.item_section('Über WLAN verbinden')  # v1.00
            try:  # v1.00
                for connected, ip, saved, wanted in ((True, False, 'wlan', 'wlan'), (True, True, 'usb', 'usb'), (False, False, 'usb', 'wlan'), (False, False, 'wlan', 'usb')):  # v1.00
                    self.open, self.ctrl.ARDUINO_IP = connected, ip  # v1.00
                    self.sheet.esp32_wlan['transport'] = saved  # v1.00
                    self.con.update_connect_menu(item, label)  # v1.00
                    self.assertEqual(item.connection_transport, wanted)  # v1.00
                    self.assertEqual(label.text, 'Über USB verbinden' if wanted == 'usb' else 'Über WLAN verbinden')  # v1.00
                self.con.wlan_board = lambda: False  # v1.00
                self.con.update_connect_menu(item, label)  # v1.00
                self.assertEqual(item.connection_transport, 'usb')  # v1.00
            finally:  # v1.00
                menu.delete()  # v1.00

    def test_failed_connection_keeps_previous_choice(self):  # v1.00
        self.success = False  # v1.00
        asyncio.run(self.con.connect_arduino('wlan'))  # v1.00
        self.assertEqual(self.sheet.esp32_wlan['transport'], 'usb')  # v1.00
        self.notes.assert_called_once()  # v1.00

    def test_cancel_keeps_existing_connection(self):  # v1.00
        self.auth.side_effect = None  # v1.00
        self.auth.return_value = None  # v1.00
        asyncio.run(self.con.connect_arduino('wlan'))  # v1.00
        self.assertEqual(self.events, [])  # v1.00
        self.assertTrue(self.open)  # v1.00
        self.assertEqual(self.sheet.esp32_wlan['transport'], 'usb')  # v1.00

    def test_upload_and_busy_block_before_disconnect(self):  # v1.00
        for busy, upload in ((True, False), (False, True)):  # v1.00
            self.page.state['busy'] = busy  # v1.00
            with patch.object(CON, 'upload_running', return_value=upload):  # v1.00
                asyncio.run(self.con.connect_arduino('wlan'))  # v1.00
        self.assertEqual(self.events, [])  # v1.00
        self.auth.assert_not_awaited()  # v1.00

    def test_missing_usb_does_not_block_wlan(self):  # v1.00
        self.con.usb_port_missing = lambda: True  # v1.00
        asyncio.run(self.con.connect_arduino('wlan'))  # v1.00
        self.assertEqual(self.events, ['disconnect', 'wlan'])  # v1.00

    def test_missing_wlan_keeps_existing_connection(self):  # v1.00
        self.sheet.esp32_wlan['wifi'] = False  # v1.00
        asyncio.run(self.con.connect_arduino('wlan'))  # v1.00
        self.assertEqual(self.events, [])  # v1.00
        self.notes.assert_called_once()  # v1.00

    def test_sheet_switch_during_password_check_aborts(self):  # v1.00
        async def auth(*args):  # v1.00
            self.page.state['ws'] = SimpleNamespace(esp32_wlan={})  # v1.00
            return 'pw'  # v1.00
        self.auth.side_effect = auth  # v1.00
        asyncio.run(self.con.connect_arduino('wlan'))  # v1.00
        self.assertEqual(self.events, [])  # v1.00
        self.assertEqual(self.sheet.esp32_wlan['transport'], 'usb')  # v1.00

    def test_old_device_password_is_not_stored(self):  # v1.01
        self.auth.side_effect = None
        self.auth.return_value = 'altes-passwort'
        self.ctrl.connect_esp32 = lambda host, password: (self.events.append(password), setattr(self, 'open', True))
        with patch.object(OTA, 'save_settings') as save:
            asyncio.run(self.con.connect_arduino('wlan'))
        self.assertEqual(self.events, ['disconnect', 'altes-passwort'])
        save.assert_not_called()

    def test_missing_password_is_stored(self):  # v1.01
        with patch.object(OTA, '_read_store', return_value={}), patch.object(OTA, 'save_settings') as save, \
                patch.object(CON.web_esp32_ota, 'ask_password', AsyncMock(return_value='pw')):
            asyncio.run(self.con.connect_arduino('wlan'))
        self.assertEqual(save.call_args.args[0]['password'], 'pw')
        self.assertEqual(self.events, ['disconnect', 'wlan'])

    def test_second_click_during_password_check_does_not_disconnect(self):  # v1.00
        async def auth(*args):  # v1.00
            await self.con.connect_arduino('usb')  # v1.00
            return 'pw'  # v1.00
        self.auth.side_effect = auth  # v1.00
        asyncio.run(self.con.connect_arduino('wlan'))  # v1.00
        self.assertEqual(self.events, ['disconnect', 'wlan'])  # v1.00


class WorkbookChoiceTests(unittest.TestCase):  # v1.00
    def test_choice_survives_real_workbook_save_and_reload(self):  # v1.00
        import webmobaledlib as program  # v1.00
        program.start_backend()  # v1.00
        wb = program.page.workbook  # v1.00
        sheet = wb.sheets[0]  # v1.00
        sheet.esp32_wlan = dict(wifi=True, ota=True, hostname='test603', transport='usb')  # v1.00
        OTA.remember_transport('wlan', sheet)  # v1.00
        path = str(Path(_DATA.name) / 'choice603.json')  # v1.00
        wb.Save(filename=path)  # v1.00
        sheet.esp32_wlan['transport'] = 'usb'  # v1.00
        wb.LoadWorkbook(path, workbookname=wb.Name)  # v1.00
        self.assertEqual(OTA.transport_of(OTA.load_settings(wb.sheets[0])), 'wlan')  # v1.00
        self.assertNotIn('password', json.loads(Path(path).read_text(encoding='utf-8'))['Esp32Wlan'][sheet.Name])  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
