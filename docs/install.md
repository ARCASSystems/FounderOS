# Install paths

For a first buyer action with your own assistant, start with [your first 30 minutes](first-month.md). Chat works without installing anything. With folder access and Python, try the local guide in [founder work](founder-work.md). The installation routes below describe the Claude Code wizard.

Four ways to install FounderOS, plus Cowork as a companion once one of them is in place. The download (Path 0) needs no Git and no terminal and comes first. Pick whichever matches how you work. None of them lock you in - if you outgrow one path, you can move to another without losing your data.

**Updating a folder with custom skills?** The local refresh compares native copies with the fingerprints it previously saved in `state/skills-copies.json`. For an old list of names it checks each listed folder against the original v1.59.0 release. It leaves changed, unlisted and unverified folders alone. A warning means your native copy may still use older instructions. Compare the named folder in `.claude/skills/` with its source in `skills/`. Keep your version, or after reviewing the differences move it to a safe location and run `python scripts/skills_sync.py --apply` again to install a new managed copy. Ask before moving any founder files. Verified previous copies move to `state/skill-backups/`. To recover one, preserve the current folder first, then copy the chosen backup into the original location and review the changes.

**Stuck?** Start with [troubleshooting.md](troubleshooting.md). It lists what you might see (Python not found, a blocked Start file, an unknown command, a setup that stopped halfway) and what to do about each.

**Not comfortable in a terminal?** Use Path 0 (the download) or Path A (Claude Code plugin). Both run without a single terminal command.

If you are still stuck, email `solutions@arcassystems.com` with the path you tried and the error you hit.

---

## Path 0 - Download (no Git or terminal required)

One file, a double-click, and a few clicks. The gentlest path there is.

**Best for:** Anyone who wants to own the system with nothing new installed beyond Python. Anyone who does not have git and does not want to think about it.

**Requirements:** Claude Code with a paid Claude plan (Pro, Max, Team or Enterprise - it does not run on the free plan), and Python 3.11+. The Windows installer offers Python when it is missing, with the box already ticked. On a Mac the start file offers it. Neither installs Claude Code. The setup wizard asks one question first (are you 18 or over), then checks Python before the interview starts, and offers to get it if it is missing. After Python goes in, close Claude Code completely and open the folder again: an app that was already open cannot see a program installed after it started.

**What to download:**

- **Windows:** [FounderOS-Setup.exe](https://github.com/ARCASSystems/FounderOS/releases/latest/download/FounderOS-Setup.exe), the installer.
- **Mac:** [FounderOS.pkg](https://github.com/ARCASSystems/FounderOS/releases/latest/download/FounderOS.pkg), the installer package.
- **Linux, or when an installer will not run:** [FounderOS.zip](https://github.com/ARCASSystems/FounderOS/releases/latest/download/FounderOS.zip), the same folder as a ZIP.

All three give you the same **Founder OS** folder. Where these docs say a ZIP install, they mean any of the three: the folder works the same way, with no git until you turn version history on.

Both installers are new and not signed yet, so your computer warns you before it runs them. The steps below follow Microsoft's and Apple's documentation. We have not seen these warnings on these two files ourselves.

**Steps on Windows:**

1. Download the installer. Your browser may say the file is not commonly downloaded. Choose **Keep** (in Edge: the three dots next to the file, **Keep**, then **Keep anyway**).
2. Double-click it. Windows shows "Windows protected your PC": click **More info**, then **Run anyway**. If Windows says Smart App Control blocked it, there is no Run anyway button. Use the ZIP and the desktop-app route below instead.
3. Click through. The folder goes to `C:\Users`, inside your own user folder, and you can pick another place. The installer writes only into an empty or new folder, never into one that already has files in it, and never into a network folder whose path starts with `\\`. It needs no administrator password.
4. When a free tool is missing, one page of tick boxes offers it. See [The free tools](#the-free-tools-python-ffmpeg-and-faster-whisper) below. Only Python starts ticked. Choose what you need, click **Next**, review the extra download and click **Install**.
5. Leave **Open Founder OS now** ticked and click **Finish**. The first window opens (the last step below). A **Founder OS** shortcut is on your Desktop and in the Start menu for next time.

**Steps on a Mac:**

1. Download the package and double-click it. macOS says it cannot check the package and will not open it. Open System Settings, then **Privacy & Security**, scroll down, click **Open Anyway**, and confirm with **Open**.
2. Click through. The package installs for you only, into your home folder, in a folder called **Founder OS**. It asks for no administrator password. If your home folder already has a Founder OS folder, it stops and changes nothing.
3. Open the folder: in Finder, click **Go** in the menu bar, then **Home** (or press Shift-Command-H). Open **Founder OS** and double-click **Start Founder OS** (the last step below).

Not yet run by us on a real Mac: the package's double-click, its warning, and the Start file's boxes. GitHub's Mac machines build the package and install it with nobody at the keyboard on every change, then check what landed. A person double-clicking is a different path, and nobody has taken it yet.

**Steps with the ZIP (Linux, or a blocked installer):**

1. Download the ZIP.
2. Right-click the file and choose **Extract All** (Windows) or double-click it (Mac). On Linux, use your file manager or `unzip`. Windows puts a folder inside a folder - open the inner one, called **Founder OS**, the one that contains `CLAUDE.md`. Move it wherever you keep your work. It is already named, so there is nothing to rename.

**Last step, on every route:** open the folder in Claude Code and say **"set up Founder OS"**. Two ways in:
   - **No terminal - the Claude desktop app.** Download it from [claude.com/download](https://claude.com/download), sign in, open the **Code** tab, click the folder control under the prompt box, and pick the Founder OS folder. After the Windows installer, it is in `C:\Users`, inside your own user folder. After the Mac package, it is in your home folder. The desktop app includes Claude Code, so nothing else is installed. This route follows Anthropic's docs, and we have not yet watched a fresh install run it.
   - **With the Claude Code terminal tool.** Double-click **Start Founder OS** (the file ending `.bat` on Windows, the one ending `.command` on a Mac). The first time, a small window asks two things: your name, and which AI tool you will use. Claude Code in the terminal is the standard setup route. Codex and Gemini CLI are optional and unverified for a full setup. After setup, the same double-click just opens your OS - it is the standing front door, not a one-time installer.
     - **What the window keeps.** Start saves the optional name, tool and date to `state/onboarding.json` in this folder. It asks for no password and no key. You sign in inside the tool, with your own account, and the tool keeps that sign-in, not Founder OS. Cancel or close the picker to exit without saving or opening a tool.
     - **Picking again.** Delete `state/onboarding.json` and double-click the start file.
     - **A key instead of a subscription.** Each tool asks for it at its own sign-in. Keys for the things you connect later (a messaging bot, a voice service) go in the `.env` file in this folder, which you type into yourself. Never paste a key into the chat.
     - **Not yet run by us:** the Mac boxes on a real Mac, and setup inside Codex or Gemini CLI. On Windows the routes the start file takes are covered by tests, with the window itself replaced by a stand-in, and the window has been drawn and checked. Nobody has clicked through it on a fresh laptop yet. The Mac file's own logic runs on a real Mac in our checks, with a stand-in answering in place of Apple's boxes.

### The free tools: Python, ffmpeg and faster-whisper

Founder OS can get three free tools for you. It offers only the ones that are missing, and gets nothing you did not say yes to.

| Tool | What it is for | Windows download | Where it comes from |
|---|---|---|---|
| Python | Runs the Founder OS scripts. You need this one. | About 33 MB | python.org |
| ffmpeg | Cuts and joins video clips | About 119 MB | The builder ffmpeg.org links to, on GitHub |
| faster-whisper | Writes down what you say, so clips follow your words and carry captions | About 87 MB, and about 486 MB more the first time you make captions | PyPI, then Hugging Face for the speech model |

- **Plan the download.** See [sizes and update notices](updates.md). Video is optional. On Mac select each tool you want.
- **Where you are asked.** The Windows installer has a page of tick boxes. After that, and on a Mac, the start file opens one window when something is missing. Setup and "update Founder OS" ask too.
- **What is checked.** `scripts/tools.json` lists checksums for Python and Windows ffmpeg and package hashes for the caption tool. Homebrew manages its own downloads. The speech model downloads separately on first use.
- **Where they go.** On Windows, Python installs for your user and adds itself to PATH. The helper puts Windows ffmpeg and the caption packages under `.founder-os/tools` in your home folder. On Mac, Homebrew manages ffmpeg separately. The speech model can use a separate cache.
- **If an optional download fails,** keep the Founder OS folder. Retry the missing tool from the launcher. Local scripts need Python, and video work needs its own tools.
- **If you said no and want to be asked again,** delete `state/tools-offer.json` in your Founder OS folder and double-click the start file. For the video tools you can also ask Founder OS for a clip.
- **Captions on some Windows computers** need one more thing, Microsoft's free Visual C++ runtime. Many computers already have it. When yours does not, Founder OS says so and gives you Microsoft's address. That one asks for an administrator's yes.
- **On a Mac** Python comes in Apple's own installer, about 75 MB, which asks for your Mac password. ffmpeg comes through [Homebrew](https://brew.sh) and only when Homebrew is already there. faster-whisper needs a Mac with an Apple chip. Not yet run by us on a real Mac by hand.
- **On Linux** your own package tool brings Python and ffmpeg. faster-whisper comes with `python3 scripts/get_tools.py get words`.

First-run notes, so nothing surprises you:

- **The ZIP on Windows:** the Start file may show "Windows protected your PC", because it came in a download. Click **More info**, then **Run anyway**. The file is plain text: right-click it and choose Edit to read everything it does before running, if you like. If Windows says Smart App Control blocked it, there is no Run anyway button: use the desktop-app route above instead.
- **Run it from the extracted folder, not from inside the ZIP.** Windows can show a ZIP like a folder, but a file opened from inside it runs from a temporary copy and nothing saves. The Start file stops and says so if you try.
- **Mac**: the first double-click on Start Founder OS may be blocked, because macOS blocks downloads it cannot verify. If it is, open System Settings, then **Privacy & Security**, scroll down, click **Open Anyway**, and confirm with **Open**. Those are Apple's current steps for blocked downloads. We have not yet run the start file on a real Mac.
- **If the Claude Code terminal tool is not installed**, the start file says so, explains the desktop-app route, and opens the Claude download page - nothing breaks. The desktop app does not add the terminal tool, so if you only have the app, open the folder from its Code tab instead of double-clicking.
- **Prefer no scripts?** The spoken way works identically: open the folder in Claude Code and say **"set up Founder OS"** (or run `/setup`).
- **The folder icon** should appear on Windows straight away after the installer, which marks the folder for it as it installs. We have not yet seen that on a fresh install. On the ZIP route it appears the first time you double-click **Start Founder OS**: Windows only reads a folder's icon setting once the folder is marked as customised, and extracting a ZIP does not mark it, so the launcher does it. On a Mac, run `bash scripts/set_folder_icon.sh` from the folder once if you want the same thing (it ships with the ZIP, the Mac package and the clone, the routes that give you a folder to brand); it needs Xcode Command Line Tools and says so plainly if they are missing. Either way it is cosmetic. Nothing about the OS depends on it.

Commands use bare names on this path (`/setup`, `/today`), same as the git-clone path.

**Already have notes?** If you keep an Obsidian vault or a folder of markdown, setup can move the OS in next to your notes instead of starting a fresh folder - your existing files are never touched, and the wizard asks before anything that would collide. Say "set up Founder OS inside my vault". Full picture, including what your old notes can and cannot do afterwards, in [adopt-existing-notes.md](adopt-existing-notes.md).

**Updates:** open your Founder OS folder and say "update Founder OS" (or run `/update`). The OS downloads the newest version itself, refreshes only its own engine files (skills, commands, scripts, docs), and never touches your data. You approve before anything is applied. Running a newer installer does not update you. It stops at a folder that already holds Founder OS, and anywhere else it makes a second, empty Founder OS. Do not download a new ZIP and extract it over your folder: that replaces your personal CLAUDE.md, rules and settings. More in [Updating, and what stays yours](#updating-and-what-stays-yours).

**Version history on this path:** off at first, by design - there is no git on the machine yet. You are still covered: the OS snapshots every file it touches, every session, and `/changes` shows exactly what changed with a one-command restore per file. When you want full history ("undo to before this morning", a complete timeline), say **"own my history"** - with your yes, the OS installs git itself, turns the folder into a repository, and wires the privacy guard. You never type a git command. This is the recommended steady state: once git is on, updates flow through it instead of ZIP re-downloads, and git maintains itself - the download was the door, not the destination.

**Pros**
- No Git, no curl, no terminal, nothing to extract on Windows or a Mac.
- The folder is yours from the first second - plain markdown, no hidden state.
- Updates and version history are both one sentence away, handled for you.

**Cons**
- The installers are not signed yet, so Windows and macOS warn you before they run.
- Version history starts off until you graduate it on (session snapshots cover you meanwhile).
- Slash commands use bare names (`/setup`), not the `/founder-os:` namespace.

**Verify the install:** Say "verify the OS" (or run `/verify`).

---

## Path A - Claude Code plugin (no terminal, cleanest)

Two commands, typed inside Claude Code. No terminal needed. Cleanest first-run experience. Updates are manual unless you turn auto-update on (see Pros).

**Best for:** Anyone not comfortable in a terminal, and anyone with a Claude Pro or Max plan who already uses Claude Code.

**Steps:**

```
/plugin marketplace add ARCASSystems/FounderOS
/plugin install founder-os@founder-os-marketplace
```

If `/founder-os:setup` is not recognised after install, run `/reload-plugins` (or restart Claude Code) so the plugin namespace activates, then try again.

**Pros**
- Two commands and you are set up, with no terminal install step.
- Updates are one click, but manual by default: Claude Code leaves auto-update off for third-party marketplaces like this one. Update from `/plugin` (Installed tab, Update now), or turn auto-update on once (`/plugin`, Marketplaces tab, Enable auto-update).
- Slash commands register automatically and are available in every project you open.

**Cons**
- Requires Claude Code with a paid Claude plan.
- Plugin marketplace behaviour can vary by Claude Code version. If the install does not work, fall back to Path B or Path E.

**Verifying it worked:** Open `/plugin` and check the Installed tab. You should see `founder-os` listed. Then `/founder-os:setup` should appear in the slash command palette. If the command is missing, run `/reload-plugins` first.

**How hooks fire on Path A.** The plugin registers the slash commands. It does not register hooks - the setup wizard does, by writing a `.claude/settings.json` into the OS folder it builds for you. So the session brief, the revenue check, and the auto-save fire when you open Claude Code in your OS folder, and nowhere else. That is deliberate rather than a gap: every one of them reads your OS files, and firing them inside an unrelated project would be noise at best.

**What each update refreshes on Path A.** Updating the plugin from `/plugin` refreshes the skills and commands. It does not reach into your OS folder, where setup copied the scripts and hooks the session brief and saves run on. To refresh those too, open your OS folder in Claude Code and say "update Founder OS". Do both when a new version comes out.

**Where your files live.** The plugin is the engine - it installs under `~/.claude/plugins/` where Claude Code manages it, updates from `/plugin` (manual unless you turn auto-update on), and you never have to open it. When you run setup, it builds your actual OS in a folder you own (default `~/founder-os/`): priorities, decisions, brain log, the lot. That folder is plain markdown and yours to keep, back up, or fork. If you ever remove the plugin, your OS folder stays exactly where it is. Engine and data are separate on purpose: the engine is swappable, your files are not.

**Verify the install:** Say "verify the OS" (or run `/founder-os:verify`).

---

## Path E - One-line curl (fastest if you live in a terminal)

One command. Works on macOS, Linux, and git-bash on Windows.

**Best for:** Anyone comfortable in a terminal who wants the fastest path to a working install.

**Requirements:** bash, git, and Python 3.11+.

**Steps:**

```bash
curl -fsSL https://raw.githubusercontent.com/ARCASSystems/FounderOS/main/install.sh | bash
```

The installer:

1. Checks that bash, git, and Python 3.11+ are present. If any are missing, it prints install instructions for that specific tool and exits.
2. Clones FounderOS to `~/founder-os/` (override with `--target <path>`). This is one folder you own - your data, the hooks, and the commands all live together. It is a plain git repo: back it up, move it, fork it. Nothing phones home.
3. Prints a one-screen confirmation with the next step (`cd` into `~/founder-os`, open Claude Code, say "set up Founder OS"). Hooks register through the `.claude/settings.json` inside that folder - see "How hooks fire on Path E" below.

If FounderOS is already installed, the installer changes nothing. It prints the version it found and tells you to open that folder in Claude Code and say "update Founder OS". The update command is the route that keeps your own files and your edits to `CLAUDE.md`, `rules/` and settings. (Installs from before v1.37 that still live at `~/.claude/plugins/founder-os` are detected and kept in place, so you are never left with two copies.)

**How hooks fire on Path E.** Claude Code discovers hooks through a `.claude/settings.json` file in the working directory. The curl install lands one inside `~/founder-os/`, so the SessionStart brief and Stop revenue-check fire when you open Claude Code IN your OS folder. If you open Claude Code in a different project folder, those hooks do not fire there. Adding the plugin (Path A) does not change that - the plugin carries the slash commands, not the hooks. Hooks are read from the folder you open, on every path, by design: they all read your OS files.

**Pros**
- One command, no decisions.
- Works whether or not you have the Claude Code plugin marketplace.
- Updates through the same "update Founder OS" as every path.

**Cons**
- Requires bash. On Windows, install git-bash first.
- The install script requires internet access for the initial clone.
- Hooks fire only when Claude Code is opened in the cloned folder. That is true on every install path.

**Verify the install:** Say "verify the OS" (or run `/verify`). This path clones the repo, so commands use bare names, not the `/founder-os:` namespace.

---

## Path B - Manual git clone (most reliable)

Standard git workflow. Works regardless of plugin system state.

**Best for:** Anyone who wants full control of the local copy, anyone whose plugin install on Path A failed, anyone running on a Claude Code version where the plugin marketplace is flaky.

**Mac, Linux, or git-bash on Windows:**

```bash
git clone --depth 1 https://github.com/ARCASSystems/FounderOS.git ~/founder-os
cd ~/founder-os
```

**PowerShell on Windows:**

```powershell
git clone --depth 1 https://github.com/ARCASSystems/FounderOS.git "$HOME\founder-os"
cd "$HOME\founder-os"
```

Open Claude Code in that folder, then say "set up Founder OS" (or run `/setup`).

> **Note:** Commands in the manual clone path use bare names (`/setup`, `/today`, `/verify`, etc.) because the plugin namespace is not active. The plugin install path (Path A) uses the `/founder-os:` prefix. The commands are identical underneath. One exception: typing `/status` here opens Claude Code's own account and version screen, so for the OS readiness check say "check my OS readiness" instead.

**Pros**
- Works regardless of plugin marketplace state.
- You own the local copy. Nothing magical happens behind the scenes.
- Updates work the same as every path: say "update Founder OS". `git pull` also works if you prefer raw git.

**Cons**
- Requires git installed.
- Commands use bare names, not the `/founder-os:` namespace.

**Verifying it worked:** From the Claude Code session opened in the cloned folder, say "set up Founder OS" (or run `/setup`). The setup wizard should start its questions. If the slash command does not appear, confirm Claude Code's working directory is the FounderOS root (the folder containing `CLAUDE.md` and `.claude-plugin/`).

**Verify the install:** Say "verify the OS" (or run `/verify`).

---

## Path D - Claude Cowork (partial, desktop knowledge work)

Claude Cowork is Anthropic's agent for non-coding work. From 16 September 2026 it has been merging into the main Claude app alongside chat, Pro and Max plans first. Two platform facts shape how it pairs with Founder OS:

- **From 6 October 2026, new Cowork tasks on Pro and Max plans run in Anthropic's cloud.** A cloud task reaches a folder on your computer only while the Claude desktop app is open and connected to it.
- **Anthropic's help pages disagree on scheduled tasks.** One says they cannot be tied to a folder on your computer. Another says a task that uses local files needs the desktop app open. Either way, a timed job that reads or writes your OS folder is safer in Claude Code.

Founder OS hooks live in the folder's own settings, not in the plugin, and whether Cowork reads them is not yet tested. Pair Cowork with FounderOS for drafting while the desktop app is open. Keep Claude Code as the OS layer.

**Best for:** Founders who already have FounderOS installed via Path 0, A, B, or E, and want Cowork available as a drafting surface with OS context.

**Note:** Cowork is not a setup surface. Install via one of the paths above first.

**Setup recipe:**

1. Install via Path 0, A, B, or E first.
2. Open the Claude desktop app and keep it open while you work, because Cowork reaches your folder only through it.
3. Connect the FounderOS folder you set up, and attach `CLAUDE.md` as its instructions.
4. If `brain/.snapshot.md` exists, attach it too. Skills produced this snapshot from your current state - it is the cheapest way to give Cowork live context.
5. Talk to Cowork in natural language. "What is on my plate today?" "Draft a follow-up to the call with X."
6. Return to Claude Code for any of: SessionStart brief, Stop revenue-check, saves, cadence refresh, anything on a timer, or the weekly review.

**Honest limits in Cowork:**

- Do not count on the SessionStart brief. You will not see flags, stale cadence, or decay items unless you ask.
- Do not count on the Stop revenue-check. Log outreach actions captured in Cowork by hand until you return to Claude Code.
- The fabric trio (`/today`, `/pre-meeting`, `/capture-meeting`) is a set of folder commands. Cowork can run a plugin's commands when the plugin is on your claude.ai account, but installing Founder OS there is not yet tested, so say what you want in words instead.
- Cowork does not read Claude Code's auto-memory. Behavioural guards in `~/.claude/projects/<slug>/memory/MEMORY.md` do not load in Cowork.

Full surface-by-surface compatibility detail in [docs/tools-and-mcps.md](tools-and-mcps.md).

---

## Picking the right path

| You have... | Pick |
|---|---|
| Nothing but Claude Code + a Pro/Max plan, and you want the fastest ownership path | Path 0 (the installer, or the ZIP on Linux) |
| Only the Claude desktop app, no terminal | Path 0 (the installer or the ZIP), opened from the Code tab |
| Claude Code + Pro/Max plan, and you want the slash commands available in every project | Path A (plugin) |
| bash + git + Python 3.11+ and you like the terminal | Path E (curl) |
| Claude Code, plugin install failed | Path B (git clone) |
| FounderOS installed, want Cowork too | Path D (Cowork) |

You can switch paths anytime. The OS is your files - they are the same regardless of how Claude reads them.

---

## Updating, and what stays yours

To update, open your Founder OS folder and say "update Founder OS". No git needed: an installer or ZIP install updates over a plain download, and every other path uses the same command. Running a newer installer is not an update. It stops at a folder that already holds Founder OS, and anywhere else it makes a second, empty Founder OS.

**Never extract a new ZIP over your folder.** Do not download a new ZIP and extract it over your folder: that replaces your personal CLAUDE.md, rules and settings. If you extract a new ZIP into a NEW folder instead, setup starts fresh there, and your old data stays in the old folder. Nothing is lost, but nothing moves across either: open the old folder and say "update Founder OS" there.

The update draws a hard line between the OS's machinery and your data:

- **The OS's, replaced freely by an update:** `skills/`, `scripts/`, `templates/`, `docs/`, `updates/`, the commands, and the reference docs at the root. That includes the UAE files in `skills/legal-compliance/references/uae/`, which `/legal-add-source` and `/legal-update` edit, so an edit there is replaced, and the update's backup keeps your copy for you to bring back. A jurisdiction folder of your own in `references/` is not shipped, so an update leaves it.
- **Yours, never written by an update:** `core/`, `context/`, `cadence/`, `brain/`, `capture/`, `network/`, `brands/`, `clients/`, `companies/`, `roles/` (your employee registry and its review record), `system/` (this install's quarantine record), any company or project folders setup created at the root, plus `stack.json`, `os-config.yaml`, and `MEMORY.md` with its `memory/` directory. Your identity, your log, your pipeline, and your decisions survive every update by design.
- **In between, proposed never imposed:** `CLAUDE.md`, `rules/`, and `.claude/settings.json`. An update shows you each change as a diff and you say yes or no per file. Declining leaves your version in place.

---

## What setup writes outside your folder

Almost everything setup makes lives in your Founder OS folder. Two things do not, and you should know where they are:

- **A Founder OS block in `~/.claude/CLAUDE.md`** (Windows: `%USERPROFILE%\.claude\CLAUDE.md`). This is your personal Claude Code instructions file, and Claude Code reads it in **every** project you open, not only this folder. Setup shows you the draft and asks first. If the file already exists, setup saves a backup copy next to it (`CLAUDE.md.backup-<date-time>`) and adds its part at the end, between two marker lines, `FOUNDER OS START` and `FOUNDER OS END`. Everything else in the file stays as it was. To remove it, delete the lines between the markers, markers included.
- **Claude Code's memory folder for this project**, `~/.claude/projects/<slug>/memory/` (Windows: `%USERPROFILE%\.claude\projects\<slug>\memory\`). Setup puts a `MEMORY.md` there, after showing you the path, so the corrections you give Claude carry over between sessions. Claude Code names the `<slug>` after your folder's full path, so if you move the folder, this memory stays behind under the old name. After a move, open the folder and say "verify the OS".

Deleting your Founder OS folder does not delete either of these. Uninstall tells you what it leaves outside the folder. Remove the block and the memory folder by hand if you want them gone.

---

## Using Codex or Gemini CLI

Founder OS is plain markdown, so other agents can read it. Here is exactly what works:

- **The setup wizard, the slash commands, the hooks and the session brief run in Claude Code.** That is where Founder OS is built and tested.
- **In Codex or Gemini CLI** you can read the files, and you can follow `skills/founder-os-setup/SKILL.md` by hand, one question at a time. You do it without the hooks, the commands or the session brief. We have not tested that path.
- **The start file can open either one for you.** Pick Codex or Gemini CLI in its first window and it opens that tool in the folder, or opens the tool's install page if it is not on your computer. Codex is given "set up Founder OS" as its first line. Gemini CLI opens plain and the start file tells you what to type. What each tool costs and which plans include it is on its own site. We do not repeat it here because it changes.
- `AGENTS.md` (Codex) and `GEMINI.md` (Gemini CLI) tell those agents the same thing, and carry the founder safety rules with them.

If you have a paid Claude plan, run setup in Claude Code. You can open the same folder in another agent afterwards to read and draft.

---

## After install

All paths converge on the same six files. Whichever path you picked, the next steps are the same. You can run the slash command or ask Claude in plain English - both work.

1. **Start the wizard.** Say "set up Founder OS" (or run `/founder-os:setup` on Path A, `/setup` on Paths 0, B and E). Path D: skip until you have set up locally.
   If your install uses git (Paths B and E, or Path 0 after "own my history"), the setup wizard wires the privacy guard for you as part of setup. If you ever need to re-wire it by hand later (say the folder moved machines), `./scripts/install-git-hooks.sh` does it. On a fresh ZIP install there is no git yet, so this waits until you turn version history on.
2. **Add your voice.** Say "set up my voice profile" (or run `/founder-os:voice-interview` on Path A, `/voice-interview` on Paths 0, B and E). Captures how you write so every writing skill sounds like you.
3. **Add your brand.** Say "set up my brand profile" (or run `/founder-os:brand-interview` on Path A, `/brand-interview` on Paths 0, B and E). Captures colors, fonts, logo so every branded deliverable looks like you.
4. **See your day.** Ask "what's on for today?" (or run `/today`). Ask "what should I focus on next?" (or run `/next`).
5. Use the OS for a week on real work before tweaking templates.

If anything breaks in the first 24 hours, email `solutions@arcassystems.com` with what you tried.

---

## Known platform notes

**Windows users.** Every hook event runs through one cross-platform Python dispatcher (`scripts/hooks/dispatch.py`), wired by `.claude/settings.json`. There is no shell to be missing - no bash, no PowerShell, no git-bash required. Python 3.11+ (already a prerequisite of the OS) is the only thing the hooks need. Claude Code itself does not require Git for Windows either: Anthropic's setup page lists it as optional on native Windows, and without it Claude Code runs commands through PowerShell (checked 20 Oct 2026). Version history is the one Founder OS feature that needs git, and the OS installs it for you when you say "own my history". Founder OS also ships a setting (`PYTHONUTF8=1` in `.claude/settings.json`) so its scripts read and write Arabic and other non-Latin text correctly on Windows. Out of the box each hook command tries the three interpreter spellings in order (`python`, `python3`, `py -3`), so the hooks fire even before setup on a machine where bare `python` is not on PATH. Setup then writes the one interpreter it discovered into the hook commands for you.

**Git-less installs (Path 0).** Every hook degrades quietly when git is absent: the session brief still runs, the auto-save hook stays silent instead of erroring, and the per-session change snapshots do not need git at all. Nothing errors, nothing nags. Version history activates when you say "own my history".

**Mac, Linux.** Same Python dispatcher, no extra setup.

**Claude in the cloud.** Three different things share the name. Claude Code on the web (claude.ai/code) runs a full session in Anthropic's cloud on a GitHub copy of a repo, so it never sees a folder that lives only on your computer. claude.ai chat can load a plugin's skills but never runs hooks. Cowork reaches a folder on your computer only while the Claude desktop app is open. For the OS to work on your own files, with the session brief and saves, open the folder in Claude Code on your machine: the terminal tool, or per Anthropic's docs an IDE extension or the desktop app's Code tab (not yet tested by us).
