"""Optional permit contacts, using existing directory and permit metadata."""
from PySide6.QtWidgets import QWidget,QGroupBox,QVBoxLayout,QHBoxLayout,QLabel,QAbstractItemView,QToolButton,QMenu
from .city_permits import metadata
from .table import DataTable

class AgencyContactsUI:
 def build_city_tab(self,layout):
  super().build_city_tab(layout)
  self.agency_group=QGroupBox('City / County Contacts (optional — expand)');self.agency_group.setCheckable(True);self.agency_group.setChecked(False)
  outer=QVBoxLayout(self.agency_group);self.agency_body=QWidget();body=QVBoxLayout(self.agency_body);outer.addWidget(self.agency_body)
  note=QLabel('Link optional directory contacts to the selected permit. Department is specific to this permit; directory name, phone and email remain shared.');note.setWordWrap(True);body.addWidget(note)
  bar=QHBoxLayout();body.addLayout(bar)
  self.button(bar,'Link contact',lambda:self.link_agency_contact());self.button(bar,'New contact',lambda:self.new_agency_contact());self.button(bar,'Edit contact',lambda:self.edit_agency_contact());self.button(bar,'Unlink selected',self.unlink_agency_contact)
  export=QToolButton();export.setText('Export');export.setPopupMode(QToolButton.InstantPopup);menu=QMenu(export)
  for kind in ('csv','docx'):menu.addAction(kind.upper(),lambda checked=False,k=kind:self.export_rows_dialog('City County Contacts',[{key:r.get(key,'') for key in ('name','department','role','company','phone','email')} for r in self.agency_rows],k))
  export.setMenu(menu);bar.addWidget(export)
  self.agency_table=DataTable();self.agency_table.setEditTriggers(QAbstractItemView.NoEditTriggers);self.agency_table.setMaximumHeight(180);body.addWidget(self.agency_table)
  self.agency_body.hide();self.agency_group.toggled.connect(lambda expanded:(self.agency_body.setVisible(expanded),self.agency_group.setTitle('City / County Contacts (optional — '+('collapse' if expanded else 'expand')+')')));layout.insertWidget(2,self.agency_group)
 def refresh_city_lists(self,*args):
  super().refresh_city_lists(*args)
  if not hasattr(self,'agency_table'):return
  rid=self.city_permit_select.currentData();self.agency_rows=self.store.city_agency_contacts(rid) if rid else []
  self.agency_body.setEnabled(bool(rid));self.render_recovery_table(self.agency_table,[{k:r.get(k,'') for k in ('name','department','role','company','phone','email')} for r in self.agency_rows])
 def link_agency_contact(self,initial=None,draft_key=None):
  def action():
   from .ui import Form
   rid=self.city_selected_id();self.store.city_details(rid)
   choices={'contact_id':[(r['name']+' — '+r['role'],r['id']) for r in self.store.all('contacts')]}
   if not choices['contact_id']:raise ValueError('Create a directory contact first, then link it here')
   form=Form(self,'Link City / County contact',['contact_id','department'],initial or {},choices)
   def save(values):
    contacts=[dict(contact_id=r['contact_id'],department=r['department']) for r in self.store.city_agency_contacts(rid)]
    contacts=[r for r in contacts if r['contact_id']!=values['contact_id']];contacts.append(values);self.store.set_city_agency_contacts(rid,contacts)
   form.persist=save;form.enable_draft('reg_permit_details',extra={'city_action':'agency_link','register_id':rid},key=draft_key)
   if form.exec():self.refresh_city_lists()
  self.guard(action)
 def selected_agency_contact(self):
  i=self.agency_table.currentRow()
  if i<0:raise ValueError('Select a City / County contact first')
  return self.agency_rows[i]
 def new_agency_contact(self,initial=None,draft_key=None):
  def action():
   from .ui import Form
   from .privacy import check_values
   from .city_permits import CITY
   rid=self.city_selected_id();details=self.store.city_details(rid)
   role='City Official' if details['jurisdiction_key']==CITY else 'County Official' if 'County' in details['jurisdiction_key'] else 'Other'
   form=Form(self,'New City / County contact',['name','role','company','email','phone','department','notes'],initial or {'role':role},self.choices('contacts'))
   def save(values):
    check_values(values);cid=self.store.save('contacts',{k:v for k,v in values.items() if k!='department'})
    links=[dict(contact_id=r['contact_id'],department=r['department']) for r in self.store.city_agency_contacts(rid)];links.append(dict(contact_id=cid,department=values['department']));self.store.set_city_agency_contacts(rid,links)
   form.persist=save;form.enable_draft('contacts',extra={'city_action':'agency_new','register_id':rid},key=draft_key)
   if form.exec():self.refresh()
  self.guard(action)
 def edit_agency_contact(self,initial=None,draft_key=None,contact_id=None):
  def action():
   from .ui import Form
   rid=self.city_selected_id();row=next((r for r in self.agency_rows if r['contact_id']==contact_id),None) if contact_id else self.selected_agency_contact()
   if not row:raise ValueError('The contact link was removed; restore its recovery snapshot first')
   contact=self.store.rows('SELECT * FROM contacts WHERE id=?',(row['contact_id'],))[0]
   form=Form(self,'Edit City / County contact',['name','role','company','email','phone','notes','department'],initial or dict(contact,department=row['department']),self.choices('contacts'))
   def save(values):
    from .privacy import check_values
    check_values(values)
    self.store.save('contacts',{k:v for k,v in values.items() if k!='department'},contact['id'])
    links=[dict(contact_id=r['contact_id'],department=values['department'] if r['contact_id']==contact['id'] else r['department']) for r in self.store.city_agency_contacts(rid)];self.store.set_city_agency_contacts(rid,links)
   form.persist=save;form.enable_draft('contacts',contact['id'],extra={'city_action':'agency_edit','register_id':rid},key=draft_key)
   if form.exec():self.refresh()
  self.guard(action)
 def unlink_agency_contact(self):
  def action():
   rid=self.city_selected_id();row=self.selected_agency_contact();self.store.set_city_agency_contacts(rid,[dict(contact_id=r['contact_id'],department=r['department']) for r in self.agency_rows if r['contact_id']!=row['contact_id']]);self.refresh_city_lists()
  self.guard(action)
 def resume_city_draft(self,draft):
  action=draft['metadata'].get('city_action','')
  if not action.startswith('agency_'):return super().resume_city_draft(draft)
  rid=draft['metadata']['register_id'];parents=self.store.rows('SELECT project_id FROM registers WHERE id=?',(rid,))
  if not parents:raise ValueError('The permit was deleted; restore its recovery snapshot first')
  self.project_filter.setCurrentIndex(self.project_filter.findData(parents[0]['project_id']));self.city_permit_select.setCurrentIndex(self.city_permit_select.findData(rid))
  if action=='agency_new':return self.new_agency_contact(draft['values'],draft['id'])
  if action=='agency_link':return self.link_agency_contact(draft['values'],draft['id'])
  if action=='agency_edit':return self.edit_agency_contact(draft['values'],draft['id'],draft['row_id'])
