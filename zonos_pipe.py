"""Opt-in serial, shared-only ZONOS3 pipe. The sink receives mono float32 at 44.1 kHz."""
import struct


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
