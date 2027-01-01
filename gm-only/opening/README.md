# GM only · Opening production book

**Spoilers through all three days.** Use the [continuous paired rehearsal](journey.md) for the full route and optional invitations. The archived native set covers A01–04. Use the [expanded course](visits.md) for all source controls or the [three-day core course](day-three.md) to omit invitations. The [standalone first day](day-one.md) and [continuous two-day course](day-two.md) remain separate alternatives awaiting native import. The offline paired rehearsal continues through [A08](flow.md#continue-through-the-second-cut) and [the end of day two](days.md). Keep this directory and every render off the player display. Start with [the manuscript](../design/day1.md) for the situation and [the rehearsal](flow.md) for a two-seat run. The opening's scene budget in [the book inventory](../design/inventory.json) is 35 + 45 + 40 + 40 = **160 estimated active minutes** on a developed route. Refusals can be much shorter. Neither rendering nor stepping through the ledger measures playtime.

![High Wing, blocking study](views/house.png)

Run the [two-seat table guide](table.md) for the four opening scenes. Its alternative solutions and improvised consequences need a human referee. The [site view](views/site.png) shows the newer exported geometry in Blender, without the cast. The remaining shots belong to the earlier staging study.

Use the [current import, checks and two-player acceptance route](import.md) with the [new card artwork](cards.md). The [earlier editor preview](native.md) predates the replacement collision and controls. Do not install an inspection PAK.

## From the apron to the breakfast table

The north bank runs left to right on the [plan](views/plan.png), with the low Olt to the south. Start the visitors in the open in front of the footlights. Make the solid backdrop the first thing they learn to distrust. The easy walk round it costs them a view of each other. Let them propose signals and test them before describing what an absent witness could know.

Use level `VW_A_Open`, quest `Q1`. [block.json](block.json) gives metre coordinates, facing in radians, costume, duty, camera, sound and carry for each scene. [flow.json](flow.json) maps the actual offers to those markers. The `VW_` empties in Blender are survey pins. Approach the stool from the stage and the drum from the side. Stand in wardrobe to touch the shoe. Never put a character on the shoe marker. The shelf needs an actual climb or stairs and a second exit. Preserve the screen between the high and low routes. This compact study leaves the extended bluff, the drop and the inlet beyond the set. Do not use the painted distance as evidence of a clear view.

| Shot and interruption point | Cast and business | Consequence, sound and performance cue |
| --- | --- | --- |
| A01 · [company](views/cast.png) to [wide](views/house.png). Yield control before anyone raises the scenery. | Soloist on stool, dresser by the seam, prompter at the rail. Offer a stop, a ground show or independent rescue positions. | Soloist **a**, make the last boast sound like a question. Dresser counts through it. Use [canvas](fx/canvas.wav) on a sweep, [ceramic](fx/ceramic.wav) only on actual loss. Record the wrist, breakage and breakfast separately. |
| A02 · [east passage](views/lane.png). Show the loop and the two heights before the wheel turns. | Hand calls from the winding side. West mask guards the fork, east mask wants the coil. Signal, brake, wedge or contest the route. | Hand **b**, one breath per demand. Let the masks interrupt each other, then fall quiet if heard. [Pawl](fx/pawl.wav) on winding only. Yielding stops the fight. Check the ankle and actual lengths again before credit. |
| A03 · [behind the wall](views/reverse.png). Let each visitor pick a station before either test. | Iri turns the model towards the learner. Test load, slot and screens separately. Allow a swap. | Iri **c**, wait for an answer before offering a correction. Use [wood](fx/wood.wav) for the model settling. Show a jam visually. Preserve who saw which test. Nobody learns an operator's history from this. |
| A04 · [the last](views/table.png). Offer the question before showing anything in a visitor's possession. | Sol measures with a finger and puts the last down. Ask for the holder's permission to compare supports. Let a refusal stand. | Sol **d**, lower the volume on the price. [Tin](fx/tin.wav) belongs to physical contact only. Keep the words separate. Use the actual audience, a fresh invitation and current availability for each hearing. Carry the result into [the next cut](flow.md#carry-the-facts-forward). |

These are interruptible shot designs. They do not advance a turn. In the wide reference all four props are set out for inspection. In play hide the shoe until the find, then reveal it only at its actual location. Omit the table close-up if the item never gets there. Never expose the reverse view as a party-wide solution. For silent play show the support tilting, the wheel moving and the model settling. Convey an authorized sound in plain text to its actual listeners. Hold private material entirely when recipient isolation is unavailable.

![One possible consequence, after the third missed intervention](views/fallen.png)

[assemble.py](assemble.py) applies two watching choices, two positions below and three exchanges of waiting through the same rehearsal rules. Only after checking for a broken bank and injured wrist does it replace the screen with fallen planks and cloth, move the performers, tip the stool and drop the shoe. This single synthetic branch demonstrates the cost. Do not play it on a successful catch, a stopped lift or a reload. The [base set](setwork.py), [shore](terrain.py) and [figures](players.py) are editable construction sources. The figures are static costume and silhouette studies. Poses, animation, face work and rigs remain open.

## Reproduce without a running game

Run from the worktree root with Python 3.12 and assertions enabled.

```powershell
python -B gm-only/opening/test_flow.py
python -B gm-only/opening/test_afternoon.py
python -B gm-only/opening/foley.py
python -B gm-only/opening/audit.py
```

The first command exercises five example routes plus validation, contention and restart checks. The next rehearses the second cut, including a split route and retries. The third recreates missing original mono 48 kHz 16-bit effects and refuses to replace different bytes. The fourth checks references, positions, abstract connectivity, sound samples and PNGs. The 13 links indicate spatial intent only. Rehearsal does not perform pathfinding. [Follow the CLI walk-through](flow.md#try-a-turn) to inspect a new trial or resume a closed one.

Use Blender 5.2.1 in background mode. Work only in a disposable output tree. The commands replace generated files under `.local/opening/`. Keep hand edits elsewhere. The `save` flag writes `opening.blend` before the alternate outcome.

```powershell
blender --background --factory-startup --disable-autoexec --offline-mode -t 8 --python-exit-code 1 --python gm-only/opening/assemble.py -- suite save
```

For a quick check use `-- house draft` instead of `-- suite save`. A draft replaces the corresponding scratch render. Rebuild the full suite before collecting. The saved base had 1,994 objects and 601,795 mesh faces before modifiers. Four surface probes and a blocked ray at the blind passed. The two side cameras omit foreground foliage and house geometry from camera rays while retaining shadows. Verify sight lines, walkable widths, occlusion handling and two simultaneous visitors in the engine later.

Compare the [studio masters](props.png) against the [reconstructed exports](views/workshop.png). Follow [export and texture instructions](export.md) for four static DAEs and three maps. To collect new references after both builds, `python -B gm-only/opening/audit.py --collect` preserves pixels, strips textual metadata and refuses to overwrite differing tracked images. Renderer variation is possible. Compare a new render separately before replacing a reference. The ordinary audit requires no Blender installation.

## Silent voice check and delivery gate

With the [offline speech environment](../../docs/speech.md) already prepared for this checkout, run `python -B gm-only/opening/voicecheck.py` in that environment. It sends four newly assembled public observations from two synthetic outcomes to the local worker, tests one retry and removes only its own generated WAVs. The worker keeps local receipts. A subtitle result means that line has no audio. On the production workstation four presets rendered 4.93 seconds in 5.55 seconds including process startup, with one duplicate suppressed. This measures a batch. The proposed casting above still needs listening, pronunciation and delivery tests. No music, playback, microphone or player recording is involved.

For the next native pass, check individual prop scale and shaders, check the [saved stair heights and initial camera](import.md#evidence-and-limits) and measure both routes and the blind. Bind actions to committed turns before connecting any camera or audio. Test distinct audience receipts, a disconnected seat, stale retry and a reload on both outcomes with no repeated cue. Keep shared notifications and host audio disabled for private material. These offline tests establish neither native import nor multiplayer privacy, performance or save compatibility.
