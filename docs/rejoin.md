# Check a copied GM save before a rejoin test

The [two-instance bridge trial](bridge.md#live-test-record) delivered a cue before disconnection. Rejoining failed twice. In the private copy, the active campaign and the embedded session agree on the main GM module and one bridge dependency. The outer save lists three modules and omits that dependency's UUID. The campaign itself advanced one revision. These observations do not establish why the client was refused.

**Three-process follow-up.** The new save passed the same checker without `--rehearse`. It listed four outer modules, one embedded dependency and a changed campaign revision. The host and first client declared the GM module and bridge. The second client reverted to the base story module on startup. Enabling the bridge in its Mods menu retained the add-on but left the story module in its profile. The checker reported a client 2 GM mismatch both during play and on archived copies. Both characters nevertheless played and reloaded while connected. The subtitle audience failure ended the test before a disconnected rejoin. Do not infer a reconnect fix from the metadata pass.

**[Silent rejoin trial](bridge.md#silent-rejoin-trial).** The new slot passed the real comparison with four outer modules and one dependency. The revision changed again. The host and A matched on the required GM module, dependency and explicit add-on order before joining, at A's menu after departure and in archived settings. A successfully returned to the same character with B still connected. Repeating on A did not create a new request. B could create one, including after the host loaded the earlier slot. The archived three-profile comparison still flags B's main module. Only A disconnected and rejoined. Do not attribute the earlier failure solely to the omitted dependency or assume B can reconnect. None of the three offers reached confirmed dispatch.

Run [the offline checker](../test/rejoin.py) with Python 3.12 from the project root. The first command uses only synthetic XML in memory. The second reads three already decoded UTF-8 copies. Keep them under `.local/` and use a new directory for each trial.

```powershell
$python = '.local/bridge/venv/Scripts/python.exe'
& $python -B test/rejoin.py
& $python -B test/rejoin.py .local/bridge/trial
& $python -B test/rejoin.py .local/bridge/trial --rehearse
```

The third command models the candidate fix **in memory only**. It requires exactly one dependency, missing only from the outer list. It adds the embedded declaration to an in-memory copy, then runs the same comparison again. The archived trial changes from three to four outer declarations and passes the comparison in simulation.

**Control result.** The earlier Osiris-only trial also has three outer modules and lacks its single embedded dependency. A connected player reloaded that save successfully. No one disconnected and rejoined in that trial. Treat the omission as a diagnostic finding. It cannot by itself explain a failed join or justify editing a native save.

| Path relative to the trial directory | Contents |
| --- | --- |
| `active.lsx` | Campaign declaration used for this trial |
| `compare/meta.lsf.lsx` | Outer save metadata |
| `compare/gmactivecampaignsession/meta.lsf.lsx` | Embedded session from the same save |

Exit **0** means the self-test passed or the declared modules agree. **1** reports differences by position without printing names, paths or identifiers. The archived copy returns 1 for outer dependency #1. **2** means the required input is missing, malformed or unsupported. The tool never writes files or launches the game.

The check compares UUID, folder and version for the main GM module and declared dependencies. It compares the relative order of shared dependency rows, allowing extra outer modules such as shared game data. The copied format has no explicit load order. A separate `ModOrder` section or an empty dependency list is outside this bridge check. The campaign's own revision is informational. Matching declarations cannot verify package bytes, client settings, actual runtime order or successful reconnect.

## Compare the host and adventurer profiles

Make private copies of the active campaign declaration and each test profile's `modsettings.lsx` at the same stage of startup. For this mode only `active.lsx` needs to be in the trial directory. Pass the host first, followed by one or two client copies. Use the same names with a fresh directory after the join and after the save.

```powershell
& $python -B test/rejoin.py .local/next --profiles .local/next/host.lsx .local/next/a.lsx .local/next/b.lsx
```

This mode checks the main GM module and each dependency by UUID, folder and version. The explicit profile order must contain exactly the campaign dependencies in order. Extra base modules are allowed outside that order. The same exit codes apply. A mismatch flags a test configuration for inspection. The game may dynamically load campaign dependencies without writing the same list to disk.

In the archived bridge trial the client profile from the retry declared the required package in order. The host profile lacked it and had an empty explicit order. Adding the one campaign dependency and matching order to the host **in memory** cleared both findings. The synthetic tests include a matching host and two clients, missing declarations, wrong order, duplicate entries and references to absent modules. These checks cannot prove a reconnect.

For the next approved isolated **Play Campaign** trial, enable the same required package on the disposable host and clients through native controls before the first join. Verify the campaign selection, profile checks and PAK hashes independently. If the UI does not retain the selection, record that result. Save to a new slot, compare the declarations and rejoin with the same client. Verify a fresh eligible actor receives a cue before interpreting silence on the previous actor as evidence of deduplication. Keep the original slot untouched and never edit a save to force a join.

## Acceptance test for client-only captions

Use a fresh approved isolation window and the five-file [bridge](bridge.md#client-only-captions). The revised offline candidate SHA-256 is `9a7dcd748d87efff40166fcc9edeeb59648b16b1fa3d510743e486a71bc30afb`. Recheck after any source change. Use the keyboard UI, two disposable adventurers with one character each, silent workers and public-safe markers only. Keep profiles, counter files and the host process alive across a client disconnect. Do not invite anyone or share a mailbox. Check the diagnostic stage after the first action. If dispatch still fails, record the stage and stop before repeating the rejoin test.

1. With both clients present, arm once and use a qualifying object on A. Match the cue, dispatch, UI receipt and the advancing counter pair for A. Observe both windows throughout the cue. Missing evidence on either window is inconclusive. A caption on B is a failure.
2. Save a fresh slot. Have A actually leave to the menu while B stays connected. Confirm departure on the host. Rejoin the same session with A's original profile and verify control of the same character. A connected reload alone does not count.
3. Arm a new worker. Repeat on A and verify the arm stays intact, both counters stay fixed and no caption appears. Use a different qualifying object on B with the worker still waiting. Choose one with the other destructibility value for distinct markers. Only B's counters and UI should advance. If the UI does not distinguish the markers, record that limitation.
4. Reload the saved slot with both connected. Retest A's suppression. B was eligible in that older slot, so its next accepted offer should have a higher sequence even if the game state rolled back. Distinguish a fresh event from replay of an old ticket.
5. Stop on a leak, module mismatch or insufficient rollback time. Keep the evidence local, close all clients before guard expiry and compare both policy stores, profiles, game files and campaign inventory with the baseline. Never interpret silence alone as successful suppression.
