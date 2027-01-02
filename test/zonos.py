"""Windows CPU-only ZONOS3 diagnostic. No sockets, sound device or client events."""
from contextlib import contextmanager
from time import perf_counter as clock
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import threading

import numpy as np
import psutil
import soundfile as sf
from voice_lab import ROOT, LINES, REF, digest
from zonos_pipe import status, stream_shared

WEIGHTS = {
    "backbone-ptq": "66fceb6d73a8c30bde80249e4112bb308380ab7f3384fa11c8e4048115e4ceec",
    "spk-encoder": "9539f340b70be246005403b9c254732e180e85e0b3c57fb1973f0d6bc6c59bdc",
    "zac-keep2": "834e5b70b88294afc3c702a478487e0664dcc6b574c16fc6167d72444aabeafd",
}


def inputs(directory):
    for name, sha in WEIGHTS.items():
        if digest(ROOT / "gguf" / (name+".gguf")) != sha:
            raise ValueError(name)
    seen = set()
    for i in range(3):
        path = directory / f"ref{i}.wav"
        meta = json.loads(path.with_suffix(".json").read_text())
        if (meta["voice"] != path.stem or meta["origin"] != "synthetic design"
                or meta["generator"] != "ffd36ab5764c39c7e5565dfed66a3aeeced58ab9"
                or meta["transcript"] != REF or meta["language"] != "en"
                or meta["sha256"] in seen or meta["sha256"] != digest(path)):
            raise ValueError("Reference manifest mismatch")
        seen.add(meta["sha256"])
        y, rate = sf.read(path, dtype="float32")
        if rate != 44100 or y.ndim != 1 or not 44100 <= len(y) <= 441000 or not np.isfinite(y).all():
            raise ValueError("Invalid reference PCM")
        yield struct.pack("<i", len(y)) + y.tobytes()


@contextmanager
def trial_watchdog(proc):
    expired = threading.Event()

    def expire():
        if proc.poll() is None:
            expired.set()
            proc.kill()

    timer = threading.Timer(300, expire)
    timer.start()
    try:
        yield
    finally:
        timer.cancel()
        timer.join()
        if proc.poll() is None:
            proc.kill()
        if expired.is_set():
            raise TimeoutError("ZONOS whole-trial watchdog expired after 300 s")


def timing(arrival, submitted, finished, frames):
    generation = finished - submitted
    return dict(queue_s=submitted-arrival, generation_s=generation,
                generation_rtf=generation*44100/frames)


def check_pipe():
    from io import BytesIO
    from unittest.mock import Mock, patch

    assert timing(1, 4, 6, 88200) == dict(queue_s=3, generation_s=2, generation_rtf=1)
    for timeout in (False, True):
        proc = Mock()
        proc.poll.return_value = None if timeout else 8
        with patch.object(threading, "Timer") as timer:
            try:
                with trial_watchdog(proc):
                    seconds, fire = timer.call_args.args
                    assert seconds == 300
                    if timeout:
                        fire()
                    proc.poll.return_value = 8
                    raise RuntimeError("Worker closed before receipt")
            except (TimeoutError, RuntimeError) as exc:
                assert isinstance(exc, TimeoutError if timeout else RuntimeError)
            timer.return_value.join.assert_called_once()
            assert proc.kill.call_count == int(timeout)

    frame = struct.pack("<if", 1, .25)
    chunks = []
    def exercise(data, visibility, voice="ref0"):
        pipe = Mock(stdin=BytesIO(), stdout=BytesIO(data))
        result = stream_shared(pipe, voice, "Fixed test.", threading.Event(),
                               iter(visibility).__next__, chunks.append)
        return result, pipe.stdin.getvalue()

    for flag in (False, None, 1):
        assert exercise(b"", [flag]) == ("suppressed", b"")
    assert exercise(b"", [True], "unknown") == ("suppressed", b"")
    result, sent = exercise(frame+frame+struct.pack("<i", -1), [True, True, False])
    assert result == "stale" and sent.endswith(b"YX") and len(chunks) == 1
    for data in (frame[:-1], struct.pack("<if", 1, float("nan")), struct.pack("<i", 44101)):
        try:
            exercise(data, [True])
        except RuntimeError:
            continue
        raise AssertionError("Invalid PCM accepted")
    assert len(chunks) == 1


def trial(directory):
    voices = list(inputs(directory))
    if psutil.virtual_memory().available < 7*2**30:
        raise RuntimeError("Insufficient RAM")
    out = Path(tempfile.mkdtemp(dir=ROOT, prefix="zonos-"))
    print(out)
    start = clock()
    threads = dict(SPK_THREADS=2, ZAC_THREADS=2, OMP_NUM_THREADS=2)
    env = dict(os.environ, **{k: str(v) for k, v in threads.items()})
    print(json.dumps(dict(threads=dict(backbone=3, **threads),
                          pair="serial, simulated simultaneous arrival")))
    with (out/"worker.log").open("wb") as log, subprocess.Popen(
            [ROOT/"zonos-build/build/Release/vw_stream.exe"], cwd=ROOT/"gguf", env=env, stderr=log,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        with trial_watchdog(proc):
            child = psutil.Process(proc.pid)
            proc.stdin.write(b"".join(voices))
            proc.stdin.flush()
            if status(proc) != 0:
                raise RuntimeError("Preload failed")
            print(json.dumps(dict(preload=clock()-start)))

            def run(name, role, index, arrival=None):
                chunks = []
                report = dict(id=name)
                stop = threading.Event()

                def receive(pcm):
                    dt = clock()-t
                    report.setdefault("first", dt)
                    if np.max(np.abs(pcm)) > .01:
                        report.setdefault("signal", dt)
                    if name == "cancel":
                        report["stop"] = clock()
                        stop.set()
                    else:
                        chunks.append(pcm)

                submitted = clock()
                t = submitted if arrival is None else arrival
                result = stream_shared(proc, f"ref{role}", LINES[index], stop, lambda: True, receive)
                finished = clock()
                if name == "cancel" and result == "stale" and not chunks:
                    print(json.dumps(dict(cancel=clock()-report["stop"])))
                    return
                if result != "complete" or len(chunks) < 2 or "signal" not in report:
                    raise RuntimeError("No usable stream")
                y = np.concatenate(chunks)
                sf.write(out/(name+".wav"), y, 44100)
                dt = clock()-t
                metrics = timing(submitted if name == "cold" else t, submitted, finished, len(y))
                print(json.dumps(dict(report, dt=dt, **metrics, chunks=len(chunks),
                                      peak=child.memory_info().peak_wset, clip=int((abs(y)>=1).sum()))))

            run("cold", 0, 0, start)
            for i in range(3):
                for voice in range(3):
                    run(f"z{voice}-{i}", voice, i)
            arrival = clock()
            run("pair0", 0, 0, arrival)
            run("pair1", 1, 1, arrival)
            run("cancel", 0, 0)
            run("fresh", 2, 2)
            proc.stdin.close()
            if proc.wait(timeout=5):
                raise RuntimeError("Worker failed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check_pipe()
    if sys.argv[1:] != ["--check"]:
        trial(Path(sys.argv[1]))
