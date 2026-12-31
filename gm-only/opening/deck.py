"""GM only. Extract low-detail structural geometry and matching bank-grade boxes."""
import json
from math import radians, sin, cos
from pathlib import Path
import sys

import bpy

here = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(here))
import export
import props
import setwork
import quayside

out = here.parents[1] / ".local" / "opening" / "deck"
block = json.loads((here / "block.json").read_text(encoding="utf-8"))
markers = block["markers"]


def write(name, text):
    path = out / name
    if path.resolve() != path or (path.exists() and path.stat().st_nlink != 1):
        raise ValueError("Use physical project paths")
    out.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def blocked_views():
    """Trace from a point of interest towards six camera headings above bank grade."""
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    targets = [(0,-1,.72), (0,.45,.72), (.95,.4,2), (-.85,.34,2)]
    hits = []
    for pitch in range(40,76,5):
        p = radians(pitch)
        for yaw in (-20,0,20,160,180,200):
            a = radians(yaw)
            direction = (sin(a)*cos(p), cos(a)*cos(p), sin(p))
            for target in targets:
                result = bpy.context.scene.ray_cast(graph, target, direction, distance=15)
                if result[0]:
                    hits.append((target, pitch, yaw, result[4].name))
    print("Blocked deck views", len(hits), "of", len(targets)*8*6)
    return hits


def open_frame(spans):
    """Turn the two long ties into paired, knee-braced lifting jibs."""
    assert len(spans) == 2
    before = blocked_views()
    assert {hit[3] for hit in before} == {beam.name for beam in spans}, before
    for beam in spans:
        _, y, z = beam.location
        bpy.data.objects.remove(beam, do_unlink=True)
        for side in (-1,1):
            # The existing diagonal lands at |x| 2.76 under the new end binding.
            x = side*2.76
            props._box("Jib", "Walnut", side*3.54, y,z, 2.04,.25,.25, bevel=0)
            props._box("End band", "Iron", x,y,z, .13,.31,.31, bevel=0)
            props._box("End grain", "Flat cut", side*2.51,y,z, .025,.21,.21, bevel=0)
            for offset in (-.11,.11):
                props._box("Cheek", "Iron", x,y+offset,z-.255, .106,.04,.32, bevel=0)
            props._rod("Sheave","Oak", (x,y-.08,z-.39),(x,y+.08,z-.39), .17, n=12)
            props._rod("Pin","Brass", (x,y-.15,z-.39),(x,y+.15,z-.39), .057, n=8)
    after = blocked_views()
    assert not after, after


def check_slot():
    """Check both the visible and proxy openings within a centimetre of each edge."""
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    for x in (-.30,-.28,0,.28,.30):
        for z in (1.69,1.71,1.91,2.12,2.138):
            blocked = bpy.context.scene.ray_cast(graph, (x,5,z), (0,-1,0), distance=1.4)[0]
            assert blocked == (abs(x)>.29 or not 1.6995<z<2.1285), (x,z)


def benches():
    for s in (-1,1):
        for row in range(3):
            yield s*(6.2+.36*row), -5.1-2.1*row


def paving():
    """Staggered flagstones and drainage bands under the existing actors and controls."""
    from random import Random
    rng = Random(122)
    for x,y in benches():
        for d in (-.108,.108):
            props._box("Bench","Oak" if d>0 else "Walnut",x,y+d,.433,4.8,.21,.096,0)
        for offset in (-2.13,0,2.13):
            props._box("Foot","Soot",x+offset,y,.2,.151,.39,.4,0)
            props._box("Band","Iron",x+offset,y,.446,.088,.438,.086,0)
        # Laid out for spectators, leaving the centre aisle and side lanes open.
        cloth = "Peacock" if x < 0 else "Oxide"
        props._box("Fold",cloth,x+.94,y,.495,.71,.45,.025,0)
        props._box("Tail",cloth,x+.94,y-.225,.34,.71,.024,.33,0)
        props._box("Border","Hemp",x+.94,y-.24,.21,.71,.01,.042,0)
    for i in range(27):
        y = -11.7 + i*.9
        x = -12.15
        while x < 12.15:
            end = min(12.15, x+rng.uniform(1.2,2.35))
            if 12.15-end < .55:
                end = 12.15
            # Thin surface finish, with no new walk planes or full-height obstacles.
            props._box("Paver","Flint",(x+end)/2,y,.003,end-x-.015,.885,.006,0)
            x = end
    for s in (-1,1):
        for i in range(24):
            for x,y,w,d in ((11*s,i-11.5,.24,.99),(i-11.5,11*s,.99,.24)):
                props._box("Drain","Iron" if i%6==0 else "Soot",x,y,.008,w,d,.004,0)
        for j in range(18):
            props._box("Waymark","Brass" if j in (0,8,17) else "Oxide",
                       s*2.81,-3.6-j*.426,.008,.073,.39,.004,0)


def visual():
    """Take stock sizes from the detailed study, including the sloping handrails."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setwork.materials()
    setwork.deck()
    setwork.works(native=True)
    bpy.context.view_layer.update()
    finishes = {
        "bark":"Soot", "iron":"Iron", "cedar":"Walnut", "honey":"Oak",
        "elm":"Oak", "oak":"Flat cut", "stone":"Flint", "slate":"Flint", "gold":"Brass"
    }
    stock = []
    for obj in bpy.context.scene.objects:
        part = obj.name.partition(".")[0]
        x, y, z = obj.location
        if part == "Strut":
            # Keep structural beams, skip equipment and loose fittings.
            if not (abs(x) < 4.9 and z > 4.9 and obj.dimensions.x > .1
                    or 4.35 < x < 6 and y > 1 and obj.dimensions.x > .06):
                continue
        elif part == "gold":
            if not (abs(x) > 3.4 and y < 4):
                continue
        elif part not in {"Skirt", "Floor", "Support", "Stair", "Side stair", "Trestle",
                          "Strap", "Stone blind", "Pier", "Lamp sill", "Rise", "Riser",
                          "Shelf", "Descent"}:
            continue
        stock.append((part, finishes[obj.data.materials[0].name],
                      tuple(obj.location), tuple(obj.dimensions), tuple(obj.rotation_euler)))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    spans = []
    for part, paint, pos, size, rotation in stock:
        box = props._box(part, paint, *pos, *size, bevel=0)
        box.rotation_euler = rotation
        if part == "Strut" and size[2] > 9:
            spans.append(box)
        # A few feet and the last tread were buried in the render ground.
        for vertex in box.data.vertices:
            delta = vertex.co.copy()
            delta.rotate(box.rotation_euler)
            if delta.z + pos[2] < 0:
                delta.z = -pos[2]
                vertex.co = box.rotation_euler.to_matrix().transposed() @ delta
    # Standalone cut-down worktable. Keep the target height and the attendant's clearance.
    x, y, top = markers["shoe"]
    for i in range(5):
        props._box("Board", "Oak" if i%2 else "Flat cut", x, y+(i-2)*.264, top-.05,
                   1.14, .262, .1, bevel=0)
    for side in (-1, 1):
        props._box("Apron", "Walnut", x+side*.47, y, top-.165, .08, 1.16, .13, bevel=0)
        for end in (-1, 1):
            props._box("Leg", "Walnut", x+side*.47, y+end*.53, (top-.1)/2,
                       .11, .11, top-.1, bevel=0)
    open_frame(spans)
    paving()
    quayside.build()
    assert not blocked_views()
    return [(pos[0], pos[1], pos[2]+size[2]/2)
            for part, _, pos, size, _ in stock
            if part in {"Stair","Side stair","Rise","Shelf","Descent"}]


def collision():
    """Merge boards into tops and fill hidden undersides. Author in east, north, up."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    boxes = []

    def box(key, x1, x2, y1, y2, z1, z2, kind="walk"):
        assert x1 < x2 and y1 < y2 and 0 <= z1 < z2
        low, high = [x1,z1,-y2], [x2,z2,-y1]
        boxes.append(dict(id=key, kind=kind, blocker=kind!="walk", min=low, max=high,
                          centre=[(a+b)/2 for a,b in zip(low,high)],
                          size=[b-a for a,b in zip(low,high)]))
        props._box(key, "Flint", (x1+x2)/2, (y1+y2)/2, (z1+z2)/2,
                   x2-x1, y2-y1, z2-z1, bevel=0)

    for i,(x,y) in enumerate(benches()):
        box(f"bench{i}",x-2.4,x+2.4,y-.245,y+.22,0,.508,"bench")
    box("stage", -6,6,-2,4,0,.48)
    front = (-2,-2.4625,-2.9325,-3.4025)
    sides = (6,6.35,6.69,7.035)
    for j in range(3):
        z = .40-.13*j
        box(f"front{j}", -2.95,2.95,front[j+1],front[j],0,z)
        box(f"west{j}", -sides[j+1],-sides[j],-1.47,.35,0,z)
        box(f"east{j}", sides[j],sides[j+1],-1.47,.35,0,z)
    for j in range(7):
        box(f"rise{j}", 4.42,5.82,.882+.242*j,1.124+.242*j,.48,.581+.171*j)
    box("shelf", 4.335,5.945,2.576,4.5,.48,1.68)
    for j in range(9):
        box(f"down{j}", 4.37,5.91,4.5+.5*j,5+.5*j,0,.167*(9-j))
    # Visible handrails need a movement barrier on both sides of the return.
    for side, x in (("left",4.4),("right",5.88)):
        box(side+"Rail", x-.045,x+.045,4.45,8.955,0,1.88,"rail")
    # Match the inner faces of the masonry. Butt the ends into the full-width runs.
    for wall, a, b in (("west",-12.75,-12.15),("east",12.15,12.75)):
        box(wall+"Quay",a,b,-12.15,12.15,0,1.1,"perimeter")
    for wall, a, b in (("south",-12.75,-12.15),("north",12.15,12.75)):
        box(wall+"Quay",-12.75,12.75,a,b,0,1.1,"perimeter")
    for x, label in ((-4.13,"west"), (4.13,"east")):
        for y, end in ((1.65,"front"), (3.71,"back")):
            box(label+end, x-.155,x+.155,y-.155,y+.155,.46,5.92,"post")
    # Fill mortar seams and bound the two staggered courses on either side of the opening.
    box("lower", -3.16,3.31,3.955,4.345,.0035,1.6995,"wall")
    box("upper", -3.29,3.53,3.87,4.43,2.1285,3.07,"wall")
    box("left", -3.16,-.29,3.955,4.345,1.6995,2.1285,"wall")
    box("right", .29,3.16,3.955,4.345,1.6995,2.1285,"wall")
    box("pier", 2.67,3.11,4.44,5.93,.01,2.49,"pier")
    x, y, h = markers["shoe"]
    box("table", x-.57,x+.57,y-.66,y+.66,0,h,"table")
    for item in boxes:
        for bound in ("min", "max", "centre", "size"):
            item[bound] = [round(v,6) for v in item[bound]]
    return boxes


def save(name):
    check_slot()
    corners, indices = export.geometry()
    path = write(name+".dae", export.collada(name, corners, indices))
    size = 64 if name == "VW_Deck" else 25.5
    export.check(path, (size,5.92,size), len(indices)//3)
    for row in corners:
        u,v = row[6]*5,row[7]*4
        assert .049 < u%1 < .951 and .049 < v%1 < .951
    for i in range(0,len(indices),3):
        assert len({(int(corners[j][6]*5),int(corners[j][7]*4))
                    for j in indices[i:i+3]}) == 1
    axes = list(zip(*(p[:3] for p in corners)))
    return dict(min=[round(min(a),5) for a in axes], max=[round(max(a),5) for a in axes],
                triangles=len(indices)//3)


def check_route(boxes, treads):
    by_id = {b["id"]: b for b in boxes}
    assert len(boxes) == len(by_id) == 49
    assert sum(b["blocker"] for b in boxes) == 22

    def height(x,y):
        return max((b["max"][1] for b in boxes if b["min"][0]<=x<=b["max"][0]
                    and b["min"][2]<=-y<=b["max"][2]),default=0)

    assert len(treads) == 32
    for x,y,z in treads:
        assert abs(height(x,y)-z)<.001, (x,y,z)
    for label, (x,y,z) in markers.items():
        if label != "wardrobe":
            assert abs(height(x,y)-z)<.001, label
    for j in range(9):
        step = by_id[f"down{j}"]
        assert step["min"][2] == -5-.5*j and step["max"][2] == -4.5-.5*j
        h = step["max"][1]
        assert abs(round(4*h)/4-h) <= .089
    for s in (-1,1):
        for path in ([(s*.36,i/1000) for i in range(-4000,-999)],
                     [(s*i/1000,-.56) for i in range(5400,7301)],
                     [(5.14+s*.4,i/1000) for i in range(520,9500)]):
            levels = [height(*point) for point in path]
            assert max(abs(a-b) for a,b in zip(levels,levels[1:])) < .18
    assert height(-9.15,.38) == height(-8.1,-.3) == 0
    sol = block["actors"]["sol"]["at"]
    assert sol[0]+.44 < by_id["table"]["min"][0] and height(*sol[:2]) == sol[2]


if __name__ == "__main__":
    assert bpy.app.background and __debug__
    treads = visual()
    meshes = {"VW_Deck":save("VW_Deck")}
    boxes = collision()
    check_route(boxes, treads)
    meshes["VW_DeckCollision"] = save("VW_DeckCollision")
    assert meshes["VW_DeckCollision"]["triangles"] == 12*len(boxes)
    report = dict(level=block["level"], axes="east up south", unit="metre", origin=[0,0,0],
                  meshes=meshes, boxes=boxes)
    write("bounds.json", json.dumps(report, separators=(",",":"))+"\n")
    print(len(boxes), "collision boxes", meshes)
