"""Read one isolated copy of the local bridge evidence. Never arm a worker."""
import json
from pathlib import Path
import re
import stat
import sys

COPIES = Path(__file__).absolute().parent / ".local" / "receipts"
REQUEST = rb"VW1 lab [0-9a-f]{32} 1 owner VW-E002 [01]"
PATTERNS = {
    "request": REQUEST,
    "reply": REQUEST + rb" [AB]",
    "dispatch": REQUEST + rb" [ABF]",
    "client": REQUEST + rb" [ABF]",
}
STAGES = {
    b"loaded", b"sender", b"frame", b"state", b"manager", b"split", b"empty",
    b"lookup", b"character", b"target", b"owner", b"sequence", b"ready", b"ui", b"shown",
}


def check_entry(info, directory=False):
    if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError
    if directory:
        if not stat.S_ISDIR(info.st_mode):
            raise ValueError
    elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 128:
        raise ValueError


def read_copy(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    check_entry(info)
    with path.open("rb") as stream:
        value = stream.read(129)
    if len(value) != info.st_size:
        raise ValueError
    return value


def inspect(label):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,47}", label) or re.fullmatch(
            r"CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9]", label, re.I):
        raise ValueError
    folder = COPIES / label
    for part in (*reversed(folder.parents), folder):
        check_entry(part.lstat(), directory=True)

    records = {}
    for key, pattern in PATTERNS.items():
        value = read_copy(folder / (key + ".txt"))
        if value is not None and not re.fullmatch(pattern, value):
            raise ValueError
        records[key] = value
    stage = read_copy(folder / "stage.txt")
    if stage is not None and stage not in STAGES:
        raise ValueError
    if not any(records.values()):
        raise ValueError

    request = records["request"]
    summary = {"request": "present" if request else "missing",
               "stage_hint": "absent" if stage is None else stage.decode("ascii"),
               "client_ui": "unknown"}
    # A failed request write can still cause a host fallback. Without a request,
    # none of the surviving records identifies the intended attempt.
    for key in ("reply", "dispatch", "client"):
        frame = records[key]
        if frame is None:
            summary[key] = "missing"
        elif request is None:
            summary[key] = "unanchored_fallback" if frame.endswith(b" F") else "unanchored"
        elif frame.split()[2] != request.split()[2]:
            summary[key] = "other_generation"
        elif frame[:-2] != request:
            raise ValueError
        else:
            summary[key] = "fallback" if frame.endswith(b" F") else "present"

    # Compare surviving records even when their matching request is absent.
    for first, second in (("reply", "dispatch"), ("reply", "client"), ("dispatch", "client")):
        a, b = records[first], records[second]
        if a and b and a.split()[2] == b.split()[2] and a != b:
            if first != "reply" or a[:-2] != b[:-2] or not b.endswith(b" F"):
                raise ValueError
    if summary["dispatch"] in ("present", "fallback") and summary["client"] in ("present", "fallback"):
        summary["client_ui"] = "reported"
    complete = (summary["reply"] == summary["dispatch"] == "present"
                and summary["client_ui"] == "reported")
    return summary, 0 if complete else 1


if __name__ == "__main__":
    try:
        label, = sys.argv[1:]
        report, status = inspect(label)
    except (OSError, ValueError):
        report, status = {"error": "invalid_or_conflicting_copy"}, 2
    print(json.dumps(report, sort_keys=True))
    sys.exit(status)
