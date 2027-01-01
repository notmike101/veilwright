# GM only · Three-day paired rehearsal

**Keep this ledger and every GM response private.** Use [the referee book](../design/README.md) to set the situation. The rehearsal records bounded, simultaneous intentions from two fictional seats. Never put an address, a real name or a quote from a player in a trial ID. No account, game process or model is required.

## One continuous trial

From the repository root use Python 3.12. Pick a fresh lowercase trial name. Check for a previous run before using this example.

```powershell
if (Test-Path -LiteralPath .local/flow/trial-dry-43.sqlite) { throw 'Choose a fresh trial' }
python -B gm-only/opening/journey.py --trial dry-43 --gm
python -B gm-only/opening/journey.py --trial dry-43 --record 1 parts watch watch
python -B gm-only/opening/journey.py --trial dry-43 --gm
```

Without `--gm` the result gives sequence, status, whether play stopped and whether the last account was resolved. A stop can mean both visitors left. See [the unattended calendar](../design/wake.md). Never infer success from a stop. Do not read a GM response aloud. Reconstruct each seat's view from attendance, the individual observations and permissions in the ledger. An invitation menu is for the referee even when only one player may participate.

For a core exchange, use the displayed beat and one action per seat, P1 first. Submit the last sequence plus one. A menu gives individual reach. A joint commitment can still fail validation. Ask the pair to resolve a contradiction and retry the same sequence. A previously recorded exact retry returns the current state without advancing. A changed choice at that number fails. A source edition mismatch requires the original source and database together. Keep one writer per trial and close it before copying the file. The edition check detects incompatible rules. It does not authenticate an untrusted database.

At `dawn` and `sunrise`, take a real break. On return reconcile all nine quest slots earned so far, unsatisfied obligations and the last witnessed location before accepting `ready` from each present player. A withdrawn seat uses `away`. Someone remaining upstream cannot reach a town table. A return plan still needs elapsed travel and proof of arrival at the table. Never silently turn a declared intention into that arrival.

To resume a completed [previous B12 trial](days.md), use its existing ID with this runner. It replays the three older tables, binds the continuation to the previous decisions and appends to a separate journey table. Do not mix the older writers into a fresh journey. Interrupted older trials must finish in their own edition first. Earlier optional stops cannot be claimed retroactively.

## Invitations and consequences

Use the invitation code in place of the ordinary beat for **both** exchanges. Example at the first `approach` with both present, submit `X01 soil salt` then `X01 clear pass`, each at a new sequence. A restart between these exchanges shows the pending invitation. The ordinary beat remains held until the second exchange. Ignore a prompt by continuing on the main route. Only presence creates a potential witness. A seat on another bank uses `elsewhere`. A present seat can pass. A skipped visit has no award. Use the book's unattended events for the surrounding world.

| Book | Window | Consequence to check |
| --- | --- | --- |
| [First crossing](../design/first-crossing.md) | X01 at approach, X02 before departure, X03 before the model | Only saved fruit and grain with a working wheel can dispatch the cart. Choose one recipient alongside a road. An eastern delivery can replace one lost dinner for eight. It cannot settle wages. A diversion to the trough with grain safe can put two willing walkers on mats. The escort forfeits the next move. |
| [Day one](../design/day1.md) | A13 before the model, A14 while visiting south | Separate the fate of the benches from the painted cliff. Two receipts and a separate hire can earn one hot meal. A runner cannot attend the sale remotely. |
| [Day two](../design/day2.md) | B13 and B14 before choosing the road | Check the animal and the salt separately. Follow the meltwater to the actual damaged stock. |
| [The house](../design/house.md) | Y01–03 at the bank approach | Enter late or skip rooms. A class must agree to lend an intact floor. Setting up its sorting platform costs a north-bank action and provides no dry bed. |
| [Day three](../design/day3.md) | C13 during the south rise, C14 after the north count | Use independent staff for the cradle. The drying promise and the gate keeper belong to specific people. |
| [Afterwater](../design/afterwater.md) | Z01–03 on the north bank after the search | Unresolved missing people block this trip. A traced working hand allows a catch. A recovered guide allows a challenge. Keeping the plate flat still leaves the punch to stop. |
| [Separate visitors](../design/cuts.md) | Z04 after the count, on either bank | Preserve different purchases and separate observations. A retouched mark never identifies anyone. |

These are short decision models of the manuscript. Expeditions move forward through rooms. If the party backtracks, takes another delivery trip or returns by a new entrance, keep the time, goods and new witnesses on the referee's sheet. Never enter a second award to represent the same delivery.

## Improvisation and limits

At C07 ask how an invented repair keeps a bed dry and leaves a path for broth. Expose the wet seam first. For a successful improvised design, record `repair` with `test` only after a second visitor walks the dry approach on that same bank. A failed trial can use `repair pass`. Without another dry arrangement, a volunteer must give up search time or lose a bed. This records a physical result without entering free text or granting a spell, free supplies or consent.

When the result is outside the vocabulary, stop. Keep the last sequence. Write the wager, spent resource, location, witnesses, time and next obligation on a private sheet. Advance independent events using [the year](../world/year.md). Rejoin the ledger only if its material state agrees. Never encode an injury as departure or share a witness's private knowledge to make the menu work.

## Verification boundary

Run `python -B -m unittest discover -s gm-only/opening` and `python -B gm-only/design/audit.py`. The core fixture records 99 paired exchanges including overnight gates. An expanded coverage route adds 15 visits and reaches 129 exchanges. A different bank choice covers the remaining invitation. These are regression fixtures, never a schedule. The estimated 480 minutes per day include decisions and play at the table. Substitute optional routes for skipped material. No branch count or rehearsal time establishes elapsed gameplay, native movement, reconnect, delivery or an actual save.
