# Datei-Version: 1.00 (2027-01-02) - test_multiplexer_editor_properties.py
# Name: test_multiplexer_editor_properties.py
# Path: test_multiplexer_editor_properties.py
# Version: 1.00
# Last Update: 2027-01-02
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2027-01-02 Reiterfarbe und Sichtbarkeit durch den echten INI-Rundlauf prüfen.
import os,tempfile,unittest,atexit  # v1.00
from unittest.mock import patch  # v1.00
_DATA=tempfile.TemporaryDirectory(ignore_cleanup_errors=True)  # v1.00
atexit.register(_DATA.cleanup)  # v1.00
os.environ['MLL_DATA_DIR']=_DATA.name  # v1.00
os.environ['MLL_HEADLESS']='1'  # v1.00
from headless import headless_multiplexer as store  # v1.00
from multiplexer_core import demo_groups,write_ini  # v1.00
class EditorPropertiesTests(unittest.TestCase):  # v1.00
    def test_color_and_hidden_survive_saved_entry_roundtrip(self):  # v1.00
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder,patch.object(store.userdata,'data_dir',return_value=folder):  # v1.00
            group=demo_groups()[0];group.extra.update(Editor_TabColor='#123456',Editor_Hidden='1')  # v1.00
            store.transfer_ini(write_ini([group]));loaded=store.load_entry(group.name)  # v1.00
            self.assertEqual(loaded.extra['Editor_TabColor'],'#123456')  # v1.00
            self.assertEqual(loaded.extra['Editor_Hidden'],'1')  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
