# Founder OS - the two questions at the door (Windows).
#
# "Start Founder OS.bat" runs this once, on a folder nobody has set up yet.
# It opens one small window that asks your name and which AI tool you will
# use, and saves the two answers to state\onboarding.json in this folder.
# Setup reads that file, so it does not ask your name again.
#
# What it does not do: it asks for no password and no key, it installs
# nothing, and it sends nothing anywhere. You sign in inside the tool you
# pick, with your own account. This file is plain text. Open it in Notepad
# to read everything it does.
#
# Ways to run it without the window:
#   -Tool claude|codex|gemini [-Name "..."]   save the answers and exit
#   -Preview <file.png>                        draw the window to a picture, show nothing
#   set FOUNDER_OS_NO_FORM=1                   do nothing at all (scripted installs)
#
# Exit codes: 0 saved or nothing to do, 2 unknown tool, 3 the person cancelled
# or closed the window, 4 the answers could not be saved. Any other code is
# the window failing to open. The start file closes on 3 and opens Claude
# Code on every other failure.

param(
    [string]$Name = '',
    [string]$Tool = '',
    [string]$Preview = ''
)

$ErrorActionPreference = 'Stop'
if ($env:FOUNDER_OS_NO_FORM -eq '1') { exit 0 }

$root = Split-Path -Parent $PSScriptRoot
$stateDir = Join-Path $root 'state'
$answersFile = Join-Path $stateDir 'onboarding.json'
$tools = @('claude', 'codex', 'gemini')

function Test-ToolInstalled([string]$tool) {
    if (Get-Command $tool -ErrorAction SilentlyContinue) { return $true }
    # A fresh install is often not on the PATH a double-click starts with.
    $places = @()
    if ($env:USERPROFILE) { $places += (Join-Path $env:USERPROFILE ".local\bin\$tool.exe") }
    if ($env:APPDATA) { $places += (Join-Path $env:APPDATA "npm\$tool.cmd") }
    foreach ($p in $places) { if (Test-Path -LiteralPath $p) { return $true } }
    return $false
}

function Save-Answers([string]$name, [string]$tool) {
    $clean = ($name -replace '[\r\n\t]', ' ').Trim()
    if ($clean.Length -gt 80) { $clean = $clean.Substring(0, 80) }
    $record = [ordered]@{
        name     = $clean
        tool     = $tool
        answered = (Get-Date -Format 'yyyy-MM-dd')
    }
    if (-not (Test-Path -LiteralPath $stateDir)) { New-Item -ItemType Directory -Path $stateDir | Out-Null }
    $json = ($record | ConvertTo-Json -Compress)
    # UTF-8 with no byte-order mark, so every reader parses it the same way.
    [System.IO.File]::WriteAllText($answersFile, $json, (New-Object System.Text.UTF8Encoding($false)))
}

if ($Tool -ne '') {
    $picked = $Tool.ToLowerInvariant()
    if ($tools -notcontains $picked) {
        [Console]::Error.WriteLine("Unknown tool '$Tool'. Use claude, codex or gemini.")
        exit 2
    }
    try { Save-Answers $Name $picked } catch {
        [Console]::Error.WriteLine("Could not save your choices to $answersFile")
        exit 4
    }
    exit 0
}

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
[System.Windows.Forms.Application]::EnableVisualStyles()

$font = New-Object System.Drawing.Font('Segoe UI', 10)
$small = New-Object System.Drawing.Font('Segoe UI', 9)
$bold = New-Object System.Drawing.Font('Segoe UI Semibold', 13)
$grey = [System.Drawing.Color]::FromArgb(90, 90, 100)

$form = New-Object System.Windows.Forms.Form
$form.Text = 'Founder OS'
$form.Font = $font
$form.StartPosition = 'CenterScreen'
$form.FormBorderStyle = 'FixedDialog'
$form.MaximizeBox = $false
$form.MinimizeBox = $false
$form.ClientSize = New-Object System.Drawing.Size(520, 500)
# Both colours are set, so a high-contrast theme cannot leave white text on white.
$form.BackColor = [System.Drawing.Color]::White
$form.ForeColor = [System.Drawing.Color]::Black
$iconPath = Join-Path $root 'assets\arcas.ico'
if (Test-Path -LiteralPath $iconPath) {
    try { $form.Icon = New-Object System.Drawing.Icon($iconPath) } catch { }
}

function Add-Label([string]$text, [int]$y, [int]$h, $useFont, $colour) {
    $l = New-Object System.Windows.Forms.Label
    $l.Text = $text
    $l.Location = New-Object System.Drawing.Point(28, $y)
    $l.Size = New-Object System.Drawing.Size(464, $h)
    if ($useFont) { $l.Font = $useFont }
    if ($colour) { $l.ForeColor = $colour }
    $form.Controls.Add($l)
    return $l
}

[void](Add-Label 'Two things before we start' 22 30 $bold $null)

[void](Add-Label 'What should we call you? (optional)' 68 22 $null $null)
$nameBox = New-Object System.Windows.Forms.TextBox
$nameBox.Location = New-Object System.Drawing.Point(28, 94)
$nameBox.Size = New-Object System.Drawing.Size(464, 26)
$nameBox.MaxLength = 80
$nameBox.Text = $Name
$form.Controls.Add($nameBox)

[void](Add-Label 'Which AI tool will you use?' 140 22 $null $null)

$choices = @(
    @{ tool = 'claude'; title = 'Claude Code'; about = 'Standard setup with commands and a session brief.' },
    @{ tool = 'codex'; title = 'Codex'; about = 'Reads the same files and follows setup step by step. No commands, no session brief. Not yet run by us.' },
    @{ tool = 'gemini'; title = 'Gemini CLI'; about = 'Works like Codex. Not yet run by us.' }
)

$radios = @{}
$y = 168
foreach ($c in $choices) {
    $found = Test-ToolInstalled $c.tool
    $where = 'not on this computer yet. We open its install page'
    if ($found) { $where = 'found on this computer' }
    $r = New-Object System.Windows.Forms.RadioButton
    $r.Text = ('{0}  ({1})' -f $c.title, $where)
    $r.Location = New-Object System.Drawing.Point(28, $y)
    $r.Size = New-Object System.Drawing.Size(464, 24)
    $r.Tag = $c.tool
    $form.Controls.Add($r)
    $radios[$c.tool] = $r
    $about = Add-Label $c.about ($y + 24) 36 $small $grey
    $about.Location = New-Object System.Drawing.Point(47, ($y + 24))
    $about.Size = New-Object System.Drawing.Size(445, 36)
    $y += 66
}
$radios['claude'].Checked = $true

[void](Add-Label 'Start saves your name, tool and the date to state/onboarding.json in this folder. Cancel closes without saving. Sign in inside the tool.' 374 58 $small $grey)

$start = New-Object System.Windows.Forms.Button
$start.Text = 'Start'
$start.Location = New-Object System.Drawing.Point(292, 446)
$start.Size = New-Object System.Drawing.Size(96, 34)
$start.DialogResult = [System.Windows.Forms.DialogResult]::OK
$form.Controls.Add($start)
$form.AcceptButton = $start

$cancel = New-Object System.Windows.Forms.Button
$cancel.Text = 'Cancel'
$cancel.Location = New-Object System.Drawing.Point(396, 446)
$cancel.Size = New-Object System.Drawing.Size(96, 34)
$cancel.DialogResult = [System.Windows.Forms.DialogResult]::Cancel
$form.Controls.Add($cancel)
$form.CancelButton = $cancel

if ($Preview -ne '') {
    # Draw the window to a picture without putting it on the screen.
    # A window that was never shown has made no child controls yet, so each
    # one is asked for its handle first and then drawn at its own place.
    $null = $form.Handle
    $form.PerformLayout()
    $bmp = New-Object System.Drawing.Bitmap($form.Width, $form.Height)
    $form.DrawToBitmap($bmp, (New-Object System.Drawing.Rectangle(0, 0, $form.Width, $form.Height)))
    $origin = $form.PointToScreen((New-Object System.Drawing.Point(0, 0)))
    $offsetX = $origin.X - $form.Left
    $offsetY = $origin.Y - $form.Top
    foreach ($c in $form.Controls) {
        $null = $c.Handle
        $area = New-Object System.Drawing.Rectangle(($c.Left + $offsetX), ($c.Top + $offsetY), $c.Width, $c.Height)
        $c.DrawToBitmap($bmp, $area)
    }
    $bmp.Save($Preview, [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
    $form.Dispose()
    exit 0
}

$result = $form.ShowDialog()
if ($result -eq [System.Windows.Forms.DialogResult]::OK) {
    $picked = 'claude'
    foreach ($t in $tools) { if ($radios[$t].Checked) { $picked = $t } }
    try { Save-Answers $nameBox.Text $picked } catch {
        [Console]::Error.WriteLine("Could not save your choices to $answersFile")
        $form.Dispose()
        exit 4
    }
} else {
    $form.Dispose()
    exit 3
}
$form.Dispose()
exit 0
