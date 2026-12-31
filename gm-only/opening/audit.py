"""Offline package checks. Optionally collect clean previews after a local render."""
import argparse
from array import array
from hashlib import sha256
from io import BytesIO
import json
from math import isfinite
from pathlib import Path
import re
from struct import unpack
import sys
import wave
from zlib import crc32

from foley import RATE, sound

HERE = Path(__file__).resolve().parent
SCENE = HERE.parents[1] / ".local" / "opening"


def png(raw, size):
    # Preserve rendered pixels and colour chunks, never camera paths or Blender session metadata.
    assert raw[:8] == b"\x89PNG\r\n\x1a\n" and unpack(">II",raw[16:24]) == size
    clean = bytearray(raw[:8])
    index=8
    while index < len(raw):
        end=index+12+int.from_bytes(raw[index:index+4],"big")
        kind=raw[index+4:index+8]
        assert end <= len(raw) and crc32(raw[index+4:end-4]) == int.from_bytes(raw[end-4:end],"big")
        if kind in {b"IHDR",b"IDAT",b"IEND",b"sRGB",b"gAMA",b"cHRM",b"pHYs",b"oFFs"}:
            clean.extend(raw[index:end])
        else:
            assert kind in (b"eXIf",b"iTXt",b"zTXt",b"tEXt"),kind
        index=end
    assert clean[-8:-4]==b"IEND"
    return bytes(clean)


def check(collect):
    block=json.loads((HERE/"block.json").read_text(encoding="utf8"))
    actors=block["actors"]
    places=block["markers"]
    assert len(actors)==10 and len(places)==12
    for xyz in [*places.values(), *(a["at"] for a in actors.values())]:
        assert len(xyz)==3 and all(type(v) in (float,int) and isfinite(v) for v in xyz)
        assert abs(xyz[0])<=11 and -7<=xyz[1]<=8 and 0<=xyz[2]<=2
    edges=set()
    for a,b,kind in block["links"]:
        pair=frozenset((a,b))
        assert pair<=places.keys() and len(pair)==2 and kind and pair not in edges
        edges.add(pair)
    reached={"apron"}
    while True:
        before=len(reached)
        for pair in edges:
            if pair & reached:
                reached |= pair
        if len(reached)==before:
            break
    # The shoe is a tabletop target directly above the wardrobe stop, never a walkable surface.
    assert reached == places.keys() - {"shoe"}
    assert places["shoe"][:2] == places["wardrobe"][:2] and places["shoe"][2] > places["wardrobe"][2]
    assert {a for s in block["scenes"] for a in s["actors"]} | {"p1","p2"} == actors.keys()
    assert {k for s in block["scenes"] for k in s["markers"]} == places.keys()
    effects={fx for s in block["scenes"] for fx in s["fx"]}
    assert effects == {"canvas","ceramic","wood","tin","pawl"}
    frames=0
    for fx in effects:
        raw=(HERE/"fx"/f"{fx}.wav").read_bytes()
        assert raw==sound(fx)
        with wave.open(BytesIO(raw),"rb") as clip:
            assert (clip.getnchannels(),clip.getsampwidth(),clip.getframerate())==(1,2,RATE)
            samples=array("h",clip.readframes(clip.getnframes()))
            if sys.byteorder!="little":
                samples.byteswap()
            assert max(map(abs,samples))==20600 and samples[0]==samples[-1]==0
            frames+=len(samples)
    views={"house","lane","reverse","table","cast","plan","fallen","workshop","site"}
    assert {s["shot"] for s in block["scenes"]}<=views
    signatures=set()
    for name in sorted(views):
        size=(1920,1200) if name in ("house","fallen") else (1344,840)
        source=SCENE/f"{name}.png"
        if name=="workshop":
            source=SCENE/"geometry"/"VW_Workshop_Preview.png"
            size=(1600,1150)
        if name=="site":
            source=SCENE/"geometry"/"VW_Site.png"
            size=(1440,1080)
        target=HERE/"views"/f"{name}.png"
        if collect:
            target.parent.mkdir(exist_ok=True)
            cleaned=png(source.read_bytes(),size)
            if not target.exists():
                with target.open("xb") as f:
                    f.write(cleaned)
            assert target.read_bytes()==cleaned, "Review existing preview before changing it"
        raw=target.read_bytes()
        assert png(raw,size)==raw
        signatures.add(sha256(raw).digest())
    assert len(signatures)==len(views)
    raw=(HERE/"props.png").read_bytes()
    assert png(raw,(1920,1380))==raw
    for path in HERE.glob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)",path.read_text(encoding="utf8")):
            target=(HERE/link.split("#")[0]).resolve()
            assert target.is_relative_to(HERE.parents[1]) and target.is_file(),link
    print(f"{len(reached)} route marks + 1 interaction target, {len(edges)} abstract links, {len(actors)} positions, "
          f"{len(signatures)+1} previews, {frames/RATE:.2f}s of offline effects.")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--collect",action="store_true")
    check(cli.parse_args().collect)
