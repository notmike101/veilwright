"""GM only. Render original title art from the saved unaltered opening assembly."""
from math import cos, sin, tau
from pathlib import Path
from random import Random
from struct import unpack
import sys

import bpy
from mathutils import Vector

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
sys.dont_write_bytecode = True
from audit import png

work = here.parents[1] / '.local' / 'opening'
scratch = work / 'cards'
targets = here / 'cards'
# Resolution, camera and focus in east/north/up metres, horizontal field in mm or m.
shots = {
    'thumbnail': ((540,540),(-4.4,-13.4,5.5),(.02,.45,2.62),44),
    'templateThumbnail': ((240,240),(.03,-6.36,.96),(0,.45,2.17),65),
    'banner': ((1560,620),(-.05,-10.92,1.44),(0,.6,2.28),32.5),
    'plan': ((1200,1200),(0,0,34),(0,0,0),24)
}


def physical(path):
    if path.resolve() != path or (path.is_file() and path.stat().st_nlink != 1):
        raise ValueError('Use physical paths')
    return path


def aim(obj, point):
    obj.rotation_euler = (Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()


def light(scene, xyz, target, watts, colour, size):
    data = bpy.data.lights.new('Apron light','AREA')
    data.energy,data.color,data.shape,data.size = watts,colour,'DISK',size
    obj = bpy.data.objects.new('Apron light',data)
    obj.location = xyz
    aim(obj,target)
    scene.collection.objects.link(obj)


def evening(scene):
    # Warm footlights against a cooler night sky keep the gesture legible at 240 px.
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.011,.042,.13,1)
    for lamp in bpy.data.lights:
        if lamp.type == 'SUN':
            lamp.energy,lamp.color = .37,(.32,.53,1)
        elif lamp.type == 'AREA':
            lamp.energy,lamp.color = 265,(.26,.46,1)
        else:
            lamp.energy = 86
    light(scene,(-2.1,-1.43,1.1),(0,1,2.34),115,(1,.41,.13),1.25)
    light(scene,(.62,1.72,3.75),(0,-1,1.91),380,(1,.58,.17),1.17)
    light(scene,(0,3.9,8.9),(-2,4,5.6),1800,(.13,.33,1),5.4)
    light(scene,(2.24,-.72,3.82),(0,1.66,1.79),240,(.13,.59,1),1.65)
    bpy.data.materials['sun'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 5
    # Open the composition for an impression of the performance.
    bpy.data.collections['dresser'].hide_render = True
    rng = Random(41)
    vertices,faces = [],[]
    for i in range(265):
        x,y,z = rng.uniform(-5.35,5.35),rng.uniform(-3.1,2.9),rng.uniform(.59,5.6)
        r = .0028 + .011*rng.random()**3
        a = rng.random()*tau
        ring = [(x+r*cos(a+j*tau/4),y,z+r*1.43*sin(a+j*tau/4)) for j in range(4)]
        faces.append(tuple(range(len(vertices),len(vertices)+4)))
        vertices.extend(ring)
    mesh = bpy.data.meshes.new('Dust in footlights')
    mesh.from_pydata(vertices,[],faces)
    mesh.materials.append(bpy.data.materials['sun'])
    scene.collection.objects.link(bpy.data.objects.new(mesh.name,mesh))
    tree = bpy.data.node_groups.new('Lamplight','CompositorNodeTree')
    scene.compositing_node_group = tree
    tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    src = tree.nodes.new('CompositorNodeRLayers')
    glow = tree.nodes.new('CompositorNodeGlare')
    glow.inputs['Type'].default_value = 'Fog Glow'
    glow.inputs['Threshold'].default_value = 1.13
    glow.inputs['Strength'].default_value = .8
    glow.inputs['Size'].default_value = .64
    output = tree.nodes.new('NodeGroupOutput')
    tree.links.new(src.outputs['Image'],glow.inputs['Image'])
    tree.links.new(glow.outputs['Image'],output.inputs['Image'])


def survey(scene):
    # Look through cloth and high rigging. This is a north-up design reference.
    for obj in bpy.data.collections['PlayersHouse'].objects:
        if obj.type not in ('MESH','CURVE'):
            continue
        low = min((obj.matrix_world @ Vector(p)).z for p in obj.bound_box)
        if obj.name.startswith('Binding') and obj.dimensions.x > 1:
            obj.hide_render = True
        if obj.location.z > 3 or low > 3 or obj.name.startswith(('Wardrobe shade','Wing velvet','River cloth',
                                          'Backcloth','Gilt rays','Fringe','Awning')):
            obj.hide_render = True
    for obj in bpy.data.collections['Shore'].objects:
        if obj.name.startswith('Summer crown'):
            obj.visible_camera = False
    scene.camera.data.type = 'ORTHO'
    scene.camera.data.ortho_scale = 24
    scene.camera.rotation_euler = (0,0,0)
    # A one-metre edge scale and two-tone north point float above the survey.
    tones = []
    for title,colour in [('Gold leaf',(1,.64,.23,1)),('Indigo ink',(.012,.025,.046,1))]:
        material = bpy.data.materials.new(title)
        shader = material.node_tree.nodes['Principled BSDF']
        shader.inputs['Base Color'].default_value = (0,0,0,1)
        shader.inputs['Specular IOR Level'].default_value = 0
        shader.inputs['Emission Color'].default_value = colour
        shader.inputs['Emission Strength'].default_value = 1
        tones.append(material)
    verts,faces,colours = [],[],[]
    def polygon(points, colour, z):
        faces.append(tuple(range(len(verts),len(verts)+len(points))))
        verts.extend((x,y,z) for x,y in points)
        colours.append(colour)
    for direction in range(4):
        angle = direction*tau/4
        def strip(left,right,a,b,colour=0):
            polygon([(x*cos(angle)-y*sin(angle),y*cos(angle)+x*sin(angle))
                     for x,y in ((left,a),(right,a),(right,b),(left,b))],colour,10+.1*direction+(.02 if not colour else 0))
        strip(-12,12,11.69,12,1)
        strip(-11.7,11.7,11.70,11.72)
        for metre in range(-11,12):
            strip(metre-.016,metre+.016,11.73,11.94 if metre%2==0 else 11.82)
    for radius,tone,z in [(1,0,11),(.97,1,11.1),(.81,0,11.2),(.79,1,11.3)]:
        polygon([(-10.15+radius*cos(tau*i/64),10.15+radius*sin(tau*i/64))
                 for i in range(64)],tone,z)
    for i in range(8):
        a = i*tau/8
        reach = .99 if i==2 else (.76 if i%2==0 else .44)
        polygon([(-10.15+r*cos(t),10.15+r*sin(t)) for r,t in
                 [(.18,a-.39),(reach,a),(.18,a+.39)]],0,11.4)
    polygon([(-10.15+.14*cos(tau*i/20),10.15+.14*sin(tau*i/20)) for i in range(20)],0,11.4)
    mesh = bpy.data.meshes.new('Survey margin')
    mesh.from_pydata(verts,[],faces)
    for tone in tones:
        mesh.materials.append(tone)
    for face,index in zip(mesh.polygons,colours):
        face.material_index=index
    border = bpy.data.objects.new('Survey margin',mesh)
    scene.collection.objects.link(border)
    border.visible_shadow = False
    border.visible_diffuse = False


def card_png(data,size):
    # Use the narrower chunk allowlist checked by the earlier GM card pipeline.
    data = png(data,size)
    out = bytearray(data[:8])
    i = 8
    while i < len(data):
        end = i+12+int.from_bytes(data[i:i+4],'big')
        if data[i+4:i+8] not in (b'pHYs',b'oFFs'):
            out.extend(data[i:end])
        i = end
    assert unpack('>BB',out[24:26]) == (8,2)
    return bytes(out)


def render(name, draft, collect):
    scene = bpy.context.scene
    cam = scene.camera
    (w,h),eye,focus,lens = shots[name]
    cam.location = eye
    aim(cam,focus)
    if name == 'plan':
        survey(scene)
    else:
        cam.data.type = 'PERSP'
        cam.data.sensor_fit = 'HORIZONTAL'
        cam.data.sensor_width = 36
        cam.data.lens = lens
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = (Vector(eye)-Vector(focus)).length
        cam.data.dof.aperture_fstop = 1.64 if name=='templateThumbnail' else .96
        cam.data.dof.aperture_blades = 8
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 5 if draft else (18 if name=='plan' else 42)
    scene.cycles.seed = 41
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.render.resolution_x,scene.render.resolution_y = w,h
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.color_depth = '8'
    scene.render.use_stamp = False
    file = physical(scratch / (name+'.png'))
    scene.render.filepath = str(file)
    bpy.ops.render.render(write_still=True)
    raw = card_png(file.read_bytes(),(w,h))
    file.write_bytes(raw)
    if collect:
        target = physical(targets / file.name)
        if not target.exists():
            target.write_bytes(raw)
        if target.read_bytes() != raw:
            raise ValueError('Review the new scratch render before replacing existing art')
    print(name,w,h,len(raw),'RGB8 verified',flush=True)


if __name__ == '__main__':
    if not bpy.app.background or not __debug__:
        raise RuntimeError('Use Blender in background mode with assertions')
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    draft,collect = 'draft' in args,'collect' in args
    assert not (draft and collect)
    selected = [k for k in shots if k in args] or list(shots)
    physical(scratch).mkdir(exist_ok=True)
    if collect:
        physical(targets).mkdir(exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(physical(work/'opening.blend')),
                             load_ui=False,use_scripts=False)
    if 'plan' in selected:
        render('plan',draft,collect)
        selected.remove('plan')
        if selected:
            bpy.ops.wm.open_mainfile(filepath=str(work/'opening.blend'),
                                     load_ui=False,use_scripts=False)
    if selected:
        evening(bpy.context.scene)
        for shot in selected:
            render(shot,draft,collect)
