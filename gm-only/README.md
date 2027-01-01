# GM only · campaign development

**Players should stop here.** This directory is publicly readable. Keep personal data, session history and secrets elsewhere.

## Current campaign design

Start with [the three-day GM manuscript](design/README.md) for the current sourcebook edition. It includes a referee guide, scene inventory, alternate routes and a separate timing audit. Use the [three-day offline runner](opening/journey.md) for paired decisions and optional routes. The older rehearsal and native experiments below remain independent reference fixtures. Their history, assets and outcomes do not transfer to the new campaign.

See [Day 1 environment production](environments/README.md) for the twelve offline physical layouts, editable Blender build and placement readback.

## Orvel sourcebook

[Referee guide and setting spoilers](world/README.md) · [Player-safe book](../world/README.md). Run `python -B gm-only/world/check.py` from the repository root to check the split and links. Review new prose and chart labels for spoilers separately.

## Run a private table rehearsal

Read [the book](book.md) and place [the opening board](room-01.png) in front of the GM. Keep [the return](room-01b.png) out of view. Start with the first scene and two fictional tokens. A human operator adjudicates actions and records the result. This rehearsal does not read DOS2, send messages to a client, synthesize speech or call a model. No player needs this tool.

Run the checks from the repository root with Python 3.12, assertions on. The tests use isolated temporary databases. They compare the book's decision names, options and time budgets, exercise the actual CLI across process restarts, verify absent speakers, private observations, replay and invalid inputs, and test 240 combinations of four late consequences. They check both PNGs for unexpected metadata chunks.

```powershell
python -B gm-only/check.py
```

For a **new** rehearsal first verify that `.local/campaign.sqlite` is absent. Preserve any existing run. A status read creates an empty database if needed. These sample commands commit two decisions only to a fresh rehearsal.

```powershell
python -B gm-only/continuity.py
python -B gm-only/continuity.py --record 1 steps both both
python -B gm-only/continuity.py --record 2 soundings split none
python -B gm-only/continuity.py
```

Each record takes the next sequence, the current scene key, the result actually reached, and who witnessed the decisive act (`p1`, `p2`, `both` or `none`). For split discoveries, keep two separate clue cards. A lone witness is never promoted to party knowledge. Between decisions, `--record 3 absent nel both` would remove Nel without advancing the scene. Use the actual sequence. Other cast keys are `iva`, `orr` and `fen`. An absent character stays unavailable on this branch. A duplicate is acknowledged once without new output. Conflicting history, gaps, unknown choices and decisions after the ending are rejected.

The status is **GM eyes only**. It includes hidden facts, both witness lists, the next allowed outcomes, character availability and derived damage, displacement, crew and promise results. Apply the book's consequences for earlier choices. Optional scenes, personal undertakings, temporary separations and genuinely new solutions need private notes. Never force a result to fit the list. For a branch outside these rules, stop writing, preserve the checkpoint and adjudicate from the fiction. This is separate from the synthetic Node rehearsal and the disposable live bridge.

### A private table read

With the [local speech environment](../docs/speech.md) already prepared, run `.local/voice/venv/Scripts/python.exe -B gm-only/reading.py` on Windows. It constructs two synthetic histories in memory. [The reading](reading.py) only uses available speakers, the public undertaking and the equipment visible on return. It never sends the book, personal information or either witness list to a language model. The text is assembled from authored fragments and each clip is synthesized on demand. The temporary casting is Nel on preset A and Fen on preset B. These are performance tests, not final casting.

A local CPU run produced four distinct mono 24 kHz clips totaling 8.28 seconds in 5.33 seconds including worker startup. All four subtitles matched their requests. Repeats were suppressed. This checks file generation, not intelligibility, simultaneous game performance or player delivery. The test removes the verified WAVs without playback. It retains synthetic receipts in the ignored local speech database. No audio or third-party weights belong in public history.

After scenes 5 and 10 the next day is selected automatically. After 15 the record closes. At each boundary let the CLI exit, copy the database and private notes together into a fresh ignored directory, verify the copy and keep the original. Keep any SQLite journal alongside the database if recovery is needed. Never apply this unpaired test ledger to a real save.

## Original room and native staging

The [native build and playtest notes](native.md) cover the separate, walkable GM level, three interactions, two outcomes and the saved game-side scene. Use that workflow for the editor project. The following images and stock-room cards remain reference material.

| ID | Origin and rights | Use and checks |
| --- | --- | --- |
| 01 | Original Veilwright geometry, shaders, lighting and camera in [scene.py](scene.py). No imported meshes, images or fonts. Published as project source and a 1440 × 1080 RGB PNG | GM staging reference for scene 1. Checked framing and both approaches in the render |
| 01b | Same original project with the return collection enabled and an overhead camera. Same export settings | GM reference from scene 6. Added visible changes on both paths and at the center. Never reveal on initial arrival |
| Native cards | Original labels over **local licensed fixture data**. Generated binary resources and all intermediate files stay private | Only the two labels and the captured atmosphere differ between the scenes. Both cards passed full decoded readback. Neither has been deployed |

Use Blender 5.2.1 in a separate background process. The script resets that process to an empty file and writes editable projects under `.local/campaign/`. It regenerates both checked-in PNGs. Preserve any hand edits first. The original scene uses a one-unit floor grid. Start at (0, −10). West and east route centers are at x = −8 and +8. The crossway is at y = 0. The far exit is at (0, 11). The raised blocks and posts need simplified collision. Test two characters passing, sight through the central frame, camera obstruction at the towers and pathfinding round the cart. A tabletop render supplies no walkable mesh in DOS2.

```powershell
blender --background --factory-startup --python-exit-code 1 --python gm-only/scene.py
python -B gm-only/check.py
```

For native card authoring, follow [the private capture instructions](../docs/probe.md#capture-a-local-fixture) first. With Node 24.22.1 on PATH run the following from the root, adjusting the local tool and snapshot directories.

```powershell
python -B gm-only/stage.py .local/tools/Packed/Tools/Divine.exe .local/captures/before .local/captures/after .local/captures/storm
```

The builder calls the existing two-NPC probe before making its own files. In the printed private work folder, `01/GMScenes.lsf` and `01b/GMScenes.lsf` are alternatives for **the same stock test level**. Each is decoded and compared against its full expected structure before promotion. Keep both out of existing campaigns. Do not combine them, swap live caches, or claim the Blender geometry appears in either file.

## Production targets

Budget three sessions of four to six hours. Design a four-hour route through each session that still works when both adventurers skip optional fights. Reserve up to two hours per session for original optional locations and consequences that change later decisions. Time real play before advertising a duration.

| Session | Required experience | Continuity check |
| --- | --- | --- |
| 1 | Establish the rules through action, give each character an independent discovery, let the party make a costly choice | Preserve what each character saw, what the party changed and who knows |
| 2 | Let the first consequence alter a familiar space. Make a peaceful or evasive solution as consequential as combat | Track broken agreements, absences, available routes and unresolved commitments |
| 3 | Bring earlier choices into conflict. Resolve the party's chosen objective and show what became of the alternatives | Audit every ending against witnessed facts, surviving participants and promises |

## Authoring requirements

For each scene, record prerequisites, the situation if ignored, two independent ways to learn essential information, an alternate exit, state changes and who witnesses each change. Give every major participant a goal, a limit and something they misunderstand. Write separate lines for the first meeting, a changed relationship and a return after failure. Let silence be a response when nobody can reasonably know the answer.

Test refusal, theft, violence, premature departure, separation, missed clues and a dead or absent speaker. Advance consequences that follow from established facts. Do not resurrect a required speaker, erase a player victory or secretly put the same encounter behind every door. Offer a changed objective after a loss. Leave unresolved choices open between sessions.

## Production and acceptance

Build one complete segment with the following elements before scaling up. Keep an asset ledger with an internal ID, source project, creator, generation method, rights and distribution terms, export settings, cue conditions, intended audience and test result. Keep original editable sources alongside safe exports. Exclude third-party assets, voice models and game resources from public history.

| Work | First playable standard | Failure or alternate route |
| --- | --- | --- |
| Environments | An original room with recognizable sightlines, a landmark visible from both approaches, tested collision and an altered return visit. Block out in Blender, verify scale, navigation and camera clearance in the DE editor | Both characters can enter, separate, regroup and leave without a forced teleport |
| Characters | Distinct silhouettes, palettes, props, movement and vocabulary for principal NPCs. A portrait, readable at interface size, agrees with each staged model | A missing speaker changes the scene and leaves a credible alternate source of essential facts |
| Voices | Write, direct and subtitle original lines with consistent delivery, pronunciation and emotion. Use original or appropriately licensed synthetic voices. Keep a voice sheet and verify clipping, interruptions and audibility on both clients | Muted and skipped lines remain understandable. Never imitate real people or use player recordings |
| Score | Compose an original recurring theme and contrasting arrangements for exploration, danger and aftermath. Carry the same musical idea across sessions with instrumentation that changes as the world does. Test loops, transitions, dialogue ducking and intentional silence | A skipped fight never triggers a battle cue. A reload resumes the appropriate musical state without double playback |
| Soundscape | Give each location a base ambience, a near-field layer and a few recognizable actions. Check spatial distance, level and repetition with the score and speech together | Subtitles or visible changes communicate every important sound cue |
| Cinematics | Stage entrances, actor movement, lighting changes and camera beats. Check the actual game surface before committing to camera control. Keep sequences short, interruptible and consistent for two viewers | Use in-world blocking and native vignettes when cameras are unavailable. Skipping or joining late must preserve each character's knowledge, restore control and apply consequences once |

For original music, start with the Sound generator when available. Otherwise use an original local composition workflow. Keep production notes and a rights check for every deliverable. Do not borrow recognizable melodies, passages, game audio, textures, character likenesses or unlicensed voice material. Prove one packaged line, one original effect and one original music transition on both clients before producing the full set.

## Gates

The [offline media check](media.md) covers packaging and extraction only.

1. Prove a disposable, reversible host-to-player interaction, a subtitle and one packaged voice cue.
2. Build a 20–30 minute playable slice with a custom room, at least two exits, a conflict that can be avoided and a later visible consequence. Save, quit and restore midway.
3. Expand only after pairs can finish the slice without an editor, external chat or manual GM intervention. Test three independent routes, then time a full three-session run and a rollback.

The GM can rehearse the written encounters now. Native automation, client presentation, combat tuning and timed two-player runs are separate production gates.
