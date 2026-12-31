#requires -Version 7.3
# Detached inspection copy only. Never install, link or modify the seed in this script.
param([Parameter(Mandatory)][string]$Studio,[Parameter(Mandatory)][string]$Tools,
      [Parameter(Mandatory)][string]$Cache,[string]$Python='python')
$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$false
$root=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$src="$root/.local/opening"
foreach ($dir in "$root/.local",$src,"$src/converted","$src/geometry","$src/bindings-v2",
                 "$src/deck","$src/goals",$Studio,"$Studio/initial",$Tools,$Cache) {
    if ((Test-Path -LiteralPath $dir) -and (Get-Item -LiteralPath $dir).LinkType) { throw 'Use physical inputs' }
}
$Tools=(Get-Item -LiteralPath $Tools).FullName
$Studio=(Get-Item -LiteralPath $Studio).FullName
$Cache=(Get-Item -LiteralPath $Cache).FullName
$phase=Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $Tools))
if ((Join-Path $phase 'lslib/Packed/Tools') -ne $Tools) { throw 'Use the verified distribution' }
& $Python -B "$PSScriptRoot/convert.py" --phase2 $phase
if ($LASTEXITCODE) { throw 'Failed tool or geometry check' }
[void][Reflection.Assembly]::LoadFrom("$Tools/LSLib.dll")
$load=[LSLib.LS.ResourceLoadParameters]::FromGameVersion('DivinityOriginalSin2DE')
$save=[LSLib.LS.ResourceConversionParameters]::FromGameVersion('DivinityOriginalSin2DE')
$folder='VWStage01_a6f7bf50-11c4-46d8-b3e2-e3f2ffdd936b'
$module="Mods/$folder"
$level="$module/Levels/VW_A01"
$public="Public/$folder"
$bank="$public/Content/Assets/[PAK]_VWStage01"
$work="$src/import-$([guid]::NewGuid().ToString('N'))"
$data="$work/Data"
$seed="$Studio/initial"
$lever='56c64107-439b-4d39-92eb-000000000002'
$leverTemplate='b2caaad3-a783-43ea-a371-dcb77628823d'
function Read-VWResource([string]$File) {
    [LSLib.LS.ResourceUtils]::LoadResource($File,$load)
}
function Save-VWResource($Resource,[string]$Relative) {
    $target="$data/$Relative"
    if (Test-Path -LiteralPath $target) { throw "Duplicate $Relative" }
    [LSLib.LS.ResourceUtils]::SaveResource($Resource,$target,$save)
    Read-VWResource $target
}
function Get-VWObject($Resource) {
    $rows=$Resource.Regions['Templates'].Children['GameObjects']
    if ($rows.Count -ne 1) { throw 'Expected one template' }
    $rows[0]
}
function Get-VWEntry($Resource,[string]$Region) {
    $rows=$Resource.Regions[$Region].Children['Resource']
    if ($Resource.Regions.Count -ne 1 -or $rows.Count -ne 1) { throw "Bad bank $Region" }
    $rows[0]
}

foreach ($script in 'goals.py','bindings.py','test_goals.py') {
    & $Python -B "$PSScriptRoot/$script"
    if ($LASTEXITCODE) { throw "Failed $script" }
}
$plan=Get-Content "$src/bindings-v2/manifest.json" -Raw | ConvertFrom-Json
if ($plan.level -cne 'VW_A01' -or $plan.placements.Count -ne 28) { throw 'Scene manifest' }
# Copy the pristine editor seed except the replaced item, triggers and readme.
$originals=@(Get-ChildItem -LiteralPath $seed -Recurse -Force)
if (($originals | Where-Object LinkType) -or @($originals | Where-Object { !$_.PSIsContainer }).Count -ne 30) {
    throw 'Expected the pristine editor seed'
}
foreach ($file in $originals) {
    if ($file.PSIsContainer) { continue }
    $rel=[IO.Path]::GetRelativePath($seed,$file.FullName).Replace('\','/')
    if ($rel -notmatch "^(Mods|Projects|Editor/Mods)/$folder/" -or
        $file.Extension -notin '.lsx','.lsf','.lsb','.txt','.dds','.patch','.bin','.data','.png') { throw "Unexpected seed $rel" }
    if ($rel -match '/(Items|Triggers)/|\.txt$|\.png$|/LightProbes/.*\.dds$|/WorldMap/') { continue }
    [void][IO.Directory]::CreateDirectory((Split-Path -Parent "$data/$rel"))
    if ($rel -ceq "$level/meta.lsb" -or $rel -like "$level/LightProbes/*.lsf") { continue }
    [IO.File]::Copy($file.FullName,"$data/$rel")
}
foreach ($rel in "$level/Items","$level/Characters","$level/Triggers",$bank,
        "$public/RootTemplates","$public/Assets/Models","$public/Assets/Textures","$module/Story/RawFiles/Goals") {
    [void][IO.Directory]::CreateDirectory("$data/$rel")
}
# Rebuild the seed probe references before the native renderer writes the four DDS files.
$night='88e8bb21-4974-4327-bbf1-fe508575a630'
$meta=Read-VWResource "$seed/$level/meta.lsb"
$meta.Regions['LevelData'].Attributes['LevelAtmosphere'].Value=$night
[void](Save-VWResource $meta "$level/meta.lsb")
$probes=@(Get-ChildItem -LiteralPath "$seed/$level/LightProbes" -Filter '*.lsf')
if ($probes.Count -ne 1) { throw 'Expected one seed light probe' }
$resource=Read-VWResource $probes[0].FullName
$probe=Get-VWObject $resource
$id=$probe.Attributes['MapKey'].Value
if ($id -cne $probes[0].BaseName) { throw 'Probe identity mismatch' }
$probe.Children['Transform'][0].Attributes['Position'].Value=[single[]]@(24,3,24)
$capture=$probe.Children['CaptureDescriptions'][0].Children['CaptureDesc'][0].Attributes
$capture['Atmosphere'].Value=$night
$prefix="$level/LightProbes/${id}_${night}_"
foreach ($kind in 'Diffuse','Specular') {
    $capture["${kind}IBL"].Value="$prefix${kind}_RGB.dds"
    $capture["${kind}AlphaIBL"].Value="$prefix${kind}_Alpha.dds"
}
[void](Save-VWResource $resource "$level/LightProbes/$id.lsf")
foreach ($name in 'thumbnail','templateThumbnail','banner') {
    [IO.File]::Copy("$PSScriptRoot/cards/$name.png","$data/$level/$name.png")
}
& $Python -B "$PSScriptRoot/physics.py" "$work/Cook" $phase
if ($LASTEXITCODE) { throw 'Invalid physics inputs' }
$physics=Get-Content "$work/Cook/physics.json" -Raw | ConvertFrom-Json
$goal="$module/Story/RawFiles/Goals/VW_Opening.txt"
[IO.File]::Copy("$src/goals/VW_Opening.txt","$data/$goal")
& "$PSScriptRoot/static.ps1" -Cache $Cache -Tools $Tools -Module "$data/$module" -Scratch "$work/compiler"

# Rebind only the existing private Base_PBR seed's three enabled texture links.
$ref="$Studio/data/$bank"
$matFile=Read-VWResource "$ref/13995c7c-054e-4122-9870-90dd91beefc2.lsf"
$mat=Get-VWEntry $matFile MaterialBank
$shader='Public/Shared/Assets/Materials/Base_PBR/Base_PBR.lsb'
if ($mat.Attributes['SourceFile'].Value -cne $shader) { throw 'Shader seed' }
$mat.Attributes['ID'].Value=$plan.material
$mat.Attributes['MaterialName'].Value='VW_Workshop_PBR'
$slots=@($mat.Children['Texture2DParameters'] | Where-Object { $_.Attributes['Enabled'].Value })
if ($slots.Count -ne 3) { throw 'Unexpected texture dependency' }
foreach ($map in $plan.maps) {
    $slot=@($slots | Where-Object { $_.Attributes['ParameterName'].Value -ceq $map.slot })
    if ($slot.Count -ne 1) { throw 'Shader slot' }
    $id=$slot[0].Attributes['ID'].Value
    $texFile=Read-VWResource "$ref/$id.lsf"
    $a=(Get-VWEntry $texFile TextureBank).Attributes
    $name="VW_Workshop_$($map.suffix)"
    $path="$public/Assets/Textures/$name.dds"
    if ($a['ID'].Value -cne $id -or $a['Name'].Value -cne "VW_A03_01_$($map.suffix)") { throw 'Map mismatch' }
    $a['Name'].Value=$a['Template'].Value=$name
    $a['SourceFile'].Value=$path
    $a['ID'].Value=$slot[0].Attributes['ID'].Value=$map.id
    [IO.File]::Copy("$src/bindings-v2/$name.dds","$data/$path")
    $a=(Get-VWEntry (Save-VWResource $texFile "$bank/$($map.id).lsf") TextureBank).Attributes
    if ($a['ID'].Value -cne $map.id -or $a['SourceFile'].Value -cne $path -or $a['Streaming'].Value -or
        $a['SRGB'].Value -ne ($map.suffix -eq 'BM')) { throw "Texture link $name" }
}
$mat=Get-VWEntry (Save-VWResource $matFile "$bank/$($plan.material).lsf") MaterialBank
if ($mat.Attributes['ID'].Value -cne $plan.material -or $mat.Attributes['SourceFile'].Value -cne $shader) { throw 'Material' }
foreach ($slot in $mat.Children['Texture2DParameters']) {
    if (!$slot.Attributes['Enabled'].Value) { continue }
    $name=$slot.Attributes['ParameterName'].Value
    $map=$plan.maps | Where-Object slot -CEQ $name
    if (!$map -or $slot.Attributes['ID'].Value -cne $map.id) { throw 'Unresolved parameter' }
}

# Match the engine-facing 16-bit format of the earlier dial. Indices here share vertices.
$options=[LSLib.Granny.Model.ExporterOptions]::new()
$options.LoadGameSettings('DivinityOriginalSin2DE')
foreach ($mesh in ($plan.models + @([pscustomobject]@{name='VW_DeckCollision'}))) {
    $name=$mesh.name
    $path="$public/Assets/Models/$name"
    $binary=if ($name -ceq 'VW_DeckCollision') { "$work/$name.GR2" } else { "$data/$path.GR2" }
    $model=[LSLib.Granny.GR2Utils]::LoadModel("$src/converted/$name.GR2")
    $top=$model.TriTopologies[0]
    $count=$model.Meshes[0].PrimaryVertexData.Vertices.Count
    if ($model.Models.Count -ne 1 -or $model.Meshes.Count -ne 1 -or $model.Meshes[0].Name -cne $name -or
        $count -gt 65535 -or $top.Groups.Count -ne 1 -or !$top.Indices.Count -or $top.Indices.Count%3) { throw "Invalid $name" }
    $model.Models[0].Name=$name
    $indices=[int[]]$top.Indices
    if ([Linq.Enumerable]::Max($indices) -ge $count -or [Linq.Enumerable]::Min($indices) -lt 0) { throw 'Index bounds' }
    $top.Indices16=[Collections.Generic.List[uint16]]([uint16[]]$indices)
    $top.Indices=$null
    $writer=[LSLib.Granny.GR2.GR2Writer]::new()
    $writer.Format='LittleEndian64'
    $writer.AlternateMagic=$options.AlternateSignature
    $writer.VersionTag=$options.VersionTag
    [IO.File]::WriteAllBytes($binary,$writer.Write($model,0))
    # GR2Utils.LoadModel mirrors X during PostLoad. Inspect actual stored coordinates
    # and 16-bit winding here, before that viewer-space transform runs a second time.
    $reader=[LSLib.Granny.GR2.GR2Reader]::new([IO.File]::OpenRead($binary))
    $read=[LSLib.Granny.Model.Root]::new()
    try {
        $reader.Read($read)
        if ($reader.Tag -ne $options.VersionTag) { throw 'Game version' }
    } finally { $reader.Dispose() }
    $points=$read.Meshes[0].PrimaryVertexData.Vertices
    if ($read.Models[0].Name -cne $name -or $read.Meshes[0].Name -cne $name -or
        $points.Count -ne $count -or $read.ArtToolInfo.UnitsPerMeter -ne 1 -or
        ($read.ArtToolInfo.UpVector -join ',') -cne '0,1,0' -or
        ![Linq.Enumerable]::SequenceEqual($indices,[int[]]$read.TriTopologies[0].Indices16)) { throw 'GR2 readback' }
    $sourcePoints=$model.Meshes[0].PrimaryVertexData.Vertices
    for ($j=0;$j -lt $count;$j++) {
        if (!$points[$j].Position.Equals($sourcePoints[$j].Position) -or
            !$points[$j].TextureCoordinates0.Equals($sourcePoints[$j].TextureCoordinates0)) { throw 'Stored vertex differs' }
    }
    Write-Output "$name $count vertices, $($indices.Count/3) triangles verified"
    if ($name -ceq 'VW_DeckCollision') { continue }
    $vFile=Read-VWResource "$ref/7247ab22-f690-4da2-b101-aab8920612ec.lsf"
    $v=Get-VWEntry $vFile VisualBank
    $v.Attributes['ID'].Value=$mesh.visual
    $v.Attributes['Name'].Value=$name
    $v.Attributes['Template'].Value="$path.$name.0"
    $v.Attributes['SourceFile'].Value="$path.GR2"
    $v.Children['Objects'][0].Attributes['ObjectID'].Value="$name.$name.0"
    $v.Children['Objects'][0].Attributes['MaterialID'].Value=$plan.material
    $v=Get-VWEntry (Save-VWResource $vFile "$bank/$($mesh.visual).lsf") VisualBank
    if ($v.Attributes['ID'].Value -cne $mesh.visual -or $v.Attributes['Template'].Value -cne "$path.$name.0" -or
        $v.Attributes['SourceFile'].Value -cne "$path.GR2" -or $v.Children['Objects'].Count -ne 1 -or
        $v.Children['Objects'][0].Attributes['ObjectID'].Value -cne "$name.$name.0" -or
        $v.Children['Objects'][0].Attributes['MaterialID'].Value -cne $plan.material) { throw 'Visual readback' }
    $rFile=Read-VWResource "$Studio/data/$public/RootTemplates/9355a832-38f1-4db4-8c9c-e4e0a1f6bc87.lsf"
    $a=(Get-VWObject $rFile).Attributes
    $a['Name'].Value=$name
    $a['MapKey'].Value=$mesh.root
    $a['VisualTemplate'].Value=$mesh.visual
    if ($mesh.name -ceq 'VW_Deck') {
        if ($physics.parts[0].root -cne $mesh.root) { throw 'Wrong walk binding' }
        $walk=[LSLib.LS.NodeAttribute]::new('Bool')
        $walk.Value=$true
        $a.Add('WalkOn',$walk)
    }
    $a=(Get-VWObject (Save-VWResource $rFile "$public/RootTemplates/$($mesh.root).lsf")).Attributes
    if ($a['MapKey'].Value -cne $mesh.root -or $a['VisualTemplate'].Value -cne $mesh.visual -or
        $a['PhysicsTemplate'].Value -or $a['Type'].Value -cne 'item') { throw 'Root readback' }
}

# Separate, invisible collision anchor. The editor binds both PhysicsTemplate IDs after cooking.
$anchor=$physics.parts[1]
$rFile=Read-VWResource "$Studio/data/$public/RootTemplates/9355a832-38f1-4db4-8c9c-e4e0a1f6bc87.lsf"
$a=(Get-VWObject $rFile).Attributes
$a['Name'].Value='VW_Barriers'
$a['MapKey'].Value=$anchor.root
$a['VisualTemplate'].Value=''
$walk=[LSLib.LS.NodeAttribute]::new('Bool')
$walk.Value=$false
$a.Add('WalkOn',$walk)
$a=(Get-VWObject (Save-VWResource $rFile "$public/RootTemplates/$($anchor.root).lsf")).Attributes
if ($a['VisualTemplate'].Value -or $a['PhysicsTemplate'].Value -or $a['WalkOn'].Value) { throw 'Invalid barrier root' }

$shared=Read-VWResource "$Studio/ref/Public/Shared/RootTemplates/_merged.lsf"
$external=@{
    $leverTemplate='PUZ_Lever_Floor_A'
    'e1dd1fce-eb20-4824-b232-5a78344351b1'='StartPoint'
    'b17d9a3e-776b-4bc4-b77a-ea0d26590ba3'='Humans_Female_Clothing_Common'
    'c58752b1-b22b-48b9-ab8c-5344a9d63bec'='Humans_Male_Clothing_Common'
}
foreach ($obj in $shared.Regions['Templates'].Children['GameObjects']) {
    $a=$obj.Attributes
    $id=$a['MapKey'].Value
    if ($id -and $external.ContainsKey($id) -and $a['Name'].Value -ceq $external[$id]) { $external.Remove($id) }
}
if ($external.Count) { throw 'Missing shared dependencies' }

$barrier=[pscustomobject]@{kind='prop';key='barriers';template=$anchor.root;id=$physics.placement
    at=$physics.position;rotation=@(0,0,0,1)}
foreach ($row in ($plan.placements + @($barrier))) {
    $template=$row.template
    switch ($row.kind) {
        'start' {
            $dir='Triggers'
            $file=Read-VWResource "$seed/$level/$dir/$($row.id).lsf"
            $a=(Get-VWObject $file).Attributes
            if ($a['Player'].Value -ne [int]$row.key -or $a['TemplateName'].Value -cne $template) { throw 'Start slot' }
        }
        'actor' {
            $dir='Characters'
            $file=Read-VWResource "$Studio/data/$level/$dir/56c64107-439b-4d39-92eb-000000000201.lsf"
            $a=(Get-VWObject $file).Attributes
            $a['DisplayName'].Value.Handle="ResStr_$($row.id.Replace('-',''))"
            $a['DisplayName'].Value.Value=$row.label
        }
        { $_ -in 'item','prop' } {
            $dir='Items'
            $file=Read-VWResource "$Studio/data/$level/$dir/$lever.lsf"
            $obj=Get-VWObject $file
            $a=$obj.Attributes
            if ($a['TemplateName'].Value -cne $leverTemplate -or $obj.Children.ContainsKey('InventoryList')) { throw 'Expected prior lever' }
            if ($row.kind -eq 'item') {
                if ($template -cne $leverTemplate -or !$row.label) { throw 'Unknown control' }
                $label=[LSLib.LS.NodeAttribute]::new('TranslatedString')
                $label.Value=[LSLib.LS.TranslatedString]::new()
                $label.Value.Handle="ResStr_$($row.id.Replace('-',''))"
                $label.Value.Value=$row.label
                $a.Add('DisplayName',$label)
                foreach ($key in 'CanBeMoved','CanBePickedUp') {
                    $fixed=[LSLib.LS.NodeAttribute]::new('Bool')
                    $fixed.Value=$false
                    $a.Add($key,$fixed)
                }
            }
            elseif ($template -cnotin $plan.models.root -and $template -cne $anchor.root) { throw 'Unknown root' }
        }
        default { throw 'Bad instance' }
    }
    $a['TemplateName'].Value=$template
    $a['MapKey'].Value=$row.id
    $a['Name'].Value="VW_$($row.kind)_$($row.key)"
    $tf=(Get-VWObject $file).Children['Transform'][0].Attributes
    $tf['Position'].Value=[single[]]$row.at
    $tf['RotationQuat'].Value=[single[]]$row.rotation
    $tf['Scale'].Value=if ($row.kind -eq 'item') { [single]0.78 } else { [single]1.0 }
    $relative="$level/$dir/$($row.id).lsf"
    $copy=Get-VWObject (Save-VWResource $file $relative)
    if ($row.kind -eq 'item' -and ($copy.Children.ContainsKey('InventoryList') -or
        $copy.Attributes['DisplayName'].Value.Value -cne $row.label -or
        $copy.Attributes['CanBeMoved'].Value -ne $false -or $copy.Attributes['CanBePickedUp'].Value -ne $false)) {
        throw 'Lost fixed control settings'
    }
    $attr=$copy.Attributes
    $saved=$copy.Children['Transform'][0].Attributes
    if ($attr['MapKey'].Value -cne $row.id -or $attr['LevelName'].Value -cne $plan.level -or
        $attr['TemplateName'].Value -cne $template -or $saved['Scale'].Value -ne $tf['Scale'].Value -or
        ($saved['Position'].Value -join ',') -cne ($tf['Position'].Value -join ',') -or
        ($saved['RotationQuat'].Value -join ',') -cne ($tf['RotationQuat'].Value -join ',')) { throw "Transform $relative" }
    if ($dir -eq 'Characters' -and ($attr['DisplayName'].Value.Value -cne $row.label -or
        $attr['IsPlayer'].Value -or $attr['IsGlobal'].Value)) { throw 'Invalid NPC' }
}
$targets=[regex]::Matches([IO.File]::ReadAllText("$data/$goal"),'DB_VW_Open_Key\("([a-f0-9-]{36})"')
if ($targets.Count -ne 11) { throw 'Goal registration' }
foreach ($target in $targets) {
    $a=(Get-VWObject (Read-VWResource "$data/$level/Items/$($target.Groups[1].Value).lsf")).Attributes
    if ($a['TemplateName'].Value -cne $leverTemplate) { throw 'Goal bound to non-lever' }
}
Write-Output 'Verified 8 residents, 4 starts, 5 scenery items, 1 barrier anchor, 11 lever controls and their registrations.'

# Inspection PAK only. Always omit Editor, Projects and compiler inputs.
$paths=@(foreach ($tree in $module,$public) {
    foreach ($f in Get-ChildItem -LiteralPath "$data/$tree" -Recurse -File) {
        $path=[IO.Path]::GetRelativePath($data,$f.FullName).Replace('\','/')
        if ($path -notmatch '/(Ai|Vision)/') { $path }
    }
})
if ($paths.Count -ne 63) { throw "Unexpected package inventory $($paths.Count)" }
& "$PSScriptRoot/pack.ps1" -Tools $Tools -data $data -work $work -paths $paths -Name inspection-only
& "$PSScriptRoot/native.ps1" -Import (Split-Path $work -Leaf) -Phase2 $phase -Python $Python
