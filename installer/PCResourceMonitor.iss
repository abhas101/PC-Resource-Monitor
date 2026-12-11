#define AppName "PC Resource Monitor"
#define AppVersion "1.0.0"
#define AppExe "PCResourceMonitor.exe"
[Setup]
AppId={{E1DF9821-F9D2-4DE1-9172-21B8B2A1A100}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=abhas101
DefaultDirName={autopf}\PC Resource Monitor
DefaultGroupName={#AppName}
OutputDir=.
OutputBaseFilename=PCResourceMonitor-Setup
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\{#AppExe}
WizardStyle=modern
SetupIconFile=..\app\assets\icons\app.ico
[Files]
Source: "..\dist\PCResourceMonitor\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\PC Resource Monitor"; Filename: "{app}\{#AppExe}"; IconFilename: "{app}\{#AppExe}"
Name: "{autodesktop}\PC Resource Monitor"; Filename: "{app}\{#AppExe}"; IconFilename: "{app}\{#AppExe}"; Tasks: desktopicon
[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"
[Run]
Filename: "{app}\{#AppExe}"; Description: "Launch PC Resource Monitor"; Flags: nowait postinstall skipifsilent
