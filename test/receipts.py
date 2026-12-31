"""Exercise the evidence CLI on synthetic copies in a disposable project."""
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
from unittest.mock import patch

BASE = Path(__file__).absolute().parents[1]
sys.path.insert(0, str(BASE))
import receipts

if not __debug__:
    raise SystemExit("Run without optimization")

TOKEN = b"0123456789abcdef" * 2
REQUEST = b"VW1 lab " + TOKEN + b" 1 owner VW-E002 1"
A, B, F = (REQUEST + b" " + cue for cue in (b"A", b"B", b"F"))
STALE = A.replace(TOKEN, b"0" * 32)
GOOD = dict(request=REQUEST, reply=A, dispatch=A, client=A)
LABEL = "private_copy_99"
FAILURE = {"error": "invalid_or_conflicting_copy"}


def run(project, expected, *labels):
    cmd = [sys.executable, "-B", str(project / "receipts.py"), *labels]
    p = subprocess.run(cmd, capture_output=True, cwd=project, timeout=10)
    assert p.returncode == expected and not p.stderr
    assert not any(value in p.stdout for value in
                   (TOKEN, LABEL.encode(), b"VW-E002", b"owner", b"private", b"Traceback"))
    result = json.loads(p.stdout)
    if expected == 2:
        assert result == FAILURE
    else:
        assert set(result) == {"request", "reply", "dispatch", "client", "client_ui", "stage_hint"}
    return result


def exercise(project):
    shutil.copyfile(BASE / "receipts.py", project / "receipts.py")
    copies = project / ".local" / "receipts"
    folder = copies / LABEL
    folder.mkdir(parents=True)

    def case(expected, **records):
        for name in ("request", "reply", "dispatch", "client", "stage"):
            path = folder / (name + ".txt")
            if name in records:
                path.write_bytes(records[name])
            else:
                path.unlink(missing_ok=True)
        result = run(project, expected, LABEL)
        for key, value in records.items():
            assert (folder / (key + ".txt")).read_bytes() == value
        return result

    # Unrelated files must neither be opened nor contribute evidence.
    (folder / "arm.txt").write_bytes(b"private")
    (folder / "sent-private.txt").write_bytes(b"private")
    case(2)
    case(2, stage=b"shown")
    assert case(0, **GOOD, stage=b"ui") == {
        "request": "present", "reply": "present", "dispatch": "present",
        "client": "present", "client_ui": "reported", "stage_hint": "ui"}
    sturdy = {key: value.replace(b"E002 1", b"E002 0").replace(b" A", b" B")
              for key, value in GOOD.items()}
    assert case(0, **sturdy)["client_ui"] == "reported"
    assert case(1, request=REQUEST, reply=A, dispatch=F, client=F)["dispatch"] == "fallback"
    assert case(1, request=REQUEST, dispatch=F, client=F)["client_ui"] == "reported"
    assert case(1, dispatch=F, client=F)["dispatch"] == "unanchored_fallback"
    assert case(1, dispatch=A, client=A)["client_ui"] == "unknown"
    assert case(1, request=REQUEST, stage=b"shown")["client_ui"] == "unknown"
    for key in GOOD:
        rest = GOOD.copy()
        rest.pop(key)
        summary = case(1, **rest)
        assert summary[key] == "missing"
        assert summary["client_ui"] == ("reported" if key == "reply" else "unknown")
    for key in ("reply", "dispatch", "client"):
        stale = case(1, **(GOOD | {key: STALE}))
        assert stale[key] == "other_generation"
        assert stale["client_ui"] == ("reported" if key == "reply" else "unknown")
    for invalid in ({"client": B}, {"dispatch": B}, {"dispatch": F}, {"reply": F},
                    {"reply": A.replace(b"E002 1", b"E002 0")}, {"request": REQUEST.upper()},
                    {"reply": A + b"\n"}, {"dispatch": A + b"\0"}, {"client": A[:-1]},
                    {"client": b"private" * 500}, {"stage": b"private"}, {"stage": b"shown\n"}):
        case(2, **(GOOD | invalid))

    case(2, request=REQUEST, reply=A, client=B)
    case(2, dispatch=A, client=B)
    case(2, reply=A, client=F.replace(b"E002 1", b"E002 0"))
    case(2, request=REQUEST, dispatch=STALE, client=STALE[:-1] + b"B")
    assert case(1, reply=A, dispatch=F, client=F)["client_ui"] == "unknown"
    run(project, 2)
    run(project, 2, LABEL, "private")
    for name in ("../private", ".", "NUL", "C:private", r"\\private\share", "private.txt",
                 "private/name", "private" * 10, "not_copied", "--private"):
        run(project, 2, name)
    case(0, **GOOD)
    leaf = folder / "client.txt"
    leaf.unlink()
    leaf.mkdir()
    run(project, 2, LABEL)
    leaf.rmdir()
    # Windows junctions and other reparse points must fail before any read.
    original = Path.lstat
    for blocked in (copies.parent, copies, folder, leaf):
        def fake_stat(path):
            if path == blocked:
                return type("Entry", (), {
                    "st_file_attributes": stat.FILE_ATTRIBUTE_REPARSE_POINT,
                    "st_mode": stat.S_IFDIR if blocked != leaf else stat.S_IFREG,
                    "st_nlink": 1, "st_size": len(A)})()
            return original(path)

        with patch.object(receipts, "COPIES", copies), patch.object(Path, "lstat", fake_stat):
            try:
                receipts.inspect(LABEL)
            except ValueError:
                pass
            else:
                raise AssertionError("Accepted reparse point")

    # Also exercise multiple file names where the runner cannot create native links.
    try:
        receipts.check_entry(type("Alias", (), {"st_mode": stat.S_IFREG, "st_nlink": 2, "st_size": 1})())
    except ValueError:
        pass
    else:
        raise AssertionError("Accepted a file with multiple links")
    if os.name != "nt":
        os.link(folder / "dispatch.txt", leaf)
        run(project, 2, LABEL)
        leaf.unlink()
        leaf.symlink_to(folder / "dispatch.txt")
        run(project, 2, LABEL)
        (copies / "alias").symlink_to(folder, target_is_directory=True)
        run(project, 2, "alias")
    assert not (project / ".local" / "bridge").exists()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="evidence-") as scratch:
        exercise(Path(scratch))
    print("Synthetic receipt CLI passed correlation, fallback, privacy and file-boundary checks.")
