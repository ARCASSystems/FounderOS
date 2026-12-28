; Founder OS - the tick boxes for the free tools it uses. Included by founder-os.iss.
;
; Three boxes at most: Python, and ffmpeg and faster-whisper for video clips. Each one
; is offered only when it is not on this computer yet. Only Python starts ticked.
;
;   - The looking and the getting are done by scripts/get-tools.ps1, the same file the
;     start file uses later. So the two cannot drift, and the addresses, versions and
;     checksums live in one place, scripts/tools.json.
;   - Downloaded, not packed in. The three together are bigger than Founder OS many
;     times over, and most people already have some of them. This ffmpeg build is under
;     the GPL, version 3: packing it in would make us its distributor, and we would then
;     owe everyone its source code as well.
;   - Fetched last, when every Founder OS file is already in place. Nothing in here can
;     make the install fail. What did not arrive is said in plain words, and Founder OS
;     offers it again the first time it opens.
;   - A silent install gets nothing unless the command names it, for example
;     /TASKS="python,ffmpeg,words".

#if !defined(PythonMB) || !defined(FfmpegMB) || !defined(WordsMB) || !defined(ModelMB)
  #error The tool sizes are not defined. Build with scripts/build_release.py.
#endif

[Messages]
WizardSelectTasks=Free tools Founder OS uses
SelectTasksDesc=These are not on this computer yet.
SelectTasksLabel2=Choose the tools to get now. You can add video tools later. Each one is free, comes from its official source and is checked before it is used. You will not be asked for an administrator password.

[Tasks]
Name: "python"; Description: "Python. About {#PythonMB} MB"; GroupDescription: "To run the Founder OS scripts:"; Check: OfferTool('python')
Name: "ffmpeg"; Description: "ffmpeg, which cuts and joins clips. About {#FfmpegMB} MB"; GroupDescription: "To make video clips from a recording:"; Check: OfferTool('ffmpeg'); Flags: unchecked
Name: "words"; Description: "faster-whisper, which writes captions. About {#WordsMB} MB, and about {#ModelMB} MB more the first time you make captions"; GroupDescription: "To make video clips from a recording:"; Check: OfferTool('words'); Flags: unchecked

[Files]
; First, so the wizard can take them out quickly to see what is missing.
Source: "{#SourceDir}\scripts\get-tools.ps1"; Flags: dontcopy
Source: "{#SourceDir}\scripts\get_tools.py"; Flags: dontcopy
Source: "{#SourceDir}\scripts\tools.json"; Flags: dontcopy

[Code]
type
  TToolsRun = record
    cbSize: DWORD;
    fMask: DWORD;
    Wnd: HWND;
    lpVerb: String;
    lpFile: String;
    lpParameters: String;
    lpDirectory: String;
    nShow: Integer;
    hInstApp: THandle;
    lpIDList: THandle;
    lpClass: String;
    hkeyClass: THandle;
    dwHotKey: DWORD;
    hMonitor: THandle;
    hProcess: THandle;
  end;

// Exec would freeze the wizard until the work is done, and Skip with it. These
// three start the script and let the wizard look in on it instead.
function ToolsStart(var Run: TToolsRun): BOOL;
  external 'ShellExecuteExW@shell32.dll stdcall setuponly';
function ToolsWait(Process: THandle; Milliseconds: DWORD): DWORD;
  external 'WaitForSingleObject@kernel32.dll stdcall setuponly';
function ToolsClose(Process: THandle): BOOL;
  external 'CloseHandle@kernel32.dll stdcall setuponly';

var
  ToolsLooked: Boolean;
  ToolsFound: String;
  ToolsAnswered: String;
  ToolsProblems: String;
  ToolsPage: TOutputProgressWizardPage;
  ToolsSkip: TNewButton;
  ToolsHeard: Integer;
  ToolsPercent: Integer;

function ToolTitle(Tool: String): String;
begin
  Result := Tool;
  if Tool = 'python' then Result := 'Python';
  if Tool = 'words' then Result := 'faster-whisper';
end;

// The 64-bit PowerShell: Setup itself is a 32-bit program.
function PowerShellFile: String;
begin
  Result := ExpandConstant('{sysnative}\WindowsPowerShell\v1.0\powershell.exe');
end;

function ScriptParams(Script, Params: String): String;
begin
  Result := '-NoProfile -ExecutionPolicy Bypass -File "' + Script + '" ' + Params;
end;

procedure HearFound(const S: String; const Error, FirstLine: Boolean);
begin
  ToolsFound := ToolsFound + S + #10;
end;

// Looks once, the first time anything asks. If the look itself fails, nothing
// is offered here, and the start file looks again the first time it opens.
function ToolMissing(Tool: String): Boolean;
var
  Code: Integer;
begin
  if not ToolsLooked then
  begin
    ToolsLooked := True;
    try
      ExtractTemporaryFile('get-tools.ps1');
      ExtractTemporaryFile('get_tools.py');
      ExtractTemporaryFile('tools.json');
      ExecAndLogOutput(PowerShellFile, ScriptParams(ExpandConstant('{tmp}\get-tools.ps1'), '-Check'),
        ExpandConstant('{tmp}'), SW_HIDE, ewWaitUntilTerminated, Code, @HearFound);
      Log('Looked for the tools, code ' + IntToStr(Code));
    except
      Log('Could not look for the tools: ' + GetExceptionMessage);
    end;
  end;
  Result := Pos('##missing ' + Tool, ToolsFound) > 0;
end;

function OfferTool(Tool: String): Boolean;
begin
  Result := not WizardSilent or (ExpandConstant('{param:TASKS|}{param:MERGETASKS|}') <> '');
  if Result then
    Result := ToolMissing(Tool);
end;

function UpdateReadyMemo(Space, NewLine, MemoUserInfoInfo, MemoDirInfo,
  MemoTypeInfo, MemoComponentsInfo, MemoGroupInfo, MemoTasksInfo: String): String;
var
  Total: Integer;
begin
  Total := 0;
  if WizardIsTaskSelected('python') then Total := Total + {#PythonBytes};
  if WizardIsTaskSelected('ffmpeg') then Total := Total + {#FfmpegBytes};
  if WizardIsTaskSelected('words') then Total := Total + {#WordsBytes};
  Result := MemoDirInfo + NewLine + MemoGroupInfo + NewLine + MemoTasksInfo +
    NewLine + NewLine + 'Extra download now: about ' + IntToStr((Total + 500000) div 1000000) + ' MB.';
  if WizardIsTaskSelected('words') then
    Result := Result + NewLine + 'First use of captions: about {#ModelMB} MB more.';
end;

// The two video tools are fetched by Python, so they cannot come without it.
<event('NextButtonClick')>
function ToolsNextClick(CurPageID: Integer): Boolean;
begin
  Result := True;
  if (CurPageID = wpSelectTasks) and OfferTool('python') and not WizardIsTaskSelected('python') and
    (WizardIsTaskSelected('ffmpeg') or WizardIsTaskSelected('words')) then
  begin
    SuppressibleMsgBox('Python fetches the two video tools, so they cannot come without it.' + #13#10#13#10 +
      'Tick Python as well, or clear the other boxes.', mbInformation, MB_OK, IDOK);
    Result := WizardSilent;
  end;
end;

procedure SkipTools(Sender: TObject);
begin
  ToolsSkip.Enabled := False;
  SaveStringToFile(ExpandConstant('{tmp}\skip-tools'), 'skip', False);
end;

// "##progress ffmpeg 40" and "##result ffmpeg failed <why>" from get-tools.ps1.
procedure HearGetting(S: String);
var
  Rest, Tool, State: String;
  At, Percent: Integer;
begin
  if (Pos('##progress ', S) <> 1) and (Pos('##result ', S) <> 1) then
    exit;
  Rest := Copy(S, Pos(' ', S) + 1, Length(S));
  At := Pos(' ', Rest);
  Tool := Copy(Rest, 1, At - 1);
  Rest := Copy(Rest, At + 1, Length(Rest));
  if Pos('##progress ', S) = 1 then
  begin
    Percent := StrToIntDef(Rest, 0);
    if Percent < 100 then
      ToolsPage.SetText('Getting ' + ToolTitle(Tool), IntToStr(Percent) + '% here')
    else
      ToolsPage.SetText('Getting ' + ToolTitle(Tool), 'All here. Checking it and putting it in place.');
    ToolsPercent := Percent;
    exit;
  end;
  ToolsAnswered := ToolsAnswered + Tool + ',';
  At := Pos(' ', Rest + ' ');
  State := Copy(Rest, 1, At - 1);
  if State = 'failed' then
    ToolsProblems := ToolsProblems + ToolTitle(Tool) + ': ' + Copy(Rest, At + 1, Length(Rest)) + #13#10#13#10;
  if State = 'stopped' then
    ToolsProblems := ToolsProblems + ToolTitle(Tool) + ': you skipped it.' + #13#10#13#10;
end;

procedure ReadReport(FileName: String);
var
  Lines: TArrayOfString;
begin
  if not LoadStringsFromLockedFile(FileName, Lines) then
    exit;
  while ToolsHeard < GetArrayLength(Lines) do
  begin
    Log(Lines[ToolsHeard]);
    HearGetting(Lines[ToolsHeard]);
    ToolsHeard := ToolsHeard + 1;
  end;
end;

procedure SortTool(Tool: String; var Wanted, Refused: String);
begin
  if WizardIsTaskSelected(Tool) then
    Wanted := Wanted + ',' + Tool
  else if not WizardSilent and OfferTool(Tool) then
    Refused := Refused + ',' + Tool;
end;

procedure MissedTool(Tool, Wanted: String);
begin
  if (Pos(',' + Tool, Wanted) > 0) and (Pos(Tool + ',', ToolsAnswered) = 0) then
    ToolsProblems := ToolsProblems + ToolTitle(Tool) + ': it stopped before it finished.' + #13#10#13#10;
end;

// Runs once every Founder OS file is in place.
procedure GetTools(Folder: String);
var
  Wanted, Refused, Params, Report: String;
  Run: TToolsRun;
begin
  try
    SortTool('python', Wanted, Refused);
    SortTool('ffmpeg', Wanted, Refused);
    SortTool('words', Wanted, Refused);
    if Wanted + Refused = '' then
      exit;
    Report := ExpandConstant('{tmp}\tools-report.txt');
    if Wanted <> '' then
      Params := '-Get "' + Copy(Wanted, 2, 100) + '" -Report "' + Report + '" -StopFile "' + ExpandConstant('{tmp}\skip-tools') + '" ';
    if Refused <> '' then
      Params := Params + '-SaidNo "' + Copy(Refused, 2, 100) + '"';
    ToolsPage := CreateOutputProgressPage('Getting the tools you ticked',
      'Founder OS itself is already in place.');
    ToolsSkip := TNewButton.Create(ToolsPage);
    ToolsSkip.Parent := ToolsPage.Surface;
    ToolsSkip.Caption := 'Skip';
    ToolsSkip.Width := ScaleX(90);
    ToolsSkip.Height := WizardForm.NextButton.Height;
    ToolsSkip.Top := ScaleY(100);
    ToolsSkip.OnClick := @SkipTools;
    ToolsPage.SetText('Starting', '');
    Run.cbSize := SizeOf(Run);
    Run.fMask := $40; // SEE_MASK_NOCLOSEPROCESS: hand back the process to look in on
    Run.lpFile := PowerShellFile;
    Run.lpParameters := ScriptParams(AddBackslash(Folder) + 'scripts\get-tools.ps1', Params);
    Run.lpDirectory := Folder;
    Run.nShow := SW_HIDE;
    if not ToolsStart(Run) then
      RaiseException('Windows did not start PowerShell. ' + SysErrorMessage(DLLGetLastError));
    if (Wanted <> '') and not WizardSilent then
      ToolsPage.Show;
    try
      while ToolsWait(Run.hProcess, 150) = 258 do
      begin
        ReadReport(Report);
        // This call is also what lets the Skip button hear a click.
        ToolsPage.SetProgress(ToolsPercent, 100);
      end;
      ReadReport(Report);
    finally
      ToolsClose(Run.hProcess);
      ToolsPage.Hide;
    end;
  except
    Log('Could not get the tools: ' + GetExceptionMessage);
  end;
  MissedTool('python', Wanted);
  MissedTool('ffmpeg', Wanted);
  MissedTool('words', Wanted);
  if ToolsProblems <> '' then
  begin
    Log('Did not arrive: ' + ToolsProblems);
    // A silent install has nobody to read a message, so it goes to the log alone.
    if not WizardSilent then
      MsgBox(
        'Founder OS is installed. This did not arrive:' + #13#10#13#10 + ToolsProblems +
        'Founder OS opens without it. The first time you open it, it offers to get what is missing.',
        mbInformation, MB_OK);
  end;
end;
