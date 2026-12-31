#requires -Version 7.3
# Check archived synthetic profiles only. This cannot inspect runtime transport or authorize hosting.
param([Parameter(Mandatory)][string[]]$Configs)
$ErrorActionPreference='Stop'
if ($Configs.Count -ne 3) {throw 'Expected one host and two disposable client configurations'}
$seen=@()
$issues=@()
foreach ($cfg in $Configs) {
    $f=Get-Item -LiteralPath $cfg
    if ($f.Name -ine 'config.lsx' -or $f.LinkType -or $f.Length -gt 1MB -or $f.FullName -in $seen) { throw 'Unexpected or duplicate config' }
    $seen+=$f.FullName
    $xml=[xml]::new()
    $xml.XmlResolver=$null
    $doc=[IO.File]::ReadAllText($f.FullName)
    if ($doc -match '<!DOCTYPE'){throw 'Unexpected DTD'}
    $xml.LoadXml($doc)
    $root=$xml.SelectNodes("/save/region[@id='Config']/node[@id='root']/children")
    if ($root.Count -ne 1) {throw 'Unexpected configuration layout'}
    $set=@{EnableSteamP2P=4;GameVisibilityDirect=4;GameVisibilityOnline=4;GameVisibilityLAN=4;ForcePort=4;MasterVolume=6;EnableVoiceLogging=4;DirectConnectAddress=20}
    foreach ($key in $set.Keys) {
        $nodes=$root[0].SelectNodes("node[@id='ConfigEntry']/attribute[@id='MapKey' and @value='$key']")
        if ($nodes.Count -ne 1 -or $nodes[0].ParentNode.SelectNodes("attribute[@id='MapKey']").Count -ne 1) {throw "Missing or duplicate $key"}
        $type=$nodes[0].ParentNode.SelectNodes("attribute[@id='Type']")
        $kind=if ($key -eq 'DirectConnectAddress'){'1'}elseif ($key -eq 'MasterVolume'){'2'}else{'0'}
        if ($type.Count -ne 1 -or $type[0].GetAttribute('type') -cne '5' -or $type[0].GetAttribute('value') -cne $kind) {throw "Unexpected kind for $key"}
        $value=$nodes[0].ParentNode.SelectNodes("attribute[@id='Value']")
        if ($value.Count -ne 1 -or !$value[0].HasAttribute('value') -or $value[0].GetAttribute('type') -cne [string]$set[$key]){throw "Wrong type or count for $key"}
        $expected=if($key -eq 'DirectConnectAddress'){''}else{'0'}
        if ($value[0].GetAttribute('value') -cne $expected) { $issues+="profile $($seen.Count) $key" }
    }
}
if ($issues.Count){throw "No host. $($issues -join ', ')"}
'Offline profile check only. Verify actual runtime isolation independently before considering a host.'
