"""GM only. Rebuild the twin approaches and their changed return in Blender 5.2."""
import bpy
from math import atan2, cos, hypot, pi, sin, tau
from mathutils import Vector
from pathlib import Path
from random import Random
import sys

assert bpy.app.background
bpy.ops.wm.read_factory_settings(use_empty=True)
root = Path(__file__).resolve().parent
work = root.parent / ".local" / "campaign"
cards = "--cards" in sys.argv
if cards:
    work = root.parent / ".local/studio/sequence/cards"
work.mkdir(parents=True, exist_ok=True)
s = bpy.context.scene
rng = Random(61)


def material(name, rgb, metal=0, rough=.59, glow=0):
    mat = bpy.data.materials.new(name)
    node = mat.node_tree.nodes["Principled BSDF"]
    node.inputs["Base Color"].default_value = (*rgb, 1)
    node.inputs["Metallic"].default_value = metal
    node.inputs["Roughness"].default_value = rough
    if glow:
        node.inputs["Emission Color"].default_value = (*rgb, 1)
        node.inputs["Emission Strength"].default_value = glow
    return mat


wall, sand, shadow, moss = [material(name, c) for name, c in [
    ("Weathered limestone", (.56,.40,.24)), ("Pale caps", (.88,.70,.46)),
    ("Schist", (.075,.114,.142)), ("Sea wall", (.21,.26,.25))]]
plank = material("Oiled oak", (.30,.118,.047))
tar = material("Tarred rope", (.053,.026,.018))
bronze = material("Bell metal", (.86,.43,.094), .68, .28)
roof = material("Salt copper", (.019,.255,.23), .35, .37)
red = material("Madder", (.56,.047,.027))
glow = material("Warm wick", (1,.26,.028), glow=7)
cool = material("Captured light", (.018,.68,.85), glow=2.3)
water = material("Water", (.012,.155,.18), .32, .21)
foam = material("Foam", (.48,.88,.77), .15, .44)
leaf = material("Sea purslane", (.19,.29,.055))
group = s.collection


def layer(name):
    global group
    group = bpy.data.collections.new(name)
    s.collection.children.link(group)
    return group


def mesh(name, points, faces, mat, bevel=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata(points, [], faces)
    data.materials.append(mat)
    obj = bpy.data.objects.new(name, data)
    group.objects.link(obj)
    if bevel:
        mod = obj.modifiers.new("Worn edge", "BEVEL")
        mod.width, mod.segments = bevel, 2
    return obj


def block(x,y,z,w,d,h,mat,angle=0,bevel=.045):
    verts = [(i*w/2,j*d/2,k*h/2) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    faces = [(3,2,1,0),(4,5,6,7)] + [(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    obj = mesh("Block",verts,faces,mat,bevel)
    obj.location, obj.rotation_euler.z = (x,y,z),angle
    return obj


def drum(x,y,z,r,h,mat,n=12,top=None):
    points = [(x+a*cos(tau*i/n),y+a*sin(tau*i/n),z+dz)
              for a,dz in ((r,-h/2),(r if top is None else top,h/2)) for i in range(n)]
    faces = [tuple(reversed(range(n))),tuple(range(n,n*2))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh("Turned",points,faces,mat)


def rod(a,b,r,mat):
    v = Vector(b)-Vector(a)
    obj = drum(0,0,0,r,v.length,mat,8)
    obj.location = (Vector(a)+Vector(b))/2
    obj.rotation_euler = v.to_track_quat("Z","Y").to_euler()


def arc(x,y,z,r,t,mat,start=0,end=tau,vertical=False):
    for i in range(36):
        def point(a):
            return (x+r*cos(a), y if vertical else y+r*sin(a), z+r*sin(a) if vertical else z)
        rod(point(start+(end-start)*i/36),point(start+(end-start)*(i+1)/36),t,mat)


def light(location, watts, color, size=1, target=None):
    bulb = bpy.data.lights.new("Wash","AREA" if target else "POINT")
    bulb.energy,bulb.color = watts,color
    obj = bpy.data.objects.new("Light",bulb)
    group.objects.link(obj)
    obj.location = location
    if target:
        bulb.shape,bulb.size = "DISK",size
        obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
    else:
        bulb.shadow_soft_size = size
    return obj


def lamp(x,y,z):
    drum(x,y,z+.47,.09,.94,tar)
    drum(x,y,z+1,.25,.13,bronze)
    drum(x,y,z+1.30,.19,.5,glow,6)
    drum(x,y,z+1.68,.34,.28,bronze,6,.035)
    light((x,y,z+1.35),80,(1,.36,.09),.35)


def quay(x,y,w,d):
    block(x,y,-1.28,w,d,1.96,shadow)
    for i in range(w):
        for j in range(d):
            mat = rng.choices([wall,sand,moss],[7,2,1])[0]
            block(x+i-(w-1)/2,y+j-(d-1)/2,-.17,.993,.991,.34,mat,bevel=.024)
    for j in range(2):
        for i in range(w//2):
            block(x-w/2+1+2*i,y-d/2,-.58-j*.67,1.965,.36,.64,moss)


def tower(x,y,h):
    drum(x,y,h/2-1,1.65,h+2,wall,10,1.42)
    for height in (0,h*.55,h-.5,h):
        drum(x,y,height,1.69,.22,sand,10)
    for i in range(10):
        a=tau*i/10
        block(x+1.43*cos(a),y+1.43*sin(a),h*.69,.12,.38,1.55,tar,a)
        block(x+1.44*cos(a),y+1.44*sin(a),h*.72,.14,.11,.84,glow,a)
        rod((x+1.37*cos(a),y+1.37*sin(a),h),(x+1.37*cos(a),y+1.37*sin(a),h+1.7),.082,tar)
    drum(x,y,h+1,.45,1.45,glow,8)
    light((x,y,h+1),260,(1,.33,.065))
    for i in range(5):
        drum(x,y,h+1.88+i*.58,2.05-.38*i,.71,roof,10,1.56-.38*i)
    drum(x,y,h+4.93,.19,1.41,bronze,8,.018)
    block(x+.8,y,h+5.28,1.6,.065,.55,red,-.06)


layer("00 | Tidal channel")
grid = 134
points = []
for j in range(grid):
    for i in range(grid):
        x,y = (i-67)*.57,(j-67)*.57
        points.append((x,y,-1.22+.062*sin(2.5*y+x)+.08*cos(.7*x-y)+rng.uniform(-.046,.046)))
sea = mesh("Current", points, [(i,i+1,i+grid+1,i+grid) for i in range(grid*(grid-1))
                                if i%grid<grid-1],water)
for p in sea.data.polygons:
    p.use_smooth = True
for _ in range(130):
    x,y = rng.uniform(-21,21),rng.uniform(-19,19)
    block(x,y,-1.10,rng.uniform(.13,1.25),.034,.015,foam,rng.uniform(-.3,.3),0)

layer("01 | Entry and far bank")
quay(0,-10,24,6)
quay(0,9,26,6)
quay(0,0,8,6)
for side in (-1,1):
    quay(side*5.5,0,3,4)
    tower(side*11,8,6 if side<0 else 4.5)
    for i in range(4):
        x=side*(4+i*1.9)
        block(x,11,1.36,1.83,.85,2.7,wall)
        block(x,11,2.78,1.89,1.05,.22,sand)
        block(x,11,3.27,.9,.85,.8,moss)
    for y in (-11.8,-7.5,6.53):
        lamp(side*10.7,y,0)
    for i in range(15):
        x,y=side*rng.uniform(12.3,15.8),rng.uniform(-11,9)
        h=rng.uniform(.82,3.86)
        drum(x,y,-1.7+h/2,rng.uniform(.54,1.3),h,shadow,6,.39)
        for k in range(4):
            rod((x,y,h-1.7),(x+rng.uniform(-.6,.6),y+rng.uniform(-.6,.6),h-1.1),.09,leaf)

layer("02 | West timber approach")
for x in (-9.29,-6.71):
    block(x,-.5,-.47,.28,13,.47,tar)
    for y in (-6.7,-3.65,-.5,2.65,5.65):
        drum(x,y,-.61,.21,3.1,plank,9)
        drum(x,y,.75,.23,.16,bronze,9)
        if y<5 and not (x>-8 and y in (-3.65,-.5)):
            rod((x,y,.7),(x,y+1.53,.37),.043,tar)
            rod((x,y+1.53,.37),(x,y+3.05,.7),.043,tar)
for i in range(26):
    block(-8,-6.75+i*.5,-.116,2.85,.47,.22,plank,rng.uniform(-.023,.023))
for x in (-9.3,-6.72):
    lamp(x,-6.75,.91)
    lamp(x,5.7,.91)

layer("03 | East stone approach")
for i in range(13):
    y=i-6.5
    block(8,y,-.26,3.4,.984,.51,sand if i%4==0 else wall)
    if i%4==0:
        block(8,y,-1.29,3.47,.87,1.62,moss)
    if abs(y)>2:
        for x in (6.52,9.48):
            block(x,y,.31,.41,.94,.62,moss)
for y in (-6.55,5.6):
    for x in (6.52,9.48):
        lamp(x,y,.63)

layer("04 | Central gimbal")
drum(0,0,.09,2.82,.18,shadow,48)
for r,m in ((2.72,bronze),(2.31,roof),(1.6,bronze),(.78,cool)):
    arc(0,0,.213,r,.057,m)
for i in range(24):
    a=tau*i/24
    block(2.52*cos(a),2.52*sin(a),.22,.25,.063,.04,bronze,a,0)
for side in (-1,1):
    x=side*3.43
    block(x,1,2.52,.79,1,5.04,sand)
    for z in (.31,1,4.6,5.1):
        block(x,1,z,1.02,1.21,.24,bronze)
    block(x,1,5.58,1.05,1.22,.64,roof)
    rod((x,1,5.97),(0,1,9.53),.081,bronze)
    lamp(x,-2.25,0)
    for y in (-.6,.2,1):
        drum(side*2.5,y,.26,.28,.52,bronze)
        rod((side*2.5,y,.53),(side*2.19,y,.99),.065,tar)
arc(0,1,5.09,3.38,.19,bronze,0,pi,True)
arc(0,1,5.09,3.05,.047,cool,0,pi,True)
for i in range(15):
    a=pi*i/14
    block(3.39*cos(a),1,5.09+3.39*sin(a),.62,.56,.22,roof,bevel=.025).rotation_euler.y=-a
rod((0,1,7.86),(0,1,4.12),.085,tar)
for z,r,t,h in ((4.9,.64,.26,.49),(4.32,.86,.61,.75),(3.83,1.21,.83,.28),(3.66,1.24,1.2,.11)):
    drum(0,1,z,r,h,bronze,32,t)
drum(0,1,3.36,.17,.57,cool)
light((0,.4,3.41),390,(.04,.68,1))
for side in (-1,1):
    for i in range(6):
        x=side*(4.9+i*.92)
        h=1.45+.49*sin(i)
        rod((x,9,0),(x,9,h+1),.074,tar)
        if i:
            block(x-side*.46,9,h,.93,.08,.75,red if i%2 else roof)

layer("05 | Salvage yard")
for x,y in [(-5,-10),(8,-11),(9,8),(-8,8),(-3,7)]:
    for j in range(3):
        a=rng.uniform(-.18,.18)
        u,v,z=x+(j%2)*1.17,y,.53+1.07*(j//2)
        block(u,v,z,1.03,1,1.05,plank,a)
        for dz in (-.38,.38):
            block(u,v,z+dz,1.11,1.09,.09,bronze,a,.015)
for x in (-2.45,2.45):
    for i in range(4):
        block(x,-12.44+i*1.12,.022,.14,.91,.044,bronze,bevel=.01)
for i in range(11):
    block(-2.2+i*.44,-7.51,.024,.25,.42,.05,sand,bevel=.01)

changed = layer("06 | Return only")
for i in range(11):
    h=3.4+.18*sin(i)
    rod((i*.16-.8,1,h),(i*.16-.8,.85,.1),.059,cool)
for r in (1.1,1.35,1.92):
    arc(0,0,.33,r,.035,foam)
for i in range(12):
    x=-8.96+.178*i
    block(x,-2,.065,.128,3.2,.127,roof,.11)
for i in range(4):
    block(8,2.46+i*.5,.082,2.3,.42,.163,tar,.06)
light((0,-.35,1.27),530,(.06,.82,1))
changed.hide_render=changed.hide_viewport=True

layer("07 | Lighting")
light((-10,-12,21),6500,(1,.74,.46),9,(0,0,0))
light((8,13,15),8800,(.44,.79,1),8,(0,0,1))
light((3,-8,12),1850,(.36,.56,1),12,(0,1,1))
s.world=bpy.data.worlds.new("Night tide")
s.world.color=(.062,.106,.18)
camera=bpy.data.objects.new("GM",bpy.data.cameras.new("Architectural"))
s.collection.objects.link(camera)
s.camera=camera
camera.data.type="ORTHO"
s.render.engine="CYCLES"
s.cycles.samples=12
s.cycles.use_denoising=True
s.render.threads_mode="FIXED"
s.render.threads=4
s.render.resolution_x,s.render.resolution_y=1440,1080
s.render.resolution_percentage=100
s.render.image_settings.file_format="PNG"
s.render.image_settings.color_mode="RGB"
s.render.use_stamp=False
s.view_settings.exposure=.85
assert len(s.objects)>800


def render(name, eye, scale, focus=(0,0,1)):
    camera.location=eye
    camera.rotation_euler=(Vector(focus)-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.ortho_scale=scale
    s.render.filepath=str(work/(name+".png"))
    bpy.ops.wm.save_as_mainfile(filepath=str(work/(name+".blend")))
    bpy.ops.render.render(write_still=True)
    raw=Path(s.render.filepath).read_bytes()
    clean=bytearray(raw[:8])
    offset=8
    while offset<len(raw):
        end=offset+12+int.from_bytes(raw[offset:offset+4],"big")
        kind=raw[offset+4:offset+8]
        if kind in (b"IHDR",b"sRGB",b"gAMA",b"cHRM",b"IDAT",b"IEND"):
            clean.extend(raw[offset:end])
        offset=end
    assert kind==b"IEND" and offset==len(raw) and len(clean)>10000
    ((work if cards else root)/(name+".png")).write_bytes(clean)


if cards:
    for name, size, eye, scale in (
        ("thumbnail", (540,540), (7,-26,22), 28),
        ("templateThumbnail", (240,240), (9,-24,16), 16),
        ("banner", (1560,620), (-10,-31,13), 31),
        ("first", (1440,900), (-14,-18,8), 17),
    ):
        s.render.resolution_x, s.render.resolution_y = size
        render(name, eye, scale)
    layer("08 | The sounding line")
    for x in (-9.25,-6.75):
        block(x,2,2.1,.19,.22,4.2,plank)
        for z in (.45,3.6,4.04):
            block(x,2,z,.22,.26,.09,bronze)
    block(-8,2,4,3.1,.27,.22,plank)
    rod((-8,2,3.95),(-8,2,2.24),.023,tar)
    drum(-8,2,2.06,.17,.39,bronze,32,.32)
    arc(-8,2,2.27,.34,.029,bronze)
    for i in range(7):
        drum(-8+.03*sin(i),2,1.66-.26*i,.035+.01*cos(i),.093,cool,9,.012)
    light((-8,1.4,1.9),54,(.12,.85,1))
    render("second",(-4,-6,4.1),6.4,(-8,2,2.1))
else:
    render("room-01",(11,-41,34),43)
    changed.hide_render=changed.hide_viewport=False
    render("room-01b",(0,-13,49),37)
