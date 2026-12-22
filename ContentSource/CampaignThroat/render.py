"""Paired proof from real exports. Usage: python render.py KAEL_GLB MODE [A|B] [frames-dir]."""

import hashlib
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / "FirstDescentRig/SK_CrawlerStrike.glb"
NEW = ROOT / "SK_CrawlerThroatStudy.glb"
KAEL = "0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f"


def load(path):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    return list(bpy.context.selected_objects)


def orient(obj, aim):
    obj.rotation_euler = (Vector(aim) - obj.location).to_track_quat("-Z", "Y").to_euler()


def lamp(pos, aim, w, size, color):
    bpy.ops.object.light_add(type="AREA", location=pos)
    o = bpy.context.object
    o.data.shape = "DISK"
    o.data.energy = w
    o.data.size = size
    o.data.color = color
    orient(o, aim)
    return o


def setup(kael, variant, d=-0.56):
    assert hashlib.sha256(kael.read_bytes()).hexdigest() == KAEL
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 60
    s.world = bpy.data.worlds.new("Air")
    s.world.color = (0.055, 0.065, 0.09)
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.max_bounces = 2
    s.cycles.use_denoising = True
    s.cycles.seed = 161
    s.render.use_persistent_data = True
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    for mesh in ("Catacombs", "Grate"):
        load(ROOT.parent / ("FirstDescent/SM_Descent_" + mesh + ".glb"))
    objects = load(OLD if variant == "A" else NEW)
    (model,) = [o for o in objects if o.type == "MESH"]
    for o in objects:
        if not o.parent:
            o.location.y -= 5
    hero = load(kael)
    y = -5 - math.sqrt(1.40**2 - d**2)
    for o in hero:
        if not o.parent:
            o.rotation_mode = "XYZ"
            o.rotation_euler.z = math.pi
            o.location.x += d
            o.location.y += y
        if o.animation_data:
            print("Pose", o.name, o.animation_data.action)
    print("Subjects", model.name, model.dimensions[:], len(hero))
    bpy.ops.object.camera_add()
    s.camera = bpy.context.object
    s.camera.data.clip_start = 0.01
    s.camera.data.sensor_width = 36
    s.camera.data.sensor_fit = "HORIZONTAL"
    target = (0, -5, 0.43)
    key = lamp((1, -6.14, 2.4), target, 90, 2.35, (1, 0.918, 0.81))
    lamp((-2.18, -5.85, 2.36), target, 58, 1.1, (1, 0.53, 0.26))
    lamp((1.13, -3.39, 2.28), target, 72, 1.6, (0.47, 0.66, 1))
    lamp((-0.94, -1.47, 2.29), (0, 0, 1.45), 38, 1.13, (0.45, 0.64, 1))
    s.frame_set(21)
    # Idle silhouette is frozen for a controlled comparison.
    for o in hero:
        if o.animation_data:
            for tr in o.animation_data.nla_tracks:
                tr.mute = True
            o.animation_data.action = None
    return s, model, hero, key, (d + 0.45, y - 3.5, 1.56)


def camera(s, hero, point, near=False):
    for o in hero:
        o.hide_render = near
    cam = s.camera
    cam.location = (0.46, -6.43, 0.49) if near else point
    orient(cam, (0.0, -5.34, 0.345) if near else (point[0], -5, 0.815))
    cam.data.lens = 52 if near else 18


def lighting(key, side):
    key.location = (2.18, -5.59, 0.83) if side else (0.68, -6.18, 2.48)
    key.data.size = 0.78 if side else 2.4
    key.data.energy = 93 if side else 108
    orient(key, (0, -5.24, 0.39))


def frame(s, number, path, size, samples):
    s.frame_set(number)
    s.render.resolution_x, s.render.resolution_y = size
    s.cycles.samples = samples
    s.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    kael, mode, variant = sys.argv[1:4]
    out = ROOT / "proof"
    s, model, hero, key, point = setup(Path(kael), variant)
    if mode == "clip":
        camera(s, hero, point)
        lighting(key, False)
        s.cycles.max_bounces = 1
        for j in range(55):
            frame(s, 2 * j, Path(sys.argv[4]) / (variant + f"{j:03}.png"), (768, 432), 3)
    else:
        test = mode == "test"
        for near in (False, True):
            camera(s, hero, point, near)
            for rim in (False, True):
                if test and rim:
                    continue
                lighting(key, rim)
                label = ("close" if near else "game") + ("_rim" if rim else "_soft")
                size = (1280, 960) if near else (1920, 1080)
                if test:
                    size = tuple(x // 2 for x in size)
                frame(s, 21, out / (label + "_" + variant + ".png"), size, 3 if test else 12)
