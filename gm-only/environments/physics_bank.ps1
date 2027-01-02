#requires -Version 7.3
# Registration fragments only. Do not put these into a module.
param([Parameter(Mandatory)][string]$Python, [Parameter(Mandatory)][string]$Base,
      [Parameter(Mandatory)][string]$Pin, [Parameter(Mandatory)][string]$Fixtures,
      [Parameter(Mandatory)][string]$ToolsRoot)
$ErrorActionPreference='Stop'
if ([AppDomain]::CurrentDomain.GetAssemblies().GetName().Name -contains 'LSLib'){throw 'Use a fresh PowerShell session'}
$builder="$PSScriptRoot/physics_bank.py"
$run=@(& $Python -B $builder $Base $Pin $Fixtures --tools $ToolsRoot)
if($LASTEXITCODE -or $run.Count -ne 2){throw 'Bank input verification failed'}
$tools,$work=$run
$work
[void][Reflection.Assembly]::LoadFrom("$tools/LSLib.dll")
$load=[LSLib.LS.ResourceLoadParameters]::FromGameVersion('DivinityOriginalSin2DE')
$save=[LSLib.LS.ResourceConversionParameters]::FromGameVersion('DivinityOriginalSin2DE')
$receipt=@{}
$sources=@(Get-ChildItem -LiteralPath $work -Filter '*.lsx' -File)
if($sources.Count -ne 104){throw 'Missing bank inputs'}
foreach($file in $sources){
    $id=$file.BaseName
    if($id -cnotmatch '^[a-f0-9-]{36}$'){throw 'Unexpected UUID'}
    $binary="$work/$id.lsf"
    $decoded="$work/$id.decoded.lsx"
    if([IO.File]::Exists($binary) -or [IO.File]::Exists($decoded)){throw 'Duplicate destination'}
    $doc=[LSLib.LS.ResourceUtils]::LoadResource($file.FullName,$load)
    [LSLib.LS.ResourceUtils]::SaveResource($doc,$binary,$save)
    $copy=[LSLib.LS.ResourceUtils]::LoadResource($binary,$load)
    [LSLib.LS.ResourceUtils]::SaveResource($copy,$decoded,$save)
    $receipt.Add($id,(Get-FileHash -LiteralPath $binary).Hash)
}
[IO.File]::WriteAllText("$work/binary.json",($receipt|ConvertTo-Json))
& $Python -B $builder $Base $Pin $Fixtures --check (Split-Path -Leaf $work)
if($LASTEXITCODE){throw 'Failed bank readback'}
