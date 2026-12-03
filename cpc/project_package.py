"""Bounded, selected-project snapshots. No shared live SQLite, merge or code loading."""
from contextlib import closing
from datetime import datetime,timezone
import hashlib,json,os,re,sqlite3,stat,tempfile,uuid,zipfile
from pathlib import Path,PurePosixPath
from .privacy import check_values,check_attachment
from .finance import digest,SUPPORTED_EXTENSIONS
from .business import BUSINESS_FIELDS

FORMAT='Haluvo.CPC.ProjectPackage'
MAX_BYTES=2*1024**3
MAX_MANIFEST_BYTES=16*1024**2
FINANCIAL={'budgets','contracts','contract_changes','receipts','approvals','approval_history','bid_packages','bids','bid_items','work_orders','payment_applications','payment_entries','budget_forecasts','reg_manual_charges'}
def reject_nonfinite(_):raise ValueError('Nonfinite package JSON')

def state_file(store):return store.path.parent/'handoff-state.json'
def state(store):
 try:return json.loads(state_file(store).read_text())
 except (ValueError,OSError):return {}
def write_state(store,value):
 path=state_file(store);temporary=path.with_suffix('.partial');temporary.write_text(json.dumps(value,indent=2)+'\n');os.replace(temporary,path)
def record_handoff(store,manifest):
 uuid.UUID(manifest['package_id'])
 history=state(store);history[str(manifest['project_id'])]=dict(root=manifest['root_id'],last_package=manifest['package_id']);write_state(store,history)
 folder=store.path.parent/'handoff-manifests';folder.mkdir(exist_ok=True);(folder/(manifest['package_id']+'.json')).write_text(json.dumps(manifest,indent=2)+'\n')
 with store.db:store.log(manifest['project_id'],'Project handoff exported: '+manifest['package_id'])
def fingerprint(row):
 values={k:v for k,v in row.items() if k!='updated'}
 for key,value in list(values.items()):
  if key.endswith('_path') and value:
   values[key]=PurePosixPath(value).name.split('.')[0] if value.startswith('files/') else digest(Path(value)) if Path(value).is_file() else 'Missing file'
 return hashlib.sha256(json.dumps(values,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def table_names(db):return {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
def path_columns(db,table):return [r[1] for r in db.execute(f'PRAGMA table_info("{table}")') if r[1].endswith('_path')]

def export_project(store,pid,destination,include_financial=False,prepared_by='',recipient='',notes='',record_export=True):
 from .store import Store,FIELDS
 project=store.rows('SELECT * FROM projects WHERE id=?',(pid,))
 if not project:raise ValueError('Choose a project')
 destination=Path(destination)
 if destination.suffix.lower()!='.cpcpack':raise ValueError('Use the .cpcpack project package extension')
 if destination.resolve()==store.path.resolve():raise ValueError('Choose a package file, not the live database')
 check_values(dict(prepared_by=prepared_by,recipient=recipient,notes=notes))
 with tempfile.TemporaryDirectory() as folder:
  folder=Path(folder);snapshot=folder/'snapshot.sqlite3';store.backup(snapshot);source=Store(snapshot)
  try:
   # Start with exactly this project's dependent records, then retain only referenced parents.
   plan=source._delete_plan([('projects',pid)])
   for row in source.rows('SELECT contact_id FROM project_contacts WHERE project_id=?',(pid,)):plan.setdefault('contacts',set()).add(row['contact_id'])
   for row in source.rows('SELECT details_json FROM reg_permit_details WHERE register_id IN (SELECT id FROM registers WHERE project_id=?)',(pid,)):
    details=json.loads(row['details_json']);ids=[r.get('contact_id') for r in details.get('agency_contacts',[])]+[details.get('seal_contact_id')]
    plan.setdefault('contacts',set()).update(i for i in ids if type(i)is int)
   excluded=set() if include_financial else FINANCIAL|{'activity'}
   for table in excluded:plan.pop(table,None)
   # Remove Files whose owners were omitted before following foreign-key parents.
   for fid in list(plan.get('finance_files',())):
    row=source.rows('SELECT * FROM finance_files WHERE id=?',(fid,))[0];owner,rid=source.attachment_owner(row)
    if owner in excluded or rid not in plan.get(owner,set()):plan['finance_files'].remove(fid)
   changed=True
   while changed:
    changed=False
    for table,ids in list(plan.items()):
     fks=list(source.db.execute(f'PRAGMA foreign_key_list("{table}")'))
     for rid in list(ids):
      rows=source.rows(f'SELECT * FROM "{table}" WHERE id=?',(rid,))
      if not rows:continue
      for fk in fks:
       parent,key=fk[2],fk[3];value=rows[0].get(key)
       if value is not None and parent not in excluded and value not in plan.get(parent,set()):plan.setdefault(parent,set()).add(value);changed=True
   if plan.get('projects')!={pid}:raise ValueError('Cross-project links must be corrected before sharing')
   target=Store(folder/'project.sqlite3')
   try:
    target.db.execute('PRAGMA foreign_keys=OFF')
    for table,ids in plan.items():
     for rid in sorted(ids):
      rows=source.rows(f'SELECT * FROM "{table}" WHERE id=?',(rid,))
      if not rows:continue
      row=rows[0];check_values(row)
      if table=='reg_permit_details' and not include_financial:
       metadata=json.loads(row['details_json']);metadata.pop('generated_charges',None);row['details_json']=json.dumps(metadata)
      for fk in source.db.execute(f'PRAGMA foreign_key_list("{table}")'):
       if fk[2] in excluded:row[fk[3]]=None
      target.db.execute(f'INSERT INTO "{table}" ('+','.join('"'+k+'"' for k in row)+') VALUES('+','.join('?' for _ in row)+')',list(row.values()))
    for table in ('project_contacts','project_sections','project_section_order'):
     for row in source.rows(f'SELECT * FROM {table} WHERE project_id=?',(pid,)):
      target.db.execute(f'INSERT INTO {table} ('+','.join(row)+') VALUES('+','.join('?' for _ in row)+')',list(row.values()))
    target.db.commit();target.db.execute('PRAGMA foreign_keys=ON')
    if target.db.execute('PRAGMA foreign_key_check').fetchone():raise ValueError('Project links are inconsistent')
    files={};attachment_index=[]
    for table in table_names(target.db):
     for column in path_columns(target.db,table):
      for row in target.rows(f'SELECT id,"{column}" AS path FROM "{table}" WHERE "{column}"!=\'\' AND "{column}" IS NOT NULL'):
       path=Path(row['path']);check_attachment(path)
       if path.suffix.lower() not in SUPPORTED_EXTENSIONS:raise ValueError('Only supported document/image/CAD attachments can be shared')
       if not path.is_file():raise ValueError('A project attachment is missing; restore it before sharing')
       checksum=digest(path);name='files/'+checksum+path.suffix.lower()
       if table=='finance_files':
        saved=target.rows('SELECT sha256 FROM finance_files WHERE id=?',(row['id'],))[0]
        if saved['sha256']!=checksum:raise ValueError('A retained attachment changed outside the app')
       files[name]=path;target.db.execute(f'UPDATE "{table}" SET "{column}"=? WHERE id=?',(name,row['id']))
       record=target.rows(f'SELECT * FROM "{table}" WHERE id=?',(row['id'],))[0];filename=record.get('original_name') or record.get('attachment_name') or path.name;record_name=record.get('title','')
       if table=='finance_files':
        owner,owner_id=target.attachment_owner(record);parent=target.attachment_parent(owner,owner_id);record_name=parent.get('title',parent.get('name',''))
       if table=='versions':
        parent=target.rows('SELECT title FROM documents WHERE id=?',(record['document_id'],))[0];record_name=parent['title']+' — revision '+record['revision'];filename=record_name+path.suffix.lower()
       attachment_index.append(dict(table=table,record_id=row['id'],record_name=record_name,filename=filename,package_path=name))
    target.db.commit();portable=folder/'database.sqlite3';target.backup(portable)
    counts={t:target.db.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0] for t in table_names(target.db)}
    fingerprints={t:{str(r['id']):fingerprint(r) for r in target.rows(f'SELECT * FROM "{t}"')} for t in [*FIELDS,'versions']}
   finally:target.db.close()
  finally:source.db.close()
  history=state(store);origin=history.get(str(pid),{});package_id=str(uuid.uuid4());root=project[0]['portable_id']
  if origin.get('root')!=root:origin={}
  all_files={'database.sqlite3':portable,**files}
  manifest=dict(format=FORMAT,format_version=1,schema=13,package_id=package_id,root_id=root,parent_id=origin.get('last_package',''),project_id=pid,project_name=project[0]['name'],created=datetime.now(timezone.utc).isoformat(),prepared_by=prepared_by,recipient=recipient,notes=notes,financial_sections_included=bool(include_financial),record_counts=counts,files={name:dict(sha256=digest(path),bytes=path.stat().st_size) for name,path in all_files.items()})
  baseline={}
  if (store.path.parent/'handoff-origin.json').is_file():baseline=json.loads((store.path.parent/'handoff-origin.json').read_text())
  baseline_records={t:rows for t,rows in baseline.get('record_fingerprints',{}).items() if t not in excluded}
  manifest.update(record_fingerprints=fingerprints,baseline_package_id=baseline.get('package_id',''),baseline_fingerprints=baseline_records,attachment_index=attachment_index)
  serialized=json.dumps(manifest,indent=2)
  if len(serialized.encode())>MAX_MANIFEST_BYTES:raise ValueError('Package manifest exceeds 16 MiB; split the project handoff')
  if sum(v['bytes'] for v in manifest['files'].values())>MAX_BYTES:raise ValueError('Package exceeds the 2 GiB limit')
  temporary=destination.with_name(destination.name+'.partial-'+uuid.uuid4().hex)
  try:
   with zipfile.ZipFile(temporary,'w',zipfile.ZIP_DEFLATED) as archive:
    archive.writestr('manifest.json',serialized)
    for name,path in all_files.items():archive.write(path,name)
   os.replace(temporary,destination)
  finally:
   if temporary.exists():temporary.unlink()
  if record_export:record_handoff(store,manifest)
  return manifest

def inspect_package(path):
 with zipfile.ZipFile(path) as archive:
  infos=archive.infolist();names=[i.filename for i in infos]
  if len(infos)>10000 or len(set(names))!=len(names) or sum(i.file_size for i in infos)>MAX_BYTES:raise ValueError('Package size/count/duplicate limits exceeded')
  for info in infos:
   p=PurePosixPath(info.filename)
   if str(p)!=info.filename or p.is_absolute() or '..' in p.parts or '\\' in info.filename or ':' in info.filename or stat.S_ISLNK(info.external_attr>>16) or info.flag_bits&1:raise ValueError('Unsafe package member')
  if 'manifest.json' not in names or archive.getinfo('manifest.json').file_size>MAX_MANIFEST_BYTES:raise ValueError('Invalid package manifest')
  m=json.loads(archive.read('manifest.json'));check_values(m)
  if m.get('format')!=FORMAT or m.get('format_version')!=1 or m.get('schema')!=13:raise ValueError('Unsupported project package format')
  for key in ('package_id','root_id'):
   try:uuid.UUID(m[key])
   except (KeyError,ValueError,TypeError):raise ValueError('Invalid package identity') from None
  for key in ('parent_id','baseline_package_id'):
   value=m.get(key,'')
   if not isinstance(value,str):raise ValueError('Invalid parent/baseline identity')
   if value:
    try:uuid.UUID(value)
    except (ValueError,TypeError,AttributeError):raise ValueError('Invalid parent/baseline identity') from None
  if type(m.get('project_id')) is not int or m['project_id']<1 or not isinstance(m.get('files'),dict):raise ValueError('Invalid package project/files')
  for key in ('project_name','created','prepared_by','recipient','notes','parent_id'):
   if not isinstance(m.get(key),str):raise ValueError('Invalid package metadata')
  if type(m.get('financial_sections_included')) is not bool:raise ValueError('Invalid sharing scope')
  index=m.get('attachment_index',[])
  if not isinstance(index,list) or any(not isinstance(item,dict) or any(not isinstance(item.get(key),str) for key in ('table','record_name','filename','package_path')) or item.get('package_path') not in m['files'] or item.get('package_path')=='database.sqlite3' for item in index):raise ValueError('Invalid document index')
  for key in ('record_fingerprints','baseline_fingerprints'):
   values=m.get(key,{})
   if not isinstance(values,dict) or any(not isinstance(records,dict) or any(not isinstance(value,str) or not re.fullmatch('[0-9a-f]{64}',value) for value in records.values()) for records in values.values()):raise ValueError('Invalid record fingerprints')
  for meta in m['files'].values():
   if not isinstance(meta,dict) or type(meta.get('bytes')) is not int or meta['bytes']<0 or not isinstance(meta.get('sha256'),str) or len(meta['sha256'])!=64:raise ValueError('Invalid package checksum metadata')
  if set(names)!={'manifest.json',*m.get('files',{})} or 'database.sqlite3' not in names:raise ValueError('Package members do not match manifest')
  for name,meta in m['files'].items():
   if name!='database.sqlite3' and (not name.startswith('files/') or len(PurePosixPath(name).parts)!=2):raise ValueError('Unexpected package file')
   if name!='database.sqlite3' and (not re.fullmatch(r'files/[0-9a-f]{64}\.[a-z0-9]{1,8}',name) or PurePosixPath(name).name.split('.')[0]!=meta['sha256']):raise ValueError('Noncanonical attachment name')
   if archive.getinfo(name).file_size!=meta['bytes']:raise ValueError('Package file size mismatch')
   hasher=hashlib.sha256()
   with archive.open(name) as stream:
    for block in iter(lambda:stream.read(1024**2),b''):hasher.update(block)
   if hasher.hexdigest()!=meta['sha256']:raise ValueError('Package checksum mismatch')
  return m

def open_package(path,destination):
 """Validate before opening SQLite through Store; never replace another workspace."""
 from .store import Store
 m=inspect_package(path);destination=Path(destination)
 if destination.exists() and any(destination.iterdir()):raise ValueError('Choose a new empty working-copy folder')
 destination.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory() as folder:
  folder=Path(folder)
  with zipfile.ZipFile(path) as archive:
   for name in m['files']:
    out=folder/name;out.parent.mkdir(parents=True,exist_ok=True)
    with archive.open(name) as source,out.open('wb') as target:
     import shutil
     shutil.copyfileobj(source,target)
  canonical=Store(folder/'canonical.sqlite3')
  try:
   expected={r['name']:r['sql'] for r in canonical.rows("SELECT name,sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
   expected_indexes={r['name']:r['sql'] for r in canonical.rows("SELECT name,sql FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%'")}
  finally:canonical.db.close()
  with closing(sqlite3.connect(f'{(folder/"database.sqlite3").as_uri()}?mode=ro',uri=True)) as db:
   db.row_factory=sqlite3.Row;db.execute('PRAGMA trusted_schema=OFF')
   if db.execute("SELECT 1 FROM sqlite_master WHERE type IN ('trigger','view')").fetchone():raise ValueError('Executable database objects are not allowed in packages')
   actual={r['name']:r['sql'] for r in db.execute("SELECT name,sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
   if actual!=expected:raise ValueError('Package database schema does not match the application')
   if {r['name']:r['sql'] for r in db.execute("SELECT name,sql FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%'")}!=expected_indexes:raise ValueError('Unexpected package indexes')
   if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok' or db.execute('PRAGMA foreign_key_check').fetchone():raise ValueError('Package database integrity/relationships failed')
   if db.execute('PRAGMA user_version').fetchone()[0]!=13:raise ValueError('Invalid package schema version')
   projects=list(db.execute('SELECT id,portable_id FROM projects'))
   if len(projects)!=1 or projects[0][0]!=m['project_id'] or projects[0][1]!=m['root_id']:raise ValueError('Package must contain exactly its selected project')
   counts={table:db.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0] for table in actual}
   if counts!=m.get('record_counts'):raise ValueError('Package record counts do not match its preview')
   if not m['financial_sections_included'] and any(counts.get(table,0) for table in FINANCIAL|{'activity'}):raise ValueError('Package sharing scope does not match its contents')
   for table in actual:
    for row in db.execute(f'SELECT * FROM "{table}"'):
     check_values(dict(row))
     for key,value in dict(row).items():
      if key.endswith('_json') and value:
       parsed=json.loads(value,parse_constant=reject_nonfinite)
       if key=='details_json' and not isinstance(parsed,dict):raise ValueError('Invalid package metadata object')
    for column in path_columns(db,table):
     for row in db.execute(f'SELECT "{column}" FROM "{table}" WHERE "{column}"!=\'\' AND "{column}" IS NOT NULL'):
      if row[0] not in m['files'] or not row[0].startswith('files/'):raise ValueError('Package contains an external attachment path')
   from .store import FIELDS
   actual_fingerprints={table:{str(row['id']):fingerprint(dict(row)) for row in db.execute(f'SELECT * FROM "{table}"')} for table in [*FIELDS,'versions']}
   if actual_fingerprints!=m.get('record_fingerprints'):raise ValueError('Package record fingerprints do not match its database')
   for row in db.execute('SELECT file_path,sha256 FROM finance_files'):
    if m['files'][row[0]]['sha256']!=row[1]:raise ValueError('Attachment record checksum mismatch')
  # After structural validation, apply the ordinary attachment privacy checks.
  for name in m['files']:
   if name!='database.sqlite3':
    if Path(name).suffix.lower() not in SUPPORTED_EXTENSIONS:raise ValueError('Unsupported package attachment type')
    check_attachment(folder/name)
  import shutil
  for name in m['files']:
   out=destination/('coordinator.sqlite3' if name=='database.sqlite3' else name);out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(folder/name,out)
  store=Store(destination/'coordinator.sqlite3')
  try:
   for table in table_names(store.db):
    for column in path_columns(store.db,table):
     for row in store.rows(f'SELECT id,"{column}" AS path FROM "{table}" WHERE "{column}"!=\'\' AND "{column}" IS NOT NULL'):
      store.db.execute(f'UPDATE "{table}" SET "{column}"=? WHERE id=?',(str((destination/row['path']).resolve()),row['id']))
   store.db.commit();write_state(store,{str(m['project_id']):dict(root=m['root_id'],last_package=m['package_id'])})
   for file in store.all('finance_files'):
    owner,rid=store.attachment_owner(file);parent=store.attachment_parent(owner,rid)
    if store.project_for(owner,parent)!=m['project_id']:raise ValueError('Invalid attachment ownership')
   for table in ('projects','budgets','contracts','contract_changes','receipts',*BUSINESS_FIELDS):
    for row in store.all(table):
     values=dict(row);store.validate_business(table,values,row['id']);store.validate_finance(table,values,row['id'])
     if table=='receipts':store.validate_receipt(table,values,row['id'])
   (destination/'handoff-origin.json').write_text(json.dumps(m,indent=2)+'\n')
  finally:store.db.close()
 return m

def compare_package(store,path,pid):
 """Explicit differences only; never apply incoming values to office records."""
 from .store import Store,FIELDS
 m=inspect_package(path);projects=store.rows('SELECT portable_id FROM projects WHERE id=?',(pid,))
 if not projects or projects[0]['portable_id']!=m['root_id']:raise ValueError('Different project identity; open this package as a separate workspace')
 with tempfile.TemporaryDirectory() as folder:
  folder=Path(folder);open_package(path,folder/'incoming')
  export_project(store,pid,folder/'current.cpcpack',m['financial_sections_included'],record_export=False)
  open_package(folder/'current.cpcpack',folder/'current')
  incoming=Store(folder/'incoming'/'coordinator.sqlite3');current=Store(folder/'current'/'coordinator.sqlite3');differences=[]
  try:
   baseline=m.get('baseline_fingerprints',{});baseline_verified=False
   cached=store.path.parent/'handoff-manifests'/(m.get('baseline_package_id','')+'.json')
   if cached.is_file():
    saved=json.loads(cached.read_text());cached_records=saved.get('record_fingerprints',{})
    if not m['financial_sections_included']:cached_records={t:rows for t,rows in cached_records.items() if t not in FINANCIAL}
    baseline_verified=saved.get('root_id')==m['root_id'] and cached_records==baseline
   for table in [*FIELDS,'versions']:
    left={r['id']:r for r in current.rows(f'SELECT * FROM "{table}"')};right={r['id']:r for r in incoming.rows(f'SELECT * FROM "{table}"')}
    for rid in sorted(left.keys()|right.keys()):
     a,b=left.get(rid),right.get(rid)
     base=baseline.get(table,{}).get(str(rid));afp=fingerprint(a) if a else None;bfp=fingerprint(b) if b else None
     review='Review difference'
     if baseline and afp!=bfp and afp!=base and bfp!=base:review='Potential conflict: both sides changed' if base else 'Potential conflict: same new record number'
     if baseline and not baseline_verified:review+=' (baseline not confirmed locally)'
     if a is None or b is None:
      differences.append(dict(table=table,record=rid,review=review,change='Added in package' if a is None else 'Absent from package',field='',current='',incoming=(b or a).get('title',(b or a).get('name',''))))
      if len(differences)>20000:raise ValueError('Comparison exceeds 20,000 differences; review the separate workspace/exports instead')
      continue
     for key in a.keys()|b.keys():
      if key in ('updated','portable_id'):continue
      av,bv=a.get(key),b.get(key)
      if key.endswith('_path'):
       av=digest(Path(av)) if av and Path(av).is_file() else '';bv=digest(Path(bv)) if bv and Path(bv).is_file() else ''
      if av!=bv:differences.append(dict(table=table,record=rid,review=review,change='Changed',field=key,current='' if av is None else str(av),incoming='' if bv is None else str(bv)))
      if len(differences)>20000:raise ValueError('Comparison exceeds 20,000 differences; review the separate workspace/exports instead')
   return differences
  finally:incoming.db.close();current.db.close()
