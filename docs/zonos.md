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

The [serial adapter](../zonos_pipe.py) requires a trusted preloaded pipe, one exact ref ID, an approved line, a fresh stop event, a current shared-audience predicate and an immediate synchronous sink. Stale identity stops the stream. Discard an interrupted worker. Keep the sink exclusive to that audience and flush queued playback on cancellation. The diagnostic uses an in-memory sink and a five-minute watchdog. It never calls a client. This test does not register any campaign speaker or change the default Kokoro path. A live caller still needs event receipts, a stricter line deadline, a resampler for 24 kHz sinks and explicit voice approval.

## Windows CPU measurements

Three threads for generation, two for speaker and decoder work. Preload from process start through three embeddings and model initialization took 11.104 s after file validation. The cold line first crossed 1% peak at 11.897 s and completed at 14.384 s. Warm results use the same three English lines in each reference voice. Nine samples make nearest-rank p95 the maximum.

| Warm metric | Median | p95 |
| --- | ---: | ---: |
| First PCM chunk | 293 ms | 321 ms |
| First signal above 1% | 481 ms | 773 ms |
| Complete WAV | 2.696 s | 3.357 s |
| Real-time factor | 0.836 | 0.874 |

The child peaked at 1,447,936,000 bytes working set. Two sequential calls using one simulated arrival clock completed at 3.322 and 5.705 s. No concurrent requests were submitted. After the first chunk the cancel acknowledgment took 1.2 ms, followed by a fresh successful request. This excludes time waiting for a chunk, client transport and playback. A second independent build reproduced all 13 completed WAVs byte for byte. TinyASR recorded two edits in 84 words, both from one plural split into two tokens. No clipping detected. All nine clips scored closest to the intended reference via Ming's CAMPPlus extractor, cosine 0.727–0.878 and minimum margin 0.060. This is an identity screen only. Pocket's stock preset streamed faster but cannot validate the same references. Listening, production casting, concurrency with a game and actual device cancellation remain open.

## Paired audition material

Run `python -B test/voice_manifest.py <ming-lab> <zonos-lab>` against the exact held recordings from the two silent trials. The [materializer](../test/voice_manifest.py) only accepts three pinned synthetic references, three neutral Ming takes and their three paired ZONOS captures. No new synthesis is involved. A different render, including one from different hardware, needs an independent review and new pins. Preserve the original generation manifests alongside the WAVs. New filenames or a local approval flag cannot authorize substitution.

Output is a fresh ignored audition folder and a canonical manifest digest. The source pins, transcript, generator revisions, seed, design direction, slot and reference digest identify each fictional voice. Slot alone has no authority. Cue windows of 4.5, 3.2 and 4.5 seconds cover fixed durations of 3.1, 2.6 and 3.3 seconds and measured stream captures of 4.0, 2.733 and 4.0 seconds. These are offline audio budgets, with no network, device or game timing included.

No production approvals are shipped. Keep the trusted manifest pin and review grants outside the batch. A shared fixed take requires both its reference ID and the SHA-256 of the canonical cue row in separate trusted acceptance sets. Recheck the authorized audience, current event and speaker presence through the caller's predicate before selection and again before release. Failures yield no audio. A capture is comparison material only. Never send a private cue through this path or assign a candidate to an established character without review. The controller still owns immediate subtitles, replay protection, sink cancellation and any future live binding.

On the held trial, independently rebuilt stream outputs produced identical ten-file batches of 3,261,404 bytes each. No listening or native playback was performed. The source-only regression uses synthetic PCM to exercise grants, replacement, timing, stale ownership and metadata tampering.

## Blind listening before casting

Keep this optional screen private. Prepare two folders from one verified manifest. Shuffle the three references as A–C independently per listener. Shuffle the cues and randomly choose a first rendition for each. Put the alternate renditions three positions later. Reverse the six-clip sequence for listener two. Copy the unmodified WAVs under neutral labels 1–6, verify all nine hashes per folder and keep the answer key with the manifest pin outside both folders. Hide transcripts, engine names, scores and other ratings.

After separate playback authorization, allow each listener five minutes in a quiet setting, at comfortable volume, with one replay per clip and freedom to stop. The held set totals about 37 seconds per pass. Listen to A–C first. For each numbered clip, write the words heard before picking A, B, C or unsure. Rate match confidence and naturalness separately from 1 (poor) to 5 (strong). Flag clipping, hiss, missing endings, changes of accent or apparent speaker. Lock both sheets before revealing the key.

Compare both transcripts with the intended text, including plurals, and inspect the weakest identity match. Hold a pair for any unsure or wrong match, disagreement on identity, rating below 4, intelligibility error or distracting artifact. Repeated wording can cue a match. Require another unseen sentence in both modes and an explicit casting decision before production. Record individual reference and fixed-take decisions against their exact digests separately. Neither a passing screen nor automated metrics grant playback.
