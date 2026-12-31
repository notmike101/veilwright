# Windows PowerShell 5.1. Renders a neutral rehearsal line silently.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$dir = [IO.Directory]::CreateDirectory((Join-Path $PSScriptRoot '.local'))
$file = Join-Path $dir.FullName 'voice-test.wav'
$speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $speaker.SetOutputToWaveFile($file)
    $timer = [Diagnostics.Stopwatch]::StartNew()
    $speaker.Speak('Take your time. The room is quiet.')
    $speaker.SetOutputToNull()
    $timer.Stop()
} finally {
    $speaker.Dispose()
}
$bytes = [IO.File]::ReadAllBytes($file)
if ([Text.Encoding]::ASCII.GetString($bytes,0,4) -ne 'RIFF' -or
    [Text.Encoding]::ASCII.GetString($bytes,8,4) -ne 'WAVE' -or
    $bytes.Length -lt 1024) { throw 'Expected WAV output' }
Write-Output "WAV bytes $($bytes.Length), render time $($timer.ElapsedMilliseconds) ms"
