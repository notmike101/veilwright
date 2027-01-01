# GM only · Two-day control course

Use [the second day](../design/day2.md) for the fiction and [the overnight handoff](../design/cuts.md) for alternative arrangements. This course models two participating adventurers, each controlling the same character on both days. Keep the referee's state private. Treat all native notifications as potentially public.

## Generate text sources

Run from the project root on Python 3.12. The first command checks the generator in memory. The second writes into a fresh physical directory below this checkout's private scratch. No native resources are loaded.

```powershell
python -B gm-only/opening/day_two.py
python -B gm-only/opening/day_two.py --write-source
python -B -m unittest discover -s gm-only/opening -p test_day_two.py
python -B gm-only/opening/readiness.py
```

The combined build emits 151 numeric LSX item definitions below `Levels/VW_Days12/Items`, one ASCII CRLF Osiris goal at `Story/RawFiles/Goals/VW_Days12.txt` and a manifest. The manifest lists 152 SHA-256 digests, placement transforms, level, start coordinates, quest IDs, control ownership and successor scenes. Preserve this release's digests for comparison.

| File | SHA-256 |
| --- | --- |
| manifest.json | `37195c2d567c5d0f366a8667a4dc0a94f248c0afd933223b679b229da1ea63eb` |
| VW_Days12.txt | `fa17a15601affd13d53a9cfd42c3deb6113d44d6fc616023104c159f0bfdbff1` |

Use a new disposable module and level. Never co-load these sources with either earlier exercise. The combined course reuses the earlier instance IDs, object flags, global flags, procedure and database. Generate it **before** starting Day 1. There is no migration from an existing single-day save. The [standalone Day 1](day-one.md) output remains byte-identical and ends at A12.

## Physical handoff

The proposed level is 64 m east by 96 m south, with Y up. Keep stations on the same continuous walk surface. Each 16 m square leaves a two-metre boundary strip, giving at least four metres between controls across adjacent cells. Keep those strips free of scenery. Start coordinates stay at the northwest corner. Locations in the manuscript are represented by physical decision stations, not finished settlements or travel distances.

```text
A01 -> A02 -> A03 -> A04
                      |
A08 <- A07 <- A06 <- A05
 |
A09 -> A10 -> A11 -> A12
                      |
B04 <- B03 <- B02 <- B01
 |
B05 -> B06 -> B07 -> B08
                      |
B12 <- B11 <- B10 <- B09
```

Stop after A12. The first returning member uses the handle at (56, 0, 50). A second distinct member must use it before any B01 action. Repeating the first use does nothing. Do not substitute a GM or a replacement character for a missing seat. If someone withdraws, pause and use the referee guidance. This check does not establish that an engine save actually restores object flags.

## Day 2 action checks

| Station | Handles | Intervention and negative case |
| --- | ---: | --- |
| B01 | 9 | Confirm both members. Verify which previous job actually finished. Only the original carrier can use the borrowed pot. |
| B02 | 7 | Divide the rescue between catcher and lifter. Test the three steps out of order before taking an oral account instead. |
| B03 | 8 | Sling and brake need different hands. A contested removal can leave chalk, terms or no record. |
| B04 | 8 | Compare two matching sources. One listener may propose a destination. The other must authorize the same one. Refusal leaves the account thin. |
| B05 | 8 | Choose the east or town approach. A returned signal needs a second observer. Cutting the shade creates a later labor cost. |
| B06 | 8 | Compare the post from opposite positions. Without last night's spare line, warn the cooks. In town, test a separate basket and the retreat. |
| B07 | 8 | Compare both budgets. Separate the repair promise from the gift or guarantee the loan. Support both ends before claiming a working joint. |
| B08 | 7 | Demonstrate the chosen preparation with the other adventurer. Leaving partial work records a bare rig. No live load is released. |
| B09 | 6 | Check personal standing and prior exposure. A paid diversion requires a different hand. Quiet withdrawal can leave an independent passage open. |
| B10 | 8 | Admit only witnessed arrivals. Check the original case or its recovery, the ladder or punt and any extra gate worker. Each party occupies four beds once. |
| B11 | 6 | Verify the hook with another observer, sponsor a hearing, clear the queue or yield the book. |
| B12 | 8 | Signal, count, corroborate and relieve the watch. Count arrivals, never reports, to determine the remaining households. |

Use the named route fixtures in [morning](morning_controls.py), [relay](relay_controls.py) and [refuge](refuge_controls.py). One positive trace follows the first day's intact and crew routes, two uses of dawn, then sealed, split and both. Change only the afternoon to refusal. The earlier lost case now prevents an eastern arrival. Repeat with recovered to restore eligibility. On another pass, leave the western passage alone with and without interference. A volunteer may act independently only when the route is safe.

The six result flags remain in the same goal. Keep earlier actor permissions, equipment and route history. A single outcome cannot reconstruct that history. The final count uses two groups of four and does not represent partial groups. For such a departure, use the [offline rehearsal](journey.md) and referee notes. No automatic synchronization exists.

## Verification boundary

The flat-floor check samples a half-metre lattice, connects all four starts and finds two reachable positions at least 1.5 m apart within 1.5 m of each control. It keeps sample centres at least 1.25 m from every handle centre. These are design assumptions. The check cannot model occupied cells, actual activation distance or collision footprints.

The tests independently parse generated rules and XML. They exercise all 972 combinations of six results with both actor assignments on a route with intact stock, then test specific exceptions separately. Reachability checks examine guarded actions from each retained state, discarding only flags that no later test reads. The synthetic overnight round-trip reconstructs flag sets, not an engine process.

The [archived opening evidence](import.md) covers four earlier scenes only. For a future authorized native run, verify templates and editor layers, all starts, floor collision, AI grid, navigation, map and visibility. Check every placed UUID and display handle against the manifest. Validate and compile the new goal, require all 175 uses, and inspect the extracted package. Test a real save between the two dawn actions and after the last decision. Prove ordinary two-player clearance, refusal and duplicate suppression under the [transport and recovery restrictions](../../docs/operations.md).

This edition lacks the twelve third-day core scenes and sixteen optional visits. The readiness CLI now checks the [three-day course](day-three.md) and still rejects missing optional coverage. No new compiled package, live player test or duration measurement accompanies this source.
