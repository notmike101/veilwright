"""GM only. High Wing workshop props in metres, front towards -Y.

Run in background Blender 5.2 for a study at mixed scales. Importing makes no
scene changes. Each builder adds unparented meshes to the active collection.
Materials are procedural and require baking before use outside Blender.
"""
from math import cos, pi, sin, tau
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


# Pigment extremes in sRGB, roughness, metal, directional grain.
_FINISH = {
    'Flat cut': ('46291f', 'b76938', .51, 0, True),
    'Walnut': ('301a14', 'b5713d', .56, 0, True),
    'Oak': ('633527', 'dea057', .50, 0, True),
    'Soot': ('160f0e', '4d3020', .64, 0, True),
    'Peacock': ('132028', '328e88', .52, 0, True),
    'Blue': ('141b34', '335b8b', .50, 0, True),
    'Oxide': ('6e2017', 'e66021', .55, 0, True),
    'Iron': ('161517', '645349', .54, .75, False),
    'Brass': ('53402a', 'efbb65', .37, .81, False),
    'Tin': ('555b5b', 'dbd8c6', .38, .85, False),
    'Hemp': ('68452c', 'd9ac73', .78, 0, False),
    'Flax': ('b29860', 'ffdea0', .79, 0, False),
    'Wool': ('860e09', 'ff3d20', .78, 0, False),
    'Hide': ('230e0d', '914325', .58, 0, False),
    'Wax': ('45170f', 'c56b30', .43, 0, False),
    'Felt': ('131620', '226265', .77, 0, False),
    'Varnish': ('400e46', 'af479d', .26, 0, False),
    'Flint': ('363b42', 'a39f95', .81, 0, False),
}


def _paint(key):
    name = 'Wing | ' + key
    if existing := bpy.data.materials.get(name):
        return existing
    lo, hi, rough, metal, wood = _FINISH[key]
    mat = bpy.data.materials.new(name)

    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    shader = nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Metallic'].default_value = metal
    # Local long axis of turned and milled stock runs along Z.
    coord = nodes.new('ShaderNodeTexCoord')
    scale = nodes.new('ShaderNodeVectorMath')
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = (46, 55, 2) if wood else (16, 16, 16)
    if key == 'Flat cut':
        scale.inputs[1].default_value = (2, 52, 46)
    link(coord.outputs['Object'], scale.inputs[0])
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.0
    noise.inputs['Detail'].default_value = 5
    noise.inputs['Distortion'].default_value = .42
    link(scale.outputs[0], noise.inputs['Vector'])
    ramp = nodes.new('ShaderNodeValToRGB')
    link(noise.outputs['Fac'], ramp.inputs[0])
    for stop, x, hex_rgb in zip(ramp.color_ramp.elements, (.24, .73), (lo, hi)):
        stop.position = x
        stop.color = [pow(v / 255, 2.2) for v in bytes.fromhex(hex_rgb)] + [1]
    mat.diffuse_color = ramp.color_ramp.evaluate(.55)
    link(ramp.outputs[0], shader.inputs['Base Color'])
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .29
    bump.inputs['Distance'].default_value = .0018 if wood else .00085
    link(noise.outputs['Fac'], bump.inputs['Height'])
    link(bump.outputs[0], shader.inputs['Normal'])
    for node, x, y in ((coord, -990, 0), (scale, -790, 0), (noise, -570, 0),
                       (ramp, -340, 100), (bump, -265, -220)):
        node.location = x, y
    return mat


def _mesh(label, paint, vertices, faces, bevel=0, smooth=False):
    data = bpy.data.meshes.new(label)
    data.from_pydata(vertices, [], faces)
    data.update()
    data.materials.append(_paint(paint))
    if smooth:
        for face in data.polygons:
            face.use_smooth = True
    obj = bpy.data.objects.new(label, data)
    bpy.context.collection.objects.link(obj)
    if bevel:
        edge = obj.modifiers.new('Broken edges', 'BEVEL')
        edge.segments, edge.width, edge.harden_normals = 2, bevel, True
        obj.modifiers.new('Plane normals', 'WEIGHTED_NORMAL')
    return obj


def _loft(label, paint, rings, bevel=0, smooth=False, ends=True):
    count = len(rings[0])
    faces = []
    for i in range(0, (len(rings)-1)*count, count):
        for j in range(count):
            a, b = i+j, i+(j+1) % count
            faces.append((a, b, b+count, a+count))
    if ends:
        faces.extend((tuple(reversed(range(count))),
                      tuple(range((len(rings)-1)*count, len(rings)*count))))
    return _mesh(label, paint, [p for ring in rings for p in ring], faces,
                 bevel, smooth)


def _span(obj, a, b):
    obj.location = (Vector(a)+Vector(b))*.5
    obj.rotation_euler = (Vector(b)-Vector(a)).to_track_quat('Z', 'Y').to_euler()
    return obj


def _bar(label, paint, a, b, width, depth, bevel=.003):
    h = (Vector(b)-Vector(a)).length*.5
    return _span(_loft(label, paint, [
        [(x*width*.5, y*depth*.5, z) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
        for z in (-h,h)], bevel), a, b)


def _box(label, paint, x,y,z, w,d,h, bevel=.003):
    return _bar(label, paint, (x,y,z-h*.5), (x,y,z+h*.5), w,d,bevel)


def _turn(label, paint, a, b, profile, n=20, bevel=0):
    length = (Vector(b)-Vector(a)).length
    return _span(_loft(label, paint, [
        [(r*cos(i*tau/n), r*sin(i*tau/n), (u-.5)*length) for i in range(n)]
        for u, r in profile], bevel), a, b)


def _rod(label, paint, a, b, radius, n=16, bevel=0):
    return _turn(label, paint, a, b, [(0, radius), (1, radius)], n, bevel)


def _cord(label, paint, points, radius, n=7):
    # Parallel transport keeps the twist continuous across vertical runs.
    rings = []
    pts = list(map(Vector, points))
    x = (pts[1]-pts[0]).orthogonal().normalized()
    for i,p in enumerate(pts):
        dz = (pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        y = dz.cross(x).normalized()
        x = y.cross(dz)
        rings.append([p+radius*(x*cos(tau*j/n)+y*sin(tau*j/n)) for j in range(n)])
    return _loft(label, paint, rings, smooth=True)


def _loop(label, paint, points, radius):
    return _cord(label, paint, points + [points[0]], radius)


def stool():
    """Low four-foot stage stool with turned legs and wedged tenons."""
    for x in (-1,1):
        for y in (-1,1):
            pos = lambda t: (x*(.146-.036*t), y*(.146-.036*t), .00323+.40377*t)
            _turn('Baluster', 'Walnut', pos(0), pos(1), [
                (0,.026), (.04,.029), (.08,.025), (.11,.019), (.21,.022),
                (.25,.026), (.38,.026), (.41,.021), (.46,.019), (.73,.031),
                (.76,.026), (.78,.027), (.83,.035), (.9,.035), (1,.032)])
            for u,r,color in [(.085,.026,'Brass'),(.412,.022,'Peacock'),
                              (.705,.032,'Oxide'),(.775,.028,'Brass')]:
                _rod('Turned fillet',color,pos(u),pos(u+.025),r,20,.001)
            _rod('Flush peg','Soot',(x*.11,y*.11,.443),(x*.11,y*.11,.4502),.013)
            _box('Wedge','Oak',x*.11,y*.11,.45,.021,.003,.001,.0002)
        _rod('Side stretcher','Peacock',(x*.136,-.136,.117),(x*.136,.136,.117),.014)
        _rod('Rail','Oak',(-.134,x*.134,.14),(.134,x*.134,.14),.014)
    _turn('Seat','Flat cut',(0,0,.382),(0,0,.45),
          [(0,.174), (.27,.207), (.44,.215), (.87,.218), (1,.21)],48,.002)
    for z,r,col in [(.403,.211,'Brass'),(.411,.217,'Peacock'),(.432,.218,'Blue')]:
        _rod('Painted rim', col, (0,0,z), (0,0,z+.01),r,48,.001)
    for r in (.177,.186):
        _loop('Scribed ring','Soot',[(r*cos(i*tau/56),r*sin(i*tau/56),.45)
                                    for i in range(56)],.00075)


def drum():
    """Three-strand hauling reel, tread brake and offset crank."""
    z = .633
    hub = lambda x: (x,0,z)
    for s in (-1,1):
        x = s*.541
        _bar('Runner','Walnut',(x,-.545,.054),(x,.529,.054),.142,.108,.009)
        for y in (-.46,.46):
            _bar('Splayed cheek','Walnut',(x,y,.078),(x,y*.05,z),.116,.106,.007)
            _rod('Foot pin','Iron',(x-s*.078,y,.058),(x+s*.078,y,.058),.021,8,.002)
        _box('Bearing saddle','Peacock',x,0,z,.154,.279,.21,.013)
        _bar('Saddle cap','Oak',(x,-.153,.755),(x,.153,.755),.173,.052,.007)
        for y in (-.102,.102):
            _rod('Iron dog','Iron',(x,y,.681),(x,y,.797),.023,7,.003)
        _rod('Bearing flange','Brass',hub(x+s*.075),hub(x+s*.099),.097,32,.003)
        _bar('Underrail','Soot',(-.54,s*.34,.067),(.54,s*.34,.067),.08,.092,.005)
        # The two outer rims have raised bead moulding and bolted radial spokes.
        _turn('Flanged reel','Flat cut',hub(s*.325),hub(s*.41),
              [(0,.366),(.11,.38),(.67,.38),(.8,.373),(.87,.376),(1,.366)],48,.003)
        _rod('Friction band','Iron',hub(s*.342),hub(s*.37),.382,48,.002)
        _rod('Painted cheek','Blue',hub(s*.405),hub(s*.413),.334,48,.002)
        for j in range(10):
            a = j*tau/10+.15
            ray = lambda x,r: (s*x,r*cos(a),z+r*sin(a))
            _bar('Reel spoke','Walnut',ray(.424,.075),ray(.424,.321),.032,.032)
            _rod('Clench bolt','Brass',ray(.433,.303),ray(.45,.303),.012,8,.001)
        _rod('Spindle socket','Brass',hub(s*.413),hub(s*.455),.11,12,.003)
    _rod('Axle','Iron',hub(-.681),hub(.707),.056,12,.005)
    _rod('Barrel','Soot',hub(-.325),hub(.325),.214,40)
    # One complete helix on the drum carries straight into the trailing tail.
    helix = []
    for i in range(16*42+1):
        a = i*tau/42
        helix.append((-.305+.038*i/42, -.232*cos(a), z-.232*sin(a)))
    helix += [(.303,-.233,.39),(.298,-.27,.22),(.283,-.327,.155),
              (.268,-.375,.132),(.256,-.411,.09),(.228,-.43,.047),
              (.176,-.45,.028),(.08,-.51,.021),(-.094,-.563,.021)]
    _cord('Hawser','Hemp',helix,.0185,10)
    for j in range(3):
        strand = []
        for i in range(16*120+1):
            a = i*tau/120
            phase = j*tau/3+17*a
            r = .232+.014*sin(phase)
            strand.append((-.305+.038*i/120+.014*cos(phase),-r*cos(a),z-r*sin(a)))
        _cord('Laid strand','Flax' if j == 0 else 'Hemp',strand,.007,6)
    for k in range(5):
        _cord('Loose yarn','Flax',[helix[-1],(-.113,-.554-k*.005,.013),
                                  (-.141+.004*k,-.556-k*.009,.005)],.003)
    _bar('Crank arm','Iron',(.681,0,z),(.681,-.118,z+.226),.053,.061,.006)
    _turn('Crank grip','Oxide',(.681,-.118,z+.226),(.887,-.118,z+.226),
          [(0,.022),(.18,.023),(.24,.04),(.29,.042),(.36,.03),
           (.8,.031),(.88,.038),(.95,.037),(1,.021)],20,.003)
    # Depressing the near end raises the brake shoe against the band.
    x = -.356
    _box('Fulcrum','Soot',x,-.337,.125,.122,.11,.116,.005)
    _rod('Pedal pivot','Brass',(x-.092,-.337,.176),(x+.092,-.337,.176),.025,8,.002)
    _bar('Brake lever','Walnut',(x,-.609,.219),(x,.036,.116),.088,.066,.006)
    _bar('Leather brake','Hide',(x,-.07,.202),(x,.037,.19),.083,.082,.009)
    _bar('Treadle','Oxide',(x,-.652,.253),(x,-.449,.221),.205,.032,.006)
    for i in range(4):
        y = -.624+.047*i
        _bar('Grip','Brass',(x-.081,y,.269-i*.0074),(x+.081,y,.269-i*.0074),
             .012,.009,.002)


def shoe():
    """Left player's shoe. All measurements below are in metres."""
    # Last stations from big toe to heel (Y, X centre, half span, crown).
    stations = [
        (-.156,.018,.008,.054), (-.149,.013,.033,.068),
        (-.135,.008,.049,.074), (-.116,.004,.056,.078),
        (-.096,.001,.059,.079), (-.079,0,.06,.078),
        (-.063,0,.059,.081), (-.049,-.002,.057,.086),
        (-.031,-.004,.054,.091), (-.012,-.007,.049,.107),
        (.015,-.009,.046,.125), (.034,-.008,.046,.14),
        (.067,-.004,.05,.145), (.104,-.003,.051,.123),
        (.132,-.003,.044,.114), (.15,-.002,.027,.098),
        (.155,-.002,.009,.073)]
    contour = [(x+s*(r+.004),y) for s in (1,-1)
               for y,x,r,h in (stations if s>0 else reversed(stations))]
    for lo, hi, key, radius in [(.012,.024,'Soot',.002),(.024,.03,'Wax',.0015)]:
        _loft('Stacked welt',key,[[(x,y,z) for x,y in contour] for z in (lo,hi)],radius)
    _loft('Heel','Soot',[[(x,y,z) for x,y in contour if y>.056] for z in (.00025,.014)],.002)
    _loft('Fore sole','Soot',[[(x,y,z) for x,y in contour if y<-.021] for z in (0,.014)],.002)
    _loft('Under-heel smear','Varnish',[
        [(-.034,.102,z),(-.02,.084,z),(.021,.105,z),(.013,.107,z),
         (.028,.126,z),(-.012,.122,z)] for z in (0,.0005)])
    def vamp(k, offset=0):
        y,x,r,h = stations[k]
        return [(x+(r+offset)*cos(a),y-offset,
                 .033+(h+offset-.033)*max(-sin(a),0)+.005*min(-sin(a),0))
                for a in [i*tau/32 for i in range(32)]]
    _loft('Vamp','Hide',[vamp(i) for i in range(len(stations))],smooth=True)
    _loft('Scuffed tin plate','Tin',[vamp(i,.0015) for i in range(6)],smooth=True)
    _cord('Folded edge','Iron',vamp(5,.002)[16:]+[vamp(5,.002)[0]],.0015)
    for j in (17,20,24,28,31):
        _rod('Patch nail','Brass',vamp(4)[j],vamp(4,.003)[j],.00255,9,.0005)
    for i in (2,3):
        for s in (1,-1):
            y,x,r,_ = stations[i]
            _rod('Patch nail','Brass',(x+s*(r-.005),y,.045),
                 (x+s*(r+.002),y,.045),.00255,9,.0005)
    for s in (1,-1):
        for i in range(2,15):
            y,x,r,_ = stations[i]
            b,c,w,_ = stations[i+1]
            _rod('Welt stitch','Flax',(x+s*(r+.002),y,.0302),
                 (x+.62*(c-x)+s*(r+.002+.62*(w-r)),y+.62*(b-y),.0302),.00082,6)
    def ankle(z,w,d,cy):
        return [(-.005+w*cos(a)*(1+.028*sin(5*a+z*60)),
                 cy+d*sin(a),z+.003*cos(a*3)+.008*sin(a))
                for a in [i*tau/36 for i in range(36)]]
    profile = [(.059,.047,.073,.081),(.09,.051,.075,.081),
               (.121,.052,.07,.079),(.13,.055,.068,.08),
               (.139,.05,.065,.081),(.151,.053,.064,.083),
               (.165,.048,.062,.081),(.197,.05,.065,.078),
               (.218,.056,.069,.076),(.218,.05,.062,.076),
               (.178,.045,.06,.078),(.123,.043,.055,.078)]
    _loft('Creased quarters','Hide',[ankle(*row) for row in profile],smooth=True,ends=False)
    _loft('Lining','Soot',[ankle(.118,.045,.056,.078),ankle(.128,.045,.056,.078)])
    _loft('Turned cuff','Felt',[ankle(*row) for row in (
        (.178,.055,.07,.077),(.181,.058,.071,.076),(.216,.057,.07,.076),
        (.219,.056,.069,.076),(.219,.05,.062,.076),(.213,.049,.061,.076))],
        smooth=True,ends=False)
    for z,r,d in [(.181,.057,.071),(.218,.056,.069)]:
        _loop('Piping','Wax',ankle(z,r,d,.076),.002)
    seam = ankle(.186,.058,.071,.076)
    for i,p in enumerate(seam):
        _cord('Basting','Flax',[p,Vector(p).lerp(Vector(seam[(i+1)%36]),.59)],.0009,5)
    # A resoled shoe has a curved pieced-in counter, stitched through both hides.
    panels = [ankle(*row)[:19] for row in (
        (.039,.05,.075,.081),(.074,.053,.076,.081),
        (.099,.054,.076,.081),(.114,.054,.074,.08))]
    for i,p in enumerate(panels[-1]):
        x,y,z = p
        panels[-1][i] = x,y,z-.021*cos(i*pi/18)**2
    faces = [(i,i+1,i+20,i+19) for i in range(57) if i%19 < 18]
    _mesh('Heel patch','Wax',[p for row in panels for p in row],faces,smooth=True)
    _cord('Heel binding','Soot',panels[-1],.0021)
    for a,b in zip(panels[-1],panels[-1][1:]):
        offset = Vector((0,0,-.005))
        _rod('Patch stitch','Flax',Vector(a)+offset,
             Vector(a).lerp(Vector(b),.65)+offset,.001,6)
    for s in (-1,1):
        _cord('Heel seam','Wax',[(s*.048,.104,.03),(s*.044,.11,.084),
                                (s*.046,.11,.117),(s*.041,.11,.172),
                                (s*.048,.11,.182)],.002)
    # A replaced leather tongue reaches under the criss-crossed waxed lace.
    levels = [(-.059,.084),(-.04,.091),(-.02,.104),(-.004,.12),(.007,.138),
              (.011,.154),(.01,.17),(.004,.192),(.002,.208)]
    _cord('Throat gusset','Wax',[(0,y+.018,z-.013) for y,z in levels],.019,12)
    points = []
    for y,z in levels:
        pair = []
        for s in (-1,1):
            p = (-.004+.018*s,y-.001,z+.001)
            pair.append(p)
            _rod('Eyelet','Brass',(p[0],y+.012,z-.01),p,.0048,12,.0005)
        points.append(pair)
    for j in (0,1):
        _cord('Lacing strip','Hide',[(a[j][0],a[j][1]+.005,a[j][2]-.005) for a in points],.0065)
    for s in (0,1):
        _cord('Lacing','Flax',[pair[(i+s)%2] for i,pair in enumerate(points)],.00175)
    _cord('Free lace','Flax',[points[-1][1],(.036,.01,.196),(.05,.036,.175),
                              (.056,.047,.14),(.054,.05,.121)],.0016)
    _cord('Heel tab','Wax',[(-.007,.146,.183),(-.007,.152,.227),(-.007,.144,.239),
                           (-.007,.134,.232),(-.007,.136,.205)],.0055)


def model():
    """Apprentices' teaching bench with three independently traceable lines."""
    for s in (-1,1):
        for t in (-1,1):
            x,y = s*.761,t*.362
            _turn('Trestle foot','Walnut',(x,y,0),(x,y,.635),
                  [(0,.055),(.09,.055),(.12,.046),(.61,.051),(.72,.058),
                   (.79,.055),(.83,.062),(1,.062)],8,.003)
            _bar('Knee brace','Oak',(x,y,.302),(s*.46,y,.604),.052,.065)
            _bar('Wheelwright pin','Brass',(x,y,.572),(x,y+t*.068,.572),.014,.014)
        _bar('High apron','Peacock',(-.824,s*.362,.572),(.824,s*.362,.572),.075,.107)
        _bar('Apron lip','Oxide',(-.827,s*.362,.527),(.827,s*.362,.527),.083,.019)
        _bar('Foot tie','Soot',(s*.761,-.416,.182),(s*.761,.416,.182),.071,.067)
        _bar('End tie','Walnut',(s*.761,-.402,.573),(s*.761,.402,.573),.083,.092)
        _box('Mast','Walnut',s*.766,.008,.933,.061,.074,.52,.005)
        _bar('Mast knee','Oak',(s*.766,-.331,.688),(s*.766,.008,.916),.049,.045)
        _bar('Mast knee','Oak',(s*.766,.331,.688),(s*.766,.008,.916),.049,.045)
        _turn('Finial','Brass',(s*.766,.008,1.201),(s*.766,.008,1.25),
              [(0,.026),(.35,.03),(.7,.021),(1,.002)])
    _bar('Low stretcher','Walnut',(-.852,0,.182),(.852,0,.182),.077,.086)
    for i in range(-3,4):
        _bar('Work plank','Oak' if i%3 else 'Walnut',
             (-.905,i*.14,.661),(.905,i*.14,.661),.139,.066,.004)
        for s in (-1,1):
            _rod('Peg','Soot',(s*.763,i*.14,.683),(s*.763,i*.14,.695),.009,8)
    _bar('Headstock','Peacock',(-.859,.008,1.19),(.859,.008,1.19),.075,.067,.004)
    _bar('Brass rule','Brass',(-.842,-.031,1.201),(.842,-.031,1.201),.004,.008,.001)
    # The board descends to the left through the opening below the painted tree.
    _bar('Slip','Oak',(-.648,.05,.714),(.284,.05,.876),.136,.031)
    for y in (-.02,.12):
        _bar('Slip rail','Oxide',(-.646,y,.737),(.287,y,.899),.015,.022)
    for x,h in [(.22,.155),(-.043,.102)]:
        _box('Ramp block','Soot',x,.05,.694+h*.5,.067,.13,h)
    for y in (-.067,.167):
        _box('Door jamb','Blue',-.456,y,.828,.048,.039,.275)
    _box('Door lintel','Blue',-.456,.05,.967,.052,.273,.042)
    _box('Tree stem','Soot',-.408,.05,.915,.022,.03,.232)
    tree = [(-.098,.933),(-.047,.991),(-.08,.988),(-.028,1.049),(-.045,1.041),
            (0,1.105),(.043,1.046),(.025,1.049),(.079,.984),(.05,.99),(.098,.933)]
    _loft('Painted fir','Peacock',[[(x,.05+y,z) for y,z in reversed(tree)]
                                   for x in (-.423,-.393)],.003)
    _box('Tree stripe','Brass',-.391,.05,.976,.005,.011,.147,.001)
    _loft('River stone','Flint',[
        [(.094+rx*cos(i*tau/9),.049+ry*sin(i*tau/9),z+.004*cos(i*3))
         for i in range(9)] for rx,ry,z in ((.031,.022,.859),(.051,.041,.895),
                                          (.039,.032,.922),(.014,.008,.931))],.005)
    _rod('Staff','Brass',(.54,.059,.694),(.54,.059,1.13),.009)
    _rod('Crosspiece','Oak',(.411,.059,1.031),(.661,.059,1.031),.01)
    _loft('Signal silk','Wool',[
        [(x,.059+.019*sin(98*x+z*2)+side,z+.014*sin(31*x)*(1-z))
         for x,side in [(x,-.001) for x in [i*.01 for i in range(43,66)]]+
                       [(x,.001) for x in [i*.01 for i in reversed(range(43,66))]]]
        for z in (.852,.889,.948,.991,1.03)],smooth=True)
    # The three operating ends lead to separate handles at the front of the bench.
    for x,key,h in [(-.408,'Flax',1.08),(.094,'Soot',.92),(.54,'Wool',1.031)]:
        for y in (-.352,.05):
            _turn('Guide wheel','Brass',(x-.022,y,1.106),(x+.022,y,1.106),
                  [(0,.037),(.18,.037),(.26,.029),(.74,.029),(.82,.037),(1,.037)])
            _rod('Guide pin','Iron',(x-.048,y,1.106),(x+.048,y,1.106),.009,8)
            for s in (-1,1):
                _box('Guide shackle','Walnut',x+s*.03,y,1.135,.014,.031,.084,.002)
        _bar('Sheave rail','Walnut',(x,-.39,1.165),(x,.11,1.165),.077,.032)
        _cord('Lift line',key,[(x,.064,h),(x,.079,1.107),(x,.069,1.129),
                               (x,.05,1.136),(x,-.352,1.136),(x,-.373,1.128),
                               (x,-.383,1.107),(x,-.383,.821)],.005)
        _turn('Handle',key,(x,-.383,.779),(x,-.383,.833),
              [(0,.019),(.39,.019),(.68,.013),(.8,.019),(1,.014)],10,.001)
        _rod('Handle ring','Brass',(x,-.383,.808),(x,-.383,.817),.018,12,.001)
    for i in range(4):
        z = .868+i*.046
        _turn('Tarred knot','Soot',(.094,-.383,z),(.094,-.383,z+.022),
              [(0,.007),(.3,.013),(.6,.012),(1,.007)],9)
    for i in range(14):
        a = i*tau/14
        _rod('Fringe','Wool',(.54+.008*cos(a),-.383+.008*sin(a),.79),
             (.54+.028*cos(a),-.383+.028*sin(a),.721+.006*sin(i*5)),.005,5)
    _box('Paint sample','Blue',-.724,-.112,.912,.153,.017,.209)
    _loop('False ring','Brass',[(-.724+.052*cos(i*tau/34),-.121,.921+.052*sin(i*tau/34))
                                 for i in range(34)],.004)


def _study():
    assert bpy.app.background
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    for create, x, y, yaw, scale, limit in [
        (drum,-1.18,1.52,-.56,1,(1.72,1.21,1.11)),
        (model,1.17,1.50,-.68,1,(1.9,1.1,1.25)),
        (shoe,-1.18,-1.85,-.79,4.24,(.14,.33,.25)),
        (stool,1.17,-1.84,.26,2.2,(.45,.45,.46))]:
        before = set(scene.objects)
        create()
        bpy.context.view_layer.update()
        parts = set(scene.objects)-before
        vertices = [obj.matrix_world @ v.co for obj in parts for v in obj.data.vertices]
        bounds = [(min(axis),max(axis)) for axis in zip(*vertices)]
        dims = [round(b-a,4) for a,b in bounds]
        print(create.__name__, len(parts), 'meshes', dims, 'bounds', bounds,flush=True)
        assert abs(bounds[2][0]) < .001 and all(d <= k for d,k in zip(dims,limit))
        transform = (Matrix.Translation((x,y,0)) @ Matrix.Rotation(yaw,4,'Z')
                     @ Matrix.Scale(scale,4))
        for obj in parts:
            obj.matrix_world = transform @ obj.matrix_world
    floor = _box('Slate surface','Flint',0,0,-.055,80,80,.11)
    mat = bpy.data.materials.new('Slate')
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.022,.03,.039,1)
    floor.data.materials[0] = mat
    scene.world = bpy.data.worlds.new('Overcast')
    scene.world.color = (.16,.2,.31)
    for xyz,color,watts,size in [
            ((-3,-4,5),(1,.84,.69),520,2.4),
            ((3,4,4),(.7,.83,1),845,2.7),
            ((4,-2,3),(1,.91,.78),185,2.4)]:
        bpy.ops.object.light_add(type='AREA',location=xyz)
        lamp = bpy.context.object
        lamp.rotation_euler = (-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
        lamp.data.color,lamp.data.energy,lamp.data.size = color,watts,size
    bpy.ops.object.camera_add(location=(0,-9,5.4))
    cam = scene.camera = bpy.context.object
    cam.rotation_euler = (Vector((0,0,.496))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type,cam.data.ortho_scale = 'ORTHO',5.26
    scene.render.engine = 'CYCLES'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.resolution_x,scene.render.resolution_y = 1920,1380
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.filepath = str(Path(__file__).resolve().with_suffix('.png'))
    scene.render.use_stamp = False
    bpy.ops.render.render(write_still=True)
    # Preserve the rendered pixels and colour profile, omit Blender session data.
    path = Path(scene.render.filepath)
    raw = path.read_bytes()
    png = bytearray(raw[:8])
    i = 8
    while i < len(raw):
        end = i + 12 + int.from_bytes(raw[i:i+4], 'big')
        if raw[i+4:i+8] not in (b'eXIf', b'iTXt', b'tEXt', b'zTXt'):
            png.extend(raw[i:end])
        i = end
    path.write_bytes(png)


if __name__ == '__main__':
    _study()
