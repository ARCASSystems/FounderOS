# Founder OS - gets the free tools it uses, after you say yes (Windows).
#
# Three tools: Python, which runs the Founder OS scripts, and two for video
# clips: ffmpeg, which cuts them, and faster-whisper, which writes captions.
# The installer runs this file for the boxes you leave ticked. "Start Founder
# OS.bat" runs it to offer what is still missing, in one small window.
#
# What it does not do: it gets nothing you did not say yes to, it asks for no
# administrator password, and it sends nothing about you anywhere. Every file
# comes from the address in tools.json, and is opened only when its checksum
# matches the one in that list. This file fetches Python. Python then runs
# get_tools.py, which fetches the other two. This file is plain text. Open it
# in Notepad to read everything it does.
#
# Ways to run it:
#   -Check                          say what is here and what is missing
#   -Ask                            offer what is missing, in a window
#   -Get python,ffmpeg,words        get these, asking nothing more
#   -SaidNo words                   remember a no, so -Ask stays quiet about it
#   -Preview <file.png>             draw the window to a picture, show nothing
#   -Report <file> -StopFile <file> how the installer follows along, and stops it
#   set FOUNDER_OS_NO_FORM=1        -Ask does nothing at all (scripted installs)
#
# Your answer is kept in state\tools-offer.json in this folder. Delete that
# file to be asked again.
#
# Exit codes: 0 done or nothing to do, 1 something did not arrive, 2 unknown
# tool. The start file opens Founder OS after any of them.

param(
    [switch]$Check,
    [switch]$Ask,
    [string]$Get = '',
    [string]$SaidNo = '',
    [string]$StopFile = '',
    [string]$Preview = '',
    [string]$Report = ''
)

$ErrorActionPreference = 'Stop'
if ($Ask -and $env:FOUNDER_OS_NO_FORM -eq '1') { exit 0 }

$root = Split-Path -Parent $PSScriptRoot
$stateDir = Join-Path $root 'state'
$offerFile = Join-Path $stateDir 'tools-offer.json'
$list = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'tools.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$known = @('python', 'ffmpeg', 'words')
$names = @{ python = 'Python'; ffmpeg = 'ffmpeg'; words = 'faster-whisper' }
$pretend = @("$env:FOUNDER_OS_TOOLS_PRETEND_MISSING" -split ',' | ForEach-Object { $_.Trim() })
$toolsHome = Join-Path $env:USERPROFILE '.founder-os\tools'
if ($env:FOUNDER_OS_TOOLS_HOME) { $toolsHome = $env:FOUNDER_OS_TOOLS_HOME }

$noConnection = 'The download did not finish. Check the internet connection and try again.'
$wrongFile = 'The file that arrived is not the one Founder OS checked, so it was deleted and nothing in it ran. A network that filters downloads can cause this. Try another connection.'

function Split-Tools([string]$text) {
    $picked = @($text -split ',' | ForEach-Object { $_.Trim().ToLowerInvariant() } | Where-Object { $_ })
    foreach ($p in $picked) {
        if ($known -notcontains $p) {
            [Console]::Error.WriteLine("Unknown tool '$p'. Use python, ffmpeg or words.")
            exit 2
        }
    }
    return @($known | Where-Object { $picked -contains $_ })
}

function Get-Megabytes([long]$bytes) { return [Math]::Round($bytes / 1000000) }

# -- What is here ------------------------------------------------------------

function Test-Python([string]$exe, [string[]]$first) {
    # A program that writes to its error stream must not stop this script.
    $ErrorActionPreference = 'Continue'
    try {
        $code = "import sys; print(sys.executable if sys.version_info >= ($($list.python_needs -replace '\.', ', ')) else '')"
        $out = & $exe @first '-c' $code 2>$null
        if ($LASTEXITCODE -eq 0 -and $out) { return ([string]($out | Select-Object -Last 1)).Trim() }
    } catch { }
    return ''
}

function Find-Python {
    if ($pretend -contains 'python') { return '' }
    # The same order the start file and setup use, so all three mean one Python.
    foreach ($try in @(@('python'), @('python3'), @('py', '-3'))) {
        if (Get-Command $try[0] -ErrorAction SilentlyContinue) {
            $rest = @($try | Select-Object -Skip 1)
            $found = Test-Python $try[0] $rest
            if ($found) { return $found }
        }
    }
    # Just installed: not on the PATH this window started with.
    $places = @()
    if ($env:LOCALAPPDATA) {
        $places = @(Get-ChildItem -Path (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python3*\python.exe') -ErrorAction SilentlyContinue |
            Sort-Object { [int](($_.Directory.Name -replace '\D', '') + '0') } -Descending)
    }
    foreach ($p in $places) {
        $found = Test-Python $p.FullName @()
        if ($found) { return $found }
    }
    return ''
}

# One entry a tool: state is have, missing or cannot.
function Get-Facts {
    $facts = [ordered]@{}
    $python = Find-Python
    if ($python) {
        $ErrorActionPreference = 'Continue'
        $lines = @(& $python -B (Join-Path $PSScriptRoot 'get_tools.py') check --machine 2>$null)
        foreach ($line in $lines) {
            if ("$line" -match '^##(have|missing|cannot) (\w+) ?(.*)$') {
                $facts[$Matches[2]] = @{ state = $Matches[1]; note = $Matches[3] }
            }
        }
        if ($facts.Count -eq $known.Count) { return $facts }
    }
    # No Python, so get_tools.py cannot look. ffmpeg can be seen without it. The
    # captions tool lives inside Python, so without one it is not here either.
    $facts = [ordered]@{}
    $facts['python'] = @{ state = 'missing'; note = '' }
    if ($python) { $facts['python'] = @{ state = 'have'; note = '' } }
    $own = @(Get-ChildItem -Path (Join-Path $toolsHome 'ffmpeg-*\bin\ffmpeg.exe') -ErrorAction SilentlyContinue |
        Where-Object { $_.FullName -notlike '*.partial\*' }).Count -gt 0
    $seen = (Get-Command ffmpeg -ErrorAction SilentlyContinue) -and (Get-Command ffprobe -ErrorAction SilentlyContinue)
    $facts['ffmpeg'] = @{ state = 'missing'; note = '' }
    if (($own -or $seen) -and ($pretend -notcontains 'ffmpeg')) { $facts['ffmpeg'] = @{ state = 'have'; note = '' } }
    $facts['words'] = @{ state = 'missing'; note = '' }
    return $facts
}

function Get-Missing { $f = Get-Facts; return @($known | Where-Object { $f[$_].state -eq 'missing' }) }

# -- What you answered ---------------------------------------------------------

function Read-SaidNo {
    try {
        $kept = Get-Content -LiteralPath $offerFile -Raw -Encoding UTF8 | ConvertFrom-Json
        return @($kept.said_no | Where-Object { $known -contains $_ })
    } catch { return @() }
}

# settled means nothing is left to ask, so the start file stops looking.
function Save-Offer([string[]]$no) {
    $no = @($known | Where-Object { $no -contains $_ })
    $left = @(Get-Missing | Where-Object { $no -notcontains $_ })
    $record = [ordered]@{
        settled = ($left.Count -eq 0)
        said_no = $no
        asked   = (Get-Date -Format 'yyyy-MM-dd')
    }
    try {
        if (-not (Test-Path -LiteralPath $stateDir)) { New-Item -ItemType Directory -Path $stateDir | Out-Null }
        $json = ($record | ConvertTo-Json -Compress)
        [System.IO.File]::WriteAllText($offerFile, $json, (New-Object System.Text.UTF8Encoding($false)))
    } catch {
        [Console]::Error.WriteLine("Could not save your answer to $offerFile, so you will be asked again.")
    }
}

# -- Getting them --------------------------------------------------------------

$script:lastShown = -1
$script:problems = @()

# One line for the installer, which reads this file while the work goes on.
function Send-Line([string]$line) {
    for ($i = 0; $i -lt 20; $i++) {
        try { [System.IO.File]::AppendAllText($Report, "$line`r`n"); return } catch { Start-Sleep -Milliseconds 50 }
    }
}

function Show-Progress([string]$tool, [long]$done, [long]$total) {
    $percent = [int][Math]::Floor($done * 100 / $total)
    $step = $percent
    if ($Report -eq '') { $step = [int][Math]::Floor($percent / 10) }
    if ($step -eq $script:lastShown) { return }
    $script:lastShown = $step
    if ($Report -ne '') { Send-Line "##progress $tool $percent" }
    else { [Console]::Out.WriteLine("  $($names[$tool]): $(Get-Megabytes $done) of $(Get-Megabytes $total) MB") }
}

function Show-Result([string]$tool, [string]$state, [string]$why) {
    if ($state -eq 'failed') { $script:problems += "$($names[$tool]): $why" }
    if ($Report -ne '') { Send-Line "##result $tool $state $why".TrimEnd(); return }
    switch ($state) {
        'ok' { [Console]::Out.WriteLine("$($names[$tool]) is ready.") }
        'already' { [Console]::Out.WriteLine("$($names[$tool]) was already here.") }
        default { [Console]::Out.WriteLine("$($names[$tool]) did not arrive. $why") }
    }
}

function Test-Stop { return ($StopFile -ne '' -and (Test-Path -LiteralPath $StopFile)) }

# Tests point the address somewhere else. The checksum never moves with it.
function Get-Address([string]$url) {
    $base = "$env:FOUNDER_OS_TOOLS_FROM".Trim().TrimEnd('/')
    if (-not $base) { return $url }
    if ($base -notmatch '^(https://|http://127\.0\.0\.1(:\d+)?(/|$))') { throw 'FOUNDER_OS_TOOLS_FROM has to be an https address.' }
    return $base + '/' + ($url -split '/')[-1]
}

# One try. Carries on from what is already there. Returns when the whole file came.
function Receive-Part([string]$url, [string]$part, [long]$size, [string]$tool) {
    $have = 0
    if (Test-Path -LiteralPath $part) { $have = (Get-Item -LiteralPath $part).Length }
    $request = [System.Net.HttpWebRequest]::Create($url)
    $request.UserAgent = 'FounderOS'
    $request.Timeout = 20000
    $request.ReadWriteTimeout = 30000
    if ($have -gt 0) { $request.AddRange($have) }
    $reply = $request.GetResponse()
    try {
        $mode = [System.IO.FileMode]::Append
        if ([int]$reply.StatusCode -ne 206) { $mode = [System.IO.FileMode]::Create; $have = 0 }
        $file = New-Object System.IO.FileStream($part, $mode, [System.IO.FileAccess]::Write)
        try {
            $from = $reply.GetResponseStream()
            $block = New-Object byte[] 262144
            $came = 0
            while (($n = $from.Read($block, 0, $block.Length)) -gt 0) {
                if (Test-Stop) { throw 'stopped' }
                $file.Write($block, 0, $n)
                $have += $n
                $came += $n
                if ($have -gt $size) { return }
                Show-Progress $tool $have $size
            }
            # A connection that drops can look like the end of the file.
            if ($reply.ContentLength -gt $came) { throw 'cut off' }
        } finally { $file.Dispose() }
    } finally { $reply.Dispose() }
}

function Save-File([string]$url, [string]$dest, [string]$sha256, [long]$size, [string]$tool) {
    $url = Get-Address $url
    [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor [System.Net.SecurityProtocolType]::Tls12
    New-Item -ItemType Directory -Path (Split-Path -Parent $dest) -Force | Out-Null
    $part = "$dest.part"
    $script:lastShown = -1
    $length = { if (Test-Path -LiteralPath $part) { (Get-Item -LiteralPath $part).Length } else { 0 } }
    if ((& $length) -gt $size) { Remove-Item -LiteralPath $part -Force }
    $empty = 0
    while ((& $length) -ne $size) {
        $before = & $length
        try { Receive-Part $url $part $size $tool; break } catch { if ("$_" -match 'stopped') { throw 'stopped' } }
        if ((& $length) -gt $before) { $empty = 0; continue }
        $empty++
        if ($empty -ge 6) { throw $noConnection }
        Start-Sleep -Seconds $empty
        if (Test-Stop) { throw 'stopped' }
    }
    # .NET and not Get-FileHash, which goes missing when an AI tool runs this from PowerShell 7.
    $file = [IO.File]::OpenRead($part)
    try { $hash = [BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash($file)) -replace '-' }
    finally { $file.Dispose() }
    if ((& $length) -ne $size -or $hash -ne $sha256) {
        Remove-Item -LiteralPath $part -Force -ErrorAction SilentlyContinue
        throw $wrongFile
    }
    Move-Item -LiteralPath $part -Destination $dest -Force
}

function Get-Python {
    if (-not [Environment]::Is64BitOperatingSystem) { throw 'It needs the 64-bit Windows, and this is the 32-bit one.' }
    $file = Join-Path $toolsHome ('downloads\' + ($list.python_windows_url -split '/')[-1])
    Save-File $list.python_windows_url $file $list.python_windows_sha256 $list.python_windows_bytes 'python'
    # For this Windows user only. The py launcher is left out because it installs
    # for everyone by default, and that is what would ask for an administrator.
    $how = '/quiet InstallAllUsers=0 Include_launcher=0 InstallLauncherAllUsers=0 PrependPath=1 Include_test=0 Include_doc=0 Shortcuts=0'
    $work = Start-Process -FilePath $file -ArgumentList $how -PassThru
    $null = $work.Handle
    $work.WaitForExit()
    Remove-Item -LiteralPath $file -Force -ErrorAction SilentlyContinue
    if (-not (Find-Python)) {
        throw "Its own installer stopped with code $($work.ExitCode). You can get it by hand from https://www.python.org/downloads/ and tick the box that adds Python to PATH."
    }
}

function Get-Tools([string[]]$wanted) {
    $good = $true
    if ($wanted -contains 'python') {
        if (Find-Python) { Show-Result 'python' 'already' '' }
        else {
            try {
                if (Test-Stop) { throw 'stopped' }
                if ($Report -eq '') { [Console]::Out.WriteLine('Getting Python.') }
                Get-Python
                Show-Result 'python' 'ok' ''
            } catch {
                $good = $false
                if ("$_" -match '^stopped') { Show-Result 'python' 'stopped' 'You skipped it.' }
                else { Show-Result 'python' 'failed' ("$_" -replace '\s+', ' ') }
            }
        }
    }
    $rest = @($wanted | Where-Object { $_ -ne 'python' })
    if ($rest.Count -eq 0) { return $good }
    if (Test-Stop) {
        foreach ($t in $rest) { Show-Result $t 'stopped' 'You skipped it.' }
        return $false
    }
    $python = Find-Python
    if (-not $python) {
        foreach ($t in $rest) { Show-Result $t 'failed' 'It needs Python first, and Python is not here.' }
        return $false
    }
    $words = @('-B', (Join-Path $PSScriptRoot 'get_tools.py'), 'get') + $rest + @('--machine')
    if ($StopFile -ne '') { $words += @('--stop-file', $StopFile) }
    $ErrorActionPreference = 'Continue'
    $heard = @()
    & $python @words 2>$null | ForEach-Object {
        if ("$_" -match '^##progress (\w+) (\d+)$') {
            $t = $Matches[1]
            $size = $list."$($t)_windows_bytes"
            Show-Progress $t ([long]($size * [int]$Matches[2] / 100)) $size
        } elseif ("$_" -match '^##result (\w+) (\w+) ?(.*)$') {
            $heard += $Matches[1]
            $script:lastShown = -1
            Show-Result $Matches[1] $Matches[2] $Matches[3]
        }
    }
    if ($LASTEXITCODE -ne 0) { $good = $false }
    foreach ($t in $rest) {
        if ($heard -notcontains $t) { $good = $false; Show-Result $t 'failed' 'It stopped part way. Ask for it again.' }
    }
    return $good
}

# -- The window ----------------------------------------------------------------

function Show-Window([string[]]$offer) {
    Add-Type -AssemblyName System.Windows.Forms
    Add-Type -AssemblyName System.Drawing
    [System.Windows.Forms.Application]::EnableVisualStyles()
    $about = @{
        python = "Runs the Founder OS scripts. About $(Get-Megabytes $list.python_windows_bytes) MB, from python.org."
        ffmpeg = "Cuts and joins video clips. About $(Get-Megabytes $list.ffmpeg_windows_bytes) MB, from the builder ffmpeg.org links to."
        words  = "Writes down what you say, so clips carry captions. About $(Get-Megabytes $list.words_windows_bytes) MB from PyPI, and about $(Get-Megabytes $list.words_model_bytes) MB more the first time you make captions."
    }
    $grey = [System.Drawing.Color]::FromArgb(90, 90, 100)
    $small = New-Object System.Drawing.Font('Segoe UI', 9)

    $form = New-Object System.Windows.Forms.Form
    $form.Text = 'Founder OS'
    $form.Font = New-Object System.Drawing.Font('Segoe UI', 10)
    $form.StartPosition = 'CenterScreen'
    $form.FormBorderStyle = 'FixedDialog'
    $form.MaximizeBox = $false
    $form.MinimizeBox = $false
    # Both colours are set, so a high-contrast theme cannot leave white text on white.
    $form.BackColor = [System.Drawing.Color]::White
    $form.ForeColor = [System.Drawing.Color]::Black
    $iconPath = Join-Path $root 'assets\arcas.ico'
    if (Test-Path -LiteralPath $iconPath) {
        try { $form.Icon = New-Object System.Drawing.Icon($iconPath) } catch { }
    }

    $add = {
        param([string]$text, [int]$x, [int]$y, [int]$w, [int]$h, $font, $colour)
        $l = New-Object System.Windows.Forms.Label
        $l.Text = $text
        $l.Location = New-Object System.Drawing.Point($x, $y)
        $l.Size = New-Object System.Drawing.Size($w, $h)
        if ($font) { $l.Font = $font }
        if ($colour) { $l.ForeColor = $colour }
        $form.Controls.Add($l)
    }
    & $add 'Free tools Founder OS uses' 28 20 464 30 (New-Object System.Drawing.Font('Segoe UI Semibold', 13)) $null
    & $add 'These are not on this computer yet. Founder OS can get the ones you leave ticked. No administrator password is needed.' 28 56 464 42 $null $null

    $boxes = @{}
    $y = 108
    foreach ($t in $offer) {
        $b = New-Object System.Windows.Forms.CheckBox
        $b.Text = $names[$t]
        $b.Checked = ($t -eq 'python')
        $b.Location = New-Object System.Drawing.Point(28, $y)
        $b.Size = New-Object System.Drawing.Size(464, 24)
        $form.Controls.Add($b)
        $boxes[$t] = $b
        & $add $about[$t] 47 ($y + 24) 445 38 $small $grey
        $y += 70
    }
    if ($boxes.ContainsKey('python') -and $boxes.Count -gt 1) {
        # The other two are fetched by Python, so they follow it.
        $boxes['python'].Add_CheckedChanged({
            foreach ($t in @('ffmpeg', 'words')) {
                if ($boxes.ContainsKey($t)) {
                    $boxes[$t].Enabled = $boxes['python'].Checked
                    if (-not $boxes['python'].Checked) { $boxes[$t].Checked = $false }
                }
            }
        }.GetNewClosure())
    }
    & $add 'Skip gets nothing and does not ask again. Founder OS offers the video tools when you ask it for a clip.' 28 ($y + 4) 464 38 $small $grey

    $summary = New-Object System.Windows.Forms.Label
    $summary.Location = New-Object System.Drawing.Point(28, ($y + 45))
    $summary.Size = New-Object System.Drawing.Size(464, 40)
    $form.Controls.Add($summary)
    $later = Get-Megabytes $list.words_model_bytes
    $refresh = {
        $bytes = 0
        foreach ($key in $boxes.Keys) {
            if ($boxes[$key].Checked) { $bytes += $list."$($key)_windows_bytes" }
        }
        $summary.Text = "Extra download now: about $([math]::Round($bytes / 1000000)) MB."
        if ($boxes.ContainsKey('words') -and $boxes['words'].Checked) {
            $summary.Text += " First captions: about $later MB more."
        }
    }.GetNewClosure()
    foreach ($box in $boxes.Values) { $box.Add_CheckedChanged($refresh) }
    & $refresh
    $y += 40
    $go = New-Object System.Windows.Forms.Button
    $go.Text = 'Get these'
    $go.Location = New-Object System.Drawing.Point(284, ($y + 52))
    $go.Size = New-Object System.Drawing.Size(104, 34)
    $go.DialogResult = [System.Windows.Forms.DialogResult]::OK
    $form.Controls.Add($go)
    $form.AcceptButton = $go
    $skip = New-Object System.Windows.Forms.Button
    $skip.Text = 'Skip'
    $skip.Location = New-Object System.Drawing.Point(396, ($y + 52))
    $skip.Size = New-Object System.Drawing.Size(96, 34)
    $skip.DialogResult = [System.Windows.Forms.DialogResult]::Ignore
    $form.Controls.Add($skip)
    $form.ClientSize = New-Object System.Drawing.Size(520, ($y + 104))

    if ($Preview -ne '') {
        # Draw it without putting it on the screen, the way start-form.ps1 does.
        $null = $form.Handle
        $form.PerformLayout()
        $bmp = New-Object System.Drawing.Bitmap($form.Width, $form.Height)
        $form.DrawToBitmap($bmp, (New-Object System.Drawing.Rectangle(0, 0, $form.Width, $form.Height)))
        $origin = $form.PointToScreen((New-Object System.Drawing.Point(0, 0)))
        foreach ($c in $form.Controls) {
            $null = $c.Handle
            $area = New-Object System.Drawing.Rectangle(($c.Left + $origin.X - $form.Left), ($c.Top + $origin.Y - $form.Top), $c.Width, $c.Height)
            $c.DrawToBitmap($bmp, $area)
        }
        $bmp.Save($Preview, [System.Drawing.Imaging.ImageFormat]::Png)
        $bmp.Dispose()
        $form.Dispose()
        return
    }

    $answer = $form.ShowDialog()
    $picked = @($known | Where-Object { $boxes.ContainsKey($_) -and $boxes[$_].Checked })
    $form.Dispose()
    # Closing the window with the X answers nothing, so it is asked again next time.
    if ($answer -eq [System.Windows.Forms.DialogResult]::OK) { return @{ answered = $true; picked = $picked } }
    if ($answer -eq [System.Windows.Forms.DialogResult]::Ignore) { return @{ answered = $true; picked = @() } }
    return @{ answered = $false; picked = @() }
}

# -- Which of these was asked for ------------------------------------------------

if ($Check) {
    $facts = Get-Facts
    foreach ($t in $known) { [Console]::Out.WriteLine("##$($facts[$t].state) $t $($facts[$t].note)".TrimEnd()) }
    exit 0
}

if ($Preview -ne '') {
    Show-Window (Get-Missing)
    exit 0
}

if ($Get -ne '' -or $SaidNo -ne '') {
    $wanted = @(Split-Tools $Get)
    $no = @(Split-Tools $SaidNo)
    $good = $true
    if ($wanted.Count -gt 0) { $good = Get-Tools $wanted }
    # A yes now takes back a no from before.
    Save-Offer (@(Read-SaidNo | Where-Object { $wanted -notcontains $_ }) + $no)
    if ($good) { exit 0 }
    exit 1
}

if ($Ask) {
    $before = @(Read-SaidNo)
    $offer = @(Get-Missing | Where-Object { $before -notcontains $_ })
    if ($offer.Count -eq 0) { Save-Offer $before; exit 0 }
    $answer = Show-Window $offer
    if (-not $answer.answered) { exit 0 }
    $picked = @($answer.picked)
    $good = $true
    if ($picked.Count -gt 0) { $good = Get-Tools $picked }
    Save-Offer ($before + @($offer | Where-Object { $picked -notcontains $_ }))
    if ($script:problems.Count -gt 0) {
        $text = "This did not arrive:`r`n`r`n" + ($script:problems -join "`r`n`r`n") + "`r`n`r`nFounder OS works without it and opens now. It offers this again the next time you open it."
        $null = [System.Windows.Forms.MessageBox]::Show($text, 'Founder OS', 'OK', 'Information')
    }
    if ($good) { exit 0 }
    exit 1
}

[Console]::Error.WriteLine('Say what to do: -Check, -Ask or -Get python,ffmpeg,words')
exit 2
