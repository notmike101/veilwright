#requires -Version 7.3
param(
    [Parameter(Mandatory)][string] $CapturePath,
    [Parameter(Mandatory)][string] $ToolsPath
)
$ErrorActionPreference = 'Stop'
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
& $divine -g dos2de -a convert-resource -s $campaign -d "$work/campaign.lsx" | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Could not read the campaign snapshot' }
[xml]$saved = Get-Content -LiteralPath "$work/campaign.lsx" -Raw
[xml]$source = Get-Content -LiteralPath "$root/story/meta.lsx" -Raw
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
$goal = Get-Content -LiteralPath "$root/story/VeilwrightProbe.txt" -Raw
$kb = [regex]::Match($goal, '(?s)KBSECTION(.+?)EXITSECTION')
$generated = Get-Content -LiteralPath "$story/story_generated.div" -Raw
$matchesFound = [regex]::Matches($generated, '(?s)Goal\((\d+)\)\.Title\("VeilwrightProbe"\);\s*Goal\(\1\)\s*\{\s*INIT\s*\{\s*\}\s*KB\s*\{([^{}]+)\}\s*EXIT\s*\{\s*\}\s*\}')
if (!$kb.Success -or $matchesFound.Count -ne 1 -or
    ($kb.Groups[1].Value.Trim() -replace '\s*[\r\n]+\s*', ' ') -cne
    ($matchesFound[0].Groups[2].Value.Trim() -replace '\s*[\r\n]+\s*', ' ')) {
    throw 'Generated story does not contain exactly one matching probe goal'
}
$log = [IO.File]::ReadAllText("$story/Log.txt")
$binary = Get-Item -LiteralPath "$story/story_generated.div.osi"
if (!$log.Contains('SetGoalTitle("VeilwrightProbe")') -or
    [regex]::Matches($log, 'Compilation ended\.').Count -ne 1 -or
    $log -cnotmatch '(?m)^0 error\(s\), 0 warning\(s\)\. Compilation ended\.\r?$' -or
    $binary.Length -eq 0 -or $binary.LastWriteTimeUtc -lt (Get-Item -LiteralPath "$story/story_generated.div").LastWriteTimeUtc) {
    throw 'Missing or inconsistent native compilation evidence'
}
Write-Output "Preparation only. Matching campaign and session, matching goal, clean compiler log, $($binary.Length) output bytes. No player delivery check."
