"""North-bank exterior surround. Metres, Z up, higher ground at +Y."""
from math import cos, sin, tau
from random import Random

import bpy
from mathutils import Vector as V


def pigment(label, rgb, scale=0, strength=.32, rough=.78):
    mat = bpy.data.materials.new("Bank | " + label)
    color = tuple((v / 255) ** 2.2 for v in bytes.fromhex(rgb))
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    shader = nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = rough
    if scale:
        tex = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 6
        noise.inputs["Roughness"].default_value = .67
        link(tex.outputs["Object"], noise.inputs["Vector"])
        ramp = nodes.new("ShaderNodeValToRGB")
        for elem, point, factor in zip(ramp.color_ramp.elements, (.29, .69), (.45, 1.42)):
            elem.position = point
            elem.color = (*(c * factor for c in color), 1)
        link(noise.outputs["Fac"], ramp.inputs[0])
        link(ramp.outputs[0], shader.inputs["Base Color"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value = .055
        bump.inputs["Strength"].default_value = strength
        link(noise.outputs["Fac"], bump.inputs["Height"])
        link(bump.outputs["Normal"], shader.inputs["Normal"])
    return mat


class Mesh:
    """Accumulate disconnected geometry by craft, not one Blender object per leaf."""

    def __init__(self, name):
        self.name = name
        self.verts, self.faces, self.indices, self.slots = [], [], [], {}

    def face(self, material, loop):
        self.faces.append(tuple(loop))
        self.indices.append(self.slots.setdefault(material, len(self.slots)))

    def row(self, points):
        start = len(self.verts)
        self.verts.extend(points)
        return list(range(start, len(self.verts)))

    def join(self, mat, a, b, closed=False):
        for i in range(0 if closed else 1, len(a)):
            self.face(mat, (a[i-1], a[i], b[i], b[i-1]))

    def solid(self, mat, rings):
        prev = self.row(next(rings))
        self.face(mat, reversed(prev))
        for ring in rings:
            cur = self.row(ring)
            self.join(mat, prev, cur, True)
            prev = cur
        self.face(mat, prev)

    def box(self, mat, center, sx, sy, sz):
        x, y, z = center
        self.solid(mat, ([(x+sx*i*.5, y+sy*j*.5, z+sz*k*.5)
                          for i, j in ((-1,-1),(1,-1),(1,1),(-1,1))] for k in (-1,1)))

    def pole(self, mat, start, end, r, tip=None, sides=6):
        direction = (V(end) - V(start)).normalized()
        a = direction.orthogonal().normalized()
        b = direction.cross(a)
        circle = [a*cos(i*tau/sides) + b*sin(i*tau/sides) for i in range(sides)]
        self.solid(mat, ([V(p)+u*w for u in circle] for p,w in ((start,r),(end,tip or r))))

    def finish(self, smooth=False):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts, [], self.faces)
        for mat in self.slots:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set("material_index", self.indices)
        if smooth:
            mesh.polygons.foreach_set("use_smooth", [True] * len(self.indices))
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)
        return mesh


def shore(x):
    return -8.67 + .48*sin(.7*x) + .32*cos(.94*x) + .13*sin(3*x)


def ground(x, y):
    drop = min(1, max(0, (-7.1-y) / (-shore(x)-6.74)))
    return -1.36*drop + max(0, y-8)*(.07+.023*sin(.64*x)) + max(0, abs(x)-11)*.033


def build():
    rng = Random(84731)
    ran, pick = rng.uniform, rng.choice
    timber = [pigment("split timber", c, 4) for c in ("543c2e","67452d","77513a","87654a")]
    rope = pigment("hemp", "b69665", 16)
    rocks = [pigment("fieldstone", c, 5) for c in ("685e51","756f63","898071","605f55","968976")]
    bark = pigment("bark", "4f382c", 3, .68)
    leaves = [pigment("canopy", c) for c in ("284338","395433","566a36","709043","90a74c","b4af56")]
    weeds = [pigment("sedge", c) for c in ("335341","757b3a","667542","8e9a4e","b8ae68")]
    leaf_litter = [pigment("fallen", c) for c in ("ae6e2a","89652e","d3a958","a44928")]
    def radial(t):
        return V((cos(t), sin(t), 0))
    up = V((0,0,1))

    dirt = pigment("ash and gravel", "846445", 1.6, .87)

    water = pigment("deep current", "275254", 1.74, .19, .21)
    nodes, link = water.node_tree.nodes, water.node_tree.links.new
    stretch = nodes.new("ShaderNodeVectorMath")
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = (.29,2.23,1)
    link(nodes.get("Texture Coordinate").outputs["Object"], stretch.inputs[0])
    link(stretch.outputs[0],nodes.get("Noise Texture").inputs["Vector"])
    ripple = pigment("broken reflection", "7eaca0", rough=.14)
    def track(x, y):
        # Broad gravel apron, two lanes around the platform, narrower shore walk.
        return min(abs(y-.64*sin(.43*x))-1.44, abs(abs(x)-7.62)-1.16,
                   abs(y+4.5+.26*sin(.66*x))-1.36, max(abs(x)-6,y-4,-y-4.8))

    land = Mesh("Ash earth and gravel apron")
    # Include grid lines at the limits of the level apron to keep it exactly flat.
    bed_colors = []
    for j in range(-47, 121):
        y = j / 4
        row = land.row((i/4,y,ground(i/4,y)) for i in range(-120,121))
        for i in range(-120,121):
            x = i/4
            weather = .12*sin(2*x-y)+.16*cos(3*y+x)+.13*sin(5*y+6*x)
            dist = track(x,y)+weather
            moss = min(1,max(0,dist*1.6+.46))
            silt = min(1,max(0,-7.14-y))
            bed_colors.append((moss,silt,0,1))
        if j > -47:
            land.join(dirt,prev,row)
        prev = row
    mesh = land.finish(True)
    bed = mesh.color_attributes.new(name="Cover", type='FLOAT_COLOR', domain='POINT')
    bed.data.foreach_set("color", [v for rgba in bed_colors for v in rgba])
    nodes, link = dirt.node_tree.nodes, dirt.node_tree.links.new
    attr = nodes.new("ShaderNodeVertexColor")
    attr.layer_name = bed.name
    split = nodes.new("ShaderNodeSeparateColor")
    link(attr.outputs["Color"],split.inputs["Color"])
    source = nodes.get("Color Ramp").outputs["Color"]
    for influence, tone in zip(("Red","Green"), ((.39,.69,.58,1),(.47,.49,.64,1))):
        mix = nodes.new("ShaderNodeMixRGB")
        mix.blend_type = 'MULTIPLY'
        mix.inputs[2].default_value = tone
        link(split.outputs[influence],mix.inputs[0])
        link(source,mix.inputs[1])
        source = mix.outputs[0]
    link(source,nodes.get("Principled BSDF").inputs["Base Color"])
    current = Mesh("Water and running glints")
    for j in range(-120,-29):
        y = j/4
        row = current.row((i/2,y,-.98 + .016*sin(i*.35+y*6)+.009*sin(i*.77+y*3.4))
                          for i in range(-60,61))
        if j > -120:
            current.join(water,prev,row)
        prev = row
    for _ in range(360):
        x = ran(-22,24)
        y = shore(x)-ran(.26,13)**.87
        for _ in range(rng.randrange(1,6)):
            x += ran(.05,.54)
            y += ran(-.13,.13)
            current.face(ripple, current.row(((x-.1,y,-.958),(x,y-.015,-.953),
                                              (x+ran(.13,.5),y+.012,-.956),(x,y+.012,-.956))))
    current.finish(True)

    stone = Mesh("Worn pavers, gravel and revetment")
    def block(x,y,z, w,d,h):
        loop = [(w*i*ran(.81,1.06),d*j*ran(.82,1.07))
                for i,j in ((-.69,-1),(.68,-1),(1,-.58),(1,.53),(.6,1),(-.7,1),(-1,.61),(-1,-.72))]
        stone.solid(pick(rocks), ([(x+i*f,y+j*f,z+t*h+ran(-.05,.05)*h) for i,j in loop]
                                  for f,t in ((.87,-1),(1,.53),(.78,1))))
    for j in range(-23,43):
        y = j*.256
        x = -18
        while x < 18:
            width = ran(.26,.58)
            x += width/2
            if (abs(x)>6.18 or y>4.15 or y<-3.65) and track(x,y)<ran(-.92,.15) and rng.random()<.91:
                block(x,y+ran(-.018,.018),ground(x,y)-.034,width*.478,.119,ran(.047,.078))
            x += width/2
    for _ in range(1530):
        x, y = ran(-15,15),ran(-8,9)
        if abs(x)<6 and -2<y<4:
            continue
        r = ran(.011,.081)
        z = ground(x,y)
        stone.solid(pick(rocks), ([(x+r*f*cos(a*1.257),y+r*.68*f*sin(a*1.257),z+h*r)
                                   for a in range(5)] for h,f in ((-.18,1),(.47,.64))))
    for _ in range(520):
        x = ran(-24,24)
        y = min(-7.64,shore(x)+ran(-.94,.95))
        r = ran(.1,.55)
        block(x,y,ground(x,y),r,r*.8,r*.86)
    stone.finish()

    quay = Mesh("Dugout and tied river stair")
    for j in range(14):
        y = -7.1-.235*j
        quay.box(pick(timber),(-2,y,-.05*j),ran(2.2,2.31),.228,.128)
    for x in (-3.04,-.96):
        quay.pole(timber[0], (x,-7,-.15),(x,-10.33,-.85),.116)
        for y in (-7.25,-8.7,-10.1):
            z = (y+7)*.21+.44
            quay.pole(timber[1], (x,y,-1.62), (x+.02,y,z),.116, sides=9)
            for i in range(4):
                h = z-.14+.033*i
                quay.pole(rope,(x+.02,y,h),(x+.02,y,h+.029),.129, sides=9)
    for i in range(25):
        t = i/12-1
        w = .51*(1-.94*t*t)
        z = -.61+.19*t**4
        x,y = -1.3+t*3,-11+.13*t
        row = quay.row([(x,y+w*k,z-d) for k,d in ((-1,0),(-.64,.35),(0,.46),(.64,.35),(1,0))])
        if i:
            quay.join(timber[2],row,prev)
            for k in (0,4):
                quay.pole(timber[3],quay.verts[prev[k]],quay.verts[row[k]],.042)
        if i in (6,11,17):
            quay.box(timber[3],(x,y,z-.079),.25,w*1.92,.06)
        if i==0 or i==24:
            quay.face(timber[1],row if i else reversed(row))
        prev = row
    quay.pole(rope, (-3.02,-10.1,-.36),(-3.95,-11.12,-.49),.025)
    quay.pole(timber[3], (-2.5,-11.35,-.49),(-.35,-10.65,-.5),.037)
    quay.box(timber[3],(-2.49,-11.35,-.49),.48,.18,.028)
    quay.finish()

    homes = Mesh("Summer houses on stone feet")
    plaster = pigment("oat lime", "d2b181", 2)
    tiles = [pigment("split shakes", c, 7) for c in ("704438","955942","804934","6f372b","854331")]
    shutters = pigment("copper green", "436b62", 3)
    shadow = pigment("recess", "281e19")
    lamp = pigment("oiled paper", "e78a35")
    bsdf = lamp.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Emission Color"].default_value = (1,.37,.07,1)
    bsdf.inputs["Emission Strength"].default_value = 1.65
    for x,y,width,depth,h in ((-10,10,6,4,3.4),(-2,12,7,4,3.8),(6.7,10,6,5,3.1),
                              (15,6,5,4,3.7),(-16,5,4,4,3),(5,20,8,4,4)):
        a = width/2
        homes.box(plaster,(x,y+depth/2,h*.5),width,depth,h)
        homes.box(timber[1],(x,y+depth/2,h-.05),width+.24,depth+.19,.24)
        for i in range(5):
            px = x-a+i*a/2
            homes.box(timber[0],(px,y-.06,h/2),.19,.22,h+.14)
            homes.box(pick(rocks),(px,y-.06,.4),.42,.38,.86)
            for sign in (-1,1):
                if i+sign in range(5):
                    homes.pole(timber[1],(px,y-.12,h-.88),(px+sign*.68,y-.12,h-.12),.079)
            if i == 4:
                continue
            px += a/4
            door = i == 1
            sill = .36 if door else h*.48
            homes.box(shadow,(px,y-.04,(sill+h-.52)/2),1.06,.12,h-.52-sill)
            if door:
                for j in range(7):
                    homes.box(pick(timber),(px-.42+j*.14,y-.11,1.32),.129,.1,2.1)
                for j in range(3):
                    homes.box(pick(rocks),(px,y-.35*j-.22,.29-j*.12),1.38,.42,.16)
            else:
                for j in range(3):
                    for k in range(2):
                        homes.box(lamp if i==2 else shutters,
                                  (px+(j-1)*.28,y-.105,sill+.29+.49*k),.235,.06,.435)
                homes.box(timber[2],(px,y-.19,sill),1.22,.43,.11)
                for sign in (-1,1):
                    homes.box(shutters,(px+sign*.56,y-.11,sill+.53),.16,.18,1.12)

        ridge = y+depth/2
        reach = depth/2+.79
        def roof(u,v):
            return h+.08+2.57*max(0,1-abs(v)/reach)**1.45+.33*(u/(a+.59))**4
        for sign in (-1,1):
            for side in (-a,a):
                prev = None
                for j in range(10):
                    v = sign*depth*j/18
                    row = homes.row(((x+side,ridge+v,h-.11),(x+side,ridge+v,roof(side,v))))
                    if prev:
                        homes.join(timber[2],prev,row)
                        homes.pole(timber[0],homes.verts[row[1]],homes.verts[prev[1]],.105)
                    prev = row
            for j in range(13):
                u = -a-.59
                while u<a+.59:
                    w = ran(.205,.367)
                    v1 = sign*j*reach/13
                    v2 = sign*((j+1.24)*reach/13+ran(-.03,.03))
                    homes.solid(pick(tiles), ([(x+p,ridge+q,roof(p,q)+z*(1 if q==v2 else .1))
                        for p,q in ((u,v1),(u+w,v1),(u+w,v2),(u,v2))] for z in (-.08,.049)))
                    u += w
            end = x+sign*(a+.67)
            homes.pole(timber[0],(x,ridge,h+2.7),(end,ridge,h+2.98),.134)
            homes.pole(timber[2],(end,ridge,h+2.95),(end+sign*.36,ridge,h+3.44),.129,.026)
        for j in range(11):
            homes.box(pick(rocks),(x+a-.97,ridge-.92,h+1.45+j*.162),.71,.63,.159)
        homes.box(timber[0],(x+a-.97,ridge-.92,h+3.24),.82,.75,.14)
    homes.finish()

    grove = Mesh("River alder and living arches")
    foliage = Mesh("Summer crown")
    def limb(start, end, width, tip):
        p,q = V(start), V(end)
        mid = p.lerp(q,.46) + radial(ran(0,tau))*(q-p).length*.12
        grove.pole(bark,p,mid,width,width*.53+tip*.47,9)
        grove.pole(bark,mid.lerp(p,.04),q,width*.53+tip*.47,tip,9)
    def frond(p, length, angle, slope, mat, width=.34):
        axis = radial(angle)
        side = V((-axis.y,axis.x,0))*width*length
        end = p+length*(axis+up*slope)
        fold = p.lerp(end,.47)+up*length*.14
        a,b,c,d,e = foliage.row((p,fold-side,end,fold+side,fold+up*length*.12))
        foliage.face(mat,(a,b,e))
        foliage.face(mat,(b,c,e))
        foliage.face(mat,(c,d,e))
        foliage.face(mat,(d,a,e))

    for x,y,H in ((-12.9,-1,7),(-13.6,-6,8),(-10.7,8.9,7.4),(-5.4,9.5,8.7),(2.6,9.8,7.1),
                  (11.7,7.8,8.4),(14.7,3,7.5),(14.8,-2,5.9),(-18,1,9),(-18,10,10),
                  (-9,16,9),(3,17,9),(11,16,10),(20,9,8)):
        start, crown = len(grove.verts), len(foliage.verts)
        base = V((x,y,ground(x,y)-.23))
        fork = base+radial(ran(0,tau))*.82+up*H*.39
        limb(base,fork,H*.078,H*.047)
        for i in range(8):
            ray = radial(i*tau/8+ran(-.23,.23))
            limb(base+up*.82,base+ray*ran(1.45,2.34),.27,.053)
            bough = fork+ray*H*ran(.13,.32)+up*H*ran(.14,.42)
            limb(fork.lerp(base,ran(.01,.23)),bough,.216,.081)
            for j in range(4):
                twig = bough+radial(j*1.57+ran(-.63,.63))*ran(.69,1.34)+up*ran(.26,1.42)
                limb(bough,twig,.086,.022)
                shade = rng.randrange(1,4)
                for _ in range(98):
                    angle,z = ran(0,tau),ran(-1,1)
                    stem = twig+radial(angle)*(1-z*z)**.5*ran(.06,1.04)+up*z*.66
                    tone = max(0,min(5,shade+int(z*1.72)+rng.randrange(-1,2)))
                    frond(stem,ran(.26,.59),angle,ran(-.65,.51),leaves[tone],ran(.19,.43))
        # Sweep the growing crowns away from the clear space above the flying tackle.
        axis, side, limit = (1,1,8.06) if y>8 else (0,1 if x>0 else -1,11.06)
        for part, index in ((grove,start),(foliage,crown)):
            for vertex in part.verts[index:]:
                reach = side*vertex[axis]-limit
                if reach<1.6:
                    vertex[axis] = side*(limit+2.56/(3.2-reach))
    grove.finish(True)
    foliage.finish()

    grass = Mesh("Sedges and garden flowers")
    heads = pigment("bulrush", "723d20")
    flowers = [pigment("wildflowers",c) for c in ("ecbd55","dedcb6","a592b6")]
    for i in range(2300):
        x,y = ran(-18,18),ran(-7,12)
        if i < 620:
            y = min(-7.55,shore(x)+ran(.1,.95))
        if -3.37<x<-.67 and y < -6:
            continue
        if track(x,y)<ran(-.2,.45) and y>-7:
            continue
        if -6.3<x<6.3 and -3.75<y<4.2:
            continue
        inside = abs(x)<11.82 and -7.55<y<8.86
        reed = y <= -7.55
        scale = ran(.045,.114) if inside else ran(.43,1.04) if reed else ran(.18,.61)
        base = V((x,y,ground(x,y)-.034))
        for j in range(13):
            axis = radial(j*2.4)
            side = axis.cross(up)*min(.045,scale*.125)
            p = base+axis*ran(.01,.18)
            q = p+(axis*ran(.14,.74)+up*ran(.48,1.1))*scale
            if reed:
                q.y = min(-7.13,q.y)
            mid = p.lerp(q,.48)+up*.22*scale
            mat = pick(weeds)
            a,b,c,d,e = grass.row((p-side,p+side,mid+side*.77,mid-side*.77,q))
            grass.face(mat,(a,b,c,d))
            grass.face(mat,(d,c,e))
        if reed and rng.random()<.29:
            top = base + (up+axis*.11)*1.22*scale
            grass.pole(weeds[2],base,top,.012,sides=4)
            grass.pole(heads,top,top+up*.19,.035,.025)
        elif not inside and rng.random()<.34:
            flower = pick(flowers)
            for _ in range(4):
                top = base + (up+radial(ran(0,tau))*.35)*ran(.7,1.4)*scale
                grass.pole(weeds[2],base,top,.008,sides=3)
                grass.solid(flower, ([top+radial(a*1.257)*r+up*h for a in range(5)]
                                     for r,h in ((.011,0),(.052,.049))))
    for _ in range(1180):
        x,y = ran(-14,14),ran(-7,11)
        if abs(x)<5.8 and -2<y<4:
            continue
        p = V((x,y,ground(x,y)+.052))
        d = radial(ran(0,tau))*ran(.044,.111)
        w = d.cross(up)*.51
        grass.face(pick(leaf_litter),grass.row((p-d,p+w+up*.013,p+d,p-w+up*.017)))
    # Rounded pads gather in the lee of projecting rocks and timber posts.
    for x, y in ((-8,-9.8),(-4.2,-10.1),(2.7,-9.86),(6.1,-10.65),(10,-9.65)):
        for _ in range(14):
            pad = V((x+ran(-.96,.96),y+ran(-.55,.55),ran(-.958,-.939)))
            size, phase = ran(.089,.236), ran(0,tau)
            rim = [pad+radial(phase+j*.53)*size for j in range(12)]
            grass.face(pick(weeds[:3]), grass.row([pad]+rim))
            if rng.random()<.095:
                for j in range(7):
                    tip = pad+radial(j*.9)*.072+up*.065
                    side = radial(j*.9+1.57)*.031
                    grass.face(flowers[1],grass.row([pad,tip-side,tip+up*.036,tip+side]))
    grass.finish()
