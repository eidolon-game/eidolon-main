"""Light rig for the static proof. Only the imported object varies between A and B."""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def setup(centre, scale):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.world = bpy.data.worlds.new("Sky")
    s.world.color = (0.19, 0.23, 0.3)
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.max_bounces = 3
    s.cycles.use_denoising = True
    s.cycles.seed = 172
    s.render.use_persistent_data = True
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    bpy.ops.object.camera_add()
    s.camera = bpy.context.object
    s.camera.data.clip_start = 0.001
    s.camera.data.sensor_width = 36
    s.camera.data.sensor_fit = "HORIZONTAL"
    # Matte shadow receiver behind the prop at the same offset for both versions.
    bpy.ops.mesh.primitive_plane_add(
        size=8, rotation=(math.pi / 2, 0, 0), location=(0, scale * 0.18, centre)
    )
    m = bpy.data.materials.new("Charcoal linen")
    m.use_nodes = True
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.92
    shader.inputs["Base Color"].default_value = (0.054, 0.073, 0.093, 1)
    bpy.context.object.data.materials.append(m)

    def light(loc, power, size, rgb):
        bpy.ops.object.light_add(type="AREA", location=Vector(loc) * scale + Vector((0, 0, centre)))
        lamp = bpy.context.object
        lamp.data.shape = "DISK"
        lamp.data.energy = power * scale**2
        lamp.data.size = size * scale
        lamp.data.color = rgb
        point(lamp, (0, 0, centre))
        return lamp

    light((0.66, -0.42, 0.09), 4, 0.72, (0.58, 0.78, 1))
    light((-0.4, 0.09, 0.476), 9, 0.29, (1, 0.762, 0.54))
    return s, light((-0.46, -0.56, 0.40), 18, 0.68, (1, 0.926, 0.84))


def point(item, aim):
    item.rotation_euler = (Vector(aim) - item.location).to_track_quat("-Z", "Y").to_euler()


def shoot(s, key, root, variant, scale, centre, views, quick=False):
    for distance, (pos, aim, focal) in views.items():
        s.camera.location = pos
        s.camera.data.lens = focal
        point(s.camera, aim)
        for rim in (False, True):
            if quick and rim:
                continue
            key.location = Vector(
                (0.754, -0.158, 0.23) if rim else (-0.46, -0.56, 0.40)
            ) * scale + Vector((0, 0, centre))
            key.data.size = (0.31 if rim else 0.68) * scale
            key.data.energy = (17 if rim else 13) * scale**2
            point(key, (0, 0, centre))
            label = distance + ("_rim_" if rim else "_soft_") + variant
            dest = root / "proof" / (label + ".png")
            s.render.resolution_x, s.render.resolution_y = (
                (1600, 900) if distance == "game" else (1280, 960)
            )
            s.render.resolution_percentage = 60 if quick else 100
            s.cycles.samples = 4 if quick else 12
            s.render.filepath = str(dest)
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    arg = sys.argv[1]
    s, key = setup(0.105, 1)
    bpy.ops.import_scene.gltf(
        filepath=str(root / ("proof/fit.glb" if arg == "A" else "SM_NoahWoodenSword.glb"))
    )
    target = list(bpy.context.selected_objects)
    shoot(
        s,
        key,
        root,
        arg,
        1,
        0.105,
        {
            "game": ((0.41, -1.455, 0.14), (0, 0, 0.14), 50),
            "close": ((-0.073, -0.282, 0.104), (0, -0.013, 0.058), 60),
        },
        "--test" in sys.argv,
    )
    if "--test" not in sys.argv and arg == "B":
        for ob in target:
            ob.rotation_mode = "XYZ"
            ob.rotation_euler.z = math.pi
        shoot(s, key, root, arg, 1, 0.105, {"back": ((0.178, -0.265, 0.121), (0, 0, 0.058), 60)})
