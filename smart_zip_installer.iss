; =============================================================
;  Smart Zip - Inno Setup Installer Script
; =============================================================

#define MyAppName      "Smart Zip"
#define MyAppVersion   "1.0"
#define MyAppPublisher "Your Name"
#define MyAppExeName   "smart_zip.exe"

[Setup]
AppId={{A8F5E3B2-9D4C-4F6A-B1E8-7C3D5F9A2E4B}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\SmartZip
DisableProgramGroupPage=yes
DisableDirPage=auto
OutputDir=installer_output
OutputBaseFilename=SmartZip_Setup_{#MyAppVersion}
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64compatible
WizardStyle=modern
UninstallDisplayIcon={app}\{#MyAppExeName}
SetupIconFile=icon.ico

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "italian"; MessagesFile: "compiler:Languages\Italian.isl"

[Tasks]
Name: "contextmenu"; Description: "Add 'Smart Zip' to folder right-click menu"; GroupDescription: "Shell integration:"

[Files]
Source: "dist\smart_zip.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "icon.ico";           DestDir: "{app}"; Flags: ignoreversion

[Registry]
; --- Right-click ON a folder ---
Root: HKCR; Subkey: "Directory\shell\SmartZip"; \
    ValueType: string; ValueName: ""; ValueData: "Smart Zip (with exclusions)"; \
    Flags: uninsdeletekey; Tasks: contextmenu
Root: HKCR; Subkey: "Directory\shell\SmartZip"; \
    ValueType: string; ValueName: "Icon"; ValueData: "{app}\{#MyAppExeName}"; \
    Tasks: contextmenu
Root: HKCR; Subkey: "Directory\shell\SmartZip\command"; \
    ValueType: string; ValueName: ""; ValueData: """{app}\{#MyAppExeName}"" ""%1"""; \
    Tasks: contextmenu

; --- Right-click INSIDE a folder (empty space / background) ---
Root: HKCR; Subkey: "Directory\Background\shell\SmartZip"; \
    ValueType: string; ValueName: ""; ValueData: "Smart Zip this folder (with exclusions)"; \
    Flags: uninsdeletekey; Tasks: contextmenu
Root: HKCR; Subkey: "Directory\Background\shell\SmartZip"; \
    ValueType: string; ValueName: "Icon"; ValueData: "{app}\{#MyAppExeName}"; \
    Tasks: contextmenu
Root: HKCR; Subkey: "Directory\Background\shell\SmartZip\command"; \
    ValueType: string; ValueName: ""; ValueData: """{app}\{#MyAppExeName}"" ""%V"""; \
    Tasks: contextmenu

[Run]
Filename: "{app}\{#MyAppExeName}"; Parameters: "--help"; \
    Description: "Show Smart Zip help"; Flags: postinstall skipifsilent nowait unchecked

[UninstallDelete]
Type: filesandordirs; Name: "{app}"