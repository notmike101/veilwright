"""Original open-air stage and working walk. Blender metres, Z up."""
import bpy
import bmesh
from math import cos, sin, pi, tau
from mathutils import Vector
from random import Random

rng = Random(411)
meshes = {}
palette = {}


def finish(name, color, metal=0, grain=0):
    mat = bpy.data.materials.new(name)
    bs = mat.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = .43 if metal else .68
    bs.inputs["Metallic"].default_value = metal
    if grain:
        nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
        coord = nodes.new("ShaderNodeTexCoord")
        scale = nodes.new("ShaderNodeVectorMath")
        scale.operation = "MULTIPLY"
        scale.inputs[1].default_value = grain
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 2.5
        noise.inputs["Detail"].default_value = 4
        link(coord.outputs["Generated"], scale.inputs[0])
        link(scale.outputs[0], noise.inputs[0])
        ramp = nodes.new("ShaderNodeValToRGB")
        for elem, position, factor in zip(ramp.color_ramp.elements, [.22, .75], [.25, 1.4]):
            elem.position = position
            elem.color = (*(min(1, c*factor) for c in color), 1)
        link(noise.outputs["Fac"], ramp.inputs[0])
        link(ramp.outputs[0], bs.inputs["Base Color"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = .28
        bump.inputs["Distance"].default_value = .012
        link(noise.outputs["Fac"], bump.inputs["Height"])
        link(bump.outputs[0], bs.inputs["Normal"])
    palette[name] = mat


def materials():
    for name, color in {
        "oak": (.315,.14,.051), "honey": (.49,.243,.094), "elm": (.395,.19,.071),
        "cedar": (.24,.077,.022), "bark": (.114,.036,.017),
        "paint": (.021,.138,.14), "madder": (.48,.045,.019),
        "blue": (.013,.16,.37), "indigo": (.012,.039,.09), "wave": (.05,.46,.49),
        "rope": (.48,.30,.136), "linen": (.81,.67,.35), "moss": (.126,.216,.092),
        "stone": (.22,.197,.164), "slate": (.115,.137,.142)}.items():
        finish(name, color, grain=(2,14,5) if name in ("oak","honey","elm","cedar","bark") else (6,5,6))
    finish("gold", (.82,.422,.075), .6)
    finish("iron", (.073,.077,.079), .72)
    finish("sun", (1,.56,.098), .16)
    bs = palette["sun"].node_tree.nodes["Principled BSDF"]
    bs.inputs["Emission Color"].default_value = (1,.28,.026,1)
    bs.inputs["Emission Strength"].default_value = 1.7


def mesh(name, pts, faces, mat):
    data = bpy.data.meshes.new(name)
    data.from_pydata(pts, [], faces)
    data.materials.append(palette[mat])
    data.update()
    return put(name, data, (0,0,0))


def put(name, data, loc):
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    return obj


def part(name, pos, dims, mat, bevel=.015, sphere=False):
    key = (dims, mat, bevel, sphere)
    if key not in meshes:
        data = bpy.data.meshes.new(name)
        bm = bmesh.new()
        if sphere:
            bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.5)
            for f in bm.faces:
                f.smooth = True
        else:
            bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            v.co = tuple(a*b for a,b in zip(v.co, dims))
        if bevel and not sphere:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel,min(dims)*.27), segments=2, profile=.5)
        bm.to_mesh(data)
        bm.free()
        data.materials.append(palette[mat])
        meshes[key] = data
    return put(name, meshes[key], pos)


def orb(loc, dims, mat):
    return part(mat, loc, dims, mat, 0, True)


def beam(a, b, width, mat="cedar"):
    a,b = Vector(a),Vector(b)
    obj = part("Strut",(a+b)/2,(width,width,(b-a).length),mat,.012)
    obj.rotation_euler = (b-a).to_track_quat("Z","Y").to_euler()
    return obj


def rope(pts, radius=.018, mat="rope", loop=False):
    curve = bpy.data.curves.new("Binding","CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 1
    spline = curve.splines.new("POLY")
    spline.points.add(len(pts)-1)
    for p,co in zip(spline.points,pts):
        p.co = (*co,1)
    spline.use_cyclic_u = loop
    curve.materials.append(palette[mat])
    return put("Binding",curve,(0,0,0))


def fabric(name, nu, nv, fn, mat):
    pts = [fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]
    quads = [(a,a+1,a+nu+2,a+nu+1) for j in range(nv) for i in range(nu) for a in (i+j*(nu+1),)]
    ob = mesh(name,pts,quads,mat)
    for f in ob.data.polygons:
        f.use_smooth=True
    mod = ob.modifiers.new("Folded hem","SOLIDIFY")
    mod.thickness = .009
    return ob


def lantern(x,y,z):
    orb((x,y,z),(.24,.24,.4),"sun")
    for s in (-1,1):
        part("Lantern cap",(x,y,z+s*.204),(.28,.28,.065),"iron")
        for r in (-1,1):
            beam((x+s*.102,y+r*.102,z-.2),(x+s*.102,y+r*.102,z+.2),.022,"gold")
    rope([(x-.11,y,z+.23),(x,y,z+.39),(x+.11,y,z+.23)],.012,"iron")
    data = bpy.data.lights.new("Firelight","POINT")
    data.color = (1,.34,.062)
    data.energy = 47
    data.shadow_soft_size = .42
    put("Firelight", data, (x,y-.22,z))


def deck():
    woods = ["oak","elm","honey","oak","cedar"]
    part("Skirt",(0,1,.207),(11.94,5.91,.39),"bark")
    for i in range(24):
        y = -1.875+i*.25
        cut = rng.uniform(-3.4,3.4)
        for a,b in ((-6,cut),(cut,6)):
            part("Floor",((a+b)/2,y,.43),(b-a-.011,.242,.1),rng.choice(woods))
            for x in (a+.071,b-.071):
                orb((x,y,.48),(.031,.031,.008),"iron")
    for x in (-5.4,-3.5,3.5,5.4):
        part("Support",(x,-2,.23),(.13,.15,.46),"iron")
        orb((x,-2.08,.24),(.071,.04,.071),"gold")
    for j in range(3):
        part("Stair",(0,-2.22-j*.47,.33-j*.13),(5.9,.485,.14),"honey")
        for s in (-1,1):
            part("Side stair",(s*(6.18+j*.34),-.56,.33-j*.13),(.35,1.82,.14),"elm")
    for s in (-1,1):
        x=s*4.13
        for y in (1.65,3.71):
            part("Trestle",(x,y,3.19),(.31,.31,5.46),"cedar")
            for z in (.75,1.04,3.95,5.37,5.8):
                part("Strap",(x,y,z),(.37,.37,.09),"iron")
                orb((x,y-.2,z),(.07,.04,.07),"gold")
            beam((x,y,4.22),(x-s*1.37,y,5.59),.19)
        beam((x,1.14,5.63),(x,4.05,5.63),.26)
        beam((s*5.43,3.53,.53),(x,3.53,3.2),.2)
        lantern(s*4.13,1.37,2.51)
    for h in range(7):
        part("Peg",(-3.55,-.15+h*.203,1.36),(.06,.06,.25),"honey")
    part("Peg rack",(-3.55,.45,1.31),(.28,1.54,.14),"cedar")
    for y in (-.21,1.09):
        part("Post",(-3.55,y,.93),(.18,.18,.9),"oak")
    for i in range(9):
        rope([(-3.55+.071*cos(t),.1+.08*i+.025*sin(t),1.39-(.25+.016*i)*(1+sin(t))) for t in [tau*j/24 for j in range(24)]],.019,"rope",True)
    for y in (1.65,3.71):
        beam((-4.56,y,5.61),(4.56,y,5.61),.25)
    for x in (-3.91,3.91):
        rope([(x,1.64,5.78),(x*.6,1.55,5.27),(0,1.55,5.55)],.032)
    # Hinged bank. The actor must be able to get around the open end.
    for j in range(6):
        part("Screen",(3.59,.17+j*.24,1.21),(.084,.23,1.46),"paint")
    for z in (.61,1.82):
        part("Batten",(3.65,.77,z),(.09,1.53,.1),"gold")
    for x in (-2.65,-1.6,1.64,2.65):
        beam((x,1.67,5.61),(x,1.67,4.83),.035,"iron")
        orb((x,1.67,4.81),(.29,.13,.29),"oak")
        orb((x,1.6,4.81),(.1,.06,.1),"gold")
    rope([(-3.55,.47,1.4),(-2.66,1.59,4.93),(-2.61,1.55,3.71)],.025)
    rope([(2.65,1.65,4.9),(2.65,1.6,4.4),(2.72,1.54,4.05)],.028)
    for i in range(5):
        rope([(2.72,1.54,4.05),(2.68+i*.019,1.53,3.99-rng.random()*.11)],.006)


def scenery():
    # A gilded, scalloped sun over a pleated night sky.
    part("Backcloth",(0,3.48,3),(8.17,.1,4.98),"indigo")
    for i in range(68):
        x=rng.uniform(-3.9,3.9)
        z=rng.uniform(1.6,5.37)
        k=rng.uniform(.03,.1)
        orb((x,3.406,z),(k,.025,k),"gold")
    for i in range(32):
        a=tau*i/32
        r=1.84 if i%2 else 1.47
        mesh("Gilt rays",[(size*cos(t),3.37,3.41+size*sin(t)) for size,t in ((.94,a-.085),(r,a),(.94,a+.085))],[(0,1,2)],"gold" if i%2 else "linen")
    orb((0,3.3,3.41),(2.22,.19,2.22),"gold")
    orb((0,3.22,3.41),(2,.18,2),"sun")
    for j in range(4):
        rope([((.42+j*.14)*cos(t),3.11,3.41+(.42+j*.14)*sin(t)) for t in [tau*i/48 for i in range(48)]],.021,"gold",True)
    for j,color in enumerate(("paint","blue","wave","indigo")):
        def wave(u,v):
            x=7.7*(u-.5)
            h=2.18-j*.37+.25*sin(2*x+1.8*j)+.12*cos(3*x+j)
            return x,2.95-.207*j+.078*sin(26*x)+.03*v,.48+h*v
        fabric("River cloth",160,6,wave,color)
        rope([wave(i/160,1) for i in range(161)],.033,"linen")
    for s in (-1,1):
        def curtain(u,v):
            w=.53+1.09*v**3+.24*(1-v)**5
            return s*(3.91-u*w),1.88+.105*sin(25*u)+.14*v,.55+4.94*v+.084*cos(15*u)*(1-v)
        fabric("Wing velvet",56,25,curtain,"madder")
        rope([curtain(1,j/32) for j in range(33)],.036,"gold")
        rope([curtain(j/32,.32) for j in range(33)],.055,"rope")
        for yy in (1.68,3.67):
            orb((s*4.14,yy,6.06),(.32,.32,.45),"gold")
    for i in range(10):
        def canopy(u,v):
            return -4.31+.862*(i+u),1.56+v*2.44,5.82+.56*sin(pi*v)-.063*sin(pi*u)
        fabric("Awning",10,15,canopy,"madder" if i%2 else "linen")
        fabric("Fringe",12,2,lambda u,v:(-4.31+.862*(i+u),1.51,5.82-v*(.18+.29*sin(pi*u))),"madder" if i%2 else "linen")
        rope([(-4.31+.862*(i+j/16),1.48,5.64-.29*sin(pi*j/16)) for j in range(17)],.031,"gold")


def works(*, native=False):
    # Blind cable room, with the upper slot still open.
    for row in range(7):
        for i in range(11):
            if row==4 and i==5:
                continue
            x=(i-5)*.575+(.15 if row%2 else 0)
            part("Stone blind",(x,4.15,.214+row*.425),(.57,.39,.421),rng.choice(["stone","stone","slate"]),.041)
    for i in range(2):
        part("Pier",(2.89,4.81+i*.75,1.25),(.44,.74,2.48),"stone")
    part("Lamp sill",(.12,4.15,3),(6.82,.56,.14),"cedar")
    for i in range(7):
        part("Backpost",(.1+i*.15,5.35,.52),(.137,.65,1.03),"elm")
    part("Release",(.53,5.42,1.09),(1.18,.8,.14),"iron")
    for i in range(3):
        beam((.26+.27*i,5.43,1.12),(.26+.27*i,5.66,1.47),.064,"iron")
        orb((.26+.27*i,5.66,1.47),(.13,.13,.13),"gold")
    beam((1.22,5.28,0),(1.22,5.28,3.78),.093,"honey")
    fabric("Red telltale",16,3,lambda u,v:(1.22+.88*u,5.28+.09*sin(u*7),3.74-v*.36-.14*u),"madder")
    lantern(-1.2,4.46,1.89)
    # Upper route with a rising flight and a descending flight beyond the back edge.
    for j in range(7):
        part("Rise",(5.12,1.01+.242*j,.506+j*.171),(1.4,.256,.15),"honey")
        part("Riser",(5.12,.98+.242*j,.46+j*.171),(1.39,.1,.22),"cedar")
    shelf = (4.5 - 2.576)/7 if native else .23
    for j in range(7):
        part("Shelf",(5.14,(2.576 if native else 2.575)+(j+.5)*shelf,1.61),(1.61,shelf-.004,.14),"elm")
    for x in (4.51,5.78):
        for y in (2.71,3.99):
            beam((x,y,.48),(x,y,1.6),.14)
        beam((x,.97,.49),(x,2.61,1.6),.155)
    for j in range(9):
        if native:
            # One half-metre cell per tread. Keep the survey model unchanged.
            part("Descent",(5.14,4.75+j*.5,.167*(9-j)-.0725),(1.54,.498,.145),"elm")
        else:
            part("Descent",(5.14,4.32+j*.287,1.445-.172*j),(1.54,.296,.145),"elm")
    start, end = (4.45,8.91) if native else (4,6.55)
    for x in ((4.4,5.88) if native else (4.49,5.77)):
        beam((x,start,1.54),(x,end+.1,0),.14)
        for y in (start,end):
            z=1.68 if y==start else 0
            beam((x,y,z),(x,y,z+.89),.085)
        beam((x,start,2.55),(x,end,.9),.075)
    for i in range(3):
        x=5.49+.069*i
        beam((x,3.13,1.71),(x-.06,3.4,2.03),.023,"blue")
    for i in range(6):
        a=tau*i/6
        orb((5.53+.115*cos(a),3.25+.115*sin(a),1.776),(.15,.15,.2),"paint")
    # The lower lane runs east past the woven screens.
    for x in (6.25,8.94):
        beam((x,.65,0),(x,.65,2.64),.104)
    beam((6.22,.65,2.6),(8.97,.65,2.6),.091)
    for x in (6.25,8.3):
        fabric("Dyed hanging",24,8,lambda u,v:(x+.68*u,.65+.06*cos(18*u)+.25*v,2.56-1.91*v+.09*sin(4*u)*v),"paint")
    for i in range(3):
        rope([(7.42-i*.11,1.65,.4),(7.6+i*.22,2.93,.026),(8.5,4,.024),(8.71,5.4,.031)],.024)
    for i in range(15):
        t=tau*i/15
        part("Way mark",(8.7+.38*cos(t),5.4+.38*sin(t),.031),(.12,.12,.076),"slate")
    # Cutaway wardrobe below the west wing.
    part("Table top",(-8.1,1,.798),(1.52,3.4,.104),"oak")
    for x in (-8.71,-7.49):
        for y in (-.44,2.44):
            beam((x,y,.02),(x,y,.78),.133)
    for x in (-8.66,-7.54):
        for i in range(6):
            y=-.33+i*.53
            orb((x,y,.864),(.291,.291,.062),"slate")
            orb((x,y,.889),(.274,.274,.037),"linen")
            orb((x,y,.908),(.18,.18,.053),"cedar")
            part("Spoon",(x+.18,y,.88),(.036,.225,.032),"honey")
    for y in (-.78,3):
        for x in (-9.37,-6.84):
            beam((x,y,0),(x,y,3),.17)
        beam((-9.51,y,3),(-6.72,y,3),.15)
    for i in range(7):
        fabric("Wardrobe shade",12,5,lambda u,v:(-9.53+v*.91,-.8+(i+u)*.57,3.14-.09*sin(pi*u)-.15*v),"paint" if i%2 else "linen")
    lantern(-8.14,2.36,1.14)
    for i in range(6):
        x=-9.45
        fabric("Fabric bolts",10,8,lambda u,v:(x+.13*sin(u*6)+v*.05,.24+i*.4+u*.39,.31+v*2.23),rng.choice(["madder","blue","linen","moss"]))
    for x in (-2.95,2.95):
        lantern(x,-2.03,1.48)
        beam((x,-2.03,.02),(x,-2.03,1.24),.108)
    for i in range(8):
        x=-4.4+(i//4)*8.8
        y=-3.75-.67*(i%4)
        part("Bench",(x,y,.46),(2.31,.36,.11),"elm")
        for side in (-1,1):
            part("Bench foot",(x+side*.79,y,.216),(.13,.32,.43),"cedar")
    for j in range(12):
        u=j/12
        rope([(-6.95+13.9*u,3.96,6.47-.85*sin(pi*u)),(-6.95+13.9*(u+1/12),3.96,6.47-.85*sin(pi*(u+1/12)))],.024)
        x=-6.92+u*13.8
        z=6.47-.85*sin(pi*u)
        mesh("Pennon",[(x,3.96,z),(x+.77,3.96,z-.1),(x+.23,4.08,z-.82)],[(0,1,2)],["paint","madder","linen"][j%3])
    for x in (-6.95,6.95):
        beam((x,3.96,0),(x,3.96,6.61),.124,"bark")


def build():
    materials()
    deck()
    scenery()
    works()
