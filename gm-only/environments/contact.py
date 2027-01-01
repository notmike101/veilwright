"""Offline contact handoff. No binary execution or native files."""
from collections import Counter
import json
import banks
import cook
from physics import shell
from cook import require


def cycle(p):
    return min(p[i:]+p[:i] for i in range(len(p)))


def expected(plan):
    rows = plan['deck']
    require(len(rows)==10 and all(len(s)==13 for s in rows), 'Deck dimensions')
    walk, boxes = set(), set()
    h = 0
    for j, row in enumerate(rows):
        low = round(h - (plan['drop'] if '=' in row else 0), 5)
        for i, mark in enumerate(row):
            if mark in banks.BLOCKED:
                boxes.add((i,j))
                continue
            x,z = 2*i-13, 2*j-4
            a,b,c,d = (x,low,z+2),(x+2,low,z+2),(x+2,h,z),(x,h,z)
            walk.update([cycle((a,b,c)),cycle((a,c,d))])
            for u,v in ((i-1,j),(i+1,j),(i,j-1),(i,j+1)):
                if not (0<=u<13 and 0<=v<10):
                    boxes.add((u,v))
        h = low
    # Validate each solid separately. Diagonally adjacent boxes can share one
    # vertical edge, so the combined static skin need not be one manifold.
    exterior = set()
    for i,j in sorted(boxes):
        x,z = 2*i-13, 2*j-4
        verts, faces = shell([dict(min=[x,-1.5,z],max=[x+2,4.5,z+2])])
        for a,b in zip(faces[::2],faces[1::2]):
            quad = tuple(verts[k] for k in (*a,b[-1]))
            other = cycle(quad[::-1])
            if other in exterior:
                exterior.remove(other)
            else:
                exterior.add(cycle(quad))
    return walk, exterior, boxes


def join_corners(boxes):
    """Close checkerboard contacts without moving any path or marker."""
    solids=[]
    for i,j in sorted(boxes):
        x,z=2*i-13,2*j-4
        solids.append(dict(min=[x,-1.5,z],max=[x+2,4.5,z+2]))
    joins=[]
    for i in range(14):
        for j in range(11):
            if not (((i,j) in boxes)==((i-1,j-1) in boxes)!=
                    ((i-1,j) in boxes)==((i,j-1) in boxes)):
                continue
            # A border contact needs a bridge on the outside only. Interior
            # corners take 125 mm from each diagonal, leaving 875 mm to axes.
            x,z=2*i-13,2*j-4
            lo=[x-.125,-1.5,z-.125]
            hi=[x+.125,4.5,z+.125]
            if j==0: hi[2]=z
            elif j==10: lo[2]=z
            elif i==0: hi[0]=x
            elif i==13: lo[0]=x
            joins.append(dict(min=lo,max=hi))
    return solids,joins


def read(path, native):
    points, faces = [], []
    for line in path.read_text(encoding='ascii').splitlines():
        tag,*data = line.split()
        if tag=='v':
            x,y,z = map(float,data)
            require(max(map(abs,(x,y,z)))<20, 'Local vertex exceeds exporter limit')
            points.append((x,y,z) if native else (x,z,-y))
        elif tag=='f':
            face = tuple(int(k)-1 for k in data)
            require(all(0<=k<len(points) for k in face), 'Triangle index')
            faces.append(face)
        elif native:
            require(line=='o '+path.stem,'Unexpected collision record')
        else:
            require(line in ('mtllib ../bank.mtl','usemtl stone'), 'Unexpected source record')
    require(len(points)==len(set(points))==len({i for f in faces for i in f}), 'Unwelded or orphan vertex')
    return points,faces


def export(src,dest):
    require(__debug__, 'Enable physics shell assertions')
    require(dest.is_dir() and not any(dest.iterdir()), 'Need empty contact directory')
    plan = json.loads((src/'map.json').read_bytes())
    parts = []
    deck,barriers,boxes=expected(plan)
    for name, surface in zip(cook.NAMES, (deck,barriers), strict=True):
        walk = name=='VW_Walk'
        obj = src/('walk.obj' if walk else 'barriers.obj')
        points, faces = read(obj,False)
        require(len(faces)==len(surface)>0 and
                {cycle(tuple(points[k] for k in face)) for face in faces}==surface,
                f'{name} surface or winding differs from deck')
        triangles = [(f[0],f[i],f[i+1]) for f in faces for i in range(1,len(f)-1)]
        joins=[]
        if not walk:
            solids,joins=join_corners(boxes)
            if joins:
                points,triangles=shell(solids+joins)
        edges = Counter((f[i-1],f[i]) for f in triangles for i in range(3))
        if not walk:
            require(all(edges[b,a]==n==1 for (a,b),n in edges.items()), 'Open barrier')
        target = dest/(name+'.obj')
        with target.open('x',encoding='ascii',newline='\n') as out:
            print('o',name,file=out)
            for pt in points:
                print('v',*pt,file=out)
            for a,b,c in triangles:
                print('f',a+1,b+1,c+1,file=out)
        require(read(target,True)==(points,triangles),'Oriented OBJ readback')
        parts.append(dict(name=name,walkOn=walk,vertices=len(points),triangles=len(triangles),
                          min=list(map(min,zip(*points))),max=list(map(max,zip(*points))),
                          sharedEdges=sum(n==2 for n in edges.values())//2,joins=joins,
                          hashes=dict(obj=cook.digest(target),source=cook.digest(obj))))
    info = dict(level=plan['level'],axes='Y up, [x,z,-y]',unit='m',position=[13,2,4],parts=parts)
    with (dest/'physics.json').open('x',encoding='ascii',newline='\n') as f:
        json.dump(info,f,indent=2)
    require(cook.inputs(dest)==parts,'Cook manifest readback')
    return info
