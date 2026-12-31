# Runtime and event protocol

## Local setup

Use Node.js 24.22.1 with built-in SQLite. No dependency install or build is needed. Run from one consistent working directory. The CLI creates `.local/rehearsal.sqlite` there. For a fresh rehearsal, use a new empty working directory and the absolute path to the same script. The automated test always uses a new directory.

From the project root in PowerShell 7.3 or newer, with a fresh rehearsal database, run

```powershell
node gm.mjs status
node gm.mjs event '{"seq":1,"day":1,"actor":"p2","action":"bypass"}'
node gm.mjs event '{"seq":2,"day":1,"actor":"host","action":"close"}'
node gm.mjs event '{"seq":3,"day":2,"actor":"p1","action":"inspect"}'
node gm.mjs stop
node gm.mjs status
node gm.mjs resume
```

The final inspection returns the `return` cue. Retrying the identical event returns a duplicate receipt with no cue. Use the automated rehearsal if your shell changes JSON quoting.

## Wire format for the rehearsal

One process accepts one command. The event argument is a JSON object up to 256 JavaScript string units long. These are the only fields. The local operator is trusted. Actor labels do not authenticate the sender.

| Field | Allowed values | Meaning |
| --- | --- | --- |
| seq | Positive safe integer | Starts at 1 and increases by one across days |
| day | 1, 2, 3 | Current simulated play session |
| actor | p1, p2, host | Two synthetic participants and a controller |
| action | inspect, bypass, other, close, reinforce | The host can close a day or signal a reinforcement. Participants can inspect, bypass or use other |

The [preparation probe](probe.md) sends `reinforce` only after verifying a single new NPC alongside the original one. The host rule returns `storm` with a short scene title in the text field. This special rehearsal cue is a label for the GM scene list. It has no player recipient. The probe uses a separate temporary history per build, so stopping a different rehearsal database has no effect on the probe.

Success prints a single JSON line on stdout. An event includes its sequence, an authored cue ID and text, a source label, resulting state and internal elapsed milliseconds. An exact replay returns only sequence, duplicate flag and timing. An invalid request exits nonzero with a diagnostic on stderr. Never treat a diagnostic as a game command.

```json
{"seq":1,"cue":"bypass","text":"You found a way around. The panel stays untouched.","source":"rule","state":{"seq":1,"day":1,"inspections":0,"bypasses":1,"finished":false,"stopped":false},"elapsedMs":4}
```

The time above is illustrative. Closing day three sets `finished`. New events are then rejected. A real host will need a distinct campaign and save identifier, authenticated roles and an acknowledgment from each addressed client before declaring a cue delivered.

## Authority and failures

The SQLite event table holds accepted facts and the chosen cue. Counts and day are derived from that history. A transaction checks sequence and stop state again after any model wait. A primary key prevents two writers committing the same sequence. The CLI commits before printing. A crash after commit can lose a displayed line. A retry will suppress that line to avoid replaying a consequential action. Reliable delivery needs a persistent pending queue and acknowledgment protocol before game integration.

The process exits after each command. It does no idle polling. An external adapter must serialize inputs in the live version. The stop latch blocks new events and is checked again before commit. Leave it set until pending commands exit. It cannot unsay a cue already printed or stop the game.

## Optional local model

Leave both variables unset for entirely offline rules. For a trusted, already-running compatible service, set these variables in a fresh PowerShell 7 session. Replace the example model with an identifier actually served locally.

```powershell
$env:VEIL_MODEL_URL = 'http://127.0.0.1:8080'
$env:VEIL_MODEL = 'your-loaded-model-id'
node gm.mjs event '{"seq":1,"day":1,"actor":"p1","action":"other"}'
```

Use the next sequence and current day if the database already contains events. Close this shell to discard the settings. A malformed configuration refuses the request. Only literal IPv4 loopback or private HTTP addresses with an explicit port are accepted. No hostname, credentials, URL path or redirect is supported. This is plaintext. Use a trusted local service with no upstream forwarding. A private address alone does not prove the service runs locally.

Only `other` calls `POST /v1/chat/completions`. It sends a fixed fictional prompt and the configured model ID, never a session transcript. One attempt per invocation, no retries, eight requested output tokens, a 16 KiB response cap and a 1.5 second client deadline. The only accepted responses are `observe` and `wait`. Both map to authored text. Other replies, HTTP errors, unavailable servers and timeouts fall back to `observe`. A client timeout cannot guarantee that the server stopped computing.

Before choosing a runtime, verify the resident model, GPU memory headroom and API shape on the actual inference machine. Measure first request separately, then time 20 warm fictional prompts and count valid replies, timeouts and fallback frequency during gameplay. Prefer a smaller existing model that reliably fits the deadline. A file on disk, a chat UI, or a standalone decoding benchmark cannot qualify a server. No training or cloud fallback is required for this milestone.

## Beyond the two-style test

The [live bridge](bridge.md#live-test-record) used an embedded CPU inference runtime in a separate process. Its two-option selector has no authority to interpret free-form decisions. The test desktop reported a 10 GiB GPU. A separate larger inference host remains unverified. The native game, CPU speech and local model still need a simultaneous load test.

For dialogue, first evaluate an already resident instruction model in the 7–9B range on a verified private host with room for its context cache. Keep game rendering on the playing machine. Start with synthetic requests and no account or cloud fallback. Confirm the service actually runs inference locally. Record model revision, runtime, quantization, prompt size, peak memory, time to first token and time to the final accepted subtitle. Compare against the deterministic path with the same facts and time budget.

1. Resolve the action, eligible speakers, recipient and allowed facts from authoritative state before inference. Use only the current speaker's disclosed facts, one intent and a short list of permitted references. Keep the full GM book and private witness records outside the prompt. No raw chat, microphone or player names.
2. Request one short proposed line. The service cannot choose a target, mutate facts, call game functions or create rewards. Reject unrecognized references, changed numbers, promises, mechanics, commands, control characters and unsupported assertions. If grounding cannot be verified, select the authored fallback. Test hostile instructions, missing speakers, conflicting knowledge and impossible actions before enabling any generated line.
3. Run at most one request at a time. Keep the game responsive with immediate authored reactions. Discard results on timeout, ownership change, stop, reload or superseding events. Show approved text before queuing optional local speech. A bad pronunciation or speech timeout must leave the same text available.
4. Measure failures and missed deadlines alongside speed. Require zero undisclosed facts or unauthorized actions on the test set. Until this passes, keep generated prose out of live play. Use the proven local selector only for cosmetic variants. No per-frame language model polling, paid API calls or Codex subscription use is needed in the tested loop.
