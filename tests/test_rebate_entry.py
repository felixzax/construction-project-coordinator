"""Exercise the actual rebate dialog, persistence and export of custom types."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication,QPushButton,QMessageBox
from cpc.store import Store
from cpc.ui import Window,Form


def test_custom_rebate_type_create_edit_reopen_export_and_draft(tmp_path,monkeypatch):
 app=QApplication.instance() or QApplication([])
 store=Store(tmp_path/'rebates.sqlite3')
 project=store.save('projects',{'name':'Fictional rebate project'})
 other=store.save('projects',{'name':'Other project'})
 w=Window(store);w.project_filter.setCurrentIndex(w.project_filter.findData(project))
 def fail(*args):raise AssertionError(str(args[-1]))
 monkeypatch.setattr(QMessageBox,'warning',fail)
 page=w.tables['Rebates & Incentives'].parentWidget()
 button=next(b for b in page.findChildren(QPushButton) if b.text()=='New rebate')
 calls=[]
 def submit(form):
  kind=form.inputs['program_type'];assert kind.isEditable()
  layout=kind.parentWidget().layout()
  assert layout.labelForField(kind).text()=='Type of rebate'
  assert layout.labelForField(form.inputs['estimated_amount']).text()=='Estimated rebate amount'
  if not calls:
   form.inputs['title'].setText('Fictional heat pump rebate');kind.setEditText('Hybrid heat pump installation')
   form.inputs['estimated_amount'].setText('800')
   form._draft_timer.stop();kind.setEditText('Hybrid heat pump installation custom')
   assert form._draft_timer.isActive()
   kind.setEditText('Hybrid heat pump installation')
   form.save_recovery_draft()
   assert store.drafts()[0]['values']['program_type']=='Hybrid heat pump installation'
  else:
   assert kind.currentText()=='Hybrid heat pump installation'
   kind.setEditText('Custom utility retrofit');form.inputs['approved_amount'].setText('750')
  calls.append(True);form.accept();return form.result()
 monkeypatch.setattr(Form,'exec',submit)
 button.click()
 assert len(store.all('rebates'))==1 and not store.drafts()
 w.tables['Rebates & Incentives'].selectRow(0);w.edit('Rebates & Incentives',True)
 row=store.all('rebates')[0]
 assert row['program_type']=='Custom utility retrofit' and row['approved_amount']=='750.00'
 assert row['project_id']==project
 w.project_filter.setCurrentIndex(w.project_filter.findData(other));assert w.tables['Rebates & Incentives'].rowCount()==0
 w.close();store.db.close()
 store=Store(tmp_path/'rebates.sqlite3')
 try:
  assert store.all('rebates')[0]['program_type']=='Custom utility retrofit'
  out=tmp_path/'rebates.csv';store.export(out,store.scope_rows('rebates'))
  assert 'Custom utility retrofit' in out.read_text(encoding='utf-8-sig')
  assert store.db.execute('PRAGMA user_version').fetchone()[0]==13
 finally:store.db.close()
