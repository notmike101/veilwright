"""Write offline import assignments and working DDS maps. No installed data access."""
from hashlib import sha256
import json
from math import cos, sin, dist
from pathlib import Path
import re
import struct
from uuid import UUID, uuid5

from goals import LEVER_TEMPLATE

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]/".local"/"opening"
NAMESPACE = UUID("3b9b2db1-8faf-48b1-b0a8-33a2e359a301")
# Offset the operating handles from the action they govern, in east/north metres.
HANDLES = dict(apron="Call a halt", bank="Brace the bank", shelf="Signal from above",
               drum="Set the drum brake", fork="Splice the line", stage="Check the painted ring",
               catch="Check the hauling post", model="Work the model", wardrobe="Keep the bag closed",
               shoe="Call or confirm a hearing", send="Send the bag by courier")
OFFSETS = dict(apron=(0,-1.1),bank=(-.44,-.15),shelf=(.35,.27),drum=(1.58,.04),
               fork=(0,0),stage=(-2.3,0),catch=(0,.14),model=(-.06,1.19),
               wardrobe=(-.1,-1.68),shoe=(.16,2.02),send=(-2.65,-1.6))
CAST = dict(soloist="Soloist",dresser="Dresser",prompter="Prompter",hand="Hand",
            mask_west="West Mask",mask_east="East Mask",iri="Iri",sol="Sol")
FEMALE = "b17d9a3e-776b-4bc4-b77a-ea0d26590ba3"
MALE = "c58752b1-b22b-48b9-ab8c-5344a9d63bec"
STARTS = ("6c11859c-f71d-895a-39a5-309653ec0f48","747f2953-0c33-8fbc-2677-cb115c43d5e5",
          "3f8d185a-3574-86f5-25f9-dff321f2275c","2765215b-4822-8ec2-3adb-2856f1bc4b94")


def uid(key):
    return str(uuid5(NAMESPACE,key))


def manifest(block, bounds, goal):
    assert block["level"] == bounds["level"] == "VW_A_Open"
    assert bounds["axes"] == "east up south" and bounds["unit"] == "metre"
    markers, actors = block["markers"], block["actors"]
    assert actors.keys() == CAST.keys() | {"p1","p2"}
    assert [s["id"] for s in block["scenes"]] == ["A01","A02","A03","A04"]
    assert 'GameStarted("VW_A01", 1)' in goal
    keys = re.findall(r'DB_VW_Open_Key\("([0-9a-f-]+)", "([a-z]+)"\);',goal)
    assert sorted(keys) == sorted((uid("item:"+k),k) for k in OFFSETS)
    models, rows = [], []
    def place(group, key, template, pos, yaw=0, name="", instance=None):
        x,n,h = pos
        # Centre on the unshifted 64 m seed. Y-up world, north = -Z.
        at = [round(24+x,5),h,round(24-n,5)]
        assert all(1<at[i]<63 for i in (0,2)) and 0<=h<=2
        rows.append(dict(kind=group,key=key,template=template,at=at,
                         rotation=[0,round(sin(yaw/2),7),0,round(cos(yaw/2),7)],
                         label=name,id=instance or uid(group+":"+key)))

    for key in ("deck","drum","model","shoe","stool"):
        name = "VW_"+key.title()
        root = uid("root:"+key)
        models.append(dict(name=name,root=root,visual=uid("visual:"+key)))
        pos = [0,0,0] if key=="deck" else markers[key]
        place("prop",key,root,pos,{"model":3.14,"shoe":.46}.get(key,0))
    for key,(dx,dn) in OFFSETS.items():
        x,n,h = markers["wardrobe" if key in ("send","shoe") else key]
        place("item",key,LEVER_TEMPLATE.rsplit("_",1)[1],[x+dx,n+dn,h],
              3.14159 if n+dn>1 else 0,HANDLES[key])
    for key,label in CAST.items():
        actor = actors[key]
        pos = actor["at"]
        # A standing actor cannot be on a stool before collision and animation exist.
        if key=="soloist":
            pos=[.95,.4,.48]
        if key=="mask_west":
            pos=[7.86,-1.28,0]
        if key=="mask_east":
            pos=[9.23,-.89,0]
        if key=="hand":
            pos=[7.49,3.32,0]
        template = FEMALE if key in ("dresser","hand","mask_west","iri") else MALE
        place("actor",key,template,pos,actor["facing"],label)
    for i,instance in enumerate(STARTS):
        x,n,h=actors["p"+str(i%2+1)]["at"]
        place("start",str(i),"e1dd1fce-eb20-4824-b232-5a78344351b1",
              [x,n-2*(i//2),h],instance=instance)

    # Check the supporting surface and separate test actors, controls and starts.
    points=[]
    for row in rows:
        if row["kind"]=="prop" and row["key"]=="deck":
            continue
        x,h,z=row["at"]
        x,z=round(x-24,5),round(z-24,5)
        floor=max((b["max"][1] for b in bounds["boxes"]
                   if b["min"][0]<=x<=b["max"][0] and b["min"][2]<=z<=b["max"][2]),default=0)
        assert abs(h-floor)<.002, (row["key"],h,floor)
        for other,label in points:
            assert dist([x,z],other)>.85, (row["key"],label)
        points.append(([x,z],row["key"]))
    textures=dict(basecolor="BM",normalmap="NM",physicalmap="PM")
    maps=[dict(slot=slot,suffix=tag,id=uid("texture:"+tag)) for slot,tag in textures.items()]
    material=uid("material:workshop")
    ids=[r["id"] for r in rows+maps]+[material]+[m[k] for m in models for k in ("root","visual")]
    assert len(set(ids))==len(ids)==42
    return dict(level="VW_A01",design=block["level"],quest="Q1",centre=[24,0,24],
                material=material,maps=maps,models=models,placements=rows)


def textures(dest, geometry=WORK/"geometry"):
    from PIL import Image
    # Use the existing local Base_PBR working convention. Check channel order in editor.
    planes={}
    for source in ("Color","Normal","RMH"):
        with Image.open(geometry/f"VW_Workshop_{source}.png") as im:
            assert im.mode=="RGB" and im.size==(2560,2048)
            planes[source]=im.resize((1024,1024), Image.Resampling.LANCZOS).split()
    r,g,b=planes["Normal"]
    rough,metal,_=planes["RMH"]
    full=Image.new("L",r.size,255)
    for suffix,bands in (("BM",(*planes["Color"],full)),("NM",(full,g,b,r)),("PM",(metal,rough,full,full))):
        image=Image.merge("RGBA",bands)
        path=dest/f"VW_Workshop_{suffix}.dds"
        data=bytearray(b"DDS "+struct.pack("<31I",124,0x2100f,1024,1024,4096,0,11,*([0]*11),
                        32,65,0,32,255,65280,16711680,4278190080,0x401008,0,0,0,0))
        for power in range(10,-1,-1):
            side=2**power
            # Split to avoid treating packed normal X as premultiplied alpha.
            mip=Image.merge("RGBA",tuple(c.resize((side,side),Image.Resampling.BOX) for c in bands))
            data.extend(mip.tobytes())
        assert len(data)==5592532
        write(path,data)
        with Image.open(path) as check:
            assert check.size==image.size and check.tobytes()==image.tobytes()


def write(path, data):
    if not path.exists():
        with path.open("xb") as output:
            output.write(data)
    if path.read_bytes()!=data:
        raise ValueError(f"Different output at {path.name}, preserve it and use fresh scratch")


if __name__=="__main__":
    if not __debug__ or WORK.resolve()!=WORK:
        raise SystemExit("Use physical scratch with assertions enabled")
    dest=WORK/"bindings-v2"
    if dest.resolve()!=dest:
        raise SystemExit("Linked output")
    dest.mkdir(exist_ok=True)
    block=json.loads((HERE/"block.json").read_text())
    bounds=json.loads((WORK/"deck"/"bounds.json").read_text())
    goal=(WORK/"goals"/"VW_Opening.txt").read_text(encoding="utf8")
    plan=manifest(block,bounds,goal)
    textures(dest)
    raw=(json.dumps(plan,indent=2)+"\n").encode()
    write(dest/"manifest.json",raw)
    print(len(plan["placements"]),"placements, 42 identifiers, three DDS maps checked",sha256(raw).hexdigest())
