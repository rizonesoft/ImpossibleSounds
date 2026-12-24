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
$lent = 'This folder was here before the sounds, and it stays when they go.'
$torn = $false                                                               # the registry could not be put back: then what is written down stays, for the next run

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
        try { Restore-Tree $was } catch { $script:torn = $true; Stop-With "$why And the registry could not be put back ($($_.Exception.Message)): run this again." }
        Stop-With "The sound settings could not be changed ($why). They are as they were."
    }
}

# ---- files

function Get-Sum([string]$path) {
    $sha = [Security.Cryptography.SHA256]::Create(); $file = [IO.File]::Open($path, 'Open', 'Read', 'Read')
    try { return ([BitConverter]::ToString($sha.ComputeHash($file)) -replace '-', '').ToLowerInvariant() } finally { $file.Close(); $sha.Dispose() }
}

# SHA256SUMS as {path: checksum}; $null when it is not there or a line of it is not one of ours.
function Read-Sums([string]$list) {
    if (-not [IO.File]::Exists($list)) { return $null }
    $sums = New-Object 'Collections.Generic.SortedDictionary[string,string]' ([StringComparer]::Ordinal)
    foreach ($line in [IO.File]::ReadAllLines($list, $text)) {
        if ($line -cnotmatch '^([0-9a-f]{64})  ((?:[a-z0-9-]+/)*[A-Za-z0-9-]+(?:\.[a-z0-9]+)?)$') { return $null }
        $sums[$Matches[2].Replace('/', '\')] = $Matches[1]
    }
    return , $sums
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

function Test-Sound($entry, [string]$sound) { return (Test-Ours $entry) -and [IO.Path]::GetFileName([string]$entry[1]) -eq "$sound.wav" }

# Did we choose this? A person may also give one of our files to an event, such as the click, and that is their choice.
# The name of the sound says it, and not the folder: a run that was ended may have left the one of another version or set.
function Test-Given($tree, [string]$event, $entry, $keys) {
    if (-not (Test-Ours $entry)) { return $false }
    foreach ($key in $keys) { $ours = Get-Entry $tree "Apps\$event\$key"; if ((Test-Ours $ours) -and (Test-Sound $entry ([IO.Path]::GetFileNameWithoutExtension([string]$ours[1])))) { return $true } }
    return $false
}

# A run was ended between making the key of an event that had none and writing its value.
function Test-Begun($now, $was) { return ($null -eq $now) -and ($null -ne $was) -and ($was[0] -eq 'NoKey') }

function Read-Before {
    if (-not [IO.File]::Exists($before)) { return $null }
    $said = [IO.File]::ReadAllText($before, $text) | ConvertFrom-Json
    $events = @{}
    foreach ($one in $said.events) { $events[$one.event] = if ($one.there) { , @($one.kind, $one.value) } else { $null } }
    return @{ scheme = $(if ($said.scheme.there) { , @($said.scheme.kind, $said.scheme.value) } else { $null }); events = $events; silent = @($said.silent); keys = @($said.keys) }
}

function Write-Before($known) {
    $say = { param($event, $entry) [ordered]@{ event = $event; there = ($null -ne $entry); kind = $(if ($null -ne $entry) { $entry[0] }); value = $(if ($null -ne $entry) { $entry[1] }) } }
    $events = foreach ($event in ($known.events.Keys | Sort-Object)) { & $say $event $known.events[$event] }
    Write-Whole $before ([ordered]@{ scheme = (& $say '' $known.scheme); events = @($events); silent = @($known.silent); keys = @($known.keys) } | ConvertTo-Json -Depth 5)
}

# "none", "ours", "empty" or "other". An empty one is the person's: the sounds may stand in it, and it is still there when they are gone.
function Get-Owner {
    if ([IO.File]::Exists($note)) { return 'ours' }
    if ([IO.File]::Exists($place)) { return 'other' }
    if (-not [IO.Directory]::Exists($place)) { return 'none' }
    if (@([IO.Directory]::GetFileSystemEntries($place) | Where-Object { $_ -ne "$note.new" }).Count) { return 'other' }
    return 'empty'
}

# Our folder comes and goes with its note inside, under a name beside its own: so one without a note is never ours, whenever a run was ended.
function New-Place {
    $words = "The sounds of https://sounds.impossibleos.co/ for the sound settings of Windows. install.ps1 -Remove takes them out.`r`n"
    if ([IO.Directory]::Exists($place)) { Write-Whole $note "$words$lent`r`n"; return }
    $new = "$place.new-$PID"
    [void][IO.Directory]::CreateDirectory($new)
    Write-Whole (Join-Path $new (Split-Path -Leaf $note)) $words
    [IO.Directory]::Move($new, $place)
}

function Remove-Place {
    if ([IO.File]::ReadAllText($note, $text).Contains($lent) -or [IO.Directory]::GetFileSystemEntries($place).Length -gt 1) {
        [IO.File]::Delete($note)
        return
    }
    try {
        [IO.Directory]::Move($place, "$place.old-$PID")
    } catch { Stop-With "The sounds are gone, and what was chosen before is chosen again. Only the empty folder $place could not be taken away: a program uses it. Close that program and run this again." }
    Clear-Beside
}

function Clear-Beside {     # what a run that was ended left beside the folder: nothing, or our note and nothing else
    $parent = Split-Path -Parent $place; $leaf = Split-Path -Leaf $note
    if (-not [IO.Directory]::Exists($parent)) { return }
    foreach ($folder in [IO.Directory]::GetDirectories($parent, "$(Split-Path -Leaf $place).*")) {
        if ($folder.Substring($place.Length) -notmatch '^\.(new|old)-\d+$') { continue }
        $inside = @([IO.Directory]::GetFileSystemEntries($folder) | ForEach-Object { Split-Path -Leaf $_ })
        if (@($inside | Where-Object { $_ -ne $leaf -and $_ -ne "$leaf.new" }).Count) { continue }
        foreach ($name in $inside) {
            [IO.File]::Delete((Join-Path $folder $name))
        }
        [IO.Directory]::Delete($folder)
    }
}

function Get-Folders([string]$keep) { return @([IO.Directory]::GetDirectories($place) | Where-Object { $name = Split-Path -Leaf $_; $name -ne $keep -and $name -match '^(\d+\.\d+\.\d+|\.old-\d+)$' }) }

# Refuses before anything is changed when a file could not be taken away later: a program has it open, or the folder may not be written.
function Assert-Free([string]$keep) {
    if (-not [IO.Directory]::Exists($place)) { return }
    $folders = @($place)
    foreach ($folder in Get-Folders $keep) {
        $sums = Read-Sums (Join-Path $folder 'SHA256SUMS')
        if ($null -eq $sums) { continue }
        foreach ($path in @($sums.Keys) + 'SHA256SUMS') {
            $file = Join-Path $folder $path
            if (-not [IO.File]::Exists($file)) { continue }
            try { [IO.File]::Open($file, 'Open', 'ReadWrite', 'None').Close() } catch { Stop-With "$file cannot be changed now: a program has it open, or it is protected. Close that program and run this again. Nothing was changed." }
            $folders += Split-Path -Parent $file
        }
    }
    foreach ($folder in @($folders | Sort-Object -Unique)) {     # Windows takes this file away when it is closed, also when the run ends here
        try { [IO.FileStream]::new((Join-Path $folder ".free-$PID"), [IO.FileMode]::CreateNew, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None, 8, [IO.FileOptions]::DeleteOnClose).Close() } catch { Stop-With "$folder cannot be written. Nothing was changed." }
    }
}

# Takes away what nobody names any more, and says what stays. $also: values that are written down and come back one day.
function Clear-Files([string]$keep, $also = @()) {
    $named = @{}
    $tree = Read-Tree
    foreach ($entry in @($tree.Keys | ForEach-Object { , (Get-Entry $tree $_) }) + @($also)) { if (Test-Ours $entry) { $named[[Environment]::ExpandEnvironmentVariables([string]$entry[1]).ToLowerInvariant()] = $true } }
    $stay = @()
    foreach ($half in "$before.new", "$note.new") { [IO.File]::Delete($half) }
    foreach ($folder in @([IO.Directory]::GetDirectories($place, '.new-*'))) {     # a copy that was never finished: it has our mark, or nothing in it yet
        if ((Split-Path -Leaf $folder) -match '^\.new-\d+$' -and ([IO.File]::Exists((Join-Path $folder $mark)) -or -not [IO.Directory]::GetFileSystemEntries($folder).Length)) { [IO.Directory]::Delete($folder, $true) }
    }
    foreach ($folder in Get-Folders $keep) {
        $list = Join-Path $folder 'SHA256SUMS'
        $sums = Read-Sums $list
        if ($null -eq $sums) {
            if ([IO.Directory]::GetFiles($folder, '*', 'AllDirectories').Length) { continue }     # not from here
            $sums = @{}
        }
        $kept = @()
        foreach ($path in $sums.Keys) {
            $file = Join-Path $folder $path
            if (-not [IO.File]::Exists($file)) { continue }
            try { if ($named.ContainsKey($file.ToLowerInvariant()) -or (Get-Sum $file) -cne $sums[$path]) { $kept += $file } else { [IO.File]::Delete($file) } } catch { $kept += $file }     # a file that somebody changed is theirs
        }
        try {
            if (-not $kept.Count) { [IO.File]::Delete($list) }
            foreach ($sub in @([IO.Directory]::GetDirectories($folder, '*', 'AllDirectories') | Sort-Object Length -Descending) + $folder) { if (-not [IO.Directory]::GetFileSystemEntries($sub).Length) { [IO.Directory]::Delete($sub) } }
        } catch { $kept += $list }
        $stay += $kept
    }
    return , $stay
}

# ---- in

function Install-Sounds([string]$chosen) {
    $list = Join-Path $here 'SHA256SUMS'
    $damaged = 'of the download is missing or damaged. Take the ZIP again. Nothing was changed.'
    $sums = Read-Sums $list
    if ($null -eq $sums) { Stop-With "SHA256SUMS $damaged" }
    $bad = Test-Files $here $sums
    if ($bad -or -not $sums.ContainsKey('scheme.json')) { Stop-With "$(if ($bad) { $bad } else { 'scheme.json' }) $damaged" }
    $plan = [IO.File]::ReadAllText((Join-Path $here 'scheme.json'), $text) | ConvertFrom-Json
    foreach ($path in $plan.files) { if (-not $sums.ContainsKey($path.Replace('/', '\'))) { Stop-With "The line of $path in SHA256SUMS $damaged" } }     # a list that lost its end
    $sets = @($plan.sets)
    if (@($sets | ForEach-Object { $_.id }) -cnotcontains $chosen) { Stop-With "There is no set $chosen. Choose one of: $(($sets | ForEach-Object { $_.id }) -join ', '). Nothing was changed." }

    $tree = Read-Tree
    if (-not $tree.ContainsKey('Apps\.Default')) { Stop-With 'This Windows has no list of sounds. Nothing was changed.' }
    foreach ($one in $sets) { if ($tree.ContainsKey("Names\$($one.key)") -and $tree["Names\$($one.key)"].Count -and -not $tree["Names\$($one.key)"].ContainsKey($mark)) {     # one without any value is where a run of ours was ended
        Stop-With "There is a sound scheme $($one.key) already that is not from here. Nothing was changed." } }
    $owner = Get-Owner
    if ($owner -eq 'other') { Stop-With "$place is there already and is not from here. Nothing was changed." }

    Assert-Free $plan.version

    # the files, in a folder of this version: nothing that plays now is written over, and only a damaged file is replaced
    $version = $plan.version; $home_ = Join-Path $place $version; $new = Join-Path $place ".new-$PID"; $old = Join-Path $place ".old-$PID"
    $moved = $false; $aside = @(); $put = @(); $listed = $null
    try {
        Clear-Beside
        if ($owner -ne 'ours') { New-Place }
        $there = [IO.Directory]::Exists($home_)
        $need = @($sums.Keys | Where-Object { -not $there -or (Test-Files $home_ @{ $_ = $sums[$_] }) })
        if ($need.Count) {
            [void][IO.Directory]::CreateDirectory($new)
            [IO.File]::WriteAllText((Join-Path $new $mark), '')
            $copy = Join-Path $new $version
            $part = @{}
            foreach ($path in $need) {
                $file = Join-Path $copy $path; $part[$path] = $sums[$path]
                [void][IO.Directory]::CreateDirectory((Split-Path -Parent $file))
                [IO.File]::Copy((Join-Path $here $path), $file, $true)
            }
            [IO.File]::Copy($list, (Join-Path $copy 'SHA256SUMS'), $true)
            $bad = Test-Files $copy $part
            if ($bad) { Stop-With "$bad did not arrive whole" }
            if (-not $there) {
                [IO.Directory]::Move($copy, $home_); $moved = $true
            } else {
                foreach ($path in $need) {
                    $file = Join-Path $home_ $path; $away = Join-Path $old $path
                    if ([IO.File]::Exists($file)) {                          # the person may have changed it: it stays, beside the others
                        [void][IO.Directory]::CreateDirectory((Split-Path -Parent $away))
                        if (-not $aside.Count) { [IO.File]::Copy($list, (Join-Path $old 'SHA256SUMS'), $true) }
                        [IO.File]::Move($file, $away); $aside += $path
                    }
                    [void][IO.Directory]::CreateDirectory((Split-Path -Parent $file))
                    [IO.File]::Move((Join-Path $copy $path), $file); $put += $path
                }
            }
            [IO.Directory]::Delete($new, $true)
        }
        $inside = Join-Path $home_ 'SHA256SUMS'
        if (-not [IO.File]::Exists($inside) -or (Get-Sum $inside) -cne (Get-Sum $list)) {
            $listed = if ([IO.File]::Exists($inside)) { [IO.File]::ReadAllText($inside, $text) } else { '' }
            Write-Whole $inside ([IO.File]::ReadAllText($list, $text))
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
            $had = $known.events.ContainsKey($event)
            $already = $had -and ((Test-Given $tree $event $now $known.keys) -or ($asked[$event] -and (Test-Sound $now $asked[$event])) -or
                ($ours -and $known.silent -contains $event -and (Same-Entry $now @('String', ''))) -or ($ours -and (Test-Begun $now $known.events[$event])))
            if (-not $already) { $known.events[$event] = $now }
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
                        if ($asked[$event] -and (Test-Sound (Get-Current $tree $event) $asked[$event])) { $value = @('String', "$home_\sounds\$chosen\$($asked[$event]).wav") }     # the click that somebody asked for, now of this set
                        Set-Entry "$path\.Current" $value
                    }
                }
            }
        } catch {
            if (-not $torn) { if ($null -eq $older) { [IO.File]::Delete($before) } else { Write-Whole $before $older } }
            throw
        }
    } catch {
        $why = $_.Exception.Message
        try {
            if (-not $torn) {
                if ($null -ne $listed) { if ($listed) { Write-Whole $inside $listed } else { [IO.File]::Delete($inside) } }
                foreach ($path in $put) { [IO.File]::Delete((Join-Path $home_ $path)) }
                foreach ($path in $aside) { [IO.File]::Move((Join-Path $old $path), (Join-Path $home_ $path)) }
                if ($moved) { [IO.Directory]::Delete($home_, $true) }
                foreach ($folder in $new, $old) { if ([IO.Directory]::Exists($folder)) { [IO.Directory]::Delete($folder, $true) } }
                foreach ($half in "$before.new", "$note.new") { if ([IO.File]::Exists($half)) { [IO.File]::Delete($half) } }
                if ($owner -ne 'ours' -and [IO.File]::Exists($note)) { Remove-Place }
                Clear-Beside
            }
        } catch { $why += " Some files could not be taken away again: $($_.Exception.Message)" }
        Stop-With "The sounds were not put in: $why"
    }
    $stay = Clear-Files $version @($known.events.Values | ForEach-Object { , $_ })
    Write-Output "The three schemes are in. Chosen: $chosen. Windows plays it from now on."
    Write-Output 'You find them under Settings, System, Sound, More sound settings, Sounds.'
    if ($stay.Count) { Write-Output 'These files of before stay, because a sound or a scheme of yours names them, you changed them or a program has them open:'; $stay | ForEach-Object { Write-Output "  $_" } }
}

# ---- out

function Remove-Sounds {
    Clear-Beside
    $known = Read-Before; $tree = Read-Tree
    $keys = @($tree.Keys | Where-Object { $_ -match '^Names\\[^\\]+$' -and $tree[$_].ContainsKey($mark) } | ForEach-Object { $_.Substring(6) })
    if ($null -eq $known -and -not $keys.Count -and (Get-Owner) -ne 'ours') { Write-Output 'There is nothing to take out.'; return }
    if ($null -eq $known) { $known = @{ scheme = $null; events = @{}; silent = @(); keys = @() } }
    $keys = @(@($keys) + @($known.keys) | Sort-Object -Unique)     # a run that was ended early has not given all of them a name
    Assert-Free ''
    $back = @{}
    Invoke-Whole {
        $now = Get-Entry $tree ''; $chosen = $null -ne $now -and $keys -contains $now[1]
        foreach ($event in $known.events.Keys) {
            $entry = Get-Current $tree $event; $was = $known.events[$event]
            # a scheme that the person saved under a name of their own and chose: what it says is their choice, also with files of ours
            if (-not $chosen -and $null -ne $now -and -not $now[1].StartsWith('.') -and $tree.ContainsKey("Apps\$event\$($now[1])") -and (Same-Entry (Get-Entry $tree "Apps\$event\$($now[1])") $entry)) { continue }
            if ((Test-Given $tree $event $entry $keys) -or ($chosen -and $known.silent -contains $event -and (Same-Entry $entry @('String', ''))) -or ($chosen -and (Test-Begun $entry $was))) {
                Set-Entry "Apps\$event\.Current" $was; $back[$event] = $was
            }
        }
        if ($chosen) { Set-Entry '' $known.scheme }
        foreach ($key in $keys) {
            foreach ($path in @($tree.Keys | Where-Object { $_ -match "^Apps\\[^\\]+\\[^\\]+\\$([regex]::Escape($key))$" })) { Remove-Key $path }
            Remove-Key "Names\$key"
        }
        $tree = Read-Tree     # read back before what is written down goes
        if ($chosen -and -not (Same-Entry (Get-Entry $tree '') $known.scheme)) { Stop-With 'the scheme of before is not chosen again' }
        foreach ($event in $back.Keys) { if (-not (Same-Entry (Get-Current $tree $event) $back[$event])) { Stop-With "$event did not take back its sound" } }
    }
    $stay = Clear-Files ''
    [IO.File]::Delete($before)
    if ($stay.Count) {
        Write-Output "What was chosen before is chosen again. These files stay, because a sound or a scheme of yours names them, you changed them or a program has them open:"
        $stay | ForEach-Object { Write-Output "  $_" }
        return
    }
    if ([IO.File]::Exists($note)) { Remove-Place }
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
