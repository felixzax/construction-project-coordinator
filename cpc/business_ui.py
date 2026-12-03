"""Compact financial coordination, assignment, evidence and handoff workspaces."""
from datetime import date
from pathlib import Path
import json,os,shutil,subprocess,sys,tempfile,uuid
from PySide6.QtCore import QStandardPaths
from PySide6.QtGui import QGuiApplication,QAction,QKeySequence
from PySide6.QtWidgets import QWidget,QVBoxLayout,QHBoxLayout,QLabel,QLineEdit,QTabWidget,QToolButton,QMenu,QAbstractItemView,QCheckBox,QFileDialog,QDialog,QDialogButtonBox,QTextBrowser,QMessageBox
from .table import DataTable
from .business import BUSINESS_FIELDS
from .regulatory import PRIVACY_NOTE

BUSINESS_PAGES={'Contractor Assignments':'contractor_assignments','Email Evidence':'email_evidence','Payment Applications':'payment_applications','Recorded Payments':'payment_entries','Budget Forecasts':'budget_forecasts'}
FINANCIAL_TABS=('Payment Applications','Recorded Payments','Budget Forecasts','Cash Flow','Cost Forecast')
EVIDENCE_HELP='''Capture an email paper trail (no email-account connection is needed):
1. Open the email in Outlook or your usual email application. Show the sender, recipients, subject and date, along with the instructions.
2. Press Windows + Shift + S and select the relevant area. Review/redact logins, passwords, payment/account details and unrelated personal information first.
3. Save the snip as PNG/JPG and attach it using Files, or copy it and choose Paste screenshot here after saving an evidence record.
4. Optionally use Print → Microsoft Print to PDF, or Save as .msg/.eml where your email client supports it, then attach that file through Files.
5. Record the email date, who captured it, and the instruction/decision in this record. Create a separate entry for later replies when sender/date differs; keep earlier original files.
Menu names vary between Outlook versions. Screenshots and hashes help organize retained bytes; they do not verify the sender, establish a legal chain of custody or make an instruction an approved change order.
'''+PRIVACY_NOTE

class BusinessUI:
 def __init__(self,*args,**kwargs):
  super().__init__(*args,**kwargs)
  self.handoff_file_menu=QMenu('File',self)
  actions=self.menuBar().actions()
  if actions:self.menuBar().insertMenu(actions[0],self.handoff_file_menu)
  else:self.menuBar().addMenu(self.handoff_file_menu)
  for title,shortcut,callback in [('Open project package…','Ctrl+O',lambda:self.open_project_package()),('Export selected project package…','Ctrl+Shift+S',lambda:self.export_project_package()),('Project handoff workspace','',lambda:self.reveal_section('Project Handoff'))]:
   action=QAction(title,self);action.triggered.connect(callback)
   if shortcut:action.setShortcut(QKeySequence(shortcut))
   self.handoff_file_menu.addAction(action)
  menu=self.menuBar().addMenu('Help');menu.addAction('About Construction Project Coordinator',lambda:QMessageBox.about(self,'Construction Project Coordinator — Haluvo LLC','Publisher: Haluvo LLC\nLocal project coordination, financial review and project handoffs.\nNo bank transfers, live email connection or automatic conflict merge.\nPackages and local data are not encrypted.'))
  origin=self.store.path.parent/'handoff-origin.json'
  if origin.is_file():
   metadata=json.loads(origin.read_text());index=self.project_filter.findData(metadata['project_id'])
   if index>=0:self.project_filter.setCurrentIndex(index)
   self.setWindowTitle('[Working copy] '+self.windowTitle());banner=QLabel('Working copy — edits save here. Use File → Export selected project package to send them back; the received package is unchanged.');banner.setWordWrap(True);self.project_controls.parentWidget().layout().insertWidget(0,banner)
 def build_page(self,title):
  if title not in ('Financial Controls','Contractor Assignments','Email Evidence','Project Handoff'):return super().build_page(title)
  page=QWidget();layout=QVBoxLayout(page);heading=QLabel(title);heading.setObjectName('heading');layout.addWidget(heading)
  hints={'Financial Controls':'Track payable/receivable applications, retainage, recorded payments and cost forecasts by currency. These are coordination records, not bank transfers. Receipts & Parts remains the source of budget actuals; invoices/payments do not add a second cost.',
   'Contractor Assignments':'Use the contractor’s own project number if they have one, or an email/contact instead. Numbers are optional; no portal account or password is stored.',
   'Email Evidence':'Save an entry, then use More → Paste screenshot, or attach saved email/PDF/image files through Files. More includes capture instructions and Create follow-up task. '+PRIVACY_NOTE,
   'Project Handoff':'Share a selected-project .cpcpack snapshot with retained files. Open as a separate editable working copy; export a new package to return changes. No silent merge or live shared database. Packages are not encrypted. Review all included data/files before sharing.'}
  hint=QLabel(hints[title]);hint.setWordWrap(True);layout.addWidget(hint)
  if title=='Project Handoff':
   bar=QHBoxLayout();layout.addLayout(bar)
   for text,fn in [('Export project package',self.export_project_package),('Inspect package',self.inspect_project_package),('Open editable copy',self.open_project_package),('Compare package',self.compare_project_package)]:self.button(bar,text,fn)
   info=QTextBrowser();info.setMaximumHeight(230);info.setPlainText('A project package is a handoff snapshot, not live synchronization.\n\nFinancial sections are omitted by default. Notes, communications, permit valuations and attached documents may still mention prices or personal information: review the preview and recipient before sending. Passwords/payment details/certificate files remain prohibited.\n\nThe receiver uses this Windows app to open an independent working copy. Their edits stay local until they export and return another package. Compare changes explicitly; this version never merges overlapping edits or replaces the office database.\n\nAll included contacts/files are visible to anyone with the package. Hash checks detect corruption against the manifest; they do not authenticate a sender. A Windows laptop can work offline. There is no iOS/Android app or simultaneous multi-user editing.');layout.addWidget(info)
   layout.addWidget(QLabel('Recent working copies — local edits are retained here until you export a return package.'));self.handoff_copies=DataTable();self.handoff_copies.setEditTriggers(QAbstractItemView.NoEditTriggers);layout.addWidget(self.handoff_copies);self.button(layout,'Reopen selected working copy',self.reopen_working_copy);self.stack.addWidget(page);return
  if title=='Financial Controls':
   self.financial_tabs=QTabWidget();layout.addWidget(self.financial_tabs)
   for name in FINANCIAL_TABS:
    tab=QWidget();column=QVBoxLayout(tab);self.financial_tabs.addTab(tab,name);self.build_business_table(column,name)
  else:self.build_business_table(layout,title)
  self.stack.addWidget(page)
 def build_business_table(self,layout,name):
  bar=QHBoxLayout();layout.addLayout(bar)
  if name in BUSINESS_PAGES:
   self.button(bar,'New',lambda _,n=name:self.edit(n));self.button(bar,'Edit',lambda _,n=name:self.edit(n,True));self.button(bar,'Files',lambda _,n=name:self.business_files(n))
   more=QToolButton();more.setText('More');more.setPopupMode(QToolButton.InstantPopup);menu=QMenu(more)
   menu.addAction('Delete selected',lambda checked=False,n=name:self.delete_business(n))
   if name=='Email Evidence':menu.addAction('Paste screenshot',self.paste_email_screenshot);menu.addAction('How to capture an email',self.email_evidence_help);menu.addAction('Create follow-up task',self.task_from_email_evidence)
   more.setMenu(menu);bar.addWidget(more)
  export=QToolButton();export.setText('Export');export.setPopupMode(QToolButton.InstantPopup);menu=QMenu(export)
  for kind in ('csv','docx'):menu.addAction(kind.upper(),lambda checked=False,n=name,k=kind:self.export_section(n,k))
  if name=='Email Evidence':
   menu.addSeparator()
   for kind in ('csv','docx'):menu.addAction('Evidence index '+kind.upper(),lambda checked=False,k=kind:self.export_evidence_index(k))
  export.setMenu(menu);bar.addWidget(export);bar.addStretch()
  entry=QLineEdit();entry.setPlaceholderText('Filter records…');entry.textChanged.connect(self.refresh);setattr(self,'filter_'+name,entry);layout.addWidget(entry)
  table=DataTable();table.setEditTriggers(QAbstractItemView.NoEditTriggers);table.setAlternatingRowColors(True);layout.addWidget(table);self.tables[name]=table
  if name in BUSINESS_PAGES:table.doubleClicked.connect(lambda _,n=name:self.edit(n,True));table.delete_selected=lambda n=name:self.delete_business(n)
 def choices(self,table):
  choices=super().choices(table);pid=self.project_filter.currentData() if hasattr(self,'project_filter') else None
  if table in BUSINESS_FIELDS:
   choices['project_id']=[(p['name'],p['id']) for p in self.store.all('projects')]
   for key,parent in [('contract_id','contracts'),('receipt_id','receipts'),('evidence_id','email_evidence'),('budget_id','budgets'),('application_id','payment_applications')]:
    choices[key]=[('None',None)]+[(r['title']+(' / '+r['currency'] if 'currency' in r else ''),r['id']) for r in self.store.all(parent) if not pid or r['project_id']==pid]
   choices['direction']=['Payable','Receivable']
   if table=='payment_applications':choices['status']=['Draft','Submitted','Approved','Disputed','Voided']
   if table=='contractor_assignments':choices['status']=['Active','Invited','On Hold','Completed']
  return choices
 def edit(self,title,existing=False):
  if title not in BUSINESS_PAGES:return super().edit(title,existing)
  from .ui import Form
  def action():
   if not self.store.all('projects'):raise ValueError('Create a project first')
   table=BUSINESS_PAGES[title];row=self.selected(title) if existing else dict(project_id=self.project_filter.currentData(),currency='USD',status='Draft' if table=='payment_applications' else 'Active',paid_date=date.today().isoformat(),captured_on=date.today().isoformat())
   form=Form(self,('Edit ' if existing else 'New ')+title,BUSINESS_FIELDS[table],row,self.choices(table))
   labels={'gross_amount':'Gross claim / invoice amount (including tax, if any)','retainage_amount':'Withheld retainage amount','released_retainage':'Released portion of retainage','remaining_uncommitted':'Additional future cost outside existing commitments','evidence_id':'Supporting email evidence (optional)'}
   for key,label in labels.items():
    field=form.inputs.get(key)
    if field is not None:field.parentWidget().layout().labelForField(field).setText(label)
   if table=='contractor_assignments':
    field=form.inputs['contractor_project_number'];label=field.parentWidget().layout().labelForField(field);toggle=QCheckBox('Use contractor project number (optional)');toggle.setChecked(bool(row.get('contractor_project_number')));field.setVisible(toggle.isChecked());label.setVisible(toggle.isChecked());form.layout().insertWidget(0,toggle)
    def show(checked):
     field.setVisible(checked);label.setVisible(checked)
     if not checked:field.clear()
    toggle.toggled.connect(show)
   form.persist=lambda values:self.store.save(table,values,row.get('id'));form.enable_draft(table,row.get('id'))
   if form.exec():self.refresh()
  self.guard(action)
 def refresh(self,*args):
  super().refresh(*args)
  if 'Email Evidence' not in self.tables:return
  names={p['id']:p['name'] for p in self.store.all('projects')};contacts={c['id']:c['name'] for c in self.store.all('contacts')}
  for title,table in BUSINESS_PAGES.items():
   rows=self.store.payment_rows() if table=='payment_applications' else self.store.all(table)
   for r in rows:r['project']=names.get(r['project_id'],'');r['contact']=contacts.get(r.get('contact_id'),'')
   if table=='payment_entries':
    apps={r['id']:r for r in self.store.all('payment_applications')}
    for r in rows:r['application']=apps[r['application_id']]['title'];r['currency']=apps[r['application_id']]['currency'];r['direction']=apps[r['application_id']]['direction']
   if table=='email_evidence':
    for r in rows:r['attachments']=len(self.store.finance_files('email_evidence',r['id']))
   if table=='budget_forecasts':
    budgets={r['id']:r for r in self.store.all('budgets')}
    for r in rows:r['budget']=budgets[r['budget_id']]['title'];r['currency']=budgets[r['budget_id']]['currency']
   self.fill(title,rows)
  pid=self.project_filter.currentData();cash=[]
  for project in self.store.all('projects'):
   if pid and project['id']!=pid:continue
   cash.extend(dict(r,project_id=project['id'],project=project['name']) for r in self.store.cash_summary(project['id']))
  self.fill('Cash Flow',cash);self.fill('Cost Forecast',self.store.cost_control_rows(pid))
  active={p['id'] for p in self.store.all('projects') if not p['archived']};extra=[]
  for r in self.store.payment_rows():
   if r['project_id'] in active and r['status']=='Approved' and r['deadline'] and r['balance']!='0.00':extra.append(dict(_source_table='payment_applications',_source_id=r['id'],project_id=r['project_id'],project=names[r['project_id']],kind=r['direction']+' follow-up',item=r['title'],deadline=r['deadline'],status=r['payment_state'],responsible=contacts.get(r['contact_id'],'')))
  self.fill('Dashboard',sorted(self.data.get('Dashboard',[])+extra,key=lambda r:r['deadline'] or '9999'))
  self.fill('Timeline',sorted(self.data.get('Timeline',[])+[dict(r,id=None,title=r['item'],phase='') for r in extra],key=lambda r:r['deadline'] or '9999'))
  self.reload_working_copies()
 def source_target(self,title,row):
  if title in BUSINESS_PAGES:return BUSINESS_PAGES[title],row['id']
  return super().source_target(title,row)
 def delete_business(self,title):
  def action():
   rows=[self.data[title][i] for i in self.tables[title].selected_record_rows()]
   if not rows:raise ValueError('Select a record first')
   if self.confirm_delete([(BUSINESS_PAGES[title],r['id']) for r in rows],title):self.refresh()
  self.guard(action)
 def business_files(self,title):
  self.guard(lambda:self.finance_file_manager(title,BUSINESS_PAGES[title],self.selected(title)))
 def email_evidence_help(self):
  dlg=QDialog(self);dlg.setWindowTitle('Email evidence — capture instructions');dlg.resize(680,520);layout=QVBoxLayout(dlg);text=QTextBrowser();text.setPlainText(EVIDENCE_HELP);layout.addWidget(text);buttons=QDialogButtonBox(QDialogButtonBox.Close);buttons.rejected.connect(dlg.reject);layout.addWidget(buttons);dlg.exec()
 def export_evidence_index(self,kind):
  rows=[]
  for r in self.data.get('Email Evidence',[]):
   for file in self.store.finance_files('email_evidence',r['id']):rows.append(dict(evidence=r['title'],sender=r['sender'],email_date=r['email_date'],subject=r['subject'],instructions=r['instructions'],captured_by=r['captured_by'],captured_on=r['captured_on'],file=file['original_name'],sha256=file['sha256'],bytes=file['byte_size'],retained_on=file['added_date']))
  self.export_rows_dialog('Email evidence index',rows,kind)
 def paste_email_screenshot(self):
  def action():
   row=self.selected('Email Evidence');image=QGuiApplication.clipboard().image()
   if image.isNull():raise ValueError('Copy a screenshot first (Windows + Shift + S), or attach the saved image through Files')
   with tempfile.TemporaryDirectory() as folder:
    path=Path(folder)/'email-screenshot.png'
    if not image.save(str(path),'PNG'):raise ValueError('Screenshot could not be saved')
    self.store.import_finance_files('email_evidence',row['id'],[path],notes='Screenshot captured manually; review source headers and context')
   self.refresh();self.statusBar().showMessage('Screenshot retained in this evidence record’s Files.',8000)
  self.guard(action)
 def task_from_email_evidence(self):
  from .ui import Form
  from .store import FIELDS
  def action():
   row=self.selected('Email Evidence');values=dict(project_id=row['project_id'],title='Follow up: '+row['title'],contact_id=row['contact_id'],priority='Normal',status='Not Started',notes='Email evidence #'+str(row['id'])+' — '+row['subject']+'\n'+row['instructions'])
   form=Form(self,'Create follow-up from email evidence',FIELDS['tasks'],values,self.choices('tasks'));form.persist=lambda v:self.store.save('tasks',v);form.enable_draft('tasks')
   if form.exec():self.refresh()
  self.guard(action)
 def package_dialog(self,manifest,extra=''):
  lines=['Project: '+manifest['project_name'],'Prepared by: '+(manifest['prepared_by'] or 'Not entered')+' (not authenticated)','Recipient: '+(manifest['recipient'] or 'Not entered'),'Package created: '+manifest['created'],'Package reference: '+manifest['package_id'],'Financial sections: '+('Included' if manifest['financial_sections_included'] else 'Omitted'),'Notes: '+(manifest['notes'] or 'None'),'','Included project records:']
  labels={'versions':'Document revisions','finance_files':'Retained file references','work_packages':'Trade coordination','payment_entries':'Recorded payments','budget_forecasts':'Budget forecasts'}
  for table,count in manifest['record_counts'].items():
   if count and table not in ('app_session','form_drafts') and not table.startswith('reg_'):lines.append('  '+labels.get(table,table.replace('_',' ').title())+': '+str(count))
  regulatory=sum(count for table,count in manifest['record_counts'].items() if table.startswith('reg_'))
  if regulatory:lines.append('  Permit / compliance tracking records: '+str(regulatory))
  lines+=['','Included documents:']
  index=manifest.get('attachment_index',[])
  if index:
   for item in index:
    size=manifest['files'][item['package_path']]['bytes'];lines.append('  '+item['filename']+' — '+item['record_name']+' ('+str(size)+' bytes)')
  else:
   lines.extend('  '+name+' ('+str(meta['bytes'])+' bytes)' for name,meta in manifest['files'].items() if name!='database.sqlite3')
  if len(manifest['files'])==1:lines.append('  No retained document files')
  lines+=['',extra,'','Not encrypted. All included records and files are visible to the recipient. Check notes, images and documents for private material. Checksums do not verify sender identity. No automatic merge.']
  dlg=QDialog(self);dlg.setWindowTitle('Review project package');dlg.resize(820,650);layout=QVBoxLayout(dlg);text=QTextBrowser();text.setPlainText('\n'.join(lines));layout.addWidget(text);buttons=QDialogButtonBox(QDialogButtonBox.Ok|QDialogButtonBox.Cancel);buttons.accepted.connect(dlg.accept);buttons.rejected.connect(dlg.reject);layout.addWidget(buttons);return bool(dlg.exec())
 def choose_package(self):return QFileDialog.getOpenFileName(self,'Choose a project handoff','','Project handoff (*.cpcpack)')[0]
 def export_project_package(self):
  from .ui import Form
  from .project_package import export_project,record_handoff
  def action():
   pid=self.selected_project_id();form=Form(self,'Prepare selected-project handoff',['prepared_by','recipient','notes'],{});include=QCheckBox('Include financial sections (budget, bids, contracts, receipts, payments and forecasts)');form.layout().insertWidget(0,include)
   if not form.exec():return
   with tempfile.TemporaryDirectory() as folder:
    temporary=Path(folder)/'project.cpcpack';manifest=export_project(self.store,pid,temporary,include.isChecked(),**form.values(),record_export=False)
    if not self.package_dialog(manifest,'The preview lists record counts and every attachment. Costs in free text, permit values or attached files are not redacted automatically.'):return
    destination,_=QFileDialog.getSaveFileName(self,'Save project handoff',manifest['project_name']+'.cpcpack','Project handoff (*.cpcpack)')
    if not destination:return
    path=Path(destination)
    if path.suffix.lower()!='.cpcpack':path=Path(str(path)+'.cpcpack')
    scratch=path.with_name(path.name+'.partial-'+uuid.uuid4().hex)
    try:shutil.copy2(temporary,scratch);os.replace(scratch,path)
    finally:
     if scratch.exists():scratch.unlink()
    record_handoff(self.store,manifest);self.statusBar().showMessage('Project handoff saved. Share this .cpcpack file; never share a live SQLite database.',10000)
  self.guard(action)
 def inspect_project_package(self):
  from .project_package import inspect_package
  self.guard(lambda:self.package_dialog(inspect_package(path)) if (path:=self.choose_package()) else None)
 def open_project_package(self):
  from .project_package import inspect_package,open_package
  def action():
   path=self.choose_package()
   if not path:return
   if not self.package_dialog(inspect_package(path),'Open a separate editable working copy. The current workspace will not be replaced.'):return
   destination=Path(QStandardPaths.writableLocation(QStandardPaths.AppLocalDataLocation))/'Handoffs'/uuid.uuid4().hex
   open_package(path,destination);self.launch_working_copy(destination);self.reload_working_copies()
  self.guard(action)
 def launch_working_copy(self,destination):
  env=dict(os.environ);env['CPC_DATA_DIR']=str(destination)
  command=[sys.executable] if getattr(sys,'frozen',False) else [sys.executable,str(Path(__file__).resolve().parents[1]/'main.py')]
  subprocess.Popen(command,env=env)
 def reload_working_copies(self):
  if not hasattr(self,'handoff_copies'):return
  self._working_copies=[];rows=[];base=Path(QStandardPaths.writableLocation(QStandardPaths.AppLocalDataLocation))/'Handoffs'
  for file in sorted(base.glob('*/handoff-origin.json'),key=lambda p:p.stat().st_mtime,reverse=True):
   try:
    metadata=json.loads(file.read_text())
    if not (file.parent/'coordinator.sqlite3').is_file():continue
    self._working_copies.append(file.parent);rows.append(dict(project=metadata['project_name'],prepared_by=metadata['prepared_by'],package_created=metadata['created'],working_copy=file.parent.name))
   except (OSError,ValueError,KeyError):continue
  self.render_recovery_table(self.handoff_copies,rows)
 def reopen_working_copy(self):
  def action():
   index=self.handoff_copies.currentRow()
   if index<0:raise ValueError('Select a working copy')
   self.launch_working_copy(self._working_copies[index])
  self.guard(action)
 def compare_project_package(self):
  from .project_package import compare_package
  def action():
   path=self.choose_package()
   if not path:return
   rows=compare_package(self.store,path,self.selected_project_id());dlg=QDialog(self);dlg.setWindowTitle('Handoff differences — review only, no merge');dlg.resize(1100,650);layout=QVBoxLayout(dlg);layout.addWidget(QLabel(f'{len(rows)} difference(s). Current office records were not changed. Omitted financial sections are not treated as deletions.'));table=DataTable();self.render_recovery_table(table,rows);layout.addWidget(table);bar=QHBoxLayout();layout.addLayout(bar)
   for kind in ('csv','docx'):self.button(bar,'Export '+kind.upper(),lambda _,k=kind:self.export_rows_dialog('Handoff differences',rows,k))
   self.button(bar,'Close',dlg.accept);dlg.exec()
  self.guard(action)
