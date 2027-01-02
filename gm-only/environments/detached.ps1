#requires -Version 7.3
# Private resource fragments only. No module installation, level metadata, PAK or story binary.
param(
    [Parameter(Mandatory)][string]$Python,
    [Parameter(Mandatory)][string]$Handoff,
    [Parameter(Mandatory)][string]$Inventory,
    [Parameter(Mandatory)][string]$Fixtures,
    [Parameter(Mandatory)][string]$Pin,
    [Parameter(Mandatory)][string]$ToolsRoot
)
$ErrorActionPreference='Stop'
$timer=[Diagnostics.Stopwatch]::StartNew()
$prep=@(& $Python -B "$PSScriptRoot/detached.py" --handoff $Handoff --inventory $Inventory --fixtures $Fixtures --pin $Pin --tools $ToolsRoot)
if($LASTEXITCODE -or !$prep){throw 'Private input verification failed'}
$work=$prep[-1]
$work
$job=Get-Content -LiteralPath "$work/plan.json" -Raw|ConvertFrom-Json
$kit=$job.kit
$src=$job.source
$Tools=$job.tools
$folder=$job.folder
$data=[IO.Directory]::CreateDirectory("$work/fragments").FullName
$decoded=[IO.Directory]::CreateDirectory("$work/decode").FullName
$project=Get-Content -LiteralPath "$kit/bind/project.json" -Raw|ConvertFrom-Json
$public="Public/$folder"
$bank="$public/Content/Assets/[PAK]_$($folder.Split('_')[0])"
foreach($dir in $bank,"$public/RootTemplates","$public/Assets/Models","$public/Assets/Textures"){
    [void][IO.Directory]::CreateDirectory("$data/$dir")
}
$seals=@{}
$evidence=@{}
function Confirm-VWFragment([string]$relative) {
    $seals.Add($relative,(Get-FileHash -LiteralPath "$data/$relative").Hash.ToLowerInvariant())
}
if ([AppDomain]::CurrentDomain.GetAssemblies().GetName().Name -contains 'LSLib'){throw 'Use a fresh PowerShell session'}
[void][Reflection.Assembly]::LoadFrom("$Tools/LSLib.dll")
$load=[LSLib.LS.ResourceLoadParameters]::FromGameVersion('DivinityOriginalSin2DE')
$save=[LSLib.LS.ResourceConversionParameters]::FromGameVersion('DivinityOriginalSin2DE')
$leverTemplate='b2caaad3-a783-43ea-a371-dcb77628823d'
function Read-VWResource([string]$File) {
    [LSLib.LS.ResourceUtils]::LoadResource($File,$load)
}
function Save-VWResource($Resource,[string]$Relative) {
    if ($Relative -notmatch '/[0-9a-f-]{36}\.lsf$' -or $Relative.Contains('..') -or $Relative.Contains('\')) { throw 'unsafe resource' }
    $target="$data/$Relative"
    if (Test-Path -LiteralPath $target) { throw "Duplicate $Relative" }
    [LSLib.LS.ResourceUtils]::SaveResource($Resource,$target,$save)
    Confirm-VWFragment $Relative
    $check=Read-VWResource $target
    $xml="$decoded/$([IO.Path]::GetFileNameWithoutExtension($Relative)).lsx"
    if([IO.File]::Exists($xml)){throw 'Duplicate ID'}
    [LSLib.LS.ResourceUtils]::SaveResource($check,$xml,$save)
    $evidence.Add([IO.Path]::GetFileName($xml),(Get-FileHash -LiteralPath $xml).Hash.ToLowerInvariant())
    $check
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

$maps=foreach($slotName in 'basecolor','normalmap','physicalmap'){
 $part=$project.material.slots.$slotName
 if((Get-FileHash -LiteralPath "$kit/bind/dds/$($part.source)").Hash -ne $part.sha){throw 'texture'}
 [pscustomobject]@{slot=$slotName;suffix=$part.source.Substring(12,2);id=$part.id}
}
$plan=[pscustomobject]@{material=$project.material.material;maps=$maps}
$matFile=Read-VWResource "$src/material.lsf"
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
    $texFile=Read-VWResource "$src/$($map.suffix).lsf"
    $a=(Get-VWEntry $texFile TextureBank).Attributes
    $name="VWReach_$($map.suffix)"
    $path="$public/Assets/Textures/$name.dds"
    if ($a['ID'].Value -cne $id -or !$a['Name'].Value) { throw 'Map mismatch' }
    $a['Name'].Value=$a['Template'].Value=$name
    $a['SourceFile'].Value=$path
    $a['ID'].Value=$slot[0].Attributes['ID'].Value=$map.id
    [IO.File]::Copy("$kit/bind/dds/VW_Workshop_$($map.suffix).dds","$data/$path")
    Confirm-VWFragment $path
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
$starts=@{}
foreach ($i in 0..3) {
    $a=(Get-VWObject (Read-VWResource "$src/start$i.lsf")).Attributes
    $slot=[int]$a['Player'].Value
    if ($slot -notin (0..3)) { throw 'Invalid start slot' }
    $starts.Add($slot,"start$i")
}
foreach($code in $job.scenes){
    $info=Get-Content -LiteralPath "$kit/bind/$code.json" -Raw|ConvertFrom-Json
    $level="Mods/$folder/Levels/$($info.level)"
    foreach($dir in 'Items','Triggers','Characters'){[void][IO.Directory]::CreateDirectory("$data/$level/$dir")}
    $models=foreach($role in 'floor','dressing','setpiece'){
     $part=$info.resources.$role
     [pscustomobject]@{role=$role;name=[IO.Path]::GetFileNameWithoutExtension($part.source);visual=$part.id;root=$part.root;physics=$part.physics}
    }
    $plan=[pscustomobject]@{level=$info.level;models=$models;material=$project.material.material;maps=$maps}
    $anchor=$info.resources.barrier
    foreach ($mesh in $plan.models) {
        $name=$mesh.name
        $path="$public/Assets/Models/$name"
        $binary="$data/$path.GR2"
        $model=[LSLib.Granny.GR2Utils]::LoadModel("$src/$name.GR2")
        $top=$model.TriTopologies[0]
        $count=$model.Meshes[0].PrimaryVertexData.Vertices.Count
        if ($model.Models.Count -ne 1 -or $model.Meshes.Count -ne 1 -or $model.Meshes[0].Name -cne $name -or
            $count -gt 65535 -or $top.Groups.Count -ne 1 -or !$top.Indices.Count -or $top.Indices16.Count -or $top.Indices.Count%3) { throw "Invalid $name" }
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
        Confirm-VWFragment "$path.GR2"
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

        $stream=[IO.BinaryWriter]::new([IO.File]::Create("$decoded/$($mesh.name).corners"))
        try{
            foreach($index in $read.TriTopologies[0].Indices16){
                $point=$read.Meshes[0].PrimaryVertexData.Vertices[$index]
                foreach($xyz in $point.Position,$point.Normal){
                    $stream.Write([single]$xyz.X);$stream.Write([single]$xyz.Y);$stream.Write([single]$xyz.Z)
                }
                $stream.Write([single]$point.TextureCoordinates0.X);$stream.Write([single]$point.TextureCoordinates0.Y)
            }
        }finally{$stream.Dispose()}
        $cornerFile="$($mesh.name).corners"
        $evidence.Add($cornerFile,(Get-FileHash -LiteralPath "$decoded/$cornerFile").Hash.ToLowerInvariant())

        $vFile=Read-VWResource "$src/visual.lsf"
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
        $rFile=Read-VWResource "$src/root.lsf"
        $a=(Get-VWObject $rFile).Attributes
        $a['Name'].Value=$name
        $a['MapKey'].Value=$mesh.root
        $a['VisualTemplate'].Value=$mesh.visual
        if ($mesh.role -ceq 'floor') {
            if (!$mesh.physics) { throw 'Wrong walk binding' }
            $walk=[LSLib.LS.NodeAttribute]::new('Bool')
            $walk.Value=$true
            $a['PhysicsTemplate'].Value=$mesh.physics
            $a.Add('WalkOn',$walk)
        }
        $a=(Get-VWObject (Save-VWResource $rFile "$public/RootTemplates/$($mesh.root).lsf")).Attributes
        if ($a['MapKey'].Value -cne $mesh.root -or $a['VisualTemplate'].Value -cne $mesh.visual -or
            $a['PhysicsTemplate'].Value -ne [string]$mesh.physics -or $a['Type'].Value -cne 'item') { throw 'Root readback' }
    }
    $rFile=Read-VWResource "$src/root.lsf"
    $a=(Get-VWObject $rFile).Attributes
    $a['Name'].Value="VW_${code}_Barriers"
    $a['MapKey'].Value=$anchor.root
    $a['VisualTemplate'].Value=''
    $walk=[LSLib.LS.NodeAttribute]::new('Bool')
    $walk.Value=$false
    $a['PhysicsTemplate'].Value=$anchor.physics
    $a.Add('WalkOn',$walk)
    $a=(Get-VWObject (Save-VWResource $rFile "$public/RootTemplates/$($anchor.root).lsf")).Attributes
    if ($a['VisualTemplate'].Value -or $a['PhysicsTemplate'].Value -ne $anchor.physics -or $a['WalkOn'].Value) { throw 'Invalid barrier root' }

    $rows=@($info.items)
    foreach($s in $info.starts){$rows+=[pscustomobject]@{kind='start';id=$s.id;seedId=$starts[[int]$s.player];key=$s.player;template=$s.template;at=$s.at;rotation=@(0,0,0,1)}}
    $npc=$info.presenter
    $rows+=[pscustomobject]@{kind='actor';id=$npc.id;key='Presenter';label='Presenter';template=$npc.template;at=$npc.at;rotation=@(0,0,0,1)}
    foreach($role in 'floor','setpiece','dressing','barrier'){
     $part=$info.resources.$role
     $rows+=[pscustomobject]@{kind='prop';id=$part.placement;template=$part.root;key=$role;at=$part.at;rotation=@(0,0,0,1)}
    }
    foreach($row in $rows){
        $template=$row.template
        switch ($row.kind) {
            'start' {
                $dir='Triggers'
                $file=Read-VWResource "$src/$($row.seedId).lsf"
                $a=(Get-VWObject $file).Attributes
                if ($a['Type'].Value -cne 'trigger' -or $a['Player'].Value -ne [int]$row.key -or $a['TemplateName'].Value -cne $template) { throw 'Start slot' }
            }
            'actor' {
                $dir='Characters'
                $file=Read-VWResource "$src/female.lsf"
                if ((Get-VWObject $file).Attributes['TemplateName'].Value -cne $template) { $file=Read-VWResource "$src/male.lsf" }
                if ((Get-VWObject $file).Attributes['TemplateName'].Value -cne $template) { throw 'Missing presenter' }
                $a=(Get-VWObject $file).Attributes
                $a['DisplayName'].Value.Handle="ResStr_$($row.id.Replace('-',''))"
                $a['DisplayName'].Value.Value=$row.label
            }
            { $_ -in 'item','prop' } {
                $dir='Items'
                $file=Read-VWResource "$src/lever.lsf"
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
        $sourceLevel=$a['LevelName'].Value
        $a['LevelName'].Value=$plan.level
        $a['TemplateName'].Value=$template
        $a['MapKey'].Value=$row.id
        $a['Name'].Value="VW_$($row.kind)_$($row.key)"
        $object=Get-VWObject $file
        if($object.Children.ContainsKey('LayerList')){
            $layers=$object.Children['LayerList'][0].Children['Layers'][0].Children['Object']
            if($layers.Count -ne 1 -or $layers[0].Attributes['MapKey'].Value -cne $sourceLevel){throw 'unexpected layer'}
            $layers[0].Attributes['MapKey'].Value=$plan.level
        }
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
        if ($copy.Children.ContainsKey('LayerList') -and $copy.Children['LayerList'][0].Children['Layers'][0].Children['Object'][0].Attributes['MapKey'].Value -cne $plan.level){throw 'layer readback'}
        $attr=$copy.Attributes
        $saved=$copy.Children['Transform'][0].Attributes
        if ($attr['MapKey'].Value -cne $row.id -or $attr['LevelName'].Value -cne $plan.level -or
            $attr['TemplateName'].Value -cne $template -or $saved['Scale'].Value -ne $tf['Scale'].Value -or
            ($saved['Position'].Value -join ',') -cne ($tf['Position'].Value -join ',') -or
            ($saved['RotationQuat'].Value -join ',') -cne ($tf['RotationQuat'].Value -join ',')) { throw "Transform $relative" }
        if ($dir -eq 'Characters' -and ($attr['DisplayName'].Value.Value -cne $row.label -or
            $attr['IsPlayer'].Value -or $attr['IsGlobal'].Value)) { throw 'Invalid NPC' }
    }
}
[IO.File]::WriteAllText("$work/evidence.json",($evidence|ConvertTo-Json -Compress))
[IO.File]::WriteAllText("$work/emitted.json",($seals|ConvertTo-Json -Compress))
"Emission and input checks in $($timer.Elapsed.TotalSeconds) seconds"
& $Python -B "$PSScriptRoot/detached.py" --audit $work
if($LASTEXITCODE){throw 'Unverified fragments'}
"Total seconds $($timer.Elapsed.TotalSeconds)"
