"""GM only. Convert the original Y-up opening meshes and verify every corner."""
import argparse
from hashlib import sha256
from math import isfinite
import os
from pathlib import Path
from struct import pack, unpack
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

root = Path(__file__).resolve().parents[2]
work = root / '.local' / 'opening'
dest = work / 'converted'
groups = {'geometry': ('VW_Drum', 'VW_Model', 'VW_Shoe', 'VW_Stool'),
          'deck': ('VW_Deck', 'VW_DeckCollision')}
release = '5e02368fb8acafda9b45acba37a3f3bf507fc3d65a083a159abbeab06337190e'
ET.register_namespace('', 'http://www.collada.org/2005/11/COLLADASchema')


def physical(path):
    if path.resolve() != path or (path.is_file() and path.stat().st_nlink != 1):
        raise ValueError(f'Unexpected link at {path.name}')
    return path


def verified_tool(folder):
    archive = physical(folder / 'ExportTool-v1.20.4.zip')
    if sha256(archive.read_bytes()).hexdigest() != release:
        raise ValueError('Wrong ExportTool archive. See docs/probe.md.')
    tools = physical(folder / 'lslib/Packed/Tools')
    with ZipFile(archive) as package:
        expected = {n.removeprefix('Packed/Tools/'): n for n in package.namelist()
                    if n.startswith('Packed/Tools/') and not n.endswith('/')}
        actual = {p.relative_to(tools).as_posix() for p in tools.rglob('*') if p.is_file()}
        if expected.keys() != actual:
            raise ValueError('Use a clean extraction of the verified release')
        for key, name in expected.items():
            if physical(tools / key).read_bytes() != package.read(name):
                raise ValueError(f'Unexpected tool bytes in {key}')
    return tools / 'Divine.exe'


def area(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])


def keep_uv_faces(values,indices,stride,offset):
    # Divine stores U and 1-V as half floats. Split only corners which would
    # collapse or reverse a narrow chart, keeping neighbours untouched.
    def half(x):
        return unpack('e',pack('e',x))[0]
    packed = [(half(u),1-half(1-v)) for u,v in zip(values[::2],values[1::2])]
    for start in range(offset,len(indices),stride*3):
        tri = indices[start:start+stride*3:stride]
        points = [packed[i] for i in tri]
        if area(*points) > 0:
            continue
        options = []
        for k,j in enumerate(tri):
            u,v = values[j*2:j*2+2]
            for x,y in ((u+.00035,v),(u-.00035,v),(u,v+.00035),(u,v-.00035)):
                test = points.copy()
                test[k] = (half(x),1-half(1-y))
                if area(*test) > 0:
                    options.append(((test[k][0]-u)**2+(test[k][1]-v)**2,k,test[k]))
        if not options:
            raise ValueError('UV chart too narrow for this atlas precision')
        _,k,new = min(options)
        indices[start+stride*k] = len(values)//2
        values.extend(new)


def streams(tree, name, prepare=False):
    geo, = tree.findall('.//{*}geometry')
    node, = tree.findall('.//{*}node')
    if (geo.get('name') != name or node.get('name') != name or
            node.find('{*}instance_geometry').get('url') != '#'+geo.get('id')):
        raise ValueError('Unexpected single-mesh binding')
    tri, = geo.findall('.//{*}triangles')
    inputs = tri.findall('{*}input')
    if ({item.get('semantic') for item in inputs} != {'VERTEX', 'NORMAL', 'TEXCOORD'}
            or sorted(int(item.get('offset', '-1')) for item in inputs) != [0, 1, 2]):
        raise ValueError('Expected three distinct vertex, normal and UV input slots')
    stride = len(inputs)
    corners = 3 * int(tri.get('count'))
    indices = list(map(int, tri.findtext('{*}p').split()))
    if len(indices) != stride*corners or not corners:
        raise ValueError('Invalid triangle count')
    attrs = {}
    for item in inputs:
        key = item.get('semantic')
        ref = item.get('source')[1:]
        width = 2 if key == 'TEXCOORD' else 3
        vertices = geo.find('{*}mesh/{*}vertices')
        if ref == vertices.get('id'):
            ref = vertices.find('{*}input').get('source')[1:]
        source = geo.find(f".//{{*}}source[@id='{ref}']")
        data = source.find('{*}float_array')
        values = list(map(float,data.text.split()))
        if (len(values) != int(data.get('count')) or not all(map(isfinite,values))
                or int(source.find('.//{*}accessor').get('stride')) != width):
            raise ValueError(f'Invalid {key} data')
        ids = indices[int(item.get('offset'))::stride]
        if min(ids) < 0 or max(ids)*width+width > len(values):
            raise ValueError('Corner index out of range')
        attrs[key] = [tuple(values[i*width:i*width+width]) for i in ids]
        if not prepare:
            continue
        if key == 'TEXCOORD':
            keep_uv_faces(values,indices,stride,int(item.get('offset')))
            data.set('count',str(len(values)))
            source.find('.//{*}accessor').set('count',str(len(values)//2))
            data.text = ' '.join(map(str,values))
        if key in ('VERTEX','NORMAL'):
            # The 1.20.4 round trip negates X and reverses winding.
            # Invert that transform before its tangent generator sees the mesh.
            values[::3] = [-v for v in values[::3]]
            data.text = ' '.join(map(str,values))
    uv = attrs['TEXCOORD']
    if any(area(*uv[i:i+3]) <= 0 for i in range(0,len(uv),3)):
        raise ValueError('Collapsed or reversed UV triangle')
    if not prepare:
        return attrs
    for i in range(0,len(indices),stride*3):
        a,b,c = i+stride,i+stride*2,i+stride*3
        indices[a:c] = indices[b:c] + indices[a:b]
    tri.find('{*}p').text = ' '.join(map(str,indices))
    return attrs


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


def convert(tool, folder, name, temp, output=dest):
    tree = ET.parse(physical(work / folder / (name+'.dae')))
    if (tree.findtext('.//{*}up_axis') != 'Y_UP' or
            float(tree.find('.//{*}unit').get('meter')) != 1):
        raise ValueError('Input requires Y-up metres')
    before = streams(tree,name,prepare=True)
    src = temp / (name+'.dae')
    gr2 = temp / (name+'.GR2')
    check = temp / (name+'-check.dae')
    tree.write(src,encoding='utf-8')
    for a,b in [(src,gr2),(gr2,check)]:
        subprocess.run([tool,'-g','dos2de','-a','convert-model','-s',a,'-d',b],
                       cwd=temp, check=True, timeout=45,
                       env=dict(os.environ,TEMP=str(temp),TMP=str(temp)))
    after = streams(ET.parse(check),name)
    errors = {}
    for key,limit in [('VERTEX',.000002),('NORMAL',.005),('TEXCOORD',.0007)]:
        pairs = zip(before[key],after[key],strict=True)
        errors[key] = max(abs(x-y) for a,b in pairs for x,y in zip(a,b,strict=True))
        if key == 'TEXCOORD' and any(int(x*n) != int(y*n)
                for a,b in zip(before[key],after[key]) for x,y,n in zip(a,b,(5,4))):
            raise ValueError(f'{name} changed UV tile')
        if errors[key] > limit:
            raise ValueError(f'{name} {key} max deviation {errors[key]} > {limit}')
    dims = [round(max(axis)-min(axis),6) for axis in zip(*after['VERTEX'])]
    print(name, len(after['VERTEX'])//3, 'triangles, XYZ m', dims, 'max errors',errors)
    for path in (gr2,check):
        path.replace(physical(output / path.name))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase2', type=Path, default=root / '.local' / 'phase2')
    parser.add_argument('--group', choices=groups)
    args = parser.parse_args()
    divine = verified_tool(Path(os.path.abspath(args.phase2)))
    physical(dest).mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=dest) as temp:
        for group,names in groups.items():
            if args.group is None or args.group == group:
                for asset in names:
                    convert(divine,group,asset,Path(temp))
