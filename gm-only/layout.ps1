#requires -Version 7.3
param([Parameter(Mandatory)][string]$DataPath)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$local = "$root/.local/studio"
$tools = "$root/.local/phase2/lslib/Packed/Tools"
$folder = 'VWStage01_a6f7bf50-11c4-46d8-b3e2-e3f2ffdd936b'
$level = "Mods/$folder/Levels/VW_A01"
$public = "Public/$folder"
$base = "$local/initial/$level/Items/90f95ba2-b3c2-43f0-a294-83fa32f5f666.lsf"
$work = "$local/layout-$([guid]::NewGuid().ToString('N'))"
$payload = "$work/payload"
$bank = "$payload/$public/Content/Assets/[PAK]_VWStage01"
$visual = '7247ab22-f690-4da2-b101-aab8920612ec'
foreach ($path in "$root/.local",$local,(Split-Path $base)) {
    if ((Get-Item -LiteralPath $path).LinkType) { throw 'Expected physical studio directories' }
}
foreach ($dir in "$payload/$level/Items","$payload/$level/Characters","$payload/$level/Terrains",$bank,
                "$payload/$public/Assets/Models","$payload/$public/RootTemplates") {
    [void][IO.Directory]::CreateDirectory($dir)
}
[void][Reflection.Assembly]::LoadFrom("$tools/LSLib.dll")
$load = [LSLib.LS.ResourceLoadParameters]::FromGameVersion('DivinityOriginalSin2DE')
$save = [LSLib.LS.ResourceConversionParameters]::FromGameVersion('DivinityOriginalSin2DE')
& "$tools/Divine.exe" -g dos2de -a extract-package -s "$DataPath/Shared.pak" -x 'Public/Shared/RootTemplates/_merged.lsf' -d "$work/ref" | Out-Null
if ($LASTEXITCODE) { throw 'Missing local game template index' }
$shared = [LSLib.LS.ResourceUtils]::LoadResource("$work/ref/Public/Shared/RootTemplates/_merged.lsf", $load)
$templates = @{}
foreach ($item in $shared.Regions['Templates'].Children['GameObjects']) {
    $a = $item.Attributes
    if ($a['Type'].Value -eq 'item') { $templates[$a['Name'].Value] = $a['MapKey'].Value }
}

# Match the exported model and mesh names before binding the one material slot.
$model = [LSLib.Granny.GR2Utils]::LoadModel("$local/VW_Dial.GR2")
$model.Models[0].Name = 'VW_Dial'
$topology = $model.TriTopologies[0]
if ($topology.Indices.Count -ne 3852) { throw 'Unexpected topology' }
$topology.Indices16 = [Collections.Generic.List[uint16]]([uint16[]]$topology.Indices)
$topology.Indices = $null
$options = [LSLib.Granny.Model.ExporterOptions]::new()
$options.LoadGameSettings('DivinityOriginalSin2DE')
$writer = [LSLib.Granny.GR2.GR2Writer]::new()
$writer.Format = 'LittleEndian64'
$writer.AlternateMagic = $options.AlternateSignature
$writer.VersionTag = $options.VersionTag
$mesh = "$public/Assets/Models/VW_Dial"
[IO.File]::WriteAllBytes("$payload/$mesh.GR2", $writer.Write($model, 0))
$read = [LSLib.Granny.GR2Utils]::LoadModel("$payload/$mesh.GR2")
if ($read.Models[0].Name -cne 'VW_Dial' -or $read.Meshes[0].Name -cne 'VW_Dial' -or
    $read.Meshes[0].PrimaryVertexData.Vertices.Count -ne 3852) { throw 'Bad model binding' }
$xml = @"
<save><version major="3" minor="6" revision="6" build="0" lslib_meta="v1,bswap_guids,lsf_keys_adjacency"/>
<region id="VisualBank"><node id="VisualBank"><children><node id="Resource">
<attribute id="ID" type="22" value="$visual"/>
<attribute id="Name" type="23" value="VW_Dial"/>
<attribute id="SourceFile" type="30" value="$mesh.GR2"/>
<attribute id="Template" type="22" value="$mesh.VW_Dial.0"/>
<attribute id="Type" type="4" value="0"/>
<children>
<node id="LODDistances"><attribute id="Object" type="6" value="3.4028235E+38"/></node>
<node id="Objects">
<attribute id="LOD" type="1" value="0"/>
<attribute id="MaterialID" type="22" value="a66bd177-195d-4649-b4dd-487514603165"/>
<attribute id="ObjectID" type="22" value="VW_Dial.VW_Dial.0"/>
</node></children></node></children></node></region></save>
"@
[IO.File]::WriteAllText("$work/visual.lsx", $xml)
$resource = [LSLib.LS.ResourceUtils]::LoadResource("$work/visual.lsx",$load)
[LSLib.LS.ResourceUtils]::SaveResource($resource, "$bank/$visual.lsf",$save)
$read = [LSLib.LS.ResourceUtils]::LoadResource("$bank/$visual.lsf",$load)
if ($read.Regions['VisualBank'].Children['Resource'][0].Attributes['ID'].Value -cne $visual) { throw 'Missing visual' }

# Local item visual overrides revert to the stock visual in the editor.
$templates['VW_Dial'] = '699a6fcb-9046-454b-b292-b9dcaef815ac'
$dial = $templates['VW_Dial']
$xml = @"
<save><version major="3" minor="6" revision="6" build="0" lslib_meta="v1,bswap_guids,lsf_keys_adjacency"/>
<region id="Templates"><node id="Templates"><children><node id="GameObjects">
<attribute id="MapKey" type="22" value="$dial"/>
<attribute id="Name" type="23" value="VW_Dial"/>
<attribute id="Type" type="22" value="item"/>
<attribute id="LevelName" type="22" value=""/>
<attribute id="Scale" type="6" value="1"/>
<attribute id="VisualTemplate" type="22" value="$visual"/>
<attribute id="PhysicsTemplate" type="22" value="b9344cfb-14fe-46b4-9f99-33a5908dfdd2"/>
<attribute id="BloodSurfaceType" type="22" value="SurfaceNone"/>
</node></children></node></region></save>
"@
[IO.File]::WriteAllText("$work/root.lsx", $xml)
$resource = [LSLib.LS.ResourceUtils]::LoadResource("$work/root.lsx",$load)
[LSLib.LS.ResourceUtils]::SaveResource($resource,"$payload/$public/RootTemplates/$dial.lsf",$save)

$terrain, $extra = Get-ChildItem -LiteralPath "$local/initial/$level/Terrains" -Filter '*.lsf'
if (!$terrain -or $extra) { throw 'Expected one terrain' }
$land = [LSLib.LS.ResourceUtils]::LoadResource($terrain.FullName,$load)
$land.Regions['Templates'].Children['GameObjects'][0].Children['Transform'][0].Attributes['Position'].Value = [single[]]@(-8,0,-8)
[LSLib.LS.ResourceUtils]::SaveResource($land,"$payload/$level/Terrains/$($terrain.Name)",$save)
$meta = [LSLib.LS.ResourceUtils]::LoadResource("$local/initial/$level/meta.lsb",$load)
$meta.Regions['LevelData'].Attributes['LevelAtmosphere'].Value = '5f43dd7f-be53-481c-80b9-e3861a322687'
[LSLib.LS.ResourceUtils]::SaveResource($meta,"$payload/$level/meta.lsb",$save)
foreach ($image in 'thumbnail','banner','templateThumbnail') {
    Copy-Item -LiteralPath "$local/sequence/cards/$image.png" -Destination "$payload/$level"
}

function Add-Placement([int]$Number, [string]$Template, [float]$X, [float]$Z,
                       [float]$Yaw = 0, [float]$Scale = 1, [float]$Y = 0) {
    $id = '56c64107-439b-4d39-92eb-{0:d12}' -f $Number
    $path = "$payload/$level/Items/$id.lsf"
    if (!$templates[$Template] -or (Test-Path -LiteralPath $path)) { throw "Bad placement $Number" }
    $file = [LSLib.LS.ResourceUtils]::LoadResource($base,$load)
    $item = $file.Regions['Templates'].Children['GameObjects'][0]
    $attr = $item.Attributes
    if ($attr['LevelName'].Value -cne 'VW_A01' -or $attr['TemplateName'].Value -cne $templates['CONT_Humans_Citz_Chest_A']) {
        throw 'Unexpected editor seed'
    }
    $attr['MapKey'].Value = $id
    $attr['Name'].Value = "VW_A_$Number"
    $attr['TemplateName'].Value = $templates[$Template]
    $tf = $item.Children['Transform'][0].Attributes
    $tf['Position'].Value = [single[]]@($X, $Y, $Z)
    $tf['Scale'].Value = $Scale
    $angle = $Yaw * [math]::PI / 360
    $tf['RotationQuat'].Value = [single[]]@(0,[math]::Sin($angle),0,[math]::Cos($angle))
    [LSLib.LS.ResourceUtils]::SaveResource($file,$path,$save)
    $copy = [LSLib.LS.ResourceUtils]::LoadResource($path,$load).Regions['Templates'].Children['GameObjects'][0]
    if ($copy.Attributes['MapKey'].Value -cne $id -or $copy.Attributes['TemplateName'].Value -cne $templates[$Template] -or
        ($copy.Children['Transform'][0].Attributes['Position'].Value -join ',') -cne ($tf['Position'].Value -join ',')) {
        throw "Placement $Number did not round trip"
    }
}

# Leave the initial west chest and all four editor starts intact. The central
# platform has clear paths on both sides and a cross-over before the north lever.
Add-Placement 1 CONT_Humans_Citz_Chest_Rich_A 10.2 6.6 -12
Add-Placement 2 PUZ_Lever_Floor_A 7.3 13.5 180
Add-Placement 3 VW_Dial 7.3 8.1 155
Add-Placement 4 HAR_FishingBoat_Small_A 0 9.1 18 .61 -.38
Add-Placement 5 HAR_Fishnetpile_A 1.8 5.5 25 .67
Add-Placement 6 HAR_Cargo_Fish_A 1.1 4.2 -23 .65
Add-Placement 7 CONT_Humans_Citz_Crate_Marked_A 12.5 7.2 23 .82
Add-Placement 8 CONT_Humans_Citz_Crate_Marked_A 13.3 5.5 -12 .72
Add-Placement 9 CONT_Humans_Citz_Barrel_A 13.9 7.6 -22
Add-Placement 10 CONT_Humans_Citz_Barrel_A 12.6 8.8 12 .84
Add-Placement 11 NAT_ORI_Tree_Palm_A -2 14 135 .85
Add-Placement 12 NAT_ORI_Tree_Palm_A 15.8 14.8 244 .97
Add-Placement 13 NAT_ORI_Tree_Palm_A 17.7 1 190 1.25
Add-Placement 14 NAT_ORI_Tree_Palm_A -3 2 32 .61
foreach ($side in 0,1) {
    $dir = 2*$side - 1
    $n = 20 + $side*20
    Add-Placement $n LTS_LanternPole_A (7.3 + $dir*4.2) 3.3 (90*$dir)
    Add-Placement ($n+1) LTS_LanternPole_A (7.3 + $dir*2.1) 13.5 (-90*$dir)
    Add-Placement ($n+2) 1m_CastleHouse_A_Pillar_Stone_A (7.3 + $dir*3.6) 14.1 0 1.1
    Add-Placement ($n+3) 1m_CastleHouse_A_Pillar_Stone_A (7.3 + $dir*.9) 5.1 0 .36
    foreach ($i in 0..4) {
        $s = @(.72,.53,.85,.63,.80)[$i]
        Add-Placement ($n+4+$i) NAT_Rock_Eroded_Organic_A (7.3 + $dir*(9+2*$s)) (1+$i*4) (53*$i) $s -.65
        # Reserve a central lane wide enough for collision hulls and two followers.
        $offset = @(5.8,7.6,9.3,11.1,12.9)[$i]
        Add-Placement ($n+9+$i) NAT_Rock_Eroded_Organic_A (7.3 + $dir*$offset) (17+3*$s) (75*$i) $s -.4
        Add-Placement ($n+14+$i) NAT_Rock_Eroded_Organic_A (7.3 + $dir*($i+.5)*2.4) (-2-2*$s) (62*$i) .57 -1.3
    }
}

# A continuous second room so the two adventurers can separate without a load.
Add-Placement 101 PUZ_Lever_Floor_A 2.7 28 25
Add-Placement 102 PUZ_Lever_Floor_A 12 28 -25
Add-Placement 103 PUZ_Lever_Floor_A 7.3 35 180
Add-Placement 104 HAR_Crane_Big_A -1.5 29 68 .48
Add-Placement 105 HAR_Fishnetpile_A .5 26 40
Add-Placement 106 CONT_Humans_Citz_Barrel_A .4 24 -11
Add-Placement 107 FUR_Humans_Blacksmith_Workbench_B 1.3 31 -70 .85
Add-Placement 108 FUR_Humans_Bench_Stone_A 14 25 -85
Add-Placement 109 VW_Dial 13 30 145 .85
Add-Placement 110 FUR_Humans_Rich_Bookcase_A 14.5 31 -90
Add-Placement 111 FUR_Humans_Carpet_C_Rich_Green 7.3 31 0 .85
Add-Placement 112 FUR_Humans_Carpet_C_Simple_Blue 3.3 11 90 .78
Add-Placement 113 FUR_Humans_Carpet_C_Simple_Brown 11.2 11 90 .78
foreach ($side in 0,1) {
    $dir = 2*$side - 1
    $n = 120 + $side*20
    foreach ($i in 0..2) {
        Add-Placement ($n+$i) LTS_LanternPole_A (7.3+$dir*5.7) (17+$i*8) (90*$dir)
        Add-Placement ($n+3+$i) 1m_CastleHouse_A_Pillar_Stone_A (7.3+$dir*2.4) (22+$i*7) 0 .88
    }
    foreach ($i in 0..4) {
        Add-Placement ($n+6+$i) NAT_Rock_Eroded_Organic_A (7.3+$dir*(10.5+.65*($i%2))) (22+$i*3.6) (37*$i) .8 -.28
        Add-Placement ($n+11+$i) NAT_Rock_Eroded_Organic_A (7.3+$dir*(.8+2*$i)) (39+.42*($i%3)) (73*$i) .73 -.6
    }
}

function Add-Resident([int]$Number,[string]$Name,[string]$Template,[float]$X,[float]$Z) {
    $id = '56c64107-439b-4d39-92eb-{0:d12}' -f $Number
    $src = "$work/$Name.lsx"
    $xml = @"
<save><version major="3" minor="6" revision="6" build="0" lslib_meta="v1,bswap_guids,lsf_keys_adjacency"/>
<region id="Templates"><node id="Templates"><children><node id="GameObjects">
<attribute id="Type" type="22" value="character"/>
<attribute id="MapKey" type="22" value="$id"/>
<attribute id="Name" type="23" value="VW_$Name"/>
<attribute id="DisplayName" type="28" handle="ResStr_56c64$Number" value="$Name"/>
<attribute id="LevelName" type="22" value="VW_A01"/>
<attribute id="TemplateName" type="22" value="$Template"/>
<attribute id="IsPlayer" type="19" value="False"/>
<attribute id="IsGlobal" type="19" value="False"/>
<children><node id="Transform">
<attribute id="Scale" type="6" value="1"/>
<attribute id="Position" type="12" value="$X 0 $Z"/>
<attribute id="RotationQuat" type="13" value="0 1 0 0"/>
</node></children></node></children></node></region></save>
"@
    [IO.File]::WriteAllText($src,$xml)
    $file = [LSLib.LS.ResourceUtils]::LoadResource($src,$load)
    $dest = "$payload/$level/Characters/$id.lsf"
    [LSLib.LS.ResourceUtils]::SaveResource($file,$dest,$save)
    $read = [LSLib.LS.ResourceUtils]::LoadResource($dest,$load).Regions['Templates'].Children['GameObjects'][0]
    if ($read.Attributes['MapKey'].Value -ne $id -or $read.Attributes['DisplayName'].Value.Value -ne $Name) {
        throw 'Resident did not round trip'
    }
}
Add-Resident 201 Nel 'b17d9a3e-776b-4bc4-b77a-ea0d26590ba3' 2.5 7.8
Add-Resident 202 Orr 'c58752b1-b22b-48b9-ab8c-5344a9d63bec' 9.4 32.5
"Verified $(@(Get-ChildItem -LiteralPath "$payload/$level/Items").Count) placements, one mesh and its visual bank."
$payload
