# First in-session rule · compiled in GM preparation

The [Osiris goal](../story/VeilwrightProbe.txt) and [GM-only metadata](../story/meta.lsx) build into a two-file add-on. DOS2 Definitive Edition accepted it in **Prepare Campaign** and compiled the goal. **No player has received the test message yet.** There is no live feed to Node, client acknowledgment or verified reconnect behavior.

## What should happen

Use a new GM-only test campaign containing a single unlocked world container. The first qualifying use by a controlled adventurer should present `VW-E001 / VW-R001 - Signal received.` to the character who used it. The IDs are fixed for this fixture. They identify the rule and its response, not a unique runtime delivery. Keep this goal out of ordinary campaigns.

| Stage | Expected behavior | Remaining uncertainty |
| --- | --- | --- |
| Initialize | A Game Master mode start outside the editor enables the rule | Confirm the timing and mode argument in a real GM session and on reload |
| Observe `VW-E001` | [CharacterUsedItem](https://docs.larian.com/Osiris/API/CharacterUsedItem) supplies a character and item. Require player status, current control, a non-GM actor and an unlocked world container outside inventory | This detects a use event. It does not certify the container opened or anything changed hands |
| Record | Check [ObjectGetFlag](https://docs.larian.com/Osiris/API/ObjectGetFlag) and set [ObjectSetFlag](https://docs.larian.com/Osiris/API/ObjectSetFlag) on that character before requesting the notification | Check flag persistence in GM saves. A different avatar has separate state |
| Request `VW-R001` | [ShowNotification](https://docs.larian.com/Osiris/API/ShowNotification) receives the **same** character and the diagnostic string | Check actual rendering, localization and recipient. If a string key is required, create an original translated entry in the editor and repeat the test |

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

## Isolate before hosting

[Larian's local example](https://forums.larian.com/ubbthreads.php?Number=665433&ubb=showflat) enables LAN for a second instance. Direct connection also supports an IP or server ID. Neither a loopback destination nor a hidden online listing proves that a host accepts only local clients. No verified local-only listener or password-only GM setup was available for this run. No lobby was opened, no network rules were changed and no players were contacted. Use a genuinely isolated environment before following the live checklist.

## Alternative build through the official editor

1. Enable the official data DLC and install the tool through Steam once approved. Launch its Definitive Edition variant, verify the data path, and back up the new project separately. Keep the installed game and existing player saves intact.
2. Create a new [GM-targeted add-on](https://docs.larian.com/Working_with_projects). Create an active top-level story goal. Use the source file's initialization, knowledge base and exit sections in their corresponding editor sections. Avoid duplicating the raw file wrapper. Generate definitions and build the story in the DE editor. Treat errors or missing symbols as a failed build.
3. [Publish locally](https://docs.larian.com/Publish_project_window). Inspect package contents and load order. Keep generated game data local. Enable the probe only for a fresh disposable campaign. Place one ordinary unlocked container on a traversable floor. Start with no interactable lookalikes.
4. Ensure a clean backup exists for both test profiles and the campaign. Use a dedicated isolated test environment. A client's loopback destination alone does not limit the host's network interfaces. Keep external discovery and direct access disabled. Avoid opening ports or changing machine-wide settings. If a local-only boundary cannot be verified, stop before hosting.

## Live acceptance test

Follow [Larian's local two-instance instructions](https://forums.larian.com/ubbthreads.php?Number=675903&ubb=showflat) with separate test profiles. Record only pseudonymous observations in private notes. Keep the editor, story build, game build and test save generation fixed.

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

Only after this passes should an external bridge carry one event to the local decision service. Use a save-generation ID and per-event sequence, a fixed recipient, a bounded timeout and an explicit client receipt. Keep the existing [offline scene staging](probe.md) out of the live loop.
