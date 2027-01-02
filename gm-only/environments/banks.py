"""Day one independent environment sources. Build with Python 3.12."""
import json
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from tempfile import mkdtemp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'opening'))
import day_one
import shore
import dawn, noon, dusk
from carve import Mesh, PALETTE, dressing, paving

BLOCKED = '#B~cwtps'
DIRECTIONS = [(1,0),(-1,0),(0,1),(0,-1)]


def layouts():
    lines = (HERE/'banks.txt').read_text(encoding='utf-8-sig').splitlines()
    plan, _ = day_one.build()
    if len(lines) != 11 * len(plan['scenes']):
        raise ValueError('Map count')
    for i, row in enumerate(plan['scenes']):
        scene, material, drop, *keys = lines[i*11].split()
        if scene != row['scene'] or keys != row['controls']:
            raise ValueError('Campaign order')
        items = [p for p in plan['placements'] if p['scene']==scene]
        yield row, items, material, float(drop), lines[i*11+1:i*11+11]


def neighbours(p):
    x,y = p
    return {(x+i,y+j) for i,j in DIRECTIONS}


def flood(start, free):
    seen, queue = {start}, [start]
    for point in queue:
        for other in sorted((neighbours(point) & free) - seen):
            queue.append(other)
            seen.add(other)
    return seen


def routes(grid, count):
    if len(grid)!=10 or any(len(row)!=13 for row in grid):
        raise ValueError('Bounds')
    cells = {(i,j):k for j,row in enumerate(grid) for i,k in enumerate(row)}
    marks = {k:p for p,k in cells.items() if k not in BLOCKED+'.='}
    if (count>10 or set(marks) != set('LRGX'+'1234567890'[:count]) or
            any(list(cells.values()).count(k)!=1 for k in marks)):
        raise ValueError('Missing, duplicate or foreign station')
    if {p for p,k in cells.items() if k=='B'} != {(x,y) for x in range(4,9) for y in (0,1)}:
        raise ValueError('Set footprint')
    # Block the whole control cell, even though the item only occupies its centre.
    free = {p for p,k in cells.items() if k not in BLOCKED and not k.isdigit()}
    approaches = [neighbours(marks[str((i+1)%10)]) & free for i in range(count)]
    if flood(marks['L'],free)!=free or any(len(a)<2 for a in approaches):
        raise ValueError('Isolated floor or single-sided use')
    for actor in 'LR':
        for occupied in free-{marks[actor],marks['G']}:
            reach = flood(marks[actor], free-{occupied,marks['G']})
            if (occupied!=marks['X'] and marks['X'] not in reach) or any(not reach & a for a in approaches):
                raise ValueError(f'Blocked approach {actor} {occupied}')
    return cells, marks, approaches


def shoreline(props, rng, index):
    # The silhouette sits behind the playing boundary.
    from math import cos, sin, tau

    def rock(mat, x, y, z, w, d, h):
        ring = [(x+w*cos(i*tau/7), y+d*sin(i*tau/7), z+rng.uniform(-.12,.12)*h)
                for i in range(7)]
        top = [(x+(a-x)*.61, y+(b-y)*.61, c+h*.61) for a,b,c in ring]
        bottom = [(a,b,z-h*.7) for a,b,_ in ring]
        for i in range(7):
            props.face(mat,[bottom[i-1],bottom[i],top[i],top[i-1]])
        for i in range(7):
            props.face(mat,[top[i-1],top[i],(x+.17*w,y,z+h*.83)])

    inland = index in (1,2,3,4,9)
    for i in range(-12,13):
        x = i*1.55
        y = rng.uniform(6.5,8.6) if inland else rng.uniform(10,13)
        h = rng.uniform(1.2,3.5) if inland else rng.uniform(.4,1.7)
        rock(rng.choice(['slate','ash','stone']),x,y,-.58,1.8,2.3,3)
        rock('moss',x,y,.45,1.84,2.16,h)
        if abs(i)>3 and rng.random()<.72:
            high = h+rng.uniform(2,5)
            props.tube('bark',(x,y,0),(x+.28,y,high),.19,7)
            for side in (-1,1):
                tip = (x+side*.94,y+.27,high-.38)
                props.beam('bark',(x,y,high-2.3),tip,.11)
                rock(rng.choice(['leaf','moss']),*tip,1.43,1.68,1.87)
            rock('leaf',x,y,high+.54,1.46,1.6,2.2)
    for side in (-1,1):
        if inland or side==(1 if index in (5,6,7,10) else -1):
            for i in range(13):
                x,y = side*rng.uniform(15.4,16.6),5-i*1.8
                rock('slate',x,y,-.65,2.32,2.2,rng.uniform(1.4,3.9))
                for j in range(12):
                    a,b = x-side*rng.uniform(.5,2),y+rng.uniform(-.8,.8)
                    props.face('reed',[(a-.07,b,-1.42),(a+.07,b,-1.42),(a+.33,b,.79)])


def build(row, items, material, drop, grid, art=None):
    scene = row['scene']
    index = int(scene[1:])-1
    cells, marks, approaches = routes(grid,len(items))
    slopes = [j for j,s in enumerate(grid) if '=' in s]
    if bool(slopes)!=(drop>0) or not 0<=drop<=.64 or len(slopes)>2 or any(k in slopes for _,k in marks.values()):
        raise ValueError('Slope or landing')
    lips = [4-2*j for j in slopes]

    def grade(y):
        return -drop * sum(min(1,max(0,(lip-y)/2)) for lip in lips)

    def pos(p):
        i,j = p
        return 2*i-12, 3-2*j

    def native(p):
        x,y = pos(p)
        return [13+x,round(2+grade(y),4),4-y]

    def place(i, item):
        pad = marks[str((i+1)%10)]
        x,y = pos(pad)
        stops = []
        for cell in sorted(approaches[i] - {marks['G']}):
            dx,dy = (a-b for a,b in zip(cell,pad))
            stops.append([13+x+1.5*dx,round(2+grade(y-1.5*dy),4),4-y+1.5*dy])
        return dict(item, at=native(pad), approaches=stops)

    rng = Random(418+index if not art else scene)
    setpiece, floor, props, walk, barriers = [Mesh() for _ in range(5)]
    if art:
        art.build(scene,setpiece)
    else:
        (dawn,noon,dusk)[index//4].build(scene,setpiece)
    pilot = scene in shore.PILOTS
    wood = material == "plank"
    if pilot:
        (shore.crane if wood else shore.ruin)(setpiece)
    if not all(-5<=x<=5 and 0<=y<=4 and 0<=z<=6 for x,y,z in setpiece.points):
        raise ValueError('Architecture outside reserved footprint')
    lamps, solids = [], []
    for p,k in cells.items():
        x,y = pos(p)
        h = grade(y)
        if pilot and k not in '~B#':
            shore.paving(floor,wood,x,y,grade,rng)
        elif k not in '~B#':
            paving(floor,art.surface(material,p) if art else material,x,y,grade,rng)
        if not pilot and k not in '~B':
            for i,j in DIRECTIONS:
                if cells.get((p[0]+i,p[1]-j),'~')=='~':
                    edge = [(x+i+j*t,y+j-i*t) for t in (-1,1)]
                    floor.face('timber' if material=='plank' else 'ash',
                               [(u,v,grade(v)-.01) for u,v in edge] +
                               [(u,v,-1.7) for u,v in reversed(edge)])
        if k in BLOCKED:
            barriers.box('stone',x,y,1.5,2,2,6)
            if k not in '~B':
                if p[1] in slopes:
                    props.box('ash',x,y,h,1.9,1.94,drop+.04)
                    h += drop/2+.02
                if pilot:
                    shore.clutter(props,k,x,y,h,rng)
                elif not art or not art.prop(props,k,x,y,h,rng):
                    dressing(props,k,x,y,h,rng)
                solids.append([k,13+x,round(2+h,4),4-y])
            if k=='t':
                lamps.append([x+.45,y,h+2])
            continue
        corners = [(x+i,y+j,grade(y+j)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        walk.face('stone',corners[:3])
        walk.face('stone',[corners[j] for j in (0,2,3)])
        for i,j in DIRECTIONS:
            if (p[0]+i,p[1]-j) not in cells:
                barriers.box('stone',x+2*i,y+2*j,1.5,2,2,6)
            if cells.get((p[0]+i,p[1]-j),'~')=='~':
                # A pale coping at the water boundary. Both endpoints follow grade.
                a,b = [(x+i+j*t,y+j-i*t) for t in (-1,1)]
                if pilot:
                    shore.edge(props,a,b,grade,wood,rng)
                    continue
                def top(u,v):
                    return u,v,grade(v)+.035
                props.beam('oak' if material=='plank' else 'lime',top(*a),top(*b),.06)
                for u,v in (a,b):
                    props.tube('timber',(u,v,-1.55),top(u,v),.09,7)
        if k=='X':
            props.box('teal',x,y,h+.009,1.64,1.58,.018)
            for dx in (-.36,.05,.46):
                for dy in (-.21,.21):
                    props.box('linen',x+dx,y+dy,h+.028,.55,.095,.018,-.94 if dy>0 else .94)
        if k.isdigit():
            if pilot:
                props.box('ink',x,y,h+.003,.99,.99,.006)
                props.box('teal',x,y,h+.008,.74,.72,.005)
                props.box('brass',x,y,h+.014,.26,.26,.008,.7854)
            # Subtle inlaid brass brackets. Real lever meshes are not redistributed.
            for dx in (-.42,.42):
                props.box('brass',x+dx,y,h+.012,.07,.88,.024)
                for dy in (-.41,.41):
                    props.box('brass',x+dx*.72,y+dy,h+.012,.27,.065,.024)
    floor.box(art.base if art else 'water',0,-6,-1.49,84,70,.1)
    for _ in range(0 if art else 360):
        props.box('teal',rng.uniform(-17,17),rng.uniform(-20,6),-1.44,rng.uniform(.1,1.6),.038,.02)
    foundation = 'timber' if material=='plank' else 'stone'
    floor.box(foundation,0,2,-.84,10,4,1.68)
    for dx in range(-4,5,2):
        props.box('oak' if material=='plank' else 'ash',dx,.09,-.48,1.97,.24,.95)
    if pilot:
        shore.waterside(props,wood,rng)
    elif art:
        art.horizon(props,rng)
    else:
        shoreline(props,rng,index)
    for mesh in (setpiece,floor,props,barriers):
        mesh.weld()
    level = 'VW_Bank_'+scene
    phase = art.phase if art else index//4
    data = dict(**row, level=level, deck=grid, surface=material, drop=drop,
                actors={key:native(marks[key]) for key in 'LRGX'},
                placements=[place(i,item) for i,item in enumerate(items)], solids=solids,
                lamps=lamps, sun=[27,15,6][phase], phase=phase)
    return data,dict(setpiece=setpiece, floor=floor, dressing=props, walk=walk, barriers=barriers)


def dump(value):
    return (json.dumps(value,indent=2,sort_keys=True)+'\n').encode()


def sources(entries=layouts):
    colors = []
    for key, color in PALETTE.items():
        rgb = ' '.join(f'{(v/255)**2.2:.5f}' for v in bytes.fromhex(color))
        colors.append(f'newmtl {key}\nKd {rgb}\n')
    yield 'bank.mtl','\n'.join(colors).encode('ascii')
    for layout in entries():
        data, meshes = build(*layout)
        prefix = data['scene']+'/'
        yield prefix+'map.json',dump(data)
        for name,mesh in meshes.items():
            yield prefix+name+'.obj',mesh.obj()
        for item in data['placements']:
            yield prefix+'Items/'+item['id']+'.lsx',day_one.item_xml(item,data['level'])


def write(entries=layouts, prefix='banks-'):
    root = HERE.parents[1]/'.local'
    root.mkdir(exist_ok=True)
    if root.resolve()!=root or root.is_junction():
        raise ValueError('Physical storage only')
    dest = Path(mkdtemp(prefix=prefix,dir=root))
    hashes = {}
    for name,data in sources(entries):
        out = dest/name
        out.parent.mkdir(exist_ok=True,parents=True)
        with out.open('xb') as f:
            f.write(data)
        hashes[name] = sha256(out.read_bytes()).hexdigest()
    (dest/'hashes.json').write_bytes(dump(hashes))
    print(dest, len(hashes), sha256(dump(hashes)).hexdigest())


if __name__=='__main__':
    write()
