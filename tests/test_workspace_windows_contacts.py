import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication,QMessageBox
from cpc.ui import Window,Form
from cpc.store import Store
from cpc.city_permits import CITY,COUNTY,metadata

@pytest.fixture
def store(tmp_path):
 s=Store(tmp_path/'data.sqlite3');s.seed();yield s;s.db.close()
@pytest.fixture
def window(store,monkeypatch):
 app=QApplication.instance() or QApplication([])
 def fail(*args):raise AssertionError(str(args[-1]))
 monkeypatch.setattr(QMessageBox,'warning',fail)
 w=Window(store);w.show();w.project_filter.setCurrentIndex(1);app.processEvents();yield w;w.close()

def permit(w):
 pid=w.project_filter.currentData();rid=w.store.configure_city_permit(dict(project_id=pid,title='Example City permit',jurisdiction_key=CITY,occupancy_type='Commercial',work_type='New Construction',permit_family='Building',currency='USD'))
 w.refresh();w.city_permit_select.setCurrentIndex(w.city_permit_select.findData(rid));return rid

def test_optional_contacts_create_edit_collapse_unlink(window,store,monkeypatch):
 w=window;rid=permit(w)
 assert not w.agency_group.isChecked() and w.agency_body.isHidden()
 w.agency_group.setChecked(True);assert not w.agency_body.isHidden()
 def create(form):
  assert form.inputs['role'].currentText()=='City Official'
  for key,value in dict(name='Fictional city reviewer',department='Building review',phone='555-0100',email='reviewer@example.com').items():form.inputs[key].setText(value)
  form.accept();return form.result()
 monkeypatch.setattr(Form,'exec',create);w.new_agency_contact()
 row=store.city_agency_contacts(rid)[0];assert row['name']=='Fictional city reviewer' and row['department']=='Building review'
 w.agency_table.selectRow(0)
 def edit(form):
  assert form.inputs['name'].text()=='Fictional city reviewer'
  form.inputs['phone'].setText('555-0111');form.inputs['department'].setText('Planning');form.accept();return form.result()
 monkeypatch.setattr(Form,'exec',edit);w.edit_agency_contact()
 assert store.city_agency_contacts(rid)[0]['phone']=='555-0111'
 assert store.city_agency_contacts(rid)[0]['department']=='Planning'
 w.agency_group.setChecked(False);assert w.agency_body.isHidden()
 w.agency_table.selectRow(0);w.unlink_agency_contact();assert store.city_agency_contacts(rid)==[]
 assert store.rows('SELECT name FROM contacts WHERE id=?',(row['contact_id'],))

def test_contact_links_swap_backup_export_privacy_and_invalid_ids(window,store,tmp_path):
 w=window;rid=permit(w);cid=store.save('contacts',dict(name='Fictional county official',role='County Official',phone='555-0120'))
 store.set_city_agency_contacts(rid,[dict(contact_id=cid,department='County planning')])
 with pytest.raises(ValueError):store.set_city_agency_contacts(rid,[dict(contact_id=999999,department='Bad')])
 with pytest.raises(ValueError):store.set_city_agency_contacts(rid,[dict(contact_id=cid,department='password=example-forbidden')])
 assert store.city_agency_contacts(rid)[0]['department']=='County planning'
 backup=tmp_path/'before.sqlite3';store.backup(backup)
 store.configure_city_permit(dict(project_id=w.project_filter.currentData(),title='County permit',jurisdiction_key=COUNTY,occupancy_type='Commercial',work_type='New Construction',permit_family='Building'),rid,confirmed=True)
 assert store.city_agency_contacts(rid)[0]['name']=='Fictional county official'
 assert any('Fictional county official' in str(r['value']) for r in store.compliance_rows(w.project_filter.currentData()))
 store.set_city_agency_contacts(rid,[]);store.restore(backup)
 assert store.city_agency_contacts(rid)[0]['phone']=='555-0120'
 assert store.db.execute('PRAGMA user_version').fetchone()[0]==12

def test_detach_close_reset_preserves_widget_identity_and_records(window,store):
 w=window;original=dict(w.workspace_pages);count=w.stack.count();before=store.all('tasks')
 assert not w.separate_windows.isChecked() and not w.open_window_button.isEnabled()
 w.separate_windows.setChecked(True);w.navigate('Tasks');w.open_window_button.click();w.detach_section('Documents')
 assert len(w.section_windows)==2 and w.stack.count()==count
 assert w.tables['Tasks'].window()==w.section_windows['Tasks']['window']
 first=w.section_windows['Tasks']['window'];w.detach_section('Tasks');assert w.section_windows['Tasks']['window'] is first
 w.choose_theme('light');w.refresh_from_disk();assert len(w.section_windows)==2
 first.close();assert 'Tasks' not in w.section_windows and w.stack.widget(w.navigation.index('Tasks')) is original['Tasks']
 w.separate_windows.setChecked(False);assert not w.section_windows and w.stack.count()==count
 assert all(w.stack.widget(i) is original[t] for i,t in enumerate(w.navigation))
 assert store.all('tasks')==before

def test_detached_context_hide_and_main_close(window,store):
 w=window;w.separate_windows.setChecked(True);w.navigate('Tasks');w.detach_section('Tasks')
 other=store.save('projects',{'name':'Other shared workspace'});w.refresh();w.project_filter.setCurrentIndex(w.project_filter.findData(other))
 assert 'Other shared workspace' in w.section_windows['Tasks']['window'].windowTitle()
 assert w.tables['Tasks'].rowCount()==0
 w.hide_sidebar_section('Tasks');assert 'Tasks' not in w.section_windows
 w.detach_section('Documents');w.close();assert not w.section_windows

def test_jump_menu_order_visibility_nested_tabs_and_mode_persistence(window,store):
 w=window;w.hide_sidebar_section('Meetings');w.populate_jump_menu()
 assert 'Meetings' not in [a.text() for a in w.jump_menu.actions()]
 next(a for a in w.jump_menu.actions() if a.text()=='Tasks').trigger();assert w.current=='Tasks'
 w.show_all_sections();w.navigate('Regulatory & Permits');w.reg_tabs.setCurrentIndex(0)
 w.populate_jump_menu();menus=[a.menu() for a in w.jump_menu.actions() if a.menu()]
 action=next(a for m in menus for a in m.actions() if a.text()=='File checks');action.trigger()
 assert w.reg_tabs.tabText(w.reg_tabs.currentIndex()).replace('&&','&')=='City & County'
 assert w.city_inner_tabs.tabText(w.city_inner_tabs.currentIndex())=='File checks'
 w.separate_windows.setChecked(True);w.close();second=Window(store)
 try:
  assert second.separate_windows.isChecked() and not second.section_windows
  second.separate_windows.setChecked(False);assert second.separate_windows.text()=='Switch to separate windows'
 finally:second.close()

def test_agency_contact_draft_resumes_for_original_permit(window,store,monkeypatch):
 w=window;rid=permit(w)
 def interrupt(form):
  form.inputs['name'].setText('Recoverable fictional reviewer');form.inputs['department'].setText('Building permits');form.save_recovery_draft();return 0
 monkeypatch.setattr(Form,'exec',interrupt);w.new_agency_contact()
 draft=next(d for d in store.drafts() if d['metadata'].get('city_action')=='agency_new')
 w.project_filter.setCurrentIndex(0)
 def recover(form):
  assert form.inputs['name'].text()=='Recoverable fictional reviewer'
  assert form.inputs['department'].text()=='Building permits'
  form.accept();return form.result()
 monkeypatch.setattr(Form,'exec',recover);w.resume_city_draft(draft)
 assert store.city_agency_contacts(rid)[0]['name']=='Recoverable fictional reviewer' and not store.drafts()
