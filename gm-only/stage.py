"""GM only. Stage two alternate scene cards from the private, verified preparation fixture."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
private = root / ".local"
tool, before, clear, storm = (Path(arg).resolve(strict=True) for arg in sys.argv[1:])
if private.is_symlink() or private.is_junction() or not all(
    p.is_relative_to(private) and p.is_dir() for p in (before, clear, storm)
):
    raise ValueError("Use physical private snapshots below .local")
work = Path(tempfile.mkdtemp(dir=private, prefix="cards-"))
subprocess.run(["node", root / "probe.mjs", tool, before, clear, storm],
               cwd=work, check=True, timeout=40, stdout=subprocess.DEVNULL)


def convert(source, destination):
    subprocess.run([tool, "-g", "dos2de", "-a", "convert-resource", "-s", source, "-d", destination],
                   cwd=work, check=True, timeout=10, stdout=subprocess.DEVNULL)
    if not 0 < destination.stat().st_size <= 8 * 1024 * 1024:
        raise ValueError("Unexpected scene size")
    return destination.read_text(encoding="utf-8-sig") if destination.suffix != ".lsf" else None


for card, source, old, title in (
    ("01", clear / "GMScenes.lsf", "New Level", "The Witness Steps"),
    ("01b", work / ".local/GMScenes.lsf", "Veilwright Storm", "The Steps at High Water"),
):
    out = work / card
    out.mkdir()
    expected = json.loads(convert(source, out / "before.lsj"))
    scene = expected["save"]["regions"]["GameMasterScenes"]["GameMasterScene"][0]
    xml = convert(source, out / "before.lsx")
    key = f'id="GameMasterSceneName" type="30" value="{old}"'
    if xml.count(key) != 1 or scene["GameMasterSceneName"]["value"] != old:
        raise ValueError("Unexpected source card")
    scene["GameMasterSceneName"]["value"] = title
    edited = out / "card.lsx"
    edited.write_text(xml.replace(key, key.replace(old, title)), encoding="utf-8")
    candidate = out / "candidate.lsf"
    convert(edited, candidate)
    if json.loads(convert(candidate, out / "result.lsj")) != expected:
        raise ValueError("Card readback failed")
    candidate.rename(out / "GMScenes.lsf")
print(f"Two detached cards verified under .local/{work.name}. No deployment.")
