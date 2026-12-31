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
