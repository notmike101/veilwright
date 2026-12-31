#requires -Version 7.3
# Detached preparation experiment only. A scene start may affect adventurers as well as the GM.
param([Parameter(Mandatory)][string]$Phase2,[string]$Python='python',
      [ValidatePattern('\Anative-[0-9]+/saved[0-9]+\z')][string]$Capture='native-36/saved36')
$ErrorActionPreference='Stop'
$root=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$scratch="$root/.local"
$source="$scratch/$Capture"
foreach ($dir in $scratch,"$scratch/$($Capture.Split('/')[0])",$source,"$source/LevelCache") {
    $entry=Get-Item -LiteralPath $dir -Force
    if (!$entry.PSIsContainer -or $entry.LinkType -or ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'Expected a physical scratch directory'
    }
}
function Get-VWCaptureHash([string]$Folder) {
    $base=(Get-Item -LiteralPath $Folder).FullName
    $entries=@(Get-ChildItem -LiteralPath $base -Recurse -Force)
    if ($entries.Count -ne 10 -or ($entries | Where-Object { $_.LinkType -or ($_.Attributes -band [IO.FileAttributes]::ReparsePoint) })) {
        throw 'Expected one physical cache directory and nine files'
    }
    $files=$entries | Where-Object { !$_.PSIsContainer } | Sort-Object FullName
    $lines=($files | ForEach-Object {
        [IO.Path]::GetRelativePath($base,$_.FullName).Replace('\','/')+' '+(Get-FileHash -LiteralPath $_.FullName).Hash
    }) -join "`n"
    [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($lines)))
}
# Pin the disposable preparation capture including its scene ID, globals and module dependency.
$expected='BD1EE9ACD7A07494589BF7E12051BDCB4B817556A9D1A35B9AB36952D7EDF5B6'
if ((Get-VWCaptureHash $source) -cne $expected) { throw 'Wrong synthetic capture or stale cache' }
$Phase2=(Resolve-Path -LiteralPath $Phase2).Path
$divine=& $Python -B -c 'import sys,pathlib;sys.path.insert(0,sys.argv[1]);import convert;print(convert.verified_tool(pathlib.Path(sys.argv[2])))' $PSScriptRoot $Phase2
if ($LASTEXITCODE -or !$divine) { throw 'Verify local tools' }
$tools=Split-Path -Parent $divine
if (([Reflection.Assembly]::LoadFrom("$tools/LSLib.dll")).Location -ine "$tools\LSLib.dll") { throw 'Unexpected LSLib' }
$load=[LSLib.LS.ResourceLoadParameters]::FromGameVersion('DivinityOriginalSin2DE')
$save=[LSLib.LS.ResourceConversionParameters]::FromGameVersion('DivinityOriginalSin2DE')
$scene=[LSLib.LS.ResourceUtils]::LoadResource("$source/GMScenes.lsf",$load)
$rows=$scene.Regions['GameMasterScenes'].Children['GameMasterScene']
$attrs=$rows[0].Attributes
if ($rows.Count -ne 1 -or $attrs['BasedOnLevel'].Value -cne 'VW_A01' -or
    $attrs['IsStartPointOverridden'].Value -isnot [bool] -or $attrs['IsStartPointOverridden'].Value -or
    ($attrs['Position'].Value -join ' ') -cne '0 0 0') { throw 'Expected an unmodified opening card' }

$run=(New-Item -ItemType Directory -Path "$scratch/focus-$([guid]::NewGuid().ToString('N'))").FullName
$candidate="$run/unverified"
[void][IO.Directory]::CreateDirectory("$candidate/LevelCache")
foreach ($file in Get-ChildItem -LiteralPath $source -Recurse -File -Force) {
    if ($file.Name -ceq 'GMScenes.lsf') { continue }
    $dest=Join-Path $candidate ([IO.Path]::GetRelativePath((Get-Item -LiteralPath $source).FullName,$file.FullName))
    [IO.File]::Copy($file.FullName,$dest)
    if ((Get-FileHash -LiteralPath $dest).Hash -cne (Get-FileHash -LiteralPath $file.FullName).Hash) { throw 'Copy mismatch' }
}
$save.MetadataFormat=$scene.MetadataFormat
[LSLib.LS.ResourceUtils]::SaveResource($scene,"$run/before.lsx",$save)
$attrs['IsStartPointOverridden'].Value=$true
$attrs['Position'].Value=[single[]]@(23.75,0,27.75)
[LSLib.LS.ResourceUtils]::SaveResource($scene,"$candidate/GMScenes.lsf",$save)
$check=[LSLib.LS.ResourceUtils]::LoadResource("$candidate/GMScenes.lsf",$load)
[LSLib.LS.ResourceUtils]::SaveResource($check,"$run/after.lsx",$save)
[xml]$before=Get-Content -LiteralPath "$run/before.lsx" -Raw
[xml]$after=Get-Content -LiteralPath "$run/after.lsx" -Raw
$card=$before.SelectSingleNode("//node[@id='GameMasterScene']")
$card.SelectSingleNode("attribute[@id='IsStartPointOverridden']").value='True'
$card.SelectSingleNode("attribute[@id='Position']").value='23.75 0 27.75'
if ($before.OuterXml -cne $after.OuterXml -or (Get-VWCaptureHash $source) -cne $expected) { throw 'Unexpected change' }
"Detached scene-start trial. Compare before.lsx and after.lsx. Camera and player behavior untested."
$hash=Get-VWCaptureHash $candidate
[IO.Directory]::Move($candidate,"$run/candidate")
$candidate=Join-Path $run 'candidate'
"Run-specific candidate hash $hash"
"Decoded scene index $((Get-FileHash -LiteralPath "$run/after.lsx").Hash)"
$candidate
