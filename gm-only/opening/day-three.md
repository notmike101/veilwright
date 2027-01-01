# GM only · Three-day core source

Use this course **instead of** either [shorter build](day-two.md). All editions reuse UUIDs, registration, flag names and the same original opening decisions. Start a fresh isolated level. Do not load two editions together or migrate an existing save by changing its level name.

## Reproduce offline

From the checkout root with Python 3.12 run

```powershell
python -B gm-only/opening/day_three.py
python -B gm-only/opening/day_three.py --write-source
python -B -m unittest discover -s gm-only/opening -p test_day_three.py
python -B gm-only/opening/readiness.py --core-only
```

The second command writes a new private directory under .local. Verify its manifest before any later import. The generator writes numeric LSX for 234 fixed controls, a single ASCII CRLF goal with 303 guarded uses, and a manifest covering all 235 inputs. No layer, terrain, compiled story or installable package is emitted.

| File | SHA-256 |
|---|---|
| manifest.json | `8925e0741096126d6fffb2bd3dfb6d6ccc9530f994d7ea3a8120341cfc3a69eb` |
| Story/RawFiles/Goals/VW_Days123.txt | `85bfbeda5caaf72c78b5b137287a81cce5ede33c64dc263471843da145d7a898` |

## Running the controls

The 64 by 144 metre flat course keeps the first 151 placements. At the west end of row six, cross south from B12 into C01. One registered member sets a cup. The other must confirm before either can act. Continue east through C04, west through C08 and east through C12. The course selects one ordered route through each four-scene group. The [book](../design/day3.md) allows free ordering and simultaneous work. Use the [paired rehearsal](journey.md) for split parties, individual positions, partial groups and off-course plans. The controls represent decisions at a common landing, including instructions to remote crews. They do not move people across a simulated river.

| Scene | Operating rule |
|---|---|
| C01 | A cart already moved stays clear. Helping and paying need separate hands. |
| C02 | A verified prior relay permits the repeat and response. Sending help east instead enables two independent supports and a load test. |
| C03 | The stair and racks oppose each other. Only the runner can wedge the box. Retain existing wage commitments. |
| C04 | Read back a split before committing. Keep a missed link distinct. After prevention dispatch flood relief. Passing leaves a prepared shoe crew able to act if unopposed. |
| C05 | Keep the B12 floor snapshot intact. A tested fixed guide frees a second member to clear the east side. Otherwise throw and catch separately. Only an actual release earns delivery. |
| C06 | The scout can unloop. Two people can haul. Abandoning the stair adds a clearance step before searching. |
| C07 | Use the shutter or test another member's repair. Two distinct keepers can cover the bed. |
| C08 | A separate reply and partner lift is needed at each occupied door. A closed search with one unresolved door still records missing. Care after rescue counts as scattered. |
| C09 | Returning the coat acknowledges continuing care or search. A bargain for names closes the invitation. |
| C10 | Compare the two claims before countersigning. Three delivered sections earn nine. Cook first leaves six. Prior repair replaces two maker claims and the voluntary gift removes one wage. Keep balances separate from a promise or hearing. |
| C11 | Alternate caller and operator. Check the handover before teaching the drill. Prior evidence limits the account. |
| C12 | The author keeps or retracts the first version. The other member may pass or offer an invited sentence or tested drill. Two different members can add a wordless telling. Carrying out the bowl alone adds none. |

The three cut flags are exclusive per cut. Shared notifications contain no private testimony. The flags model selected branches and do not sync the full referee ledger. Optional visits remain outside this build. Use --core-only with --require-full to verify that omission. The [expanded course](visits.md) is the new default readiness target.

## Evidence boundary

The test parser reads emitted conditions and writes. It searches both actor orders, checks for dead ends, ambiguous uses and post-cut replay, and carries forward every fact a future rule can read. Histories that differ only in flags the current scene never reads share a local search. Reattach dormant facts on exit because these rules only set flags. Revisit this optimization before introducing clears.

The flat-floor test samples half-metre intervals with 1.25 m clearance from control centres, requiring four connected starts and two positions at least 1.5 m apart within 1.5 m of every control. Engine footprint, slope, occupied cells and actual interaction radius remain unknown.

Before claiming native readiness, separately authorize import, bind the layer and template, build collision and AI grid, and verify every registration and rule against fresh compiler output. Test ordinary two-client clearance and save between the two confirmations, during a recovery and after the final cut. Check actor identity and no repeated outcomes on reload. Follow the [recovery and isolation limits](../../docs/operations.md). The [archived evidence](import.md) covers only the old opening.
