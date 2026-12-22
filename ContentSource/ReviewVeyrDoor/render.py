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
# Camera positions relative to the door in Blender metres.
SQUARE = ((-1.26,-6.22,1.64),(0,-.17,1.77),28)
RETURN = ((2.50,-2.80,1.63),(.08,-.20,1.37),23)
LEAF = ((-.36,-3.10,1.51),(0,-.18,1.40),18)
RING = ((.18,-.88,1.18),(.459,-.235,1.117),38)
STILLS = {'square': (SQUARE, 1440), 'return': (RETURN, 1440),
          'leaf': (LEAF, 1280), 'ring': (RING, 1280)}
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
    master('Veyr')
    front = imported(path)
    bpy.ops.mesh.primitive_plane_add(size=30)
    ground = bpy.context.object
    ground.data.materials.append(next(m for m in front.data.materials if "shale" in m.name))
    # Empty bench before Noah is revealed. Same three lights as the house recipe.
    for pos, col, watts, size, target in [
        ((3,-3,5),(1,.64,.34),750,2,(0,0,1.3)),
        ((-4,-3,3),(.57,.74,1),290,4,(-1,0,1.6)),
        ((-2.5,-1.2,1.85),(1,.49,.18),50,.45,(-1.9,-.35,.55))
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
    return sc, front


def approach(i):
    t = .5 - .5*cos(pi*i/(FRAMES-1))
    return ((2.50-2.21*t,-2.80+1.77*t,1.63-.42*t),
            (.08+.38*t,-.20-.03*t,1.37-.27*t), 23+12*t)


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
        shoot(sc, RING, dest / f'ring_{label}.png', 1280, 32)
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
        f"drawtext={font}:text='STUDIO 08    /    VEYR':fontcolor=0x99DBC9:fontsize=19:x=w/2+24:y=16,"
        f"drawtext={font}:text='VALDRIS    ·    RITORNO A CASA VEYR':"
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
