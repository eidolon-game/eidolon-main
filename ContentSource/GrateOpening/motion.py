"""Rigid action for the visual grate. Run inside Blender 4.3.2."""

import hashlib
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
GATE = "a2d328945b67a79a4fa8a822221ce0033e55862e1d5337d35754625e7e1e4838"
ROOM = "98d523780eac91eb0f8a7c00cafde4f4da5f81f4d092c18b8580a59fe9376b43"
PIN = (-0.720, 0.015)
SIGNAL, STOP, END = 24, 84, 132
GAME = ((-0.45, -7.95, 1.56), (0, 0, 1.12), 27)
NEAR = ((1.09, -3.69, 1.34), (-0.07, 0, 1.20), 25)


def load(path, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    (o,) = set(bpy.context.scene.objects) - before
    assert o.type == "MESH" and o.parent is None
    bpy.context.view_layer.update()
    assert o.location.length < 1e-6 and o.rotation_euler.to_matrix().is_identity
    return o


def ease(t):
    x = max(0, min(1, t))
    return x * x * (3 - 2 * x)


def offset(f):
    # Short lift clears the existing sill. Keep authored origin on the mesh.
    lift = 0.0035 * ease((f - SIGNAL) / 4)
    t = max(0, min(1, (f - 28) / (STOP - 28)))
    # Zero velocity on release, residual angular speed at the stop.
    angle = 90 * (ease(t) - 0.44 * t * t * (1 - t))
    if f > STOP:
        u = (f - STOP) / 60
        angle = 90 - 2.9 * math.exp(-10 * u) * abs(math.sin(15 * u)) * (
            1 - ease((f - 104) / 8)
        )
    a = math.radians(angle)
    x, y = PIN
    return (
        x * (1 - math.cos(a)) + y * math.sin(a),
        y * (1 - math.cos(a)) - x * math.sin(a),
        lift,
    ), a


def aim(cam, pose):
    pos, target, lens = pose
    cam.location = pos
    cam.rotation_euler = (
        (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    cam.data.lens = lens


def build(work):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    room = load(work / "Shell.glb", ROOM)
    gate = load(work / "Grate.glb", GATE)
    print(
        "gates",
        gate.name,
        gate.dimensions[:],
        len(gate.data.polygons),
        "room",
        room.name,
        len(room.data.polygons),
    )
    assert len(gate.data.polygons) == 4716
    s.render.fps = 60
    s.frame_start, s.frame_end = 0, END
    gate.rotation_mode = "XYZ"
    for i in range(END * 4 + 1):
        f = i / 4
        gate.location, gate.rotation_euler.z = offset(f)
        gate.keyframe_insert("location", frame=f)
        gate.keyframe_insert("rotation_euler", index=2, frame=f)
    act = gate.animation_data.action
    act.name = "B_Grate_Open"
    for fc in act.fcurves:
        for pt in fc.keyframe_points:
            pt.interpolation = "LINEAR"
    for f, tag in [
        (0, "Closed"),
        (SIGNAL, "Open event"),
        (28, "Swing"),
        (STOP, "Stop"),
        (112, "Settled"),
    ]:
        s.timeline_markers.new(tag, frame=f)
    # Light positions and palette follow ReviewGrate. Add a soft return beyond the door.
    for pos, col, watts, size, target in [
        ((1.7, -6.2, 2.77), (1, 0.56, 0.27), 155, 1.6, (0, -5, 0.68)),
        ((-1.4, -3.6, 2.35), (0.34, 0.58, 1), 130, 1, (0, -5, 0.5)),
        ((0, 2.34, 2.38), (0.26, 0.64, 1), 245, 1.3, (0, -0.7, 0.5)),
        ((-0.83, -1.77, 2.57), (1, 0.47, 0.16), 145, 0.79, (0, 0, 1.43)),
        ((1.17, 0.77, 2.65), (0.78, 0.89, 1), 64, 1.0, (-0.63, 0.69, 1.20)),
    ]:
        bpy.ops.object.light_add(type="AREA", location=pos)
        lamp = bpy.context.object
        lamp.data.shape = "DISK"
        lamp.data.size, lamp.data.energy, lamp.data.color = size, watts, col
        lamp.rotation_euler = (
            (Vector(target) - lamp.location).to_track_quat("-Z", "Y").to_euler()
        )
    s.world = bpy.data.worlds.new("Catacombs")
    s.world.color = (0.008, 0.011, 0.017)
    for name, pose in [("Encounter", GAME), ("Near", NEAR)]:
        bpy.ops.object.camera_add()
        s.camera = bpy.context.object
        s.camera.name = name
        s.camera.data.sensor_width = 36
        aim(s.camera, pose)
    s.render.engine = "CYCLES"
    s.cycles.seed = 702
    s.cycles.device = "CPU"
    s.cycles.use_denoising = False
    s.cycles.samples = 6
    s.cycles.max_bounces = 3
    s.render.use_persistent_data = True
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.render.resolution_x, s.render.resolution_y = 720, 600
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.compression = 8
    s.frame_set(0)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = gate
    gate.select_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Grate.blend"), compress=True)


if __name__ == "__main__":
    build(Path(sys.argv[-1]).resolve())
