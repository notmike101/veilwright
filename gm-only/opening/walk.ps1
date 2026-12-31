#requires -Version 7.3
# Narrow walking-surface experiment for a fresh detached studio copy.
param([Parameter(Mandatory)][string]$Phase2,[Parameter(Mandatory)][string]$Reference,[string]$Python='python')
$ErrorActionPreference='Stop'
if (Get-Process DivinityEngine2,EoCApp -ErrorAction SilentlyContinue) { throw 'Close both programs' }
$root=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$studio="$root/.local/studio/data"
foreach ($dir in "$root/.local","$root/.local/studio",$studio) {
    if ((Get-Item -LiteralPath $dir).LinkType) { throw 'No linked input directories' }
}
$Phase2=(Resolve-Path -LiteralPath $Phase2).Path
$divine=& $Python -B -c 'import sys,pathlib;sys.path.insert(0,sys.argv[1]);import convert;print(convert.verified_tool(pathlib.Path(sys.argv[2])))' $PSScriptRoot $Phase2
if ($LASTEXITCODE -or !$divine) { throw 'Verify local tools' }
$Tools=Split-Path -Parent $divine
$folder='VWStage01_a6f7bf50-11c4-46d8-b3e2-e3f2ffdd936b'
$items="$studio/Mods/$folder/Levels/VW_A01/Items"
$templates="$studio/Public/$folder/RootTemplates"
$bounds=Get-Content "$root/.local/opening/deck/bounds.json" -Raw|ConvertFrom-Json
$plan=Get-Content "$root/.local/opening/bindings/manifest.json" -Raw|ConvertFrom-Json
if ($bounds.boxes.Count -ne 37 -or ($plan.centre -join ',') -ne '24,0,24' -or
    @(Get-ChildItem -LiteralPath $items -File).Count -ne 16 -or
    (Get-ChildItem -LiteralPath $studio -Recurse -Force|Where-Object LinkType)) { throw 'Unexpected studio copy' }
[void][Reflection.Assembly]::LoadFrom((Get-Item -LiteralPath "$Tools/LSLib.dll").FullName)
$load=[LSLib.LS.ResourceLoadParameters]::FromGameVersion('DivinityOriginalSin2DE')
$save=[LSLib.LS.ResourceConversionParameters]::FromGameVersion('DivinityOriginalSin2DE')
$physics='62dee1cf-0bdb-462f-be49-450f4e363880'
$tile='859be531-3c85-49fe-b412-72c378474047'
$ref=[LSLib.LS.ResourceUtils]::LoadResource((Get-Item -LiteralPath $Reference).FullName,$load)
$r=@($ref.Regions['PhysicsBank'].Children['Resource']|Where-Object {$_.Attributes['ID'].Value -eq $physics})
if ($r.Count -ne 1 -or $r[0].Attributes['SourceFile'].Value -cne 'Public/Shared/Assets/Items/Machines/MCH_CIT_Floor_1m_A.bullet') {throw 'Missing floor resource'}
$xml=@"
<save><version major="3" minor="6" revision="6" build="0" lslib_meta="v1,bswap_guids,lsf_keys_adjacency"/>
<region id="Templates"><node id="Templates"><children><node id="GameObjects">
<attribute id="MapKey" type="22" value="$tile"/>
<attribute id="Name" type="23" value="VW_DeckWalk"/>
<attribute id="LevelName" type="22" value=""/>
<attribute id="Type" type="22" value="item"/>
<attribute id="Scale" type="6" value="1"/>
<attribute id="VisualTemplate" type="22" value=""/>
<attribute id="PhysicsTemplate" type="22" value="$physics"/>
<attribute id="WalkOn" type="19" value="True"/>
<attribute id="IsSurfaceCloudInteractable" type="19" value="False"/>
<attribute id="IsSurfaceInteractable" type="19" value="False"/>
<attribute id="BloodSurfaceType" type="22" value="SurfaceNone"/>
</node></children></node></region></save>
"@
$out="$templates/$tile.lsf"
$src="$root/.local/studio/walk.lsx"
if ((Test-Path $out) -or (Test-Path $src)) { throw 'Existing output' }
[IO.File]::WriteAllText($src,$xml)
$res=[LSLib.LS.ResourceUtils]::LoadResource($src,$load)
[LSLib.LS.ResourceUtils]::SaveResource($res,$out,$save)
$a=[LSLib.LS.ResourceUtils]::LoadResource($out,$load).Regions['Templates'].Children['GameObjects'][0].Attributes
if (!$a['WalkOn'].Value -or $a['PhysicsTemplate'].Value -cne $physics) {throw 'Lost physics'}
$deck=($plan.placements|Where-Object key -eq 'deck').id
$index=0
# shortcut: overlapping 1.2 m floors cover walking surfaces only, replace with cooked collision before release.
foreach ($box in $bounds.boxes) {
    if ($box.id -notmatch '^(stage|front\d+|west\d+|east\d+|rise\d+|shelf|down\d+)$') {continue}
    $dx=$box.max[0]-$box.min[0]
    $dz=$box.max[2]-$box.min[2]
    $size=[math]::Min([double]$dx,[double]$dz)
    $count=[int][math]::Ceiling([math]::Max($dx,$dz)/$size)
    for ($i=0;$i -lt $count;$i++) {
        $ratio=$i/[math]::Max(1,$count-1)
        $x=$box.min[0]+$size/2+($dx-$size)*$ratio
        $z=$box.min[2]+$size/2+($dz-$size)*$ratio
        $y=$box.max[1]
        $index++
        $id='35cf856a-1aad-4426-991a-{0:d12}' -f $index
        $p="$items/$id.lsf"
        if (Test-Path $p) { throw 'Occupied placement' }
        $f=[LSLib.LS.ResourceUtils]::LoadResource("$items/$deck.lsf",$load)
        $obj=$f.Regions['Templates'].Children['GameObjects'][0]
        $obj.Attributes['MapKey'].Value=$id
        $obj.Attributes['Name'].Value="VW_Walk_$($box.id)_$i"
        $obj.Attributes['TemplateName'].Value=$tile
        $tf=$obj.Children['Transform'][0].Attributes
        $tf['Scale'].Value=[single]($size/1.2)
        $tf['Position'].Value=[single[]]@((24+$x),$y,(24+$z))
        [LSLib.LS.ResourceUtils]::SaveResource($f,$p,$save)
        $copy=[LSLib.LS.ResourceUtils]::LoadResource($p,$load).Regions['Templates'].Children['GameObjects'][0]
        if ($copy.Attributes['TemplateName'].Value -cne $tile -or
            $copy.Children['Transform'][0].Attributes['Scale'].Value -ne $tf['Scale'].Value -or
            ($copy.Children['Transform'][0].Attributes['Position'].Value -join ',') -ne ($tf['Position'].Value -join ',')) {throw 'Bad placement'}
    }
}
if ($index -ne 175) { throw 'Unexpected slab count' }
"$index walking slabs for the deck and approaches. Engine verification required."
