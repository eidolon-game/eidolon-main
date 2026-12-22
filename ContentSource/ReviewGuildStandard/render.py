"""Cycles context proof. Never opens or saves a shared scene."""
from hashlib import sha256
import json
from math import cos, pi, sin
from pathlib import Path
import subprocess
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1] / 'FirstDescent'
MANIFEST = json.loads((ROOT/'manifest.json').read_bytes())['meshes']
# Hall faces +X in the review of the original court. All camera positions in metres.
SQUARE = ((5.9, 2.0, 1.72), (-4.72, -.62, 2.26), 26)
GUILD = ((-1.14, 2.32, 1.71), (-4.71, 1.54, 2.), 27)
NEAR = ((-2.14, 2.64, 2.04), (-4.49, 3.53, 2.36), 18)
JOINT = ((-3.49, 3.03, 2.32), (-4.47, 3.57, 2.47), 27)
STILLS = {'square': (SQUARE, 1600), 'guild': (GUILD, 1600),
          'near': (NEAR, 1280), 'joint': (JOINT, 1280)}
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
    master('Hall')
    imported(master('Court'))
    hall = imported(path)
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
    sc = bpy.context.scene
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
    return sc, hall


def approach(i):
    t = .5 - .5*cos(pi*i/(FRAMES-1))
    return ((.82 - 4.03*t, 1.37 + 1.29*t, 1.69 + .46*t),
            (-4.48, 1.64 + 1.93*t, 2.10 + .32*t), 26)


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
        shoot(sc, GUILD, dest / f'guild_{label}.png', 1600, 32)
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
        f"drawtext={font}:text='STUDIO 06    /    GILDA':fontcolor=0x99DBC9:fontsize=19:x=w/2+24:y=16,"
        f"drawtext={font}:text='VALDRIS    ·    DALLA CORTE ALLO STENDARDO':"
        'fontcolor=0xCAD4D8:fontsize=13:x=24:y=h-24,'
        f"drawtext={font}:text='BLENDER    ·    24 FPS':fontcolor=0xCAD4D8:fontsize=13:x=w-tw-24:y=h-24"
    )
    subprocess.run(['ffmpeg', '-v', 'error', '-n', '-framerate', '24', '-i',
                    str(frames/'before_%03d.png'), '-framerate', '24', '-i',
                    str(frames/'after_%03d.png'), '-filter_complex', edit,
                    '-frames:v', str(FRAMES), '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p',
                    '-movflags', '+faststart', str(dest/'approach.mp4')], check=True)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:]
    if args[0] == 'encode':
        encode(Path(args[1]), Path(args[2]))
    else:
        render(Path(args[0]), Path(args[1]), args[2], args[3])
