"""GM only. Extract low-detail structural geometry and matching bank-grade boxes."""
import json
from pathlib import Path
import sys

import bpy

here = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(here))
import export
import props
import setwork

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


def visual():
    """Take stock sizes from the detailed study, including the sloping handrails."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setwork.materials()
    setwork.deck()
    setwork.works()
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
                    or 4.4 < x < 6 and y > 1 and obj.dimensions.x > .06):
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
    for part, paint, pos, size, rotation in stock:
        box = props._box(part, paint, *pos, *size, bevel=0)
        box.rotation_euler = rotation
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
    return [(pos[0], pos[1], pos[2]+size[2]/2)
            for part, _, pos, size, _ in stock
            if part in {"Stair","Side stair","Rise","Shelf","Descent"}]


def collision():
    """Merge boards into tops and fill hidden undersides. Author in east, north, up."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    boxes = []

    def box(key, x1, x2, y1, y2, z1, z2):
        assert x1 < x2 and y1 < y2 and 0 <= z1 < z2
        boxes.append(dict(id=key, min=[x1,z1,-y2], max=[x2,z2,-y1]))
        props._box(key, "Flint", (x1+x2)/2, (y1+y2)/2, (z1+z2)/2,
                   x2-x1, y2-y1, z2-z1, bevel=0)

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
    box("shelf", 4.335,5.945,2.576,4.183,.48,1.68)
    for j in range(9):
        box(f"down{j}", 4.37,5.91,4.183+.287*j,min(6.764,4.47+.287*j),0,1.5175-.172*j)
    for x, label in ((-4.13,"west"), (4.13,"east")):
        for y, end in ((1.65,"front"), (3.71,"back")):
            box(label+end, x-.155,x+.155,y-.155,y+.155,.48,5.92)
    # Four blocks keep the central sound slot open. The stone feet hide inside the stage.
    box("lower", -3.16,3.16,3.955,4.345,0,1.704)
    box("upper", -3.16,3.16,3.955,4.345,2.125,3.07)
    box("left", -3.16,-.285,3.955,4.345,1.704,2.125)
    box("right", .285,3.16,3.955,4.345,1.704,2.125)
    box("pier", 2.67,3.11,4.44,5.93,0,2.49)
    x, y, h = markers["shoe"]
    box("table", x-.57,x+.57,y-.66,y+.66,0,h)
    for item in boxes:
        for bound in ("min", "max"):
            item[bound] = [round(v,5) for v in item[bound]]
    return boxes


def save(name):
    bpy.context.view_layer.update()
    corners, indices = export.geometry()
    path = write(name+".dae", export.collada(name, corners, indices))
    export.check(path, (15.705,5.92,10.1665), len(indices)//3)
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
    assert len(boxes) == len(by_id)

    def height(x,y):
        return max((b["max"][1] for b in boxes if b["min"][0]<=x<=b["max"][0]
                    and b["min"][2]<=-y<=b["max"][2]),default=0)

    assert len(treads) == 32
    for x,y,z in treads:
        assert abs(height(x,y)-z)<.001, (x,y,z)
    for label, (x,y,z) in markers.items():
        if label != "wardrobe":
            assert abs(height(x,y)-z)<.001, label
    for s in (-1,1):
        for path in ([(s*.36,i/1000) for i in range(-4000,-999)],
                     [(s*i/1000,-.56) for i in range(5400,7301)],
                     [(5.14+s*.4,i/1000) for i in range(520,7150)]):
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
