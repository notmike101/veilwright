#requires -Version 7.3
# Run only against a local copy of the earlier static test inputs.
param([Parameter(Mandatory)][string]$Cache, [Parameter(Mandatory)][string]$Tools,
      [Parameter(Mandatory)][string]$Module, [Parameter(Mandatory)][string]$Scratch)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$folder = 'VWStage01_a6f7bf50-11c4-46d8-b3e2-e3f2ffdd936b'
$compiler = "$Tools/StoryCompiler.exe"
if ((Split-Path $Module -Leaf) -cne $folder -or (Test-Path -LiteralPath $Scratch)) { throw 'Use the expected module and fresh scratch' }
[xml]$xml = Get-Content -LiteralPath "$Module/meta.lsx" -Raw
$info = $xml.SelectSingleNode("//node[@id='ModuleInfo']")
if ($info.SelectSingleNode("attribute[@id='Folder']").value -cne $folder -or
    $info.SelectSingleNode("attribute[@id='UUID']").value -cne $folder.Split('_')[1] -or
    $info.SelectSingleNode("attribute[@id='Type']").value -cne 'Add-on' -or
    $info.SelectSingleNode("children/node[@id='PublishVersion']/attribute[@id='Version']").value -cne '909321303' -or
    ($xml.SelectNodes("//node[@id='Target']/attribute[@id='Object']").value -join ',') -cne 'GM') { throw 'Invalid GM metadata' }
foreach ($mod in 'Shared','GameMaster') {
    $dir = Get-Item -LiteralPath "$Cache/Mods/$mod"
    if ($dir.LinkType -or (Get-ChildItem -LiteralPath $dir.FullName -Recurse -Force | Where-Object LinkType)) { throw 'Linked compiler input' }
    foreach ($file in Get-ChildItem -LiteralPath $dir.FullName -Recurse -File) {
        $rel = [IO.Path]::GetRelativePath($dir.FullName,$file.FullName).Replace('\','/')
        if ($rel -cnotmatch '^(meta\.lsx|Story/RawFiles/(Goals/[^/]+\.txt|story_header\.div|TypeCoercionWhitelist\.txt)|Story/story_orphanqueries_ignore_local\.txt)$') { throw 'Bad cache' }
        $dest = "$Scratch/Mods/$mod/$rel"
        [void][IO.Directory]::CreateDirectory((Split-Path -Parent $dest))
        [IO.File]::Copy($file.FullName,$dest)
    }
    if (!(Test-Path "$Scratch/Mods/$mod/Story/RawFiles/story_header.div")) { throw 'Missing header' }
}
$goal = 'Story/RawFiles/Goals/VW_Opening.txt'
$target = "$Scratch/Mods/$folder/$goal"
[void][IO.Directory]::CreateDirectory((Split-Path -Parent $target))
[IO.File]::Copy("$Module/meta.lsx","$Scratch/Mods/$folder/meta.lsx")
$source = [IO.File]::ReadAllText("$Module/$goal")
$options = @('--no-packages','--game','dos2de','--game-data-path',$Scratch,'--mod','Shared',
    '--mod','GameMaster','--mod',$folder,'--check-only','--json')
$negative = $source.Replace('ShowNotification(_Actor, ', 'ShowNotification(')
if ($negative -ceq $source) { throw 'Missing public call' }
try {
    [IO.File]::WriteAllText($target, $negative)
    $bad = & $compiler @options | ConvertFrom-Json
    if ($LASTEXITCODE -ne 3 -or $bad.successful -ne $false -or
        !($bad.messages.message -match 'ShowNotification\(1\)')) {
        throw "Invalid control wasn't caught. $($bad.messages.message | Select-Object -First 3)"
    }
} finally {
    [IO.File]::Copy("$Module/$goal",$target,$true)
}
$good = & $compiler @options | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or $good.successful -ne $true -or $good.messages.Count -ne 0) {
    throw "Story check failed. $($good.messages.message -join ' ')"
}
Write-Output 'Shared + GameMaster + opening passed static checking with zero diagnostics. Invalid control rejected.'
