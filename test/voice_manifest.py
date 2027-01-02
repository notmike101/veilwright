"""Materialize three neutral paired auditions from already verified local renders."""
import hashlib
import io
import json
from pathlib import Path
import struct
import sys
import tempfile
import wave

from voice_lab import LINES, REF, ROOT, STYLES

MING = "ffd36ab5764c39c7e5565dfed66a3aeeced58ab9"
ZONOS = "8843977b1f3340c2bd8d7082692809ad5189e33c"
# Never pick a similar speaker if the reference changes. New takes need new review.
# Each row pins the reference, neutral design render and captured stream, in that order.
TAKES = (
    ("bell", 4500, "70f0c31c47f9b21635302379137313de1c3cba0d7520ee3958f8ae62a8556be2",
     "27743fa70e57f8aba25e5dcc143bd2ce0a53763841978e2f147c978755813e3b",
     "efcfd99b51a5486efb5c3d961ea816c2123e37989c921e1cf2b5923f3f9081d0"),
    ("lantern", 3200, "33dd09943a76fe8c44d9ba52fe9f39fb8c71affd9a63e5c69ce921059b986388",
     "e7755c56ac30ba7e9963ee7efa6b32cc4823ba1cad665fad340b3745985ad939",
     "69010abafbfa35466fc70d1fc278df353f74f5ada8491fd395c8eb394dd044da"),
    ("boat", 4500, "7ab84109bb5d5dca472169ef1ce53dd9de0a397514c176ada3f2e97b8de3de38",
     "446c411f06cfd16475dee9531f9f5e053ab2d25df3ba26e31f6d1557b79c12a2",
     "3818831fa7ae038b69bcc5e46e2ed6351f29b74eb8337f32318d919e736cff0d"),
)


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_take(path, expected, budget):
    with path.open("rb") as f:
        raw = f.read(1000000)
    if len(raw) >= 1000000 or sha(raw) != expected:
        raise ValueError("Unpinned take")
    with wave.open(io.BytesIO(raw)) as w:
        frames = w.getnframes()
        if ((w.getnchannels(), w.getsampwidth(), w.getframerate()) != (1, 2, 44100)
                or not 0 < frames*1000 <= budget*44100
                or len(w.readframes(frames)) != frames*2):
            raise ValueError("Invalid or over-budget take")
    return raw, dict(sha256=expected, frames=frames, duration_ms=round(1000*frames/44100))


def materialize(ming, zonos):
    assets, cues = {}, []
    for i, (cue, budget, ref, baked, live) in enumerate(TAKES):
        voice = f"ref{i}"
        meta = dict(voice=voice, sha256=ref, transcript=REF, language="en", generator=MING,
                    seed=735, origin="synthetic design", approved=False)
        if canonical(json.loads((ming/f"{voice}.json").read_text())) != canonical(meta):
            raise ValueError("Reference provenance mismatch")
        assets[ref], reference = read_take(ming/f"{voice}.wav", ref, 10000)
        assets[baked], fixed = read_take(ming/f"v{i}-0-{i}.wav", baked, budget)
        assets[live], capture = read_take(zonos/f"z{i}-{i}.wav", live, budget)
        identity = dict(reference=reference, slot=voice, design=STYLES[i], transcript=REF,
                        language="en", origin=meta["origin"], seed=735, model=MING,
                        source="c88c023ea6ccc08fd1e7a1d289cb6246c21deff1")
        cues.append(dict(cue=cue, text=LINES[i], window_ms=budget, identity=identity,
                         reference_id=sha(canonical(identity)), status="candidate",
                         baked=dict(fixed, model=MING, mode="TTS"),
                         stream_capture=dict(capture, model=ZONOS, mode="embedding", seed=735,
                                             source="9d9dfaae33f8b8303f22966e7b047fb976f261b2")))
    manifest = canonical(dict(version=1, format="mono-s16le-wav-44100", cues=cues))
    out = Path(tempfile.mkdtemp(prefix="audition-", dir=ROOT))
    for key, data in assets.items():
        path = out/f"{key}.wav"
        with path.open("xb") as f:
            f.write(data)
        if sha(path.read_bytes()) != key:
            raise ValueError("Readback failed")
    with (out/"manifest.json").open("xb") as f:
        f.write(manifest)
    if (out/"manifest.json").read_bytes() != manifest:
        raise ValueError("Manifest readback failed")
    return out, sha(manifest)


def shared_take(out, pin, cue, *, current, approved_voices, approved_takes):
    """Return reviewed fixed WAV bytes only. A stream capture is never a playback asset."""
    try:
        if current() is not True:
            return None
        raw = (out/"manifest.json").read_bytes()
        if sha(raw) != pin:
            return None
        row, = [r for r in json.loads(raw)["cues"] if r["cue"] == cue]
        voice = row["reference_id"]
        take = sha(canonical(row))
        if (voice not in approved_voices or take not in approved_takes
                or sha(canonical(row["identity"])) != voice):
            return None
        key = row["baked"]["sha256"]
        data, actual = read_take(out/f"{key}.wav", key, row["window_ms"])
        if (actual["frames"] != row["baked"]["frames"] or current() is not True
                or voice not in approved_voices or take not in approved_takes):
            return None
        return data
    except (KeyError, OSError, TypeError, ValueError, wave.Error, EOFError, struct.error):
        return None


if __name__ == "__main__":
    print(*materialize(Path(sys.argv[1]), Path(sys.argv[2])))
