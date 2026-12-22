"""Look development from the exported GLBs. No source scene or HDRIs."""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
PROOF = ROOT / "proof"
PREVIEW = "--preview" in sys.argv
SHOTS = {
    "Parete": (
        (-1.42, -4.62, 1.56),
        (0, 0, 1.5),
        31,
        (-0.13, -1.47, 1.79),
        (-1.03, -0.2, 1.805),
        41,
    ),
    "Pilastro": ((1.85, -3.39, 1.56), (0, 0, 1.5), 27, (0.78, -1.17, 2.32), (0, -0.20, 2.622), 46),
    "Lastricato": (
        (1.31, -2.61, 1.56),
        (0, 0, -0.065),
        38,
        (0.6, -0.83, 0.48),
        (-0.06, -0.16, 0),
        45,
    ),
    "Arco": ((1.24, -4.46, 1.56), (0, 0, 1.49), 31, (0.74, -1.42, 2.21), (1.36, -0.22, 1.966), 50),
}


def aim(ob, at):
    ob.rotation_euler = (Vector(at) - ob.location).to_track_quat("-Z", "Y").to_euler()


def softbox(name, xyz, at, power, color, size):
    bpy.ops.object.light_add(type="AREA", location=xyz)
    lamp = bpy.context.object
    lamp.name = name
    lamp.data.energy = power
    lamp.data.color = color
    lamp.data.shape = "DISK"
    lamp.data.size = size
    aim(lamp, at)


def instance(key, loc=(0, 0, 0), angle=0):
    bpy.ops.import_scene.gltf(filepath=str(ROOT / ("SM_A01_" + key + ".glb")))
    (obj,) = bpy.context.selected_objects
    obj.rotation_mode = "XYZ"
    obj.location = loc
    if key == "Lastricato":
        obj.location.z -= 0.18
    obj.rotation_euler.z = angle
    return obj


def studio():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.world = bpy.data.worlds.new("Buio")
    s.world.color = (0.015, 0.023, 0.039)
    s.render.engine = "CYCLES"
    s.cycles.samples = 6 if PREVIEW else 28
    s.cycles.max_bounces = 4
    s.cycles.use_denoising = "--raw" not in sys.argv
    s.render.resolution_percentage = 50 if PREVIEW else 100
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 94
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    bpy.ops.object.camera_add()
    s.camera = bpy.context.object
    s.camera.data.clip_start = 0.02
    s.camera.data.sensor_fit = "HORIZONTAL"
    return s


def shoot(s, name, camera, at, lens, w=1440, h=1080):
    s.camera.location = camera
    s.camera.data.lens = lens
    aim(s.camera, at)
    s.render.resolution_x, s.render.resolution_y = w, h
    out = Path.cwd() if PREVIEW else PROOF
    s.render.filepath = str(out / (name + ".jpg"))
    bpy.ops.render.render(write_still=True)


def single(key):
    s = studio()
    instance(key)
    bpy.ops.mesh.primitive_plane_add(
        size=200, location=(0, 0, -0.181 if key == "Lastricato" else -0.001)
    )
    mat = bpy.data.materials.new("Studio")
    mat.use_nodes = True
    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (
        0.025,
        0.033,
        0.044,
        1,
    )
    bpy.context.object.data.materials.append(mat)
    softbox("Brace", (-3.2, -2.1, 3.8), (0, 0, 1.3), 480, (1, 0.54, 0.27), 2.2)
    softbox("Ritorno", (1.05, 1.75, 3.9), (0, 0, 0.4), 860, (0.39, 0.69, 1), 2.0)
    softbox("Rimbalzo", (3.7, -2.5, 2.1), (0, 0, 1.42), 185, (0.57, 0.74, 1), 2.5)
    softbox("Volta", (0.4, -1.2, 5.5), (0, 0, 1.4), 210, (1, 0.85, 0.67), 2.0)
    c, t, l, close, detail, lens = SHOTS[key]
    shoot(s, key + "_gioco", c, t, l)
    shoot(s, key + "_vicino", close, detail, lens)


def ensemble():
    s = studio()
    originals = {}

    def put(k, x, y, a=0):
        if k not in originals:
            originals[k] = instance(k)
            o = originals[k]
        else:
            o = originals[k].copy()
            bpy.context.collection.objects.link(o)
        o.location = (x, y, -0.18 if k == "Lastricato" else 0)
        o.rotation_euler.z = a

    put("Arco", 0, 0)
    for sign in (-1, 1):
        put("Pilastro", sign * 2.35, -0.67)
        put("Parete", sign * 3.888, 0)
        put("Parete", sign * 3.18, -2, pi / 2)
        for y in (2.18, 6.18):
            put("Parete", sign * 1.53, y, pi / 2)
    for y in range(-5, 13, 2):
        for x in (-2, 0, 2):
            put("Lastricato", x, y)
    put("Arco", 0, 8.35)
    put("Parete", 0, 11.98)
    put("Parete", 1.53, 10.18, pi / 2)
    # Studio ceiling above the study for the ceiling shadow.
    bpy.ops.mesh.primitive_plane_add(size=24, location=(0, 0, 3.015))
    bpy.context.object.data.materials.append(bpy.data.materials["M_A01_Ardesia"])
    softbox("Calda", (-2.62, -2.16, 2.4), (-0.32, 0, 1.67), 172, (1, 0.42, 0.16), 1.25)
    softbox("Fredda", (0.66, 2.1, 2.85), (0, 0, 1.18), 186, (0.29, 0.62, 1), 1.65)
    softbox("Uscita", (-1.5, 9.78, 1.9), (0.6, 11.99, 1.06), 275, (1, 0.6, 0.24), 2.6)
    softbox("Spalla", (2.65, -1.6, 1.27), (0.9, -0.6, 1.78), 66, (0.44, 0.69, 1), 1.1)
    softbox("Volta", (0.33, -3.62, 2.88), (0, 0, 1.45), 99, (0.70, 0.83, 1), 2.3)
    shoot(s, "insieme", (0.45, -4.95, 1.56), (0, 0, 1.41), 25, 1920, 1080)


def route():
    """Unreal (X,Y,Z) cm to shot coordinates (Y-500, X-2800, Z) cm."""
    s = studio()
    s.cycles.samples = 4 if PREVIEW else 16
    instance("Arco")
    for sign in (-1, 1):
        instance("Pilastro", (sign * 2.35, -0.67, 0))
        instance("Parete", (sign * 3.888, 0, 0))
        instance("Parete", (-2.68 if sign < 0 else 3.25, -3.1, 0), pi / 2)
        instance("Parete", (sign * 1.25, 2.4, 0), pi / 2)
    for y in (-7, -5, -3, -1, 1, 3):
        for x in (-2, 0, 2) if -6 < y < 0 else (0,):
            instance("Lastricato", (x, y, 0))
    instance("Parete", (0, 4.25, 0))

    # Matte studio flags stand in for the return walls and ceiling.
    def flag(center, span):
        bpy.ops.mesh.primitive_cube_add(size=1, location=center)
        o = bpy.context.object
        o.dimensions = span
        o.data.materials.append(bpy.data.materials["M_A01_Ardesia"])

    for sign in (-1, 1):
        flag((sign * 3.34, -3, 1.5), (0.48, 6, 3))
        flag((sign * 2.25, -6.12, 1.5), (2.5, 0.24, 3))
        flag((sign * 1.12, -7.12, 1.5), (0.24, 2.24, 3))
    flag((0, -1.5, 3.05), (8, 14, 0.1))
    softbox("Ingresso", (-0.5, -5.56, 2.8), (0.2, -6.8, 1.4), 93, (1, 0.46, 0.24), 1.25)
    softbox("Rasante", (-1.85, -4.55, 2.54), (-2.8, -1.6, 1.2), 110, (1, 0.5, 0.25), 1.3)
    softbox("Camera", (0.85, -4.2, 2.6), (0, 0, 1.5), 210, (0.51, 0.76, 1), 2.3)
    softbox("Ritorno", (1.98, -1.55, 1.74), (0.5, 0, 1.55), 42, (0.47, 0.73, 1), 1)
    softbox("Uscita", (-0.62, 2.83, 2.69), (0.2, 3.76, 1.19), 139, (1, 0.61, 0.29), 1.1)
    for x in (2055, 2500):
        shoot(s, f"asse_{x}", (0, (x - 2800) / 100, 1.56), (0, 0, 1.56), 18, 1600, 900)
    # PR 111, X=2500, Y=330. Sightline 35 degrees from -Y towards the exit.
    a = radians(35)
    front = Vector((-cos(a), sin(a), 0))
    right = Vector((sin(a), cos(a), 0))
    eye = Vector((-1.7, -3, 1.56)) - 3.5 * front + 0.45 * right
    shoot(s, "spalla_parete", eye, eye + front, 18, 1600, 900)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    for name in list(filter(lambda a: not a.startswith("--"), args)) or list(SHOTS) + [
        "insieme",
        "regia",
    ]:
        if name == "insieme":
            ensemble()
        elif name == "regia":
            route()
        else:
            single(name)
