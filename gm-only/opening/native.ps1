#requires -Version 7.3
# Private readback of the opening preview only. No installation or scene-card data.
param([Parameter(Mandatory)][ValidatePattern('^import-[a-f0-9]{32}$')][string]$Import,
      [Parameter(Mandatory)][string]$Phase2,[string]$Python='python')
$ErrorActionPreference='Stop'
if (Get-Process DivinityEngine2,EoCApp -ErrorAction SilentlyContinue) { throw 'Close the editor and game' }
$root=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$workRoot="$root/.local/opening"
$data="$root/.local/studio/data"
$seed='VWStage01_a6f7bf50-11c4-46d8-b3e2-e3f2ffdd936b'
$module="Mods/$seed"
$level="$module/Levels/VW_A01"
$storyDir="$data/$module/Story"
foreach ($dir in "$root/.local",$workRoot,"$workRoot/$Import","$root/.local/studio",$data) {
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
$io=[IO.File]::OpenRead("$storyDir/story.div.osi")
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
if ($targets.Count -ne 11 -or ([regex]::Matches($scriptText,'CharacterUsedItem\(')).Count -ne 14) { throw 'Unexpected rules' }
Write-Output "$($actual.Count) compiled lines agree with authored rules."

# Start from the detached import's manifest. Drop every stale image and all compiler inputs.
$paths=@("$module/Story/story.div.osi","$level/Ai/navigationPortals.lsf",
         "Public/$seed/RootTemplates/859be531-3c85-49fe-b412-72c378474047.lsf")
$probe='96f00771-4123-8e94-4ccc-baf2c5cff142'
$manifest=Get-Content -LiteralPath "$workRoot/$Import/SHA256SUMS"
if ($manifest.Count -ne 70) { throw 'Unexpected input count' }
foreach ($line in $manifest) {
    $hash,$path=$line -split '  ',2
    if ($hash -cnotmatch '^[A-F0-9]{64}$' -or $path.Contains('..') -or
        $path -cnotmatch "^(Mods|Public)/$seed/[-a-zA-Z0-9_./\[\]]+$") { throw 'Invalid seed path' }
    if ($path -match '/WorldMap/|\.png$|/Story/|/LightProbes/.+\.dds$') { continue }
    $file="$data/$path"
    $id=[IO.Path]::GetFileNameWithoutExtension($path)
    $same=(Get-FileHash -LiteralPath $file).Hash -ceq $hash
    if ($id -cin $targets) {
        $obj=[LSLib.LS.ResourceUtils]::LoadResource($file,$load).Regions['Templates'].Children['GameObjects'][0]
        if ($obj.Attributes['MapKey'].Value -cne $id -or
            $obj.Attributes['TemplateName'].Value -cne '0f1ec892-bb40-4ce0-a751-9105c0a62f62' -or
            $obj.Children['InventoryList'].Count -ne 1 -or $obj.Children['InventoryList'][0].Children.Count) {
            throw "Unverified control $id"
        }
    } elseif ($path -match '/Ai/|/Vision/|/LightProbes/|/meta\.lsb$') {
        if ($same) { throw "Seed output $path" }
    } elseif (!$same) { throw "Unexpected change $path" }
    $paths+=$path
}
foreach ($id in $targets) { if ("$level/Items/$id.lsf" -cnotin $paths) { throw "Missing target $id" } }
foreach ($channel in 'Diffuse_RGB','Diffuse_Alpha','Specular_RGB','Specular_Alpha') {
    $paths+="$level/LightProbes/$($probe)_73e03af9-7ab1-47a7-906b-a4e0362045ef_$channel.dds"
}
foreach ($i in 1..175) { $paths+=("$level/Items/35cf856a-1aad-4426-991a-{0:d12}.lsf" -f $i) }
if (($paths|Sort-Object -Unique).Count -ne 242 -or $paths.Count -ne 242) { throw 'Unexpected rehearsal payload' }
foreach ($path in $paths) { if (!(Get-Item -LiteralPath "$data/$path").Length) { throw "Empty $path" } }
$work=(New-Item -ItemType Directory -Path "$workRoot/rehearsal-$([guid]::NewGuid().ToString('N'))").FullName
& "$PSScriptRoot/pack.ps1" -Tools $Tools -data $data -work $work -paths $paths -Name native-rehearsal
