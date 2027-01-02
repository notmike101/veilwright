"""Indexed contact interchange for the single static mesh exporter.

VWX1 is project-local data, never a Bullet or PhysX resource. Little-endian
header (magic, point count, face count), float32 XYZ points in cooker space,
then uint32 zero-based triangle triples. Preserve face order and undo the
exporter's Z flip once on readback. No scene translation belongs in this file.
"""
from collections import Counter
from hashlib import sha256
from struct import Struct

HEADER = Struct('<4sII')
POINT = Struct('<3f')
FACE = Struct('<3I')


def require(test, message):
    if not test:
        raise ValueError(message)


def parse(obj, spec):
    require(sha256(obj).hexdigest() == spec['hashes']['obj'], 'OBJ digest')
    lines = obj.decode('ascii').splitlines()
    name = spec['name']
    require(name in ('VW_Walk', 'VW_Barriers') and lines and lines[0] == 'o '+name, 'shape')
    walk = name == 'VW_Walk'
    require(spec['walkOn'] is walk and spec['sharedEdges'] == 0, 'role or corner')
    points, faces, edges = [], [], Counter()
    for line in lines[1:]:
        fields = line.split()
        require(len(fields) == 4, 'record')
        if fields[0] == 'v':
            xyz = tuple(map(float, fields[1:]))
            require(not faces and all(abs(v)<20 for v in xyz), 'local coordinates')
            points.append(POINT.unpack(POINT.pack(*xyz)))
            continue
        require(fields[0] == 'f', 'triangle')
        f = tuple(int(i)-1 for i in fields[1:])
        require(len(set(f)) == 3 and min(f)>=0 and max(f)<len(points), 'index')
        a,b,c = (points[i] for i in f)
        u,v = [tuple(q-p for p,q in zip(a,w)) for w in (b,c)]
        n = tuple(u[i-2]*v[i-1]-u[i-1]*v[i-2] for i in range(3))
        require(any(n) and (not walk or n[1]>0), 'flat or inverted triangle')
        faces.append(f)
        edges.update((f[i-1],f[i]) for i in range(3))
    require(len(faces) == spec['triangles'] > 0 and
            len(points) == len(set(points)) == spec['vertices'] ==
            len({i for f in faces for i in f}), 'counts, weld or orphan')
    for key,fn in [('min',min),('max',max)]:
        require(POINT.pack(*map(fn, zip(*points))) == POINT.pack(*spec[key]), 'bounds')
    require(all(n == 1 and (walk or edges[b,a] == 1)
                for (a,b),n in edges.items()), 'non-manifold or open solid')
    return points, faces


def build(obj, spec):
    points,faces = parse(obj, spec)
    # The exporter welds identical coordinates at first use, independently of OBJ numbering.
    ids = dict.fromkeys(i for face in faces for i in face)
    out = bytearray(HEADER.pack(b'VWX1',len(points),len(faces)))
    for index,source in enumerate(ids):
        ids[source] = index
        x,y,z = points[source]
        out.extend(POINT.pack(x,y,-z))
    for a,b,c in faces:
        out.extend(FACE.pack(ids[a],ids[b],ids[c]))
    return bytes(out)


def verify(data, obj, spec):
    points,faces = parse(obj, spec)
    require(len(data) == HEADER.size + POINT.size*len(points) + FACE.size*len(faces), 'size')
    require(HEADER.unpack_from(data) == (b'VWX1',len(points),len(faces)), 'header')
    stop = HEADER.size + POINT.size*len(points)
    actual = [(x,y,-z) for x,y,z in POINT.iter_unpack(data[HEADER.size:stop])]
    require(set(actual) == set(points), 'coordinates')
    seen = set()
    for f,g in zip(faces,FACE.iter_unpack(data[stop:]),strict=True):
        for i,j in zip(f,g):
            require(j in seen or j==len(seen), 'vertex order')
            require(j<len(actual) and points[i]==actual[j], 'triangle order or winding')
            seen.add(j)
