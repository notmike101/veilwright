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
