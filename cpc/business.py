"""Local cost controls, contractor references and correspondence evidence."""
import uuid
from datetime import date
from decimal import Decimal
from .finance import CURRENCIES
from .development import number,money,validate_date

BUSINESS_FIELDS={
 'contractor_assignments':['project_id','title','contact_id','contractor_name','email','contractor_project_number','scope','status','notes'],
 'email_evidence':['project_id','title','contact_id','sender','recipients','email_date','subject','instructions','captured_by','captured_on','notes'],
 'payment_applications':['project_id','title','direction','contact_id','contract_id','receipt_id','evidence_id','reference','currency','gross_amount','retainage_amount','released_retainage','status','submitted','deadline','notes'],
 'payment_entries':['project_id','title','application_id','amount','paid_date','reference','notes'],
 'budget_forecasts':['project_id','title','budget_id','cost_code','remaining_uncommitted','notes'],
}
BUSINESS_SCHEMA='''
CREATE TABLE contractor_assignments(id INTEGER PRIMARY KEY,project_id INTEGER NOT NULL REFERENCES projects(id),title TEXT NOT NULL,contact_id INTEGER REFERENCES contacts(id),contractor_name TEXT DEFAULT '',email TEXT DEFAULT '',contractor_project_number TEXT DEFAULT '',scope TEXT DEFAULT '',status TEXT DEFAULT 'Active',notes TEXT DEFAULT '');
CREATE TABLE email_evidence(id INTEGER PRIMARY KEY,project_id INTEGER NOT NULL REFERENCES projects(id),title TEXT NOT NULL,contact_id INTEGER REFERENCES contacts(id),sender TEXT DEFAULT '',recipients TEXT DEFAULT '',email_date TEXT DEFAULT '',subject TEXT DEFAULT '',instructions TEXT DEFAULT '',captured_by TEXT DEFAULT '',captured_on TEXT DEFAULT '',notes TEXT DEFAULT '');
CREATE TABLE payment_applications(id INTEGER PRIMARY KEY,project_id INTEGER NOT NULL REFERENCES projects(id),title TEXT NOT NULL,direction TEXT DEFAULT 'Payable',contact_id INTEGER REFERENCES contacts(id),contract_id INTEGER REFERENCES contracts(id),receipt_id INTEGER REFERENCES receipts(id),evidence_id INTEGER REFERENCES email_evidence(id),reference TEXT DEFAULT '',currency TEXT DEFAULT 'USD',gross_amount TEXT DEFAULT '0.00',retainage_amount TEXT DEFAULT '0.00',released_retainage TEXT DEFAULT '0.00',status TEXT DEFAULT 'Draft',submitted TEXT DEFAULT '',deadline TEXT DEFAULT '',notes TEXT DEFAULT '');
CREATE TABLE payment_entries(id INTEGER PRIMARY KEY,project_id INTEGER NOT NULL REFERENCES projects(id),title TEXT NOT NULL,application_id INTEGER NOT NULL REFERENCES payment_applications(id),amount TEXT NOT NULL,paid_date TEXT NOT NULL,reference TEXT DEFAULT '',notes TEXT DEFAULT '');
CREATE TABLE budget_forecasts(id INTEGER PRIMARY KEY,project_id INTEGER NOT NULL REFERENCES projects(id),title TEXT NOT NULL,budget_id INTEGER NOT NULL UNIQUE REFERENCES budgets(id),cost_code TEXT DEFAULT '',remaining_uncommitted TEXT DEFAULT '0.00',notes TEXT DEFAULT '');
CREATE INDEX payment_project ON payment_applications(project_id);
CREATE INDEX evidence_project ON email_evidence(project_id);
'''

class BusinessStore:
 def migrate_business(self):
  if self.db.execute('PRAGMA user_version').fetchone()[0]>=13:return
  self.db.executescript('BEGIN IMMEDIATE;'+BUSINESS_SCHEMA+"ALTER TABLE projects ADD COLUMN portable_id TEXT NOT NULL DEFAULT '';")
  try:
   for row in self.rows('SELECT id FROM projects'):self.db.execute('UPDATE projects SET portable_id=? WHERE id=?',(str(uuid.uuid4()),row['id']))
   self.db.execute('CREATE UNIQUE INDEX project_portable_id ON projects(portable_id)');self.db.execute('PRAGMA user_version=13');self.db.commit()
  except Exception:
   self.db.rollback();raise
 def validate_business(self,table,data,row_id):
  if table=='projects':
   if not data.get('portable_id'):data['portable_id']=str(uuid.uuid4())
   try:uuid.UUID(data['portable_id'])
   except (ValueError,TypeError):raise ValueError('Invalid internal project identity') from None
   if row_id and self.rows('SELECT portable_id FROM projects WHERE id=?',(row_id,))[0]['portable_id']!=data['portable_id']:raise ValueError('Internal project identity is fixed')
  if row_id and table in ('contracts','receipts','budgets'):
   old=self.rows(f'SELECT * FROM {table} WHERE id=?',(row_id,))[0]
   linked=self.rows('SELECT id FROM budget_forecasts WHERE budget_id=?',(row_id,)) if table=='budgets' else self.rows('SELECT id FROM payment_applications WHERE '+('contract_id' if table=='contracts' else 'receipt_id')+'=?',(row_id,))
   if linked and any(data.get(k,old[k])!=old[k] for k in ('project_id','currency')):raise ValueError('Unlink payment/forecast records before changing project or currency')
  if table not in BUSINESS_FIELDS:return
  pid=data.get('project_id')
  if not self.rows('SELECT id FROM projects WHERE id=?',(pid,)):raise ValueError('Select a project')
  if row_id and self.rows(f'SELECT project_id FROM {table} WHERE id=?',(row_id,))[0]['project_id']!=pid:raise ValueError('Create a new record to move projects')
  for fk,parent in [('contact_id','contacts'),('contract_id','contracts'),('receipt_id','receipts'),('evidence_id','email_evidence'),('budget_id','budgets'),('application_id','payment_applications')]:
   if data.get(fk):
    rows=self.rows(f'SELECT * FROM {parent} WHERE id=?',(data[fk],))
    if not rows or (parent!='contacts' and rows[0]['project_id']!=pid):raise ValueError('Linked record must exist in this project')
  if table=='contractor_assignments':
   if data.get('contact_id'):
    contact=self.rows('SELECT * FROM contacts WHERE id=?',(data['contact_id'],))[0]
    if not data.get('contractor_name'):data['contractor_name']=contact['company'] or contact['name']
    if not data.get('email'):data['email']=contact['email']
   if data.get('status','Active') not in ('Active','Invited','On Hold','Completed'):raise ValueError('Choose an assignment status')
   if not any(str(data.get(k,'') or '').strip() for k in ('contact_id','contractor_name','email','contractor_project_number')):raise ValueError('Enter a contractor, contact, email or optional project number')
  if table=='email_evidence':
   for key in ('email_date','captured_on'):
    if data.get(key):validate_date(data[key])
  if table=='payment_applications':
   if data.get('direction','Payable') not in ('Payable','Receivable'):raise ValueError('Choose Payable or Receivable')
   if data.get('status','Draft') not in ('Draft','Submitted','Approved','Disputed','Voided'):raise ValueError('Choose an application status')
   if data.get('currency','USD') not in CURRENCIES:raise ValueError('Choose currency')
   for k in ('gross_amount','retainage_amount','released_retainage'):data[k]=str(money(number(data.get(k,0),k)))
   gross,held,released=(Decimal(data[k]) for k in ('gross_amount','retainage_amount','released_retainage'))
   if data.get('status')=='Approved' and gross<=0:raise ValueError('An approved application must have a positive gross amount')
   if held>gross or released>held:raise ValueError('Retainage must fit gross amount; release must fit retained amount')
   for fk,parent in [('contract_id','contracts'),('receipt_id','receipts')]:
    if data.get(fk) and self.rows(f'SELECT currency FROM {parent} WHERE id=?',(data[fk],))[0]['currency']!=data.get('currency','USD'):raise ValueError('Currency must match the linked record')
   paid=sum((Decimal(r['amount']) for r in self.rows('SELECT amount FROM payment_entries WHERE application_id=?',(row_id or -1,))),Decimal(0))
   if paid and row_id:
    old=self.rows('SELECT direction,currency FROM payment_applications WHERE id=?',(row_id,))[0]
    if any(data[k]!=old[k] for k in ('direction','currency')):raise ValueError('Correct/remove recorded payments before changing direction or currency')
   if paid>gross-held+released or (paid and data.get('status')!='Approved'):raise ValueError('Existing payments must fit approved net amount; correct/remove payment entries first')
   if data.get('submitted'):validate_date(data['submitted'])
  if table=='payment_entries':
   rows=self.rows('SELECT * FROM payment_applications WHERE id=?',(data.get('application_id'),))
   if not rows or rows[0]['status']!='Approved':raise ValueError('Approve the payment application first')
   if row_id and self.rows('SELECT application_id FROM payment_entries WHERE id=?',(row_id,))[0]['application_id']!=data['application_id']:raise ValueError('Payment parent is fixed')
   data['amount']=str(money(number(data.get('amount',0),'Payment amount')))
   if Decimal(data['amount'])<=0:raise ValueError('Payment amount must be positive')
   validate_date(data.get('paid_date',''))
   prior=sum((Decimal(r['amount']) for r in self.rows('SELECT amount FROM payment_entries WHERE application_id=? AND id!=?',(data['application_id'],row_id or -1))),Decimal(0))
   parent=rows[0];net=Decimal(parent['gross_amount'])-Decimal(parent['retainage_amount'])+Decimal(parent['released_retainage'])
   if prior+Decimal(data['amount'])>net:raise ValueError('Payment exceeds approved net amount')
  if table=='budget_forecasts':
   if not data.get('budget_id'):raise ValueError('Choose a budget')
   if self.rows('SELECT id FROM budget_forecasts WHERE budget_id=? AND id!=?',(data['budget_id'],row_id or -1)):raise ValueError('Edit the existing forecast for this budget')
   if data.get('remaining_uncommitted') in ('',None):raise ValueError('Enter an additional uncommitted estimate, or an explicit zero')
   data['remaining_uncommitted']=str(money(number(data.get('remaining_uncommitted',0),'Additional uncommitted cost')))
 def business_after_save(self,table,data,row_id,previous):
  if table not in ('payment_applications','payment_entries','budget_forecasts'):return
  fields=('gross_amount','retainage_amount','released_retainage','amount','status','direction','currency','deadline','paid_date','cost_code','remaining_uncommitted')
  changes=[k.replace('_',' ')+': '+str((previous or {}).get(k,'New'))+' → '+str(data[k]) for k in fields if k in data and (previous or {}).get(k)!=data[k]]
  if changes:self.log(data['project_id'],table.replace('_',' ').title()+f' #{row_id}: '+'; '.join(changes))
 def payment_rows(self):
  rows=self.all('payment_applications')
  for r in rows:
   paid=sum((Decimal(p['amount']) for p in self.rows('SELECT amount FROM payment_entries WHERE application_id=?',(r['id'],))),Decimal(0))
   net=Decimal(r['gross_amount'])-Decimal(r['retainage_amount'])+Decimal(r['released_retainage']);balance=net-paid
   r.update(net_due=str(money(net)),paid=str(money(paid)),balance=str(money(balance)),retained_balance=str(money(Decimal(r['retainage_amount'])-Decimal(r['released_retainage']))),payment_state='Paid' if balance==0 and r['status']=='Approved' else 'Overdue' if r['status']=='Approved' and r['deadline'] and r['deadline']<date.today().isoformat() else 'Part paid' if paid else 'Unpaid')
  return rows
 def cash_summary(self,pid):
  totals={}
  for r in self.payment_rows():
   if r['project_id']!=pid or r['status']!='Approved':continue
   key=(r['currency'],r['direction']);t=totals.setdefault(key,dict(currency=key[0],direction=key[1],approved_net=Decimal(0),paid=Decimal(0),outstanding=Decimal(0),retained=Decimal(0)))
   for key,field in [('approved_net','net_due'),('paid','paid'),('outstanding','balance'),('retained','retained_balance')]:t[key]+=Decimal(r[field])
  return [{k:str(money(v)) if isinstance(v,Decimal) else v for k,v in t.items()} for t in totals.values()]
 def cost_control_rows(self,pid=None):
  rows=[]
  for b in self.all('budgets'):
   if pid and b['project_id']!=pid:continue
   forecast=self.rows('SELECT * FROM budget_forecasts WHERE budget_id=?',(b['id'],));f=forecast[0] if forecast else None;t=self.budget_totals(b['id'])
   completion=t['projected_total']+Decimal(f['remaining_uncommitted']) if f else None
   rows.append(dict(project_id=b['project_id'],budget=b['title'],currency=b['currency'],cost_code=f['cost_code'] if f else '',allocated=str(t['total_budget']),actual_receipts=str(t['actual_amount']),remaining_commitments=str(t['remaining_commitments']),additional_uncommitted=f['remaining_uncommitted'] if f else 'Not estimated',forecast_completion=str(money(completion)) if completion is not None else 'Not estimated',forecast_variance=str(money(t['total_budget']-completion)) if completion is not None else 'Not estimated'))
  return rows
 def business_report(self,pid):
  import html
  groups=[('Contractor assignments',[r for r in self.all('contractor_assignments') if r['project_id']==pid]),('Email evidence',[r for r in self.all('email_evidence') if r['project_id']==pid]),('Payment applications',[r for r in self.payment_rows() if r['project_id']==pid]),('Cash flow — currencies kept separate',self.cash_summary(pid)),('Cost forecast — additional uncommitted costs only',self.cost_control_rows(pid))]
  out=''
  for title,rows in groups:
   if not rows:continue
   out+='<h2>'+html.escape(title)+'</h2>'
   for row in rows:out+='<p>'+' | '.join(html.escape(k.replace('_',' '))+': '+html.escape(str(v)) for k,v in row.items() if k!='id' and not k.endswith('_id') and v not in ('',None))+'</p>'
  return out
