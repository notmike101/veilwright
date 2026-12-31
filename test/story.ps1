#requires -Version 7.3
param(
    [Parameter(Mandatory)][string] $DataPath,
    [Parameter(Mandatory)][string] $ToolsPath,
    [switch] $Package,
    [switch] $Bridge,
    [switch] $Scene
)
$ErrorActionPreference = 'Stop'
# Inspect the compiler's expected nonzero exit from the negative control ourselves.
$PSNativeCommandUseErrorActionPreference = $false
$root = Split-Path -Parent $PSScriptRoot
if ($Bridge -and $Scene) { throw 'Use one add-on per package' }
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
$metadata = Join-Path $root 'story/meta.lsx'
if ($Scene) {
    $studio = Join-Path $root '.local/studio/data'
    $sceneFolder = 'VWStage01_a6f7bf50-11c4-46d8-b3e2-e3f2ffdd936b'
    $metadata = "$studio/Mods/$sceneFolder/meta.lsx"
}
[xml]$xml = Get-Content -LiteralPath $metadata -Raw
$info = $xml.SelectSingleNode("//node[@id='ModuleInfo']")
$id = [guid]::ParseExact($info.SelectSingleNode("attribute[@id='UUID']").value, 'D')
$folder = "VeilwrightProbe_$id"
if ($Scene) {
    $folder = "VWStage01_$id"
    if ($folder -cne $sceneFolder) { throw 'Unexpected editor module' }
}
$modes = $xml.SelectNodes("//node[@id='Target']/attribute[@id='Object']")
if ($xml.save.header.version -cne '2' -or
    $info.SelectSingleNode("children/node[@id='PublishVersion']/attribute[@id='Version']").value -cne '909321303' -or
    $info.SelectSingleNode("attribute[@id='Folder']").value -cne $folder -or
    $info.SelectSingleNode("attribute[@id='Type']").value -cne 'Add-on' -or
    $modes.Count -ne 1 -or $modes[0].value -cne 'GM') {
    throw 'Expected the Veilwright GM-only add-on'
}
$module = Join-Path $work "Mods/$folder"
$goals = Join-Path $module 'Story/RawFiles/Goals'
[IO.Directory]::CreateDirectory($goals) | Out-Null
Copy-Item -LiteralPath $metadata -Destination "$module/meta.lsx"
$target = Join-Path $goals 'VeilwrightProbe.txt'
$source = [IO.File]::ReadAllText((Join-Path $root 'story/VeilwrightProbe.txt'))
if ($Scene) {
    $target = Join-Path $goals 'VW_A01.txt'
    $source = [IO.File]::ReadAllText("$root/gm-only/VW_A01.txt")
}
$options = @('--no-packages','--game','dos2de','--game-data-path',$work,'--mod','Shared',
    '--mod','GameMaster','--mod',$folder,'--check-only','--json')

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
Write-Output "Shared + GameMaster + $folder passed with zero diagnostics. Untargeted control rejected."
if (!$Package -and !$Bridge) { return }

# Never package the compiler tree. Stage only the explicit payload.
if ($Scene) {
    $files = & "$root/gm-only/payload.ps1" -Studio $studio -Folder $folder -Goal $target
} elseif ($Bridge) {
    $id = '82920eb2-8437-4025-bacf-d1ea826515e8'
    $folder = "VeilwrightBridge_$id"
    $info.SelectSingleNode("attribute[@id='UUID']").value = $id
    $info.SelectSingleNode("attribute[@id='Folder']").value = $folder
    $info.SelectSingleNode("attribute[@id='Name']").value = 'Veilwright GM Bridge'
    $info.SelectSingleNode("attribute[@id='Description']").value = 'Disposable local decision test. Requires Script Extender 60.'
    $metadata = Join-Path $work 'bridge.lsx'
    [IO.File]::WriteAllText($metadata, $xml.OuterXml)
    $files = @{
        "Mods/$folder/meta.lsx" = $metadata
        "Mods/$folder/OsiToolsConfig.json" = "$root/story/OsiToolsConfig.json"
        "Mods/$folder/Story/RawFiles/Lua/BootstrapServer.lua" = "$root/story/BootstrapServer.lua"
        "Mods/$folder/Story/RawFiles/Lua/BootstrapClient.lua" = "$root/story/BootstrapClient.lua"
        "Mods/$folder/Story/RawFiles/Lua/Delivery.lua" = "$root/story/Delivery.lua"
    }
} else {
    $files = @{
        "Mods/$folder/meta.lsx" = $metadata
        "Mods/$folder/Story/RawFiles/Goals/VeilwrightProbe.txt" = "$root/story/VeilwrightProbe.txt"
    }
}
# Divine 1.20.4 silently skips files under .local when creating packages.
$stage = Join-Path $root ('probe-stage-' + [guid]::NewGuid().ToString('N'))
$paths = @($files.Keys | Sort-Object)
foreach ($path in $paths) {
    $dest = Join-Path $stage $path
    [IO.Directory]::CreateDirectory((Split-Path -Parent $dest)) | Out-Null
    [IO.File]::Copy($files[$path], $dest, $false)
}
$packagePath = Join-Path $work "$folder.pak"
& $divine -g dos2de -a create-package -s $stage -d $packagePath | Out-Null
[IO.Directory]::Move($stage, (Join-Path $work 'payload'))
if ($LASTEXITCODE -ne 0) { throw 'Package creation failed' }
$listing = @(& $divine -g dos2de -a list-package -s $packagePath | ForEach-Object { ($_ -split "\t")[0] })
if ($LASTEXITCODE -ne 0 -or $listing.Count -ne $paths.Count -or (Compare-Object $paths $listing -CaseSensitive)) {
    throw 'Unexpected file in probe package'
}
& $divine -g dos2de -a extract-package -s $packagePath -d "$work/readback" | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Package readback failed' }
foreach ($path in $paths) {
    $original = $files[$path]
    if ((Get-FileHash -LiteralPath "$work/readback/$path").Hash -ne (Get-FileHash -LiteralPath $original).Hash) {
        throw 'Package content differs from source'
    }
}
Write-Output "Verified $($paths.Count) files for $folder. Check native loading and player delivery separately."
Write-Output $packagePath
