#ifndef AppVersion
 #define AppVersion "1.15.0"
#endif
#define AppName "Construction Project Coordinator"
[Setup]
AppId={{873BB6AD-03A1-43DC-A51B-A42AF048BC99}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Haluvo LLC
DefaultDirName={localappdata}\Programs\ConstructionProjectCoordinator
DefaultGroupName={#AppName}
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
DisableProgramGroupPage=yes
WizardStyle=modern
SetupIconFile=..\build\branding\app.ico
UninstallDisplayIcon={app}\ConstructionProjectCoordinator.exe
WizardImageFile=..\build\branding\wizard.bmp
WizardSmallImageFile=..\build\branding\wizard-small.bmp
OutputDir=..\installer-output
OutputBaseFilename=ConstructionProjectCoordinator-{#AppVersion}-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=yes
RestartApplications=no
UninstallDisplayName={#AppName}
[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Shortcuts:"; Flags: unchecked
Name: "associatepackages"; Description: "Open .cpcpack project packages with this app"; GroupDescription: "Project handoffs:"; Flags: unchecked
[Files]
Source: "..\release\ConstructionProjectCoordinator.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\release\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\release\CHANGELOG.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\release\SHA256SUMS.json"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{userprograms}\{#AppName}"; Filename: "{app}\ConstructionProjectCoordinator.exe"; AppUserModelID: "ConstructionProjectCoordinator.Desktop"
Name: "{userdesktop}\{#AppName}"; Filename: "{app}\ConstructionProjectCoordinator.exe"; Tasks: desktopicon; AppUserModelID: "ConstructionProjectCoordinator.Desktop"
[Registry]
Root: HKCU; Subkey: "Software\Classes\.cpcpack"; ValueType: string; ValueName: ""; ValueData: "Haluvo.CPC.ProjectPackage"; Tasks: associatepackages; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\Haluvo.CPC.ProjectPackage"; ValueType: string; ValueName: ""; ValueData: "Haluvo project handoff"; Tasks: associatepackages; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\Haluvo.CPC.ProjectPackage\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\ConstructionProjectCoordinator.exe,0"; Tasks: associatepackages
Root: HKCU; Subkey: "Software\Classes\Haluvo.CPC.ProjectPackage\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\ConstructionProjectCoordinator.exe"" ""%1"""; Tasks: associatepackages
[Run]
Filename: "{app}\ConstructionProjectCoordinator.exe"; Description: "Launch {#AppName}"; Flags: nowait postinstall skipifsilent
; Project data is stored by the app outside {app}. No UninstallDelete entries:
; uninstall removes installed binaries/shortcuts, never project data or backups.
