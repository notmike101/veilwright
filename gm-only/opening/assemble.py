"""Build the offline set and render a selected view. Run from the project root."""
from pathlib import Path
from math import sin
import json
import sys
import bpy
from mathutils import Vector

assert bpy.app.background
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
sys.dont_write_bytecode = True
import props
import setwork
import terrain

bpy.ops.wm.read_factory_settings(use_empty=True)
data = json.loads((here / "block.json").read_text(encoding="utf-8"))
out = here.parents[1] / ".local" / "opening"
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
view = args[0] if args else "house"
if view == "suite":
    view="house"
draft = "draft" in args
views = {
    "house": ((16,-25,20), (0,.3,1.3), 31),
    "lane": ((22,-2,15), (6.25,2,1.18), 11),
    "reverse": ((-6,19,13), (-1.2,5.2,1.38), 11),
    "table": ((-5,-.38,3.12), (-8.39,1.19,1.12), 3.45),
    "plan": ((0,-.01,30), (0,0,0), 30),
    "cast": ((2,-6,2.84),(0,.45,1.92), 5.65)
}
views["fallen"] = views["house"]
eye,focus,scale = views[view]


def group(name, build, location, angle=0):
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[name]
    build()
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection
    anchor = bpy.data.objects.new("Root_" + name, None)
    scene.collection.objects.link(anchor)
    for ob in list(collection.objects):
        if not ob.parent:
            ob.parent = anchor
    anchor.location = location
    anchor.rotation_euler.z = angle


def aim(obj, point):
    obj.rotation_euler = (Vector(point)-obj.location).to_track_quat("-Z","Y").to_euler()


group("Shore", terrain.build,(0,0,0))
group("PlayersHouse",setwork.build,(0,0,0))
for name in ("drum","shoe","model","stool"):
    group(name,getattr(props,name),data["markers"][name],{"model":3.14,"shoe":.46}.get(name,0))
import players
for name,spec in data["actors"].items():
    group(name,lambda:players.build(spec["look"]),spec["at"],spec["facing"])
for name,pos in data["markers"].items():
    obj = setwork.put("VW_" + name,None,pos)
    obj.empty_display_type = "CIRCLE"
    obj.empty_display_size = .31
    obj["binding"] = name
camera = bpy.data.cameras.new("Survey")
camera.type = "ORTHO"
camera.ortho_scale = scale
scene.camera = setwork.put("Survey",camera,eye)
aim(scene.camera,focus)
scene.world = bpy.data.worlds.new("Dawn")
scene.world.color = (.26,.36,.54)
sun = bpy.data.lights.new("Dawn","SUN")
sun.energy=4.0
sun.angle=.13
sun.color=(1,.738,.455)
aim(setwork.put("Dawn",sun,(-9,-6,10)),(0,0,0))
for pos, color, power, size in [
        ((5,-10,10),(.67,.84,1),1500,9),((-2,6,9),(1,.68,.29),1400,7)]:
    light=bpy.data.lights.new("Skylight","AREA")
    light.shape="DISK"
    light.energy=power
    light.size=size
    light.color=color
    aim(setwork.put("Sky",light,pos),(0,1,1))
scene.render.engine="CYCLES"
scene.cycles.samples=5 if draft else 16
scene.cycles.max_bounces=4
scene.cycles.use_denoising=True
scene.cycles.seed=41
scene.view_settings.view_transform="AgX"
scene.view_settings.look="AgX - Medium High Contrast"
scene.render.resolution_percentage=100
scene.render.resolution_x=960 if draft else 1920
scene.render.resolution_y=600 if draft else 1200
scene.render.image_settings.file_format="PNG"
scene.render.image_settings.color_mode="RGB"
scene.render.filepath=str(out / f"{view}.png")
scene.render.use_stamp=False
bpy.context.view_layer.update()
# The rear station must be blind to the apron. Also sample the stage deck and both routes.
graph = bpy.context.evaluated_depsgraph_get()
for x,y,height in ((0,-1,.48),(5.1,3.52,1.68),(7.65,-1.48,0),(-1.65,-4,0)):
    ok, loc, *_ = scene.ray_cast(graph, (x,y,height+.18), (0,0,-1), distance=.31)
    assert ok and abs(loc.z-height) < .09, (x,y,height,loc)
hit = scene.ray_cast(graph, (.4,5.43,1.6), (0,-1,0), distance=9)
assert hit[0] and hit[4].name.startswith("Stone blind"), hit[4]
print("Surface samples and blocked sightline passed")
print("Assembly", len(scene.objects), "objects", sum(len(o.data.polygons) for o in scene.objects if o.type=="MESH"), "base faces")
if "save" in args:
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"opening.blend"),compress=True)
def after_missed_catch():
    # Fixed, synthetic, validated choices. No live or player-controlled data.
    import rehearse
    state = rehearse.start()
    moves = [("parts","watch","watch"), ("lift","below","below")] + [("drop","wait","wait")]*3
    for seq,turn in enumerate(moves,1):
        rehearse.apply(state, seq, *turn)
    assert state["beat"] == "find" and state["bank_broken"] and state["wrist_hurt"]
    for obj in list(bpy.data.collections["PlayersHouse"].objects):
        if obj.name.startswith(("Screen","Batten")):
            obj.hide_render=True
    for i in range(6):
        piece=setwork.part("Broken bank",(3.55-i*.24,.15+i*.037,.73+i*.022),(.091,.22,1.46),"paint")
        piece.rotation_euler=(1.41,.025*i,-.42+i*.098)
    def drop(u,v):
        return (2+2.15*u+.14*sin(11*v),-.34+1.37*v+.098*sin(10*u),
                .93+.06*sin(32*u)+.022*sin(19*v)-.23*max(0,1-v*4))
    setwork.fabric("Fallen scenery",80,16,drop,"blue")
    for edge in (.02,.92):
        setwork.rope([drop(i/64,edge) for i in range(65)],.025,"linen")
    for i in range(11):
        chip=setwork.part("Pottery",(2.03+.12*i,-.49-.24*(i%4),.52),(.088,.17,.074),"madder")
        chip.rotation_euler.z=i*1.923
    bpy.data.objects["Root_soloist"].location=(1.29,-.26,.48)
    bpy.data.objects["Root_dresser"].location=(.65,-.21,.48)
    bpy.data.objects["Root_stool"].location=(1.69,1.34,.71)
    bpy.data.objects["Root_stool"].rotation_euler.y=1.57
    bpy.data.objects["Root_shoe"].location=(.03,-.79,.48)


def show(shot):
    if shot=="fallen":
        after_missed_catch()
    for obj in bpy.data.collections["Shore"].objects:
        if obj.name.startswith(("Summer houses", "River alder", "Summer crown")):
            obj.visible_camera = shot not in ("lane","reverse")
    eye,focus,scale=views[shot]
    scene.camera.location=eye
    camera.ortho_scale=scale
    aim(scene.camera,focus)
    scene.render.resolution_percentage=100 if shot in ("house","fallen") else 70
    scene.render.filepath=str(out/f"{shot}.png")
    bpy.ops.render.render(write_still=True)


# The last view mutates a disposable in-memory copy after saving the base set.
for shot in views if "suite" in args else [view]:
    show(shot)
