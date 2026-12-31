# Offline bridge receipts

Use Python 3.12 to inspect a **stationary copy** of one [bridge diagnostic](bridge.md). This command does not arm the worker, load a model, play audio, connect to the game or write results to disk.

From the repository root, run `python -B receipts.py trial-01`. Supply exactly one label. The tool reads only `.local/receipts/trial-01/` beneath its own directory. A label starts with an ASCII letter or digit and can contain ASCII letters, digits, underscores and hyphens, up to 48 characters. Device names and paths are rejected.

Keep the copy private. Use a fresh physical directory for each attempt. Preserve the exact bytes of any available files in the table. Never point this directory at live storage. The reader checks every parent and file for links and reparse points and rejects multiply linked files. These checks assume a quiet local filesystem. Do not let another process swap files or directories during inspection.

| Copied file | What it can establish |
| --- | --- |
| `request.txt` | The generation and exact request used to correlate the other records. |
| `reply.txt` | The worker chose one of the two authored cues. |
| `dispatch.txt` | The host recorded an attempted cue, possibly a neutral fallback. |
| `client.txt` | A matching dispatch and receipt show the host recorded a client report of UI success. |
| `stage.txt` | An optional fixed status word. It has no generation or audience and can be overwritten by another client. |

The command never lists the directory. Do not copy counter files with character identifiers. Record files are bounded to 128 bytes and parsed as exact ASCII without a newline. The existing worker waits on a live mailbox for a specific reply. This reader instead takes one snapshot and accepts the host's separate fallback format.

## Read the result

Output is one JSON object with fixed fields and allowlisted values. No paths, labels, identifiers, generation strings, cue letters or raw records are echoed.

| Exit | Meaning |
| --- | --- |
| 0 | All four records agree on the same ordinary attempt. The client reported UI success. |
| 1 | Incomplete, unrelated or fallback evidence. Look at the fields individually. |
| 2 | Invalid input, unsafe file, unsupported record, no protocol records or conflicting records for the same generation. No conclusion drawn. |

For example, a worker can reply too late for the host's deadline. One possible result is

```json
{"client":"fallback","client_ui":"reported","dispatch":"fallback","reply":"present","request":"present","stage_hint":"absent"}
```

A fallback can coexist with a valid reply. The copy cannot establish timing or cause. A failed request write can leave only a fallback dispatch and receipt. Without a request these read `unanchored_fallback` and `client_ui` stays `unknown`. Ordinary records without a request read `unanchored`. A different generation reads `other_generation`. The reader cannot infer which attempt is newest. A missing record reads `missing`.

A matching dispatch and client receipt can still yield `reported` with the worker reply missing. That chain exits 1. A stage hint of `shown` never upgrades missing evidence. Even exit 0 cannot establish who saw a subtitle, whether a screen displayed it, whether audio played or whether any saved state changed.

## Synthetic checks

Run `python -B test/receipts.py` with a writable temporary directory. The suite runs the actual CLI against synthetic bytes in a temporary project. It checks ordinary and fallback delivery, dropped records, stale generations, same-generation conflicts, malformed copies, redacted errors and file boundaries. It simulates Windows reparse metadata and multiple links. On POSIX it also exercises real symbolic and hard links. No game, bridge package, model or external dependencies are needed.
