"""Build a miniature route study in a fresh Blender background process."""
import bpy
from math import cos, sin, pi, atan2, hypot
from mathutils import Vector
from pathlib import Path
from random import Random

assert bpy.app.background, "Run headlessly in a fresh process"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rng = Random(94)
tau = pi * 2


def material(name, color, metal=0, rough=0.58, glow=0):
    m = bpy.data.materials.new(name)
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = rough
    if glow:
        shader.inputs["Emission Color"].default_value = (*color, 1)
        shader.inputs["Emission Strength"].default_value = glow
    return m


ink = material("Inkstone", (.014,.034,.047))
slate = material("Blue slate", (.061,.118,.145))
sea = material("Glazed sea", (.012,.092,.112), .28, .26)
gold = material("Antique brass", (.73,.37,.092), .74, .29)
trim = material("Polished edge", (.98,.64,.22), .63, .23)
rock = material("Basalt", (.12,.18,.19))
stone = material("Travertine", (.64,.48,.305))
ivory = material("Carved alabaster", (.9,.75,.5))
pine = material("Verdigris", (.033,.21,.18))
copper = material("Copper oxide", (.074,.38,.32), .35)
amber = material("Lantern", (1,.35,.054), glow=4)
ice = material("Blue glass", (.10,.72,.9), glow=1.6)


def finish(mat, bevel=0):
    obj = bpy.context.object
    obj.data.materials.append(mat)
    if bevel:
        edge = obj.modifiers.new("Chamfer", "BEVEL")
        edge.width, edge.segments = bevel, 2
    return obj


def box(x,y,z,w,d,h,mat,angle=0,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x,y,z))
    obj = bpy.context.object
    for vertex in obj.data.vertices:
        vertex.co = Vector((vertex.co.x*w, vertex.co.y*d, vertex.co.z*h))
    obj.rotation_euler.z = angle
    return finish(mat,bevel)


def drum(x,y,z,r,h,mat,n=12,top=None):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r if top is None else top,
                                    depth=h, location=(x,y,z))
    return finish(mat)


def ring(x,y,z,r,t,mat):
    bpy.ops.mesh.primitive_torus_add(major_segments=72, minor_segments=6, major_radius=r,
                                    minor_radius=t, location=(x,y,z))
    finish(mat)


def light(pos, energy, color, size, target=None):
    bpy.ops.object.light_add(type="AREA" if target else "POINT", location=pos)
    obj = bpy.context.object
    obj.data.energy, obj.data.color = energy,color
    if target:
        obj.data.shape, obj.data.size = "DISK",size
        obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
    else:
        obj.data.shadow_soft_size = size


def polar(x,y,a,r):
    return x+cos(a)*r, y+sin(a)*r


def island(x,y,r):
    drum(x,y,.10,r+.2,.34,ink,24)
    drum(x,y,.32,r+.05,.12,gold,24)
    drum(x,y,.47,r,.21,rock,24)
    drum(x,y,.59,r-.12,.04,slate,24)
    ring(x,y,.63,r-.23,.025,trim)
    for i in range(24):
        a = tau*i/24
        u,v = polar(x,y,a,r-.46)
        box(u,v,.638,.32,.375,.065,stone if i%3 else ivory,a,.015)
    for i in range(15):
        a = rng.random()*tau
        u,v = polar(x,y,a,r+rng.uniform(.15,.66))
        rad = rng.uniform(.09,.34)
        drum(u,v,.02,rad,rad*1.8,rock if i%2 else slate,6,rad*.71)


def tower(x,y,z,h):
    drum(x,y,z+.11,.26,.22,stone,8)
    drum(x,y,z+h*.5,.17,h,ivory,10,.14)
    for dh in (.23,h-.22,h):
        drum(x,y,z+dh,.217,.086,gold,10)
    drum(x,y,z+h+.14,.25,.22,stone,8)
    drum(x,y,z+h+.37,.25,.27,copper,8,.04)
    drum(x,y,z+h+.56,.068,.19,trim,8,0)


def bridge(a,b,glow):
    x,y = a
    dx,dy = b[0]-x,b[1]-y
    angle = atan2(dy,dx)
    length = hypot(dx,dy)
    box(x+dx/2,y+dy/2,.41,length-3.4,1.08,.27,ink,angle,.035)
    for side in (-1,1):
        u,v = polar(x+dx/2,y+dy/2,angle+pi/2,.49*side)
        box(u,v,.57,length-3.5,.07,.09,trim,angle)
    for i in range(13):
        f = .245+i*.0425
        u,v = x+dx*f,y+dy*f
        box(u,v,.575,length*.04,.85,.15,ivory if i%4==0 else stone,angle,.018)
        if i%2==0:
            drum(u,v,.664,.055,.025,glow,8)
        if i in (2,10):
            for side in (-1,1):
                p,q = polar(u,v,angle+pi/2,.52*side)
                drum(p,q,.62,.105,.54,gold,8)
                drum(p,q,.96,.09,.16,glow,8,.045)


# The frame and compass establish orientation without putting text under GM pins.
box(0,0,-.6,40,40,.4,ink)
box(0,0,-.25,21.9,14.9,.44,gold,bevel=.20)
box(0,0,-.12,21.7,14.7,.18,sea,bevel=.09)
for sign in (-1,1):
    for edge in (7.10,7.24):
        box(0,sign*edge,.006,21.3,.028,.04,trim)
        box(sign*(edge+3.5),0,.006,.028,14.3,.04,trim)
    for side in (-1,1):
        x,y = 9.83*sign,6.36*side
        for r in (.36,.49):
            ring(x,y,.02,r,.019,gold)
        box(x,y,.04,.4,.4,.055,trim,pi/4)
        box(x,y,.08,.24,.24,.05,ink,pi/4)
for r in (1.4,1.52,2.24,2.30,3.05,4.18):
    ring(0,0,.015,r,.015,gold)
for i in range(48):
    a = tau*i/48
    x,y = polar(0,0,a,1.88)
    box(x,y,.016,.43 if i%3==0 else .2,.036,.039,gold,a)
for i in range(8):
    a = tau*i/8
    x,y = polar(0,0,a,.66 if i%2==0 else .41)
    box(x,y,.04,1.44 if i%2==0 else .84,.09,.08,trim,a)
    box(x*1.84,y*1.84,.09,.19,.19,.08,gold,a+pi/4)
drum(0,0,.1,.42,.18,gold,16,.30)
drum(0,0,.25,.24,.18,ice,8,.04)

near,far = (0,-4.95),(0,4.83)
left,right = (-6.72,0),(6.72,0)
for center,r in ((near,1.83),(far,2.12),(left,2.35),(right,2.35)):
    island(*center,r)
for mid,glow in ((left,amber),(right,ice)):
    bridge(near,mid,glow)
    bridge(mid,far,glow)

# Split gate, colonnade, terraced grove, and a stepped sanctuary.
for x in (-.96,.96):
    tower(x,-4.98,.65,1.56)
    drum(x,-5.59,.92,.18,.63,gold,8,.11)
    drum(x,-5.59,1.35,.14,.27,amber,8,.035)
box(0,-4.98,2.21,2.51,.45,.24,stone,bevel=.045)
box(0,-4.98,2.39,2.65,.53,.12,gold,bevel=.025)
box(0,-4.98,2.51,.52,.52,.22,ivory,pi/4)
for i in range(4):
    drum(*left,.69+i*.12,1.56-i*.13,.15,stone if i%2 else ivory,16)
for i in range(9):
    a = tau*i/10-pi*.3
    x,y = polar(*left,a,1.09)
    tower(x,y,1.11,1.52)
ring(*left,2.72,1.1,.13,gold)
ring(*left,2.84,1.1,.04,trim)
drum(*left,1.48,.48,.73,gold,10,.3)
drum(*left,2.1,.29,.7,amber,8,.04)
light((*left,2.49),110,(1,.44,.10),.48)

for i in range(3):
    drum(*right,.71+i*.23,1.58-.39*i,.23,rock if i!=1 else slate,8)
for i in range(22):
    a = tau*i/22
    if abs(a-pi)<.92:
        continue
    x,y = polar(*right,a,rng.uniform(1.1,1.76))
    h = rng.uniform(.58,1.56)
    for j in range(3):
        drum(x,y,.91+h*(.23+j*.23),h*(.27-.045*j),h*.56,pine if i%3 else copper,7,0)
for i in range(6):
    x,y = polar(*right,tau*i/6,.51)
    drum(x,y,1.55,.15,.74,copper,5,.035)
drum(*right,1.65,.32,.72,gold,6,.23)
drum(*right,2.49,.26,1.02,ice,6,.01)
light((*right,2.84),120,(.09,.72,1),.45)

for i in range(5):
    w = 2.68-i*.28
    box(0,4.83,.72+i*.18,w,w,.18,stone if i%2 else ivory,bevel=.03)
for x in (-.53,.53):
    for y in (4.35,5.31):
        tower(x,y,1.48,1.18)
box(0,4.83,2.79,1.62,1.62,.19,gold,bevel=.04)
roof = drum(*far,3.35,1.3,1.06,copper,4,.04)
roof.rotation_euler.z = pi/4
drum(*far,3.99,.115,.52,trim,8,0)
light((0,4.68,2.14),52,(1,.48,.16),.31)

light((-6,-6,13),1800,(1,.82,.59),6,(0,0,0))
light((6,5,9),1650,(.39,.71,1),6,(0,0,0))
scene.world = bpy.data.worlds.new("Twilight")
scene.world.color = (.065,.094,.13)
bpy.ops.object.camera_add(location=(0,-17,29))
scene.camera = bpy.context.object
scene.camera.rotation_euler = (Vector((0,0,.48))-scene.camera.location).to_track_quat("-Z","Y").to_euler()
scene.camera.data.type = "ORTHO"
scene.camera.data.ortho_scale = 23.6
scene.render.engine = "CYCLES"
scene.cycles.samples = 12
scene.cycles.use_denoising = True
scene.render.resolution_x,scene.render.resolution_y = 1600,1000
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.use_stamp = False
root = Path(__file__).resolve().parents[1]
(root / ".local").mkdir(exist_ok=True)
scene.render.filepath = str(root / ".local" / "render.png")
assert len(scene.objects) > 400
bpy.ops.wm.save_as_mainfile(filepath=str(root / ".local" / "overview.blend"))
bpy.ops.render.render(write_still=True)

# Blender embeds the local file path even when visible stamps are off.
raw = Path(scene.render.filepath).read_bytes()
public = bytearray(raw[:8])
offset = 8
while offset < len(raw):
    end = offset + 12 + int.from_bytes(raw[offset:offset+4], "big")
    kind = raw[offset+4:offset+8]
    if kind in (b"IHDR", b"sRGB", b"gAMA", b"cHRM", b"IDAT", b"IEND"):
        public.extend(raw[offset:end])
    offset = end
assert offset == len(raw) and kind == b"IEND" and len(public) > 10000
(root / "assets" / "overview.png").write_bytes(public)
