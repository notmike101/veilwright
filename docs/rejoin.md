# Check a copied GM save before a rejoin test

The [two-instance bridge trial](bridge.md#live-test-record) delivered a cue before disconnection. Rejoining failed twice. In the private copy, the active campaign and the embedded session agree on the main GM module and one bridge dependency. The outer save lists three modules and omits that dependency's UUID. The campaign itself advanced one revision. These observations do not establish why the client was refused.

Run [the offline checker](../test/rejoin.py) with Python 3.12 from the project root. The first command uses only synthetic XML in memory. The second reads three already decoded UTF-8 copies. Keep them under `.local/` and use a new directory for each trial.

```powershell
$python = '.local/bridge/venv/Scripts/python.exe'
& $python -B test/rejoin.py
& $python -B test/rejoin.py .local/bridge/trial
& $python -B test/rejoin.py .local/bridge/trial --rehearse
```

The third command models the candidate fix **in memory only**. It requires exactly one dependency, missing only from the outer list. It adds the embedded declaration to an in-memory copy, then runs the same comparison again. The archived trial changes from three to four outer declarations and passes the comparison in simulation. This tests the metadata hypothesis only. Use the second command on a fresh native save for the real gate.

| Path relative to the trial directory | Contents |
| --- | --- |
| `active.lsx` | Campaign declaration used for this trial |
| `compare/meta.lsf.lsx` | Outer save metadata |
| `compare/gmactivecampaignsession/meta.lsf.lsx` | Embedded session from the same save |

Exit **0** means the self-test passed or the declared modules agree. **1** reports differences by position without printing names, paths or identifiers. The archived copy returns 1 for outer dependency #1. **2** means the required input is missing, malformed or unsupported. The tool never writes files or launches the game.

The check compares UUID, folder and version for the main GM module and declared dependencies. It compares the relative order of shared dependency rows, allowing extra outer modules such as shared game data. The copied format has no explicit load order. A separate `ModOrder` section or an empty dependency list is outside this bridge check. The campaign's own revision is informational. Matching declarations cannot verify package bytes, client settings, actual runtime order or successful reconnect.

For the next approved isolated **Play Campaign** test, enable the bridge in the host's native campaign UI before the first join. Save to a fresh disposable slot, compare private copies and rejoin with the same client. Verify a fresh eligible actor receives a cue before interpreting silence on the previous actor as evidence of deduplication. Keep the original slot untouched and never edit a save to force a join.
