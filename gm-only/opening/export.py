"""GM only. Export the opening workshop as separate static Collada candidates."""
from math import hypot, isfinite
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

import bpy
from mathutils import Vector

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import props

# Stable UV0 tile order, left to right from lower left. Keep in sync with export.md.
tiles = ('Walnut', 'Oak', 'Soot', 'Flat cut', 'Peacock',
         'Blue', 'Oxide', 'Iron', 'Brass', 'Tin',
         'Hemp', 'Flax', 'Wool', 'Hide', 'Wax',
         'Felt', 'Varnish', 'Flint')


def yup(v):
    return v.x, v.z, -v.y


def geometry():
    """Emit shared corners, splitting only at seams or normal discontinuities."""
    corners, indices = {}, []
    for obj in bpy.context.scene.objects:
        if obj.name.startswith('Laid strand'):
            continue  # Microscopic yarn overlay. Keep the complete wound hawser.
        mesh = obj.data  # Base mesh without cosmetic bevels.
        mesh.calc_loop_triangles()
        tile = tiles.index(mesh.materials[0].name.removeprefix('Wing | '))
        normal_matrix = obj.matrix_world.to_3x3().inverted().transposed()
        xyz = [v.co.copy() for v in mesh.vertices]
        low = tuple(map(min, zip(*xyz)))
        span = [max(b-a,1e-7) for a,b in zip(low,map(max,zip(*xyz)))]
        for tri in mesh.loop_triangles:
            if tri.area < 1e-12:
                continue
            n = tri.normal
            axis = max(range(3), key=lambda i: abs(n[i]))
            u, v = (axis+1)%3, (axis+2)%3
            if n[axis] < 0:
                u, v = v, u
            for i, j in zip(tri.vertices, tri.loops):
                p = xyz[i]
                normal = normal_matrix @ mesh.corner_normals[j].vector
                s = (tile%5 + .05 + .9*(p[u]-low[u])/span[u])/5
                t = (tile//5 + .05 + .9*(p[v]-low[v])/span[v])/4
                key = (*yup(obj.matrix_world @ p), *yup(normal.normalized()), s, t)
                indices.append(corners.setdefault(key, len(corners)))
    return list(corners), indices


def collada(name, corners, indices):
    # The three streams use the same corner index, as in ../dial.py.
    def source(key, start, axes):
        stride = len(axes)
        values = ' '.join(f'{x:.9g}' for row in corners for x in row[start:start+stride])
        params = ''.join(f'<param name="{axis}" type="float"/>' for axis in axes)
        return (f'<source id="{key}"><float_array id="{key}-data" count="{len(corners)*stride}">{values}</float_array>'
                f'<technique_common><accessor source="#{key}-data" count="{len(corners)}" stride="{stride}">'
                f'{params}</accessor></technique_common></source>')

    p = ' '.join(f'{i} {i} {i}' for i in indices)
    return f"""<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">
<asset><unit name="meter" meter="1"/><up_axis>Y_UP</up_axis></asset>
<library_geometries><geometry id="{name}-mesh" name="{name}"><mesh>
{source('pos',0,'XYZ')}{source('norm',3,'XYZ')}{source('uv',6,'ST')}
<vertices id="verts"><input semantic="POSITION" source="#pos"/></vertices>
<triangles count="{len(indices)//3}"><input semantic="VERTEX" source="#verts" offset="0"/>
<input semantic="NORMAL" source="#norm" offset="1"/><input semantic="TEXCOORD" source="#uv" offset="2" set="0"/>
<p>{p}</p></triangles></mesh></geometry></library_geometries>
<library_visual_scenes><visual_scene id="Scene"><node id="{name}" name="{name}" type="NODE">
<instance_geometry url="#{name}-mesh"/></node></visual_scene></library_visual_scenes>
<scene><instance_visual_scene url="#Scene"/></scene></COLLADA>"""


def check(path, size, count):
    root = ET.parse(path).getroot()
    asset = root.find('{*}asset')
    assert [tag.tag.split('}')[-1] for tag in asset] == ['unit', 'up_axis']
    assert asset.find('{*}unit').get('meter') == '1' and asset.findtext('{*}up_axis') == 'Y_UP'
    mesh, = root.findall('.//{*}geometry')
    assert mesh.get('name') == path.stem
    assert root.find('.//{*}instance_geometry').get('url') == '#' + mesh.get('id')
    assert not any(el.get(k) and not el.get(k).startswith('#') for el in root.iter() for k in ('url','source'))

    def read(key, stride):
        src = mesh.find(f".//{{*}}source[@id='{key}']")
        data = src.find('{*}float_array')
        values = list(map(float, data.text.split()))
        assert all(map(isfinite, values))
        assert len(values) == int(data.get('count')) == stride * int(src.find('.//{*}accessor').get('count'))
        return [values[i:i+stride] for i in range(0,len(values),stride)]
    xyz, normals, uv = read('pos',3), read('norm',3), read('uv',2)
    assert 0 < len(xyz) == len(normals) == len(uv) < 65536
    assert all(abs(hypot(*n)-1) < 1e-5 for n in normals)
    assert all(0 <= x <= 1 for pair in uv for x in pair)
    dims = [round(max(axis)-min(axis),4) for axis in zip(*xyz)]
    assert all(abs(a-b) < .001 for a,b in zip(dims,size)) and abs(min(v[1] for v in xyz)) < .001
    faces, = mesh.findall('.//{*}triangles')
    assert [el.get('semantic') for el in faces.findall('{*}input')] == ['VERTEX','NORMAL','TEXCOORD']
    assert faces.find("{*}input[@semantic='TEXCOORD']").get('set') == '0'
    stream = list(map(int, faces.findtext('{*}p').split()))
    assert len(stream) == 9 * int(faces.get('count')) == 9 * count > 0
    assert stream[0::3] == stream[1::3] == stream[2::3]
    assert min(stream) == 0 and max(stream) == len(xyz)-1
    for i in range(0,len(stream),9):
        tri = stream[i:i+9:3]
        a,b,c = (Vector(xyz[j]) for j in tri)
        assert (b-a).cross(c-a).length > 0
        s,t,u = (Vector(uv[j]) for j in tri)
        assert abs((t-s).cross(u-s)) > 0
    print(path.name, dims, len(xyz), 'corners', count, 'triangles', flush=True)


if __name__ == '__main__':
    assert bpy.app.background and __debug__
    out = here.parents[1] / '.local' / 'opening' / 'geometry'
    for build, size in [(props.shoe,(.130,.244,.315)),(props.drum,(1.568,1.015,1.184)),
                        (props.model,(1.810,1.250,.979)),(props.stool,(.436,.451,.436))]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        build()
        bpy.context.view_layer.update()
        corners, indices = geometry()
        path = out / ('VW_' + build.__name__.title() + '.dae')
        if path.resolve() != path or (path.exists() and path.stat().st_nlink != 1):
            raise ValueError('Use physical project paths')
        out.mkdir(parents=True,exist_ok=True)
        path.write_text(collada(path.stem,corners,indices),encoding='utf-8')
        check(path,size,len(indices)//3)
