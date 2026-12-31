#requires -Version 7.3
param(
    [Parameter(Mandatory)][string] $CapturePath,
    [Parameter(Mandatory)][string] $ToolsPath,
    [switch] $Scene,
    [switch] $Unbound,
    [switch] $Illustration,
    [ValidateNotNullOrEmpty()][string] $EarlierCapture
)
$ErrorActionPreference = 'Stop'
if ($Unbound -and !$Scene) { throw 'Unbound requires a scene capture' }
if ($Illustration -and (!$Scene -or $Unbound)) { throw 'Illustration requires a bound scene' }
if ($EarlierCapture -and (!$Scene -or $Unbound)) { throw 'Reopening requires a bound scene' }
$root = Split-Path -Parent $PSScriptRoot
$divine = (Get-Item -LiteralPath "$ToolsPath/Divine.exe").FullName
$capture = (Get-Item -LiteralPath $CapturePath).FullName
$story = Join-Path $capture 'Story'
$campaign = Join-Path $capture 'campaign.lsf'
if ((Get-FileHash -LiteralPath $campaign).Hash -ne (Get-FileHash -LiteralPath "$capture/active.lsf").Hash) {
    throw 'The two preparation snapshots differ'
}
$work = Join-Path $root ('.local/preparation-' + [guid]::NewGuid().ToString('N'))
[IO.Directory]::CreateDirectory($work) | Out-Null
function Read-CaptureResource([string]$RelativePath) {
    $path = Join-Path $work ([IO.Path]::ChangeExtension([IO.Path]::GetFileName($RelativePath), 'lsx'))
    & $divine -g dos2de -a convert-resource -s "$capture/$RelativePath" -d $path | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Could not read $RelativePath" }
    [xml](Get-Content -LiteralPath $path -Raw)
}
$saved = Read-CaptureResource 'campaign.lsf'
$metadata = "$root/story/meta.lsx"
$goalPath = "$root/story/VeilwrightProbe.txt"
if ($Scene) {
    $metadata = "$root/.local/studio/data/Mods/VWStage01_a6f7bf50-11c4-46d8-b3e2-e3f2ffdd936b/meta.lsx"
    $goalPath = "$root/gm-only/VW_A01.txt"
}
$name = [IO.Path]::GetFileNameWithoutExtension($goalPath)
[xml]$source = Get-Content -LiteralPath $metadata -Raw
$module = $source.SelectSingleNode("//node[@id='ModuleInfo']")
$id = [guid]::ParseExact($module.SelectSingleNode("attribute[@id='UUID']").value, 'D')
$dependencies = $saved.SelectNodes("//node[@id='Dependencies']/children/node[@id='ModuleShortDesc'][attribute[@id='UUID' and @value='$id']]")
if ($dependencies.Count -ne 1) { throw 'Expected one Veilwright dependency' }
foreach ($key in 'Name','Folder','Version') {
    $field = "attribute[@id='$key']"
    if ($dependencies[0].SelectSingleNode($field).value -cne $module.SelectSingleNode($field).value) {
        throw "Unexpected dependency $key"
    }
}

# Compare only our goal, preserving literal strings and ignoring indentation.
$goal = Get-Content -LiteralPath $goalPath -Raw
if ($Scene) {
    $cards = Read-CaptureResource 'GMScenes.lsf'
    $scenes = $cards.SelectNodes("//node[@id='GameMasterScene'][attribute[@id='BasedOnLevel' and @value='$name']]")
    if ($Unbound) {
        if ($cards.SelectNodes("//node[@id='GameMasterScene']").Count) { throw 'Expected an empty scene list' }
        Write-Output 'Unbound preparation. No saved level, object identity or play check.'
    } elseif ($scenes.Count -ne 1) { throw 'Expected exactly one bound scene' }
}
if ($Scene -and !$Unbound) {
    $key = $scenes[0].SelectSingleNode("attribute[@id='ID']").value
    if ($key -cnotmatch '^VW_A01_[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$') { throw 'Unexpected scene ID' }
    $level = Read-CaptureResource "LevelCache/$key.lsf"
    if ($EarlierCapture) {
        $before = Get-Item -LiteralPath "$EarlierCapture/Story/Log.txt"
        if ($before.LastWriteTimeUtc -ge (Get-Item -LiteralPath "$story/Log.txt").LastWriteTimeUtc) {
            throw 'Expected a later native compilation after reopening'
        }
        # Globals.lsf contains runtime state and can change even in preparation.
        foreach ($file in 'GMScenes.lsf', "LevelCache/$key.lsf") {
            if ((Get-FileHash -LiteralPath "$EarlierCapture/$file").Hash -ne (Get-FileHash -LiteralPath "$capture/$file").Hash) {
                throw 'Scene list or authored level changed after reopening'
            }
        }
        Write-Output 'Newer compiler log and identical scene list and authored level. Runtime globals excluded.'
    }
    $ids = @([regex]::Matches($goal, 'DB_VW_A0[12]\("([a-f0-9-]{36})"') | ForEach-Object { $_.Groups[1].Value } | Sort-Object -Unique)
    $cast = @([regex]::Matches($goal, 'DB_VW_Resident\("([a-f0-9-]{36})"') | ForEach-Object { $_.Groups[1].Value } | Sort-Object -Unique)
    if ($ids.Count -ne 6 -or $cast.Count -ne 2) { throw 'Expected six interaction targets and two residents' }
    foreach ($target in ($ids + $cast)) {
        $creators = $level.SelectNodes("//node[@id='Creator'][attribute[@id='UUID' and @value='$target'] and attribute[@id='TemplateID' and @value='$target']]")
        if ($creators.Count -ne 1) { throw 'Missing, remapped or repeated target in saved level' }
    }
    Write-Output 'Bound scene matched one cache with six interactions and two residents intact.'
}
if ($Illustration) {
    $pages = Read-CaptureResource 'Vignettes.lsf'
    $page = $pages.SelectNodes("//node[@id='Vignette'][attribute[@id='VignetteImage' and @value='first.png'] and attribute[@id='VignetteText' and @value='VW 01'] and attribute[@id='VignetteImageModule' and @value='']]")
    if ($page.Count -ne 1) { throw 'Expected one local illustration with its diagnostic caption' }
    $original = (Get-FileHash -LiteralPath "$root/gm-only/cards/first.png").Hash
    foreach ($image in 'first.png','Previews/first.png') {
        if ((Get-FileHash -LiteralPath "$capture/Vignettes/Illustrations/$image").Hash -ne $original) {
            throw 'Illustration or preview changed'
        }
    }
    Write-Output 'Matched saved illustration, preview and caption in GM preparation.'
}
$kb = [regex]::Match($goal, '(?s)KBSECTION(.+?)EXITSECTION')
$generated = Get-Content -LiteralPath "$story/story_generated.div" -Raw
$pattern = '(?s)Goal\((\d+)\)\.Title\("NAME"\);\s*Goal\(\1\)\s*\{\s*INIT\s*\{\s*\}\s*KB\s*\{([^{}]+)\}\s*EXIT\s*\{\s*\}\s*\}'
$matchesFound = [regex]::Matches($generated, $pattern.Replace('NAME', [regex]::Escape($name)))
if (!$kb.Success -or $matchesFound.Count -ne 1 -or
    ($kb.Groups[1].Value.Trim() -replace '\s*[\r\n]+\s*', ' ') -cne
    ($matchesFound[0].Groups[2].Value.Trim() -replace '\s*[\r\n]+\s*', ' ')) {
    throw 'Generated story does not contain exactly one matching probe goal'
}
$log = [IO.File]::ReadAllText("$story/Log.txt")
$binary = Get-Item -LiteralPath "$story/story_generated.div.osi"
if (!$log.Contains(('SetGoalTitle("{0}")' -f $name)) -or
    [regex]::Matches($log, 'Compilation ended\.').Count -ne 1 -or
    $log -cnotmatch '(?m)^0 error\(s\), 0 warning\(s\)\. Compilation ended\.\r?$' -or
    $binary.Length -eq 0 -or $binary.LastWriteTimeUtc -lt (Get-Item -LiteralPath "$story/story_generated.div").LastWriteTimeUtc) {
    throw 'Missing or inconsistent native compilation evidence'
}
Write-Output "Preparation only. Matching campaign and session, matching goal, clean compiler log, $($binary.Length) output bytes. No player delivery check."
