#requires -Version 7.3
param(
    [Parameter(Mandatory)][string] $DataPath,
    [Parameter(Mandatory)][string] $ToolsPath
)
$ErrorActionPreference = 'Stop'
# Inspect the compiler's expected nonzero exit from the negative control ourselves.
$PSNativeCommandUseErrorActionPreference = $false
$root = Split-Path -Parent $PSScriptRoot
$divine = (Get-Item -LiteralPath (Join-Path $ToolsPath 'Divine.exe')).FullName
$compiler = (Get-Item -LiteralPath (Join-Path $ToolsPath 'StoryCompiler.exe')).FullName
$data = (Get-Item -LiteralPath $DataPath).FullName
if ((Split-Path $data -Leaf) -ne 'Data' -or (Split-Path (Split-Path $data -Parent) -Leaf) -ne 'DefEd') {
    throw 'Expected the Definitive Edition DefEd/Data folder'
}

# All extracted headers and goals stay in an ignored private working tree.
$work = Join-Path $root ('.local/story-' + [guid]::NewGuid().ToString('N'))
[IO.Directory]::CreateDirectory($work) | Out-Null
$filter = '^Mods/(GameMaster|Shared)/(meta\.lsx|Story/RawFiles/(Goals/[^/]+\.txt|story_header\.div|TypeCoercionWhitelist\.txt)|Story/story_orphanqueries_ignore_local\.txt)$'
foreach ($mod in 'Shared','GameMaster') {
    $pak = Join-Path $data "$mod.pak"
    & $divine -g dos2de -a extract-package -s $pak --use-regex -x $filter -d $work | Out-Null
    if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath "$work/Mods/$mod/Story/RawFiles/story_header.div")) {
        throw "Missing $mod header or failed to extract test inputs"
    }
}
$module = Join-Path $work 'Mods/VeilwrightProbe'
$goals = Join-Path $module 'Story/RawFiles/Goals'
[IO.Directory]::CreateDirectory($goals) | Out-Null
# LSLib discovers loose modules by the presence of meta.lsx. This marker is never installed.
[IO.File]::WriteAllText("$module/meta.lsx", '<save />')
$target = Join-Path $goals 'VeilwrightProbe.txt'
$source = [IO.File]::ReadAllText((Join-Path $root 'story/VeilwrightProbe.txt'))
$options = @('--no-packages','--game','dos2de','--game-data-path',$work,'--mod','Shared',
    '--mod','GameMaster','--mod','VeilwrightProbe','--check-only','--json')

# A clean check alone would also pass if the compiler silently skipped our module.
$negative = $source.Replace('ShowNotification(_Actor, ', 'ShowNotification(')
if ($negative -ceq $source) { throw 'Targeted notification missing from probe' }
try {
    [IO.File]::WriteAllText($target, $negative)
    $bad = & $compiler @options | ConvertFrom-Json
    if ($LASTEXITCODE -ne 3 -or $bad.successful -ne $false -or
        !($bad.messages.message -match 'ShowNotification\(1\)')) {
        throw 'Compiler did not reject the deliberately untargeted notification as expected'
    }
} finally {
    [IO.File]::WriteAllText($target, $source)
}
$good = & $compiler @options | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or $good.successful -ne $true -or $good.messages.Count -ne 0) {
    throw "Story check failed. $($good.messages.message -join ' ')"
}
Write-Output 'Shared + GameMaster + VeilwrightProbe passed with zero diagnostics. Untargeted control rejected.'
Write-Output 'Static check only. No binary, game installation, player event or delivery test.'
