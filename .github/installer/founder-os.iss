; Founder OS - the Windows installer recipe (Inno Setup 6).
;
; Built by scripts/build_release.py on Windows, never by hand. It passes:
;   /DAppVersion=<version>   the committed VERSION
;   /DSourceDir=<folder>     the committed tree, staged with CRLF where .gitattributes says
;   /DOutputDir=<folder>     dist/
;   /DOutputBase=<name>      FounderOS-<version>-Setup
;   /DPythonMB= /DFfmpegMB= /DWordsMB= /DModelMB=   download sizes, from scripts/tools.json
;
; What a person gets from one double-click:
;   - Installs for this Windows user only, so Windows asks for no administrator password.
;   - The folder lands in the user's own folder, C:\Users\<name>\Founder OS, the same
;     place the Mac package uses. Not Documents: Windows offers to back Documents up to
;     OneDrive, and the OS keeps keys in .env, which rules/security-baseline.md promises
;     reach a synced folder only when the person puts it there. Browse still lets them
;     choose any folder on this computer, OneDrive included.
;   - A Desktop shortcut and a Start menu entry open Start Founder OS.bat.
;   - One page of tick boxes offers the free tools that are missing: Python, ffmpeg and
;     faster-whisper. tools.iss, included below, holds all of that.
;   - The Finish page opens the Start file, which shows the first window.
;   - It writes only into an empty or new folder. A folder that holds Founder OS, sits
;     inside one, holds anything else, or is on a network drive is refused, so an install
;     can never overwrite what the person wrote. Updates go through "update Founder OS".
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
DefaultDirName={%USERPROFILE}\Founder OS
; Always show the folder page. Left on auto, Inno skips it when Founder OS was
; installed before, and a second install then wrote over the first folder.
DisableDirPage=no
; The boxes follow what is missing today, not what was ticked last time.
UsePreviousTasks=no
DisableProgramGroupPage=yes
DisableReadyPage=yes
; The code below says why a folder cannot be used, in plain words, instead.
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
SelectDirBrowseLabel=Your own notes and plans are saved in this folder too, so pick a place you will find again. To pick a different folder, click Browse.
FinishedHeadingLabel=Founder OS is installed
FinishedLabel=A Founder OS shortcut is on your Desktop. Your Founder OS folder is in C:\Users, inside your own user folder, unless you picked another place.%n%nLeave the box below ticked and click Finish. A small window asks your name and which AI tool you use.
ClickFinish=Click Finish to close this window.
ConfirmUninstall=Remove the Founder OS shortcuts from this computer?%n%nYour Founder OS folder and everything you saved in it stay where they are.
UninstalledAll=The Founder OS shortcuts are removed. Your Founder OS folder is still where it was.

#include "tools.iss"

[Dirs]
; The read-only marker is what makes Windows draw the folder icon named in desktop.ini.
Name: "{app}"; Attribs: readonly; Flags: uninsneveruninstall

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Excludes: "\desktop.ini,\CLAUDE.md,\VERSION"; Flags: recursesubdirs createallsubdirs ignoreversion onlyifdoesntexist uninsneveruninstall
Source: "{#SourceDir}\desktop.ini"; DestDir: "{app}"; Attribs: hidden system; Flags: ignoreversion onlyifdoesntexist uninsneveruninstall
; Last, so a folder holds them only once every other file has landed. They are what
; marks a folder as Founder OS, and an install that stopped part way must not look
; finished. Files carrying uninsneveruninstall are not rolled back on Cancel.
Source: "{#SourceDir}\VERSION"; DestDir: "{app}"; Flags: ignoreversion onlyifdoesntexist uninsneveruninstall
Source: "{#SourceDir}\CLAUDE.md"; DestDir: "{app}"; Flags: ignoreversion onlyifdoesntexist uninsneveruninstall

[Icons]
Name: "{userdesktop}\Founder OS"; Filename: "{app}\Start Founder OS.bat"; WorkingDir: "{app}"; IconFilename: "{app}\assets\arcas.ico"; Comment: "Open Founder OS"
Name: "{userprograms}\Founder OS"; Filename: "{app}\Start Founder OS.bat"; WorkingDir: "{app}"; IconFilename: "{app}\assets\arcas.ico"; Comment: "Open Founder OS"

[Run]
Filename: "{app}\Start Founder OS.bat"; WorkingDir: "{app}"; Description: "Open Founder OS now"; Flags: postinstall shellexec nowait skipifsilent

[Code]
function HoldsFounderOS(Dir: String): Boolean;
begin
  Result := FileExists(AddBackslash(Dir) + 'CLAUDE.md') or
    FileExists(AddBackslash(Dir) + 'VERSION');
end;

// A folder above this one is a Founder OS folder. Browse adds "Founder OS" to
// the folder picked, so picking the person's own folder would put a second
// copy inside it.
function InsideFounderOS(Dir: String): Boolean;
var
  Parent: String;
begin
  Result := False;
  Dir := RemoveBackslashUnlessRoot(Dir);
  Parent := ExtractFileDir(Dir);
  while (not Result) and (Parent <> '') and (Parent <> Dir) do
  begin
    Dir := Parent;
    Result := FileExists(AddBackslash(Dir) + 'Start Founder OS.bat');
    Parent := ExtractFileDir(Dir);
  end;
end;

function HasFiles(Dir: String): Boolean;
var
  FindRec: TFindRec;
begin
  Result := False;
  if FindFirst(AddBackslash(Dir) + '*', FindRec) then
  try
    repeat
      Result := (FindRec.Name <> '.') and (FindRec.Name <> '..');
    until Result or not FindNext(FindRec);
  finally
    FindClose(FindRec);
  end;
end;

// Why this folder cannot take Founder OS, or '' when it can.
function WhyNotHere(Dir: String): String;
begin
  Result := '';
  if Copy(Dir, 1, 2) = '\\' then
    Result :=
      'This folder is on a network drive:' + #13#10 + Dir + #13#10#13#10 +
      'Founder OS has to be on this computer to open. Pick a folder on this computer.'
  else if HoldsFounderOS(Dir) then
    Result :=
      'Founder OS is already in this folder:' + #13#10 + Dir + #13#10#13#10 +
      'Installing again here could overwrite your own files, so this installer will not.' + #13#10#13#10 +
      'To get the newest version, open Founder OS and say: update Founder OS'
  else if InsideFounderOS(Dir) then
    Result :=
      'This folder is inside your Founder OS folder:' + #13#10 + Dir + #13#10#13#10 +
      'A second copy inside the first would mix up your files, so this installer will not.' + #13#10#13#10 +
      'To get the newest version, open Founder OS and say: update Founder OS'
  else if DirExists(Dir) and HasFiles(Dir) then
    Result :=
      'This folder already has files in it:' + #13#10 + Dir + #13#10#13#10 +
      'Founder OS needs a folder of its own, so this installer will not write here. Pick an empty folder or a new one.' + #13#10#13#10 +
      'If an earlier install of Founder OS stopped part way, delete this folder and run the installer again.';
end;

// On the folder page, so the person can pick another folder at once. A silent
// install has no page to stay on, so it is stopped below instead, with exit code 7.
function NextButtonClick(CurPageID: Integer): Boolean;
var
  Why: String;
begin
  Result := True;
  if (CurPageID = wpSelectDir) and not WizardSilent then
  begin
    Why := WhyNotHere(WizardDirValue);
    if Why <> '' then
    begin
      MsgBox(Why, mbInformation, MB_OK);
      Result := False;
    end;
  end;
end;

// Again just before any file is written. This is the lock that holds when no
// page is shown: a silent install, or a run with the folder given as /DIR.
function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := WhyNotHere(ExpandConstant('{app}'));
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
    GetTools(ExpandConstant('{app}'));
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Tools: String;
begin
  if CurUninstallStep <> usPostUninstall then
    exit;
  Tools := ExpandConstant('{%USERPROFILE}\.founder-os\tools');
  if DirExists(Tools) then
    Tools := #13#10#13#10 + 'The video tools it fetched are here, and you can delete this folder too:' + #13#10 + Tools
  else
    Tools := '';
  SuppressibleMsgBox(
    'Your Founder OS folder and everything you saved in it are still here:' + #13#10 +
    ExpandConstant('{app}') + #13#10#13#10 +
    'Delete that folder yourself if you want it gone.' + Tools,
    mbInformation, MB_OK, IDOK);
end;
