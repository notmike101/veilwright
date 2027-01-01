"""Run with Blender --background --factory-startup --python-exit-code 1 --python ... -- A01 ..."""
import sys
from pathlib import Path
from tempfile import mkdtemp
from math import radians
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import banks
from terrain import pigment


def preview(data, meshes, dest):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    phase = data['phase']
    paints = {key:pigment(key,color, 4 if key!='light' else 0) for key,color in banks.PALETTE.items()}
    glass = paints['light'].node_tree.nodes.get('Principled BSDF')
    glass.inputs['Emission Color'].default_value = (1,.37,.06,1)
    glass.inputs['Emission Strength'].default_value = 5
    for name,m in meshes.items():
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(list(m.points),[],[loop for _,loop in m.faces])
        if mesh.validate():
            raise ValueError('Invalid mesh '+name)
        mesh.update()
        obj = bpy.data.objects.new(name,mesh)
        scene.collection.objects.link(obj)
        if name in ('walk','barriers'):
            obj.hide_render = True
            obj.hide_set(True)
            obj.display_type = 'WIRE'
            continue
        for material in paints.values():
            mesh.materials.append(material)
        keys = list(paints)
        mesh.polygons.foreach_set('material_index',[keys.index(k) for k,_ in m.faces])
        if name == 'setpiece':
            bevel = obj.modifiers.new('Hand softened edges','BEVEL')
            bevel.width = .018
            bevel.segments = 2
            bevel.use_clamp_overlap = True

    def lamp(kind, at, color, power):
        light = bpy.data.lights.new(kind,kind)
        light.color,light.energy = color,power
        obj = bpy.data.objects.new(kind,light)
        scene.collection.objects.link(obj)
        obj.location = at
        return obj

    sun = lamp('SUN',(0,0,12),[(1,.72,.43),(1,.89,.72),(1,.49,.23)][phase],(4,4.6,2)[phase])
    sun.rotation_euler = (radians(90-data['sun']),0,radians(-36))
    sun.data.angle = radians(9)
    for x,y,z in data['lamps']:
        lamp('POINT',(x,y-.4,z),(1,.39,.12),260).data.shadow_soft_size = .42
    lamp('AREA',(1,-3,8),(1,.72,.5),550).data.shape = 'DISK'
    scene.world = bpy.data.worlds.new('River haze')
    scene.world.color = ((.54,.65,.86),(.62,.74,.83),(.22,.32,.61))[phase]
    camera = bpy.data.cameras.new('Gallery')
    scene.camera = eye = bpy.data.objects.new('Gallery',camera)
    scene.collection.objects.link(eye)
    camera.type = 'ORTHO'
    eye.location = (6,-19,9)
    eye.rotation_euler = (Vector((0,.65,1.85))-eye.location).to_track_quat('-Z','Y').to_euler()
    camera.ortho_scale = 17
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 6
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = True
    scene.render.resolution_x,scene.render.resolution_y = 960,620
    scene.render.resolution_percentage = 100
    scene.view_settings.look = 'AgX - Medium High Contrast'
    path = dest/data['scene']
    scene.render.filepath = str(path.with_suffix('.png'))
    bpy.ops.wm.save_as_mainfile(filepath=str(path.with_suffix('.blend')),compress=True)
    bpy.ops.render.render(write_still=True)
    eye.location = (4,-25,28)
    eye.rotation_euler = (Vector((0,-5.5,0))-eye.location).to_track_quat('-Z','Y').to_euler()
    camera.ortho_scale = 36
    scene.render.filepath = str(path.with_suffix('.plan.png'))
    bpy.ops.render.render(write_still=True)


root = banks.HERE.parents[1]/'.local'
if root.resolve()!=root or root.is_junction():
    raise ValueError('Physical local output required')
root.mkdir(exist_ok=True)
dest = Path(mkdtemp(prefix='bank-art-',dir=root))
print(dest,flush=True)
requested = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
layouts = banks.layouts
if '--full' in requested:
    import reaches
    requested.remove('--full')
    layouts = reaches.layouts
for layout in layouts():
    if not requested or layout[0]['scene'] in requested:
        preview(*banks.build(*layout),dest)
