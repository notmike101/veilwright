#requires -Version 7.3
# Called only after test/story.ps1 validates the GM-only module and checks its goal.
param([string]$Studio, [string]$Folder, [string]$Goal)
$ErrorActionPreference = 'Stop'
$module = "Mods/$Folder"
$level = "$module/Levels/VW_A01"
$public = "Public/$Folder"
$files = @{"$module/Story/RawFiles/Goals/VW_A01.txt" = $Goal}
if ((Get-FileHash "$Studio/$module/Story/RawFiles/Goals/VW_A01.txt").Hash -ne (Get-FileHash $Goal).Hash) {
    throw 'Editor goal differs from the checked source'
}
foreach ($directory in $Studio,"$Studio/Mods","$Studio/Public","$Studio/$module","$Studio/$public") {
    if ((Get-Item -LiteralPath $directory).LinkType) { throw 'Package from physical paths only' }
}
foreach ($directory in "$Studio/$module","$Studio/$public") {
    if (Get-ChildItem -LiteralPath $directory -Recurse -Force | Where-Object LinkType) { throw 'Linked input' }
}
$paths = @(
    "$module/meta.lsx", "$level/meta.lsb", "$level/banner.png", "$level/thumbnail.png", "$level/templateThumbnail.png",
    "$level/Ai/aigrid.data", "$level/Ai/materialgrid.data", "$level/Ai/navigationPortals.lsf",
    "$level/Vision/visiongrid.data", "$level/WorldMap/MiniMap.dds", "$level/WorldMap/MiniMap.lsb",
    "$public/Assets/Models/VW_Dial.GR2",
    "$public/Content/Assets/[PAK]_VWStage01/7247ab22-f690-4da2-b101-aab8920612ec.lsf",
    "$public/RootTemplates/699a6fcb-9046-454b-b292-b9dcaef815ac.lsf"
)
$counts = @{Items=98; Characters=2; LightProbes=5; Terrains=4; Triggers=4}
foreach ($dir in $counts.Keys) {
    $entries = @(Get-ChildItem -LiteralPath "$Studio/$level/$dir" -File)
    if ($entries.Count -ne $counts[$dir]) { throw "Unexpected $dir count" }
    foreach ($entry in $entries) {
        if ($entry.Name -cnotmatch '^[0-9a-f-]{36}(_[A-Za-z0-9_-]+)?\.(lsf|bin|data|patch|dds)$') {
            throw "Unexpected $dir input"
        }
        $paths += "$level/$dir/$($entry.Name)"
    }
}
foreach ($path in $paths) {
    $item = Get-Item -LiteralPath "$Studio/$path"
    if ($item.PSIsContainer -or !$item.Length) { throw "Invalid $path" }
    $files[$path] = $item.FullName
}
foreach ($id in [regex]::Matches([IO.File]::ReadAllText($Goal), 'DB_VW_(A0[12]|Resident)\("([a-f0-9-]{36})"')) {
    $kind = if ($id.Groups[1].Value -eq 'Resident') { 'Characters' } else { 'Items' }
    if (!$files.ContainsKey("$level/$kind/$($id.Groups[2].Value).lsf")) { throw 'Missing story target' }
}
foreach ($card in 'thumbnail','templateThumbnail','banner') {
    if ((Get-FileHash "$Studio/$level/$card.png").Hash -ne
        (Get-FileHash "$PSScriptRoot/../.local/studio/sequence/cards/$card.png").Hash) { throw "Stale $card" }
}
# The game uses the rendered map on the scene card, independently of the editor PNGs.
foreach ($map in 'MiniMap.dds','MiniMap.lsb') {
    $relative = "$level/WorldMap/$map"
    if ((Get-FileHash -LiteralPath $files[$relative]).Hash -eq
        (Get-FileHash -LiteralPath "$Studio/../initial/$relative").Hash) {
        throw "Render the level map before packaging. Seed file remains in $map"
    }
}
foreach ($grid in 'Ai/aigrid.data','Vision/visiongrid.data') {
    if ((Get-Item "$Studio/$level/$grid").Length -lt 1024) { throw 'Rebuild and save grids' }
}
$files
