#requires -Version 7.3
# In-process DE resource round trip only. No profile discovery or deployment.
param([Parameter(Mandatory)][string]$Python, [Parameter(Mandatory)][string]$ToolsRoot)
$ErrorActionPreference='Stop'
if ([AppDomain]::CurrentDomain.GetAssemblies().GetName().Name -contains 'LSLib'){throw 'Use a fresh PowerShell session'}
$tools=& $Python -B -c 'from pathlib import Path; import sys; sys.path.insert(0,sys.argv[1]); import convert; print(convert.verified_tool(Path(sys.argv[2]).resolve()).parent)' $PSScriptRoot $ToolsRoot
if ($LASTEXITCODE -or !$tools){throw 'Tool verification failed'}
$run=@(& $Python -B "$PSScriptRoot/opposition.py" --write-source)
if ($LASTEXITCODE -or $run.Count -ne 2 -or $run[0] -cnotmatch '^opposition-[a-z0-9_]+$'){throw 'Source verification failed'}
$run
$work=(Resolve-Path -LiteralPath "$PSScriptRoot/../../.local/$($run[0])").Path
[void][Reflection.Assembly]::LoadFrom("$tools/LSLib.dll")
$load=[LSLib.LS.ResourceLoadParameters]::FromGameVersion('DivinityOriginalSin2DE')
$save=[LSLib.LS.ResourceConversionParameters]::FromGameVersion('DivinityOriginalSin2DE')
$receipt=@{}
$sources=@(Get-ChildItem -LiteralPath $work -Filter '*.lsx' -Recurse -File)
foreach($file in $sources){
    $id=$file.BaseName
    if($id -cnotmatch '^[a-f0-9-]{36}$' -or $receipt.ContainsKey($id)){throw 'Unexpected source'}
    $resource=[LSLib.LS.ResourceUtils]::LoadResource($file.FullName,$load)
    $binary="$work/$id.lsf"
    $decoded="$work/$id.lsx"
    if([IO.File]::Exists($binary) -or [IO.File]::Exists($decoded)){throw 'Duplicate destination'}
    [LSLib.LS.ResourceUtils]::SaveResource($resource,$binary,$save)
    $copy=[LSLib.LS.ResourceUtils]::LoadResource($binary,$load)
    [LSLib.LS.ResourceUtils]::SaveResource($copy,$decoded,$save)
    $receipt.Add($id,(Get-FileHash -LiteralPath $binary).Hash)
}
if($receipt.Count -ne 30){throw 'Missing resources'}
[IO.File]::WriteAllText("$work/resources.json",($receipt|ConvertTo-Json))
& $Python -B "$PSScriptRoot/opposition.py" --readback $run[0] (Get-FileHash -LiteralPath "$work/resources.json").Hash
if($LASTEXITCODE){throw 'Readback mismatch'}
