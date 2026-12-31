#requires -Version 7.3
# Destructive cases use a new fixture copy only. No engine, profiles or installed files.
param([Parameter(Mandatory)][ValidatePattern('^import-[a-f0-9]{32}$')][string]$Import,
      [Parameter(Mandatory)][string]$Phase2,[string]$Python='python',[string]$Grid)
$ErrorActionPreference='Stop'
$src=(Resolve-Path "$PSScriptRoot/../../.local/opening").Path
$source="$src/$Import"
& "$PSScriptRoot/native.ps1" -Import $Import -Phase2 $Phase2 -Python $Python
if ($Grid) {
    $tools=(Resolve-Path "$Phase2/lslib/Packed/Tools").Path
    $check="$PSScriptRoot/grid-check.ps1"
    & $check -Grid $Grid -Tools $tools -MapBounds 32,31.65368,65.69263,65.69263
    foreach ($bad in @(@(24,24,28,28),@(32.5,32,65,65),@(32,31,65,65),
                       @(32,32,66,67),@(32,32,200,200),@([double]::NaN,32,65,65))) {
        try {
            & $check -Grid $Grid -Tools $tools -MapBounds $bad
            throw 'Invalid bounds accepted'
        } catch {
            if ($_.Exception.Message -notin 'Map misses grid or exceeds surveyed bounds','Non-square map') { throw }
        }
    }
    Write-Output 'Accepted surveyed extent and rejected six bad map bounds.'
}
$run=(New-Item -ItemType Directory -Path "$src/negative-$([Guid]::NewGuid().ToString('N'))").FullName
$scripts="$run/gm-only/opening"
$work="$run/.local/opening"
$base="$work/$Import"
foreach ($dir in "$scripts/cards","$work/bindings-v2","$work/goals",$base,"$run/.local/studio") {
    [void][IO.Directory]::CreateDirectory($dir)
}
foreach ($name in 'native.ps1','convert.py','cook.py','grid-check.ps1') { [IO.File]::Copy("$PSScriptRoot/$name","$scripts/$name") }
foreach ($name in 'banner','templateThumbnail','thumbnail') {
    [IO.File]::Copy("$PSScriptRoot/cards/$name.png","$scripts/cards/$name.png")
}
foreach ($file in 'bindings-v2/manifest.json','goals/VW_Opening.txt') { [IO.File]::Copy("$src/$file","$work/$file") }
[IO.File]::Copy("$source/SHA256SUMS","$base/SHA256SUMS")
foreach ($tree in 'Data','Cook') {
    if (Get-ChildItem -LiteralPath "$source/$tree" -Recurse -Force | Where-Object LinkType) { throw 'Unexpected link' }
    Copy-Item -LiteralPath "$source/$tree" -Destination "$base/$tree" -Recurse
}
function Assert-VWRejected([string]$Reason,[switch]$Compiled) {
    try {
        & "$scripts/native.ps1" -Import $Import -Phase2 $Phase2 -Python $Python -Compiled:$Compiled
        throw 'Invalid build accepted'
    } catch {
        if ($_.Exception.Message -notlike "$Reason*") { throw }
        Write-Output "Rejected $Reason"
    }
}
& "$scripts/native.ps1" -Import $Import -Phase2 $Phase2 -Python $Python
Copy-Item -LiteralPath "$base/Data" -Destination "$run/.local/studio/data" -Recurse
$level="$run/.local/studio/data/Mods/VWStage01_a6f7bf50-11c4-46d8-b3e2-e3f2ffdd936b/Levels/VW_A01"
$probe=(Get-Item "$level/LightProbes/*.lsf").FullName
$bytes=[IO.File]::ReadAllBytes($probe)
$load=[LSLib.LS.ResourceLoadParameters]::FromGameVersion('DivinityOriginalSin2DE')
$save=[LSLib.LS.ResourceConversionParameters]::FromGameVersion('DivinityOriginalSin2DE')
$resource=[LSLib.LS.ResourceUtils]::LoadResource($probe,$load)
$obj=$resource.Regions['Templates'].Children['GameObjects'][0]
$attrs=$obj.Children['CaptureDescriptions'][0].Children['CaptureDesc'][0].Attributes
if ($attrs['Atmosphere'].Value -ceq '88e8bb21-4974-4327-bbf1-fe508575a630') {
    try {
        $attrs['DiffuseIBL'].Value='stale.dds'
        [LSLib.LS.ResourceUtils]::SaveResource($resource,$probe,$save)
        Assert-VWRejected 'Stale probe reference DiffuseIBL' -Compiled
        $obj.Children['Transform'][0].Attributes['Position'].Value=[single[]]@(0,0,0)
        [LSLib.LS.ResourceUtils]::SaveResource($resource,$probe,$save)
        Assert-VWRejected 'Off-centre lighting probe' -Compiled
    } finally {
        [IO.File]::WriteAllBytes($probe,$bytes)
    }
}
Assert-VWRejected 'Unbound VW_Walk' -Compiled
$manifest="$base/SHA256SUMS"
$original=[IO.File]::ReadAllText($manifest)
try {
    [IO.File]::WriteAllText($manifest,($original -replace '/Story/RawFiles/Goals/VW_Opening[.]txt','/Story/story.div.osi'))
    Assert-VWRejected 'Unexpected story file'
} finally {
    [IO.File]::WriteAllText($manifest,$original)
}
[IO.File]::AppendAllText("$base/Cook/VW_Walk.obj","# test")
Assert-VWRejected 'Changed cook mesh'
[IO.File]::AppendAllText("$scripts/cards/thumbnail.png","test")
Assert-VWRejected 'Stale scene art'
[IO.File]::AppendAllText("$work/goals/VW_Opening.txt","test")
Assert-VWRejected 'Wrong source'
Write-Output "Disposable negative fixture left at $run"
