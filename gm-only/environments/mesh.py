"""Original visual inputs. Rotation baked once, translation only at placement."""
from hashlib import sha256
from math import isfinite, sin
from pathlib import Path
from random import Random
import sys
import patina, shore
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'opening'))
from convert import collada, physical, streams
from carve import cross, unit, PALETTE


def palette(path):
    colors = {}
    for record in physical(path).read_text(encoding='ascii').strip().split('\n\n'):
        tag, key, kd, *rgb = record.split()
        expected = [f'{(v/255)**2.2:.5f}' for v in bytes.fromhex(PALETTE[key])]
        if (tag,kd)!=('newmtl','Kd') or key in colors or rgb!=expected:
            raise ValueError(record)
        colors[key] = tuple(bytes.fromhex(PALETTE[key]))
    if colors.keys()!=PALETTE.keys() or len(colors)>40:
        raise ValueError('Unexpected palette')
    return colors


def check_dest(dest):
    if not physical(dest).is_relative_to(HERE.parents[1]/'.local') or any(dest.iterdir()):
        raise ValueError('Use a fresh physical subdirectory of .local')


def atlas(bank_mtl_path, dest):
    """5 by 8 lower-left swatches. Two per original 5 by 4 converter tile."""
    from PIL import Image
    check_dest(dest)
    colors = palette(bank_mtl_path)
    images = {key:Image.new('RGB',(640,1024)) for key in ('Color','RMH','Normal')}
    rng = Random(23)
    for i,(key,rgb) in enumerate(colors.items()):
        metal = key in ('iron','brass')
        wood = key in ('timber','oak','bark','pine')
        tile = Image.new('RGB',(128,128))
        for y in range(128):
            for x in range(128):
                h = rng.uniform(-.04,.04) + (.084*sin(y*.79+sin(x*.08)) if wood else 0)
                tile.putpixel((x,y),tuple(min(255,round(c*(1+h))) for c in rgb))
        a,b = i%5*128,(7-i//5)*128
        images['Color'].paste(tile,(a,b))
        images['RMH'].paste((93,213,128) if metal else (188,0,128),(a,b,a+128,b+128))
        images['Normal'].paste((128,128,255),(a,b,a+128,b+128))
    if len(colors) != patina.FIRST or len(colors)+len(patina.SWATCH)>40:
        raise ValueError("Unexpected shore atlas layout")
    patina.fill(images)
    hashes = {}
    for name,image in images.items():
        path = dest/(name+'.png')
        with path.open('xb') as out:
            image.save(out,format='PNG')
        with Image.open(path) as loaded:
            if loaded.tobytes()!=image.tobytes():
                raise ValueError('Texture readback')
        hashes[path.name] = sha256(path.read_bytes()).hexdigest()
    return dict(swatches=list(colors)+['shore/'+name for name in patina.SWATCH], grid=[5,8], origin='lower-left', sha256=hashes)


def visual(path, target, colors):
    positions, corners, indices, counts = [], {}, [], {}
    fans = []
    pilot = path.parent.name in shore.PILOTS
    tiles = colors + list(patina.SWATCH)
    mat = None
    for line in physical(path).read_text(encoding='ascii').splitlines():
        kind,*values = line.split()
        if kind=='mtllib' and values==['../bank.mtl']:
            continue
        if kind=='v':
            x,y,z = map(float,values)
            if not all(map(isfinite,(x,y,z))):
                raise ValueError(line)
            positions.append((x,z,-y))
        elif kind=='usemtl':
            mat, = values
            tile = tiles.index(mat, patina.FIRST if pilot and mat in patina.SWATCH else 0)
        elif kind=='f' and mat and len(values)>=3:
            ids = list(map(int,values))
            if min(ids)<1 or max(ids)>len(positions) or len(set(ids))!=len(ids):
                raise ValueError(line)
            face = [positions[j-1] for j in ids]
            counts[mat] = counts.get(mat,0)+len(face)-2
            # Choose a single chart for the fan. The unnormalized crosses weight
            # the projection by area, while shading still uses each triangle's normal.
            edges = [tuple(x-y for x,y in zip(p,face[0])) for p in face[1:]]
            normals = [cross(b,c) for b,c in zip(edges,edges[1:])]
            area = tuple(map(sum,zip(*normals)))
            axes = sorted(range(3),key=lambda d:abs(area[d]),reverse=True)
            for axis in axes:
                if all(n[axis]*area[axis]>0 for n in normals):
                    break
            else:
                raise ValueError('No consistently oriented face projection')
            u,v = (axis+1)%3,(axis+2)%3
            if area[axis]<0:
                u,v = v,u
            bounds = [(min(a),max(a)-min(a)) for a in zip(*face)]
            timber = pilot and mat in ('oak','pine','timber','bark')
            rotate = timber and bounds[v][1] > bounds[u][1]
            chart = []
            for p in face:
                du = .84*(p[u]-bounds[u][0])/bounds[u][1]
                dv = .84*(p[v]-bounds[v][0])/bounds[v][1]
                if rotate:
                    du,dv = dv,.84-du
                chart.append(((tile%5+.08+du)/5, (tile//5+.08+dv)/8))
            if len(normals)>1:
                fans.append((len(indices),len(normals)))
            for j,normal in enumerate(normals,1):
                n = unit(normal)
                for k in (0,j,j+1):
                    key = (*face[k],*n,*chart[k])
                    indices.append(corners.setdefault(key,len(corners)))
        else:
            raise ValueError(line)
    if len(corners)>65535:
        raise ValueError('Split visual before conversion')
    with target.open('xb') as out:
        out.write(collada(target.stem,corners,indices).encode('ascii'))
    # Exercise the existing pre-conversion checks on an in-memory copy only.
    attrs = streams(ET.parse(target),target.stem,prepare=True)
    if len(attrs['VERTEX'])!=len(indices):
        raise ValueError('Corner count')
    uv = attrs['TEXCOORD']
    for start,size in fans:
        for i in range(start+3,start+3*size,3):
            if uv[i]!=uv[start] or uv[i+1]!=uv[i-1]:
                raise ValueError('Split UV inside face')
    readback = {}
    for u,v in attrs['TEXCOORD']:
        tile = int(u*5)+5*int(v*8)
        key = tiles[tile]
        if (tile >= patina.FIRST) != (pilot and key in patina.SWATCH):
            raise ValueError('Wrong atlas variant')
        readback[key] = readback.get(key,0)+1
    if readback!={k:v*3 for k,v in counts.items()}:
        raise ValueError('UV material mismatch')
    return dict(file=target.name, sha256=sha256(target.read_bytes()).hexdigest(),
                triangles=len(indices)//3, corners=len(corners), by_material=counts,
                bounds=[[min(axis),max(axis)] for axis in zip(*attrs['VERTEX'])])


def export(src, dest):
    check_dest(dest)
    if not src.name.isascii() or not src.name.isalnum():
        raise ValueError('Scene code')
    colors = list(palette(src.parent/'bank.mtl'))
    meshes = {}
    for part in ('setpiece','floor','dressing'):
        target = dest/f'VW_{src.name}_{part.title()}.dae'
        meshes[part] = visual(src/(part+'.obj'),target,colors)
    return dict(basis='Y_UP metres (x,z,-y)', placement=[13,2,4], meshes=meshes,
                triangles=sum(m['triangles'] for m in meshes.values()))
