"""Opt-in serial, shared-only ZONOS3 pipe. The sink receives mono float32 at 44.1 kHz."""
from contextlib import contextmanager, suppress
import hashlib
import io
import json
import os
import re
import struct
import subprocess
import threading
import wave

WEIGHTS = {
    "backbone-ptq": "66fceb6d73a8c30bde80249e4112bb308380ab7f3384fa11c8e4048115e4ceec",
    "spk-encoder": "9539f340b70be246005403b9c254732e180e85e0b3c57fb1973f0d6bc6c59bdc",
    "zac-keep2": "834e5b70b88294afc3c702a478487e0664dcc6b574c16fc6167d72444aabeafd",
}


def status(process):
    raw = process.stdout.read(4)
    if len(raw) != 4:
        raise RuntimeError("Worker closed before receipt")
    return struct.unpack("<i", raw)[0]


def stream_shared(process, voice, text, stop, current, emit):
    """One preloaded worker, one caller and a fresh stop event per approved shared line."""
    if (voice not in ("ref0", "ref1", "ref2") or not isinstance(text, str)
            or not 1 <= len(text) <= 160 or not text.isascii() or not text.isprintable()
            or not text.strip() or stop.is_set() or current() is not True):
        return "suppressed"
    import numpy as np

    stopped = False
    frames = 0
    try:
        process.stdin.write(bytes([int(voice[-1])]) + text.encode("ascii") + b"\n")
        process.stdin.flush()
        while True:
            n = status(process)
            if stopped:
                if n != -1:
                    raise RuntimeError("Missing cancellation acknowledgment")
                return "stale"
            if n == 0:
                if stop.is_set() or current() is not True:
                    return "stale"
                return "complete" if frames else "subtitle"
            frames += n
            if not 0 < n <= 44100 or frames > 441000:
                raise RuntimeError("Invalid chunk length")
            raw = process.stdout.read(4*n)
            if len(raw) != 4*n:
                raise RuntimeError("Truncated PCM")
            pcm = np.frombuffer(raw, dtype="<f4")
            if not np.isfinite(pcm).all():
                raise RuntimeError("Truncated or invalid PCM")
            if not stop.is_set() and current() is True:
                emit(pcm)
            else:
                stop.set()
            stopped = stop.is_set()
            process.stdin.write(b"X" if stopped else b"Y")
            process.stdin.flush()
    except BaseException:
        # An interrupted pipe cannot safely be reused for a different line.
        process.kill()
        raise
    finally:
        stop.set()


def _verify(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError("Worker or model digest mismatch")


def _references(folder, pin):
    """Bind each embedding to the exact reviewed manifest identity and WAV bytes."""
    import numpy as np

    raw = (folder/"manifest.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError("Manifest changed")
    rows = json.loads(raw)["cues"]
    slots, voices, seen = {}, [], set()
    if len(rows) != 3:
        raise ValueError("Expected three references")
    for index, row in enumerate(rows):
        identity = row["identity"]
        slot = f"ref{index}"
        canonical = json.dumps(identity, sort_keys=True, separators=(",", ":")).encode()
        key = hashlib.sha256(canonical).hexdigest()
        ref = identity["reference"]
        digest = ref["sha256"]
        if (identity["slot"] != slot or identity["origin"] != "synthetic design"
                or key != row["reference_id"] or digest in seen
                or not re.fullmatch("[0-9a-f]{64}", digest)):
            raise ValueError("Invalid reference identity")
        seen.add(digest)
        with (folder/(digest+".wav")).open("rb") as f:
            data = f.read(1000000)
        if len(data) == 1000000 or hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("Reference changed")
        with wave.open(io.BytesIO(data)) as wav:
            n = wav.getnframes()
            if ((wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (1, 2, 44100)
                    or n != ref["frames"] or not 44100 <= n <= 441000):
                raise ValueError("Invalid reference format")
            pcm = wav.readframes(n)
            if len(pcm) != 2*n:
                raise ValueError("Truncated reference")
        slots[key] = slot
        voices.append(struct.pack("<i", n) + (np.frombuffer(pcm, "<i2").astype("<f4") / 32768.0).tobytes())
    return slots, b"".join(voices)


class WarmSession:
    """One trusted director and one shared, nonblocking PCM sink per delivery."""

    def __init__(self, casting, approved_voices):
        self._casting = dict(casting)
        self._approved = approved_voices
        self._lock = threading.Lock()
        self._proc = None
        self._binding = None
        self._closed = threading.Event()

    @property
    def ready(self):
        proc = self._proc
        return not self.closed and proc is not None and proc.poll() is None and bool(self._slots)

    @property
    def closed(self):
        return self._closed.is_set()

    @property
    def cleanup_pending(self):
        return self.closed and self._proc is not None

    def _stop(self):
        self._closed.set()
        proc = self._proc
        if proc is not None:
            with suppress(OSError):
                if proc.poll() is None:
                    proc.kill()

    def close(self):
        """False means cleanup is unconfirmed. Retain this session for another close."""
        if not self._lock.acquire(blocking=False):
            # Interrupt a blocked read. Only the lock owner can close the pipes.
            self._stop()
            return False
        try:
            return self._reap()
        finally:
            self._lock.release()

    def _reap(self):
        self._stop()
        proc = self._proc
        if proc is None:
            return True
        try:
            proc.wait(timeout=2)
        except (subprocess.TimeoutExpired, OSError):
            return False
        finally:
            for pipe in (proc.stdin, proc.stdout):
                with suppress(OSError):
                    pipe.close()
        self._proc = None
        return True

    @contextmanager
    def _deadline(self, seconds):
        timer = threading.Timer(seconds, self._stop)
        timer.start()
        try:
            yield
        finally:
            timer.cancel()
            timer.join()

    def start(self, root, worker_sha, folder, pin):
        """Preflight local files, then bound worker preload independently from cues."""
        binding = (root, worker_sha, folder, pin)
        if self._binding is not None and self._binding != binding:
            self.close()
            return False
        with self._lock:
            if self.closed:
                return False
            if self._proc is not None:
                if self._binding == binding and self.ready:
                    return True
                self._reap()
                return False
            self._binding = binding
            self._slots = {}
            try:
                slots, data = _references(folder, pin)
                exe = root/"zonos-build/build/Release/vw_stream.exe"
                _verify(exe, worker_sha)
                for name, digest in WEIGHTS.items():
                    _verify(root/"gguf"/(name+".gguf"), digest)
                if self.closed:
                    return False
                self._proc = subprocess.Popen(
                    [exe], cwd=root/"gguf", stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL, env=dict(os.environ, SPK_THREADS="2",
                                                       ZAC_THREADS="2", OMP_NUM_THREADS="2"))
                with self._deadline(30):
                    self._proc.stdin.write(data)
                    self._proc.stdin.flush()
                    if status(self._proc) != 0:
                        raise RuntimeError("Preload failed")
                    self._slots = slots
                if self.ready:
                    return True
            except (OSError, RuntimeError, ValueError, TypeError, KeyError, ImportError, EOFError, wave.Error):
                pass
            self._reap()
            return False

    def deliver(self, role, text, *, current, emit, stop):
        """No waiting queue, substitution or retry. A caller can cancel via stop."""
        if self.closed:
            return "subtitle"
        if not self._lock.acquire(blocking=False):
            return "busy"
        sent = False
        try:
            if not self.ready:
                if self._proc is not None:
                    self._closed.set()
                return "subtitle"
            key = self._casting.get(role)
            if not isinstance(key, str) or key not in self._approved or key not in self._slots or emit is None:
                return "subtitle"

            def owned():
                return not self.closed and current() is True and key in self._approved

            def forward(chunk):
                nonlocal sent
                if stop.is_set() or not owned():
                    stop.set()
                    return
                sent = True
                emit(chunk)

            try:
                with self._deadline(4):
                    result = stream_shared(self._proc, self._slots[key], text, stop, owned, forward)
                if self.closed or result != "complete":
                    return "interrupted" if sent else "subtitle"
                return "stream"
            except Exception:
                self._closed.set()
                return "interrupted" if sent else "subtitle"
        finally:
            self._lock.release()
            if self.closed:
                self.close()
