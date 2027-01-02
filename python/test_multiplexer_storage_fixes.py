# Datei-Version: 1.00 (2027-01-02) - test_multiplexer_storage_fixes.py
# Name: test_multiplexer_storage_fixes.py
# Path: test_multiplexer_storage_fixes.py
# Version: 1.00
# Last Update: 2027-01-02
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2027-01-02 Gruppennamen bei Eingabeende validieren und fremde gespeicherte Einträge nur nach Bestätigung ersetzen.
import copy  # v1.00
import atexit  # v1.00
import os  # v1.00
import tempfile  # v1.00
import unittest  # v1.00
from pathlib import Path  # v1.00
from unittest.mock import Mock,patch  # v1.00

_DATA=tempfile.TemporaryDirectory(ignore_cleanup_errors=True)  # v1.00
atexit.register(_DATA.cleanup)  # v1.00
os.environ['MLL_DATA_DIR']=_DATA.name  # v1.00
os.environ['MLL_HEADLESS']='1'  # v1.00
from nicegui import Client,ui  # v1.00
from _web.multiplexer_app import Editor  # v1.00
from headless import headless_multiplexer as store  # v1.00
from multiplexer_core import demo_groups,write_ini  # v1.00
from test_editor_waiting import drain  # v1.00

class StorageFixTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def asyncSetUp(self):  # v1.00
        self.folder=tempfile.TemporaryDirectory(ignore_cleanup_errors=True)  # v1.00
        self.patch=patch.object(store.userdata,'data_dir',return_value=self.folder.name)  # v1.00
        self.patch.start()  # v1.00
        self.client=Client(ui.page('/multiplexer-storage-fixes'))  # v1.00
        e=self.editor=object.__new__(Editor)  # v1.00
        e.groups,e.index=[demo_groups()[0]],0  # v1.00
        e.group.name='Multiplexer_X';e.group.description='NEUER INHALT'  # v1.00
        e.registry_edit=set();e.time_errors={};e.status=Mock();e.dirty=True  # v1.00
        e.stop,e.result,e.to_generator=Mock(),Mock(),Mock()  # v1.00
        e.persist_working_state=Mock(return_value=True)  # v1.00

    async def asyncTearDown(self):  # v1.00
        await drain();self.client.delete();self.patch.stop();self.folder.cleanup()  # v1.00

    def existing(self,name):  # v1.00
        old=copy.deepcopy(self.editor.group);old.name=name;old.description='BESTAND'  # v1.00
        store.transfer_ini(write_ini([old]))  # v1.00
        return Path(self.folder.name)/'Multiplexer.ini'  # v1.00

    def click(self,text):  # v1.00
        buttons=[e for e in self.client.elements.values() if isinstance(e,ui.button) and e.text==text]  # v1.00
        handler=next(v.handler for v in buttons[-1]._event_listeners.values() if v.type=='click')  # v1.00
        with self.client:handler(None)  # v1.00

    async def test_send_requires_confirmation_and_cancel_keeps_existing_bytes(self):  # v1.00
        e=self.editor;path=self.existing(e.group.name);before=path.read_bytes()  # v1.00
        with self.client:self.assertFalse(e.send_studio())  # v1.00
        self.assertEqual(path.read_bytes(),before);e.to_generator.assert_not_called()  # v1.00
        self.click('Abbrechen')  # v1.00
        self.assertEqual(path.read_bytes(),before);e.persist_working_state.assert_not_called()  # v1.00

    async def test_confirmed_send_uses_the_requested_snapshot(self):  # v1.00
        e=self.editor;self.existing(e.group.name)  # v1.00
        with self.client:self.assertFalse(e.send_studio())  # v1.00
        e.group.description='SPÄTER GEÄNDERT'  # v1.00
        self.click('Überschreiben')  # v1.00
        self.assertEqual(store.load_entry(e.group.name).description,'NEUER INHALT')  # v1.00
        e.to_generator.assert_called_once()  # v1.00

    async def test_rename_keeps_source_identity_and_save_asks_before_replacing_another_entry(self):  # v1.00
        e=self.editor;path=self.existing('Multiplexer_Y');before=path.read_bytes()  # v1.00
        e.registry_edit.add(e.group.name)  # v1.00
        e.apply_group_name(e.group,'Multiplexer_Y',refresh=False)  # v1.00
        self.assertEqual(e.group._registry_source,'Multiplexer_X')  # v1.00
        with self.client:self.assertFalse(e.save())  # v1.00
        self.assertEqual(path.read_bytes(),before);e.persist_working_state.assert_not_called()  # v1.00
        self.click('Überschreiben')  # v1.00
        self.assertEqual(store.load_entry('Multiplexer_Y').description,'NEUER INHALT')  # v1.00
        self.assertEqual(e.group._registry_source,'Multiplexer_Y')  # v1.00
        self.assertFalse(e.dirty)  # v1.00

    async def test_editing_same_saved_entry_can_save_without_foreign_replace_dialog(self):  # v1.00
        e=self.editor;self.existing(e.group.name)  # v1.00
        e.registry_edit.add(e.group.name);e.group._registry_source=e.group.name  # v1.00
        with self.client:self.assertTrue(e.send_studio())  # v1.00
        self.assertEqual(store.load_entry(e.group.name).description,'NEUER INHALT')  # v1.00
        self.assertFalse(any(isinstance(x,ui.button) and x.text=='Überschreiben' for x in self.client.elements.values()))  # v1.00

    async def test_typing_does_not_rename_until_enter_and_blur_is_not_a_second_change(self):  # v1.00
        e=self.editor;group=e.group  # v1.00
        with self.client:e.name_field=e.name_input(group.name,lambda value:e.commit_group_name(group,value))  # v1.00
        e.name_field.set_value('Bahnhof')  # v1.00
        self.assertEqual(group.name,'Multiplexer_X');e.persist_working_state.assert_not_called()  # v1.00
        enter=next(v.handler for v in e.name_field._event_listeners.values() if v.type=='keydown.enter')  # v1.00
        blur=next(v.handler for v in e.name_field._event_listeners.values() if v.type=='blur')  # v1.00
        with self.client:enter();blur()  # v1.00
        self.assertEqual(group.name,'Multiplexer_Bahnhof')  # v1.00
        e.persist_working_state.assert_called_once()  # v1.00

    async def test_duplicate_name_does_not_change_other_groups_registry_state(self):  # v1.00
        e=self.editor;other=copy.deepcopy(e.group);other.name='Multiplexer_Bahn';e.groups.append(other)  # v1.00
        e.registry_edit={'Multiplexer_X','Multiplexer_Bahn'}  # v1.00
        with self.client:e.name_field=e.name_input(e.group.name)  # v1.00
        e.name_field.set_value('Bahn')  # v1.00
        with self.client:self.assertFalse(e.commit_group_name(e.group))  # v1.00
        self.assertEqual(e.group.name,'Multiplexer_X')  # v1.00
        self.assertEqual(e.registry_edit,{'Multiplexer_X','Multiplexer_Bahn'})  # v1.00
        e.persist_working_state.assert_not_called()  # v1.00



if __name__=='__main__':unittest.main()  # v1.00
