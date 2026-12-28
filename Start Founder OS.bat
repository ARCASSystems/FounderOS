@echo off
rem Start Founder OS - double-click this file to begin (Windows).
rem
rem What it does: opens your AI tool in this folder (Claude Code, unless you
rem pick Codex or Gemini CLI in the first window). On a fresh install it
rem starts the setup wizard for you. After that it just opens your OS.
rem When a free tool Founder OS uses is missing, it offers to get it for you.
rem It installs nothing you did not say yes to and sends nothing anywhere.
rem
rem If Windows showed a security warning before running this: that is normal
rem for a downloaded script. This file is plain text - right-click it and
rem choose Edit to read everything it does.

setlocal
cd /d "%~dp0"
title Founder OS

rem -- Opened from inside the ZIP? Explorer lets you double-click a file in a
rem -- ZIP without extracting it, and then runs a lone copy from a temporary
rem -- folder with nothing next to it. Claude Code would open in that empty
rem -- folder and setup would have nothing to work with, so say so and stop.
if not exist "CLAUDE.md" (
  echo.
  echo Extract the ZIP first: right-click it, choose Extract All, then open the Founder OS folder and double-click Start Founder OS again.
  echo.
  pause
  exit /b 1
)

rem -- Brand the folder. Windows draws the icon named in desktop.ini only
rem -- when the folder carries the read-only marker bit, and extracting a
rem -- ZIP does not set it. Cosmetic only: both lines fail silently, and
rem -- the OS opens either way.
if exist "desktop.ini" if exist "assets\arcas.ico" (
  attrib +h +s "desktop.ini" >nul 2>nul
  attrib +r "%~dp0." >nul 2>nul
)

rem -- The door. On a folder nobody has set up yet, one small window asks two
rem -- things: your name, and which AI tool you will use (Claude Code, Codex or
rem -- Gemini CLI). The answers go to state\onboarding.json in this folder and
rem -- nowhere else. No password and no key is asked for: you sign in inside
rem -- the tool, with your own account. Cancel closes the launcher. To pick again, delete state\onboarding.json.
set "OS_TOOL="
set "OS_FRESH=1"
if exist "state\onboarding.json" set "OS_FRESH="
if exist "state\setup-complete.json" set "OS_FRESH="
if exist "state\setup-progress.json" set "OS_FRESH="
if exist "core\identity.md" set "OS_FRESH="
set "OS_CARD="
if exist "context\progress-card.md" for %%A in ("context\progress-card.md") do if %%~zA GTR 0 set "OS_CARD=1"
if defined OS_CARD set "OS_FRESH="
if defined OS_FRESH if exist "scripts\start-form.ps1" (
  where powershell >nul 2>nul
  if not errorlevel 1 (
    echo Opening the first window. It asks your name and which AI tool you use.
    powershell -NoProfile -ExecutionPolicy Bypass -File "scripts\start-form.ps1"
    if errorlevel 3 if not errorlevel 4 exit /b 0
    rem -- Any other failure is the window not opening, on a machine that
    rem -- restricts PowerShell for example, or your choices not being saved.
    rem -- Neither may strand anyone at the door, so say it in one line and
    rem -- carry on to Claude Code.
    if errorlevel 1 (
      echo The first window did not finish, so this is opening Claude Code, the standard route.
      echo.
    )
  )
)
rem -- The form writes the tool as "tool":"codex" with no spaces. A file edited
rem -- by hand into another shape reads as Claude Code, the full route.
if exist "state\onboarding.json" (
  findstr /i /c:"\"tool\":\"codex\"" "state\onboarding.json" >nul 2>nul && set "OS_TOOL=codex"
  findstr /i /c:"\"tool\":\"gemini\"" "state\onboarding.json" >nul 2>nul && set "OS_TOOL=gemini"
)

rem -- The free tools: Python runs the Founder OS scripts, and ffmpeg and
rem -- faster-whisper make video clips. One window offers what is missing. It
rem -- comes up again only while something is missing that you have not said no
rem -- to: state\tools-offer.json keeps your answer, and "settled" in it means
rem -- there is nothing left to ask. This sits before the search for your AI
rem -- tool, so someone who uses the desktop app is offered them too.
call :find_python
set "OS_OFFER="
if not defined PY_OK set "OS_OFFER=1"
findstr /c:"\"settled\":true" "state\tools-offer.json" >nul 2>nul || set "OS_OFFER=1"
if defined OS_OFFER if exist "scripts\get-tools.ps1" (
  where powershell >nul 2>nul
  if not errorlevel 1 (
    echo Looking for the free tools Founder OS uses.
    powershell -NoProfile -ExecutionPolicy Bypass -File "scripts\get-tools.ps1" -Ask
    call :find_python
    echo.
  )
)
if not defined PY_OK (
  echo One heads-up: Python 3.11 or newer was not found on this machine.
  echo Founder OS scripts need it. To be offered it again, delete the file
  echo state\tools-offer.json in this folder and double-click this file again.
  echo Or get it yourself, free: https://www.python.org/downloads/
  echo In that installer, tick "Add python.exe to PATH".
  echo You can continue now - the setup wizard will remind you before it starts.
  echo.
)
if defined PY_OK if exist "state\release-notices.json" if exist "scripts\release_check.py" %PY_OK% "scripts\release_check.py" on-open 2>nul
if defined OS_TOOL goto tool_checked

rem -- Is Claude Code installed? A double-click starts with the PATH Windows
rem -- had at sign-in, so a fresh install of Claude Code is often not on it
rem -- yet. Look in the two places its installers put it before saying it is
rem -- missing: the native installer (.local\bin) and npm (AppData\npm).
where claude >nul 2>nul
if errorlevel 1 if exist "%USERPROFILE%\.local\bin\claude.exe" set "PATH=%USERPROFILE%\.local\bin;%PATH%"
where claude >nul 2>nul
if errorlevel 1 if exist "%APPDATA%\npm\claude.cmd" set "PATH=%APPDATA%\npm;%PATH%"
where claude >nul 2>nul
if errorlevel 1 goto no_claude
:tool_checked

rem -- A finished OS opens. An interrupted setup resumes where it stopped.
rem -- A fresh install starts the wizard. The completion marker is written by
rem -- setup only after its final health check, so an identity file alone is
rem -- no longer read as "setup finished" - it lands five phases early. An
rem -- install set up before the markers existed has identity and neither
rem -- marker; it opens normally, exactly as it always has.
rem -- A marker counts only if it actually holds a record. A zero-byte file is
rem -- a write that failed, and reading one as proof let a truncated completion
rem -- marker suppress setup on an install that had never finished it.
set "OS_DONE="
set "OS_MID="
if exist "state\setup-complete.json" for %%A in ("state\setup-complete.json") do if %%~zA GTR 2 set "OS_DONE=1"
if exist "state\setup-progress.json" for %%A in ("state\setup-progress.json") do if %%~zA GTR 2 set "OS_MID=1"

rem -- Progress is read FIRST and beats a completion marker sitting beside it.
rem -- Finishing setup deletes the progress marker, so the two never coexist in
rem -- a healthy install; when they do, the last thing that happened was a setup
rem -- that started and did not finish. Resuming is recoverable; opening
rem -- silently is the failure these markers exist to end.
if /i "%OS_TOOL%"=="codex" goto open_codex
if /i "%OS_TOOL%"=="gemini" goto open_gemini
if defined OS_MID (
  claude "continue Founder OS setup where it left off"
) else (
  if defined OS_DONE (
    claude
  ) else (
    if exist "core\identity.md" (
      claude
    ) else (
      if defined OS_CARD (
        claude "Open my saved progress card and help me choose whether to review it or continue setup."
      ) else (
        claude "set up Founder OS"
      )
    )
  )
)
goto :eof

:no_claude
rem -- The desktop-app route below follows Anthropic's docs: the app
rem -- includes Claude Code but does not add the claude command to PATH,
rem -- so this file cannot open it. Not yet watched on a fresh install.
echo.
echo The Claude Code terminal tool was not found on this computer.
echo Founder OS runs inside Claude Code, which needs a paid Claude plan
echo (Pro, Max, Team or Enterprise). It is not free.
echo.
echo No terminal needed - use the Claude desktop app. Its download page opens now.
echo Close that page if you already have the app.
echo   1. Install it and sign in with your Claude account
echo   2. Open the Code tab, click the folder control under the prompt box, and pick this folder:
rem -- A FOR variable is expanded after the line is read, so an & or ) in the
rem -- folder's path prints as text instead of breaking the line.
for %%I in ("%~dp0.") do echo      %%~fI
echo   3. Type: set up Founder OS
echo.
echo Prefer the terminal? Install Claude Code from
echo   https://code.claude.com/docs/en/quickstart
echo then double-click this file again.
echo.
echo Picked Claude Code by mistake in the first window? Delete the file
echo state\onboarding.json in this folder and double-click this file again.
echo.
echo Stuck? See docs/troubleshooting.md in this folder.
echo.
start "" "https://claude.com/download"
pause
goto :eof

:open_codex
rem -- Codex takes the first message as an argument (codex --help, 0.45.0,
rem -- read 3 Dec 2026). It asks for its own sign-in the first time it runs.
where codex >nul 2>nul
if errorlevel 1 if exist "%USERPROFILE%\.local\bin\codex.exe" set "PATH=%USERPROFILE%\.local\bin;%PATH%"
where codex >nul 2>nul
if errorlevel 1 if exist "%APPDATA%\npm\codex.cmd" set "PATH=%APPDATA%\npm;%PATH%"
where codex >nul 2>nul
if errorlevel 1 goto no_codex
echo Opening Codex in this folder. The first time, Codex asks you to sign in
echo with your own account. Founder OS never sees your password.
echo We have not run Founder OS in Codex ourselves yet. It reads the same
echo files and follows setup step by step, with no slash commands.
echo.
if defined OS_MID (
  codex "continue Founder OS setup where it left off"
) else (
  if defined OS_DONE (
    codex
  ) else (
    if exist "core\identity.md" (
      codex
    ) else (
      if defined OS_CARD (
        codex "Open my saved progress card and help me choose whether to review it or continue setup."
      ) else (
        codex "set up Founder OS"
      )
    )
  )
)
goto :eof

:open_gemini
rem -- Gemini CLI is opened plain and you type the first line yourself: we
rem -- have not run Founder OS in it, so this file passes it nothing unchecked.
where gemini >nul 2>nul
if errorlevel 1 if exist "%USERPROFILE%\.local\bin\gemini.exe" set "PATH=%USERPROFILE%\.local\bin;%PATH%"
where gemini >nul 2>nul
if errorlevel 1 if exist "%APPDATA%\npm\gemini.cmd" set "PATH=%APPDATA%\npm;%PATH%"
where gemini >nul 2>nul
if errorlevel 1 goto no_gemini
echo Opening Gemini CLI in this folder. The first time, it asks you to sign in
echo with your own account. Founder OS never sees your password.
echo We have not run Founder OS in Gemini CLI ourselves yet. It reads the same
echo files and follows setup step by step, with no slash commands.
echo.
if defined OS_MID echo When it opens, type: continue Founder OS setup where it left off
if not defined OS_MID if not defined OS_DONE if not exist "core\identity.md" (
  if defined OS_CARD (
    echo When it opens, type: Open my saved progress card and help me choose whether to review it or continue setup.
  ) else (
    echo When it opens, type: set up Founder OS
  )
)
echo.
  gemini
goto :eof

:no_codex
echo.
echo Codex was not found on this computer. Opening its install page now:
echo   https://developers.openai.com/codex/cli/
echo Install it, then double-click this file again.
echo.
echo Picked the wrong tool? Delete the file state\onboarding.json in this
echo folder and double-click this file again.
echo.
echo Stuck? See docs/troubleshooting.md in this folder.
echo.
start "" "https://developers.openai.com/codex/cli/"
pause
goto :eof

:no_gemini
echo.
echo Gemini CLI was not found on this computer. Opening its page now:
echo   https://github.com/google-gemini/gemini-cli
echo Install it, then double-click this file again.
echo.
echo Picked the wrong tool? Delete the file state\onboarding.json in this
echo folder and double-click this file again.
echo.
echo Stuck? See docs/troubleshooting.md in this folder.
echo.
start "" "https://github.com/google-gemini/gemini-cli"
pause
goto :eof

:find_python
rem -- Python 3.11 or newer, under any of the names it goes by.
set "PY_OK="
python -c "import sys;raise SystemExit(0 if sys.version_info>=(3,11) else 1)" >nul 2>nul
if not errorlevel 1 set "PY_OK=python"
if defined PY_OK goto :eof
python3 -c "import sys;raise SystemExit(0 if sys.version_info>=(3,11) else 1)" >nul 2>nul
if not errorlevel 1 set "PY_OK=python3"
if defined PY_OK goto :eof
py -3 -c "import sys;raise SystemExit(0 if sys.version_info>=(3,11) else 1)" >nul 2>nul
if not errorlevel 1 set "PY_OK=py -3"
if defined PY_OK goto :eof
rem -- A Python installed a moment ago is not on the PATH this window started
rem -- with, so look where it goes and put it on the PATH of this window.
for /d %%P in ("%LOCALAPPDATA%\Programs\Python\Python3*") do call :try_python "%%~fP"
goto :eof

:try_python
if not exist "%~1\python.exe" goto :eof
"%~1\python.exe" -c "import sys;raise SystemExit(0 if sys.version_info>=(3,11) else 1)" >nul 2>nul
if errorlevel 1 goto :eof
set "PATH=%~1;%~1\Scripts;%PATH%"
set "PY_OK=python"
goto :eof
