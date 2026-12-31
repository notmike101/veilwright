# GM only · Cold scene framing experiment

The preparation capture from the [corrected story rehearsal](import.md#verified-preparation-and-reload-on-the-corrected-package) has a single scene card. Its start override is off and its position is zero. The global camera distance override is zero too. I found no separate camera aim in these records. The card may govern party placement. **Keep this trial out of the shipping package.**

## Reproduce offline

From the production worktree root with the [verified tools](convert.md), set `$python` to the Python executable. Close the game and editor. Use only the detached synthetic preparation in `.local/native-36/saved36`. A public checkout lacks those nine files.

```powershell
& ./gm-only/opening/focus.ps1 -Phase2 ../phase2 -Python $python
```

The script pins the complete input by path and content digest. It writes a new `.local/focus-<nonce>/candidate` only after comparing the decoded scene index and eight copied files. Keep the entire directory private. The source, both caches, four level placements, rotation and camera distance are untouched. Read `before.lsx` and `after.lsx` beside the candidate. Only `GameMasterScene.IsStartPointOverridden` and `Position` changed, to true and (23.75, 0, 27.75). The point is between and slightly ahead of the first two arrival markers. In the surveyed grid beginning DF447D79, the complete record of cell (48,56) matched ordinary ground at (51,57). Recheck that cell after each rebuild. Matching bytes do not establish walkability.

Three separate runs gave the same decoded index SHA-256 `FC2BDAEB5590A44FEC58A8E7810813E3258228BFC032BEAB901D50864659B9E0`. Serialized LSF hashes varied between processes. Record the specific run digest too. Supplying `-Capture native-34/saved34` rejected the previous disposable campaign. Supplying `-Capture native-36/../saved36` failed argument validation.

## Native acceptance still required

1. Use the original rehearsal package and a separate, isolated preparation for each arm. Both folders share an identity. Never install them together or pair this cache with a rebuilt level. For a changed package create a fresh campaign, inspect its own scene card and validate its new baseline first.
2. Compare an untouched copy with the candidate from separate cold starts, identical disposable settings and no inherited follow. Capture the first stable frame on opening and after explicitly loading the scene, before touching the portrait, minimap or camera. Record visible arrivals, approach, control and any empty terrain. Save and reopen each arm independently and check that the fields survived.
3. If the start override moves or stacks adventurers, changes their headings, shows empty ground, or requires follow, discard it. Verify distinct ordinary positions, controls and passage with two isolated clients under the [separate acceptance gate](import.md#two-avatar-acceptance-on-the-exact-compiled-revision). Until then this establishes only an offline field change.
