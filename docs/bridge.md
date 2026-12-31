# One external decision for a disposable GM session

**Tested in a rehearsal with simulated DOS2 bindings.** The real server Lua source and a separate Python process exchanged files and selected a subtitle. A private three-file GM package passed readback. Neither test establishes that DOS2 loaded this package, that a player saw its response or that multiplayer persistence works. The earlier [live native test](live.md#live-test-record) exercised a separate Osiris goal.

## What crosses the boundary

[BootstrapServer.lua](../story/BootstrapServer.lua) listens for a controlled adventurer using an unlocked world container outside inventory in Game Master mode outside the editor. The test only supports one host and one adventurer. It doesn't authenticate a roster or prove the item opened. Use a dedicated test campaign with no other mods.

A single armed [worker](../bridge.py) scores two possible continuations of an authored prompt using one property of the container. Python selects a delivery style. The add-on owns the literal notification, addressee, timeout and lifetime. No generated text runs as Lua, reaches the game or changes the world. The worker has no HTTP server, credentials, network client, paid token usage or microphone. It is independent of the [persistent world rehearsal](runtime.md) and [speech process](speech.md).

The project directory is `.local/bridge/mailbox`. The game-side paths are fixed under `Osiris Data/Veilwright` in the DOS2 DE storage folder. Each file holds one exact ASCII record with single spaces and **no newline**. Brackets here denote field descriptions. They aren't on the wire.

| File | Writer | Contents |
| --- | --- | --- |
| `arm.txt` | Worker, then host | A fresh random generation of 32 lowercase hex digits, then `-` when claimed or closed |
| `request.txt` | Host | `VW1 lab [generation] 1 owner VW-E002 [kind]` |
| `reply.txt` | Worker | Exact request plus ` A` or ` B` |
| `dispatch.txt` | Host | Exact request plus attempted cue ` A`, ` B` or fallback ` F` |

`lab` is a fixed disposable campaign label. Each manual arming starts a fresh generation with sequence 1. This is not a save fingerprint. `owner` means the acting character held only in host memory. The last field is 1 for destructible and 0 otherwise. The model sees a fixed English prompt with only a choice of two adjectives. It scores the next tokens for two authored styles. A maps to `VW-R002A`, B to `VW-R002B`. Changing game facts, recipients, paths or commands is outside the model's authority. Even a valid host dispatch is **not a player acknowledgment**.

The worker claims a single directory lock, checks the model hashes before arming, waits up to 180 seconds for one matching request, publishes via same-directory replacement and waits four seconds for the corresponding dispatch. It reads at most 129 bytes per poll. Only exact records are accepted. Truncation, a wrong actor, a previous generation, extra bytes and unknown cues cannot dispatch. Only the documented filenames are used. The generation prevents accidental cross-run matches. It does not authenticate software with local write access. Keep this mailbox private and empty of links, other writers and untrusted mods. The extender loads whole files, so do not expose its directory as an upload endpoint.

The host consumes the arm and sets the acting character's `VW_E002` attempt flag before requesting a cue. A pending request prevents another attempt. The host checks at most every 50 ms on game ticks. After two seconds it uses `VW-F002` on the next eligible tick, even for a late valid reply. Failed request writes also select the fallback. Without a valid arm the add-on stays silent. A session load, disconnect, loss of story access or owner change drops pending work. Before display the host checks control and reserved user again. An interrupted attempt can be lost. Never use this as a reward, payment or progression system. Persistence of this particular flag still needs an actual game save and reconnect test.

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

The script still regression-checks the earlier native Osiris goal and its negative control. The bridge switch builds a **separate** GM-only package with its own ID, derived metadata, `OsiToolsConfig.json` and `Story/RawFiles/Lua/BootstrapServer.lua`. It re-extracts the package, checks the complete file list and compares the three payload hashes. The original notification rule is absent from this package. Nothing is installed. The Osiris compiler does not validate Lua.

The integration targets Norbyte's **DOS2** extender version 60. The [upstream setup](https://github.com/Norbyte/ositools/blob/209744eb6262255ba34640551b79f3b33aa7de3e/Docs/LuaAPIDocs.md), [Osiris listener implementation](https://github.com/Norbyte/ositools/blob/209744eb6262255ba34640551b79f3b33aa7de3e/ScriptExtender/Lua/Libs/ServerOsiris.inl), [tick implementation](https://github.com/Norbyte/ositools/blob/209744eb6262255ba34640551b79f3b33aa7de3e/ScriptExtender/Lua/Shared/LuaBinding.cpp), [file API](https://github.com/Norbyte/ositools/blob/209744eb6262255ba34640551b79f3b33aa7de3e/ScriptExtender/Lua/Libs/IO.inl) and [storage path handling](https://github.com/Norbyte/ositools/blob/209744eb6262255ba34640551b79f3b33aa7de3e/ScriptExtender/ScriptHelpers.cpp) informed this design. A source review does not establish binary compatibility. The [updater](https://github.com/Norbyte/ositools/releases/tag/updater_v5) is a third-party native component loaded by the game. Installation and first launch are separate from the tests here.

## Pending live acceptance and recovery

1. Obtain approval for the exact temporary extender install and an isolated local session. Inventory both game binaries, existing add-ons, relevant settings, saves and firewall rules first. Stop on conflicting files. Keep original campaigns, profiles and the previous native fixture untouched. Confirm isolation before opening a lobby. Use no outside players or relay.
2. Verify the runtime actually loaded version 60. Enable only the new bridge in a fresh GM test campaign. With both instances closed for filesystem changes, link only a new dedicated `Osiris Data/Veilwright` directory to the physical project mailbox. Check both the resolved path and actual game read/write behavior. Never redirect the storage root. Keep the package and all test evidence private.
3. Once a controlled test adventurer is ready, run `& $python bridge.py --mock` and wait for `armed`. Use a qualifying container. Match the request, reply and dispatch to the exact notification visible on that adventurer. Repeat in a clean test fixture using `& $python bridge.py`. Confirm the CPU path independently. No save or restart may intervene between use and display.
4. Repeat use and then save, reload and reconnect. Check for no duplicate. Simulate an unavailable worker after arming and verify the fallback. Check the wrong client never sees a targeted cue before adding a second adventurer. Keep voice delivery out of this test.
5. Stop the worker with Ctrl+C. The worker normally disarms and releases its lock on exit. After a hard crash close the test clients, confirm no worker is running, detach only the verified dedicated link and archive the entire private mailbox. Start with an empty physical mailbox. Do not replay queued files. Close both clients before restoring any temporary rules. Compare the effective rules with the baseline, remove only verified trial additions, and check original files against backups.
