# GM only · Day 1 control course

This is the source for an alternative two-adventurer test level. It adapts the twelve core entries in [the first day](../design/day1.md) as an ordered sequence of physical interactions. Players move to the next group of handles themselves. The completed scene flag enables the next group. No teleport or menu is required by the script. The location changes in the book are represented by stations on one floor. The floor, final environments, cast, editor layers and navigation are still to be built.

## Reproduce the handoff

Run from the repository root on Python 3.12. Only the second command writes files. It uses a new physical directory beneath this worktree's private scratch.

```powershell
python -B gm-only/opening/day_one.py
python -B gm-only/opening/day_one.py --write-source
python -B -m unittest discover -s gm-only/opening -p test_day_one.py
python -B gm-only/opening/readiness.py
```

The emitted directory contains 60 numeric LSX item sources below `Levels/VW_Day01/Items`, one ASCII CRLF goal at `Story/RawFiles/Goals/VW_Day01.txt` and `manifest.json`. Check the file set and each hash before a future conversion. The manifest records metres on east, up and south axes, four proposed starts, scene order and successors, book sites, quest IDs, positions, quaternions, labels, scale, template IDs and deterministic instance IDs. Its hashes cover all 61 inputs. The manifest itself stays out of the module.

**Do not install these files.** The candidate needs a fresh module and an editor-created level named `VW_Day01`. Do not combine it with the older opening add-on. The first eleven item IDs, registration procedure, database and flags intentionally overlap with the old exercise. Use a fresh disposable campaign. Never restore this experiment over a personal save.

## Play the route on a test floor

Build a 64 m square with a walkable surface at Y = 0. Leave the south strip available for camera and approach checks. Place four independent starts at the manifest coordinates. Cells measure 16 m on a side. The route begins at the northwest corner and runs in three rows.

```text
A01 -> A02 -> A03 -> A04
                      |
A08 <- A07 <- A06 <- A05
 |
A09 -> A10 -> A11 -> A12
```

A label names the action. A physical control may have several mutually exclusive uses. A successful action only sets flags. An ineligible use changes nothing. Treat every notification as potentially visible to both adventurers. Never enter private player information or disclose an unobserved permission.

| Scene | Handles | Test to perform |
| --- | ---: | --- |
| A01 | 2 | Establish the first party member. Block the alternative once the load is settled. |
| A02 | 3 | A different adventurer joins. The optional splice remains available until either sight is taken. |
| A03 | 3 | Compare opposite views. A second hand finishes the model. |
| A04 | 3 | Compare closed custody, hearing and dispatch. Require a distinct confirmer on the two proposals. |
| A05 | 6 | Working for change commits the worker. The partner can still inspect the counter. Following the mark bypasses payment. |
| A06 | 6 | Cover and offering require different hands. Without cover a second person can lead the clerk away. A promise belongs to its maker. |
| A07 | 6 | Hold and pad with different actors or accept a lost case. Only invited members can establish contact, one door per person. |
| A08 | 7 | Two contacts and intact or recovered stock admit division. Require another signature. A guarantee or a search takes a different route. |
| A09 | 5 | The second hand tests the current. The observed drop matters later. A plan or withdrawal closes the experiment early. |
| A10 | 6 | Separate the holder from the observer. Taking the cloth leaves a lasting restriction. |
| A11 | 7 | Require the actual witness for the challenge. Only a trusted result opens the escort option. Check both the posting and the ladder. |
| A12 | 6 | A visit alone earns no preparation. The caller must complete the appropriate job. The first completed side takes the watch. |

For a reproducible positive trace, use the first two members on bank and shelf, then stage and catch respectively. Work the model twice with different hands. Keep the bag at wardrobe. Use the `intact` trace in [afternoon controls](afternoon_controls.py) and `crew` in [evening controls](evening_controls.py). Restart with the `recovered` trace. Before recovery, attempt the division and signature. Both must leave the world unchanged. Try the escort after refusal. Test the unanswered call and unfinished job independently. After the third result, neither seat should change any outcome by repeating a control.

## What the checks establish

The tests parse the emitted Osiris rules independently of the authoring rows. They check the template, registration, controlled player and GM restrictions, ownership, inventory and lock conditions. They replay both seat orders and all 27 combinations of three quest results. The reachability test explores both actors' available interactions and retains every flag a future condition can observe. It checks for disabled continuations, ambiguous guards, unreachable actions and repeatable completions. These checks assume ordered events. Simultaneous engine dispatch and the persistence of actor flags across reconnects need runtime tests.

The [archived opening](import.md) remains a separate four-scene check. Its AI grid, terrain, prior package, preparation captures and compiler results do not apply to this layout. Keep the existing 11-control, 14-use import checks intact. This standalone generator covers 12 core scenes. The [combined generator](day-two.md) retains those rules and adds the next twelve. The readiness CLI checks the [three-day course](day-three.md) and still refuses full native coverage. Do not infer an offline ledger or day advance from a notification.

## Next native gate

1. In a detached level copy establish the terrain, layer assignments and real player starts. Convert the item sources only with the verified toolchain. Read back each item by UUID. Check level, template, display handle, position, scale, quaternion, immobility and absence of an inventory. Verify lever activation and unlocked template inheritance.
2. Check the goal against the matching DE definitions. Require a fresh compiler capture containing the registration and all 65 uses. Confirm the package file list and readback in a new workspace. Do not substitute the old raw goal.
3. Rebuild and explicitly save the AI grid, vision, materials, lighting and map. Test all approaches, adjacent seat clearance and camera bounds. Nominal point spacing cannot prove a route through occupied cells.
4. Apply the [rollback and transport rules](../../docs/operations.md). Only in an independently contained, approved session test control ownership, refusal, simultaneous inputs, a restart between proposal and confirmation, and replay after the final decision. Record actual elapsed adventurer time separately.

For later days, keep each scene's station labels and guarded actions together. Bind the prior cut and the acting member, close each transition once, and add independent outcome tests before counting any new mapping. Allocate a new physical layout before extending beyond this floor.
