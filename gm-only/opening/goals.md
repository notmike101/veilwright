# Opening controls for the GM seed

**GM only · A01–A04 spoilers.** This is a two-avatar adaptation of [Q1](../design/inventory.json) from [the first morning](../design/day1.md). It uses the GM registration and world-item pattern from [the seed goal](../VW_A01.txt) and the unlocked-container checks from [the live probe](../../story/VeilwrightProbe.txt). The [table rehearsal](flow.md) supports a wider set of choices. Those two forms of state have no automatic synchronization.

## Build and check

Run from the repository root with Python 3.12.

```powershell
python -B gm-only/opening/goals.py
python -B gm-only/opening/test_goals.py
```

The generator writes `.local/opening/goals/VW_Opening.txt` as ASCII with CRLF line endings. For an offline build use this file as the opening goal in the copy of the GM-only module under `Story/RawFiles/Goals/`. Leave the previous rehearsal goal out of this copy. The logical [layout](block.json) is `VW_A_Open`. The actual level in the current editor seed remains `VW_A01`, including in `GameStarted`. Keep that distinction when inspecting a package.

Use eleven distinct, unlocked, world-placed container proxies. Each instance UUID is UUIDv5 in namespace `3b9b2db1-8faf-48b1-b0a8-33a2e359a301` with name `item:` followed by the exact lowercase marker. Use `goals.item_id(marker)` to compare the instance IDs to the generated registry. Give the courier control its own approach beside the wardrobe. The wardrobe and shoe controls must also be separately reachable even though the prop and its support share a plan position.

The two Python tests check the emitted registration, item and character guards, terminal vocabulary and the matching output file when present. They read the generated flag conditions and writes back from text. They exercise 640 combinations across the initial choices, optional splice, lookout order and assignments, model operator, proposer and five endings including both reversals. Simulated uses check an early next action, replay, a competing proposal, the third avatar and all 22 seat-control combinations after completion. These are permutations of a small rule set. They say nothing about engine event order, navigation or active minutes. A static compiler check is separate. The existing [seed test](../../test/story.ps1) selects its own source by default and cannot certify this file unchanged.

## Referee card

All flags in this table have prefix `VW_Open_`. Use a new disposable history with two controlled adventurers. Object flags record which avatar acted. World flags record the shared outcome. No player UUID, external model or private dialogue enters the goal.

| Stage | Controls and commitment | What to check |
| --- | --- | --- |
| A01 | Either avatar uses `apron` to stop the lift or `bank` to take the weight. | One of `Stopped` or `Caught` and the A01 lock. The actor gets `Member` and the chosen contribution. |
| A02 | A different controlled avatar uses `shelf` to signal or `drum` to brake. | One of `Signalled` or `Braked` and the A02 lock. This enrolls the second avatar. |
| A02 settlement | Either member uses `fork` before the first lookout inspection to splice one length and release one to the cleat. Starting the inspection closes this option. | `Spliced` means one sound length at the cleat. Its absence after the first inspection leaves both with the company. |
| A03 inspection | Use `stage` and `catch` in either order, once each, by different members. | Both `Stage` and `Post` are set globally. Neither member has both object flags. |
| A03 test | One member uses `model` to lift the tree. The other uses the same control to send the pebble down. | The first has `Tree`, the second `Pebble`. Only now is A03 set. This models ordered contributions without a simultaneous key hold. |
| A04 refusal | Either member uses `wardrobe` before any joint commitment, including during a pending proposal. | `Q1_Held`, `WithSol`, A04. The bag stays closed. |
| A04 hearing | One member uses `shoe`. The other must use `shoe` to open an examination to the company. | `Q1_Shared`, `Opened`, `WithSol`, A04. Only an examination takes place. No spoken testimony is generated. |
| A04 removal | One member uses `send`. The other must use `send` to hand the bag to a courier. | `Q1_Lost`, `Unavailable`, `WithCourier`, A04. The object is out of reach. |

Only the first proposal is pending. A different proposal cannot confirm it. Either member can still refuse at wardrobe. The proposal remains a historical flag after refusal. Read **A04 plus the single Q1 result** to decide what actually happened. Only `Opened` permits the statement that an examination took place. Never infer listeners, quotes, an invitation to speak again or an introduction elsewhere. At the handoff record `shoe=held`, `shoe=shared` or `shoe=lost` from the matching result. No later quest starts automatically.

For a compact acceptance run let the first avatar use apron, the second drum, then the first fork and catch. The first avatar's attempt at stage should fail. Let the second use stage and model. A second use by the same avatar should fail. Let the first finish the model and propose a hearing. Save at this boundary in a future isolated test. After reloading, the proposer must still be unable to confirm. Let the other confirm and check every final flag. Try a separate fresh history where the pair declines instead.

## Limits that matter at the table

* Registration uses the physical seed and GM start events. Matching requires the placed UUID, a non-GM controlled player and an unlocked world container outside inventory. `CharacterUsedItem` confirms a use event. No rule checks a completed inventory transfer. Keep these proxies empty.
* Enrollment identifies two characters by contribution order. A companion or unintended controlled player could claim a seat before enrollment closes. There is no independent user authentication or automatic pause on disconnect. Stop manually on absence, verify both original avatars and their flags, and resume only with agreement. A second character under one user's control cannot prove a second user.
* Treat every notification as visible to the entire table. Only shared actions and public instructions are authored. Private captioning, personal testimony and voice are absent. No pickup, physical movement, actor animation, clock, fight, harm or audio follows from a flag alone.
* This edition fixes a successful intervention, a free hand, an optional splice, a paired inspection and one custody decision. The broader refusals, alternate settlements, sound trials, earlier witnesses, loss after a public hearing and improvised approaches remain in the manuscript. If the pair wants one of those paths, stop before committing a conflicting control and continue with the referee's record. Verify actual save persistence and duplicate suppression in a disposable game before relying on them.
