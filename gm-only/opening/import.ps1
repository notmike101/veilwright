#requires -Version 7.3
# Detached inspection copy only. Never install, link or modify the seed in this script.
param([Parameter(Mandatory)][string]$Studio,[Parameter(Mandatory)][string]$Tools,
      [Parameter(Mandatory)][string]$Cache,[string]$Python='python')
$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$false
$root=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$src="$root/.local/opening"
foreach ($dir in "$root/.local",$src,"$src/converted","$src/geometry","$src/bindings",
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
$chest='90f95ba2-b3c2-43f0-a294-83fa32f5f666'
$chestTemplate='0f1ec892-bb40-4ce0-a751-9105c0a62f62'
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
$plan=Get-Content "$src/bindings/manifest.json" -Raw | ConvertFrom-Json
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
    if ($rel -match '/(Items|Triggers)/|\.txt$') { continue }
    [void][IO.Directory]::CreateDirectory((Split-Path -Parent "$data/$rel"))
    [IO.File]::Copy($file.FullName,"$data/$rel")
}
foreach ($rel in "$level/Items","$level/Characters","$level/Triggers",$bank,
        "$public/RootTemplates","$public/Assets/Models","$public/Assets/Textures","$module/Story/RawFiles/Goals") {
    [void][IO.Directory]::CreateDirectory("$data/$rel")
}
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
    [IO.File]::Copy("$src/bindings/$name.dds","$data/$path")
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
    $a=(Get-VWObject (Save-VWResource $rFile "$public/RootTemplates/$($mesh.root).lsf")).Attributes
    if ($a['MapKey'].Value -cne $mesh.root -or $a['VisualTemplate'].Value -cne $mesh.visual -or
        $a['PhysicsTemplate'].Value -or $a['Type'].Value -cne 'item') { throw 'Root readback' }
}

$shared=Read-VWResource "$Studio/ref/Public/Shared/RootTemplates/_merged.lsf"
$external=@{
    $chestTemplate='CONT_Humans_Citz_Chest_A'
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

foreach ($row in $plan.placements) {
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
            $file=Read-VWResource "$seed/$level/$dir/$chest.lsf"
            $a=(Get-VWObject $file).Attributes
            if ($a['TemplateName'].Value -cne $chestTemplate) { throw 'Incorrect seed' }
            if ($row.kind -eq 'item') { $template=$chestTemplate }
            elseif ($template -cnotin $plan.models.root) { throw 'Unknown root' }
        }
        default { throw 'Bad instance' }
    }
    $a['TemplateName'].Value=$template
    $a['MapKey'].Value=$row.id
    $a['Name'].Value="VW_$($row.kind)_$($row.key)"
    $tf=(Get-VWObject $file).Children['Transform'][0].Attributes
    $tf['Position'].Value=[single[]]$row.at
    $tf['RotationQuat'].Value=[single[]]$row.rotation
    $tf['Scale'].Value=if ($row.kind -eq 'item') { [single]0.52 } else { [single]1.0 }
    $relative="$level/$dir/$($row.id).lsf"
    $copy=Get-VWObject (Save-VWResource $file $relative)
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
    if ($a['TemplateName'].Value -cne $chestTemplate) { throw 'Goal bound to non-container' }
}
Write-Output 'Verified 8 residents, 4 starts, 5 scenery items, 11 interactable controls and their registrations.'

# Inspection PAK only. Always omit Editor, Projects and compiler inputs.
$paths=@(foreach ($tree in $module,$public) {
    foreach ($f in Get-ChildItem -LiteralPath "$data/$tree" -Recurse -File) {
        [IO.Path]::GetRelativePath($data,$f.FullName).Replace('\','/')
    }
})
if ($paths.Count -ne 70) { throw "Unexpected package inventory $($paths.Count)" }
# The CLI directory walker omits files below a .local ancestor. Supply the
# enumerated relative paths directly to the same writer, with no extra tree.
$pak="$work/inspection-only.pak"
$divine="$Tools/Divine.exe"
$build=[LSLib.LS.PackageBuildData]::new()
$build.Version=[LSLib.LS.Enums.GameEnumExtensions]::PAKVersion('DivinityOriginalSin2DE')
$build.Hash=$true
$build.Compression='LZ4'
if ($build.Version.ToString() -cne 'V13') { throw 'Unexpected package format' }
foreach ($path in ($paths | Sort-Object)) {
    $build.Files.Add([LSLib.LS.PackageBuildInputFile]::CreateFromFilesystem("$data/$path",$path))
}
$writer=[LSLib.LS.PackageWriterFactory]::Create($build,$pak)
try { $writer.Write() } finally { $writer.Dispose() }
$listing=@(& $divine -g dos2de -a list-package -s $pak | ForEach-Object { ($_ -split "\t")[0] })
if ($LASTEXITCODE -or $listing.Count -ne $paths.Count -or (Compare-Object $paths $listing -CaseSensitive)) { throw 'List' }
& $divine -g dos2de -a extract-package -s $pak -d "$work/readback" | Out-Null
if ($LASTEXITCODE) { throw 'Extract' }
$checks=foreach ($path in ($paths | Sort-Object)) {
    $hash=(Get-FileHash -LiteralPath "$data/$path").Hash
    if ((Get-FileHash -LiteralPath "$work/readback/$path").Hash -cne $hash) { throw "Readback $path" }
    "$hash  $path"
}
[IO.File]::WriteAllLines("$work/SHA256SUMS",$checks)
Write-Output "Verified $($paths.Count) inspection files. Engine collision, nav, lighting, minimap and story compile outstanding."
Write-Output (Get-FileHash -LiteralPath $pak).Hash
Write-Output $work
