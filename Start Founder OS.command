#!/usr/bin/env bash
# Start Founder OS - double-click this file to begin (Mac).
#
# What it does: opens your AI tool in this folder (Claude Code, unless you
# pick Codex or Gemini CLI in the first box). On a fresh install it starts
# the setup wizard for you. After that it just opens your OS.
# When a free tool Founder OS uses is missing, it offers to get it for you.
# It installs nothing you did not say yes to and sends nothing anywhere.
#
# First run on a Mac: if macOS blocks this file because it cannot verify the
# developer, open System Settings > Privacy & Security, click Open Anyway, and
# confirm with Open (Apple's current steps, not yet run by us on a real Mac).
# That is macOS being careful with downloaded scripts, not an error here.
# This file is plain text - open it in any editor to read everything it does.

set -u
cd "$(dirname "$0")" || exit 1

# Claude Code installs land in different places depending on how it was
# installed; make sure the common ones are reachable from a double-click.
for p in "$HOME/.local/bin" "/usr/local/bin" "/opt/homebrew/bin" "$HOME/.claude/local"; do
  case ":$PATH:" in
    *":$p:"*) ;;
    *) PATH="$p:$PATH" ;;
  esac
done
export PATH

# The door. On a folder nobody has set up yet, two small boxes ask your name
# and which AI tool you will use (Claude Code, Codex or Gemini CLI). The
# answers go to state/onboarding.json in this folder and nowhere else. No
# password and no key is asked for: you sign in inside the tool, with your own
# account. Cancel either box to close without saving. To pick again, delete state/onboarding.json.
# The boxes are Apple's own (osascript). Not yet run by us on a real Mac.
os_tool=""
answers="state/onboarding.json"
if [ ! -e "$answers" ] && [ ! -s "state/setup-complete.json" ] && [ ! -s "state/setup-progress.json" ] \
   && [ ! -f "core/identity.md" ] && [ ! -s "context/progress-card.md" ] && [ "${FOUNDER_OS_NO_FORM:-}" != "1" ] \
   && [ "$(uname -s)" = "Darwin" ] && command -v osascript >/dev/null 2>&1; then
  # Three ways a box can end: answered, cancelled, or failed to open at all.
  # Apple reports a pressed Cancel as error -128, and a cancelled list as the
  # word false. Anything else is the box itself failing, on a Mac that blocks
  # scripted boxes for example. Cancel closes. A failure must not strand
  # anyone at the door, so it says so and carries on to Claude Code.
  os_state="ok"
  os_name=""
  os_pick=""
  os_picked=""
  os_err="$(mktemp 2>/dev/null || echo "/tmp/founder-os-door.$$")"
  if ! os_name="$(osascript -e 'text returned of (display dialog "What should we call you? You can leave this blank." default answer "" with title "Founder OS" buttons {"Cancel", "Next"} default button "Next")' 2>"$os_err")"; then
    if grep -q -e '-128' -e 'User canceled' "$os_err" 2>/dev/null; then os_state="cancel"; else os_state="failed"; fi
  fi
  if [ "$os_state" = "ok" ]; then
    if os_pick="$(osascript -e 'choose from list {"Claude Code - standard setup", "Codex - step by step, not yet run by us", "Gemini CLI - step by step, not yet run by us"} with title "Founder OS" with prompt "Choose a tool. OK saves your name, tool and the date in state/onboarding.json in this folder. Cancel closes without saving." default items {"Claude Code - standard setup"}' 2>"$os_err")"; then
      if [ "$os_pick" = "false" ]; then os_state="cancel"; fi
    else
      if grep -q -e '-128' -e 'User canceled' "$os_err" 2>/dev/null; then os_state="cancel"; else os_state="failed"; fi
    fi
  fi
  rm -f "$os_err"
  if [ "$os_state" = "cancel" ]; then
    echo ""
    echo "Closed without saving. Double-click Start Founder OS again when you are ready."
    exit 0
  fi
  if [ "$os_state" = "ok" ]; then
    case "$os_pick" in
      Claude*) os_picked="claude" ;;
      Codex*) os_picked="codex" ;;
      Gemini*) os_picked="gemini" ;;
      *) os_state="failed" ;;
    esac
  fi
  if [ -n "$os_picked" ]; then
    # The name goes into a line of JSON, so quotes, backslashes and control
    # characters are taken out of it first.
    clean_name="$(printf '%s' "$os_name" | tr -d '"\\' | tr '\n\r\t' '   ' | tr -d '[:cntrl:]' | cut -c1-80)"
    if ! { mkdir -p state && printf '{"name":"%s","tool":"%s","answered":"%s"}' "$clean_name" "$os_picked" "$(date +%Y-%m-%d)" > "$answers"; } 2>/dev/null; then
      os_state="failed"
    fi
  fi
  if [ "$os_state" = "failed" ]; then
    echo ""
    echo "The first box did not finish, so this is opening Claude Code, the standard route."
    echo ""
  fi
fi
# The boxes write the tool as "tool":"codex" with no spaces. A file edited by
# hand into another shape reads as Claude Code, the full route.
if [ -s "$answers" ]; then
  case "$(cat "$answers")" in
    *'"tool":"codex"'*) os_tool="codex" ;;
    *'"tool":"gemini"'*) os_tool="gemini" ;;
  esac
fi

# The free tools: Python runs the Founder OS scripts, and ffmpeg and
# faster-whisper make video clips. One box offers what is missing. It comes up
# again only while something is missing that you have not said no to:
# state/tools-offer.json keeps your answer, and "settled" in it means there is
# nothing left to ask. This sits before the search for your AI tool, so someone
# who uses the desktop app is offered them too.
#
# On a Mac without Apple's developer tools, /usr/bin/python3 is not Python. It
# is a stand-in that opens Apple's "install the command line developer tools"
# window the moment anything runs it. So on a Mac the /usr/bin copies are tried
# only when xcode-select reports the tools are installed.
mac_no_dev_tools=""
if [ "$(uname -s)" = "Darwin" ] && ! xcode-select -p >/dev/null 2>&1; then
  mac_no_dev_tools="1"
fi
find_python() {
  py_ok=""
  hash -r 2>/dev/null || true
  for py in python3 python; do
    py_path="$(command -v "$py" 2>/dev/null)" || continue
    case "$py_path" in
      /usr/bin/*) [ -z "$mac_no_dev_tools" ] || continue ;;
    esac
    if "$py_path" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)' >/dev/null 2>&1; then
      py_ok="1"
      return 0
    fi
  done
}
find_python
if [ -f "scripts/get-tools.sh" ] && [ "${FOUNDER_OS_NO_FORM:-}" != "1" ] \
   && { [ -z "$py_ok" ] || ! grep -q '"settled":true' "state/tools-offer.json" 2>/dev/null; }; then
  echo "Looking for the free tools Founder OS uses."
  bash "scripts/get-tools.sh" ask
  find_python
  echo ""
fi
if [ -z "$py_ok" ]; then
  echo "One heads-up: Python 3.11 or newer was not found on this machine."
  echo "Founder OS scripts need it. To be offered it again, delete the file"
  echo "state/tools-offer.json in this folder and double-click this file again."
  echo "Or get it yourself, free: https://www.python.org/downloads/"
  if [ -n "$mac_no_dev_tools" ]; then
    echo "If macOS offers to install developer tools instead, you can say no."
    echo "Founder OS does not need them."
  fi
  echo "You can continue now - the setup wizard will remind you before it starts."
  echo ""
fi

if [ -n "$py_ok" ] && [ -f state/release-notices.json ] && [ -f scripts/release_check.py ]; then
  "$py_path" scripts/release_check.py on-open 2>/dev/null || true
fi

tool_name=""
tool_page=""
if [ "$os_tool" = "codex" ]; then
  tool_name="Codex"
  tool_page="https://developers.openai.com/codex/cli/"
elif [ "$os_tool" = "gemini" ]; then
  tool_name="Gemini CLI"
  tool_page="https://github.com/google-gemini/gemini-cli"
fi

if [ -n "$os_tool" ] && ! command -v "$os_tool" >/dev/null 2>&1; then
  echo ""
  echo "$tool_name was not found on this Mac. Opening its page now:"
  echo "  $tool_page"
  echo "Install it, then double-click this file again."
  echo ""
  echo "Picked the wrong tool? Delete the file state/onboarding.json in this"
  echo "folder and double-click this file again."
  echo ""
  echo "Stuck? See docs/troubleshooting.md in this folder."
  echo ""
  open "$tool_page" 2>/dev/null || true
  read -r -p "Press Enter to close this window..."
  exit 1
fi

if [ -z "$os_tool" ] && ! command -v claude >/dev/null 2>&1; then
  # The desktop-app route below follows Anthropic's docs: the app includes
  # Claude Code but does not add the claude command to PATH, so this file
  # cannot open it. Not yet watched on a fresh install.
  echo ""
  echo "The Claude Code terminal tool was not found on this Mac."
  echo "Founder OS runs inside Claude Code, which needs a paid Claude plan"
  echo "(Pro, Max, Team or Enterprise). It is not free."
  echo ""
  echo "No terminal needed - use the Claude desktop app. Its download page opens now."
  echo "Close that page if you already have the app."
  echo "  1. Install it and sign in with your Claude account"
  echo "  2. Open the Code tab, click the folder control under the prompt box, and pick this folder:"
  echo "     $(pwd)"
  echo "  3. Type: set up Founder OS"
  echo ""
  echo "Prefer the terminal? Install Claude Code from"
  echo "  https://code.claude.com/docs/en/quickstart"
  echo "then double-click this file again."
  echo ""
  echo "Picked Claude Code by mistake in the first box? Delete the file"
  echo "state/onboarding.json in this folder and double-click this file again."
  echo ""
  echo "Stuck? See docs/troubleshooting.md in this folder."
  echo ""
  open "https://claude.com/download" 2>/dev/null || true
  read -r -p "Press Enter to close this window..."
  exit 1
fi

# A finished OS opens. An interrupted setup resumes where it stopped. A fresh
# install starts the wizard. The completion marker is written by setup only
# after its final health check, so an identity file alone is no longer read as
# "setup finished" - it lands five phases early. An install set up before the
# markers existed has identity and neither marker; it opens normally, exactly
# as it always has.
# -s, not -f: a marker counts only if it actually holds a record. A zero-byte
# file is a write that failed, and reading one as proof let a truncated
# completion marker suppress setup on an install that had never finished it.
# Progress is read FIRST, and beats a completion marker sitting beside it.
# Finishing setup deletes the progress marker, so the two never coexist in a
# healthy install; when they do, the last thing that happened was a setup that
# started and did not finish. Resuming that is recoverable. Opening silently,
# which is what completion-wins did, is the exact failure these markers exist
# to end.
if [ -n "$os_tool" ]; then
  echo "Opening $tool_name in this folder. The first time, it asks you to sign in"
  echo "with your own account. Founder OS never sees your password."
  echo "We have not run Founder OS in $tool_name ourselves yet. It reads the same"
  echo "files and follows setup step by step, with no slash commands."
  echo ""
fi
if [ "$os_tool" = "codex" ]; then
  # Codex takes the first message as an argument (codex --help, 0.45.0, read
  # 3 Dec 2026).
  if [ -s "state/setup-progress.json" ]; then
    exec codex "continue Founder OS setup where it left off"
  elif [ -s "state/setup-complete.json" ] || [ -f "core/identity.md" ]; then
    exec codex
  elif [ -s "context/progress-card.md" ]; then
    exec codex "Open my saved progress card and help me choose whether to review it or continue setup."
  else
    exec codex "set up Founder OS"
  fi
fi
if [ "$os_tool" = "gemini" ]; then
  # Gemini CLI is opened plain and you type the first line yourself: we have
  # not run Founder OS in it, so this file passes it nothing unchecked.
  if [ -s "state/setup-progress.json" ]; then
    echo "When it opens, type: continue Founder OS setup where it left off"
  elif [ ! -s "state/setup-complete.json" ] && [ ! -f "core/identity.md" ]; then
    if [ -s "context/progress-card.md" ]; then
      echo "When it opens, type: Open my saved progress card and help me choose whether to review it or continue setup."
    else
      echo "When it opens, type: set up Founder OS"
    fi
  fi
  echo ""
  exec gemini
fi
if [ -s "state/setup-progress.json" ]; then
  exec claude "continue Founder OS setup where it left off"
elif [ -s "state/setup-complete.json" ]; then
  exec claude
elif [ -f "core/identity.md" ]; then
  exec claude
elif [ -s "context/progress-card.md" ]; then
  exec claude "Open my saved progress card and help me choose whether to review it or continue setup."
else
  exec claude "set up Founder OS"
fi
