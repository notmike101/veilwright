"""GM only. Build shared workshop textures and inspect their actual DAE mapping."""
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

import bpy
import numpy as np
from mathutils import Vector

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from export import tiles
from props import _FINISH

out = here.parents[1] / '.local' / 'opening' / 'geometry'
side = 512
pad = 24


def local(file):
    path = out / file
    if path.resolve() != path or (path.exists() and path.stat().st_nlink != 1):
        raise ValueError('Use physical project paths')
    return path


def swatch(key, seed):
    """Pigment, roughness, metal and tangent-space grain from one height field."""
    dark, light, rough, metal, wood = _FINISH[key]
    rng = np.random.default_rng(seed)
    size = side - 2*pad
    y,x = np.mgrid[:size,:size] / size

    def noise(cols, rows):
        # Interpolate a coarse random field without an image dependency.
        grid = rng.standard_normal((rows+1,cols+1))
        u,v = x*cols,y*rows
        j,k = u.astype(int),v.astype(int)
        a,b = u-j,v-k
        a,b = a*a*(3-2*a), b*b*(3-2*b)
        return ((1-b)*((1-a)*grid[k,j]+a*grid[k,j+1]) +
                b*((1-a)*grid[k+1,j]+a*grid[k+1,j+1]))

    clouds = .6*noise(5,5)+.27*noise(17,17)+.13*noise(54,54)
    dust = rng.standard_normal(x.shape)
    grain = noise(129,129)
    tone = .54 + .105*clouds + .027*dust
    relief = .08*grain
    if wood:
        knot = np.exp(-((x-.63)**2*29 + (y-.36)**2*170))
        scar = y + .028*noise(2,3) + .021*knot + .009*clouds
        rings = np.sin(2*np.pi*(scar*29 + .14*noise(4,15)))
        lines = noise(8,169)
        tone += .081*rings + .089*lines - .14*knot
        relief += .16*rings + .21*lines
    elif metal:
        tarnish = np.clip(.47*clouds + .14*grain - .19,0,1)
        scoring = np.clip(noise(7,313)-1.7,0,1)
        tone += .18*scoring - .29*tarnish + .04*grain
        rough += .29*tarnish - .12*scoring
        metal *= 1-.58*tarnish
        relief -= .12*scoring + .18*tarnish
    elif key in ('Hemp','Flax','Wool','Felt'):
        warp = np.cos(2*np.pi*(83*x+.095*clouds))
        weft = np.cos(2*np.pi*(82*y+.1*clouds))
        weave = .24*(warp+weft) + .56*warp*weft
        tone += .17*weave
        relief += .39*weave
    else:
        pores = np.abs(grain+.24*dust)
        tone += .06*grain-.059*pores
        relief -= .27*pores
    lo,hi = [np.array(list(bytes.fromhex(code)))/255 for code in (dark,light)]
    rgb = lo + (hi-lo)*np.clip(tone,0,1)[...,None]
    packed = np.stack([rough-.12*(tone-.5), np.broadcast_to(metal,tone.shape),
                       .5+.32*relief], axis=-1)
    dy,dx = np.gradient(relief)
    normal = np.stack([-dx,-dy,np.ones_like(dx)], axis=-1)
    normal = .5 + .5*normal/np.linalg.norm(normal,axis=-1,keepdims=True)
    return [np.pad(data.clip(0,1),((pad,pad),(pad,pad),(0,0)),mode='edge')
            for data in (rgb, packed, normal)]


def paint():
    w,h = side*5,side*4
    atlas = np.ones((3,h,w,4),dtype=np.float32)
    for i,key in enumerate(tiles):
        y,x = (i//5)*side,(i%5)*side
        atlas[:,y:y+side,x:x+side,:3] = swatch(key,41+i)
    images = []
    for label,data in zip(('Color','RMH','Normal'),atlas):
        path = local('VW_Workshop_'+label+'.png')
        canvas = bpy.data.images.new(label,width=w,height=h,alpha=False)
        # Values already contain sRGB bytes for color, and linear data otherwise.
        canvas.colorspace_settings.name = 'Non-Color'
        canvas.pixels.foreach_set(data.ravel())
        canvas.filepath_raw = str(path)
        canvas.file_format = 'PNG'
        canvas.save()
        bpy.data.images.remove(canvas)
        img = bpy.data.images.load(str(path),check_existing=False)
        img.colorspace_settings.name = 'Non-Color'
        actual = np.empty_like(data)
        img.pixels.foreach_get(actual.ravel())
        assert np.max(np.abs(actual-data)) < .005
        for i in range(len(tiles)):
            y,x = (i//5)*side,(i%5)*side
            tile = actual[y:y+side,x:x+side,:3]
            assert np.all(tile[:pad] == tile[pad]) and np.all(tile[-pad:] == tile[-pad-1])
            assert np.all(tile[:,:pad] == tile[:,pad:pad+1])
            assert np.all(tile[:,-pad:] == tile[:,-pad-1:-pad])
        if label == 'Color':
            img.colorspace_settings.name = 'sRGB'
        images.append(img)
        print(path.name,w,h,'verified',flush=True)
    return images


def material(images):
    mat = bpy.data.materials.new('Workshop swatches')
    nodes,link = mat.node_tree.nodes,mat.node_tree.links.new
    shader = nodes['Principled BSDF']
    rgb,rmh,normal = [nodes.new('ShaderNodeTexImage') for _ in images]
    for source,img in zip((rgb,rmh,normal),images):
        source.image = img
    link(rgb.outputs[0],shader.inputs['Base Color'])
    separate = nodes.new('ShaderNodeSeparateColor')
    link(rmh.outputs[0],separate.inputs[0])
    link(separate.outputs[0],shader.inputs['Roughness'])
    link(separate.outputs[1],shader.inputs['Metallic'])
    tangent = nodes.new('ShaderNodeNormalMap')
    link(normal.outputs[0],tangent.inputs['Color'])
    link(tangent.outputs[0],shader.inputs['Normal'])
    return mat


def rebuild(name, mat):
    """Read only the indexed streams written by export.py, ignoring external URLs."""
    path = out.parent/'deck/VW_Deck.dae' if name == 'Deck' else local('VW_'+name+'.dae')
    if path.resolve() != path:
        raise ValueError('Linked model')
    root = ET.parse(path).getroot()
    assert root.findtext('.//{*}up_axis') == 'Y_UP'
    def stream(key, width):
        text = root.findtext(f".//{{*}}source[@id='{key}']/{{*}}float_array")
        return np.fromstring(text,sep=' ',dtype=np.float32).reshape(-1,width)
    xyz, normals, uv = stream('pos',3), stream('norm',3), stream('uv',2)
    indices = np.fromstring(root.findtext('.//{*}triangles/{*}p'),sep=' ',dtype=np.int32).reshape(-1,3)
    assert np.all(indices == indices[:,:1]) and len(xyz)==len(normals)==len(uv)
    faces = indices[:,0].reshape(-1,3)
    assert faces.min() == 0 and faces.max() == len(xyz)-1
    cell = uv * [5,4]
    address = np.floor(cell).astype(int)
    assert np.min(np.abs(cell - np.round(cell))) >= .04999
    assert np.all(address[faces] == address[faces[:,:1]])
    ids = set(address[:,0] + 5*address[:,1])
    assert ids <= set(range(len(tiles)))
    mesh = bpy.data.meshes.new(name)
    # Invert the export rotation and retain split normals and UV0.
    mesh.from_pydata((xyz[:,[0,2,1]]*[1,-1,1]).tolist(),[],faces.tolist())
    mesh.update()
    mesh.normals_split_custom_set_from_vertices((normals[:,[0,2,1]]*[1,-1,1]).tolist())
    layer = mesh.uv_layers.new(name='UV0')
    layer.data.foreach_set('uv',uv[indices[:,0]].ravel())
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    print(name,len(faces),'triangles',len(ids),'swatches',flush=True)
    return obj, ids


def preview(mat):
    scene = bpy.context.scene
    used = set()
    for name,x,y,yaw,scale in [('Drum',-1.18,1.52,-.56,1),('Model',1.17,1.50,-.68,1),
                               ('Shoe',-1.18,-1.85,-.79,4.24),('Stool',1.17,-1.84,.26,2.2)]:
        obj, ids = rebuild(name,mat)
        used.update(ids)
        obj.location = (x,y,0)
        obj.rotation_euler.z = yaw
        obj.scale = (scale,)*3
    assert len(used) == len(tiles)
    bpy.ops.mesh.primitive_plane_add(size=60)
    floor = bpy.data.materials.new('Slate')
    floor.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.022,.03,.039,1)
    bpy.context.object.data.materials.append(floor)
    scene.world = bpy.data.worlds.new('Overcast')
    scene.world.color = (.16,.2,.31)
    for xyz,color,power,size in [((-3,-4,5),(1,.84,.69),520,2.4),
                                 ((3,4,4),(.7,.83,1),845,2.7),
                                 ((4,-2,3),(1,.91,.78),185,2.4)]:
        bpy.ops.object.light_add(type='AREA',location=xyz)
        lamp = bpy.context.object
        lamp.rotation_euler = (-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
        lamp.data.color,lamp.data.energy,lamp.data.size = color,power,size
    bpy.ops.object.camera_add(location=(0,-9,5.4))
    cam = scene.camera = bpy.context.object
    cam.rotation_euler = (Vector((0,0,.496))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type,cam.data.ortho_scale = 'ORTHO',5.26
    scene.render.engine = 'CYCLES'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    scene.render.resolution_x,scene.render.resolution_y = 1600,1150
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.filepath = str(local('VW_Workshop_Preview.png'))
    bpy.ops.render.render(write_still=True)


def site():
    """Inspect the exported geometry and baked maps at actual placement scale."""
    import json
    plan = json.loads((out.parent/'bindings-v2/manifest.json').read_text())
    images = []
    for suffix in ('Color','RMH','Normal'):
        img = bpy.data.images.load(str(local('VW_Workshop_'+suffix+'.png')))
        img.colorspace_settings.name = 'sRGB' if suffix == 'Color' else 'Non-Color'
        images.append(img)
    mat = material(images)
    for row in plan['placements']:
        if row['kind'] != 'prop':
            continue
        obj, _ = rebuild(row['key'].title(), mat)
        x,h,z = row['at']
        obj.location = (x-24,24-z,h)
        _,s,_,w = row['rotation']
        obj.rotation_mode = 'QUATERNION'
        obj.rotation_quaternion = (w,0,0,s)
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new('Cloud')
    scene.world.color = (.32,.39,.57)
    bpy.ops.object.light_add(type='SUN', location=(-12,-8,15))
    sun = bpy.context.object
    sun.rotation_euler = (-sun.location).to_track_quat('-Z','Y').to_euler()
    sun.data.energy, sun.data.color, sun.data.angle = 4.8,(1,.78,.55),.14
    bpy.ops.object.camera_add(location=(7,-43,36))
    cam = scene.camera = bpy.context.object
    cam.rotation_euler = (Vector((0,0,1))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type,cam.data.ortho_scale = 'ORTHO',51
    scene.render.engine = 'CYCLES'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.cycles.samples = 10
    scene.cycles.use_denoising = True
    scene.render.resolution_x,scene.render.resolution_y = 1440,1080
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.filepath = str(local('VW_Site.png'))
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    assert bpy.app.background and __debug__
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if '--site' in sys.argv:
        site()
    else:
        preview(material(paint()))
