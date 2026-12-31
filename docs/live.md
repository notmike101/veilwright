# First in-session rule · verified in live GM play

The [Osiris goal](../story/VeilwrightProbe.txt) and [GM-only metadata](../story/meta.lsx) build into a two-file add-on. DOS2 Definitive Edition accepted it in **Prepare Campaign** and compiled the goal. The host then delivered the diagnostic notification to a local adventurer during play. There is no live feed to Node, client acknowledgment or verified reconnect behavior.

## What should happen

Use a new GM-only test campaign containing a single unlocked world container. The first qualifying use by a controlled adventurer should present `VW-E001 / VW-R001 - Signal received.` to the character who used it. The IDs are fixed for this fixture. They identify the rule and its response, not a unique runtime delivery. Keep this goal out of ordinary campaigns.

| Stage | Expected behavior | Remaining uncertainty |
| --- | --- | --- |
| Initialize | A Game Master mode start outside the editor enables the rule | Enabled during live play. No separate initialization trace after reload |
| Observe `VW-E001` | [CharacterUsedItem](https://docs.larian.com/Osiris/API/CharacterUsedItem) supplies a character and item. Require player status, current control, a non-GM actor and an unlocked world container outside inventory | This detects a use event. It does not certify the container opened or anything changed hands |
| Record | Check [ObjectGetFlag](https://docs.larian.com/Osiris/API/ObjectGetFlag) and set [ObjectSetFlag](https://docs.larian.com/Osiris/API/ObjectSetFlag) on that character before requesting the notification | The save contains the identifier. No visible repeat after reload. A different avatar has separate state |
| Request `VW-R001` | [ShowNotification](https://docs.larian.com/Osiris/API/ShowNotification) receives the **same** character and the diagnostic string | Literal rendered on the acting client. Localization and exclusion of other adventurers still need tests |

[CharacterIsPlayer](https://docs.larian.com/Osiris/API/CharacterIsPlayer) can include more than the two intended avatars. [CharacterIsControlled](https://docs.larian.com/Osiris/API/CharacterIsControlled) adds a control check. Neither authenticates participants. The current goal accepts any matching container in an enabled GM test session. Narrow it to the editor-authored prop and roster before expanding beyond the one-room test. Never use this test as a reward or quest completion signal.

The marker records an **attempt**. A disconnect between marking and display could lose a notification. The rule has no acknowledgment channel. A successful duplicate check alone would not prove reliable delivery. The general [Osiris guide](https://docs.larian.com/Osiris) warns about GM database resets, while the [DE notes](https://docs.larian.com/Definitive_Edition#GM_Story_Scripting) describe GM story support. Test persistence on the actual build before assigning authority to a database or flag.

## Repeat the static check

Use PowerShell 7.3 or later, a licensed local DE installation and the verified [LSLib 1.20.4 archive](probe.md#capture-a-local-fixture). Point the second argument at the directory containing both Divine.exe and StoryCompiler.exe. From the project root run

```powershell
./test/story.ps1 -DataPath 'C:\path\to\game\DefEd\Data' -ToolsPath '.local\tools\Packed\Tools' -Package
```

The script creates a fresh ignored `.local/story-*` directory. It extracts selected story inputs and metadata from local Shared and GameMaster packages. Keep that entire directory private. The script never writes to game, profile or save directories.

The check uses `--no-packages --check-only --json` with Shared, GameMaster and VeilwrightProbe. It first removes the recipient from a temporary copy. Compiler exit code 3 and a diagnostic naming the one-argument notification prove the compiler actually examined the probe. The script then restores the authored goal and requires exit code zero with no diagnostics. Run this outside hosted CI because private game data must stay local.

With `-Package`, the last output line gives the local PAK path after the script verifies its complete file list and compares both extracted files against the sources with SHA-256. Omitting the switch stops after static validation. The package contains only `meta.lsx` and the raw goal under the add-on folder. No stock scripts, compiled story, character data or saves enter the package.

Divine 1.20.4 reported success for an empty 44-byte package when its input directory was under `.local`. The script stages only the two original files in an ignored `probe-stage-*` directory outside that tree and moves it back afterward. If the checkout itself sits under a hidden directory and the listing check fails, retry from a regular directory. Never deploy an unchecked output.

### Observations on DE 3.6.117.3735

- GameMaster alone lacked Shared definitions. The combination of Shared and GameMaster passed a stock baseline check.
- The probe passed with zero diagnostics. The variant without a recipient failed with W26 and E25 for the unrecognized one-argument form.
- A separate attempt to emit a binary with LSLib failed in `StoryWriter.Write` with a null reference. The unchanged stock combination failed at the same step. Both left incomplete 326-byte files. Never install these. [Larian explains runtime add-on compilation](https://forums.larian.com/ubbthreads.php?Number=622521&ubb=showflat). This probe uses only existing definitions and lets DOS2 perform that step.
- Two early packages were absent from the GM Add-ons list. A version header alone did not resolve this. The working metadata uses the DE field set, resource version 3.6.3.1 and publish version 909321303 corresponding to the installed DE editor. Those changes were tested together. Keep the target restricted to GM.
- The verified package was 1,338 bytes. Both native snapshots contained the same dependency UUID, folder, name and version after creation and again after exit. The generated story contained the authored rule and message. The game logged zero errors and zero warnings and produced a 1,550,877-byte story binary. File sizes are observations for this build, not acceptance criteria.
- The test ended with the package and test campaign archived privately. All 11 backed-up configuration and profile files matched both original copies by hash. All 178 pre-existing campaign files matched the size and modification-time inventory.

## Verify native compilation

1. With the game closed, back up the DE profile, graphics settings, campaigns and current mod inventory. Use a disposable profile or an already backed-up test environment. In the Windows Documents known folder locate `Larian Studios\Divinity Original Sin 2 Definitive Edition`. Never assume Documents lives at the default path.
2. Copy only the verified PAK into that directory's `Mods` folder. Stop on a name or module collision. Record its SHA-256. Start the game and choose **Game Master → Prepare Campaign → Create New Campaign → Add-ons**. Check **Veilwright GM Probe** for this new campaign only. Leave ordinary game mods unchanged. Create the campaign and wait for the map workspace.
3. While preparation is open, copy the newly generated `Temp\Story` directory into a fresh private `.local/capture/Story`. Confirm its timestamps belong to this run. DOS2 cleared those files on exit here. Copy the new campaign's `GMCampaigns\<new folder>\meta.lsf` to `.local/capture/campaign.lsf` and the matching `PlayerProfiles\<test profile>\GMActiveCampaignSession\meta.lsf` to `.local/capture/active.lsf`. Capture both at the same point before modifying the scene. Keep the original files untouched.
4. Run the following command against these detached copies.

```powershell
./test/preparation.ps1 -CapturePath '.local/capture' -ToolsPath '.local/tools/Packed/Tools'
```

The check requires byte-identical metadata snapshots, one matching dependency, the same goal body in the generated story, a clean compiler summary with the probe present and a nonempty output at least as new as the generated source. A changed event ID and a ten-error summary were each rejected on altered copies. The test does not execute the binary or observe an adventurer. An old matching capture can still pass, so check capture time separately.

5. Exit the game normally. Verify the saved dependency again using fresh copies of both metadata files. Archive only the new campaign and its matching test session. Remove only the test package after comparing its hash. Restore temporarily changed profile files from backups with the game closed. If any unrelated file changed, preserve both versions and investigate first.

## Local-only preflight for the opening

**Stop before hosting on the tested setup.** All three disposable profiles had `EnableSteamP2P=1` with online, LAN and direct visibility at zero. A native launch still loaded the Steam client library while Steam was running. This does not show that a relay was used. It leaves an unverified route outside a game-only firewall rule.

[Larian support describes Direct Connection by IP with Steam absent](https://forums.larian.com/ubbthreads.php?Number=666529&ubb=showflat). Its same-machine walkthrough uses LAN. We have no verified GM-only loopback mode. A server ID is outside the test scope.

1. On **copies of synthetic profiles only**, use PowerShell 7.3+ to screen for stored settings that rule out the trial. The three inputs must be distinct config.lsx files. This reads files without launching the game, connecting or changing settings.

   ```powershell
   $files = @($hostCopy, $firstCopy, $secondCopy) | ForEach-Object { Join-Path $_ 'config.lsx' }
   & ./test/direct.ps1 -Configs $files
   ```

   The check requires all three visibility switches, Steam P2P, forced port, voice logging and master volume at zero, with no saved direct address. It rejected the archived profiles, a duplicate key, repeated path, missing seat and LAN-enabled copy. Only altered scratch copies with the P2P flag cleared passed. Whether the game preserves or honors that flag is unknown.
2. Check from the actual Windows desktop session. A sandbox may hide running processes. If a platform client is active, leave it alone and stop. Require the approved isolation guard on both traffic directions, verified active before launch, and the same inventory and rollback budget as preparation. Stop if a platform client starts, a platform transport loads, the game restores unsafe settings or isolation cannot be verified. Do not disable services, rename DLLs or change other application rules.
3. Only in a separately coordinated window with independent containment, check whether GM mode permits direct IP alone with discovery, online listing, LAN and relay off. Use only literal `127.0.0.1` for both local clients. Never select a public server list, invitation or server ID. Stop if forced into discovery, fallback, or a wider connection. A wildcard listener or a local address entered in the UI does not prove which transport carried a session. Require independent evidence for both clients before counting movement or interactions. No host or client connection was attempted in this preparation test.

## Isolate before hosting

**Historical fixture only.** Its LAN procedure is outside the current opening test.

[Larian's local example](https://forums.larian.com/ubbthreads.php?Number=665433&ubb=showflat) enables LAN for a second instance. Direct connection also supports an IP or server ID. A loopback destination or hidden listing alone cannot establish isolation. For the test below, the operator authorized a time-limited inbound block for the exact DE executable. The test verified its effective enforcement before hosting. Keep online visibility offline, direct access and Steam P2P off, and only local LAN discovery enabled. Close both instances before the guard expires. Never disable the firewall, change another application's rules or expose a public lobby. Stop if isolation cannot be verified.

## Live test record

DE 3.6.117.3735, one machine, two processes, separate profiles, no invitations. The operator used the native UI to set up the room and perform the adventurer's input. The game ran the response automatically. No Script Extender, external model, microphone, save manipulation or manual GM action was needed between the input and the visible message.

1. Start **Game Master → Play Campaign** with the preparation fixture and verified package. Join from the other window using the isolated LAN list. Verify exactly one adventurer, mark ready and finish character creation. The fresh generated story matched the validated preparation source by SHA-256. The native compiler logged zero errors and zero warnings.
2. On the GM overview, drag a pin, right-click it, choose **Bind New Level**, apply a stock template, then choose **Load Level**. In **Creatures & Items → Items → Containers → Chests**, select a normal chest and click valid ground near the character. Check the player window for the actual object. A placement preview on the host is insufficient.
3. Open it as the adventurer. The inventory appeared with the literal `VW-E001 / VW-R001 - Signal received.` banner in the same client window. Close and reopen it. The inventory reopened without a second observed banner.
4. Place a second chest and leave it unopened. Use **Save → New Save** on the host. Verify the new slot and use **Load** while the client stays connected. Both chests and the character returned. The adventurer opened the previously untouched chest, which held a different amount of gold. The GM saw its lid open. No second banner was observed.
5. Copy the new slot into private storage, compare hashes and inspect the detached copy. The saved GM dependency matched the original add-on. Both globals files listed `VW_E001` in the Osiris identifier table. This confirms the name was serialized. It cannot independently prove the flag value, UI rendering or call count.
6. Exit the client. After verifying the backup and slot name, remove only that disposable slot via the game's load manager. The game reported cloud synchronization and returned to an empty list and zero used MB. No independent cloud audit was performed. Exit the host. The temporary block was absent from active and persistent policy and the two original inbound rules matched the recorded fields. All 11 settings and profile files matched two backups by hash. The three prior campaign directories contained the same 178 files by inventory, sizes and timestamps. Archive the new test profile, session files, cache and matching PAK privately.

### Detached save check

Run only on a private copy of a trusted test save. Use a fresh destination. Keep the entire extraction local, including the preview image. These commands assume the tool location from the static check.

```powershell
$ErrorActionPreference = 'Stop'
$divine = '.local/tools/Packed/Tools/Divine.exe'
$out = Join-Path $PWD ('.local/readback-' + [guid]::NewGuid().ToString('N'))
$slot = (Get-Item -LiteralPath '.local/slot.lsv').FullName
& $divine -g dos2de -a extract-package -s $slot -d $out
if ($LASTEXITCODE) { throw 'Save extraction failed' }
foreach ($part in 'globals','levelcache/globals','gmactivecampaignsession/meta') {
    & $divine -g dos2de -a convert-resource -s "$out/$part.lsf" -d "$out/$part.lsx"
    if ($LASTEXITCODE) { throw 'Conversion failed' }
    [xml]$xml = Get-Content -LiteralPath "$out/$part.lsx" -Raw
    $query = "//node[@id='IdentifierTable']/attribute[@id='MapKey' and @value='VW_E001']"
    if ($part -like '*/meta') {
        $query = "//node[@id='Dependencies']/children/node/attribute[@id='UUID' and @value='dbba9b42-ede3-466c-815d-8f7b6a611f1d']"
    }
    if ($xml.SelectNodes($query).Count -ne 1) { throw "Unexpected evidence in $part" }
}
```

### Dedicated campaign junction

On Windows keep the working copy in `<checkout>\.local\phase3\live\<campaign-folder>`. Keep a separate immutable copy. With the game closed, use the Windows Documents known folder and the DE directory described above. Only create a **new** `GMCampaigns\<campaign-folder>` junction pointing to that working copy. Preserve the complete campaign folder name including its generated suffix. Verify both physical parents, a missing link path, no nested links and no overlap. Use `New-Item -ItemType Junction -Path $link -Target $working` and confirm `(Get-Item -LiteralPath $link).ResolveLinkTarget($true).FullName` equals the absolute intended destination.

The game listed and launched the campaign through this link. Play wrote separate session data under `PlayerProfiles\<profile>\GMActiveCampaignSession`, `LevelCache` and `PlayerProfiles\<profile>\Savegames\GM`. The working copy remained unchanged. Editor writes through a junction remain unverified. Never link shared roots, profiles, saves, or stock data. Keep the sole package in the normal Mods path only during tests.

To detach, close both processes. Require the same junction type and target again. If the link itself is read-only, clear only that attribute on the link and recheck the target. Call `[IO.Directory]::Delete($link, $false)` without recursion. Confirm the link is absent and the target and its metadata remain. If any check fails, leave the data intact and inspect the discrepancy.

## Alternative build through the official editor

1. Enable the official data DLC and install the tool through Steam once approved. Launch its Definitive Edition variant, verify the data path, and back up the new project separately. Keep the installed game and existing player saves intact.
2. Create a new [GM-targeted add-on](https://docs.larian.com/Working_with_projects). Create an active top-level story goal. Use the source file's initialization, knowledge base and exit sections in their corresponding editor sections. Avoid duplicating the raw file wrapper. Generate definitions and build the story in the DE editor. Treat errors or missing symbols as a failed build.
3. [Publish locally](https://docs.larian.com/Publish_project_window). Inspect package contents and load order. Keep generated game data local. Enable the probe only for a fresh disposable campaign. Place one ordinary unlocked container on a traversable floor. Start with no interactable lookalikes.
4. Ensure a clean backup exists for both test profiles and the campaign. Use a dedicated isolated test environment. A client's loopback destination alone does not limit the host's network interfaces. Keep external discovery and direct access disabled. Avoid opening ports or changing machine-wide settings. If a local-only boundary cannot be verified, stop before hosting.

## Live acceptance test

The run above covered a connected reload with one adventurer. Separate disconnect and rejoin, full process restart, a second adventurer, debugger counts and interrupted delivery remain open. Follow [Larian's local two-instance instructions](https://forums.larian.com/ubbthreads.php?Number=675903&ubb=showflat) with separate test profiles. Record only pseudonymous observations in private notes. Keep the editor, story build, game build and test save generation fixed.

| Action | Required observation |
| --- | --- |
| Join an isolated unmodified room first | One GM and exactly one locally controlled adventurer can connect without outside participants |
| Repeat with the probe add-on | Both instances load the same content. No startup notification |
| Have the adventurer use the test container | Observe the actor and prop in the server-side story debugger. Count one matching event, one targeted call and one visible `VW-E001 / VW-R001` message on the adventurer before saving or quitting |
| Use the container again | A second use can occur. No second notification call or visible message |
| Save to a new slot, disconnect and reconnect the same adventurer | No startup replay. Reusing the same container yields no duplicate. Repeat after a full native save reload |
| Repeat from a fresh state with two adventurers | The uninvolved player sees nothing. Each character can obtain its own first notification once |
| Interrupt delivery | Record any lost or duplicate notification. Never retry an unacknowledged consequence blindly |
| Exit | Close both clients, compare backups, archive the new fixtures and restore temporary profile settings. No real saves or unrelated programs should change |

The [external bridge](bridge.md#live-test-record) separately tested one disposable notification. Before using it for persistent outcomes, verify this matrix and add a save-generation ID, per-event sequence, fixed recipient, bounded timeout and explicit client receipt. Keep [offline scene staging](probe.md) out of the live loop.
