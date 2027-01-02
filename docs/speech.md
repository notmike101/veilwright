# Offline speech rehearsal

**Use Kokoro for a short spoken-response prototype.** Keep subtitles authoritative. No one needs to set this up to play the current technical demo. There is no player audio transport yet.

[The native GM test](live.md#live-test-record) displayed text on a second client. Separately, [the speech test](../test/dialogue.py) feeds a real offline decision from `gm.mjs` and newly assembled sentences into [speech.py](../speech.py). It renders private mono PCM files on demand. Neither step connects DOS2 to the external service. The test does not play audio, listen to a microphone, clone a voice or send text to a service. It needs no GPU, model server or hosted tokens.

## Local live diagnostic

After [preparing the bridge](bridge.md#live-acceptance-procedure-and-recovery) and the separate voice environment below, use `& .local/bridge/venv/Scripts/python.exe -B bridge.py --speak` for **one** synthetic test. Default operation is silent. A matched host dispatch starts a four-second wait for the exact client record. The [current design](bridge.md#client-only-captions) requires the host to verify the client's sender and receipt before recording the result. The client never needs the host reply file. Keep the mailbox private. The host desktop remains the only audio output, so use public diagnostic text only.

The worker derives a cue ID from the fresh generation, asks the local speech process to render one of two fixed diagnostic sentences, checks the response and expected filename, validates mono 24 kHz 16-bit PCM and plays it at one tenth amplitude through Windows. The speech process has a ten-second limit. Missing receipts, stale IDs and invalid audio leave the subtitle in place. Generated audio and the receipt database stay in the private voice directory. The silent regression test substitutes the sound device and checks attenuation, mismatched text and truncated audio.

One [live run](bridge.md#two-adventurers) reached the playback return on a shared desktop. There was no microphone, listening verification, external transmission, separate device test or free-form speech generation. A successful Windows call cannot prove who heard it. That version used a party-visible notification. The replacement path [timed out before dispatch](bridge.md#silent-rejoin-trial) in three silent live attempts. Keep voice playback off for private events.

In a separate offline test the speech CLI rendered the same freshly constructed sentence in four presets and a fifth clip from an offline GM event. All four versions had distinct samples. Synthesis and validation together took 7.20 seconds for that batch. A stalled worker fell back to text in 4.20 seconds. In short auditions with a preloaded CPU worker, eight lines took 0.739–1.241 seconds each. Cold starts sometimes exceeded four seconds. Start the worker before a performance and retain the subtitle fallback. These results do not measure in-game delivery or guarantee that a listener can identify each character.

## Measurements

On one Windows desktop with the game closed, each engine synthesized the same five short two-sentence English inputs in each of two stock voices. One process per engine, CPU provider, two inference threads. The first utterance follows model loading. Warm medians exclude that first sample. A callback is the first nonempty chunk returned by the library. It may already contain the entire line. The adapter waits for the complete file. Timings exclude playback, IPC and any in-game delay.

| Local measurement | Kitten Nano INT8 | Kokoro 82M |
| --- | ---: | ---: |
| Model load including imports | 1.042 s | 1.272 s |
| First complete generation after load | 0.737 s | 1.228 s |
| Warm median first chunk | 0.838 s | 0.602 s |
| Warm median complete line | 0.838 s | 1.188 s |
| Longest warm line | 1.295 s | 1.294 s |
| Warm generation time per second of audio | 0.211 s | 0.384 s |
| Peak process working set before recognition | 308 MiB | 605 MiB |
| Process CPU seconds per wall second during synthesis | 1.96 | 1.97 |
| Automatic word edits for voice A / B, 50 reference words each | 9 / 7 | 1 / 2 |

A second scored pass counted 18 total edits for Kitten and 3 for Kokoro. Both engines used the same US English lexicon supplied with Kokoro. This compares those specific configurations. Kitten may benefit from a different phonemizer. The offline [TinyASR](https://k2-fsa.github.io/sherpa/onnx/tiny-asr/index.html) score is word-level edit distance after lowercasing and removing periods. It reflects recognition errors as well as speech errors. It cannot grade acting, identity, naturalness or listener comfort.

Each pair of presets produced distinct PCM for every line. Repeating Kokoro in a new process produced similar five-line durations for each profile (14.33 vs 14.32 seconds and 15.31 vs 15.31 seconds). Audio hashes changed. Stable preset selection is verified. Perceptual consistency still needs listening review. The worker also builds a vocabulary index outside the benchmark. Recheck peak memory and frame times with DOS2 running before setting a production budget.

## Private setup on Windows

Use Python 3.12, uv and Node 24.22.1 from the project root in PowerShell. Use a fresh private directory. The first download needs internet. All generation and tests run locally afterward. Leave the game and other Python environments untouched.

```powershell
$voice = Join-Path $PWD '.local/voice'
$env:UV_CACHE_DIR = Join-Path $voice 'cache'
uv venv --python 3.12 "$voice/venv"
$py = Join-Path $voice 'venv/Scripts/python.exe'
uv pip install --python $py --only-binary :all: sherpa-onnx==2.0.4 sherpa-onnx-core==2.0.4 numpy==2.2.6
```

Use the following once in the same shell. The three downloads total about 416 MiB compressed. Only the Kokoro row is needed for the runtime. Keep all three for comparison. The archive hashes pin the tested releases. On a mismatch, stop and investigate. Do not extract into an existing model folder.

```powershell
@'
from hashlib import file_digest
from pathlib import Path
import tarfile
from urllib.request import urlretrieve

root = Path(".local/voice")
for tag, name, expected in [
    ("tts-models", "kokoro-multi-lang-v1_0", "554078e536e7f426be00f3bda601307dbc26b3baa3607af962abe61fe167c25c"),
    ("tts-models", "kitten-nano-en-v0_8-int8", "6fa5be852612ce761094ba74ee6123b4fc4acfefa79bf64dc63acae4a83af2fd"),
    ("asr-models", "sherpa-onnx-tiny-asr-zipformer-en-int8", "f14caa607a675f2e90251b2416630333e4fa08b2b2ce46093ddc4cdbee1ccdf1"),
]:
    archive = root / (name + ".tar.bz2")
    if not archive.exists():
        urlretrieve(f"https://github.com/k2-fsa/sherpa-onnx/releases/download/{tag}/{archive.name}", archive)
    with archive.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(archive.name)
    if (root / name).exists():
        raise FileExistsError(name)
    with tarfile.open(archive) as t:
        if not all((m.isdir() or m.isfile()) and Path(m.name).parts[0] == name for m in t):
            raise ValueError(name)
        t.extractall(root, filter="data")
'@ | & $py -
```

[Kitten](https://huggingface.co/KittenML/kitten-tts-nano-0.8-int8) and [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) include Apache 2.0 model licenses. The optional TinyASR archive includes GPLv3 terms. These downloads, lexicons, test recordings, weights and generated speech remain outside Git. Review distribution rights separately for any eventual voice or packaged asset. No real-person references are accepted. Use [the published voice mapping](https://k2-fsa.github.io/sherpa/onnx/tts/pretrained_models/kokoro.html) for these exact weights.

## Verify locally

```powershell
& $py test/dialogue.py
& $py test/voices.py kitten --score
& $py test/voices.py kokoro --score
```

Run normally with assertions enabled. Omit `--score` to skip recognition. The benchmark prints timings, output digests and aggregate errors. The recognizer may print resampling information. Stop if a model reports missing words or unknown tokens. With this build, specifying only the phonemizer data directory produced no audio. The explicit dictionary fixed generation. A separate test with an absent word showed the raw backend could silently omit it. The adapter checks the sentence first and falls back to the complete subtitle.

The CLI test uses a new temporary world and unique IDs. It verifies a GM decision, duplicate suppression, distinct voices, valid WAV headers, malformed input, a changed payload under the same ID, missing vocabulary, a missing model, process restart and a stalled worker. The stalled test substitutes a 12-second delay in a private copy. The real parent fell back in 4.17 seconds. Test WAVs are removed after validation. The local receipt database retains their IDs and fingerprints.

## Adapter contract

Run `& $py speech.py` with a trusted local producer writing one small JSON object per line on standard input. Close input to release the worker. Never pass arbitrary player or model output directly. The caller owns the subtitle and can display it immediately. It should queue at most one pending cue and never block the game thread. This is a development CLI with no network listener.

| Field | Required value |
| --- | --- |
| `id` | Unique lowercase ASCII cue key using letters, digits, hyphens and periods, 1–80 characters. Include campaign generation, recipient and sequence. No personal identifiers |
| `voice` | Kokoro presets `a` (3), `b` (13), `c` (6) and `d` (17). Keep the same preset per fictional speaker. The two-engine comparison still uses the original pair. |
| `text` | Approved single printable subtitle, 1–160 characters. Speech currently accepts simple English words, single spaces and basic sentence punctuation. Unrecognized names, contractions and digits retain text only |

Responses are line-delimited JSON. A `ready` response contains the original text, ID and a hash-based WAV basename under `.local/voice`. Only consume the file after receiving that response. Use a trusted path under the same root. A `subtitle` response carries the full text when synthesis is unavailable or the worker exceeds four seconds. A `duplicate` or `conflict` carries only the ID and status. An `invalid` record has no accepted ID. Treat storage failures, malformed responses or process exit as subtitle-only. Ignore stale results after stop or scene change.

SQLite reserves the ID and a content fingerprint before dispatch. A crash can leave a receipt without audio. That is intentional for optional speech. Do not infer playback or player acknowledgment from a receipt, regenerate a reward, or retry under a new ID without reconciling the event. WAV files contain the dialogue. Keep them local, remove them after consumption and retain the receipt database for the save generation. No speech is saved to a campaign or distributed by this prototype.

## Silent voice lab and hybrid delivery

Use [the private local rehearsal](../test/voice_lab.py) with Python 3.12 on Windows. It reads only fixed synthetic English prompts, uses one model at a time and creates a new ignored directory under `.local`. Run from a trusted checkout. Use one virtual environment per backend with its caches and temporary files under `.local`. No microphones, device playback, listener, account credentials or hosted synthesis. Prestage inputs deliberately, never accept user-supplied code, paths or speaker recordings. Keep even generated references and outputs private until approved.

* **Kokoro** uses the existing English setup above. The lab calls the renderer directly for callback timing. The command line adapter waits for the entire clip and enforces a four-second timeout.
* **Ming** uses the [MIT 0.5B release](https://github.com/inclusionAI/Ming-3.0-tts/tree/c88c023ea6ccc08fd1e7a1d289cb6246c21deff1) and [MIT dense checkpoint](https://huggingface.co/inclusionAI/Ming-3.0-tts-0.5B/tree/ffd36ab5764c39c7e5565dfed66a3aeeced58ab9). Use the upstream requirements.txt with PyTorch and torchaudio 2.6.0+cu124, numpy 1.26.4, psutil and scipy, binary wheels only. Use the reviewed source archive (SHA-256 `1f91400c58b70a685d0514f981c85b56d4be9dd67c2f624667113d1e16dcb6b8`) extracted as `.local/ming`. In ming_tts.py replace `trust_remote_code=True` with `trust_remote_code=False, local_files_only=True` and append one CRLF after the existing LF, UTF-8 without BOM. This matches the pinned PowerShell 7 Set-Content edit. Keep the rest of the tree byte-identical. Run with -B. The lab refuses bytecode writes before import and checks all pinned files, including any unexpected .pyc. If contaminated, use a clean extraction. In `.local/model` include LICENSE, all seven root JSON files, merges.txt, campplus.onnx and model.safetensors. No Python checkpoint code. The lab verifies both trees before model import, disables request logging, bypasses optional FST normalization and never loads pickled speaker embeddings.
* **Pocket** uses the [public non-cloning English CC BY 4.0 weights by Kyutai](https://huggingface.co/kyutai/pocket-tts-without-voice-cloning/tree/0fc18535ef60b43603130f82832a2b6dbbe6b04b/languages/english_2026-10) and its published usage restrictions. Stage only model.safetensors, tokenizer.json and embeddings/alba.safetensors flat under `.local/pmodel`. Use pocket-tts 4.0.1, torch 2.6.0+cpu, tokenizers 0.22.2, huggingface-hub 0.36.2, soundfile and psutil. Tokenizers 1.0.1 lacked get_vocab_size. The isolated offline hub must be empty so the upstream loader uses its public fallback. The lab rejects a clone-enabled model. The supplied preset is a diagnostic, never an assigned character. Load the exported state once per worker. Pocket 4.0.1 defaults to copy_state=True and deep-copies the template internally in _generate_audio_stream_short_text for each segment. The lab compares the template with an independent snapshot after every request including cancellation. Never re-encode a WAV per request.

```powershell
& .local/voice/venv/Scripts/python.exe -B -u test/voice_lab.py kokoro
& .local/venv/Scripts/python.exe -B -u test/voice_lab.py ming
& .local/pocket/Scripts/python.exe -B -u test/voice_lab.py pocket
```

### Selection and limits

The shared-only streaming adapter accepts a caller-owned stop event, a trusted current-audience check and a synchronous PCM sink. A new event is required per line. Serialize work because the generator is not thread safe. Recheck ownership before every chunk. On disconnect, withdrawal or generation change, set stop and flush any device queue separately. After any chunk, never restart speech on a second backend. The lab buffers only in memory, never plays sound. Test the eventual client path separately from accepted player event through rendering, transport, buffering, audibility and device stop.

The current cast stays on its approved preset table. A preset cannot substitute for a specifically designed voice. Retain one immutable reference, SHA-256, exact transcript, language, generator revision, seed, rights and approval per voice revision. Each lab manifest defaults to unapproved. Voice design creates the reference. Regular speech reuses it and its transcript. Emotion uses a separate structured task. Freeform with a reference is a discouraged negative control, never evidence of a supported combination. Speaker similarity uses the model's own CAMPPlus embedding as a screening proxy. Require a separate listening review and matched live references for all three voices before baking dialogue at scale.

[ZONOS3-Mini](https://github.com/Zyphra/ZONOS3-Mini/blob/9d9dfaae33f8b8303f22966e7b047fb976f261b2/servers/ggml/README.md) remains a candidate for an in-process streaming harness. The supplied native CLI writes a WAV. Its documented streaming server would open a listener. Neither path met this trial's streaming and isolation requirements together. Pocket's reference-capable model requires gated access. No gated download attempted.

Reserve [MOSS effects](https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0) and [multi-speaker production](https://huggingface.co/OpenMOSS-Team/MOSS-TTSD-v1.0) for a separate offline budget and rights review. The effects repository alone is about 11.2 GB. Repository size does not predict exact VRAM. No MOSS output or shared-reference behavior has been verified.

### Windows measurement, game closed

Three fixed English lines, two passes per CPU model and three synthetic Ming voices with two delivery passes each. Values are median / nearest-rank p95 (here the maximum). RTF divides elapsed time by clip duration. A chunk with a peak above 1% full scale is a signal proxy. No audio was played. These are small trials under varying desktop load, including some overlapping offline checks.

| Runtime | Warm first output s | Complete file s | RTF | Cold first complete s |
| --- | --- | --- | --- | --- |
| Kokoro CPU | 2.419 / 2.491 callback | 2.478 / 2.840 | 1.033 / 1.156 | 5.093 |
| Ming BF16 | complete file only | 9.573 / 11.282 | 3.024 / 3.193 | 38.322 first design, 28.794 separate cold reference-conditioned test |
| Pocket CPU preview | 0.123 / 0.126 PCM, 0.193 / 0.228 signal | 1.259 / 1.460 | 0.475 / 0.480 | 14.971 |

Cold times include initialization from the start of the script. Ming's design run includes file verification. The separate cold reuse run used already verified files. The three freeform stress cases are included in the Ming distribution. Excluding them gave 9.25 s median and 11.28 s p95. Cold Pocket signal arrived at 13.395 s. Keep a warm serial worker. Two simultaneous submissions queued behind one another finished at 1.33 and 2.55 s on Pocket, 10.36 and 18.81 s on Ming, 2.79 and 5.14 s on Kokoro. These queue probes used different subsets of the three lines. Stopping after the first Pocket chunk returned in 42 ms and the next line succeeded. A separate experimental Ming latent-step interrupt returned in 4 ms on one attempt. That required a private cancellation hook, gives no PCM stream and is not a guaranteed latency. Discarding a Kokoro result still left 2.91 s of CPU work in one queue trial.

TinyASR counted 0 edits across 168 Ming follow-up words and 51 reference words, 0/56 on Kokoro and 4/56 on Pocket. Both Pocket discrepancies split one plural into two tokens. No hard clipping detected. All 18 Ming clips ranked their own reference highest against all three with similarity 0.750–0.882 and minimum lead 0.171. This does not measure emotion accuracy, same-voice reproduction across engines or actual listener preference.

Peak working sets were about 630 MiB Kokoro, 960 MiB Pocket and 3,495 MiB Ming. The 10 GiB GPU had about 5.5 GiB free initially and 2.34 GiB free in one active sample. Ming reserved up to 3,130 MiB in PyTorch. Its 38% allocator ceiling excludes driver and other processes. Require at least 4,900 MiB free GPU and 7 GiB available RAM before starting the offline run. Keep an 8 GiB RAM reserve for other workloads when scheduling a separate bake. Do not assume that the game and an LLM fit concurrently. Neither ran.

The legacy multi-request dialogue rehearsal exceeded its 18-second harness limit on this desktop. Separate unprimed CLI calls returned subtitles at the four-second deadline. With a six-second preparation window, three different campaign presets generated in 1.09–1.70 s, each replayed byte-identically via an in-memory approved test asset on a new event, and rejected duplicate delivery. This tests asset ownership and selection only. Nothing has been accepted for a real character based on those synthetic approvals.

### Cold and preloaded regression

Two runs each in alternating order on the same machine and weights used the same fixed diagnostic sentence. The pre-change adapter at 2e4bf54 returned subtitles after 4.24 and 4.22 seconds. The PR 30 adapter at 28226d3 returned subtitles after 4.24 and 4.22 seconds too. These process times include startup and shutdown. The original unprimed CLI check still has its 18-second harness ceiling.

Call Synth.prepare() once before events. A private pipe handshake acknowledges successful model and vocabulary initialization within a separate 15-second setup budget. A failed setup closes the worker. The per-cue deadline remains four seconds. Run the separate silent fixed-input regression with `python -B test/dialogue.py --warm` in the Kokoro environment. Setup took 2.55 s, then the four voices rendered in 2.40, 2.04, 2.92 and 2.26 s. Keep the unprimed test separate.

A Pocket 4.0.1 repeat with exact state checks passed after cold generation, six warm lines, both queued requests, cancellation and the fresh line. Warm signal arrivals were 214, 201, 195, 190, 222 and 190 ms. Completions were 1346, 1281, 1427, 1332, 1168 and 1420 ms. The per-request state check runs after timing each line. The original table predates this verification pass.
