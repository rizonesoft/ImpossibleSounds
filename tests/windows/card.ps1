# GitHub's Windows has no sound card. This puts the virtual one of VB-Audio in, so that Windows can play a file; for that computer alone.
$ErrorActionPreference = 'Stop'
if ($env:GITHUB_ACTIONS -ne 'true' -or $env:RUNNER_ENVIRONMENT -ne 'github-hosted') { throw 'only for a computer of GitHub' }
$place = Join-Path $env:RUNNER_TEMP 'card'
$null = New-Item -ItemType Directory $place
$zip = Join-Path $place 'card.zip'
Invoke-WebRequest 'https://download.vb-audio.com/Download_CABLE/VBCABLE_Driver_Pack45.zip' -OutFile $zip -MaximumRetryCount 3 -RetryIntervalSec 5
if ((Get-FileHash $zip).Hash -ne 'B950E39F01AF1D04EA623C8F6D8EB9B6EA5C477C637295FABF20631C85116BFB') { throw 'the driver is another file than the one that was looked at' }
Expand-Archive $zip $place
$signed = Get-AuthenticodeSignature (Join-Path $place 'vbaudio_cable64_win10.cat')
if ($signed.Status -ne 'Valid') { throw "the signature of the driver is $($signed.Status)" }
$store = [Security.Cryptography.X509Certificates.X509Store]::new('TrustedPublisher', 'LocalMachine')
$store.Open('ReadWrite'); $store.Add($signed.SignerCertificate); $store.Close()     # Windows then asks nobody
$run = Start-Process (Join-Path $place 'VBCABLE_Setup_x64.exe') -ArgumentList '-i', '-h' -PassThru -NoNewWindow
if (-not $run.WaitForExit(120000)) { $run.Kill($true); throw 'the setup of the driver does not end' }
Restart-Service AudioEndpointBuilder -Force
Start-Service Audiosrv
Add-Type -Namespace Win -Name Wave -MemberDefinition '[DllImport("winmm.dll")] public static extern uint waveOutGetNumDevs();'
$end = (Get-Date).AddSeconds(60)
while ([Win.Wave]::waveOutGetNumDevs() -lt 1) {
    if ((Get-Date) -gt $end) { Get-PnpDevice -Class MEDIA, AudioEndpoint -ErrorAction Continue | Out-String; throw 'there is still no sound card' }
    Start-Sleep 1
}
'a sound card is there'
