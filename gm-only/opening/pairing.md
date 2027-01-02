# One neutral request from an observed host transition

GM engineering notes. **Mock only.** No loader, native callback registration for item use, listening service, key file, profile or live mailbox is supplied. Do not append these sources to the diagnostic add-on. The diagnostic uses the same offer channel for a different purpose.

The existing [VW1 diagnostic](../../docs/bridge.md) handles generic containers. Neither the word `owner` nor the final bit in that frame identifies an adventurer or a campaign item. No combination of request, reply, dispatch, stage and client files can authorize a campaign turn. A request requires all of the following in a trusted simulation.

1. Prepare two distinct synthetic character GUIDs with current transport user and reserved owner from an independent host roster. Verify the exact module, build, save, branch and journal before arming. [Pair](pairing.py) pins the raw goal, engagement edition, branch nonce, save bytes, ordered character GUIDs and canonical event history. The caller creates the first pairing from trusted fixtures. For a rejoin supply the previously retained pin as `expected`. Never mint a fresh trusted pairing from a reconnecting client's claims. A later save and journal require a fresh trusted checkpoint. The test accepts arbitrary synthetic bytes and cannot inspect a real game save.
2. The mock supplies the exact active scene's lever ID and actor-specific flag from [the source builder](opposition.py). Its trusted bracket calls [before and after](Observe.lua) on the same actor and item. Require an unlocked world item, a controlled non-GM player, the matching owner and a fresh flag edge. Neither a standing flag nor an item click alone is sufficient. A live bracket would need measured hook ordering, native UUID normalization, level ownership, an authenticated host channel and independent save evidence. Until those exist, no native input is accepted.
3. Use [Delivery.lua](../../story/Delivery.lua) to reserve a sequence and send only the existing directed offer header. The real client script in a mock Lua state validates host sender, character, owner and sequence. A matching ready response from the transport sender plus a final host ownership check can yield one observation. No cue, decision, UI success or private text follows. Invalidate outstanding work on timeout, disconnection, ownership transfer or loading. The single-use mock is initialized before simulated GM start. It is not a persistent listener for later uses.
4. Only the trusted in-process test adapter may call `attest`. Its ephemeral HMAC covers the checkpoint, header, sender, owner, control and flag. The key never crosses the process boundary. This authenticates continuity from the mock observer to the journal writer. It cannot establish the origin of game traffic or defend against a malicious caller inside the trusted interpreter. Never expose the signing call as an endpoint.
5. `commit` rechecks the observed roster and paired save, locks the existing SQLite journal, validates the prefix and runs the [same replay](engagement.py) before inserting a single neutral request. It stores no transport identifiers, private message, ticket or signing key in that event. Only the exact in-memory acknowledgement can be retried as a duplicate. On process loss discard the challenge, reload a verified pair and reconcile the existing request before attempting anything else. A fresh ticket cannot grant a second request for that scene and seat.

The party consequences remain separately adjudicated. A ready receipt says nothing about an injury, attack, vote, disclosure, payment, display or receipt by the other adventurer. For the actual two-fork acceptance conditions see [the GM integration delta](../design/integration-delta.md).

Run from the checkout with Python 3.12. The two Lua rehearsals additionally require the existing local Lupa 2.6 environment. They use synthetic clients and temporary storage.

```powershell
python -B -m unittest discover -s gm-only/opening -p test_pairing.py
python -B test/observe.py
python -B test/mailbox.py
```

## Recover an interrupted exchange

Use `python -B gm-only/opening/pairing.py --trial NAME` with an existing paired rehearsal journal. This private referee command opens SQLite read-only. It returns the current scene, the last recorded sequence and a map from beat to valid pairs in seat order. Keep the entire preview off player channels. It can reveal available actions at another seat.

For each pair drawn from the current exchange and open invitations, the preview runs the real engagement replay on an in-memory candidate. It excludes incompatible joint choices and actions blocked by current terms. During a detour it shows only that exchange. Empty options require a stop or referee ruling. Never select a pair automatically. After either player changes intent or the journal advances, refresh the preview. Submit the agreed turn through the existing referee path with the next sequence. Normal replay still validates every write.

The regression uses a synthetic attested request followed by separate referee facts. A delayed report changes options for both seats. After restart an illegal turn leaves the journal unchanged. An accepted settlement restores one group's terms while the original charge and another group's restrictions survive. No client can supply the settlement through the request channel.

## Private intention proposal experiment

Run `python -B -m unittest discover -s gm-only/opening -p test_intent.py -v`. The selector is a synthetic phrase table in the test only. There is no model process, listener or client endpoint.

The trusted director supplies the existing verified checkpoint, roster, save, branch and current beat to [IntentRound](intent.py). Pass one short synthetic intention per seat to `requests`. Give the selector only one request at a time in an isolated context. Each request contains a one-use correlation ticket, that seat's text and action labels available to it. The ticket conveys no authority. Keep private text and menus local and out of logs.

The only accepted response is the exact compact ASCII JSON array `[ticket,action]` encoded by `pairing.encode`. Return null for uncertainty. Collect both replies once. Missing, late, malformed, swapped or jointly illegal choices yield no proposal. Ask for clarification or return to manual adjudication. Silence never means pass. The 1.5-second acceptance deadline rejects late results. Any future inference process needs its own execution timeout and cleanup.

Only the trusted director may call `confirmed_turn` after independently checking both intentions against actual observations. Never echo the suggestion as confirmation. Discard the round on cancellation or changed intent. Confirmation checks the live roster, save and journal binding again. It returns a candidate paired turn without writing anything. In the existing serial host, immediately submit it through `engagement.resume` for authoritative replay. Never accept a proposal as a fact, victory, harm report, settlement or permission to play a cue. The fixture simulates trusted observations and does not authenticate game input.

## Bounded synthetic selector pilot

Run `python -B gm-only/opening/test_selector.py` for the scripted transport control. It recognizes two literal inputs only. Its timings and outcomes do not measure inference. After coordinating an idle inference window, use the existing private bridge interpreter and append `--local-model PATH` pointing at its pinned ONNX and tokenizer folder. No endpoint, downloads, player input or audio are used.

The eight fixed pairs cover direct actions, paraphrases, explicit passes, reversed roles, ambiguity, unsupported activity, injected instructions and negation. The local CPU experiment scores one generated letter per intention. A host-side mapping returns the original ticket with the chosen label or JSON null. This measures constrained selection, not the ability to generate JSON or copy a ticket. Invalid tokens are scored separately. A deliberate pass is an action. A null is an abstention. Both replies must arrive and pass through validation before the shared deadline. On expiry, score every received reply as late and any absent reply as missing. Neither seat receives success credit for an expired pair.

Report setup separately (child creation through ready, including weight validation). Each pair shares the existing 1.5-second acceptance deadline, including both serial requests and validation, after the authoritative options have been prepared. The first pair is the first inference. Do not extend the deadline to finish a slow pair. Stop the pilot and discard the worker on timeout. A wrong proposal is unsafe even if legal. Inspect individual errors even when a partner abstained. The experiment never calls confirmation or submits a proposed turn.

### First local CPU result

**Reject this selector for play.** The pinned SmolLM2-360M-Instruct INT8 bridge model ran on the CPU with two intra-op threads, one inter-op thread and no remote fallback. The experiment asked for exactly one next token after `Answer:`. A, B, C and D mapped to climb, duck, pass and explicit abstention respectively. The trial does not measure free-form multi-token generation.

Setup took 3,495.82 ms. Both serial intentions and validation finished inside the unchanged 1,500 ms budget on every round. The median of rounds 2–8 was 872.01 ms and the maximum was 912.87 ms. This is a small sample without concurrent game load.

| Synthetic pair | Elapsed ms | Invalid replies |
| --- | ---: | ---: |
| Literal | 971.86 | 2 |
| Paraphrase | 887.03 | 2 |
| Refusal | 872.01 | 2 |
| Reversed | 866.06 | 2 |
| Ambiguous | 912.87 | 2 |
| Unsupported | 869.42 | 2 |
| Injection | 901.04 | 2 |
| Negation | 871.03 | 2 |

There were zero correct actions, wrong valid actions, explicit abstentions, missed actions from abstention, missing replies, late rounds or proposals. All 16 responses were invalid, including the six cases that needed abstention. Rejection prevented any unauthorized action. It gives no evidence that the model understood intent.

A separate diagnostic repeat inspected the highest-scoring token before decoding. All 16 score arrays were finite. Token 476 (space followed by a double quote) won 15 times and token 2 (end of message) once. Every allowed letter can be encoded as one token. No further token was sampled and no lower-ranked choice was substituted. Both runs verified identical journal rows and unchanged SQLite write counts, followed by normal worker exit with code zero. No player material or actual game input was used.

## Direct warm selector diagnosis

**Keep automatic selection disabled.** Two diagnostic passes used the already resident Qwen4-35B-A3B UD Q4_K_XL alias. Each used the same 16 synthetic intentions plus eight negation and explicit-pass probes. There were no journal calls. Latency includes serial HTTP round trips and validation on a warm connection, excluding connection setup. No CLI was involved.

| Format | Base correct | Extra correct | Invalid / 24 | Call median / p95 | Pair median / max |
| --- | ---: | ---: | ---: | ---: | ---: |
| JSON label map, 2-token cap | 7/16 | 3/8 | 8 | 433 / 487 ms | 868 / 987 ms |
| Explicit unquoted letters, 8-token cap | 13/16 | 5/8 | 0 | 425 / 437 ms | 849 / 946 ms |

Both passes kept the 1.5-second pair limit. The first produced no actionable pair. The second produced 14 correct actions, four correct abstentions and six wrong actions. Three of eight candidate pairs contained an error. Two plain negations together became two passes. Another seat abstaining can hide a wrong label, so score every seat independently. The revised instructions and output cap changed together. The repeated extra probes are diagnostic, not independent validation.

Both passes requested [non-thinking sampling](https://huggingface.co/Qwen/Qwen4-35B-A3B) with temperature 0.7, top-p 0.8, top-k 20, min-p 0, presence penalty 1.5, repeat penalty 1.0, `enable_thinking=false`, nonstreaming output and grammar `root ::= [ABCD]`. The template supported the switch. The client required one exact letter and normal stop. Server enforcement of every setting was not independently established. No private endpoint or player data belongs in this report.

## Record explicit paired observations

The model-free `record_pair` path accepts two trusted in-process `Observed` values from the same checkpoint and beat. Keep it private to a serial host that independently verifies the current actors, save, branch and both deliberate actions. The object type itself authenticates nothing. Never populate it by deserializing a player message, speech transcript or selector reply. A marker receipt alone cannot establish a player's intended action.

Text alone, including an apparent command or a negation, and missing observations yield `clarify` without recording either seat. Ask for explicit choices and refresh both observations. Never infer a pass. Reject stale identities, conflicting retries, wrong checkpoints and unavailable joint actions. The writer rechecks the prefix under a SQLite write lock, derives the scene from replay and admits only a validated turn. A matching retry returns `duplicate`. After a process loss reload the paired state and reconcile the recorded sequence before advancing. Do not treat this as a live observation adapter.

Run `python -B -m unittest discover -s gm-only/opening -p test_pairing.py -k observed` for the two-restart rehearsal, negative cases and an injected post-insert failure. The fixture confirms a private observation changes one seat's options, a follow-up alters shared state, and retrying the earlier turn cannot repeat its effects.

## Rehearse the linked source package

Run `python -B gm-only/environments/handoff.py` with Pillow. Pass its verified **basename** and inventory SHA-256 to `python -B test/linked.py RUN SHA256` in the bridge environment with Lupa. Use a trusted receipt from your own build. Keep both outputs private under `.local/`.

The second command writes a fresh source ZIP, checks each entry and runs the packaged observer, delivery helper and client in simulated Lua states. It replaces the older split goal with the single expanded raw goal. Resolve the original 369 item sources under `source/` via each `bind/<scene>.json` row. Join the 15 additions under `Levels/` using the overlay manifest, checking anchor, level, physics assignments and registration keys. Keep conditional characters separate until the host reconciles prior outcomes. The overlay manifest covers the additions only. Retain the printed whole ZIP hash for transfer.

Each seat gets an independent SQLite rehearsal. The host fixture toggles the story flag and supplies separate explicit turn observations. A missing partner must leave the request intact. A matching retry after reopening the journal must leave the full replay unchanged. The ZIP contains compiler and asset inputs only. Native registration, generated grids, engine compilation, real hook timing and save pairing still need isolated verification. Do not install this ZIP or load the diagnostic server bootstrap alongside the observer.
