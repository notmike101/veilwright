# GM only · Expanded course

Use this edition instead of any shorter course. The same IDs, register and flags recur. Never combine editions or resume an old save on this level. This is an authored control layout for a new level, not finished scenery.

## Reproduce on Python 3.12

From the checkout root run

```powershell
python -B gm-only/opening/visits.py --write-source
python -B gm-only/opening/readiness.py --require-full
python -B -m unittest discover -s gm-only/opening -p test_visits.py
```

Expect a fresh private directory under .local with 371 files totalling 1,973,754 bytes. The manifest covers 369 numeric LSX items and one ASCII CRLF goal. There are 1,445 guarded use rules including mutually exclusive variants of the same action. Check these SHA-256 values before using the sources.

| File | Digest |
|---|---|
| manifest.json | `fa1bf5cbfe61ac75d188fbee3528862a0d2e142f299fe2b453bf2c95c82a1800` |
| Story/RawFiles/Goals/VW_All52.txt | `b1cca183cf3bd4d568fd98008c592f70bcfa760dc862fe5f2de1a7146ab17ba8` |

The [three-day core generator](day-three.md) remains independent. Add --core-only to the readiness command to check that the previous 36-scene edition still fails the full gate. Historical opening readback covers just four scenes. No readiness count establishes a compiled story, a deployed level or elapsed play.

## How to run a visit

The original 234 markers retain their coordinates. Five additional core handles apply earlier decisions. The eastern strip contains 16 rooms with 130 handles. Each 16 m square has the entry in the north-west corner. Read the action labels across each row. Use the final two handles to pass one intention or return. The original anchor remains the next core station. There is no teleport.

Either registered member can lead. Alternate lead, partner, lead, partner. After the fourth intention use return to close. Either member may withdraw earlier, losing that opportunity without granting results. Incompatible final cart instructions leave the final turn open. Choose again or pass. The flags only accumulate. While a room is open the current core controls and other entries are locked. An unopened visit never holds up the core. Earlier Y visits close after a later Y entry, as do earlier numbered Z visits through Z03. Z04 stands alone.

| Window | Rooms and consequences |
|---|---|
| Just after A02 | X01 opens once both members register, before either sight. A saved wheel enables carrying at X03. |
| A04 departure | X02 closes with the first A05 action. Its trough and grain at X03 together enable the later escort. |
| Before A09 model | A13 and X03 in either order. Choose only one cart recipient. Unload eight portions at B06, crew only on the eastern path. No double delivery. |
| A10 lamp, before tension | A14 requires access. Refusing the window also closes this stop. |
| Before B05 path | B13 and B14 in either order. |
| Before B06 inspection | Y01 through Y03. Only a portable floor can be lent or promised. A loan enables sorting at C07 without drying a bed. |
| C01 departure and C02 gap | Both at the southern post opens C13. The alternative uphill escort places two walkers on mats and costs the escort the first gap call. |
| Before C09 coat | C14 and Z01 through Z03 require the north party. Unresolved missing people block Z01 through Z03. Prior learning enables the cup, and a recovered guide enables the challenge. Z04 is available on either bank. |

The native course models a pair at the same post giving instructions to other crews. Southern and northern visits require separate runs. For split seats, partial attendance, arbitrary travel or changed timing use the [referee rehearsal](journey.md). Recorded intentions belong to each acting object. In the trainer tie the lead is the first seat. Only settled outcomes authorize dependencies. The last purchase choices stay on the individual objects. Shared cues never quote them. This does not establish client privacy. No automatic ledger sync is assumed.

The test suite parses emitted guards and actions, checks every unlocked core rule against the earlier edition, and exercises both actor orders with no visits, withdrawals and the two bank choices. It compares 3,117 legal tuples with the referee including variations in inherited resources. The 96 by 144 m flat-floor check samples at 0.5 m, maintains 1.25 m centre clearance from handles and requires two connected positions at least 1.5 m apart within 1.5 m of each. It assumes no walls or dynamic occupancy.

## Next native integration, separately authorized

1. Freeze the exact source revision and check the hashes above. Follow the [recovery preflight](../../docs/operations.md). Verify the current installation and editor versions, retained recovery bytes, live inventory, profile index, settings and links. A missing recovery source, unexpected file or newer user save stops the run. Snapshot only mutable targets after preflight.
2. In a new disposable GM module create VW_All52, its own layer and a flat test surface spanning the manifest. Confirm axes and origin at all four starts. Use the [import notes](import.md) for the installed template, numeric LSX conversion and layer membership. Reconcile all 369 UUIDs, template handles and transforms by readback. Never import a shorter goal alongside it.
3. Compile this one goal first. Use the [detached evidence verifier](compiler-readback.md) to compare the fresh text exports. The 51,664 nonblank lines and conditional variants need a real compiler capacity test. Check the compiler log for warnings and read back the fresh generated body, 369 registrations and 1,445 guarded uses. Reject stale caches, dropped rules and duplicate registration. If capacity fails, reduce redundant variants before authoring terrain.
4. Build the first environmental section around one entry, approach and return using original visual meshes, cooked collision and physical ramps. Rebuild and save the AI grid, material and vision data, lighting and minimap. Check contact and camera from both directions, then apply the verified spacing to subsequent sections. A flat control course alone does not validate any of those environments.
5. Package only an explicit fresh payload, extract and compare it privately. Rehearse bypass and interruption between choices, then complete a recovery and reload after returning. Check the other seat cannot replay the action. A real two-client run additionally requires verified local-only transport. Test the occupied landing, step aside, pass normally, reload and perform an ordinary action. Stop before a lobby if isolation remains unproven.
6. Plan each run separately. The previous [allocation example](../../docs/operations.md) used 1,361,559,552 staging bytes, 24,285,184 archive bytes and 4,516,081,664 restoration bytes. With one additional emitted tree that is 5,903,900,154 simultaneous bytes before new caches, filesystem overhead and concurrent writers. This is an illustrative starting point only. Measure or bound all new allocations per volume before authorizing the run. Unknown cost blocks launch. Keep at least 3 GiB free after peak, preferably 8 GiB. Reuse verified recovery data. Never start another automatic full copy.
7. With the same approved protection, cap isolation at 36 minutes and total work at 45 minutes from first mutation. Start cleanup by minute 25 or earlier if shutdown, restore and full rehash need more than 11 minutes. Stop at the earlier deadline. Verify original hashes, links, both firewall stores and zero test processes before another run. Never extend a guard to finish the next step.
