# GM only · From the afternoon to the second night

**Spoilers through B12.** Use [the first day](../design/day1.md), [the second day](../design/day2.md) and [the state contract](../design/handoff.md#the-state-contract) at the table. The manuscript determines what an action costs. The rehearsal records an agreed result for two fictional seats. Keep the screen private. Read the scene to the players in your own words and give each visitor only the observations that reached them.

## Continue the same history

Complete [both earlier ledgers](flow.md) first. This example assumes the trial named `dress` reached A08. Use the existing trial name, never a path. The commands run offline with the Python 3.12 standard library.

```powershell
python -B gm-only/opening/days.py --trial dress --gm
python -B -m unittest discover -s gm-only/opening
```

For a turn, use the current `beat`, one move per seat from `actions` and exactly the next integer. For example, **only** if the last turn was 23 and both visitors continued to A09, try the following.

```powershell
python -B gm-only/opening/days.py --trial dress --record 24 a_model pour drop --gm
python -B gm-only/opening/days.py --trial dress --record 25 a_model pass pass
python -B gm-only/opening/days.py --trial dress --gm
```

The second command puts down the model. It does not undo the observed turn. Every subsequent completed pair appends one row to `days` in the existing private trial. The two older tools still stop at their own cuts. [The regression script](test_days.py) contains full working move sequences. Each stage uses the same `seq` counter. Retry a turn through the CLI that owns it.

* **At night**, stop on `dawn`. Close the terminal. On return, inspect the same trial, compare the last pair and confirm what each responder actually completed. Only then record `dawn ready ready` with the next number. A seat already withdrawn uses `away` throughout. A disconnection is never withdrawal. Wait for a missing participant instead of making a choice for them.
* **If a write is uncertain**, reload and compare the last committed turn. An exact prior retry returns the current sequence with status `duplicate`. A gap, incompatible pair or conflicting retry fails together. Never replay a sound or a notification on a retry. Only `--gm` prints the story, the true counts and private observations. Local seats have no network identity or presentation channel.
* **If the edition changed**, retain the previous source and closed trial together. The continuation checks all earlier choices through the afternoon edition and hashes its own runner and four scene modules. Use one trusted local referee. The check detects accidental drift, without authenticating an untrusted database. Do not repair a mismatch by changing rows.

## Running the four groups

### A09–12 · [Evening](evening.py)

Let the visitors decide whether to run one model or all of them. The corks demonstrate danger without identifying a sleeper. A lone visitor can read the drawing. At the inn, align the three landmarks before showing the room. An account heard in private remains with that seat. The second visitor may challenge a posting from evidence they actually saw. At the ladder show the passenger before taking the interception. On a settlement, two watches have to cover three interests. Ask which one is going unguarded.

A warning needs a real listener and a finished job. `a_send` chooses the listener. At `a_done` record only work already completed. `beds` counts bunks and supplies no bedding. If two sides acted, use `a_first` to record who finished first or took the agreed first watch. Never hand out a spare line because someone merely asked.

### B01–04 · [Morning](morning.py)

A borrowed pot offers an additional way to lift the chain. A flooded tool is unavailable until recovered. Assign the relief party once. A reservation is distinct from an accomplished job. In the paste room let each player describe their own half of the sheet. Give the toy a real trial before reciting the sequence.

For B03 [the yard layout](yard.json) uses metres east, north and up. Start the visitors separately. Apply each exchange's closures **after** the corresponding turn. A ramp block leaves a ladder approach. A seam caught on the next exchange needs an intervention before the roll. The [graph test](test_yard.py) checks both starts, the action anchors and three successive closures. There is no engine grid or physics here.

Record a rubbing only with the owner's assent. `b_listen` assumes the selected speaker is present and willing. A shift record establishes employment alone. For a supported public correction both sources must approve the words. For a sealed correction also close the serving hatch, guard the entrance and obtain a keeper's consent. A leaked statement can have a public audience even when permission was refused. Read the account's words, sources, audience and breach alongside its label.

### B05–08 · [Relay](relay.py)

A return signal needs a backed cloth, the rescued keeper and a witnessed answer. Give a torn nursery shade a consequence at the vineyard. `runner` sends a conditional offer to split. `confirmed` means a willing crew has actually returned word after both journeys. A sketch carries no such authority. The sequence numbers establish order, never elapsed travel time.

Lay out [the nine counters](../design/cuts.md#where-the-money-went). The shortfall starts at three even on full delivery. Use `repair` for the maker's accepted two-share job and `gift` for one forgiven share with actual means of support. A loan or a recovery share can persuade hands to work while leaving the old shortage outstanding. Taking a kit by force gains no workers. Preserve terms for later settlement.

Use each station choice as a **completed bundle** verified with a willing person. If any element is missing, pass on that job. Each pair of station confirmations records who checked them.

| Plan | What the first two confirmations mean | What to verify before granting readiness |
| --- | --- | --- |
| Split | `bows` confirms three willing pairs with slack tools for the two links and all cross lashings. `planks` confirms escape planks and a caller with a view. | Open the sample joint. Agree a cleared downstream course with `margins`. Use an answered three-stand relay on site or an advance band instruction accepted there or confirmed by return messenger. |
| Wing | `shoulders` marks both supports and removable ribs. `lifters` stations the hands. | Support both sides of the sample, test lashings on scrap and assign a person to clear the stepped slip. |
| Shoe | `cradle` verifies the slope and lead. `guide` records a fitted and tested pickup. | Test a **separate** weighted basket with escape cover first. Confirm an agreed lookout signal and a clear escape behind the catch. |

The path east returns to town before the inlet visit. No working joint has been cut and no release has fired. The runner stores one primary preparation and its incomplete work. For several independent preparations, genuine prevention or a visitor staying upstream, keep the additional duties in [the separate turns](../design/cuts.md#one-stays-upstream) and continue by hand.

### B09–12 · [Refuge](refuge.py)

Use the original exposure record even after a later success. The visitor who followed an approach can bring a consenting host. The other may deal with the watcher. A public alarm defeats cover. The loft needs the tubs moved. A torn shade ties up a second hand at the vineyard. Try two trips to prepare the turn. A missing case still limits the eastern party. After the ladder lifts, obtain a punt to move the west group.

`face` records the passenger's preferred facing for a private chair. `arm` records a separate offer the passenger **accepted** to walk in public. Without either usable arrangement the other three may still go. Use an arrival choice only after the host and occupants agree and the actual trip succeeds. This path models one group per four-bed room. If nobody visits and the route is intact and unwatched, check the [independent evening departure](../design/wake.md) before recording new commitments. Never count a missing person as safely housed.

The creditor's grievance survives a friendly settlement elsewhere. Ask the players to explain the mark before showing them both matching teeth. If the book is taken, it still gives no automatic right to another name. At night, show the spare cup. Record the floor count only with access and the host count only on a real arrival. The true remaining number is private even when the two reports disagree. Carry the lookout and relief choices to the next morning.

## Boundary of this build

This is one executable route through the sixteen main scenes after A08, with alternates and refusal paths. Skip, reorder or interrupt scenes at the table whenever the situation calls for it. The CLI models the printed order, limited vocabulary and one working party. Stop before a choice that would misrepresent an injury, custody, consent, a split location or a new route. Continue with the manuscript and keep those facts separately. This older writer stops before C01. Use the [continuous runner](journey.md) to extend that trial or start fresh with optional invitations. No elapsed adventurer playtime, private client delivery, native save or in-game movement is established by these checks.
