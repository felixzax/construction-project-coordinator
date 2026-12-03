import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from contextlib import closing
from pathlib import Path
import hashlib,json,shutil,sqlite3,uuid,zipfile
from decimal import Decimal
import pytest
from cpc.store import Store
from cpc.business import BUSINESS_FIELDS
from cpc.project_package import export_project,open_package,inspect_package,compare_package

@pytest.fixture
def store(tmp_path):
 s=Store(tmp_path/'office'/'coordinator.sqlite3');yield s;s.db.close()
@pytest.fixture
def pid(store):return store.save('projects',dict(name='Fictional Haluvo project'))
def invoice(store,pid,**values):
 data=dict(project_id=pid,title='Fictional invoice',status='Approved',gross_amount='1000',retainage_amount='100');data.update(values);return store.save('payment_applications',data)

def test_payment_retainage_partial_release_and_no_double_count(store,pid):
 budget=store.save('budgets',dict(project_id=pid,title='Allocation',base_amount='2000'))
 receipt=store.save('receipts',dict(project_id=pid,title='Actual',supplier_name='Example supplier',actual_amount='1000',budget_id=budget,currency='USD'))
 before=store.budget_totals(budget);iid=invoice(store,pid,receipt_id=receipt)
 store.save('payment_entries',dict(project_id=pid,title='Partial payment',application_id=iid,amount='400',paid_date='2026-12-03'))
 assert store.payment_rows()[0]['balance']=='500.00' and store.cash_summary(pid)[0]['retained']=='100.00'
 with pytest.raises(ValueError,match='exceeds'):store.save('payment_entries',dict(project_id=pid,title='Overpay',application_id=iid,amount='501',paid_date='2026-12-03'))
 with pytest.raises(ValueError):store.save('payment_applications',{'gross_amount':'200'},iid)
 with pytest.raises(ValueError):store.save('payment_applications',{'direction':'Receivable'},iid)
 store.save('payment_applications',{'released_retainage':'100'},iid)
 store.save('payment_entries',dict(project_id=pid,title='Final payment',application_id=iid,amount='600',paid_date='2026-12-03'))
 assert store.payment_rows()[0]['payment_state']=='Paid' and store.cash_summary(pid)[0]['outstanding']=='0.00'
 assert store.budget_totals(budget)==before
 assert any('400.00' in r['description'] for r in store.rows('SELECT * FROM activity'))

def test_cash_currency_direction_parent_validation_and_forecast(store,pid):
 invoice(store,pid,currency='USD',direction='Payable');invoice(store,pid,currency='USD',direction='Receivable');invoice(store,pid,currency='EUR',direction='Payable')
 assert {(r['currency'],r['direction']) for r in store.cash_summary(pid)}=={('USD','Payable'),('USD','Receivable'),('EUR','Payable')}
 budget=store.save('budgets',dict(project_id=pid,title='Budget',base_amount='2000'))
 contract=store.save('contracts',dict(project_id=pid,title='Work',contractor_name='Example',budget_id=budget,original_amount='1000',status='Active'))
 store.save('receipts',dict(project_id=pid,title='Progress',supplier_name='Example',actual_amount='200',budget_id=budget,contract_id=contract))
 assert store.cost_control_rows(pid)[0]['forecast_completion']=='Not estimated'
 with pytest.raises(ValueError):store.save('budget_forecasts',dict(project_id=pid,title='Unknown is not zero',budget_id=budget,remaining_uncommitted=''))
 store.save('budget_forecasts',dict(project_id=pid,title='Forecast',budget_id=budget,remaining_uncommitted='300',cost_code='CUSTOM-100'))
 row=store.cost_control_rows(pid)[0];assert row['forecast_completion']=='1300.00' and row['forecast_variance']=='700.00'
 other=store.save('projects',{'name':'Other'})
 with pytest.raises(ValueError):store.save('budget_forecasts',dict(project_id=other,title='Wrong',budget_id=budget))
 with pytest.raises(ValueError):store.save('budgets',{'currency':'EUR'},budget)

def test_contact_reference_snapshot_survives_directory_removal(store,pid):
 contact=store.save('contacts',dict(name='Fictional contractor',company='Example Trade',email='trade@example.com'))
 aid=store.save('contractor_assignments',dict(project_id=pid,title='Trade assignment',contact_id=contact))
 store.delete_records([('contacts',contact)])
 row=store.rows('SELECT * FROM contractor_assignments WHERE id=?',(aid,))[0]
 assert row['contact_id'] is None and row['contractor_name']=='Example Trade' and row['email']=='trade@example.com'

@pytest.mark.parametrize('value',['-1','NaN','Infinity','abc'])
def test_invalid_money_is_rejected(store,pid,value):
 with pytest.raises(ValueError):invoice(store,pid,gross_amount=value)

def test_project_package_isolates_office_and_omits_financials_by_default(store,pid,tmp_path):
 other=store.save('projects',{'name':'Private unrelated office project'});private=store.save('contacts',{'name':'Unrelated private contact'})
 store.associate(other,private);budget=store.save('budgets',dict(project_id=pid,title='Confidential budget',base_amount='10000'))
 iid=invoice(store,pid);store.save('budget_forecasts',dict(project_id=pid,title='Forecast',budget_id=budget,remaining_uncommitted='50'))
 eid=store.save('email_evidence',dict(project_id=pid,title='Email decision',sender='reviewer@example.com',instructions='Verify the redline before proceeding'))
 source=tmp_path/'ordinary-signed-permit.pdf';source.write_bytes(b'%PDF-1.4 ordinary signed permit fixture')
 store.import_finance_files('email_evidence',eid,[source]);store.set_hidden_sections(pid,['Meetings']);store.set_section_order(pid,'sidebar',['Tasks','Email Evidence','Projects'])
 original=store.all('projects');path=tmp_path/'review.cpcpack';m=export_project(store,pid,path,record_export=False)
 assert m['record_counts']['projects']==1 and not m['financial_sections_included']
 assert any(item['filename']=='ordinary-signed-permit.pdf' for item in m['attachment_index'])
 assert m['record_counts']['budgets']==0 and m['record_counts']['payment_applications']==0
 assert store.all('projects')==original and store.rows('SELECT id FROM payment_applications WHERE id=?',(iid,))
 open_package(path,tmp_path/'laptop');copy=Store(tmp_path/'laptop'/'coordinator.sqlite3')
 try:
  assert copy.all('projects')[0]['name']=='Fictional Haluvo project' and copy.all('budgets')==[]
  assert not copy.rows('SELECT id FROM contacts WHERE name=?',('Unrelated private contact',))
  assert copy.hidden_sections(pid)=={'Meetings'} and copy.section_order(pid,'sidebar')[:3]==['Tasks','Email Evidence','Projects']
  file=copy.finance_files('email_evidence',eid)[0];assert copy.checked_finance_file(file['id'])[1].read_bytes()==source.read_bytes()
  assert str(copy.checked_finance_file(file['id'])[1]).startswith(str(tmp_path/'laptop'))
 finally:copy.db.close()

def test_return_package_comparison_and_conflicts_never_merge(store,pid,tmp_path):
 task=store.save('tasks',dict(project_id=pid,title='Office task',status='Not Started'))
 path=tmp_path/'out.cpcpack';m=export_project(store,pid,path,include_financial=True);open_package(path,tmp_path/'contractor')
 copy=Store(tmp_path/'contractor'/'coordinator.sqlite3')
 try:
  copy.save('tasks',{'status':'In Progress'},task);returned=tmp_path/'returned.cpcpack';r=export_project(copy,pid,returned,include_financial=True)
  assert r['parent_id']==m['package_id'] and r['root_id']==m['root_id']
 finally:copy.db.close()
 before=store.all('tasks');diff=compare_package(store,returned,pid)
 assert any(r['field']=='status' and r['incoming']=='In Progress' for r in diff)
 assert store.all('tasks')==before
 store.save('tasks',{'status':'Waiting on Someone'},task)
 conflict=compare_package(store,returned,pid)
 assert any('both sides changed' in r['review'] and 'not confirmed' not in r['review'] for r in conflict)
 unrelated=store.save('projects',{'name':'Different project'})
 with pytest.raises(ValueError,match='Different project'):compare_package(store,returned,unrelated)

def test_full_financial_handoff_preserves_ledger_and_evidence(store,pid,tmp_path):
 eid=store.save('email_evidence',dict(project_id=pid,title='Approval email',instructions='Approved fictional progress application'))
 iid=invoice(store,pid,evidence_id=eid)
 store.save('payment_entries',dict(project_id=pid,title='Partial',application_id=iid,amount='300',paid_date='2026-12-03'))
 out=tmp_path/'internal.cpcpack';m=export_project(store,pid,out,include_financial=True);open_package(out,tmp_path/'remote')
 remote=Store(tmp_path/'remote'/'coordinator.sqlite3')
 try:
  assert remote.payment_rows()[0]['balance']=='600.00'
  assert remote.all('payment_applications')[0]['evidence_id']==eid and m['financial_sections_included']
 finally:remote.db.close()

def test_financial_omission_clears_generated_charge_references(store,pid,tmp_path):
 from cpc.city_permits import CITY,metadata
 rid=store.configure_city_permit(dict(project_id=pid,title='Fictional permit',jurisdiction_key=CITY,occupancy_type='Commercial',work_type='New Construction',permit_family='Building'))
 fee=store.save('reg_manual_charges',dict(project_id=pid,register_id=rid,title='Fictional manual fee',amount='100'))
 detail=store.city_details(rid);config=metadata(detail);config['generated_charges']={'example-fee':fee};store.save('reg_permit_details',{'details_json':json.dumps(config)},detail['id'])
 out=tmp_path/'technical.cpcpack';export_project(store,pid,out);open_package(out,tmp_path/'technical-copy');copy=Store(tmp_path/'technical-copy'/'coordinator.sqlite3')
 try:assert copy.all('reg_manual_charges')==[] and not metadata(copy.city_details(rid)).get('generated_charges')
 finally:copy.db.close()
 assert metadata(store.city_details(rid))['generated_charges']=={'example-fee':fee}

def test_external_attachment_paths_rejected_before_any_file_lookup(store,pid,tmp_path,monkeypatch):
 eid=store.save('email_evidence',dict(project_id=pid,title='Evidence'));source=tmp_path/'proof.txt';source.write_text('Ordinary instructions mentioning password without a value')
 store.import_finance_files('email_evidence',eid,[source]);good=tmp_path/'good.cpcpack';bad=tmp_path/'bad.cpcpack';export_project(store,pid,good)
 def tamper(files):
  dbfile=tmp_path/'modified.sqlite3';dbfile.write_bytes(files['database.sqlite3'])
  with closing(sqlite3.connect(dbfile)) as db:db.execute('UPDATE finance_files SET file_path=?',(r'\\malicious.example\share\proof.txt',));db.commit()
  files['database.sqlite3']=dbfile.read_bytes();m=json.loads(files['manifest.json']);m['files']['database.sqlite3']={'sha256':hashlib.sha256(files['database.sqlite3']).hexdigest(),'bytes':len(files['database.sqlite3'])};files['manifest.json']=json.dumps(m).encode()
 rewrite_package(good,bad,tamper);original=Path.is_file
 def guarded(path):
  assert 'malicious.example' not in str(path),'Untrusted path was accessed before validation'
  return original(path)
 monkeypatch.setattr(Path,'is_file',guarded)
 with pytest.raises(ValueError,match='external attachment'):open_package(bad,tmp_path/'blocked')

def rewrite_package(source,destination,mutate):
 with zipfile.ZipFile(source) as archive:files={n:archive.read(n) for n in archive.namelist()}
 mutate(files)
 with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED) as archive:
  for name,data in files.items():archive.writestr(name,data)

def test_package_tamper_paths_triggers_and_external_files_rejected(store,pid,tmp_path):
 path=tmp_path/'good.cpcpack';export_project(store,pid,path)
 bad=tmp_path/'bad.cpcpack'
 rewrite_package(path,bad,lambda files:files.__setitem__('database.sqlite3',b'changed'))
 with pytest.raises(ValueError,match='mismatch'):inspect_package(bad)
 rewrite_package(path,bad,lambda files:files.__setitem__('../escape.txt',b'bad'))
 with pytest.raises(ValueError,match='Unsafe'):open_package(bad,tmp_path/'bad-copy')
 assert not (tmp_path/'escape.txt').exists()
 def trigger(files):
  dbfile=tmp_path/'payload.sqlite3';dbfile.write_bytes(files['database.sqlite3'])
  with closing(sqlite3.connect(dbfile)) as db:
   db.execute('CREATE TRIGGER bad AFTER INSERT ON projects BEGIN DELETE FROM projects; END;');db.commit()
  files['database.sqlite3']=dbfile.read_bytes();m=json.loads(files['manifest.json']);m['files']['database.sqlite3']={'sha256':hashlib.sha256(files['database.sqlite3']).hexdigest(),'bytes':len(files['database.sqlite3'])};files['manifest.json']=json.dumps(m).encode()
 rewrite_package(path,bad,trigger)
 with pytest.raises(ValueError,match='Executable'):open_package(bad,tmp_path/'bad-trigger')
 assert store.all('projects')[0]['name']=='Fictional Haluvo project'

@pytest.mark.parametrize('kind',['empty','populated'])
def test_v12_migration_copy_safety_and_raw_rollback(tmp_path,kind):
 source=tmp_path/'v12.sqlite3'
 with sqlite3.connect(source) as db:db.executescript((Path(__file__).parent/'fixtures'/f'v12_{kind}.sql').read_text())
 def snapshot(path):
  with sqlite3.connect(path) as db:return {r[0]:[tuple(v) for v in db.execute('SELECT * FROM "'+r[0]+'" ORDER BY rowid')] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()}
 before=snapshot(source);source_hash=hashlib.sha256(source.read_bytes()).hexdigest();working=tmp_path/'copy.sqlite3';shutil.copy2(source,working);s=Store(working)
 try:
  for table,rows in before.items():
   actual=s.rows('SELECT * FROM "'+table+'" ORDER BY rowid')
   assert [tuple(v for k,v in row.items() if k!='portable_id') for row in actual]==rows
  assert s.db.execute('PRAGMA user_version').fetchone()[0]==13
  assert all(s.all(table)==[] for table in BUSINESS_FIELDS)
  for project in s.all('projects'):uuid.UUID(project['portable_id'])
 finally:s.db.close()
 safety=Path(str(working)+'.before-v1.15.0.sqlite3');assert safety.is_file() and snapshot(safety)==before
 original_safety_hash=hashlib.sha256(safety.read_bytes()).hexdigest();reopened=Store(working);reopened.db.close();assert hashlib.sha256(safety.read_bytes()).hexdigest()==original_safety_hash
 rollback=tmp_path/'rollback.sqlite3';shutil.copy2(safety,rollback)
 with sqlite3.connect(rollback) as db:assert db.execute('PRAGMA user_version').fetchone()[0]==12 and db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
 assert snapshot(rollback)==before and hashlib.sha256(source.read_bytes()).hexdigest()==source_hash
