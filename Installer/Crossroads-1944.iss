; Crossroads 1944 installer (Inno Setup 6). Built by .github/workflows/build-windows.yml:
;   iscc /DAppVersion=1.0.12 Installer\Crossroads-1944.iss
; Installs for the current user (no admin prompt). NVIDIA's DLSS files, if the player has fetched them, stay in {app}\nvidia through updates.

#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif

[Setup]
AppId={{B7D1F0C4-1944-4A6B-9E53-0C61285D06A1}
AppName=Crossroads 1944
AppVersion={#AppVersion}
AppVerName=Crossroads 1944 {#AppVersion}
AppPublisher=ShallowMouse
DefaultDirName={autopf}\Crossroads 1944
DefaultGroupName=Crossroads 1944
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayName=Crossroads 1944
UninstallDisplayIcon={app}\Crossroads 1944.exe
OutputDir=..\dist
OutputBaseFilename=Crossroads-1944-Setup-{#AppVersion}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
SetupIconFile=Crossroads.ico
CloseApplications=force
RestartApplications=no

[Tasks]
Name: "desktopicon"; Description: "Put a Crossroads 1944 shortcut on the desktop"; GroupDescription: "Shortcuts:"

[Files]
Source: "..\gdo\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Crossroads 1944"; Filename: "{app}\Crossroads 1944.exe"; WorkingDir: "{app}"
Name: "{autoprograms}\Crossroads 1944 without DLSS"; Filename: "{app}\Start without DLSS.bat"; WorkingDir: "{app}"; IconFilename: "{app}\Crossroads 1944.exe"
Name: "{autodesktop}\Crossroads 1944"; Filename: "{app}\Crossroads 1944.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
; normal install: offer to start it; update from inside the game (silent): start it again by itself
Filename: "{app}\Crossroads 1944.exe"; Description: "Start Crossroads 1944"; WorkingDir: "{app}"; Flags: nowait postinstall skipifsilent
Filename: "{app}\Crossroads 1944.exe"; WorkingDir: "{app}"; Flags: nowait; Check: WizardSilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\nvidia"

[Code]
// an update is started by the game itself: give it a moment to close
function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  if WizardSilent then Sleep(3000);
  Result := '';
end;
