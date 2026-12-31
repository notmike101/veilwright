"""Build the two local-space static shells. No installed tools or game inputs."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from math import dist, prod
from tempfile import TemporaryDirectory
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

from bindings import WORK, uid
from convert import collada, convert, streams, verified_tool


def shell(boxes):
    """Partition only at existing planes, weld vertices, discard every internal face."""
    planes = [sorted({b[side][i] for b in boxes for side in ("min", "max")}) for i in range(3)]
    cells = set()
    for b in boxes:
        intervals = [range(p.index(lo), p.index(hi)) for p, lo, hi in zip(planes, b["min"], b["max"])]
        assert all(intervals), b
        cells.update(product(*intervals))
    points, faces = {}, []
    for xyz in sorted(cells):
        for i, sign in product(range(3), (-1, 1)):
            other = list(xyz)
            other[i] += sign
            if tuple(other) in cells:
                continue
            quad = []
            for u, v in [(0, 0), (1, 0), (1, 1), (0, 1)]:
                at = list(xyz)
                at[i] += sign > 0
                at[(i+1)%3] += u
                at[(i+2)%3] += v
                point = tuple(plane[k] for plane,k in zip(planes, at))
                quad.append(points.setdefault(point, len(points)))
            if sign < 0:
                quad.reverse()
            a,b,c,d = quad
            faces.extend([(a,b,c),(a,c,d)])
    edges = Counter((face[i-1], face[i]) for face in faces for i in range(3))
    assert all(n == 1 and edges[v,u] == 1 for (u,v),n in edges.items()), "Non-manifold shell"
    volume = sum(prod(p[k+1]-p[k] for p,k in zip(planes,t)) for t in cells)
    vertices = list(points)
    signed = 0
    for face in faces:
        (a,b,c),(d,e,f),(g,h,i) = (vertices[k] for k in face)
        signed += a*(e*i-f*h) + b*(f*g-d*i) + c*(d*h-e*g)
    assert volume > 0 and abs(volume-signed/6) < 1e-6
    return vertices, faces


def save(dest, name, boxes, root):
    vertices, faces = shell(boxes)
    obj = dest / (name+".obj")
    with obj.open("x", encoding="ascii", newline="\n") as f:
        f.write(f"# Y up, metres, keep pivot\no {name}\n")
        for x,y,z in vertices:
            f.write(f"v {x} {y} {z}\n")
        for a,b,c in faces:
            f.write(f"f {a+1} {b+1} {c+1}\n")
    lines = obj.read_text().splitlines()
    assert [tuple(map(float,s.split()[1:])) for s in lines if s.startswith("v ")] == vertices
    assert [tuple(int(i)-1 for i in s.split()[1:]) for s in lines if s.startswith("f ")] == faces
    # These axis-aligned triangles also travel through the existing Y-up GR2 path.
    corners = []
    for face in faces:
        a,b,c = (vertices[i] for i in face)
        u,v = [x-y for x,y in zip(b,a)], [x-y for x,y in zip(c,a)]
        normal = []
        for j,k in ((1,2),(2,0),(0,1)):
            cross = u[j]*v[k]-u[k]*v[j]
            normal.append((cross>0)-(cross<0))
        assert sum(map(abs,normal))==1
        for point,uv in zip((a,b,c),((.02,.02),(.18,.02),(.02,.22))):
            corners.append((*point,*normal,*uv))
    dae = dest/(name+".dae")
    dae.write_text(collada(name,corners,range(len(corners))),encoding="ascii",newline="\n")
    return dict(name=name, triangles=len(faces),
                boxIDs=[b["id"] for b in boxes],
                walkOn=name=="VW_Walk", root=root)


def prop_envelope(row):
    name = "VW_"+row["key"].title()
    corners = streams(ET.parse(WORK/"geometry"/(name+".dae")), name)["VERTEX"]
    x,y,z = row["at"]
    _,s,_,w = row["rotation"]
    cos,sin = 1-2*s*s,2*s*w
    points = [(x-24+cos*a+sin*c, max(y,y+b), z-24-sin*a+cos*c) for a,b,c in corners]
    return dict(id=row["key"], min=[round(min(axis),5) for axis in zip(*points)],
                max=[round(max(axis),5) for axis in zip(*points)])


def check_access(rows, walk, hard):
    """Both starts must share one reachable component with room to use each control."""
    cells = {}
    for i,j in product(range(-120,121),repeat=2):
        x,z = i/10,j/10
        cells[i,j] = max((b["max"][1] for b in walk if b["min"][0]<=x<=b["max"][0]
                          and b["min"][2]<=z<=b["max"][2]), default=0)
    for b in hard:
        x,_,z = b["min"]
        right,_,back = b["max"]
        for i,j in product(range(int(x*10)-4,int(right*10)+5),range(int(z*10)-4,int(back*10)+5)):
            if dist((i/10,j/10),(min(right,max(x,i/10)),min(back,max(z,j/10)))) < .35:
                cells.pop((i,j),None)
    targets = []
    starts = []
    for row in rows:
        if row["kind"]=="prop":
            continue
        x,y,z = row["at"]
        i,j = round(10*(x-24)),round(10*(z-24))
        if row["kind"]=="start":
            starts.append((i,j))
            continue
        radius = .58 if row["kind"]=="item" else .7
        if row["kind"]=="item":
            targets.append((row["key"], i,j,y))
        for a,b in product(range(i-7,i+8), range(j-7,j+8)):
            if dist((a,b),(i,j)) < radius*10:
                cells.pop((a,b),None)
    queue = [starts[0]]
    seen = set(queue)
    for i,j in queue:
        for step in ((i-1,j),(i+1,j),(i,j-1),(i,j+1)):
            if step not in seen and step in cells and abs(cells[step]-cells[i,j]) < .18:
                queue.append(step)
                seen.add(step)
    assert set(starts) <= seen and len(targets)==11
    assert not any(max(abs(i),abs(j)) == 120 for i,j in seen), "Open perimeter"
    # The rear stair must be reachable along its length, not just at the ends.
    assert all((51,j) in seen for j in range(-95,-42)), "Blocked return"
    for key,i,j,y in targets:
        assert any((a,b) in seen and abs(cells[a,b]-y)<.002 and dist((a,b),(i,j))<=10
                   for a,b in product(range(i-10,i+11),range(j-10,j+11))), key
    print("Shared approaches for four starts and eleven handles on a 10 cm grid")


def prepare(dest, tool):
    data = json.loads((WORK/"deck/bounds.json").read_text())
    plan = json.loads((WORK/"bindings-v2/manifest.json").read_text())
    walk = [b for b in data["boxes"] if not b["blocker"]]
    hard = [b for b in data["boxes"] if b["blocker"]]
    # Close the gap beneath the back lip. Never cap the opening in the wall.
    for box in walk:
        if box["id"] == "shelf":
            box["min"][1] = 0
    for box in hard:
        if box["kind"] in ("wall","pier") and box["min"][1] < .02:
            box["min"][1] = 0
    hard.extend(prop_envelope(r) for r in plan["placements"] if r["kind"]=="prop"
                and r["key"] in ("drum","model","stool","shoe"))
    assert (len(walk),len(hard)) == (27,26)
    for row in plan["placements"]:
        if row["kind"]=="prop":
            continue
        x,y,z = row["at"]
        p = (x-24,z-24)
        radius = .23 if row["kind"]=="item" else .35
        for b in hard:
            lo,hi = b["min"], b["max"]
            nearest = [max(lo[i], min(hi[i], t)) for i,t in zip((0,2),p)]
            assert dist(p,nearest) >= radius, (row["key"],b["id"])
    for x,y,blocked in [(0,1.9,False),(.30,1.9,True),(0,1.6,True),(0,2.2,True)]:
        assert any(all(a<=v<=b for a,v,b in zip(q["min"],(x,y,-4.15),q["max"])) for q in hard) == blocked
    check_access(plan["placements"],walk,hard)
    dest.mkdir()
    deck, = (m["root"] for m in plan["models"] if m["name"]=="VW_Deck")
    parts = [save(dest,"VW_Walk",walk,deck),save(dest,"VW_Barriers",hard,uid("root:barriers"))]
    with TemporaryDirectory(dir=dest) as temp:
        for part in parts:
            name = part["name"]
            convert(tool, dest, name, Path(temp), output=dest)
            part["hashes"] = {ext: sha256((dest/(name+"."+ext)).read_bytes()).hexdigest()
                              for ext in ("obj","dae","GR2")}
    info = dict(axes=data["axes"], unit=data["unit"], position=plan["centre"],
                parts=parts, placement=uid("prop:barriers"), boxes=walk+hard)
    (dest/"physics.json").write_text(json.dumps(info,indent=2)+"\n")
    print("Verified shells", [(p["name"],p["triangles"]) for p in parts])


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    dest = Path(sys.argv[1])
    if dest.resolve()!=dest or dest.parent.parent!=WORK or dest.name!="Cook":
        raise ValueError("Use a fresh Cook folder under the detached import")
    prepare(dest,verified_tool(Path(sys.argv[2])))
