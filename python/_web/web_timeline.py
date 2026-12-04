# Datei-Version: 1.00 (2026-12-04) - web_timeline.py
# Name: web_timeline.py
# Path: _web/web_timeline.py
# Version: 1.00
# Last Update: 2026-12-04
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-04 moosbewohner: Timeline v37 an die originale Pattern-Arbeitsmappe angebunden.
from copy import deepcopy  # v1.00
import logging  # v1.00
from nicegui import ui  # v1.00
from _web import web_pattgen  # v1.00
from _web.timeline_editor import TimelineEditor  # v1.00
from _web.timeline_bridge import read_pattern, write_pattern, fingerprint  # v1.00
from _web.web_i18n import tr  # v1.00

logger=logging.getLogger(__name__)  # v1.00

class TimelineView(web_pattgen.PatternView):  # v1.00
    def __init__(self,ctrl,page,grid_scale,offer_download=None):  # v1.00
        self.editor=None  # v1.00
        self._applying=False  # v1.00
        # Original dialogs and actions keep their existing widgets and lifecycle, outside the visible editor.  # v1.00
        with ui.column().classes('hidden') as self.compatibility:  # v1.00
            super().__init__(ctrl,page,grid_scale,offer_download)  # v1.00
        self.frame=ui.column().classes('w-full no-wrap').style('flex:1;min-height:0;overflow:auto')  # v1.00
        with self.frame:  # v1.00
            self.toolbar=ui.row().classes('items-center gap-2 w-full')  # v1.00
            with self.toolbar:  # v1.00
                self.selection=ui.select(self.visible_names(),value=self.ws.Name,label='Blatt',on_change=self.select_sheet).props('outlined dense')  # v1.00
                ui.button('Test Pattern',on_click=self.on_test).props('outline dense no-caps')  # v1.00
                ui.button('Neues Blatt',on_click=self.on_new_sheet).props('outline dense no-caps')  # v1.00
                ui.button('Export zu ProgGen',on_click=self.on_export).props('outline dense no-caps')  # v1.00
                ui.button('Import von ProgGen',on_click=self.import_pattern).props('outline dense no-caps')  # v1.00
                ui.button('Optionen',on_click=self.on_options).props('outline dense no-caps')  # v1.00
                ui.button('Bild einfügen',on_click=self.on_insert_picture).props('outline dense no-caps')  # v1.00
                ui.button('Spezialmodus',on_click=self.special_mode).props('outline dense no-caps')  # v1.00
            self.desc_expansion=ui.expansion('Beschreibung',icon='info').props('dense').classes('w-full')  # v1.00
            with self.desc_expansion:  # v1.00
                self.desc_input=ui.textarea(value=self.page.description(self.ws),on_change=self.on_description_change).props('outlined dense autogrow').classes('w-full')  # v1.00
            self.editor_area=ui.column().classes('w-full no-wrap')  # v1.00
            self.picture_area=ui.element('div').classes('w-full').style('position:relative;margin-top:24px;flex-shrink:0')  # v1.00
        self.reload_editor()  # v1.00

    def reload_editor(self):  # v1.00
        if self._applying:  # v1.00
            return  # v1.00
        self._applying=True  # v1.00
        try:  # v1.00
            self.update_description()  # v1.00
            self.previous=read_pattern(self.page,self.ws)  # v1.00
            self.signature=fingerprint(self.previous)  # v1.00
            self.selection.options=self.visible_names()  # v1.00
            self.selection.value=self.ws.Name  # v1.00
            self.selection.update()  # v1.00
            self.editor_area.clear()  # v1.00
            with self.editor_area:  # v1.00
                self.editor=TimelineEditor(deepcopy(self.previous),self.store,result_provider=lambda:str(self.ws.Cells(20,5).Value))  # v1.00
            self.show_pictures()  # v1.00
        finally:  # v1.00
            self._applying=False  # v1.00

    def store(self,pattern):  # v1.00
        if self._applying or self.busy or fingerprint(pattern)==self.signature:  # v1.00
            return  # v1.00
        if self.ws.tksheet.version != self._shown_version:  # v1.00
            ui.notify(tr('Das Blatt wurde inzwischen geändert. Der Timeline-Editor wird neu geladen.'),type='warning')  # v1.00
            self.reload_editor()  # v1.00
            return  # v1.00
        self._applying=True  # v1.00
        try:  # v1.00
            write_pattern(self.page,self.ws,pattern,self.previous)  # v1.00
            self.previous=deepcopy(pattern)  # v1.00
            self.signature=fingerprint(pattern)  # v1.00
            self._shown_version=self.ws.tksheet.version  # v1.00
        except Exception:  # v1.00
            logger.exception('Timeline-Änderung konnte nicht gespeichert werden')  # v1.00
            ui.notify(tr('Timeline-Änderung konnte nicht gespeichert werden. Einzelheiten stehen im Protokoll.'),type='negative')  # v1.00
        finally:  # v1.00
            self._applying=False  # v1.00

    def show(self,ws=None):  # v1.00
        super().show(ws)  # v1.00
        if self.editor is not None:  # v1.00
            self.reload_editor()  # v1.00

    async def select_sheet(self,event):  # v1.00
        if self._applying:  # v1.00
            return  # v1.00
        await self.on_sheet_tab(event)  # v1.00

    async def on_test(self):  # v1.00
        if self.editor is not None and self.editor.duration_issues():  # v1.00
            ui.notify(tr('Zeitangaben unvollständig oder ungültig. Bitte rote Felder korrigieren.'),type='warning')  # v1.00
            return  # v1.00
        await super().on_test()  # v1.00

    async def on_export(self):  # v1.00
        if self.editor is not None and self.editor.duration_issues():  # v1.00
            ui.notify(tr('Zeitangaben unvollständig oder ungültig. Bitte rote Felder korrigieren.'),type='warning')  # v1.00
            return  # v1.00
        await super().on_export()  # v1.00

    async def import_pattern(self):  # v1.00
        await self.on_import()  # v1.00
        active=self.page.workbook.ActiveSheet  # v1.00
        if active is not None and self.page.is_data_sheet(active):  # v1.00
            self.ws=active  # v1.00
        self.reload_editor()  # v1.00

    async def special_mode(self):  # v1.00
        await self.action(lambda ws:self.page.run_cell_dialog(ws,15,5))  # v1.00

    def show_pictures(self):  # v1.00
        self.picture_area.clear()  # v1.00
        pictures=[p for p in self.shapes_payload(self.ws) if p.get('kind')=='pic']  # v1.00
        if not pictures:  # v1.00
            self.picture_area.style('height:0')  # v1.00
            return  # v1.00
        left=min(p.get('x',0) for p in pictures)  # v1.00
        top=min(p.get('y',0) for p in pictures)  # v1.00
        height=0  # v1.00
        with self.picture_area:  # v1.00
            for pic in pictures:  # v1.00
                x,y=pic.get('x',0)-left,pic.get('y',0)-top  # v1.00
                width,h=pic.get('w',100),pic.get('h',100)  # v1.00
                ui.image(pic['url']).style(f'position:absolute;left:{x}px;top:{y}px;width:{width}px;height:{h}px').props('fit=contain no-spinner')  # v1.00
                height=max(height,y+h)  # v1.00
        self.picture_area.style(f'height:{height}px')  # v1.00

def build(ctrl,page,grid_scale,offer_download=None):  # v1.00
    return TimelineView(ctrl,page,grid_scale,offer_download)  # v1.00
