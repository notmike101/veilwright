"""GM-only offline scorebook. Reading it reveals campaign outcomes."""
import argparse
import json
from pathlib import Path
import sqlite3


# One decision per scene, with explicit outcomes for walking away.
BEATS = {
    "steps": ("launch", "ledger", "both", "bar", "neither"),
    "soundings": ("west", "east", "split", "skip"),
    "custody": ("lend", "steal", "fight", "leave"),
    "proof": ("show", "hide", "lost"),
    "pledge": ("homes", "archive", "beds", "none"),
    "return": ("brace", "dredge", "bypass"),
    "ascent": ("line", "climb", "signal", "skip"),
    "hearing": ("publish", "seal", "burn"),
    "refuge": ("move", "warn", "refuse"),
    "watch": ("crew", "shore", "divide", "abandon"),
    "descent": ("tow", "cut", "strand"),
    "mandate": ("assembly", "guild", "seize", "abstain"),
    "salvage": ("homes", "archive", "beds", "none"),
    "outlet": ("homes", "archive", "beds", "split", "breach"),
    "redress": ("shares", "return", "trust", "depart"),
}
CAST = ("nel", "iva", "orr", "fen")


def describe(history):
    """Rebuild from committed facts. These results are private, never a player recap."""
    choices = {}
    absent = set()
    seen = {"p1": [], "p2": []}
    for beat, choice, witness in history:
        if beat == "absent":
            absent.add(choice)
        else:
            choices[beat] = choice
        for player in seen:
            if witness in ("both", player):
                seen[player].append([beat, choice])
    index = len(choices)
    pending = tuple(BEATS)[index] if index < len(BEATS) else None
    result = dict(seq=len(history), day=min(3, index // 5 + 1), next=pending,
                  options=BEATS.get(pending, ()), facts=choices, witnesses=seen,
                  available=[npc for npc in CAST if npc not in absent])
    if "steps" in choices:
        result["launch"] = choices["steps"] in ("launch", "both", "bar")
        result["roll"] = choices["steps"] in ("ledger", "both", "bar")
        result["gate_held"] = choices["steps"] == "bar"
    if "pledge" in choices:
        result["return_card"] = "01b"
        result["guide"] = "nel" if "nel" not in absent and choices["custody"] == "lend" else "marks"
    if "hearing" in choices:
        result["evidence"] = ("public" if choices["hearing"] == "publish" else
                              "sealed" if choices["hearing"] == "seal" else "oral")
    if "outlet" in choices:
        lost = {"split": ["archive", "beds"], "breach": ["homes"]}.get(
            choices["outlet"], [choices["outlet"]])
        result["damaged"] = lost
        result["mitigated"] = [place for place in lost if choices["salvage"] == place]
        vow = choices["pledge"]
        result["vow"] = "none" if vow == "none" else "broken" if vow in lost else "kept"
        result["evacuation"] = ("clear" if "homes" not in lost or choices["refuge"] == "move"
                                else "partial" if choices["refuge"] == "warn" else "rescue")
        result["crew"] = {"tow": "quay", "cut": "shoal", "strand": "wreck"}[choices["descent"]]
    return result


def record(db, seq=None, beat=None, choice=None, witness=None):
    """Serialize operator decisions. A stale retry cannot overwrite a different history."""
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS decisions (seq INTEGER PRIMARY KEY, beat TEXT NOT NULL,"
                   " choice TEXT NOT NULL, witness TEXT NOT NULL)")
        rows = db.execute("SELECT seq,beat,choice,witness FROM decisions ORDER BY seq").fetchall()
        history = []
        for number, key, value, who in rows:
            append(history, number, key, value, who)
        if seq is not None:
            if 1 <= seq <= len(history) and history[seq-1] == (beat, choice, witness):
                return {"duplicate": seq}
            append(history, seq, beat, choice, witness)
            db.execute("INSERT INTO decisions VALUES (?,?,?,?)", (seq, beat, choice, witness))
        return describe(history)


def append(history, seq, beat, choice, witness):
    state = describe(history)
    if seq != len(history) + 1 or not state["next"] or witness not in ("p1", "p2", "both", "none"):
        raise ValueError("Check sequence, witnesses and closed state")
    if beat == "absent":
        if choice not in state["available"]:
            raise ValueError("Unknown or already absent")
    elif beat != state["next"] or choice not in state["options"]:
        raise ValueError("Check current scene and allowed results")
    history.append((beat, choice, witness))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record", nargs=4, metavar=("SEQ", "BEAT", "RESULT", "WITNESS"))
    args = cli.parse_args()
    private = Path(__file__).resolve().parents[1] / ".local"
    path = private / "campaign.sqlite"
    if any(p.is_symlink() or p.is_junction() for p in (private, path)):
        raise SystemExit("Use physical project storage")
    private.mkdir(exist_ok=True)
    db = sqlite3.connect(path)
    try:
        entry = args.record
        state = record(db, int(entry[0]), *entry[1:]) if entry else record(db)
        print(json.dumps(state, indent=2))
    finally:
        db.close()
