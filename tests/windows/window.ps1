# Chooses a scheme in the sound window of Windows, as a person does: the page Sounds, the list "Sound Scheme", then OK.
#     window.ps1 -Name <the name of the scheme as the list shows it>
param([Parameter(Mandatory)][string]$Name)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
Add-Type -Namespace Win -Name Keys -MemberDefinition '[DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr SendMessageW(IntPtr h, uint m, IntPtr w, IntPtr l); [DllImport("user32.dll", CharSet = CharSet.Unicode, EntryPoint = "SendMessageW")] public static extern IntPtr GetText(IntPtr h, uint m, IntPtr w, System.Text.StringBuilder l);'
$AE = [System.Windows.Automation.AutomationElement]; $Any = [System.Windows.Automation.Condition]::TrueCondition
function Get-Tree($element) { $element.FindAll('Descendants', $Any) | ForEach-Object { '{0} | {1} | {2} | {3}' -f $_.Current.ControlType.ProgrammaticName, $_.Current.Name, $_.Current.AutomationId, $_.Current.ClassName } }
function Wait-For($what, [scriptblock]$look) {
    $end = (Get-Date).AddSeconds(30)
    do { $found = & $look; if ($found) { return $found }; Start-Sleep -Milliseconds 200 } while ((Get-Date) -lt $end)
    throw "$what does not come"
}
# The window belongs to a program of another kind of processor on GitHub's computer, where Windows offers no patterns; its messages work everywhere.
function Get-Shown { $text = New-Object Text.StringBuilder 300; $null = [Win.Keys]::GetText($handle, 0xD, [IntPtr]300, $text); $text.ToString() }
function Send-Key([int]$key) {
    foreach ($message in 0x100, 0x101) { $null = [Win.Keys]::SendMessageW($handle, $message, [IntPtr]$key, [IntPtr]::Zero) }
    Start-Sleep -Milliseconds 150
}
$before = @($AE::RootElement.FindAll('Children', $Any) | ForEach-Object { $_.Current.NativeWindowHandle })
Start-Process control.exe -ArgumentList 'mmsys.cpl,,2'
$window = $null
try {
    $window = Wait-For 'the sound window' { $AE::RootElement.FindAll('Children', $Any) | Where-Object { $_.Current.ClassName -eq '#32770' -and $before -notcontains $_.Current.NativeWindowHandle } | Select-Object -First 1 }
    $own = $window.Current.NativeWindowHandle
    $list = Wait-For 'the list of schemes' { $window.FindAll('Descendants', $Any) | Where-Object { $_.Current.ClassName -eq 'ComboBox' -and $_.Current.IsEnabled } | Select-Object -First 1 }
    $handle = [IntPtr]$list.Current.NativeWindowHandle
    Send-Key 0x24     # Home, then down until the name stands there
    $seen = @()
    while (($shown = Get-Shown) -ne $Name) {
        if ($seen -contains $shown) { throw "the list has only: $($seen -join ', ')" }
        $seen += $shown
        Send-Key 0x28
    }
    $ok = $window.FindAll('Children', $Any) | Where-Object { $_.Current.AutomationId -eq '1' } | Select-Object -First 1
    $null = [Win.Keys]::SendMessageW([IntPtr]$ok.Current.NativeWindowHandle, 0xF5, [IntPtr]::Zero, [IntPtr]::Zero)     # a click on OK
    $null = Wait-For 'the end of the window' { @($AE::RootElement.FindAll('Children', $Any) | ForEach-Object { $_.Current.NativeWindowHandle }) -notcontains $own }
    "chosen in the window of Windows: $Name"
}
catch {
    "FAILED: $_"
    'there is:'
    if ($window) { try { Get-Tree $window } catch { "no more: $_" } } else { $AE::RootElement.FindAll('Children', $Any) | ForEach-Object { '{0} | {1}' -f $_.Current.ClassName, $_.Current.Name } }
    exit 1
}
