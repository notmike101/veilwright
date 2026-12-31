"""Original tide gauge. One Y-up static mesh with a single material slot."""
from math import cos, sin, tau, hypot
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

from media import private, tools

name = "VW_Dial"
work = private / "studio"


def build():
    vertices, normals, uv = [], [], []

    def triangle(a, b, c, second=False):
        x, y, z = (j - i for i, j in zip(a, b))
        u, v, w = (j - i for i, j in zip(a, c))
        n = (y*w - z*v, z*u - x*w, x*v - y*u)
        length = hypot(*n)
        if length < 1e-8:
            raise ValueError("Degenerate face")
        vertices.extend((*a, *b, *c))
        normals.extend([i / length for i in n] * 3)
        uv.extend((0, 0, 1, 1, 0, 1) if second else (0, 0, 1, 0, 1, 1))

    def block(points, depth):
        front = [(x, y, depth / 2) for x, y in points]
        back = [(x, y, -depth / 2) for x, y in points]
        for a, b, c, d in (front, back[::-1], *[
                (front[i-1], back[i-1], back[i], front[i]) for i in range(4)]):
            triangle(a, b, c)
            triangle(a, c, d, True)

    def sector(start, end, inner, outer, depth):
        block([(r*cos(a), 2.1 + r*sin(a)) for a, r in (
            (start, inner), (start, outer), (end, outer), (end, inner))], depth)

    for i in range(48):
        a = tau * i / 48
        sector(a, a + tau/48, 1.03, 1.15, .23)
        if i % 8 == 0:
            sector(a - .055, a + .055, .68, 1.26, .33)
        elif i % 2 == 0:
            sector(a - .022, a + .022, .90, 1.08, .15)
        if 5 <= i < 36:
            sector(a, a + tau/48, .60, .66, .12)
    block([(-.73, 0), (.73, 0), (.54, .25), (-.54, .25)], .82)
    block([(-.49, .22), (.49, .22), (.22, 1.09), (-.22, 1.09)], .44)
    block([(-.7, 1.54), (.08, 2.01), (.94, 2.84), (-.09, 2.22)], .20)
    block([(0, 1.86), (.24, 2.1), (0, 2.34), (-.24, 2.1)], .40)

    def source(key, data, axes):
        count = len(data) // len(axes)
        values = " ".join(f"{v:.7g}" for v in data)
        params = "".join(f'<param name="{k}" type="float"/>' for k in axes)
        return (f'<source id="{key}"><float_array id="{key}-data" count="{len(data)}">{values}</float_array>'
                f'<technique_common><accessor source="#{key}-data" count="{count}" stride="{len(axes)}">'
                f'{params}</accessor></technique_common></source>')

    count = len(vertices) // 3
    assert len(normals) == count * 3 and len(uv) == count * 2 and count % 3 == 0
    indices = " ".join(str(i) for i in range(count) for _ in range(3))
    return f"""<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">
<asset><unit name="meter" meter="1"/><up_axis>Y_UP</up_axis></asset>
<library_geometries><geometry id="{name}-mesh" name="{name}"><mesh>
{source('pos', vertices, 'XYZ')}{source('norm', normals, 'XYZ')}{source('uv', uv, 'ST')}
<vertices id="verts"><input semantic="POSITION" source="#pos"/></vertices>
<triangles count="{count//3}"><input semantic="VERTEX" source="#verts" offset="0"/>
<input semantic="NORMAL" source="#norm" offset="1"/><input semantic="TEXCOORD" source="#uv" offset="2" set="0"/>
<p>{indices}</p></triangles></mesh></geometry></library_geometries>
<library_visual_scenes><visual_scene id="Scene"><node id="{name}" name="{name}" type="NODE">
<instance_geometry url="#{name}-mesh"/></node></visual_scene></library_visual_scenes>
<scene><instance_visual_scene url="#Scene"/></scene></COLLADA>"""


if __name__ == "__main__":
    if work.resolve() != work:
        raise ValueError("Use physical project directories")
    work.mkdir(exist_ok=True, parents=True)
    dae, gr2, check = (work / f"{name}{suffix}" for suffix in (".dae", ".GR2", "-check.dae"))
    for path in (dae, gr2, check):
        if path.resolve() != path:
            raise ValueError("Unexpected link")
    dae.write_text(build(), encoding="utf-8")
    for src, dest in ((dae, gr2), (gr2, check)):
        subprocess.run([tools / "Divine.exe", "-g", "dos2de", "-a", "convert-model", "-s", src, "-d", dest],
                       check=True, timeout=20)
    geometry, = ET.parse(check).findall(".//{*}geometry")
    if geometry.get("name") != name or geometry.find(".//{*}triangles").get("count") != "1284":
        raise ValueError("Mesh round trip failed")
