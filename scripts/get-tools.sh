#!/usr/bin/env bash
# Founder OS - gets the free tools it uses, after you say yes (Mac).
#
# Three tools: Python, which runs the Founder OS scripts, and two for video
# clips: ffmpeg, which cuts them, and faster-whisper, which writes captions.
# "Start Founder OS.command" runs this to offer what is missing, in one box.
#
# What to know on a Mac:
#   - Python comes from python.org. This file downloads it, checks it against
#     the checksum in tools.json, and opens it in Apple's own installer. That
#     installer asks for your Mac password. Founder OS never sees it.
#   - ffmpeg comes through Homebrew, and only when Homebrew is already here.
#     ffmpeg.org links to no ready-made build for Macs with an Apple chip.
#   - faster-whisper needs a Mac with an Apple chip.
# It gets nothing you did not say yes to and sends nothing about you anywhere.
# This file is plain text. The box is Apple's own (osascript). Not yet run by
# us on a real Mac.
#
# Ways to run it:
#   bash scripts/get-tools.sh check                      what is here
#   bash scripts/get-tools.sh ask                        offer what is missing
#   bash scripts/get-tools.sh get python ffmpeg words    get these
#   bash scripts/get-tools.sh said-no ffmpeg words       remember a no
#   FOUNDER_OS_NO_FORM=1                                 ask does nothing at all
#
# Your answer is kept in state/tools-offer.json in this folder. Delete that
# file to be asked again.
#
# Exit codes: 0 done or nothing to do, 1 something did not arrive, 2 the
# command was not understood. The start file opens Founder OS after any.

set -u
here="$(cd "$(dirname "$0")" && pwd)" || exit 1
root="$(dirname "$here")"
offer="$root/state/tools-offer.json"
tools_home="${FOUNDER_OS_TOOLS_HOME:-$HOME/.founder-os/tools}"
pretend=",${FOUNDER_OS_TOOLS_PRETEND_MISSING:-},"

# One line of tools.json. It keeps one key a line so this can read it without Python.
value() {
  tr -d '\r' < "$here/tools.json" | sed -n "s/^ *\"$1\": \"\{0,1\}\([^\",]*\)\"\{0,1\},*\$/\1/p" | head -n 1
}
mb() { echo $(( ($1 + 500000) / 1000000 )); }

new_enough() {
  "$1" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)' >/dev/null 2>&1
}

find_python() {
  case "$pretend" in *,python,*) return 1 ;; esac
  local py path no_dev_tools=""
  # Without Apple's developer tools, /usr/bin/python3 is a stand-in that opens
  # a window when run. The start file explains this in full.
  if [ "$(uname -s)" = "Darwin" ] && ! xcode-select -p >/dev/null 2>&1; then no_dev_tools="1"; fi
  for py in python3 python; do
    path="$(command -v "$py" 2>/dev/null)" || continue
    case "$path" in /usr/bin/*) [ -z "$no_dev_tools" ] || continue ;; esac
    if new_enough "$path"; then echo "$path"; return 0; fi
  done
  for path in /Library/Frameworks/Python.framework/Versions/3.*/bin/python3; do
    if [ -x "$path" ] && new_enough "$path"; then echo "$path"; return 0; fi
  done
  return 1
}

# Lines of "have tool", "missing tool" or "cannot tool why".
facts() {
  local py
  if py="$(find_python)"; then
    "$py" -B "$here/get_tools.py" check --machine 2>/dev/null | sed -n 's/^##//p'
    return
  fi
  echo "missing python"
  # get_tools.py cannot look without Python, so only the plain cases are known.
  if [ "$(uname -s)" != "Darwin" ]; then return; fi
  if command -v ffmpeg >/dev/null 2>&1 && [ "${pretend#*,ffmpeg,}" = "$pretend" ]; then echo "have ffmpeg"
  elif command -v brew >/dev/null 2>&1 || [ -x /opt/homebrew/bin/brew ] || [ -x /usr/local/bin/brew ]; then echo "missing ffmpeg"
  else echo "cannot ffmpeg Homebrew is not on this Mac."; fi
  if [ "$(uname -m)" = "arm64" ]; then echo "missing words"; else echo "cannot words It needs an Apple chip."; fi
}

said_no() {
  # The names between the brackets of "said_no":[...]
  [ -s "$offer" ] || return 0
  sed -n 's/.*"said_no":\[\([^]]*\)\].*/\1/p' "$offer" | tr -d '"' | tr ',' ' '
}

has() { case " $2 " in *" $1 "*) return 0 ;; esac; return 1; }

# settled means nothing is left to ask, so the start file stops looking.
save_offer() {
  local no="" tool left settled=true
  for tool in python ffmpeg words; do
    if has "$tool" "$1"; then no="$no,\"$tool\""; fi
  done
  left="$(facts | sed -n 's/^missing //p')"
  for tool in $left; do has "$tool" "$1" || settled=false; done
  if ! { mkdir -p "$root/state" && printf '{"settled":%s,"said_no":[%s],"asked":"%s"}' \
      "$settled" "${no#,}" "$(date +%Y-%m-%d)" > "$offer"; } 2>/dev/null; then
    echo "Could not save your answer to state/tools-offer.json, so you will be asked again."
  fi
}

get_python() {
  local url sha size pack part tries=0 got
  url="$(value python_mac_url)"; sha="$(value python_mac_sha256)"; size="$(value python_mac_bytes)"
  pack="$tools_home/downloads/${url##*/}"; part="$pack.part"
  # Tests point the address somewhere else. The checksum never moves with it.
  if [ -n "${FOUNDER_OS_TOOLS_FROM:-}" ]; then url="${FOUNDER_OS_TOOLS_FROM%/}/${url##*/}"; fi
  mkdir -p "$tools_home/downloads" || return 1
  echo "Getting Python from python.org, about $(mb "$size") MB."
  while :; do
    got="$(wc -c < "$part" 2>/dev/null | tr -d ' ')"
    if [ "${got:-0}" -ge "$size" ]; then break; fi
    if curl -fL -# --connect-timeout 20 --speed-time 30 --speed-limit 1000 -C - -o "$part" "$url"; then break; fi
    tries=$((tries + 1))
    if [ "$tries" -ge 6 ]; then
      echo "Python did not arrive. The download did not finish. Check the internet connection and try again."
      return 1
    fi
    sleep "$tries"
  done
  if [ "$(shasum -a 256 < "$part" 2>/dev/null | cut -d ' ' -f 1)" != "$sha" ]; then
    rm -f "$part"
    echo "Python did not arrive. The file that came is not the one Founder OS checked, so it was deleted and nothing in it ran."
    return 1
  fi
  mv -f "$part" "$pack" || return 1
  echo "Apple's own installer opens now. It asks for your Mac password, because Python"
  echo "goes in for everyone who uses this Mac. Founder OS never sees that password."
  echo "Close the installer when it says it is finished, and this carries on."
  open -W "$pack"
  if ! find_python >/dev/null; then
    echo "Python did not arrive. Its installer closed before it finished. The file is still here:"
    echo "  $pack"
    return 1
  fi
  rm -f "$pack"
  echo "Python is ready."
}

get_tools() {
  local tool py rest="" good=0
  for tool in "$@"; do
    case "$tool" in
      python) if find_python >/dev/null; then echo "Python was already here."; else get_python || good=1; fi ;;
      ffmpeg|words) rest="$rest $tool" ;;
      *) echo "Unknown tool '$tool'. Use python, ffmpeg or words." >&2; exit 2 ;;
    esac
  done
  [ -n "$rest" ] || return "$good"
  if ! py="$(find_python)"; then
    echo "The video tools need Python first, and Python is not here."
    return 1
  fi
  # $rest is a list of known words, so it is split on purpose.
  # shellcheck disable=SC2086
  "$py" -B "$here/get_tools.py" get $rest || good=1
  return "$good"
}

ask() {
  local before missing offered="" tool items="" picked list chosen=""
  [ "${FOUNDER_OS_NO_FORM:-}" != "1" ] || return 0
  [ "$(uname -s)" = "Darwin" ] && command -v osascript >/dev/null 2>&1 || return 0
  before="$(said_no)"
  missing="$(facts | sed -n 's/^missing //p')"
  for tool in $missing; do has "$tool" "$before" || offered="$offered $tool"; done
  if [ -z "$offered" ]; then save_offer "$before"; return 0; fi
  for tool in $offered; do
    case "$tool" in
      python) items="$items, \"Python - runs the Founder OS scripts. About $(mb "$(value python_mac_bytes)") MB. Asks for your Mac password\"" ;;
      ffmpeg) items="$items, \"ffmpeg - cuts and joins video clips. Through Homebrew (size varies)\"" ;;
      words) items="$items, \"faster-whisper - writes captions. About $(mb "$(value words_mac_bytes)") MB, and $(mb "$(value words_model_bytes)") MB more the first time\"" ;;
    esac
  done
  list="{${items#, }}"
  # A box that fails to open answers nothing, so it is offered again next time.
  if ! picked="$(osascript -e "choose from list $list with title \"Founder OS\" with prompt \"Free tools Founder OS uses that are not on this Mac yet. Select Python too if it is listed and you want video tools. Skip gets nothing and does not ask again.\" OK button name \"Get these\" cancel button name \"Skip\" with multiple selections allowed" 2>/dev/null)"; then
    return 0
  fi
  case "$picked" in *"Python - "*) chosen="$chosen python" ;; esac
  case "$picked" in *"ffmpeg - "*) chosen="$chosen ffmpeg" ;; esac
  case "$picked" in *"faster-whisper - "*) chosen="$chosen words" ;; esac
  local good=0 no="$before"
  if [ -n "$chosen" ]; then
    # shellcheck disable=SC2086
    get_tools $chosen || good=1
  fi
  for tool in $offered; do has "$tool" "$chosen" || no="$no $tool"; done
  save_offer "$no"
  if [ "$good" -ne 0 ]; then
    echo ""
    echo "Founder OS works without it and opens now. It offers this again the next time you open it."
    read -r -p "Press Enter to carry on..." _ || true
  fi
  return "$good"
}

case "${1:-}" in
  check) facts ;;
  ask) ask ;;
  get)
    shift
    if [ "$#" -eq 0 ]; then echo "Say which: python, ffmpeg or words." >&2; exit 2; fi
    get_tools "$@"; result=$?
    save_offer "$(said_no)"
    exit "$result" ;;
  said-no) shift; save_offer "$(said_no) $*" ;;
  *) echo "Say what to do: check, ask, or get python ffmpeg words" >&2; exit 2 ;;
esac
