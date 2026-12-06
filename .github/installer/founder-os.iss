; Founder OS - the Windows installer recipe (Inno Setup 6).
;
; Built by scripts/build_release.py on Windows, never by hand. It passes:
;   /DAppVersion=<version>   the committed VERSION
;   /DSourceDir=<folder>     the committed tree, staged with CRLF where .gitattributes says
;   /DOutputDir=<folder>     dist/
;   /DOutputBase=<name>      FounderOS-<version>-Setup
;
; What a person gets from one double-click:
;   - Installs for this Windows user only, so Windows asks for no administrator password.
;   - The folder lands in Documents\Founder OS. When Documents is synced by OneDrive it
;     lands in the user's own folder instead, because the OS keeps keys in .env and
;     rules/security-baseline.md promises a synced folder only when the person puts it
;     there. Browse still lets them choose any folder, OneDrive included.
;   - A Desktop shortcut and a Start menu entry open Start Founder OS.bat.
;   - The Finish page opens the Start file, which shows the first window.
;   - A folder that already holds Founder OS is refused, so a second install can never
;     overwrite what the person wrote. Updates go through "update Founder OS".
;   - Uninstall removes the shortcuts and the Apps entry. It never deletes a file in the
;     folder: every file carries uninsneveruninstall, and the person is told where it is.
;
; Unsigned for now, by the maintainer's decision of 6 Dec 2026. Windows shows
; "Windows protected your PC" first, with Run anyway behind More info.

#ifndef AppVersion
  #error AppVersion is not defined. Build with scripts/build_release.py.
#endif
#ifndef SourceDir
  #error SourceDir is not defined. Build with scripts/build_release.py.
#endif
#ifndef OutputDir
  #define OutputDir "."
#endif
#ifndef OutputBase
  #define OutputBase "FounderOS-" + AppVersion + "-Setup"
#endif

[Setup]
AppId={{EB09646F-7163-4A47-A966-34B45AD5C565}
AppName=Founder OS
AppVersion={#AppVersion}
AppVerName=Founder OS {#AppVersion}
AppPublisher=ARCAS Systems
AppPublisherURL=https://arcassystems.com/founder-os
AppSupportURL=https://github.com/ARCASSystems/FounderOS/blob/main/docs/troubleshooting.md
PrivilegesRequired=lowest
DefaultDirName={code:DefaultInstallDir}
; Always show the folder page. Left on auto, Inno skips it when Founder OS was
; installed before, and a second install then wrote over the first folder.
DisableDirPage=no
DisableProgramGroupPage=yes
DisableReadyPage=yes
DirExistsWarning=no
UninstallFilesDir={localappdata}\Founder OS\Uninstall
UninstallDisplayName=Founder OS
UninstallDisplayIcon={app}\assets\arcas.ico
SetupIconFile={#SourceDir}\assets\arcas.ico
WizardStyle=modern
Compression=lzma2
SolidCompression=yes
OutputDir={#OutputDir}
OutputBaseFilename={#OutputBase}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Messages]
SelectDirBrowseLabel=Your own notes and plans are saved in this folder too, so pick a place you will find again. To continue, click Install. To pick a different folder, click Browse.
FinishedHeadingLabel=Founder OS is installed
FinishedLabel=A Founder OS shortcut is on your Desktop.%n%nLeave the box below ticked and click Finish. A small window asks your name and which AI tool you use.
ClickFinish=Click Finish to close this window.

[Dirs]
; The read-only marker is what makes Windows draw the folder icon named in desktop.ini.
Name: "{app}"; Attribs: readonly; Flags: uninsneveruninstall

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Excludes: "\desktop.ini"; Flags: recursesubdirs createallsubdirs ignoreversion uninsneveruninstall
Source: "{#SourceDir}\desktop.ini"; DestDir: "{app}"; Attribs: hidden system; Flags: ignoreversion uninsneveruninstall

[Icons]
Name: "{userdesktop}\Founder OS"; Filename: "{app}\Start Founder OS.bat"; WorkingDir: "{app}"; IconFilename: "{app}\assets\arcas.ico"; Comment: "Open Founder OS"
Name: "{userprograms}\Founder OS"; Filename: "{app}\Start Founder OS.bat"; WorkingDir: "{app}"; IconFilename: "{app}\assets\arcas.ico"; Comment: "Open Founder OS"

[Run]
Filename: "{app}\Start Founder OS.bat"; WorkingDir: "{app}"; Description: "Open Founder OS now"; Flags: postinstall shellexec nowait skipifsilent

[Code]
function StartsWithFolder(Path, Root: String): Boolean;
begin
  Result := (Root <> '') and
    (Pos(Uppercase(AddBackslash(Root)), Uppercase(AddBackslash(Path))) = 1);
end;

function UnderOneDrive(Path: String): Boolean;
begin
  Result := StartsWithFolder(Path, GetEnv('OneDrive')) or
    StartsWithFolder(Path, GetEnv('OneDriveConsumer')) or
    StartsWithFolder(Path, GetEnv('OneDriveCommercial'));
end;

function DefaultInstallDir(Param: String): String;
var
  Docs: String;
begin
  Docs := ExpandConstant('{userdocs}');
  if (Docs = '') or UnderOneDrive(Docs) then
    Result := AddBackslash(GetEnv('USERPROFILE')) + 'Founder OS'
  else
    Result := AddBackslash(Docs) + 'Founder OS';
end;

function HoldsFounderOS(Dir: String): Boolean;
begin
  Result := FileExists(AddBackslash(Dir) + 'CLAUDE.md') or
    FileExists(AddBackslash(Dir) + 'VERSION');
end;

function AlreadyHereMessage(Dir: String): String;
begin
  Result :=
    'Founder OS is already in this folder:' + #13#10 + Dir + #13#10#13#10 +
    'Installing again here could overwrite your own files, so this installer will not.' + #13#10#13#10 +
    'To get the newest version, open Founder OS and say: update Founder OS' + #13#10 +
    'Or run this installer again and pick a different folder.';
end;

// On the folder page, so the person can pick another folder at once.
function NextButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;
  if (CurPageID = wpSelectDir) and HoldsFounderOS(WizardDirValue) then
  begin
    SuppressibleMsgBox(AlreadyHereMessage(WizardDirValue), mbInformation, MB_OK, IDOK);
    Result := False;
  end;
end;

// Again just before any file is written. This is the lock that holds when no
// page is shown: a silent install, or a run with the folder given as /DIR.
function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  if HoldsFounderOS(ExpandConstant('{app}')) then
    Result := AlreadyHereMessage(ExpandConstant('{app}'));
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then
    SuppressibleMsgBox(
      'The shortcuts are gone. Your Founder OS folder and everything you saved in it are still here:' + #13#10 +
      ExpandConstant('{app}') + #13#10#13#10 +
      'Delete that folder yourself if you want it gone.',
      mbInformation, MB_OK, IDOK);
end;
