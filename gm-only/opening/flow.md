# The opening at the table

**GM only · spoilers through A08.** Use this beside [the first morning](../design/day1.md), [the two-seat procedure](../design/table.md) and [the adaptation notes](../design/handoff.md). The rehearsal answers a narrow question. If two people choose differently, what actually survives the cut? It runs locally with the Python 3.12 standard library, with no clients, speech, model or editor. It has no clock.

## Try a turn

From the repository root run the regression cases. Use a fresh short lowercase trial name for a new history.

```powershell
python -B gm-only/opening/test_flow.py
python -B gm-only/opening/rehearse.py --trial dress --gm
python -B gm-only/opening/rehearse.py --trial dress --record 1 parts bridge thunder
python -B gm-only/opening/rehearse.py --trial dress --record 2 lift west east --gm
python -B gm-only/opening/rehearse.py --trial dress --record 3 drop lower brace
python -B gm-only/opening/rehearse.py --trial dress --gm
```

A turn is `--record SEQ BEAT P1 P2`. In the private view use the next integer after `seq`, the current `beat` and one exact action from each seat's `actions`. Read the danger before they commit. Alternate which person you ask first. Decide both intentions before recording. If there is a dispute over the same thing, settle it at the table first. Exclusive claims, incompatible uses of the treadle and rival rope settlements are rejected together. An offered action can still conflict with what the other player does.

Stop on either player's request or absence. Never substitute a pass for a lost connection. The CLI takes both choices in one transaction and has no half-turn timer. On return open the same trial, check the last completed turn together and ask again for both uncommitted choices. A prior exact retry returns `duplicate` with the **current** sequence. A different retry or a gap fails. Never send effects on either a load or a retry.

The referee's private view includes witnesses, hidden observations and unreleased words. Keep the terminal, its command history and `.local/flow/trial-*.sqlite` private. Ordinary output contains only `seq`, `status` and `complete`. Nothing here authorizes a shared caption. Discuss only what the speakers allow. Each seat is a fixed fictional column under one trusted human operator. The ledger has no client authentication. Use only locally created trials. Replaying the ordered choices derives the facts again, with a check against the same script and menu edition. Keep the matching source with a closed trial before revisions. Never replace an earlier good save to make the sequence fit.

## Resolve the four scenes

[The menu](flow.json) binds each action to a [stage marker](block.json). A null marker means stay. A prop can be the target of an interaction. Both people stand in wardrobe when handling the shoe. Outside the two hazards the referee allows ordinary walking between tasks. These marks describe intended positions for rehearsal. The engine still needs to prove traversability and occlusion.

| Scene | Decision at the table | Carry into the next scene |
| --- | --- | --- |
| A01 | Stop before the lift to try the shadow show. Otherwise catch the load at the rail or bank, save the singer alone, or spend a turn crossing to the centre for a better reach. Inaction costs the wrist, bank and takings on the third exchange. | Keep the wrist and cloth conditions separate. The seat making thunder can leave a signature if dye is recovered. Both hear the stray words at the find. One visitor can carry the shoe, a courier can take it beyond reach, or Sol keeps it. |
| A02 | Choose the shelf or the drum. Advance before the fork is barred, disarm the west mask to reopen it, or stop the attack by signalling or braking. A smashed treadle needs a wedge if the ankle is still caught. The turning drum remains dangerous after the masks yield. | On early peace guide the leak into a pan, block it or leave a streak. Allocate the two sound lengths once. Splice sends one to the cleat. Witnessed credit sends both. Declining the scramble or missing the third exchange leaves one with the masks, one over the bluff and only the stamped guide as a lead. Keep the damaged short piece separate. |
| A03 | Give each position its own view. Try a load on the model, revising once after a jam. Try the slot open and covered. A player can reverse roles with their partner. | A working model demonstrates the mechanism. It cannot establish who worked it six years ago. Preserve actual observers and receivers, plus whether an inspection was offered. A lesson can be lost to pressure. |
| A04 | Sol can answer a question even if the shoe never arrives. The last gives size alone. With the shoe present compare one unsupported tap against one on wood. The pair alone hear these tests. Two invitations authorize a fresh demonstration to the company. | Keep exact words and listeners per event, the holder, availability and any witnessed seizure. Loss outranks an earlier hearing. A surviving private object stays held even after the accidental sound. A new public trial shares only its own utterance. |

A pass in a conversation is silence in the room. A refusal to chase leaves that visitor outside the timed scramble. At the wardrobe Sol keeps an unclaimed shoe. Snatching from him creates a witness and a demand. If a visitor already holds it, only that visitor can return, remove or destroy it. For a genuine disagreement use the [table procedure](../design/table.md) before choosing. If a choice falls outside this small vocabulary, stop at the last agreed boundary and run the manuscript by hand.

## Carry the facts forward

The final `depart` commits [Q1](../design/inventory.json) once. Inspect `slots.shoe`, `heard`, `holder`, `available` and `opened` together. `next` is a destination per seat. `yard` opens A05, `inlet` points directly to A07 and `leave` asks for [the unattended calendar](../design/wake.md). If the pair splits, alternate the two views. Never apply an unattended result to work a visitor actually did.

* At A05 carry the singer's wrist and breakfast loss into the errand. At A07 use the real count in `rope.cleat`. Reserve a sound length for a floor only once. A route marker grants no invitation. If no length arrived, the apron or ballast still offers a way forward.
* At A09 and A12 distinguish a test, a dusk offer and a completed assignment. The opening performs no later work. At B02, B04, C09 and C12 check actual listeners, capacity to perform again, custody and fresh consent. Treat the early result as historical even if later circumstances change.
* The rehearsal fixes both seats within earshot at the initial find, both alone for the quiet tests and Sol with the company for an invited hearing. It uses staged outcomes for pressure and damage. It does not settle open-ended combat, new magic, changed attendance, real testimony or later quests. There are no measured minutes, native saves or player-delivery results here.

The regression suite checks five full example paths, placement and inventory references, rejection and a separate-process CLI restart. The examples include clean cooperation, a costly intervention, complete refusal, a missing object and a contested hearing. An automated route gives no evidence of play duration.

## Continue through the second cut

**GM only · A05–08.** Keep the first CLI for the opening. After a completed `depart`, switch to [afternoon.py](afternoon.py) with the **same** trial. It verifies the opening and adds an `afternoon` table bound to the exact ordered opening choices and continuation source. The opening rows stay unchanged and its CLI still reports the first cut. Keep both source versions with the trial. Run one local referee, use only trusted synthetic histories and stop if either seat disconnects.

```powershell
python -B gm-only/opening/test_afternoon.py
python -B gm-only/opening/afternoon.py --trial dress --gm
```

Use `--record SEQ BEAT P1 P2` as before, continuing the sequence. For example, after turn 20 with two yard visitors try `--record 21 change orders beam`, then `--record 22 board plain grind`. Check the offer again after every turn. The CLI prints only status, sequence and completion unless you explicitly select the private GM view. A loaded trial and an exact duplicate emit no new effect.

| Scene | Run at the table | What carries |
| --- | --- | --- |
| A05 | Ask about the lost breakfast and the wrist before offering change. One shared scale. The worker spends the hour while a partner at the board can read a mark or take the clerk's offer. If alone, finish the hour before examining the board. | Track the hour and the borrowed pot separately. Turning the board closes the introduction. An errand or a mark still leads to the steps. The clerk has names, never an address from this alone. |
| A06 | Start with the clerk in the queue. On the second exchange he walks above the sightline. On the third he comes back. Wait for that opening, draw him away with wages or cover the exchange. If no lid is left, go on by public ground. | A visible exchange earns the clerk a description. A direct walk with him following reveals the doors unless diverted. A promise admits just that speaker. People staying above may see the frames without an invitation. |
| A07 | Hold strain while a partner uses an apron, ballast or a delivered length. An invited visitor can call for help. If no other repair is named, the visitor supplies an apron while a resident takes the strain. On the first miss lift the ladder. On the second slide the bed and lose the saw case overboard. | Only a completed line repair spends one length. Check the loss before promising tools. Seek an agreement only at a door that actually spoke to that visitor. Treat the original marker positions as historical. |
| A08 | Offer a witnessed guarantee, an agreed challenge or an authorized sample and a second observer. Otherwise play the search. Each unopposed exchange brings the runner to the shelf, around the turn, then into view. A tipped bundle buys one turn. A screen and disarm together win a yield. | For each household record actual confidence or a refusal. Any unauthorised sighting or public disclosure takes precedence even if someone else agreed. No action here relocates residents. Use the recorded counts until the referee establishes a move. |

**Missing stock.** If the case went overboard, the full division stays unavailable even with both contacts. Show the narrowing gap. Resolve the work of retrieving the case from the shallow gravel at the table. Only after confirming its contents are usable, record a separate `claim recover pass` turn (reverse seats as needed, or use `recover` for both helpers). A withdrawn seat stays `away`. An attempt alone earns nothing. The original loss stays on record. Recovery returns to the claim and does not repair the floor. If the visitors decline or cannot recover it, proceed with another resolution. Use the manuscript for a partial return.

**At the bench.** With two consenting contacts and a willing guarantor, both can choose `divide`. Lay out two coarse, two fine and four general blades. Mark one fine and one general as set. P1 keeps a coarse blade and either the set fine, an unset fine or an unset fine with a borrowed iron. P2 must outfit a pair lacking an iron and a generalist, in that order. Make the players return the other four, including one coarse and one fine. A proposal taking two fines leaves no fine to return. An unset blade without an iron costs a job. Leave the stock intact after a failure, invite a revision or contest the debt and lose today's buyer. Record the completed handover only when the witness and guarantor are real in the fiction.

**Limits.** The paired rehearsal treats the direct visitor as an observer until the shared rescue. Two direct visitors skip A05 and A06. A deliberate withdrawal uses `away`, never a lost connection. Two withdrawals go to [the unattended calendar](../design/wake.md). The stage assumes both groups are still home, the clerk is present and willing contacts can grant the stated permissions. Resolve earlier intervention, new magic, an absent witness, denied consent or an actual move in the [manuscript](../design/day1.md) instead of forcing an option. This ledger stops before A09. Continue the completed trial with [days.py](days.md). It does not run engine movement, native combat, networking, speech or a real-time clock.
