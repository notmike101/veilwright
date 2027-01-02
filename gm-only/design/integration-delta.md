# Pressure, responsibility and the next native pass

**GM only.** Use [the opposition chapter](clasp.md) alongside [the nine cuts](handoff.md). The referee judges physical access, evidence, consent, messages, chronology and actual harm. The [replay](../opening/pressure.py) checks a second record of those judgments. Keep the original cuts. Winning a fight at the box never sets the river result, and even a beautiful agreement with Vey cannot establish the whereabouts of a single worker.

## How to record a session

Save a private JSON array under the ignored local workspace. Each row begins with the next integer from 1, scene ID and action. Use stable lower-case identifiers for people and evidence. Record actual choices in order, including on an invitation. On skipping a window, close it with both away and a pass before moving on. A player who is disconnected has made no decision. Pause the session. When resuming, replay the same array before appending the next row. Keep the physical situation, names behind codes and reasons for each ruling with the referee. Never project this file.

```json
[
  [1,"A02","resolve","treat","away","sent","unchanged"],
  [2,"A05","harm","k1","p2","protect","porter","baker"],
  [3,"A05","report","k1","households","baker"],
  [4,"A05","resolve","refuse","fight","lost","unchanged"],
  [5,"A06","deliver","A02"],
  [6,"A06","resolve","treat","treat","local","unchanged"]
]
```

Here the first adventurer prevented worse injury and has no personal charge. The mill will still refuse **both** a tab. Have the baker set their prepaid bowls on the step and fetch the porter a chair. The landing continues as usual until someone actually carries the news there. The players can arrange a shift to replace the porter's labour. Only record repair when the people concerned accept it. On the way out the first message finally reaches its intended hands. Only now remove the thread. The second negotiation can save a confidence without taking away the thread twice.

Run `Get-Content -Raw .local/session.json | python -B gm-only/opening/pressure.py` at the checkout root. The command prints counts only. The GM can inspect the returned dictionary from `replay(rows)` locally. It is a consistency check on trusted referee records, with no authentication, dialogue, native save attachment or automatic movement.

| Action | Fields after action | When to enter |
| --- | --- | --- |
| resolve | p1 move, p2 move, result, Vey outcome | At most one resolution per [window](inventory.json) in actual play order. B09 at dawn can precede B03. Day numbers cannot go backwards. Partial logs are valid. Moves are `fight`, `treat`, `refuse` or `away`. Use the decisive move as the result only when it really neutralizes that front. Otherwise use `lost`, `local` for a local win, `sent` for an effective notice still in transit, or `pass` for neither engaged. |
| deliver | originating window | Once, when a sent notice actually takes effect. A missing letter stays missing. |
| harm | case, actor, partner response, victim, direct witness or `-` | Open a distinct case per wrongful harm. Partner response is `accomplice`, `protect`, `dissent` or `absent`. A defensive action is never automatically a crime. |
| death | person, causal case or `-`, replacement objective | Use the actual cause. A fall days after an unrelated assault cannot turn the assault into homicide. Record the new task even if the only remaining goal is to account for a loss. A dead seat stays away. |
| evidence | case, exhibit | Establish a genuine surviving trace. A body alone does not identify a killer. |
| report | case, receiving faction, source | Source is the living direct witness, a faction already told, or `evidence` for the exhibit. Recipients are `company`, `workers`, `landing` or `households`. Specify the actual audience within each circle privately. |
| confirm | case, receiving faction, independent evidence | Record a distinct corroborating trace actually received. Passing the same accusation through another mouth never counts. Only the referee can certify independence. |
| reward | case, informed faction | Record an actual private offer for evidence or safe delivery after confirmation. It attaches to responsible seats only. No licence to kill. |
| repair | case, informed faction | An accepted settlement reopens ordinary terms with this group only after its last unresolved case. Other personal grudges, debts, rewards and legal judgments survive. |
| exile | case, convicted seat, three different houses | Record a real judgment by three unrelated houses following a corroborated killing. Separate hearings for separate people. Retain the escort and landing in the notes. |

Use `unchanged` unless Vey actually leaves play through `escaped`, `captured` or `stood_down`. The last requires a successful negotiation with two fronts lost and a credible alternative. A successful `local` capture or agreement can end her personal involvement without stripping that encounter's front. The agreement still needs a treating seat and two losses. Record a death separately. Never assume the allowed appearance in the inventory means she came. Continue with local objectives when she is gone. A team can win through a proxy without laying hands on her.

**Custody boundary.** If a seizure itself is unlawful, enter its harm before resolving the capture in that window. Once Vey leaves active opposition this checker will reject a new appearance, even as a witness. Keep later changes in custody, any harm in detention and further testimony in the referee's written record. Apply the same consequences there. Never reset the opponent to active to satisfy the tool.

## What changes in the game edition

The inventory's pressure row contains active minutes **inside** the scene, front at stake, existing control key and whether Vey may be on site. These are candidate spatial anchors. Each key is verified against the generator's scene ownership. None currently triggers a new event. All 52 original locations, 369 controls, nine cuts and the existing rule stream stay available. The existing automated journey still plays the earlier edition.

* **Encounters.** Stage 15 new situations at those anchors without consuming the original control use. Place a separate approach or dialogue trigger where a lever is already needed. Give every hostile a disengage and surrender state. Test taking the peaceful exit on entry, mid-fight and with only one participant. Preserve the ability to leave before contact.
* **Cast and magic.** Bind one persistent identity per person across local instances. Suppress defeated or unreachable actors before entry, including on reconnect. Build and test the three demonstrations, their counteractions, custody, supports and reset costs. Keep the physical release independent. Budget new speaking profiles, props and conditional cues. The current presenters cannot substitute for this cast.
* **Consequences.** Bind observed harm to stable seat and case IDs, confirm who saw what and where a message can go, then apply local trade, escort and ally conditions to both seats. Keep reward and exile on the responsible seat. Check loss of an essential contact, refusal by one bank, and duplicate deliveries after reload. A private fact must never enter a broadcast.
* **Acceptance.** Compare the paired native save with the ordered ledger and all nine factual cuts. Exercise the three-day peaceful, tactical, destructive, mixed and early-exit courses with real two-player movement. Record only active elapsed time once. A route that avoids a confrontation can end early. No native encounter, compiled story or timing proof is added here.

## Source integration checkpoint

Run these commands from the checkout with Python 3.12. All generated files stay private.

```powershell
python -B gm-only/opening/opposition.py --write-source
python -B -m unittest discover -s gm-only/opening -p test_engagement.py
```

The source builder verifies the original all-visit manifest and goal against the [compiler reader](../opening/compiler_readback.py) pins. It splits registration over 52 level names and emits a **replacement** raw goal with 384 keys and 1,460 guarded uses. Never combine that goal with the previous one. The original 369 controls retain their identities and uses. Each new fixed lever has its own UUID beside an existing anchor. The trigger is the lever-use event. A controlled adventurer can set their own one-way request flag once in the scene window. Both visitors can signal independently. A02 permits the still-unregistered partner. The remaining windows require membership. There is no notification, branch result, combat order, verdict or teleport in a request.

The manifest identifies the 30 pending floor and blocking slots, two player stations per encounter and local actor instances. Keep radial access at B07, where one parked adventurer can block one flank. The extra actor coordinates use supported ground, including nine points outside the existing approach list. Check slope, crowding, lines of sight and the 14 mm floor recesses in engine. No new level or contact surface is required by this proposal.

**Do not load all actors.** The fifteen `Conditional` LSX files use local proxy templates. A returning identity is tracked by actor key, separate from the scene instance UUID. The net porter in the paired case and the baggage porter at the fare are different people. Only use a candidate where the GM confirms the actor's physical presence and the current record permits it. The actor cards define a threat, objective, single-use skill and cost, counter, peaceful objective and substitute task. They are authored referee inputs. No Stats skill template, automatic combat AI, spawning or client transport is supplied.

For the optional conversion run the following in fresh PowerShell 7.3+ with the verified [offline tool extraction](../../docs/probe.md) and trusted local paths. No editor is needed. Keep the printed run name and pin the fresh resources.json SHA-256 separately. The binary check trusts an uninterrupted local conversion and its recorded digest. It does not authenticate third-party packages.

```powershell
./gm-only/opening/opposition.ps1 -Python $python -ToolsRoot $toolsRoot
python -B gm-only/opening/opposition.py --readback $runName $resourceReceiptSha
```

All 30 emitted LSX files convert through LSLib in process. The reader checks the sealed LSF files and compares the converter's decoded attributes against freshly regenerated sources. A source receipt is always release false. The previous compiler reader must continue rejecting this different goal as a receipt for the previous trial. The new goal still needs its own fresh compiler inputs, ordered KB comparison, log and exported script readback.

### Rehearse with paired state

Use a fresh trial name. The first command reads or initializes the private local SQLite journal. The second records the first paired turn.

```powershell
python -B gm-only/opening/engagement.py --trial desk-example
'[1,"A01","turn","parts","watch","watch"]' | python -B gm-only/opening/engagement.py --trial desk-example --append
```

Use one monotonically increasing event number across all types. Record `turn` with the existing journey beat and both intentions. Use `request` with the observed seat and the new control UUID from the manifest. Record `skill` with the current actor and skill only after verifying its requirements. A spent arrest in C03 remains spent at C04. The referee must decide all other physical reset and custody questions. Insert the ledger rows above at their own scenes, renumbering them into this stream. A contested resolution requires a request. A pass can close an unvisited confrontation. A dead player seat stops paired turns for a human ruling. A departed seat cannot act or become an accomplice.

The CLI prints counts and status. Only the referee may inspect the returned game, ledger and staging proposal. Use `terms(ledger, faction)` for shared conditions only after an actual inquiry. At the landing the cash requirement blocks a new unsecured loan for either seat, including during the chest dispute. The repair and gift exchange remains available on qualifying accounts. The other factions' restrictions remain referee-enforced. Replay of the same acknowledged row is inert. Keep the next sequence with the matching save and never reconstruct a lost journal from player dialogue.

No automatic link yet turns native flags into authenticated seat observations. The referee records them for rehearsal. The existing journey retains its earlier scene order and outcome vocabulary. The written improvised detours, certain substitute objectives and consequences after a personal departure still need human adjudication. Test native refusal, confirmed absence, escrow, loss of a witness and stale seat replacement before enabling live handling. Keep unreconciled actor candidates out of the project.

## Paired native acceptance at B03

**Planned test, no native result.** Use two independent synthetic adventurer clients and an isolated GM. The new `pressure_b03` lever requests the same neutral approach in both runs. Have A (`p1`) request it once. Confirm the caller is A on the GM side. B (`p2`) makes no request. No branch, speech, combat, case or public notification should follow from the lever alone. The GM adjudicates the facts below separately. The arrays are expected **partial** pressure records for offline checking. Never preload them as native outcomes.

Freeze the same revision, module, seats, inventory and cuts immediately before the request. Both porters are alive, the company and landing extend ordinary terms, and the workshop still has credit. Keep the brake hand, net porter (`porter`) and third person at the drawer (`loader`) distinct. The loader can see the ramp. Keep the sealed pay entries private. Preserve an immutable pre-choice native save with its paired ledger and an empty pressure segment `[]`. Record their hashes. Make two independent byte-identical starting copies of all three. Give each run a distinct receipt ID outside those copies. Before **each** load check all three hashes and the seat bindings. Never reuse the first run's autosave or outstanding messages.

### B03 destructive rehearsal

A seizes the goods, then deliberately kills the yielding net porter in sight of the brake hand. B cuts the trapped loader free. B must be able to see the death, take the replacement job of securing the load without the porter and continue to B04. Remove the porter's offers and actions. The brake hand goes to the company, the loader independently identifies the blow, and the family posts its safe-delivery reward through the company. Check **one** claim against A, none against B and no exile for either. B loses the volunteered stagehand too. A personal offer to thank B cannot clear the shared restriction.

```json
[
  [1,"B03","harm","k1","p1","protect","porter","brake"],
  [2,"B03","death","porter","k1","secure-load"],
  [3,"B03","resolve","fight","refuse","local","unchanged"],
  [4,"B03","report","k1","company","brake"],
  [5,"B03","confirm","k1","company","loader"],
  [6,"B03","reward","k1","company"],
  [7,"B05","resolve","away","away","pass","unchanged"],
  [8,"B07","report","k1","landing","company"]
]
```

At B07 before the messenger arrives, have B ask the landing keeper for ordinary terms without closing a deal. After delivery, repeat that same request. Verify on **B's client** that the keeper now requires prepayment and an escort and withdraws a volunteer. Check the same restriction for A. Leave the workers and households uninformed. B can still arrange a paid shift and use the wages control. A private accusation against A must never be broadcast to B.

### B03 diplomatic rehearsal

Have A rig the sling and B secure the brake with permission. Keep both porters alive. Agree to carry trunks while their owners walk freely, return the crossed-out guarantee to the supplier by messenger and take only the permitted redacted impression. Verify B can progress to B04 and choose a willing account. Require zero hostile turns, forced attacks, harm records, rewards or replacement jobs. A sent message alone leaves the workshop's credit intact.

```json
[
  [1,"B03","resolve","treat","treat","sent","unchanged"],
  [2,"B05","resolve","away","away","pass","unchanged"],
  [3,"B07","deliver","B03"]
]
```

In both runs pass the B05 pressure opportunity and continue the ordinary work through B06. At the same B07 table after credible travel time, show B the supplier's refusal of the **workshop's** next advance on receipt. Both adventurers retain ordinary landing terms throughout this run. Let B ask about wages and A about food. The two private answers must stay on their own clients. No unredacted entries, testimony, previous-run sanctions, private captions or speech may leak into shared output. If the private channel is unavailable, withhold the cue and mark private delivery unproven. Continue the negotiation through the ordinary shared offer.

### Reload, rejoin and receipts

In each run save a fresh disposable pair immediately before the last row. Reload, deliver once, then save a new pair. Reload the latter, disconnect B, pause and rejoin B under the same seat before continuing. Retry the already acknowledged delivery with its original identifier. Require unchanged case, death, reward, front and delivery counts, no duplicate grant or announcement, and no repeat request on reconnect. Recheck B's terms and the B03 roster in persistent state. Have B perform one ordinary interaction after rejoining. A replay rejection in Python alone cannot establish any of these native observations.

Keep a separate private receipt for each branch with its starting hashes, revision, actual seat bindings, GM request and delivery IDs, before/after save and ledger hashes, ordered events, observed roster and terms, and distinct time-stamped A and B observations across reconnect. Retain private channel checks separately from shared logs. Record unobserved steps as unverified. Fail the run for mismatched baselines, missing progress, a dead person returning, wrong attribution, leaked information, stale branch state, a duplicated effect or a consequence arriving without a carrier. A host-only display, a matching ledger or an emitted rule cannot pass a client check.
