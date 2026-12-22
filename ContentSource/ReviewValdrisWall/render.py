"""Cycles context proof. Never opens or saves a shared scene."""
from hashlib import sha256
import json
from math import cos, pi
from pathlib import Path
import subprocess
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1] / 'FirstDescent'
MANIFEST = json.loads((ROOT/'manifest.json').read_bytes())['meshes']
# Metres in the original Valdris set. All shots use the same 36 mm sensor.
RETURN = ((5.,-13.30,1.68),(-5.55,1.50,3.10),24)
COURT = ((-1.4,-3.15,1.70),(5.45,14.25,3.96),26)
APPROACH = ((3.55,7.55,1.66),(12.8,1.6,4.43),20)
DETAIL = ((9.15,-1.25,1.74),(12.8,.55,2.34),27)
STILLS = {'return': (RETURN, 1440), 'court': (COURT, 1440),
          'approach': (APPROACH, 1440), 'detail': (DETAIL, 1280)}
FRAMES = 48


def master(name):
    entry = MANIFEST[name]
    p = ROOT/entry['file']
    assert sha256(p.read_bytes()).hexdigest() == entry['sha256']
    return p


def imported(path):
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    bpy.context.view_layer.update()
    obj, = set(bpy.context.scene.objects) - before
    assert obj.type == 'MESH'
    return obj


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def setup(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    master('Court')
    court = imported(path)
    home = imported(master('Veyr'))
    home.rotation_mode = 'XYZ'
    home.rotation_euler.z = -pi/2
    home.location = (6.30,13.70,0)
    hall = imported(master('Hall'))
    hall.rotation_mode = 'XYZ'
    hall.rotation_euler.z = pi/2
    hall.location = (-4.75, -1.05, 0)
    arch = imported(master('Descent'))
    arch.rotation_mode = 'XYZ'
    arch.rotation_euler.z = pi
    arch.location = (6.2, -14.5, 0)
    bpy.context.view_layer.update()
    # Same lights as Studio/Tools/environment/review_first_descent.py.
    for pos, col, watts, size, target in [
        ((3, 4, 10), (1, .78, .52), 4600, 7, (-4, -1, 2.5)),
        ((-1, -8, 8), (.56, .73, 1), 3000, 9, (-4, -1, 2.5)),
        ((-3, 1.52, 2.86), (1, .53, .24), 140, 1.35, (-4.6, 1.5, 1.65)),
        ((-3, -4.5, 2.43), (1, .42, .21), 135, 1.4, (-4.6, -4.5, 1.5)),
        ((6, -11, 4.1), (.44, .69, 1), 680, 2, (6, -14.5, 1.2))
    ]:
        bpy.ops.object.light_add(type='AREA', location=pos)
        lamp = bpy.context.object
        lamp.data.shape = 'DISK'
        lamp.data.size, lamp.data.energy, lamp.data.color = size, watts, col
        aim(lamp, target)
    # Open-sky study fill and directional key, identical for both imports.
    sc = bpy.context.scene
    world = bpy.data.worlds.new('Daylight')
    sc.world = world
    world.use_nodes = True
    background = world.node_tree.nodes.get('Background')
    background.inputs[0].default_value = (.45,.60,.83,1)
    background.inputs[1].default_value = .72
    bpy.ops.object.light_add(type='SUN', location=(-9,-6,14))
    sun = bpy.context.object
    sun.data.color = (1,.82,.64)
    sun.data.energy, sun.data.angle = 2.35, .095
    aim(sun, (1,1,0))
    bpy.ops.object.camera_add()
    sc.camera = bpy.context.object
    sc.camera.data.sensor_width = 36
    sc.render.engine = 'CYCLES'
    sc.render.fps = 24
    sc.cycles.seed = 702
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 4
    sc.cycles.adaptive_threshold = .035
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.view_settings.exposure = 0
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.resolution_percentage = 100
    return sc, court


def approach(i):
    t = .5 - .5*cos(pi*i/(FRAMES-1))
    return ((-1.40+3.85*t,-3.15+5.6*t,1.7),
            (5.45+6.4*t,14.25-6.55*t,3.96+.22*t), 26-2*t)


def shoot(sc, pose, path, width, samples):
    xyz, center, lens = pose
    sc.camera.location = xyz
    sc.camera.data.lens = lens
    aim(sc.camera, center)
    sc.render.resolution_x, sc.render.resolution_y = width, width*9//16
    sc.cycles.samples = samples
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def render(source, dest, label, mode):
    dest.mkdir(exist_ok=True, parents=True)
    sc, _ = setup(source)
    assert label in ('before', 'after') and mode in ('test', 'still', 'film', 'frame')
    if mode == 'film':
        for i in range(FRAMES):
            shoot(sc, approach(i), dest / f'{label}_{i:03d}.png', 640, 8)
    elif mode == 'frame':
        shoot(sc, APPROACH, dest / f'approach_{label}.png', 1440, 32)
    else:
        for name, (pose, width) in STILLS.items():
            shoot(sc, pose, dest / f'{name}_{label}.png',
                  768 if mode == 'test' else width, 8 if mode == 'test' else 32)


def encode(frames, dest):
    """Keep captions outside both camera images."""
    dest.mkdir(parents=True, exist_ok=True)
    for label in ('before', 'after'):
        assert all((frames/f'{label}_{i:03d}.png').is_file() for i in range(FRAMES))
    font = 'fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    edit = (
        'hstack,pad=iw:ih+84:0:50:color=0x101923,'
        f"drawtext={font}:text='MASTER    /    PRIMA DISCESA':fontcolor=0xEAC393:fontsize=19:x=24:y=16,"
        f"drawtext={font}:text='STUDIO 09    /    CINTA':fontcolor=0x99DBC9:fontsize=19:x=w/2+24:y=16,"
        f"drawtext={font}:text='VALDRIS    ·    DALLA PIAZZA ALLA CINTA':"
        'fontcolor=0xCAD4D8:fontsize=13:x=24:y=h-24,'
        f"drawtext={font}:text='BLENDER    ·    24 FPS':fontcolor=0xCAD4D8:fontsize=13:x=w-tw-24:y=h-24"
    )
    subprocess.run(['ffmpeg', '-v', 'error', '-n', '-framerate', '24', '-i',
                    str(frames/'before_%03d.png'), '-framerate', '24', '-i',
                    str(frames/'after_%03d.png'), '-filter_complex', edit,
                    '-frames:v', str(FRAMES), '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p',
                    '-movflags', '+faststart', str(dest/'return.mp4')], check=True)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:]
    if args[0] == 'encode':
        encode(Path(args[1]), Path(args[2]))
    else:
        render(Path(args[0]), Path(args[1]), args[2], args[3])
