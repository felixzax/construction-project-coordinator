import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
import pytest
from PySide6.QtWidgets import QApplication,QMessageBox,QCheckBox
from PySide6.QtGui import QImage,QColor
from cpc.store import Store
from cpc.ui import Window,Form
from cpc.project_package import export_project

@pytest.fixture
def window(tmp_path,monkeypatch):
 app=QApplication.instance() or QApplication([]);s=Store(tmp_path/'office'/'coordinator.sqlite3');s.seed()
 def fail(*args):raise AssertionError(str(args[-1]))
 monkeypatch.setattr(QMessageBox,'warning',fail);w=Window(s);w.project_filter.setCurrentIndex(1);w.show();app.processEvents();yield w;w.close();s.db.close()

def test_assignment_email_or_optional_contractor_number(window,monkeypatch):
 w=window
 def enter(form):
  assert form.inputs['contractor_project_number'].isHidden()
  form.inputs['title'].setText('Electrical contractor');form.inputs['email'].setText('contractor@example.com');form.accept();return form.result()
 monkeypatch.setattr(Form,'exec',enter);w.edit('Contractor Assignments')
 assert w.store.all('contractor_assignments')[0]['email']=='contractor@example.com'
 w.tables['Contractor Assignments'].selectRow(0)
 def number(form):
  box=next(b for b in form.findChildren(QCheckBox) if b.text()=='Use contractor project number (optional)');box.setChecked(True)
  assert not form.inputs['contractor_project_number'].isHidden()
  form.inputs['contractor_project_number'].setText('ELEC-2026-123');form.accept();return form.result()
 monkeypatch.setattr(Form,'exec',number);w.edit('Contractor Assignments',True)
 assert w.store.all('contractor_assignments')[0]['contractor_project_number']=='ELEC-2026-123'

def test_email_screenshot_index_task_and_payment_followup(window,monkeypatch):
 w=window;pid=w.project_filter.currentData();eid=w.store.save('email_evidence',dict(project_id=pid,title='Fictional instruction',subject='Review revised plan',sender='reviewer@example.com',instructions='Confirm the revised dimensions',captured_by='Office example',captured_on='2026-12-03'))
 w.refresh();w.tables['Email Evidence'].selectRow(0);image=QImage(24,24,QImage.Format_ARGB32);image.fill(QColor('navy'));QApplication.clipboard().setImage(image);w.paste_email_screenshot()
 files=w.store.finance_files('email_evidence',eid);assert len(files)==1 and files[0]['original_name']=='email-screenshot.png'
 captured=[];monkeypatch.setattr(w,'export_rows_dialog',lambda title,rows,kind:captured.extend(rows));w.export_evidence_index('csv')
 assert captured[0]['sha256']==files[0]['sha256'] and captured[0]['captured_by']=='Office example'
 w.tables['Email Evidence'].selectRow(0)
 def task(form):
  assert 'Confirm the revised dimensions' in form.inputs['notes'].toPlainText();form.accept();return form.result()
 monkeypatch.setattr(Form,'exec',task);w.task_from_email_evidence()
 assert any(t['title']=='Follow up: Fictional instruction' for t in w.store.all('tasks'))
 iid=w.store.save('payment_applications',dict(project_id=pid,title='Approved progress payment',status='Approved',gross_amount='500',deadline='2020-01-01',evidence_id=eid))
 w.refresh();assert any(r.get('_source_table')=='payment_applications' and r['_source_id']==iid for r in w.data['Dashboard'])

def test_open_package_uses_new_workspace_and_trusted_executable(window,tmp_path,monkeypatch):
 from cpc import business_ui
 w=window;pid=w.project_filter.currentData();package=tmp_path/'handoff.cpcpack';export_project(w.store,pid,package)
 before=w.store.all('projects');monkeypatch.setattr(w,'choose_package',lambda:str(package));monkeypatch.setattr(w,'package_dialog',lambda *args:True)
 monkeypatch.setattr(business_ui.QStandardPaths,'writableLocation',lambda *_:str(tmp_path/'copies'))
 launched=[];monkeypatch.setattr(business_ui.subprocess,'Popen',lambda command,env:launched.append((command,env)))
 w.open_project_package();assert len(launched)==1
 command,env=launched[0];assert command[0]==business_ui.sys.executable and str(package) not in command
 assert env['CPC_DATA_DIR']!=str(w.store.path.parent)
 copied=Store(Path(env['CPC_DATA_DIR'])/'coordinator.sqlite3')
 try:
  assert len(copied.all('projects'))==1 and copied.all('projects')[0]['portable_id']==w.store.rows('SELECT portable_id FROM projects WHERE id=?',(pid,))[0]['portable_id']
  second=Window(copied)
  try:assert second.windowTitle().startswith('[Working copy]') and second.project_filter.currentData()==pid
  finally:second.close()
 finally:copied.db.close()
 w.handoff_copies.selectRow(0);w.reopen_working_copy();assert len(launched)==2 and launched[1][1]['CPC_DATA_DIR']==launched[0][1]['CPC_DATA_DIR']
 assert w.store.all('projects')==before

def test_handoff_preview_is_human_readable_and_names_original_files(window,tmp_path,monkeypatch):
 from PySide6.QtWidgets import QDialog,QTextBrowser
 w=window;pid=w.project_filter.currentData();eid=w.store.save('email_evidence',dict(project_id=pid,title='Scope approval'))
 source=tmp_path/'original-approval.pdf';source.write_bytes(b'%PDF-1.4 fictional approved scope');w.store.import_finance_files('email_evidence',eid,[source])
 manifest=export_project(w.store,pid,tmp_path/'preview.cpcpack',record_export=False)
 def inspect(dialog):
  text=dialog.findChild(QTextBrowser).toPlainText()
  assert 'original-approval.pdf' in text and 'Scope approval' in text and 'Financial sections: Omitted' in text
  assert 'record_fingerprints' not in text and 'database.sqlite3' not in text
  dialog.accept();return dialog.result()
 monkeypatch.setattr(QDialog,'exec',inspect);assert w.package_dialog(manifest)

def test_file_menu_keeps_handoff_actions_available_when_section_hidden(window,monkeypatch):
 w=window;w.hide_sidebar_section('Project Handoff');calls=[]
 monkeypatch.setattr(w,'export_project_package',lambda:calls.append('export'));monkeypatch.setattr(w,'open_project_package',lambda:calls.append('open'))
 actions=w.handoff_file_menu.actions();assert actions[0].shortcut().toString()=='Ctrl+O' and actions[1].shortcut().toString()=='Ctrl+Shift+S'
 actions[0].trigger();actions[1].trigger();assert calls==['open','export']
 actions[2].trigger();assert not w.nav_item('Project Handoff').isHidden() and w.current=='Project Handoff'
