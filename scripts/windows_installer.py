"""Build and exercise an unsigned, per-user Inno Setup installer on Windows."""
import argparse,hashlib,json,os,shutil,sqlite3,subprocess,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cpc import __version__
from scripts.portable_build import run_isolated
ROOT=Path(__file__).resolve().parents[1]
NAME=f'ConstructionProjectCoordinator-{__version__}-Setup.exe'

def build():
 compiler=shutil.which('ISCC.exe') or str(Path(os.environ.get('ProgramFiles(x86)',r'C:\Program Files (x86)'))/'Inno Setup 6'/'ISCC.exe')
 if not Path(compiler).is_file():raise RuntimeError('Inno Setup 6 ISCC.exe is required on the Windows build runner')
 subprocess.run([compiler,f'/DAppVersion={__version__}',str(ROOT/'installer'/'ConstructionProjectCoordinator.iss')],check=True)

def verify(folder):
 folder=Path(folder).resolve();setup=folder/NAME
 if not setup.is_file():raise ValueError('Missing installer')
 from PySide6.QtCore import QCoreApplication,QStandardPaths
 app=QCoreApplication.instance() or QCoreApplication([])
 app.setOrganizationName('Construction Project Coordinator');app.setApplicationName('Construction Project Coordinator')
 data=Path(QStandardPaths.writableLocation(QStandardPaths.AppLocalDataLocation))/'installer-preservation-probe';data.mkdir(parents=True,exist_ok=True)
 database=data/'fictional-project.sqlite3';doc=data/'fictional-plan.txt';backup=data/'fictional-backup.sqlite3'
 with sqlite3.connect(database) as db:
  db.execute('CREATE TABLE IF NOT EXISTS project(name TEXT)');db.execute('DELETE FROM project');db.execute('INSERT INTO project VALUES(?)',('Installer preservation test',))
 doc.write_text('Fictional plan preserved across install/upgrade/uninstall');shutil.copy2(database,backup)
 originals={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in (database,doc,backup)}
 def preserved():
  assert all(p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==h for p,h in originals.items()),'Installer changed project data'
 with tempfile.TemporaryDirectory(prefix='CPC installer test ') as working:
  working=Path(working);install=working/'Installed app';log=working/'setup.log'
  command=[str(setup),'/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/SP-',f'/DIR={install}',f'/LOG={log}']
  subprocess.run(command,check=True,timeout=180)
  exe=install/'ConstructionProjectCoordinator.exe';assert exe.is_file()
  shortcut=Path(os.environ['APPDATA'])/'Microsoft'/'Windows'/'Start Menu'/'Programs'/'Construction Project Coordinator.lnk';assert shortcut.is_file(),'Start menu shortcut missing'
  import ctypes
  assert ctypes.windll.shell32.ExtractIconExW(str(exe),-1,None,None,0)>0,'Executable icon missing'
  assert ctypes.windll.version.GetFileVersionInfoSizeW(str(exe),None)>0,'Product version information missing'
  company=subprocess.check_output(['powershell','-NoProfile','-Command',"(Get-Item -LiteralPath '"+str(exe).replace("'","''")+"').VersionInfo.CompanyName"],text=True).strip()
  assert company=='Haluvo LLC','Executable publisher metadata missing'
  import winreg
  registry=r'Software\Microsoft\Windows\CurrentVersion\Uninstall\{873BB6AD-03A1-43DC-A51B-A42AF048BC99}_is1'
  with winreg.OpenKey(winreg.HKEY_CURRENT_USER,registry,0,winreg.KEY_READ|winreg.KEY_WOW64_64KEY) as key:assert winreg.QueryValueEx(key,'Publisher')[0]=='Haluvo LLC'
  run_isolated(install,'offscreen');run_isolated(install,'windows');preserved()
  subprocess.run(command+['/TASKS=desktopicon,associatepackages'],check=True,timeout=180);assert exe.is_file();preserved()
  with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Classes\.cpcpack') as key:assert winreg.QueryValueEx(key,'')[0]=='Haluvo.CPC.ProjectPackage'
  uninstaller=next(install.glob('unins*.exe'));subprocess.run([str(uninstaller),'/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART'],check=True,timeout=180)
  assert not exe.exists() and not shortcut.exists(),'Uninstall did not remove installed app/shortcut';preserved()
 result=dict(version=__version__,publisher='Haluvo LLC',installer=NAME,sha256=hashlib.sha256(setup.read_bytes()).hexdigest(),silent_install=True,upgrade=True,start_menu_shortcut=True,icon_and_version_resources=True,optional_file_association=True,isolated_offscreen_smoke=True,isolated_native_windows_smoke=True,uninstall=True,project_database_documents_backups_preserved=True,unsigned=True)
 (folder/'installer-validation.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result))

def manifest(folder):
 folder=Path(folder);shutil.copy2(ROOT/'README.md',folder/'README.md')
 sums={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir() if p.is_file() and p.name!='SHA256SUMS.json'}
 (folder/'SHA256SUMS.json').write_text(json.dumps(sums,indent=2)+'\n')

def check_download(folder):
 folder=Path(folder)
 for name,digest in json.loads((folder/'SHA256SUMS.json').read_text()).items():
  if Path(name).name!=name or hashlib.sha256((folder/name).read_bytes()).hexdigest()!=digest:raise ValueError('Installer artifact checksum mismatch')
 verify(folder)

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('command',choices=['build','verify','manifest','check-download']);parser.add_argument('folder',nargs='?',default='installer-output');args=parser.parse_args()
 if args.command=='build':build()
 elif args.command=='verify':verify(args.folder)
 elif args.command=='manifest':manifest(args.folder)
 else:check_download(args.folder)
