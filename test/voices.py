"""Run with the private CPU models installed. No playback or transcript output."""
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from speech import ROOT, MODELS, load_model, render

LINES = [
    "The first box is empty. Please check the second box.",
    "Move the blue chair. Leave enough room for another guest.",
    "Please count the red blocks. Write the sum on the board.",
    "The train leaves at noon. Meet me by the ticket office.",
    "Close the window. Keep the back door closed.",
]


def distance(a, b):
    row = list(range(len(b) + 1))
    for word in a:
        result = [row[0] + 1]
        for i, other in enumerate(b):
            result.append(min(result[-1] + 1, row[i + 1] + 1, row[i] + (word != other)))
        row = result
    return row[-1]


def benchmark(engine):
    start = time.perf_counter()
    model = load_model(engine)
    load = time.perf_counter() - start
    durations = []
    firsts = []
    lengths = []
    clips = []
    cpu = time.process_time()
    wall = time.perf_counter()
    for sid in MODELS[engine][2]:
        for line in LINES:
            rate, pcm, first, elapsed = render(model, sid, line)
            clips.append((rate, pcm, line))
            durations.append(elapsed)
            firsts.append(first)
            lengths.append(len(pcm) / (2 * rate))
    cores = (time.process_time() - cpu) / (time.perf_counter() - wall)
    assert all(firsts) and all(clips[i][1] != clips[i + len(LINES)][1] for i in range(len(LINES)))
    for i in (0, len(LINES)):
        print(json.dumps(dict(sid=MODELS[engine][2][i // len(LINES)],
                              seconds=round(sum(lengths[i:i + len(LINES)]), 2),
                              digest=hashlib.sha256(b"".join(c[1] for c in clips[i:i + len(LINES)])).hexdigest())))
    print(json.dumps(dict(engine=engine, load=round(load, 3), cold=round(durations[0], 3),
                          first=round(statistics.median(firsts[1:]), 3),
                          full=round(statistics.median(durations[1:]), 3),
                          max_warm=round(max(durations[1:]), 3),
                          seconds=round(sum(lengths), 2), cpu_cores=round(cores, 2),
                          rtf=round(sum(durations[1:]) / sum(lengths[1:]), 3))), flush=True)
    if sys.platform == "win32":
        peak = subprocess.check_output(["powershell.exe", "-NoProfile", "-Command",
                                        f"(Get-Process -Id {os.getpid()}).PeakWorkingSet64"])
        print(json.dumps(dict(peak_mib=round(int(peak) / 2**20, 1))))
    if "--score" in sys.argv:
        score(clips)


def score(clips):
    import numpy as np
    import sherpa_onnx as s

    root = ROOT / "sherpa-onnx-tiny-asr-zipformer-en-int8"
    files = {p: str(root / f"{p}.int8.onnx") for p in ("encoder", "decoder", "joiner")}
    recognizer = s.OfflineRecognizer.from_transducer(**files, tokens=str(root / "tokens.txt"), num_threads=2)
    for part in (clips[:len(LINES)], clips[len(LINES):]):
        errors = words = 0
        for rate, pcm, line in part:
            stream = recognizer.create_stream()
            stream.accept_waveform(rate, np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768)
            recognizer.decode_stream(stream)
            expected = line.lower().replace(".", "").split()
            errors += distance(expected, stream.result.text.lower().replace(".", "").split())
            words += len(expected)
        print(json.dumps(dict(errors=errors, words=words)))


if __name__ == "__main__":
    assert distance("one two three".split(), "one three".split()) == 1
    benchmark(sys.argv[1])
