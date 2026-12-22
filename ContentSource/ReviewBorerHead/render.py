"""Reimport both versions on the original pivots. Blender only."""
from hashlib import sha256
import json
from math import radians
from pathlib import Path
import shutil
import subprocess
import sys

import bpy
from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'ContentSource/MineBorer'
LAYOUT = ROOT/'Content/Eidolon/Data/Dungeons/abyss_021_authored.json'
MANIFEST = json.loads((BASE/'manifest.json').read_bytes())
PARTS = {p['name']: p for p in MANIFEST['parts']}
LANE = json.loads(LAYOUT.read_bytes())['anchors_cm']
LIMIT = (LANE['borer_spawn'][0]-LANE['charge_limit'][0])/100
assert LIMIT == 7.70
FPS = 20
COUNT = 62
# Physical camera positions in Blender metres, relative to the spawn on the floor.
FAR = ((2.64, -8.65, 1.81), (0, -1.52, 1.32), 36)
VIEWS = {
    'approach': (FAR, 9),
    'windup': (FAR, 20),
    'profile': (((4.12, -4.82, 1.62), (.08, -2.66, 1.35), 49), 20),
    'detail': (((1.98, -3.87, 1.98), (.53, -2.83, 1.60), 65), 9),
}
MOVIE = ((3.54, -15.55, 2.36), (0, -6.65, 1.51), 36)


def phase(frame):
    # Approach at 1.55 m/s for 0.5 s, then hold for 0.9 s. The final
    # step is clamped to the end of the 7.7 m lane, as in Tick().
    if frame < 10:
        return 'approach', frame*1.55/FPS, 0
    if frame < 28:
        return 'windup', .775, 16
    distance = .775+(frame-28)*7.7/(1.05*FPS)
    if distance < LIMIT:
        return 'charge', distance, 16
    return ('impact' if frame < 52 else 'recovery'), LIMIT, 0


def assembly(head):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objects = {}
    for name, p in PARTS.items():
        master = BASE/p['file']
        assert sha256(master.read_bytes()).hexdigest() == p['sha256']
        path = head if name == 'Head' else master
        old = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
        obj, = set(bpy.context.scene.objects)-old
        assert obj.type == 'MESH' and obj.name == 'SM_MineBorer_'+name
        objects[name] = obj
    return objects


def position(parts, frame):
    event, distance, pitch = phase(frame)
    hinge = MANIFEST['rear_open_from_rest']
    a, b, c = hinge['axis']
    angle = hinge['radians'] if event == 'recovery' else 0
    for name, obj in parts.items():
        fwd, right, up = PARTS[name]['pivot_cm']
        obj.location = (-right/100, -fwd/100-distance, 1.48+up/100)
        obj.rotation_mode = 'QUATERNION'
        if name == 'Head':
            obj.rotation_quaternion = Quaternion((1, 0, 0), radians(pitch))
        elif name.startswith('Rear'):
            obj.rotation_quaternion = Quaternion((b, a, -c), angle if name == 'RearLeft' else -angle)
    bpy.context.view_layer.update()


def point(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z', 'Y').to_euler()


def stage(head):
    parts = assembly(head)
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new('Fill')
    scene.world.color = (.09, .115, .158)
    # Simple studio floor and side returns. The two metre joints give scale.
    mat = bpy.data.materials.new('Test surface')
    mat.use_nodes = True
    tree = mat.node_tree
    node, link = tree.nodes.new, tree.links.new
    tex = node('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 3.5
    tex.inputs['Detail'].default_value = 6
    tex.inputs['Roughness'].default_value = .74
    link(node('ShaderNodeNewGeometry').outputs['Position'], tex.inputs['Vector'])
    ramp = node('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = .25
    ramp.color_ramp.elements[0].color = (.012,.013,.016,1)
    ramp.color_ramp.elements[1].position = .77
    ramp.color_ramp.elements[1].color = (.095,.092,.089,1)
    link(tex.outputs['Fac'], ramp.inputs[0])
    shader = tree.nodes.get('Principled BSDF')
    link(ramp.outputs[0], shader.inputs['Base Color'])
    shader.inputs['Roughness'].default_value = .87
    bump = node('ShaderNodeBump')
    bump.inputs['Distance'].default_value = .026
    link(tex.outputs['Fac'], bump.inputs['Height'])
    link(bump.outputs['Normal'], shader.inputs['Normal'])
    def block(where, half, bevel):
        bpy.ops.mesh.primitive_cube_add(size=2, location=where)
        obj = bpy.context.object
        obj.scale = half
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        obj.data.materials.append(mat)
        mod = obj.modifiers.new('edge', 'BEVEL')
        mod.width, mod.segments = bevel, 2
    for y in range(-16, 7, 2):
        block((0, y, -.101), (6, .998, .101), .009)
        for hand in (-1, 1):
            block((hand*5.45, y, 5.6), (.45, .994, 5.6), .055)
    block((0, 5.9, 5.6), (5, .5, 5.6), .04)
    for pos, col, power, radius, target in [
            ((3.7, -5.9, 5.3), (1., .721, .438), 1090, 3.4, (0,-2,1.3)),
            ((-3.6,-.4,4.5), (.38, .72, 1.), 1310, 2.7, (0,-1,1.5)),
            ((-.6,-6.7,3.1), (.55,.75,1), 240, 3, (0,-2,1.2)),
            ((2.7,-11.9,4.5), (1,.67,.37), 960, 3.5, (0,-9,1.6)),
            ((-3,-7,4.4), (.3,.63,1), 870, 2.8, (0,-8,1.1))]:
        bpy.ops.object.light_add(type='AREA', location=pos)
        area = bpy.context.object
        point(area, target)
        area.data.shape = 'DISK'
        area.data.size, area.data.energy, area.data.color = radius, power, col
    bpy.ops.object.camera_add()
    scene.camera = bpy.context.object
    scene.camera.data.sensor_width = 36
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 3
    scene.cycles.seed = 721
    scene.render.fps = FPS
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    return scene, parts


def render(head, directory, version, mode):
    scene, parts = stage(head)
    directory.mkdir(exist_ok=True, parents=True)

    def frame(pose, step, path, size, samples):
        position(parts, step)
        camera = scene.camera
        camera.location, goal, camera.data.lens = pose
        point(camera, goal)
        scene.render.resolution_x, scene.render.resolution_y = size, size*9//16
        scene.cycles.samples = samples
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)

    if mode in ('film', 'rehearsal'):
        cache = {}
        for i in (range(COUNT) if mode == 'film' else (0, 19, 40, 46, 55)):
            key = phase(i)[1:]+(phase(i)[0] == 'recovery',)
            path = directory/f'{version}_{i:03d}.png'
            if key in cache:
                shutil.copyfile(cache[key], path)
            else:
                frame(MOVIE, i, path, 736, 10)
                cache[key] = path
    else:
        for name, (camera, i) in VIEWS.items():
            if mode not in ('test', 'still', name):
                continue
            fast = mode == 'test'
            frame(camera, i, directory/f'{name}_{version}.png',
                  768 if fast else 1440, 6 if fast else 40)




def encode(frames, dest):
    """Pair synchronized renders without altering the framing or the pose changes."""
    dest.mkdir(exist_ok=True, parents=True)
    for name in ('before', 'after'):
        assert all((frames/f'{name}_{i:03d}.png').is_file() for i in range(COUNT))
    font = 'fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    def line(caption, x, y, enabled='1', size=17, color='0xF6E6CC'):
        return (f"drawtext={font}:text='{caption}':fontcolor={color}:fontsize={size}:"
                f"x={x}:y={y}:enable='{enabled}'")
    filters = ['hstack', 'pad=iw:ih+86:0:48:color=0x101821',
               line('01    /    MASTER', 23, 14, size=20, color='0xE2BB84'),
               line('02    /    STUDIO 07', 'w/2+23', 14, size=20, color='0x97DFC7'),
               line('PERFORATORE     •     CAMERA FISSA     /     BLENDER    20 FPS', 'w-tw-22', 475, size=14)]
    for label, a, b in [('AVVICINAMENTO   /   0°', 0, 9), ('PREPARAZIONE   /   16°', 10, 27),
                        ('CARICA   /   16°', 28, 46), ('IMPATTO   /   0°', 47, 51),
                        ('RECUPERO   /   0°', 52, 61)]:
        filters.append(line(label, 23, 474, f'between(n,{a},{b})'))
    subprocess.run(['ffmpeg', '-v', 'error', '-n', '-framerate', str(FPS), '-i',
                    str(frames/'before_%03d.png'), '-framerate', str(FPS), '-i',
                    str(frames/'after_%03d.png'), '-filter_complex', ','.join(filters),
                    '-frames:v', str(COUNT), '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p',
                    '-movflags', '+faststart', str(dest/'charge.mp4')], check=True)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:]
    if args[0] == 'encode':
        encode(Path(args[1]), Path(args[2]))
    else:
        render(Path(args[0]), Path(args[1]), *args[2:])
