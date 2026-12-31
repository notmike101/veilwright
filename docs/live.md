# First in-session rule · static validation only

The [Osiris goal](../story/VeilwrightProbe.txt) is a test of the native game event path. It has passed a static check with Definitive Edition story definitions. It has **never been observed on a player client**. There is no built add-on, live feed to Node, client acknowledgment or verified reconnect behavior yet.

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
./test/story.ps1 -DataPath 'C:\path\to\game\DefEd\Data' -ToolsPath '.local\tools\Packed\Tools'
```

The script operates in a new ignored `.local/story-*` directory each time. It reads only the selected local packages and extracts the story inputs and module metadata needed by the compiler. The temporary marker for the loose probe module exists solely for discovery. Do not install it. The original game, profiles and saves are never written. Keep that entire work directory private.

The check uses `--no-packages --check-only --json` with Shared, GameMaster and VeilwrightProbe. It first removes the recipient from a temporary copy. Compiler exit code 3 and a diagnostic naming the one-argument notification prove the compiler actually examined the probe. The script then restores the authored goal and requires exit code zero with no diagnostics. Run this outside hosted CI because private game data must stay local.

### Observations on DE 3.6.117.3735

- GameMaster alone lacked Shared definitions. The combination of Shared and GameMaster passed a stock baseline check.
- The probe passed with zero diagnostics. The variant without a recipient failed with W26 and E25 for the unrecognized one-argument form.
- A separate attempt to emit a binary with this LSLib release failed in `StoryWriter.Write` with a null reference. The unchanged stock combination failed at the same step. Both left incomplete 326-byte files. They must never be installed. The check script only validates inputs.
- The Steam library offered **The Divinity Engine 2** and listed the free **Divinity Engine 2 Data** DLC as uninstalled. The [official setup](https://docs.larian.com/Setup:_Editor_Steam) and [disk estimates](integration.md#build-a-disposable-room) cover the creator tools.
- A local-only network boundary could not be established for the initial test. No lobby was opened. No external players were contacted.

## Build through the official editor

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
