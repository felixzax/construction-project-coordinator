import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
import struct,zipfile
import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication,QToolButton,QMessageBox
from PySide6.QtTest import QTest
from cpc.store import Store
from cpc.ui import Window,Form

@pytest.fixture
def window(tmp_path,monkeypatch):
 app=QApplication.instance() or QApplication([]);s=Store(tmp_path/'data.sqlite3');s.seed()
 def fail(*args):raise AssertionError(str(args[-1]))
 monkeypatch.setattr(QMessageBox,'warning',fail);w=Window(s);w.show();w.project_filter.setCurrentIndex(1);app.processEvents();yield w;w.close();s.db.close()

def test_sidebar_opens_windows_only_when_enabled_and_toggle_matches_theme(window):
 w=window;app=QApplication.instance()
 assert isinstance(w.separate_windows,QToolButton) and isinstance(w.theme_button,QToolButton)
 def click(title):
  item=w.nav_item(title);w.nav.scrollToItem(item);app.processEvents();rect=w.nav.visualItemRect(item)
  QTest.mouseClick(w.nav.viewport(),Qt.LeftButton,pos=rect.center());app.processEvents()
 click('Tasks');assert not w.section_windows and w.stack.currentWidget() is w.workspace_pages['Tasks']
 QTest.mouseClick(w.separate_windows,Qt.LeftButton);assert w.separate_windows.text()=='Switch to fixed window'
 click('Tasks');first=w.section_windows['Tasks']['window'];click('Documents');assert len(w.section_windows)==2
 click('Tasks');assert w.section_windows['Tasks']['window'] is first
 first.close();click('Tasks');assert 'Tasks' in w.section_windows
 w.choose_theme('light');assert w.separate_windows.isChecked();w.choose_theme('dark')
 QTest.mouseClick(w.separate_windows,Qt.LeftButton);assert not w.section_windows and w.separate_windows.text()=='Switch to separate windows'
 click('Proposals');assert not w.section_windows

def test_proposals_crud_files_exports_and_rebates_remain_separate(window,tmp_path,monkeypatch):
 w=window;s=w.store;pid=w.project_filter.currentData()
 def submit(form):
  form.inputs['title'].setText('Fictional design proposal');form.inputs['reference'].setText('PROP-001');form.inputs['response'].setPlainText('Scope: engineering coordination');form.accept();return form.result()
 monkeypatch.setattr(Form,'exec',submit);w.edit('Proposals');row=w.data['Proposals'][0]
 assert row['record_type']=='Proposal' and row['project_id']==pid
 s.save('registers',{'status':'Submitted'},row['id']);source=tmp_path/'proposal.docx'
 from docx import Document
 doc=Document();doc.add_paragraph('Fictional proposal');doc.save(source)
 fid=s.import_finance_files('registers',row['id'],[source])[0];copy=tmp_path/'copy.docx';s.save_finance_copy(fid,copy);assert copy.read_bytes()==source.read_bytes()
 w.refresh();rows=w.rows_for_export('Proposals');out=tmp_path/'proposals.csv';s.export(out,rows);assert 'PROP-001' in out.read_text(encoding='utf-8-sig')
 from cpc.exports import write_docx
 write_docx(tmp_path/'report.docx','Proposals',rows)
 with zipfile.ZipFile(tmp_path/'report.docx') as archive:assert b'Fictional design proposal' in archive.read('word/document.xml')
 assert w.nav_item('Rebates & Incentives').text()=='Rebates'
 w.hide_sidebar_section('Rebates & Incentives');w.populate_jump_menu();next(a for a in w.jump_menu.actions() if a.text()=='Show Rebates').trigger();assert not w.nav_item('Rebates & Incentives').isHidden()
 assert w.tables['Rebates & Incentives'].rowCount()>0
 count=len(s.all('rebates'));backup=s.delete_records([('registers',row['id'])]);assert not s.rows('SELECT id FROM registers WHERE id=?',(row['id'],));assert len(s.all('rebates'))==count
 s.restore(backup);assert s.rows('SELECT title FROM registers WHERE id=?',(row['id'],))[0]['title']=='Fictional design proposal'
 assert s.db.execute('PRAGMA user_version').fetchone()[0]==13

def test_branding_has_transparent_multisize_windows_icon(window,tmp_path):
 from scripts.build_branding import build
 from PySide6.QtGui import QImage
 assert not window.windowIcon().isNull();build(tmp_path)
 data=(tmp_path/'app.ico').read_bytes();assert struct.unpack('<HHH',data[:6])==(0,1,7)
 sizes=[]
 for i in range(7):
  width,height,_,_,_,_,length,offset=struct.unpack('<BBBBHHII',data[6+i*16:22+i*16]);image=QImage.fromData(data[offset:offset+length],'PNG');sizes.append(image.width());assert image.width()==image.height() and not image.isNull()
 assert sizes==[16,24,32,48,64,128,256]
 assert not QImage(str(tmp_path/'wizard.bmp')).isNull()
