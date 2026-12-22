"""Temporary lighting study. The only imported prop besides the subject is #137."""

import json
from hashlib import sha256
from math import radians
from pathlib import Path

import bpy
from mathutils import Vector

STUDIO = Path(__file__).resolve().parent
BUNK = "a3d243859621383736f8fd009e80f9614aaf2383071b4592d25d929c60701bb0"
LAMP = (1.87, 3.10, 1.04)


def read(path, pos):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    (o,) = bpy.context.selected_objects
    o.location = pos
    return o


def plaster(name, tint, freq):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    bs = nodes.get("Principled BSDF")

    def node(t):
        return nodes.new("ShaderNode" + t)

    a = node("TexCoord")
    v = node("VectorMath")
    v.operation = "MULTIPLY"
    v.inputs[1].default_value = freq
    link(a.outputs["Object"], v.inputs[0])
    noise = node("TexNoise")
    noise.inputs["Scale"].default_value = 3
    noise.inputs["Detail"].default_value = 6
    noise.inputs["Roughness"].default_value = 0.68
    link(v.outputs[0], noise.inputs["Vector"])
    ramp = node("ValToRGB")
    for e, k in zip(ramp.color_ramp.elements, (0.26, 1.65)):
        e.position = 0.24 if k < 1 else 0.77
        e.color = (*[x * k for x in tint], 1)
    link(noise.outputs[0], ramp.inputs[0])
    link(ramp.outputs[0], bs.inputs["Base Color"])
    bump = node("Bump")
    bump.inputs["Distance"].default_value = 0.011
    bump.inputs["Strength"].default_value = 0.54
    link(noise.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = 0.66
    return m


def block(p, d, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p)
    o = bpy.context.object
    o.dimensions = d
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new("edge", "BEVEL")
    b.width = 0.005
    b.segments = 2
    o.data.materials.append(m)


def point(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def light(p, w, h, color, target=None):
    bpy.ops.object.light_add(type="AREA" if target else "POINT", location=p)
    o = bpy.context.object
    o.data.energy = w
    o.data.color = color
    if target:
        o.data.shape = "DISK"
        o.data.size = h
        point(o, target)
    else:
        o.data.shadow_soft_size = h
    return o


def study(bunk, preview):
    assert sha256(bunk.read_bytes()).hexdigest() == BUNK
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.world = bpy.data.worlds.new("Sera")
    s.world.color = (0.022, 0.03, 0.067)
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = 4 if preview else 32
    s.cycles.max_bounces = 3
    s.cycles.use_denoising = True
    s.cycles.seed = 509
    s.render.resolution_percentage = 42 if preview else 100
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.use_persistent_data = True
    bpy.ops.object.camera_add()
    s.camera = bpy.context.object
    s.camera.data.clip_start = 0.01
    s.camera.data.sensor_width = 36
    s.camera.data.sensor_fit = "HORIZONTAL"
    placements = (
        STUDIO.parents[1] / "Content/Eidolon/Environment/FirstDescent/assembly-studies.json"
    )
    d = next(
        x for x in json.loads(placements.read_text())["studies"] if x["id"] == "env_study_dormitory"
    )
    for slot in d["placements"]:
        if slot["asset_id"] == "env_asset_dorm_bunk":
            bed = read(bunk, Vector(slot["position_cm"]) * 0.01)
            bed.rotation_mode = "XYZ"
            bed.rotation_euler.z = radians(slot["yaw_deg"])
    lime = plaster("Calce", (0.30, 0.247, 0.194), (1, 1, 1))
    beam = plaster("Travi", (0.081, 0.042, 0.024), (8, 9, 0.32))
    oak = plaster("Assi", (0.12, 0.065, 0.036), (0.45, 11, 8))
    block((0, 3.34, 1.64), (7, 0.16, 3.28), lime)
    block((0, 0, 3.3), (7, 10, 0.12), beam)
    for x in (-3.38, 3.38):
        block((x, 0, 1.64), (0.16, 12, 3.28), lime)
        for z in (0.1, 0.84, 2.52):
            block((x * 0.958, 0, z), (0.14, 10, 0.14), oak)
        for y in (-1.9, 0.45, 3.05):
            block((x * 0.96, y, 1.64), (0.23, 0.18, 3.28), beam)
    for i in range(-18, 19):
        block((i * 0.18, 3.206, 0.42), (0.178, 0.1, 0.79), beam)
    for i in range(32):
        block((0, 3.28 - i * 0.235, -0.05), (7, 0.233, 0.1), oak)
    for x in (-3.13, -1.87, -0.78, 0.78, 1.87, 3.13):
        block((x, 3.19, 1.64), (0.207, 0.18, 3.28), beam)
        block((x, 3.12, 2.5), (0.287, 0.23, 0.33), beam)
    for z in (0.09, 0.814, 2.59):
        block((0, 3.095, z), (6.6, 0.142, 0.125), oak)
    for y in (-1.6, 0.57, 2.79):
        block((0, y, 3.04), (6.69, 0.2, 0.29), beam)
    for k in (-1, 1):
        light((k * 1.98, 0.44, 2.5), 50, 1.5, (0.42, 0.65, 1), (k * 2.7, 2.2, 0.68))
    light((-0.4, -1.84, 2.57), 152, 3.26, (0.55, 0.72, 1), (0, 2, 0.97))
    light((-0.55, 1.4, 1.74), 31, 1.78, (0.62, 0.76, 1), (-2.81, 2.4, 0.74))
    return oak


def sconce():
    lamp = read(STUDIO / "SM_Dorm_Lume.glb", LAMP)
    # Offsets keep the studio sources outside the opaque, emissive shade.
    lights = [
        light((1.87, 2.821, 1.23), 4.8, 0.098, (1, 0.459, 0.133)),
        light((2.02, 2.91, 1.21), 4.6, 0.085, (1, 0.455, 0.14)),
        light((1.99, 2.5, 1.03), 10, 0.47, (1, 0.54, 0.22), (2.74, 2.16, 0.52)),
        light((1.47, 2.26, 1.86), 14, 0.85, (1, 0.66, 0.36), (1.87, 3.0, 1.26)),
    ]
    return [lamp, *lights]


def view(file, pos, target, lens=18, wide=True):
    s = bpy.context.scene
    s.camera.location = pos
    s.camera.data.lens = lens
    point(s.camera, target)
    s.render.resolution_x, s.render.resolution_y = (1920, 1080) if wide else (1440, 1440)
    s.render.filepath = str(file)
    bpy.ops.render.render(write_still=True)
