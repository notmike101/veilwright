#requires -Version 7.3
# Verify detached inputs or, after a native build, read back the isolated editor copy.
param([Parameter(Mandatory)][ValidatePattern('^import-[a-f0-9]{32}$')][string]$Import,
      [Parameter(Mandatory)][string]$Phase2,[string]$Python='python',[switch]$Compiled,
      [string]$PreparationStory)
$ErrorActionPreference='Stop'
if (Get-Process DivinityEngine2,EoCApp -ErrorAction SilentlyContinue) { throw 'Close the editor and game' }
if ($PreparationStory -and !$Compiled) { throw 'Preparation readback requires -Compiled' }
$root=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$workRoot="$root/.local/opening"
$base="$workRoot/$Import"
$data=if ($Compiled) { "$root/.local/studio/data" } else { "$base/Data" }
$seed='VWStage01_a6f7bf50-11c4-46d8-b3e2-e3f2ffdd936b'
$module="Mods/$seed"
$level="$module/Levels/VW_A01"
$storyDir="$data/$module/Story"
$dirs=@("$root/.local",$workRoot,$base,"$base/Cook",$data)
if ($Compiled) { $dirs+="$root/.local/studio" }
foreach ($dir in $dirs) {
    if ((Get-Item -LiteralPath $dir).LinkType) { throw 'No linked input directories' }
}
if (Get-ChildItem -LiteralPath $data -Recurse -Force | Where-Object LinkType) { throw 'Linked data' }
$Phase2=(Resolve-Path -LiteralPath $Phase2).Path
$divine=& $Python -B -c 'import sys,pathlib;sys.path.insert(0,sys.argv[1]);import convert;print(convert.verified_tool(pathlib.Path(sys.argv[2])))' $PSScriptRoot $Phase2
if ($LASTEXITCODE -or !$divine) { throw 'Verify local tools' }
$Tools=Split-Path -Parent $divine
[void][Reflection.Assembly]::LoadFrom("$Tools/LSLib.dll")
$load=[LSLib.LS.ResourceLoadParameters]::FromGameVersion('DivinityOriginalSin2DE')
$goal="$workRoot/goals/VW_Opening.txt"
if ((Get-FileHash $goal).Hash -cne (Get-FileHash "$storyDir/RawFiles/Goals/VW_Opening.txt").Hash) { throw 'Wrong source' }
$manifest=Get-Item -LiteralPath "$base/SHA256SUMS"
$lines=Get-Content -LiteralPath $manifest.FullName
$plan=Get-Content -LiteralPath "$workRoot/bindings-v2/manifest.json" -Raw | ConvertFrom-Json
$physics=Get-Content -LiteralPath "$base/Cook/physics.json" -Raw | ConvertFrom-Json
if ($physics.parts.Count -ne 2 -or $lines.Count -ne 63 -or ($physics.parts.name -join ',') -cne 'VW_Walk,VW_Barriers') { throw 'Wrong edition' }
$paths=@()
foreach ($line in $lines) {
    $hash,$path=$line -split '  ',2
    if ($hash -cnotmatch '^[A-F0-9]{64}$' -or $path.Contains('..') -or
        $path -cnotmatch "^(Mods|Public)/$seed/[-a-zA-Z0-9_./\[\]]+$" -or
        $path -match '/WorldMap/|/Ai/|/Vision/|/LightProbes/.+\.dds$|/35cf856a-') { throw 'Invalid base path' }
    if ($path -match '/Story/' -and $path -cne "$module/Story/RawFiles/Goals/VW_Opening.txt") { throw 'Unexpected story file' }
    $id=[IO.Path]::GetFileNameWithoutExtension($path)
    $changed=(Get-FileHash -LiteralPath "$data/$path").Hash -cne $hash
    if ($changed -and (!$Compiled -or ($path -notmatch '/meta\.lsb$|/LightProbes/' -and $id -cnotin $physics.parts.root))) {
        throw "Unexpected change $path"
    }
    $paths+=$path
}
if (($paths | Sort-Object -Unique).Count -ne 63 -or $paths -cnotcontains "$module/Story/RawFiles/Goals/VW_Opening.txt") { throw 'Invalid base manifest' }
foreach ($card in 'thumbnail','templateThumbnail','banner') {
    $path="$level/$card.png"
    if ($path -cnotin $paths -or (Get-FileHash "$data/$path").Hash -cne (Get-FileHash "$PSScriptRoot/cards/$card.png").Hash) {
        throw "Stale scene art $card"
    }
}
function Read-VWOpeningObject([string]$Relative) {
    if ($Relative -cnotin $paths) { throw "Missing object $Relative" }
    $rows=[LSLib.LS.ResourceUtils]::LoadResource("$data/$Relative",$load).Regions['Templates'].Children['GameObjects']
    if ($rows.Count -ne 1 -or $rows[0].Attributes['MapKey'].Value -cne [IO.Path]::GetFileNameWithoutExtension($Relative)) {
        throw "Object mismatch $Relative"
    }
    $rows[0]
}
$levelMeta=[LSLib.LS.ResourceUtils]::LoadResource("$data/$level/meta.lsb",$load).Regions['LevelData'].Attributes
$atmosphere=$levelMeta['LevelAtmosphere'].Value
if ($Compiled) {
    $staged=[LSLib.LS.ResourceUtils]::LoadResource("$base/Data/$level/meta.lsb",$load).Regions['LevelData']
    if ($atmosphere -cne $staged.Attributes['LevelAtmosphere'].Value) { throw 'Unexpected level atmosphere' }
}
$night=$atmosphere -ceq '88e8bb21-4974-4327-bbf1-fe508575a630'
if (!$night -and $atmosphere -cne '73e03af9-7ab1-47a7-906b-a4e0362045ef') { throw 'Unknown atmosphere' }
$probe='96f00771-4123-8e94-4ccc-baf2c5cff142'
$probeObject=Read-VWOpeningObject "$level/LightProbes/$probe.lsf"
$capture=$probeObject.Children['CaptureDescriptions'][0].Children['CaptureDesc'][0].Attributes
if ($capture['Atmosphere'].Value -cne $atmosphere) { throw 'Probe atmosphere mismatch' }
$probePaths=@()
if ($night -or $Compiled) {
    if ($night -and ($probeObject.Children['Transform'][0].Attributes['Position'].Value -join ',') -cne '24,3,24') {
        throw 'Off-centre lighting probe'
    }
    foreach ($kind in 'Diffuse','Specular') {
        foreach ($channel in 'RGB','Alpha') {
            $field=if ($channel -eq 'RGB') { "${kind}IBL" } else { "${kind}AlphaIBL" }
            $path="$level/LightProbes/${probe}_${atmosphere}_${kind}_$channel.dds"
            if ($capture[$field].Value -cne $path) { throw "Stale probe reference $field" }
            $probePaths+=$path
        }
    }
}
$controls=@($plan.placements|Where-Object kind -eq 'item')
if ($controls.Count -ne 11) { throw 'Incomplete controls' }
foreach ($control in $controls) {
    $obj=Read-VWOpeningObject "$level/Items/$($control.id).lsf"
    $a=$obj.Attributes
    if ($a['TemplateName'].Value -cne 'b2caaad3-a783-43ea-a371-dcb77628823d' -or
        $a['CanBeMoved'].Value -ne $false -or $a['CanBePickedUp'].Value -ne $false -or
        $obj.Children.ContainsKey('InventoryList') -or $a['DisplayName'].Value.Value -cne $control.label) {
        throw "Invalid handle $($control.key)"
    }
}
function Confirm-VWOutput([string]$Relative) {
    $file=Get-Item -LiteralPath "$data/$Relative"
    if (!$file.Length -or $file.LastWriteTimeUtc -lt $manifest.LastWriteTimeUtc) { throw "Stale output $Relative" }
    $Relative
}
foreach ($part in $physics.parts) {
    foreach ($ext in 'obj','dae','GR2') {
        $mesh=Get-Item -LiteralPath "$base/Cook/$($part.name).$ext"
        if ($mesh.LinkType -or (Get-FileHash -LiteralPath $mesh.FullName).Hash -ne $part.hashes.$ext) { throw 'Changed cook mesh' }
    }
    $a=(Read-VWOpeningObject "Public/$seed/RootTemplates/$($part.root).lsf").Attributes
    if ($a['WalkOn'].Value -ne $part.walkOn -or $part.walkOn -ne ($part.name -ceq 'VW_Walk')) { throw 'Wrong walk policy' }
    $id=$a['PhysicsTemplate'].Value
    if (!$Compiled) {
        if ($id) { throw 'Expected unbound cook input' }
        continue
    }
    if ($id -cnotmatch '^[a-f0-9-]{36}$') { throw "Unbound $($part.name)" }
    $bank="Public/$seed/Content/Assets/[PAK]_VWStage01/$id.lsf"
    $res=[LSLib.LS.ResourceUtils]::LoadResource("$data/$bank",$load).Regions['PhysicsBank'].Children['Resource']
    $stem="Public/$seed/Assets/Physics/$($part.name)"
    if ($res.Count -ne 1 -or $res[0].Attributes['ID'].Value -cne $id -or
        $res[0].Attributes['SourceFile'].Value -cne "$stem.bullet") { throw 'Check native physics registration' }
    $paths+=Confirm-VWOutput $bank
    $paths+=Confirm-VWOutput "$stem.bin"
}
if (!$Compiled) {
    Write-Output 'Detached inputs verified. No cooked physics, native story or regenerated scene map claimed.'
    return
}
& $Python -B "$PSScriptRoot/cook.py" "$base/Cook" --verify "$data/Public/$seed/Assets/Physics"
if ($LASTEXITCODE) { throw 'Physics geometry readback failed' }
# The GM loader recompiles raw add-on goals. Keep the editor binary as private evidence.
$binary=if ($PreparationStory) {
    $capture=Get-Item -LiteralPath $PreparationStory
    if ($capture.Name -cne 'story_generated.div.osi' -or $capture.LinkType) { throw 'Expected a preparation compiler capture' }
    $capture.FullName
} else {
    $compiledPath=Confirm-VWOutput "$module/Story/story.div.osi"
    "$data/$compiledPath"
}
$io=[IO.File]::OpenRead($binary)
try { $story=[LSLib.LS.Story.StoryReader]::new().Read($io) } finally { $io.Dispose() }
$goals=@($story.Goals.Values|Where-Object Name -ceq 'VW_Opening')
if ($goals.Count -ne 1) { throw 'Expected a single opening goal' }
$writer=[IO.StringWriter]::new()
try { $goals[0].MakeScript($writer,$story); $scriptText=$writer.ToString() } finally { $writer.Dispose() }
# LSLib prints compiler-bound variables and their event types. Preserve rule order and literals.
$expected=Get-Content $goal | Where-Object {$_}
$actual=$scriptText.Replace('(CHARACTERGUID)_Var1','_Actor').Replace('(ITEMGUID)_Var2','_Prop').
    Replace('_Var1','_Actor').Replace('_Var2','_Prop').Replace('_Var3','_ID') -split '\r?\n' | Where-Object {$_}
if (($actual -join "`n") -cne ($expected -join "`n")) { throw 'Compiled rules differ from current source' }
$targets=[regex]::Matches($scriptText,'DB_VW_Open_Key\("([0-9a-f-]{36})"') | ForEach-Object { $_.Groups[1].Value }
if ($targets.Count -ne 11 -or ([regex]::Matches($scriptText,'CharacterUsedItemTemplate\(')).Count -ne 14) { throw 'Unexpected rules' }
Write-Output "$($actual.Count) compiled lines agree with authored rules."

if (Compare-Object $targets $controls.id -CaseSensitive) { throw 'Control UUID mismatch' }
if ($PreparationStory) {
    Write-Output 'Preparation goal readback only. No package written or player delivery verified.'
    return
}
foreach ($part in 'Ai/aigrid.data','Ai/materialgrid.data','Ai/navigationPortals.lsf','Vision/visiongrid.data',
                  'WorldMap/MiniMap.dds','WorldMap/MiniMap.lsb') {
    $paths+=Confirm-VWOutput "$level/$part"
    $seedFile="$base/Data/$level/$part"
    if ((Test-Path $seedFile) -and $part -in 'Ai/aigrid.data','Vision/visiongrid.data' -and
        (Get-FileHash $seedFile).Hash -ceq (Get-FileHash "$data/$level/$part").Hash) { throw 'Seed grid' }
}
$dds=[IO.File]::ReadAllBytes("$data/$level/WorldMap/MiniMap.dds")
if ($dds.Length -lt 128 -or [Text.Encoding]::ASCII.GetString($dds,0,4) -cne 'DDS ' -or
    [BitConverter]::ToUInt32($dds,12) -ne 4096 -or [BitConverter]::ToUInt32($dds,16) -ne 4096) { throw 'Invalid minimap DDS' }
$map=[LSLib.LS.ResourceUtils]::LoadResource("$data/$level/WorldMap/MiniMap.lsb",$load).Regions['WorldMapMetaData'].Attributes
if (!$map) { throw 'Missing native WorldMapMetaData region' }
foreach ($axis in 'X','Z') {
    $span=if ($axis -eq 'X') { $map['WorldWidth'].Value } else { $map['WorldHeight'].Value }
    $centre=$map["World$axis"].Value
    if ($null -eq $centre -or ($night -and ([math]::Abs($centre-24) -gt 0.01 -or [math]::Abs($span-28) -gt 0.01))) {
        throw 'Unexpected map framing'
    }
    if (!($span -gt 0) -or !($centre-$span/2 -le 12 -and $centre+$span/2 -ge 36)) { throw 'Map misses the playing area' }
}
if ($map['Width'].Value -ne 4096 -or $map['Height'].Value -ne 4096) { throw 'Render at 4096 square' }
foreach ($path in $probePaths) { $paths+=Confirm-VWOutput $path }
if (($paths | Sort-Object -Unique).Count -ne 77 -or $paths.Count -ne 77) { throw 'Unexpected native inventory' }
$work=(New-Item -ItemType Directory -Path "$workRoot/rehearsal-$([guid]::NewGuid().ToString('N'))").FullName
& "$PSScriptRoot/pack.ps1" -Tools $Tools -data $data -work $work -paths $paths -Name native-rehearsal
