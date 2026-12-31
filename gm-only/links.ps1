#requires -Version 7.3
param(
    [Parameter(Mandatory)][string]$DataPath,
    [Parameter(Mandatory)][ValidateSet('Attach','Detach')][string]$Action
)
$ErrorActionPreference = 'Stop'
if (Get-Process DivinityEngine2,EoCApp -ErrorAction SilentlyContinue) { throw 'Close both programs first' }
$data = Get-Item -LiteralPath $DataPath
$root = Split-Path -Parent $PSScriptRoot
$studio = "$root/.local/studio/data"
$folder = 'VWStage01_a6f7bf50-11c4-46d8-b3e2-e3f2ffdd936b'
if ($data.Name -ne 'Data' -or $data.Parent.Name -ne 'DefEd' -or
    !(Test-Path -LiteralPath "$DataPath/GameMaster.pak" -PathType Leaf)) { throw 'Expected DE Data' }
foreach ($path in $DataPath,"$DataPath/Editor","$root/.local","$root/.local/studio",$studio,"$studio/Editor") {
    if ((Get-Item -LiteralPath $path).LinkType) { throw 'Linked parent directory' }
}
[xml]$meta = Get-Content -LiteralPath "$studio/Mods/$folder/meta.lsx" -Raw
if ($meta.SelectSingleNode("//node[@id='ModuleInfo']/attribute[@id='Folder']").value -cne $folder) {
    throw 'Different editor project'
}
$pairs = foreach ($dir in 'Mods','Public','Editor/Mods','Projects') {
    $target = Get-Item -LiteralPath "$studio/$dir/$folder"
    $parent = Get-Item -LiteralPath "$DataPath/$dir"
    $path = Join-Path $parent.FullName $folder
    if ($target.LinkType -or $target.Parent.LinkType -or $parent.LinkType -or !$target.PSIsContainer -or
        (Get-ChildItem -LiteralPath $target.FullName -Recurse -Force | Where-Object LinkType)) {
        throw 'Unexpected link in project tree'
    }
    $item = Get-Item -LiteralPath $path -Force -ErrorAction SilentlyContinue
    if ($item -and ($item.LinkType -ne 'Junction' -or $item.ResolveLinkTarget($true).FullName -ne $target.FullName)) {
        throw "Refusing to replace existing path under $dir"
    }
    [pscustomobject]@{Path=$path; Target=$target.FullName; Exists=[bool]$item}
}
foreach ($pair in $pairs) {
    if ($Action -eq 'Attach') {
        if (!$pair.Exists) { New-Item -ItemType Junction -Path $pair.Path -Target $pair.Target | Out-Null }
        $link = Get-Item -LiteralPath $pair.Path
        if ($link.LinkType -ne 'Junction' -or $link.ResolveLinkTarget($true).FullName -ne $pair.Target) {
            throw 'Unexpected junction'
        }
    } elseif ($pair.Exists) {
        $link = Get-Item -LiteralPath $pair.Path
        if ($link.LinkType -ne 'Junction' -or $link.ResolveLinkTarget($true).FullName -ne $pair.Target) {
            throw 'Junction changed'
        }
        [IO.Directory]::Delete($pair.Path, $false)
        if ((Test-Path -LiteralPath $pair.Path) -or !(Test-Path -LiteralPath $pair.Target)) { throw 'Detach failed' }
    }
}
"Verified $Action for four editor directories"
