# One external decision for a disposable GM session

**Never use this diagnostic to deliver private content.** The initial notification could reach both screens. Its replacement stopped before dispatch. The earlier [live native test](live.md#live-test-record) exercised a separate Osiris goal.

## Silent rejoin trial

One GM and two synthetic adventurers ran DE 3.6.117.3735 and extender 60 on one computer. The tested package SHA-256 was `fa70c1677099ba027f2f5c08a29adc7784f7008da160d4fce35c3d9fcd43450a`. The LAN host used Nobody visibility, direct connection off and a temporary DOS2 inbound block. Each row used a fresh silent local worker. All three replies selected cue A for VW-E002.

| Action | Worker startup | Decision | Last verified progress |
| --- | ---: | ---: | --- |
| A opens a chest, then the GM saves a new slot | 1,407 ms | 156 ms | A's host counter reached 1 |
| A leaves to the menu, rejoins and opens the same chest. B then opens it | 1,359 ms | 171 ms | A left the arm and request untouched. B consumed the arm and reached 1 |
| Both reload the earlier slot. A repeats, then B opens the chest again | 1,938 ms | 172 ms | A again left the arm untouched. B was eligible at this save point and reached 2 with a fresh ticket |

The session showed two of three participants during A's absence. A regained the same character while B retained the other one. [Save and profile checks](rejoin.md) passed for the host and A. All decisions measure local cue selection only. Each worker timed out and disarmed. No client sequence file, dispatch or UI receipt appeared. The host reserved sequences before sending, so these counters alone cannot establish that a packet left the host. There was no positive presentation to compare across screens. This verifies request suppression through rejoin and connected reload. It leaves delivery, wrong-recipient rejection, sound and reward replay unverified in the game.

The test slot was copied privately, verified and removed through the game. All processes closed before the 25-minute limit. Both policy stores matched their original snapshots after early rollback. The package, loader, two configuration files, two junctions, session and two debug profiles left game discovery. All 18 original game files and 11 settings matched by hash. All 178 original campaign files matched by count, size and modification time.

## Two adventurers

In a separate trial one GM and two synthetic adventurers ran DE 3.6.117.3735 and extender 60 on the same Windows desktop. The bridge package SHA-256 was `d04de4d38bc102ea4d42704ea409a03aefa47ab65b1c073b5900980f922a0d23`. The host used LAN with Nobody visibility, direct connection off and a time-limited application-only inbound block. Each player controlled a different character.

| Step | Observed result |
| --- | --- |
| First character uses a GM-placed chest | Worker ready in 1.281 s. Decision in 157 ms. The first screen showed VW-E002 / VW-R002A. The second showed the opened chest without a caption in the sampled frame. The worker matched a receipt and Windows playback returned. |
| Host saves to an empty list and loads that slot with both clients connected | Both adventurers retained their separate characters and the chest. A second silent worker started in 1.234 s. |
| First character opens the chest again | Inventory opened. No notification. The fresh 32-byte arm and previous request timestamps were unchanged. |
| Second character opens the same chest | The same waiting worker consumed its arm and selected VW-R002A in 141 ms. The request, reply, dispatch and receipt advanced. **Both** screens showed the subtitle. |

The decision times measure local cue selection only. The second action serves as a positive control for the suppressed repeat. The screens were observed sequentially. Absence in a single frame cannot prove privacy. The opposite direction demonstrated a failure even though the server called `ShowNotification` with an actor. Treat this as party-visible. Use synthetic public text only. Test client-side presentation and independent receipts with distinct per-client markers before permitting secrets. A shared mailbox cannot identify which process wrote a receipt.

The new slot has [matching outer and embedded module declarations](rejoin.md). One profile still differed. The trial stopped on the audience failure before disconnect and rejoin. The new slot was backed up privately, hash checked and removed through the game. All three processes exited before early rollback. Both policy stores matched their snapshots. The two disposable profiles, session, package, loader, configuration and two junctions were removed from discovery. All 18 inventoried game files and 11 settings matched by hash. All 178 existing campaign files matched by count, size and modification time.

## Live test record

Two DOS2 DE 3.6.117.3735 processes ran on one Windows machine under an approved, time-limited inbound block specific to the DE executable. Online visibility was Nobody. Direct connection was explicitly unchecked in the host UI. No invitation or external participant was used. The extender ran in both instances. This leaves the requirements of a separate player machine unresolved.

1. With both games closed, stage only a new three-file bridge package, a disposable campaign copy with its own ID and bridge dependency, and dedicated campaign and mailbox junctions into the private project area. The earlier Osiris probe was absent. Verify the physical targets before use.
2. In the trial the GM placed two ordinary chests. The separate CPU worker started in 1.640 seconds. A local adventurer used the first chest. The on-screen notification showed **VW-E002 / VW-R002A**. No manual GM input, save or restart intervened. The host request had kind 1. The reply extended it with A and the dispatch matched the reply exactly. All three files matched through both sides of the junction.
3. The worker measured **140 ms** for its decision. Request and dispatch file write timestamps differed by **about 200 ms**. This single sample excludes input-to-request and final display delay. It says nothing about full dialogue or speech speed.
4. A fresh native save contained one occurrence of `VW_E002` in decoded globals. After disconnect the game rejected the client twice with a mod-settings mismatch, including a retry after explicitly enabling the package on the disposable client. The host reloaded the slot with the adventurer and both objects present. The request, reply and dispatch retained their hashes and timestamps while another worker was armed. This tests reload without new input. It does **not** verify subsequent use, resumed script execution or reconnect deduplication.
5. The game showed cloud sync for the synthetic slot. Preserve a private verified copy, then remove only that new slot through the native menu. The list returned to empty and the displayed cloud usage to zero. Close both processes before rolling back isolation. In this trial the temporary rule was absent from both stores, the original inbound rules matched, all 18 inventoried game files and 11 profile/settings files matched their original hashes, and 178 original campaign files matched by count, size and modification time. Both temporary links, the package, the updater and its two configuration files were removed. Private archives stay outside Git.

**Reconnect lead.** In the same archived slot, `gmactivecampaignsession/meta.lsf` names the bridge dependency, but the outer `meta.lsf` lists only GameMaster, Shared and Character_Creation_Pack. The load menu's campaign metadata panel showed the bridge unchecked. This discrepancy is reproducible from the private save. Its cause is unconfirmed. For the next approved test, enable the add-on in the native host campaign UI before the first join, compare both lists in a fresh save, then rejoin with the same client. Confirm a fresh eligible action on a separate clean actor works before interpreting silence as deduplication. Never patch a saved mod list to force a join.

**Version record.** The [upstream updater v5](https://github.com/Norbyte/ositools/releases/tag/updater_v5) archive measured 524,046 bytes. No independent published archive checksum was available and the loader was unsigned. These local SHA-256 observations identify the tested bytes, without authenticating a future download. The updater's built-in validation was left enabled. The host loaded the version 60 module from the project cache. Both menus reported v60.

| Artifact | SHA-256 |
| --- | --- |
| Updater archive | `4fc709ff3474e28349d0696f9524fa59c203531364ff14c42b205694e365223f` |
| Temporary DXGI.dll | `a7602ea8a5b3e8a0c7e1d14179b0e32fd7dfc50da440440d0b2bed8e7f1e176b` |
| Loaded OsiExtenderEoCApp.dll 60.0.0.0 | `31d73b543edb155692a02707c6b597b4cb848180431bf88541e92ec8201a3151` |
| Trial package | `2b582e29c640aabca0924696b1b367bba062946d1b43ed036b23e6aef8e9b027` |

The rearmed worker timed out with no new event. It disarmed, then Windows denied removal of its read-only empty lock. After verifying shutdown, the isolated mailbox was archived. The worker now clears that attribute on its own physical lock and refuses reparse points. The Windows rehearsal reproduces a read-only lock and checks removal and disarming. Both subsequent live workers exited successfully.

## What crosses the boundary

[BootstrapServer.lua](../story/BootstrapServer.lua) listens for a controlled adventurer using an unlocked world container outside inventory in Game Master mode outside the editor. The diagnostic supports one outstanding request across both adventurers. It doesn't authenticate a roster or prove the item opened. Use a dedicated test campaign with no other mods.

A single armed [worker](../bridge.py) scores two possible continuations of an authored prompt using one property of the container. Python selects a delivery style. The add-on owns the local caption, addressee, timeout and lifetime. No generated text runs as Lua, reaches the game or changes the world. The worker has no HTTP server, credentials, network client, paid token usage or microphone. It is independent of the [persistent world rehearsal](runtime.md). The optional [speech process](speech.md) is local only.

The project directory is `.local/bridge/mailbox`. The game-side paths are fixed under `Osiris Data/Veilwright` in the DOS2 DE storage folder. Each file holds one exact ASCII record with single spaces and **no newline**. Brackets here denote field descriptions. They aren't on the wire.

| File | Writer | Contents |
| --- | --- | --- |
| `arm.txt` | Worker, then host | A fresh random generation of 32 lowercase hex digits, then `-` when claimed or closed |
| `request.txt` | Host | `VW1 lab [generation] 1 owner VW-E002 [kind]` |
| `reply.txt` | Worker | Exact request plus ` A` or ` B` |
| `dispatch.txt` | Host | Exact request plus attempted cue ` A`, ` B` or fallback ` F` |
| `client.txt` | Host | Exact dispatch after a matching sender and header confirm the client UI call |
| `sent-<uuid>.txt` | Host | Last reserved offer number for one character |
| `seen-<uuid>.txt` | Local client | Last accepted offer number for its own character |

`lab` is a fixed disposable campaign label. Each manual arming starts a fresh generation with sequence 1. This is not a save fingerprint. `owner` means the acting character held only in host memory. The last field is 1 for destructible and 0 otherwise. The model sees a fixed English prompt with only a choice of two adjectives. It scores the next tokens for two authored styles. A maps to `VW-R002A`, B to `VW-R002B`. Changing game facts, recipients, paths or commands is outside the model's authority. Even a valid host dispatch is **not a player acknowledgment**.

The worker claims a single directory lock, checks the model hashes before arming, waits up to 180 seconds for one matching request, publishes via same-directory replacement and waits four seconds for the corresponding dispatch. It reads at most 129 bytes per poll. Only exact records are accepted. Truncation, a wrong actor, a previous generation, extra bytes and unknown cues cannot dispatch. Only the documented filenames are used. The generation prevents accidental cross-run matches. It does not authenticate software with local write access. Keep this mailbox private and empty of links, other writers and untrusted mods. The extender loads whole files, so do not expose its directory as an upload endpoint.

The host consumes the arm and sets the acting character's `VW_E002` attempt flag before requesting a cue. A pending request prevents another attempt. The host checks at most every 50 ms on game ticks. After two seconds it uses `VW-F002` on the next eligible tick, even for a late valid reply. Failed request writes also select the fallback. Without a valid arm the add-on stays silent. A session load, disconnect, loss of story access or owner change drops pending work. Before display the host checks control and reserved user again. An interrupted attempt can be lost. Never use this as a reward, payment or progression system. A connected reload preserved suppression. Disconnected replay is unverified.

## Client-only captions

**Revised after the silent trial.** Both sends now use the same canonical UUID passed to the extender capability check. Only the Osiris calls and entity lookup use the original actor reference. This removes a possible addressing difference. The actual cause of the timeout is unknown.

The client overwrites `Veilwright/stage.txt` with a fixed word. Check the file modification time against the action. `loaded` means the listeners registered. `sender` and `frame` reject the envelope. `state`, `manager`, `split`, `empty`, `lookup` and `character` isolate a local lookup failure. `target` and `owner` reject mismatched identities. `sequence` rejects a replay or storage failure. `ready` means the client called the return transport. `ui` and `shown` distinguish a failed UI call from a reported success. An absent stamp is inconclusive. No message, ticket, identity, error string or dialogue is recorded here. Concurrent clients sharing storage can overwrite it. Never use it for authentication, playback or proof of a particular screen.

1. The host resolves a nonzero character UUID and current user, checks extender support and keeps the original reserved owner in memory. The [server transport](https://github.com/Norbyte/ositools/blob/209744eb6262255ba34640551b79f3b33aa7de3e/ScriptExtender/Lua/Libs/ServerNet.inl) resolves the character to its current user. The host sends `VW_Offer` only there. Its four fields are the lowercase character UUID, current decimal user, per-character sequence and 32-character worker ticket. No caption, chat, free text, voice or filesystem path crosses that channel.
2. The [receiver](../story/BootstrapClient.lua) requires a server-originated message, a running game, one local player and no disconnect. It resolves the local slot through the [player manager](https://github.com/Norbyte/ositools/blob/209744eb6262255ba34640551b79f3b33aa7de3e/ScriptExtender/LuaScripts/BuiltinLibraryClient.lua), compares both identities, persists the new sequence, then echoes the offer as `VW_Ready`. Split screen is unsupported. The [client network handler](https://github.com/Norbyte/ositools/blob/209744eb6262255ba34640551b79f3b33aa7de3e/ScriptExtender/Extender/Client/NetworkManagerClient.cpp) supplies the [reserved server sender](https://github.com/Norbyte/ositools/blob/209744eb6262255ba34640551b79f3b33aa7de3e/ScriptExtender/GameDefinitions/Base/BaseTypes.h). The [host handler](https://github.com/Norbyte/ositools/blob/209744eb6262255ba34640551b79f3b33aa7de3e/ScriptExtender/Extender/Server/NetworkManagerServer.cpp) supplies the sending connection's user. This check trusts the game and installed mods. It does not authenticate a human, encrypt traffic or protect against a hostile local writer.
3. Only the matching connection may acknowledge the current offer. On the next eligible tick the host rechecks ownership and sends `VW_Cue` to that character with the identical header and exactly one letter. A and B select fixed local subtitles. F selects a neutral fallback when the worker fails. Unknown, late or duplicate messages are discarded. Each end allows 1.5 seconds for its handshake. A disconnect, reassignment or load cancels pending host work.
4. The client consumes its pending cue before attempting display, rechecks ownership and invokes the local keyboard UI at `Public/Game/GUI/notification.swf`. The [extender UI accessor](https://github.com/Norbyte/ositools/blob/209744eb6262255ba34640551b79f3b33aa7de3e/ScriptExtender/Lua/Libs/ClientUI.inl) and an [example of the Flash interface](https://github.com/PinewoodPip/EpipEncounters/blob/969ee4d66389e2473521ca2cb4daca6b13363114/Mods/EpipEncounters_7d32cb52-1cfd-4526-9b84-db4867bf9356/Story/RawFiles/Lua/UI/Notification.lua) informed the call. No other mod is required or bundled. A missing UI or rejected call stays silent. There is no fallback to party notifications. `VW_Shown` echoes the header after the UI call returns. A matching receipt establishes only that the client code reported success. Observe both screens separately.
5. [Delivery.lua](../story/Delivery.lua) reserves the next host sequence and rejects stale client sequences. Each counter has a single writer and must read back correctly. Keep both private storage directories with the matching campaign. Gaps after a crash are intentional. Missing counters start at zero. A deleted directory, partial numeric write, older backup or multiple writers can defeat that protection. Do not restore mismatched copies, rotate the directory during a session or treat local files as durable gameplay rewards. The separate character flag protects a committed attempt in the game save.

The revised five-file PAK was extracted and compared with its source. Separate Lua states in [the offline test](../test/mailbox.py) send A and B to different synthetic clients. They deliberately misroute an offer and cue, forge acknowledgments, reload the receiver, replay old traffic and simulate failed storage, missing UI, split screen, owner changes, disconnect and timeout. A fake sound device checks invalid and truncated audio. Two separate CPU-worker runs selected A and B in 109 ms each on this machine. The test uses simulated clocks and bindings. The sender mapping, UI registration, actual screen audience and caption replay still need [live verification](rejoin.md).

## Repeat the rehearsal

Use a physical checkout on a local volume with Python 3.12. The following PowerShell commands create an isolated environment and run the game-free test from the repository root.

```powershell
py -3.12 -m venv .local/bridge/venv
$python = '.local/bridge/venv/Scripts/python.exe'
& $python -m pip install --only-binary=:all: lupa==2.6
& $python test/mailbox.py
```

The test executes the real Lua bootstrap under Lua 5.4 with fake game calls and clocks. A separate copy of the worker CLI runs in an isolated temporary project folder. Tests include simultaneous workers, malformed and stale frames, invalid eligibility, a second actor, timeout, disconnect, session reload, owner changes, an unavailable story and reuse of the same simulated character marker. The mock uses A. No model, game, live mailbox, audio or account is needed.

### Repeat with a real CPU model

Use the original publisher's [SmolLM2-360M-Instruct revision](https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct/tree/a10cc1512eabd3dde888204e902eca88bddb4951). Keep the [publisher's license and limitations](https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct) with any independent redistribution. The public repository contains no weights. These commands assume a fresh model directory. Stop if a file already exists and check the pinned hashes in the worker.

```powershell
$ErrorActionPreference = 'Stop'
& $python -m pip install --only-binary=:all: onnxruntime==1.23.2 tokenizers==0.21.4 numpy==2.2.6
$source = 'https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct/resolve/a10cc1512eabd3dde888204e902eca88bddb4951'
$dir = New-Item -ItemType Directory -Path .local/bridge/model
Invoke-WebRequest "$source/tokenizer.json" -OutFile (Join-Path $dir.FullName 'tokenizer.json')
Invoke-WebRequest "$source/onnx/model_int8.onnx" -OutFile (Join-Path $dir.FullName 'model_int8.onnx')
& $python test/mailbox.py --model
```

The private test uses temporary hard links on the same volume to avoid copying the weights. The CLI checks both files by SHA-256. It uses two CPU threads and an empty key/value cache shaped for this specific revision. No remote model code is loaded. Two inputs must select different expected cues. Separate short, unrestricted greedy continuations must differ and must not be echoed from their prompts. The check prints timing and token counts without logging either generated line. These continuations are discarded.

### Local observations with the game closed

| Measurement | Result |
| --- | --- |
| Mock, simulated event to host call | 61 ms |
| CPU worker startup, including verification | 1.109 s and 1.078 s |
| CPU decisions on the two inputs | 125 ms and 109 ms |
| Simulated event through file exchange to host call | 187 ms each |
| Separate 12 warm decisions | 99.5 ms median, 114 ms maximum, 696.5 MiB peak process working set |
| Two local generation probes | 16 and 24 decoding steps in 703 and 937 ms |

The GPU was not used. These are single-machine observations. Frame stalls, a loaded game, scheduling, disk access and competing speech generation may change them. An initial factual yes/no experiment got an unbreakable case wrong. This model is a test of limited style selection. It has no authority over game rules or campaign facts.

## Build and verify the game side

Use the [licensed local setup](live.md#repeat-the-static-check) and PowerShell 7.3 or later.

```powershell
./test/story.ps1 -DataPath 'C:\path\to\game\DefEd\Data' -ToolsPath '.local\tools\Packed\Tools' -Package -Bridge
```

The script still regression-checks the earlier native Osiris goal and its negative control. The bridge switch builds a **separate** GM-only package with its own ID, derived metadata, `OsiToolsConfig.json` and `Delivery.lua`, `BootstrapServer.lua` and `BootstrapClient.lua` under `Story/RawFiles/Lua/`. It re-extracts the package, checks the complete file list and compares all five payload hashes. The original notification rule is absent from this package. Nothing is installed. The Osiris compiler does not validate Lua.

The integration targets Norbyte's **DOS2** extender version 60. The [upstream setup](https://github.com/Norbyte/ositools/blob/209744eb6262255ba34640551b79f3b33aa7de3e/Docs/LuaAPIDocs.md), [Osiris listener implementation](https://github.com/Norbyte/ositools/blob/209744eb6262255ba34640551b79f3b33aa7de3e/ScriptExtender/Lua/Libs/ServerOsiris.inl), [tick implementation](https://github.com/Norbyte/ositools/blob/209744eb6262255ba34640551b79f3b33aa7de3e/ScriptExtender/Lua/Shared/LuaBinding.cpp), [file API](https://github.com/Norbyte/ositools/blob/209744eb6262255ba34640551b79f3b33aa7de3e/ScriptExtender/Lua/Libs/IO.inl) and [storage path handling](https://github.com/Norbyte/ositools/blob/209744eb6262255ba34640551b79f3b33aa7de3e/ScriptExtender/ScriptHelpers.cpp) informed this design. A source review does not establish binary compatibility. The [updater](https://github.com/Norbyte/ositools/releases/tag/updater_v5) is a third-party native component loaded by the game. Installation and first launch are separate from the tests here.

## Live acceptance procedure and recovery

Before attempting a reconnect, [check the copied save against the campaign](rejoin.md). Stop if the required module declarations disagree.

1. Obtain approval for the exact temporary extender install and an isolated local session. Inventory both game binaries, existing add-ons, relevant settings, saves and firewall rules first. Stop on conflicting files. Keep original campaigns, profiles and the previous native fixture untouched. Confirm isolation before opening a lobby. Use no outside players or relay.
2. Verify the runtime actually loaded version 60. Enable only the new bridge in a fresh GM test campaign. With all instances closed for filesystem changes, link only a new dedicated `Osiris Data/Veilwright` directory to the physical project mailbox. Check both the resolved path and actual game read/write behavior. Never redirect the storage root. Keep the package and all test evidence private.
3. Once a controlled test adventurer is ready, run `& $python bridge.py --mock` and wait for `armed`. Use a qualifying container. Match the request, reply and dispatch to the exact notification visible on that adventurer. Repeat in a clean test fixture using `& $python bridge.py`. Confirm the CPU path independently. No save or restart may intervene between use and display.
4. Repeat use and then save, reload and reconnect. Check for no duplicate. Simulate an unavailable worker after arming and verify the fallback. Use two separate clients and check for unintended recipients. Stop on delivery to the wrong screen. Keep speech off unless testing the explicit local playback option.
5. Stop the worker with Ctrl+C. The worker normally disarms and releases its lock on exit. After a hard crash close the test clients, confirm no worker is running, detach only the verified dedicated link and archive the entire private mailbox. Start each independent test world with an empty physical mailbox. Preserve both counter sets across reloads and reconnects in the same test. Do not replay queued files. Close all clients before restoring any temporary rules. Compare the effective rules with the baseline, remove only verified trial additions, and check original files against backups.
