#requires -Version 7.3
# Read-only diagnostics for this opening and DE grid version only.
param([Parameter(Mandatory)][string]$Grid,[Parameter(Mandatory)][string]$Tools,
      [ValidateCount(4,4)][double[]]$MapBounds)
$ErrorActionPreference='Stop'
$lib=Get-Item -LiteralPath "$Tools/K4os.Compression.LZ4.dll"
if($lib.LinkType -or (Get-FileHash $lib.FullName).Hash -cne 'E282AADC2353B864FE95CD5FB525A1A093D99A30A5BF2530B7AB831D56179816'){throw 'Check pinned LZ4 library'}
if(([Reflection.Assembly]::LoadFrom($lib.FullName)).Location -ine $lib.FullName){throw 'Unexpected LZ4 assembly'}
$f=Get-Item -LiteralPath $Grid
if($f.LinkType -or $f.Length -gt 1MB -or $f.Length -le 32){throw 'Invalid grid size'}
$b=[IO.File]::ReadAllBytes($f.FullName)
foreach($p in 4,8){if([BitConverter]::ToInt32($b,$p) -ne 130){throw 'Unexpected dimensions'}}
foreach($p in 12,20){if([BitConverter]::ToSingle($b,$p) -ne -0.5){throw 'Unexpected origin'}}
$n=[BitConverter]::ToInt32($b,24)
if([BitConverter]::ToInt32($b,0) -ne 4 -or [BitConverter]::ToSingle($b,16) -ne 0 -or
   [BitConverter]::ToInt32($b,28) -ne $b.Length-32 -or $n -le 0 -or $n -gt 1MB){throw 'Invalid v4 grid header'}
# The surveyed grid is 130 half-metre cells from -0.5 to 64.5 on each axis.
# A full render may also include the visual apron beginning at -8.0.
if ($PSBoundParameters.ContainsKey('MapBounds')) {
    foreach ($i in 0,1) {
        $centre=$MapBounds[$i]
        $span=$MapBounds[$i+2]
        if (![double]::IsFinite($centre) -or ![double]::IsFinite($span) -or
            $span -lt 65 -or $span -gt 74 -or ($centre-$span/2) -gt -0.49999 -or
            ($centre+$span/2) -lt 64.49999) { throw 'Map misses grid or exceeds surveyed bounds' }
    }
    if ([math]::Abs($MapBounds[2]-$MapBounds[3]) -gt 0.0001) { throw 'Non-square map' }
}
$ms=[IO.MemoryStream]::new($b,32,$b.Length-32,$false)
$z=[IO.Compression.ZLibStream]::new($ms,[IO.Compression.CompressionMode]::Decompress)
try {
    $inputBytes=[byte[]]::new($n)
    $z.ReadExactly($inputBytes,0,$n)
    if($z.ReadByte() -ne -1){throw 'Unexpected grid tail'}
} finally {$z.Dispose();$ms.Dispose()}
$raw=[byte[]]::new(130*130*16)
if([K4os.Compression.LZ4.LZ4Codec]::Decode($inputBytes,0,$n,$raw,0,$raw.Length) -ne $raw.Length){throw 'Invalid grid records'}
function Read-VWCellOffset([int]$X,[int]$Z) {16*(130*$Z+$X)}
function Get-VWOpeningHeight([int]$X,[int]$Z) {
    [BitConverter]::ToInt16($raw,(Read-VWCellOffset $X $Z)+8)/4.0
}
"Grid $((Get-FileHash $f.FullName).Hash)"
foreach($sample in @(@(59,38),@(58,36),@(58,41),@(59,41),@(59,44),@(48,56),@(45,57),@(51,57),@(45,61),@(51,61))){
    $x,$z=$sample
    $height=Get-VWOpeningHeight $x $z
    $flags=[BitConverter]::ToUInt32($raw,(Read-VWCellOffset $x $z))
    "cell ($x,$z) centre ($($x/2-.25),$($z/2-.25)) Y=$height raw=$flags"
}
# Compare a whole record to ordinary ground, without assigning undocumented movement flags.
$ground=[BitConverter]::ToString($raw,(Read-VWCellOffset 51 57),16)
if($ground -cne '00-00-00-00-00-00-00-00-00-00-FF-FF-FF-FF-00-00'){throw 'Control sample changed. Check in editor.'}
$same=0
foreach($i in 21..76){
    foreach($pair in @(@(20,$i,21,$i),@(76,$i,77,$i),@($i,20,$i,21),@($i,76,$i,77))){
        $a,$c,$d,$e=$pair
        if([BitConverter]::ToString($raw,(Read-VWCellOffset $a $c),16) -ceq $ground -and
           [BitConverter]::ToString($raw,(Read-VWCellOffset $d $e),16) -ceq $ground){$same++}
    }
}
"Adjacent ground-like pairs across rejected crop: $same/224. Confirm reachability and foot contact in the engine."
