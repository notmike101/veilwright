#requires -Version 7.3
# Internal to the two detached builds. Caller verifies tools and chooses the allowlist.
param([string]$Tools,[string]$data,[string]$work,[string[]]$paths,
      [ValidateSet('inspection-only','native-rehearsal')][string]$Name)
$ErrorActionPreference='Stop'
if (!$paths.Count -or ($paths | Where-Object {
    $_ -cnotmatch '^(Mods|Public)/VWStage01_a6f7bf50-11c4-46d8-b3e2-e3f2ffdd936b/[^:\\]+$' -or $_.Contains('..')
}) -or (Test-Path "$work/$Name.pak") -or (Test-Path "$work/readback") -or (Test-Path "$work/SHA256SUMS")) {
    throw 'Use a fresh local build directory and module-relative files'
}
# The CLI directory walker omits files below a .local ancestor. Supply the
# enumerated relative paths directly to the same writer, with no extra tree.
$pak="$work/$Name.pak"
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
Write-Output "Verified $($paths.Count) files in $Name. Do not install."
Write-Output (Get-FileHash -LiteralPath $pak).Hash
Write-Output $work
