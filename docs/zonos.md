# Local reference-conditioned streaming trial

The [ZONOS3-Mini C++ sources](https://github.com/Zyphra/ZONOS3-Mini/tree/9d9dfaae33f8b8303f22966e7b047fb976f261b2/servers/ggml) expose a generated-code callback and incremental ZAC decoding. [The worker](../test/zonos.cpp) links those libraries directly. It has no HTTP server or sound device. It accepts three synthetic references once over stdin and retains only the three 192-dimensional embeddings. Each request gets an independent decoder stream. A complete acoustic frame needs ten staggered codebooks. The worker removes the silence prefill, sends incremental 44.1 kHz mono float PCM and waits for a continue or cancel byte after each chunk. The final flush is separate from a cancel acknowledgment.

## Repeat in a dedicated checkout

Only use independently reviewed inputs. The MIT-licensed ZONOS3 and ggml source archives and [Apache-2.0 weights](https://huggingface.co/Zyphra/ZONOS3-Mini/tree/8843977b1f3340c2bd8d7082692809ad5189e33c/gguf) are local dependencies. Preserve their licenses. No model files, generated code, voices or third-party sources are distributed here.

1. Use Windows x64 with AVX2/FMA/F16C, existing Visual Studio 2026 C++ Build Tools, CMake 4.3 and Python 3.12. Obtain the unmodified GitHub codeload ZIP archives [src.zip](https://codeload.github.com/Zyphra/ZONOS3-Mini/zip/9d9dfaae33f8b8303f22966e7b047fb976f261b2) and [gg.zip](https://codeload.github.com/ggml-org/ggml/zip/a05c9922613c6a2230dbb1d0de679519ecafb4f0) as those filenames in `.local`. The [builder](../test/zonos_build.py) checks the exact archives, applies the pinned upstream CPU convolution patch via the repository Git helper and selects only core libraries. It requires a fresh `.local/zonos-build`. Archive changes require fresh review.
2. Stage only backbone-ptq.gguf, spk-encoder.gguf and zac-keep2.gguf from the linked revision in `.local/gguf` (1,160,861,792 bytes total). The [driver](../test/zonos.py) checks every digest before starting the private worker. No separate reference-code encoder, SSL teacher, text normalization service, phonemizer, language plugin or GPU toolchain is required for these fixed English lines.
3. Use the three matching ref0–ref2 synthetic WAVs and JSON manifests produced together in the [Ming lab](speech.md#silent-voice-lab-and-hybrid-delivery). Only use trusted locally generated references. Manifests detect drift and cannot prove consent. No recorded speaker input. Point $references at that private directory and $helper at the approved identity.mjs. Use the existing private lab interpreter with numpy, soundfile and psutil.

```powershell
& $python -B test/zonos_build.py $cmake $helper
& $python -B -u test/zonos.py $references
```

The [serial adapter](../zonos_pipe.py) requires a trusted preloaded pipe, one exact ref ID, an approved line, a fresh stop event, a current shared-audience predicate and an immediate synchronous sink. Stale identity stops the stream. Discard an interrupted worker. Keep the sink exclusive to that audience and flush queued playback on cancellation. The diagnostic uses an in-memory sink and one 300-second watchdog covering worker preload and all requests together. A watchdog kill raises a distinct timeout even when a pipe read fails. Run `python -B test/zonos.py --check` in the lab environment to test both failure paths and timing arithmetic without synthesis. It never calls a client. This test does not register any campaign speaker or change the default Kokoro path. A live caller still needs event receipts, a stricter line deadline, a resampler for 24 kHz sinks and explicit voice approval.

## Windows CPU measurements

The repeat run used three backbone threads with SPK_THREADS, ZAC_THREADS and OMP_NUM_THREADS each set to two. Preload through three embeddings and model initialization took 11.112 s after input validation. The cold line first crossed 1% peak at 11.903 s and completed at 14.418 s. Warm results use the same three English lines in each reference voice. Nine samples make nearest-rank p95 the maximum.

| Warm metric | Median | p95 |
| --- | ---: | ---: |
| First PCM chunk | 307 ms | 326 ms |
| First signal above 1% | 483 ms | 821 ms |
| Complete WAV | 2.785 s | 3.321 s |
| Generation-only real-time factor | 0.829 | 0.907 |

First chunk, signal and WAV completion (`dt`) count from arrival, including preload for the cold call. Generation spans request submission through the final pipe receipt, including synchronous chunk handling. Dividing that interval by audio duration excludes queue delay, preload and WAV writing.

The child peaked at 1,447,231,488 bytes working set. Two serial calls shared a simulated arrival time and completed at 3.290 and 5.621 s. The second waited 3.290 s before submission and spent 2.328 s generating (RTF 0.852). No concurrent requests were submitted. After the first chunk the cancel acknowledgment took 1.3 ms, followed by a fresh successful request. This excludes time waiting for a chunk, client transport and playback. All 13 completed WAVs matched the previous trial byte for byte, so the previous recognition and identity checks apply to the same audio. TinyASR recorded two edits in 84 words, both from one plural split into two tokens. No clipping detected. All nine clips scored closest to the intended reference via Ming's CAMPPlus extractor, cosine 0.727–0.878 and minimum margin 0.060. This is an identity screen only. Pocket's stock preset streamed faster but cannot validate the same references. Listening, production casting, concurrency with a game and actual device cancellation remain open.

## Paired audition material

Run `python -B test/voice_manifest.py <ming-lab> <zonos-lab>` against the exact held recordings from the two silent trials. The [materializer](../test/voice_manifest.py) only accepts three pinned synthetic references, three neutral Ming takes and their three paired ZONOS captures. No new synthesis is involved. A different render, including one from different hardware, needs an independent review and new pins. Preserve the original generation manifests alongside the WAVs. New filenames or a local approval flag cannot authorize substitution.

Output is a fresh ignored audition folder and a canonical manifest digest. The source pins, transcript, generator revisions, seed, design direction, slot and reference digest identify each fictional voice. Slot alone has no authority. Cue windows of 4.5, 3.2 and 4.5 seconds cover fixed durations of 3.1, 2.6 and 3.3 seconds and measured stream captures of 4.0, 2.733 and 4.0 seconds. These are offline audio budgets, with no network, device or game timing included.

No production approvals are shipped. Keep the trusted manifest pin and review grants outside the batch. A shared fixed take requires both its reference ID and the SHA-256 of the canonical cue row in separate trusted acceptance sets. Pass live grant sets. Recheck the authorized audience, current event and speaker presence through the caller's predicate before selection and again before release, then recheck both grants. The predicate must return literal True only for a current shared event, return False for uncertainty or raise OSError for an unavailable source. The sink owns revocation after handoff. Failures yield no audio. A capture is comparison material only. Never send a private cue through this path or assign a candidate to an established character without review. The controller still owns immediate subtitles, replay protection, sink cancellation and any future live binding.

On the held trial, independently rebuilt stream outputs produced identical ten-file batches of 3,261,404 bytes each. No listening or native playback was performed. The source-only regression uses synthetic PCM to exercise grants, replacement, timing, stale ownership and metadata tampering.

## Blind listening before casting

Keep this optional screen private. Prepare two folders from one verified manifest. Shuffle the three references as A–C independently per listener. Shuffle the cues and randomly choose a first rendition for each. Put the alternate renditions three positions later. Reverse the six-clip sequence for listener two. Copy the unmodified WAVs under neutral labels 1–6, verify all nine hashes per folder and keep the answer key with the manifest pin outside both folders. Hide transcripts, engine names, scores and other ratings.

After separate playback authorization, allow each listener five minutes in a quiet setting, at comfortable volume, with one replay per clip and freedom to stop. The held set totals about 37 seconds per pass. Listen to A–C first. For each numbered clip, write the words heard before picking A, B, C or unsure. Rate match confidence and naturalness separately from 1 (poor) to 5 (strong). Flag clipping, hiss, missing endings, changes of accent or apparent speaker. Lock both sheets before revealing the key.

Compare both transcripts with the intended text, including plurals, and inspect the weakest identity match. Hold a pair for any unsure or wrong match, disagreement on identity, rating below 4, intelligibility error or distracting artifact. Repeated wording can cue a match. Require another unseen sentence in both modes and an explicit casting decision before production. Record individual reference and fixed-take decisions against their exact digests separately. Neither a passing screen nor automated metrics grant playback.

## Opt-in warm delivery

Use one `zonos_pipe.WarmSession(casting, approved_voices)` per trusted director. Casting maps exact role names to manifest reference IDs. Keep the live approval set under the director's control. Revoke in place and stop the current cue before replacing a cast. No grants ship here. Treat the local build and model directories as trusted and immutable for the session.

Call `start(root, worker_sha, folder, pin)` during preparation with the absolute private build root, independently pinned worker digest, audition directory and trusted manifest digest. Local validation precedes a 30-second worker preload deadline. Require `ready` before use. Repeat start only with the identical binding. Changing the root, worker hash, folder or manifest pin permanently revokes the old session and returns False. Use a fresh session for a replacement after cleanup.

Call `close()` in a finally block. The `closed` flag forbids further delivery. Only a True close result confirms no child remains. A busy owner or an unconfirmed two-second wait returns False. Keep the session and call close again after the active operation exits. If `cleanup_pending` persists, stop and reconcile the owned child before launching another. A failed wait closes the pipes and retains the process handle for verification.

Use the existing GM delivery function with `session`, a separate nonblocking `stream_sink` for 44.1 kHz mono float samples and a fresh `threading.Event` as `stop`. Only use a trusted shared cue. The visibility callback must track both observers, speaker presence and visit ownership. Subtitles and replay reservations precede audio. Busy cues keep their subtitle with no waiting queue. Stop is cooperative at chunk boundaries. The four-second deadline kills a stalled child and cannot interrupt a blocked caller callback. The sink owns flushing on cancellation. Streaming has exclusive ownership even when interrupted. No resampling, device or native client is connected.

A silent dry run substituted three neutral fixture roles and isolated in-memory test grants at the cue boundary. Preload including local validation took 11.75 seconds on the merged-base repeat. Completed calls delivered first PCM in 277–311 ms. Four complete renders reproduced the held WAV hashes using the same encoder. One additional request stopped after one chunk and the following render completed on that worker. No production casting changed.

### Terminal delivery results

The director checks observation and selects a public line before reserving the visit and sequence. Invalid input (`invalid`) and invisible or unknown cues (`suppressed`) reserve nothing. An existing reservation yields `duplicate` or `conflict`. All later outcomes consume the receipt, even when the subtitle or first chunk never arrives. Only a new observed event can supply a new sequence. Never retry by inventing a sequence.

| Result | Meaning after reservation |
| --- | --- |
| `stale` | Observation changed before or immediately after the subtitle. |
| `subtitle` | No stream sent. Includes partial wiring, a stopped event, an unavailable worker or missing approval. |
| `busy` | Another caller owns the worker. No queue or automatic retry. |
| `adapter-error` | The adapter raised or returned an unknown or inconsistent status before any sink call. |
| `interrupted` | The adapter reported interruption or output may already have reached the sink. Flush pending playback. |
| `stream` | The synchronous sink accepted chunks and the adapter reported completion. Device playback remains unverified. |

Supplying any streaming argument selects this path exclusively. Use a fresh stop event per call. The adapter owns per-chunk observation and grant checks. The director closes the event on return, discards error details and never substitutes baked or legacy speech. Keep the adapter and sink trusted and synchronous.
