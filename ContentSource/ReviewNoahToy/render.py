"""Matched Veyr bench shots and a camera move. Blender 4.3.2, Cycles CPU."""
from hashlib import sha256
from math import cos, pi, sin
from pathlib import Path
import subprocess
import sys

import bpy
from mathutils import Vector

HOUSE = Path(__file__).resolve().parents[1] / 'FirstDescent/SM_Descent_Veyr.glb'
HOUSE_SHA = '9adfd48bc9c9d177ce3eb99344ef1c937971c0ea62a3b382fa91abfbef5a7a89'
SEAT = (-1.84, -.32, .522)
# Same house, lights, placement and doorstep camera as review_first_descent.py.
NEAR = ((-1.09, -1.62, 1.03), (-1.845, -.31, .815), 38)
DETAIL = ((-1.272, -1.126, 1.108), (-1.67, -.32, .994), 51)
GAME = ((-1.24, -3.70902, 1.45), (-.79, -.32, 1.16), 26)
# Studio test only. The original actor, mesh origin and matched shots never move.
SHIFT_Y = -.07
SIDE = ((-1.823, -.43, 2.185), (-1.823, -.355, .886), 48)
FRAMES = 48


def imported(path):
    others = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    bpy.context.view_layer.update()
    obj, = set(bpy.context.scene.objects) - others
    assert obj.type == 'MESH'
    return obj


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def setup(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert sha256(HOUSE.read_bytes()).hexdigest() == HOUSE_SHA
    house = imported(HOUSE)
    prop = imported(path)
    prop.location = SEAT
    bpy.ops.mesh.primitive_plane_add(size=30)
    bpy.context.object.data.materials.append(next(m for m in house.data.materials if 'shale' in m.name))
    for pos, color, watts, size, target in [
        ((3, -3, 5), (1, .64, .34), 750, 2, (0, 0, 1.3)),
        ((-4, -3, 3), (.57, .74, 1), 290, 4, (-1, 0, 1.6)),
        ((-2.5, -1.2, 1.85), (1, .49, .18), 50, .45, (-1.9, -.35, .55))
    ]:
        bpy.ops.object.light_add(type='AREA', location=pos)
        lamp = bpy.context.object
        lamp.data.shape = 'DISK'
        lamp.data.size, lamp.data.energy, lamp.data.color = size, watts, color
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
    return sc


def approach(i):
    # Fixed lens. Ease from the left across the wheel plane towards the muzzle.
    u = .5 - .5*cos(pi*i/(FRAMES-1))
    angle = -.49 + 1.09*u
    radius = 2.9 - 1.47*u
    return ((-1.84 + radius*sin(angle), -.32 - radius*cos(angle), 1.43 - .44*u),
            (-1.84, -.32, .825), 36)


def shoot(sc, pose, path, resolution, samples):
    xyz, center, lens = pose
    sc.camera.location = xyz
    sc.camera.data.lens = lens
    aim(sc.camera, center)
    sc.render.resolution_x, sc.render.resolution_y = resolution
    sc.cycles.samples = samples
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def render(source, dest, label, mode):
    dest.mkdir(exist_ok=True, parents=True)
    sc = setup(source)
    assert label in ('before', 'first', 'after')
    assert mode in ('test', 'still', 'film', 'seat', 'seat_test')
    if mode in ('seat', 'seat_test'):
        assert label == 'after'
        toy = sc.objects['SM_Descent_Toy']
        res, n = ((896, 504), 8) if mode == 'seat_test' else ((1440, 810), 48)
        shoot(sc, SIDE, dest / 'seat_side_ref.png', res, n)
        toy.location.y += SHIFT_Y
        shoot(sc, SIDE, dest / 'seat_side.png', res, n)
        shoot(sc, NEAR, dest / 'seat_near.png', res, n)
        return
    if mode == 'film':
        for i in range(FRAMES):
            shoot(sc, approach(i), dest / f'{label}_{i:03d}.png', (768, 432), 10)
        return
    for name, pose in [('near', NEAR), ('detail', DETAIL), ('game', GAME)]:
        resolution = (1920, 1080) if name == 'game' else (1440, 810)
        if mode == 'test':
            resolution = (896, 504)
        shoot(sc, pose, dest / f'{name}_{label}.png', resolution, 8 if mode == 'test' else 48)


def encode(frames, output):
    """Compare unretouched panels with labels outside both camera gates."""
    for name in ('before', 'first', 'after'):
        assert all((frames / f'{name}_{i:03d}.png').is_file() for i in range(FRAMES))
    font = 'fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    edit = (
        'hstack=inputs=3,pad=iw:ih+84:0:50:color=0x101923,'
        f"drawtext={font}:text='MASTER    /    PRIMA DISCESA':fontcolor=0xEAC393:fontsize=19:x=24:y=16,"
        f"drawtext={font}:text='STUDIO    /    PRIMA PASSATA':fontcolor=0xCAD4D8:fontsize=19:x=w/3+24:y=16,"
        f"drawtext={font}:text='STUDIO    /    SECONDA PASSATA':fontcolor=0x99DBC9:fontsize=19:x=2*w/3+24:y=16,"
        f"drawtext={font}:text='VEYR    ·    IL CAVALLINO DI NOAH     /     AVVICINAMENTO':"
        'fontcolor=0xCAD4D8:fontsize=13:x=24:y=h-24,'
        f"drawtext={font}:text='BLENDER    ·    24 FPS':fontcolor=0xCAD4D8:fontsize=13:x=w-tw-24:y=h-24"
    )
    subprocess.run(['ffmpeg', '-v', 'error', '-n', '-framerate', '24', '-i',
                    str(frames / 'before_%03d.png'), '-framerate', '24', '-i',
                    str(frames / 'first_%03d.png'), '-framerate', '24', '-i',
                    str(frames / 'after_%03d.png'), '-filter_complex', edit,
                    '-frames:v', str(FRAMES), '-c:v', 'libx264', '-crf', '21', '-pix_fmt', 'yuv420p',
                    '-movflags', '+faststart', str(output / 'approach.mp4')], check=True)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:]
    if args[0] == 'encode':
        encode(Path(args[1]), Path(args[2]))
    else:
        render(Path(args[0]), Path(args[1]), args[2], args[3])
