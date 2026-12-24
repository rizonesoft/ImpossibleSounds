<#
Impossible Sounds for Windows 11, for one person and without administrator rights.

    .\install.ps1 -Set four-notes     puts the three sound schemes in and chooses this one (or endless-rise, or silk)
    .\install.ps1 -Remove             takes them out and gives back what was chosen before

Every file is checked and copied first. Then the registry changes, below HKCU\AppEvents\Schemes only; when that fails,
everything is put back. What was there before is written down on the disk before the first change.
#>
param([string]$Set, [switch]$Remove, [string]$Test, [Parameter(ValueFromRemainingArguments = $true)]$Rest)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = 'AppEvents\Schemes'                                                  # below HKEY_CURRENT_USER
$place = Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'Impossible Sounds'
if ($Test) {                                                                 # a test has a branch and a folder of its own, and no way to the real ones
    $root = "Software\Impossible Sounds Test\$Test\Schemes"
    $place = Join-Path ([IO.Path]::GetTempPath()) "Impossible Sounds Test\$Test"
}
$before = Join-Path $place 'before.json'
$note = Join-Path $place 'Impossible Sounds.txt'                             # says that the folder is from here
$mark = 'Impossible Sounds'                                                  # the same for a scheme, as a value of its name
$user = [Microsoft.Win32.Registry]::CurrentUser
$raw = [Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames
$text = New-Object Text.UTF8Encoding $false

function Stop-With([string]$why) { throw (New-Object InvalidOperationException $why) }

# ---- the registry, as {path below the root: {name: (kind, value)}}

function Read-Tree {
    $tree = New-Object 'Collections.Generic.SortedDictionary[string,object]' ([StringComparer]::OrdinalIgnoreCase)
    $todo = New-Object Collections.Generic.Stack[string]; $todo.Push('')
    while ($todo.Count) {
        $path = $todo.Pop(); $key = $user.OpenSubKey("$root\$path".TrimEnd('\'))
        if ($null -eq $key) { continue }
        $values = @{}
        foreach ($name in $key.GetValueNames()) { $values[$name] = @([string]$key.GetValueKind($name), $key.GetValue($name, $null, $raw)) }
        $tree[$path] = $values
        foreach ($sub in $key.GetSubKeyNames()) { $todo.Push("$path\$sub".TrimStart('\')) }
        $key.Close()
    }
    return , $tree
}

function Get-Entry($tree, [string]$path) { if ($tree.ContainsKey($path) -and $tree[$path].ContainsKey('')) { return , $tree[$path][''] }; return $null }

# What an event plays now; "NoKey" when nobody ever gave it anything.
function Get-Current($tree, [string]$event) { if (-not $tree.ContainsKey("Apps\$event\.Current")) { return , @('NoKey', '') }; return , (Get-Entry $tree "Apps\$event\.Current") }

function Read-Current([string]$event) {
    $key = $user.OpenSubKey("$root\Apps\$event\.Current")
    if ($null -eq $key) { return , @('NoKey', '') }
    try { if ($key.GetValueNames() -contains '') { return , @([string]$key.GetValueKind(''), $key.GetValue('', $null, $raw)) }; return $null } finally { $key.Close() }
}

function Set-Entry([string]$path, $entry, [string]$name = '') {
    if ($null -ne $entry -and $entry[0] -eq 'NoKey') { Remove-Key $path; return }
    $key = $user.CreateSubKey("$root\$path")
    try {
        if ($null -eq $entry) { $key.DeleteValue($name, $false) }
        else { $key.SetValue($name, $entry[1], [Microsoft.Win32.RegistryValueKind]$entry[0]) }
    } finally { $key.Close() }
}

function Remove-Key([string]$path) { $user.DeleteSubKeyTree("$root\$path", $false) }

function Same-Entry($a, $b) {
    if ($null -eq $a -or $null -eq $b) { return ($null -eq $a) -and ($null -eq $b) }
    return ($a[0] -eq $b[0]) -and (($a[1] -join "`0") -ceq ($b[1] -join "`0"))
}

function Restore-Tree($want) {
    $now = Read-Tree
    foreach ($path in @($now.Keys | Sort-Object Length -Descending)) { if (-not $want.ContainsKey($path)) { Remove-Key $path } }
    foreach ($path in $want.Keys) {
        if (-not $now.ContainsKey($path)) { $user.CreateSubKey("$root\$path").Close() }
        $have = if ($now.ContainsKey($path)) { $now[$path] } else { @{} }
        foreach ($name in @($have.Keys)) { if (-not $want[$path].ContainsKey($name)) { Set-Entry $path $null $name } }
        foreach ($name in $want[$path].Keys) { if (-not $have.ContainsKey($name) -or -not (Same-Entry $have[$name] $want[$path][$name])) { Set-Entry $path $want[$path][$name] $name } }
    }
}

# Does the change, and puts the registry back when it fails.
function Invoke-Whole([scriptblock]$change) {
    $was = Read-Tree
    try { & $change }
    catch {
        $why = $_.Exception.Message
        try { Restore-Tree $was } catch { Stop-With "$why And the registry could not be put back ($($_.Exception.Message)): run this again." }
        Stop-With "The sound settings could not be changed ($why). They are as they were."
    }
}

# ---- files

function Get-Sum([string]$path) {
    $sha = [Security.Cryptography.SHA256]::Create(); $file = [IO.File]::Open($path, 'Open', 'Read', 'Read')
    try { return ([BitConverter]::ToString($sha.ComputeHash($file)) -replace '-', '').ToLowerInvariant() } finally { $file.Close(); $sha.Dispose() }
}

function Test-Files([string]$folder, $sums) {
    foreach ($path in $sums.Keys) {
        $file = Join-Path $folder $path
        try { if (-not [IO.File]::Exists($file) -or (Get-Sum $file) -cne $sums[$path]) { return $path } } catch { return $path }
    }
    return $null
}

function Write-Whole([string]$path, [string]$content) {
    $new = "$path.new"; $file = [IO.File]::Create($new)
    try { $bytes = $text.GetBytes($content); $file.Write($bytes, 0, $bytes.Length); $file.Flush($true) } finally { $file.Close() }
    if ([IO.File]::Exists($path)) { [IO.File]::Replace($new, $path, [NullString]::Value) } else { [IO.File]::Move($new, $path) }
}

function Test-Ours($entry) {     # a sound that stands in our folder
    return ($null -ne $entry) -and ([Environment]::ExpandEnvironmentVariables([string]$entry[1])).StartsWith("$place\", [StringComparison]::OrdinalIgnoreCase)
}

# Did we choose this? A person may also give one of our files to an event, such as the click, and that is their choice.
function Test-Given($tree, [string]$event, $entry, $keys) {
    if (-not (Test-Ours $entry)) { return $false }
    foreach ($key in $keys) { if (Same-Entry (Get-Entry $tree "Apps\$event\$key") $entry) { return $true } }
    return $false
}

function Read-Before {
    if (-not [IO.File]::Exists($before)) { return $null }
    $said = [IO.File]::ReadAllText($before, $text) | ConvertFrom-Json
    $events = @{}
    foreach ($one in $said.events) { $events[$one.event] = if ($one.there) { , @($one.kind, $one.value) } else { $null } }
    return @{ scheme = $(if ($said.scheme.there) { , @($said.scheme.kind, $said.scheme.value) } else { $null }); events = $events; silent = @($said.silent); keys = @($said.keys) }
}

function Write-Before($known) {
    $say = { param($entry) if ($null -eq $entry) { @{ there = $false } } else { @{ there = $true; kind = $entry[0]; value = $entry[1] } } }
    $events = foreach ($event in ($known.events.Keys | Sort-Object)) { (& $say $known.events[$event]) + @{ event = $event } }
    Write-Whole $before (@{ scheme = (& $say $known.scheme); events = @($events); silent = @($known.silent); keys = @($known.keys) } | ConvertTo-Json -Depth 5)
}

# "none", "ours" or "other". A run that was ended at its first step leaves a folder with nothing in it, or with half a note.
function Get-Owner {
    if ([IO.File]::Exists($note)) { return 'ours' }
    if ([IO.File]::Exists($place)) { return 'other' }
    if (-not [IO.Directory]::Exists($place)) { return 'none' }
    if (@([IO.Directory]::GetFileSystemEntries($place) | Where-Object { $_ -ne "$note.new" }).Count) { return 'other' }
    return 'ours'
}

# Takes away what nobody names any more, and says what stays.
function Clear-Files([string]$keep) {
    $named = @{}
    $tree = Read-Tree
    foreach ($path in $tree.Keys) { $entry = Get-Entry $tree $path; if (Test-Ours $entry) { $named[[Environment]::ExpandEnvironmentVariables([string]$entry[1]).ToLowerInvariant()] = $true } }
    $stay = @()
    foreach ($half in "$before.new", "$note.new") { [IO.File]::Delete($half) }
    foreach ($folder in @([IO.Directory]::GetDirectories($place))) {
        $name = Split-Path -Leaf $folder
        if ($name -eq $keep -or $name -notmatch '^(\d+\.\d+\.\d+|\.(new|old)-.*)$') { continue }
        if ($name -like '.new-*') { [IO.Directory]::Delete($folder, $true); continue }     # a copy that was never finished
        $list = Join-Path $folder 'SHA256SUMS'
        $sums = @{}
        if ([IO.File]::Exists($list)) { foreach ($line in [IO.File]::ReadAllLines($list, $text)) { $sums[$line.Substring(66).Replace('/', '\')] = $line.Substring(0, 64) } }
        $kept = @()
        foreach ($path in $sums.Keys) {
            $file = Join-Path $folder $path
            if (-not [IO.File]::Exists($file)) { continue }
            try { if ($named.ContainsKey($file.ToLowerInvariant()) -or (Get-Sum $file) -cne $sums[$path]) { $kept += $file } else { [IO.File]::Delete($file) } } catch { $kept += $file }     # a file that somebody changed is theirs
        }
        if (-not $kept.Count) { if ([IO.File]::Exists($list)) { [IO.File]::Delete($list) } }
        foreach ($sub in @([IO.Directory]::GetDirectories($folder, '*', 'AllDirectories') | Sort-Object Length -Descending) + $folder) { if (-not [IO.Directory]::GetFileSystemEntries($sub).Length) { [IO.Directory]::Delete($sub) } }
        $stay += $kept
    }
    return , $stay
}

# ---- in

function Install-Sounds([string]$chosen) {
    $list = Join-Path $here 'SHA256SUMS'
    $damaged = 'of the download is missing or damaged. Take the ZIP again. Nothing was changed.'
    if (-not [IO.File]::Exists($list)) { Stop-With "SHA256SUMS $damaged" }
    $sums = @{}
    foreach ($line in [IO.File]::ReadAllLines($list, $text)) { $sums[$line.Substring(66).Replace('/', '\')] = $line.Substring(0, 64) }
    $bad = Test-Files $here $sums
    if ($bad -or -not $sums.ContainsKey('scheme.json')) { Stop-With "$(if ($bad) { $bad } else { 'scheme.json' }) $damaged" }
    $plan = [IO.File]::ReadAllText((Join-Path $here 'scheme.json'), $text) | ConvertFrom-Json
    $sets = @($plan.sets)
    if (@($sets | ForEach-Object { $_.id }) -cnotcontains $chosen) { Stop-With "There is no set $chosen. Choose one of: $(($sets | ForEach-Object { $_.id }) -join ', '). Nothing was changed." }

    $tree = Read-Tree
    if (-not $tree.ContainsKey('Apps\.Default')) { Stop-With 'This Windows has no list of sounds. Nothing was changed.' }
    foreach ($one in $sets) { if ($tree.ContainsKey("Names\$($one.key)") -and -not $tree["Names\$($one.key)"].ContainsKey($mark)) { Stop-With "There is a sound scheme $($one.key) already that is not from here. Nothing was changed." } }
    if ((Get-Owner) -eq 'other') { Stop-With "$place is there already and is not from here. Nothing was changed." }

    # the files, in a folder of this version: nothing that plays now is written over
    $version = $plan.version; $home_ = Join-Path $place $version; $fresh = -not [IO.Directory]::Exists($place); $old = $null; $new = Join-Path $place ".new-$PID"; $moved = $false
    try {
        [void][IO.Directory]::CreateDirectory($place)
        if (-not [IO.File]::Exists($note)) { Write-Whole $note "The sounds of https://sounds.impossibleos.co/ for the sound settings of Windows. install.ps1 -Remove takes them out.`r`n" }
        if (-not [IO.Directory]::Exists($home_) -or (Test-Files $home_ $sums) -or -not [IO.File]::Exists((Join-Path $home_ 'SHA256SUMS'))) {
            foreach ($path in $sums.Keys) {
                $file = Join-Path $new $path
                [void][IO.Directory]::CreateDirectory((Split-Path -Parent $file))
                [IO.File]::Copy((Join-Path $here $path), $file, $true)
            }
            [IO.File]::Copy($list, (Join-Path $new 'SHA256SUMS'), $true)
            $bad = Test-Files $new $sums
            if ($bad) { Stop-With "$bad did not arrive whole" }
            if ([IO.Directory]::Exists($home_)) { $old = Join-Path $place ".old-$PID"; [IO.Directory]::Move($home_, $old) }
            [IO.Directory]::Move($new, $home_); $moved = $true
        }

        # what was chosen before: a value that is ours already keeps what was written down for it
        $known = Read-Before
        if ($null -eq $known) { $known = @{ scheme = $null; events = @{}; silent = @(); keys = @() } ; $first = $true } else { $first = $false }
        $was = Get-Entry $tree ''
        $ours = -not $first -and $null -ne $was -and @($sets | ForEach-Object { $_.key }) -contains $was[1]
        if (-not $ours) { $known.scheme = $was }
        $mapped = @{}
        $asked = @{}                                                         # what a person may give an event that we leave empty
        foreach ($one in $plan.events) { $mapped["$($one.event)"] = "$($one.sound)"; $asked["$($one.event)"] = "$($one.asked)" }
        $here_events = @($tree.Keys | Where-Object { $_ -match '^Apps\\[^\\]+\\[^\\]+$' })
        $silent = @()
        foreach ($path in $here_events) {
            $event = $path.Substring(5)
            if (-not $mapped.ContainsKey($event)) { continue }
            $now = Get-Current $tree $event
            $already = (Test-Ours $now) -or ($ours -and $known.silent -contains $event -and (Same-Entry $now @('String', '')))
            if (-not $already -or -not $known.events.ContainsKey($event)) { $known.events[$event] = $now }
            if (-not $mapped[$event]) { $silent += $event }
        }
        $known.silent = $silent
        $known.keys = @($sets | ForEach-Object { $_.key })
        $older = if ([IO.File]::Exists($before)) { [IO.File]::ReadAllText($before, $text) } else { $null }
        Write-Before $known
        try {
            Invoke-Whole {
                Set-Entry '' @('String', @($sets | Where-Object { $_.id -ceq $chosen })[0].key)     # first: when this run is ended, -Remove knows whose silence it finds
                foreach ($one in $sets) {
                    Set-Entry "Names\$($one.key)" @('String', $version) $mark
                    Set-Entry "Names\$($one.key)" @('String', $one.name)
                    foreach ($path in $here_events) {
                        $event = $path.Substring(5)
                        $value = if (-not $mapped.ContainsKey($event)) { Get-Current $tree $event } elseif ($mapped[$event]) { , @('String', "$home_\sounds\$($one.id)\$($mapped[$event]).wav") } else { , @('String', '') }
                        if ($null -eq $value -or $value[0] -eq 'NoKey') { $value = @('String', '') }     # the window of Windows then leaves it empty, as it is
                        Set-Entry "$path\$($one.key)" $value
                        if ($one.id -cne $chosen -or -not $mapped.ContainsKey($event)) { continue }
                        if ($asked[$event] -and (Test-Ours (Get-Current $tree $event))) { $value = @('String', "$home_\sounds\$chosen\$($asked[$event]).wav") }     # the click that somebody asked for, now of this set
                        Set-Entry "$path\.Current" $value
                    }
                }
            }
        } catch {
            if ($null -eq $older) { [IO.File]::Delete($before) } else { Write-Whole $before $older }
            throw
        }
    } catch {
        $why = $_.Exception.Message
        try {
            if ($moved) { [IO.Directory]::Delete($home_, $true) }
            if ($old -and [IO.Directory]::Exists($old)) { [IO.Directory]::Move($old, $home_) }
            if ([IO.Directory]::Exists($new)) { [IO.Directory]::Delete($new, $true) }
            if ($fresh -and [IO.Directory]::Exists($place)) { [IO.Directory]::Delete($place, $true) }
        } catch { $why += " Some files could not be taken away again: $($_.Exception.Message)" }
        Stop-With "The sounds were not put in: $why"
    }
    $stay = Clear-Files $version
    Write-Output "The three schemes are in. Chosen: $chosen. Windows plays it from now on."
    Write-Output 'You find them under Settings, System, Sound, More sound settings, Sounds.'
    if ($stay.Count) { Write-Output 'These files of before stay, because a sound or a scheme of yours names them, you changed them or a program has them open:'; $stay | ForEach-Object { Write-Output "  $_" } }
}

# ---- out

function Remove-Sounds {
    $known = Read-Before; $tree = Read-Tree
    $keys = @($tree.Keys | Where-Object { $_ -match '^Names\\[^\\]+$' -and $tree[$_].ContainsKey($mark) } | ForEach-Object { $_.Substring(6) })
    if ($null -eq $known -and -not $keys.Count -and (Get-Owner) -ne 'ours') { Write-Output 'There is nothing to take out.'; return }
    if ($null -eq $known) { $known = @{ scheme = $null; events = @{}; silent = @(); keys = @() } }
    $keys = @(@($keys) + @($known.keys) | Sort-Object -Unique)     # a run that was ended early has not given all of them a name
    Invoke-Whole {
        $now = Get-Entry $tree ''; $chosen = $null -ne $now -and $keys -contains $now[1]
        foreach ($event in $known.events.Keys) {
            $entry = Get-Current $tree $event
            if ((Test-Given $tree $event $entry $keys) -or ($chosen -and $known.silent -contains $event -and (Same-Entry $entry @('String', '')))) {
                $was = $known.events[$event]
                Set-Entry "Apps\$event\.Current" $was
                if (-not (Same-Entry (Read-Current $event) $was)) { Stop-With "$event did not take back its sound" }
            }
        }
        if ($chosen) { Set-Entry '' $known.scheme }
        foreach ($key in $keys) {
            foreach ($path in @($tree.Keys | Where-Object { $_ -match "^Apps\\[^\\]+\\[^\\]+\\$([regex]::Escape($key))$" })) { Remove-Key $path }
            Remove-Key "Names\$key"
        }
    }
    $stay = Clear-Files ''
    [IO.File]::Delete($before)
    if ($stay.Count) {
        Write-Output "What was chosen before is chosen again. These files stay, because a sound or a scheme of yours names them, you changed them or a program has them open:"
        $stay | ForEach-Object { Write-Output "  $_" }
        return
    }
    [IO.File]::Delete($note)
    if (-not [IO.Directory]::GetFileSystemEntries($place).Length) { [IO.Directory]::Delete($place) }
    Write-Output 'The sounds are gone, and what was chosen before is chosen again.'
}

try {
    if ($Rest -or ($Remove -and $Set) -or (-not $Remove -and -not $Set)) { Stop-With 'Say which set: .\install.ps1 -Set four-notes (or endless-rise, or silk). To take them out: .\install.ps1 -Remove' }
    $one = New-Object Threading.Mutex $false, "Local\Impossible Sounds $Test"     # one run at a time; Windows lets it go with the run, however that ends
    try { $free = $one.WaitOne(0) } catch [Threading.AbandonedMutexException] { $free = $true }
    if (-not $free) { Stop-With 'Another run of this script is still going. Nothing was changed.' }
    if ($Remove) { Remove-Sounds } else { Install-Sounds $Set }
    exit 0
} catch {
    [Console]::Error.WriteLine("install.ps1: $($_.Exception.Message)")
    exit 1
}
