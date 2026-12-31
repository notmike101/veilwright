# The opening at the table

**GM only · spoilers through A04.** Use this beside [the first morning](../design/day1.md), [the two-seat procedure](../design/table.md) and [the adaptation notes](../design/handoff.md). The rehearsal answers a narrow question. If two people choose differently, what actually survives the cut? It runs locally with the Python 3.12 standard library, with no clients, speech, model or editor. It has no clock.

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
