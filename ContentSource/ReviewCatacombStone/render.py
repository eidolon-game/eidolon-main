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
# Blender metres. The gate is at the origin. Use the actual encounter framing.
GAME = ((-.81, -7.95, 1.02), (.18, -4.58, .84), 27)
FLOOR = ((1.95, -6.11, 1.47), (1.08, -3.64, .03), 30)
WALL = ((-.92, -3.41, 1.47), (-2.49, -.12, 1.31), 28)
DETAIL = ((-1.65, -1.13, 1.27), (-2.26, -.13, 1.22), 39)
STILLS = {'encounter': (GAME, 1600), 'floor': (FLOOR, 1440),
          'wall': (WALL, 1440), 'detail': (DETAIL, 1440)}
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
    master('Catacombs')
    shell = imported(path)
    imported(master('Grate'))
    crawler = imported(master('Crawler'))
    crawler.location = (0, -5, .005)
    # Same area lights as Studio/Tools/environment/review_first_descent.py.
    for pos, col, watts, size, target in [
        ((1.7, -6.2, 2.77), (1, .56, .27), 155, 1.6, (0, -5, .68)),
        ((-1.4, -3.6, 2.35), (.34, .58, 1), 130, 1, (0, -5, .5)),
        ((0, 2.34, 2.38), (.26, .64, 1), 245, 1.3, (0, -.7, .5)),
        ((-.83, -1.77, 2.57), (1, .47, .16), 145, .79, (0, 0, 1.43))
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
    return sc, shell


def approach(i):
    u = .5 - .5*cos(pi*i/(FRAMES-1))
    return ((1.8 - 2.95*u, -5.42 + 3.48*u, 1.42 + .06*sin(pi*u)),
            (.43 - 2.75*u, -2.91 + 2.78*u, .08 + 1.12*u), 28)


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
        shoot(sc, GAME, dest / f'encounter_{label}.png', 1600, 48)
    else:
        for name, (pose, width) in STILLS.items():
            shoot(sc, pose, dest / f'{name}_{label}.png',
                  768 if mode == 'test' else width, 10 if mode == 'test' else 48)


def encode(frames, dest):
    """Keep captions outside both camera images."""
    dest.mkdir(parents=True, exist_ok=True)
    for label in ('before', 'after'):
        assert all((frames/f'{label}_{i:03d}.png').is_file() for i in range(FRAMES))
    font = 'fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    edit = (
        'hstack,pad=iw:ih+84:0:50:color=0x101923,'
        f"drawtext={font}:text='MASTER    /    PRIMA DISCESA':fontcolor=0xEAC393:fontsize=19:x=24:y=16,"
        f"drawtext={font}:text='STUDIO 05    /    PIETRA':fontcolor=0x99DBC9:fontsize=19:x=w/2+24:y=16,"
        f"drawtext={font}:text='CATACOMBE    ·    DAL PAVIMENTO ALLA PARETE':"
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
