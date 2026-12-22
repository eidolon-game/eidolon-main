"""First Descent. Reread the GLBs, leave the room fixed and move the camera."""
from hashlib import sha256
from math import cos, pi, sin
from pathlib import Path
import subprocess
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1] / 'FirstDescent'
SOURCE = ROOT / 'SM_Descent_Grate.glb'
SHELL = ROOT / 'SM_Descent_Catacombs.glb'
MASTER_SHA = 'cd8f83982d2592721c794fac2ab4603b1603217142f86e2ce85c06e3d97c58a7'
ROOM_SHA = '98d523780eac91eb0f8a7c00cafde4f4da5f81f4d092c18b8580a59fe9376b43'
# Blender metres. The visual gate shares the room origin. Its front faces -Y.
GAME = ((-.81, -7.95, 1.02), (.18, -4.58, .84), 27)
NEAR = ((-1.08, -3.65, 1.38), (0, -.06, 1.23), 24)
DETAIL = ((.54, -1.30, 1.69), (0, -.08, 1.54), 35)
STILLS = {'game': (GAME, 1920), 'near': (NEAR, 1440), 'detail': (DETAIL, 1440)}
FRAMES = 48
HIDE = 40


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
    assert sha256(SHELL.read_bytes()).hexdigest() == ROOM_SHA
    assert sha256(SOURCE.read_bytes()).hexdigest() == MASTER_SHA
    imported(SHELL)
    grate = imported(path)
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
    return sc, grate


def approach(i):
    # One continuous advance. The last frames show the unobstructed opening.
    u = .5 - .5*cos(pi*i/(FRAMES-1))
    return ((-.81 + 1.54*u, -6.34 + 4.02*u, 1.46 + .09*sin(u*pi)),
            (.06, -.06, 1.39), 30)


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
    sc, gate = setup(source)
    assert label in ('before', 'after') and mode in ('test', 'still', 'film', 'open')
    if mode == 'film':
        for i in range(FRAMES):
            gate.hide_render = i >= HIDE
            shoot(sc, approach(i), dest / f'{label}_{i:03d}.png', 768, 10)
    elif mode == 'open':
        gate.hide_render = True
        shoot(sc, NEAR, dest / 'open.png', 1440, 56)
    else:
        for name, (pose, width) in STILLS.items():
            trial = mode == 'test'
            shoot(sc, pose, dest / f'{name}_{label}.png', 896 if trial else width, 10 if trial else 56)


def encode(frames, dest):
    """Only titles outside the camera images. Check the eight open frames first."""
    dest.mkdir(parents=True, exist_ok=True)
    for label in ('before', 'after'):
        assert all((frames/f'{label}_{i:03d}.png').is_file() for i in range(FRAMES))
    for i in range(HIDE, FRAMES):
        decoded = [subprocess.check_output([
            'ffmpeg', '-v', 'error', '-i', str(frames/f'{label}_{i:03d}.png'),
            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']) for label in ('before', 'after')]
        assert decoded[0] == decoded[1]
    font = 'fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    edit = (
        'hstack,pad=iw:ih+84:0:50:color=0x101923,'
        f"drawtext={font}:text='MASTER    /    PRIMA DISCESA':fontcolor=0xEAC393:fontsize=19:x=24:y=16,"
        f"drawtext={font}:text='STUDIO 04    /    GRATA':fontcolor=0x99DBC9:fontsize=19:x=w/2+24:y=16,"
        f"drawtext={font}:text='CATACOMBE    ·    CAMERA IN AVVICINAMENTO':"
        'fontcolor=0xCAD4D8:fontsize=13:x=24:y=h-24,'
        f"drawtext={font}:text='BLENDER    ·    24 FPS':fontcolor=0xCAD4D8:fontsize=13:x=w-tw-24:y=h-24,"
        f"drawtext={font}:text='GRATA NASCOSTA':fontcolor=0x99DBC9:fontsize=13:"
        f"x=(w-tw)/2:y=h-24:enable='gte(n,{HIDE})'"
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
