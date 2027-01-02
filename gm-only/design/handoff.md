# From manuscript to a two-adventurer rehearsal

**GM design edition 1.** Written for the world at `eef76469a1c8b72c6661c0b4f9f2c709a409953a`. Table Year 410, summer 41–43, on the Olt. This edition is ready for human table rehearsal. No new native map, story rule, recording, client interaction or matched save was built or timed for these chapters.

## What eight hours means here

The goal is three sessions of **480 minutes each of active shared play**. A session may require a longer booking with meals and breaks. One hour with both people making choices is one hour. Travel narration, idle time, reading the GM book, connection work, setup, retries of identical content and menus are outside the budget. Each scene uses one line of time estimates. Choose the route the pair actually plays. Do not add alternate ways of resolving the same obstacle.

| Day | Social | Field | Puzzle | Combat | Rescue | Stealth | Main route | Separate opportunities |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 41 | 165 | 130 | 80 | 60 | 30 | 15 | 480 | 230 |
| 42 | 105 | 115 | 105 | 75 | 50 | 30 | 480 | 230 |
| 43 | 135 | 115 | 105 | 40 | 75 | 10 | 480 | 290 |

**Current opposed route.** The table above indexes the original scene mix. The [fifteen contested passages](clasp.md) redistribute existing time. At each listed place keep the balance for unopposed investigation, physical commitments and settlement. Choose one contested treatment. Never add the combat column above a second time.

| Day | Scene and minutes inside its printed total | Contested | Other active play |
| --- | --- | ---: | ---: |
| 41 | A02 35, A05 30, A06 25, A08 35, A11 35 | 160 | 320 |
| 42 | B03 35, B05 25, B07 35, B09 30, B11 35 | 160 | 320 |
| 43 | C01 25, C03 35, C04 35, C06 35, C10 30 | 160 | 320 |

A conflict-heavy route budgets up to **480 minutes of tactical encounters** across the three days, including choosing positions and securing objectives under attack. At 25 minutes allow five to take bearings, three shared decisions of roughly five each and five to secure the result. At 30 or 35 allow the additional contested intervention or extraction and negotiation of surrender. A full peaceful route spends those same intervals testing the hazard, representing both sides and obtaining or refusing a workable settlement. Offer two proposals, try one under actual load or scrutiny, take a counteroffer and arrange performance. The 320 other minutes on each day retain the ordinary character, investigation and field work. The old eight combat allocations are all inside the fifteen passages. Quick solutions, fewer enemies and early resolutions can save much of this time. Measure them. Use the original shortcut arithmetic below only with the original allocations.

Each of the first two days has three main groups of 160 minutes. The final day devotes 165 to closure and commitment, 165 to impact and accounting, 150 to care, claims and the telling. The **750 minutes in the last column** describe available writing. The two banks can be inaccessible to one another. They are not a single extended route.

### Assumptions to challenge

* A ten-minute field segment assumes the pair can inspect from two positions, exchange observations and try a move with a consequence. A single observation, a fast spell or a happy accident may dispose of it at once. Count only active investigation and traversal with a choice. Five minutes of loading costs zero here.
* A fifteen-minute conversation assumes two independent requests, a counteroffer and an action somebody will stand behind. A greeting and a yes are not fifteen minutes. A player who convinces a foreman with one good point wins the time back.
* A twenty-minute puzzle assumes a first model, a test that exposes a new fact and a revised plan. Hand out available evidence without making the pair guess the right noun. End when they have the answer.
* Twenty to twenty-five minutes in a tactical exchange includes disposition, trying to secure two objectives under pressure, playing several turns and carrying the consequences. Three quick exchanges may take less than ten. A negotiation at the same place can replace that component, never supplement it merely to reach a number.
* Field and rescue require different work. Finding a usable approach is field work. Deciding which person can move and actually getting them out is rescue. A single action doing both is timed once.

### Three shorter routes to rehearse

The [inventory](inventory.json) specifies these examples. No example requires anyone to accept a replacement. Every result is still recorded when a cut is skipped.

1. **Direct and peaceful on 41.** Stop the lift, settle the three confrontations without taking the alternate jobs, and follow the cleat straight to the inlet. Omit A05 and A06, A01's rescue and the confrontation portions of A02, A08 and A11. That removes 150. Use X01 after the morning incident, X02 around noon and X03 before supper. The garden supplies a chance to choose a role, protect a crop and change a family performance. The route is 330 + 150. Nobody owes the family that visit.
2. **Prepared on 42.** All eight already reached willing lodgings with their kit on 41. The pair declines the scenery sale and uses the book fragment and a voluntary account instead. Omit B03, B09 and B10. The crew settles at B07 without the confrontation or extra division exercise. The worker's independent repair grievance in B11 still stands. Visit Y01–03 on the way east from B05. A second shift can take the road while the pair are inland if they arranged it. Keep the return before night or lose the evening tasks. The route is 330 + 150.
3. **Prevention on 43.** The tow has been secured against two real anchors away from the crumbling bank. Both shelters are clear and confirmed. No contest for the drag, timber impact, floating barrier, care deficit or unresolved search remains. Omit C03 and C05–08, spend C04 assigning flood crews and turn back a needless launch. Record `line=wild` with the actual prevention and `loss=none` only after confirmation. The upward rain invites a north-bank pair into Z01–03 after the crest. Take Z04 at a lodging before C12. The route is 270 + 210. If the flood itself caused a new harm, handle that instead. Nobody needs rescuing twice.

**Stress case.** If the first party resolves each remaining component in two-thirds of its estimate, even 330 + 150 becomes 320 minutes of real play. The two other invitations cannot be assumed to make this up. This is why the inventory establishes capacity under stated assumptions and cannot certify a minimum duration. Record short runs honestly. Expand places the pair actually explores before extending any countdown. A party choosing to leave Soot can finish earlier still.

## The state contract

Each inventory scene gives an ID, source file, day, quest if on the main route, representative site and role, concrete objective and estimated component minutes. A site or role is the usual focus, never a required spawn or proof of presence. A quest is a question with a named result, not an enforced chain of four interactions. Its cut is the ordinary time to take a snapshot. `affected` identifies downstream consumers to check. `wake` means the ending chapter. `unattended` describes one specific course without the pair or their interventions. Never fill an unknown state from that field after players have acted.

Record each cut once per history. The code words below index facts. They do not supersede them.

| Cut | Facts to retain in addition to the label | Later test |
| --- | --- | --- |
| A04 | Listener, actual words, custody, physical availability | Loss precludes a later performance by the shoe. Past listeners keep their own observations |
| A08 | Who could locate whom, who consented, who has moved | A later escort does not make a prior public sighting secret |
| A12 | Prepared jobs on each side, owners, earliest completed job | Grant only the corresponding work on 42 |
| B04 | Distinct claims, witnesses and allowed recipients | A custodian may decline a public reading. A public lie remains a lie |
| B08 | Each ready method, willing hands, tools, signals and actual delivery time | Preparation commits no cut, release or demolition |
| B12 | Eight current positions, injuries, gear, departure and last credible report, plus others in danger | Recount after each later move. The category for one to seven always needs an exact number |
| C04 | Effective order and actual mechanical action, including interference | An order alone moves no wood. A failed pickup still consumes its opportunity |
| C08 | People alive, injured, deliberately away, dead or unlocated. Record actual damage separately | A person can come back later. A chosen private departure with confirmation does not trigger a hunt |
| C12 | Number of independent tellings, audience, consent at time of use and what already escaped | One agreed story told by five people is still one. Future withdrawal cannot unsay it |

At every scene also keep [the opposition and harm record](integration-delta.md). The nine cuts cannot stand in for who lost a hand, whose letter arrived, which account is still barred or whether a rival will come back. Use [the consequences at the table](clasp.md#what-the-pair-owe) to make the first resumed action reflect the last real decision.

The state owner is the referee. The engine may eventually own observable facts such as a character position and a flag. Keep model suggestions advisory. No generative model decides who lives, trusts whom, owes a debt or gets paid. Routine play requires no Codex call. If speech or inference is unavailable, read a short authored public line or use a silent, visible prop choice. Never improvise a private line into a shared notification.

### Three end-to-end challenges for the referee

Read across in order from A04 to C12. These are examples to challenge a future adaptation, never menu choices shown to the players.

| Run | Night one | Night two | Last day | What must still be true after a restart |
| --- | --- | --- | --- | --- |
| A clean landing and a disputed past | held, trusted, crew | sealed, shoe, clear | shoe, none, pair | All eight accepted new lodgings, both regular sheds were empty, and the hands caught the sweep. The buyer accepted the timber. The shortage at C10 still exists. The two tellings can disagree without publishing a sealed statement |
| A useful failure | lost, exposed, town | thin, split, half | split, scattered, silent | Three remained on the low ground overnight and reached the high path at first light. One of the three teams failed to free a cross lashing, leaving a solid section. A helper was hurt at the root. Save the injury and crossing inspection. No recovered voice, unpaid reward or automatic public reading |
| The visitors change sides | shared, hidden, none | open, wing, full | wild, none, chorus | A late team actually secured both stable anchors before the bank failed. The whole group reached high ground with help at dawn. No reason remains to dismantle the stage. Three speakers agree to different accounts. The original eight-person night count and the later empty inlet are both true |

Try a contrary action at each boundary. Withdraw a witness, damage a prepared tool, or ask an injured person to cover two jobs. Reject a physically impossible action, then offer an alternative with a genuine cost. If the trade changes who goes home or which account can travel, retain that change beyond the credits.

## Native design handoff

Read the project's [integration record](../../docs/integration.md), [bridge trials](../../docs/bridge.md) and [rejoin limitations](../../docs/rejoin.md) before committing production effort. The old editor fixture, a short solo run, two diagnostic clients, a package listing and an identical level cache answer different questions. None validates this campaign. A prior native notification reached the wrong audience. A later attempted exchange produced no confirmed targeted presentation. Private delivery stays disabled. No plot point depends on it.

| First test later | Minimal staged representation | Referee judgment that must remain possible |
| --- | --- | --- |
| A01, A03, A09 | Two distinct sightlines and a reversible scale model with a readable dry and loaded state | Interrupt the rehearsal, mark who actually saw the change and accept a sound workaround |
| B08 | Three separate work positions and a visible order board with no-order and other options | Verify people, materials, travel and acceptance. A selected method is preparation only |
| C04 | Show who holds the removable bar and the final opportunity at each site. Distinguish proposed action, accepted order and applied effect | Check conflicting ownership, downstream clearance and actual time of dispatch before locking anything in |
| C05 | Stage separate views for intact landing, fender, loose timber and obstruction. Show shed and bluff access before taking a choice | Account for anyone already away, a missed connection, successful prevention, an unexpected invention or a mixed result |
| C08, C12 | Shared safe count and a choice of available public tellings, deferral and silence | Confirm actual people and consent with the referee. Keep private testimony out of the choice labels, logs and packets |

Start later with small connected spaces for the upper and lower banks, inlet, landing and distant positions. Block sight with real geometry. Make safe paths visible from a seated camera. Use the raised upper walk, a change in landing height and the coloured silhouettes of the two shoes to orient the pair without a private overlay. A state change can be a separately built scene with persistent damage. A folding bridge, moving raft, crowd or live terrain simulation needs its own proof before budgeting it. Make every route readable with the sound off and with colour removed.

For a later art pass, let the first performance be painted cloth seen from the front, the second day's discovery the same shapes from behind and the final image the audience's hands. Use quiet footsteps, passing water and one original voice per recurring role with captions. The two calls must be intelligible in the same room and ambiguous only because the trades differ. Keep authored fallback text for fresh local delivery. A music cue must be original and optional. No scene here requires a particular recording or model. Respect refusals before generating audio. Avoid a cinematic that carries on while a player is trying to act.

### Tests before calling it playable

1. With a human referee and two independent players, time each scene from the first actionable observation to the last change. Log anonymous scene ID, selected route, active minutes, minutes paused, distinct decisions per seat, skipped work and the next state. Never record voices. If a player watches through two consequential turns without an opportunity, stop and revise the assignment. Capture both a cooperative run and a run with disagreement, withdrawal or an early solve. Test each day, including the last two hours.
2. In a disposable native fixture later, calibrate movement distance, sight, turn costs, armour, height, statuses, forced movement, summon ownership and surrender at the intended party level. Check a stealth exit, a clean victory and a total defeat. The tabletop hit boxes are rehearsal rules only. No encounter rating or eight-hour endurance result follows from them.
3. Rehearse a dropped owner after an intent and before the irreversible action. The other player attempts the same control. Require an explicit hold, revalidate ownership on rejoin, resolve exactly one effect and compare two independently restored paired saves on either side of the event. If an automatic pause is unavailable, retreat to the last uncontested checkpoint. A stop signal for an external worker alone cannot freeze DOS2.
4. Deny a cue, a voice and a model response in turn. Both players must still be able to identify the actual choice and its effect. A withheld private detail must remain withheld on the other screen. Test with the original owner absent, then with both returned. No live test is authorized by this guide.
5. Publish actual per-day measurements separately from the design budget. Keep route refusals and actively shortened days visible. Until all three substantial days have been built and timed, describe this work as a manuscript.

## Editorial checks

The agency pass identified instant bypasses and an overlapping dusk appointment. The authors added independent work, moved the appointment and preserved short solutions. The continuity pass repaired the old rescue geometry, the signal path, tool availability, duties and occupancy. The adaptation pass identified a stranded upstream player, competing wages without numbers, privacy risks and an early solution that removed a large part of the last day. The second continuity reading caught a duplicated control, confusing a night count with a new morning count, and a distant reaction that would have required stopping time. Those cases are now explicit in the relevant chapters.

Run `python -B gm-only/design/audit.py` from the repository root. The audit checks unique inventory fields and IDs, scene sources, numbered beats, duration labels, quest results, unattended examples, links and the three shortcut calculations. Run `python -B gm-only/check.py` separately for the older rehearsal. Neither command plays the campaign or proves a physical route. No player logs belong in this repository.
