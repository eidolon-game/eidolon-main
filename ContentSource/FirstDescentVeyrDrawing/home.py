"""Temporary Veyr set. Dimensions follow env_study_home_present, measured in metres."""

import sys
from math import radians

import bpy
from room import block, light, plaster, read, view


def set_up(preview):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.world = bpy.data.worlds.new("Focolare")
    s.world.color = (0.105, 0.084, 0.063)
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = 3 if preview else 12
    s.cycles.max_bounces = 2
    s.cycles.use_denoising = True
    s.cycles.seed = 507
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.resolution_percentage = 42 if preview else 100
    s.render.use_persistent_data = True
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    bpy.ops.object.camera_add()
    s.camera = bpy.context.object
    s.camera.data.clip_start = 0.01
    s.camera.data.sensor_width = 36
    s.camera.data.sensor_fit = "HORIZONTAL"
    oak = plaster("Rovere", (0.183, 0.091, 0.045), (0.44, 14, 9))
    dark = plaster("Noce", (0.078, 0.039, 0.022), (7, 8, 0.52))
    ash = plaster("Cenere", (0.082, 0.056, 0.039), (0.53, 13, 6))
    plaster_wall = plaster("Calce", (0.32, 0.273, 0.207), (1, 1, 1))
    block((0, 2.1, 1.51), (6, 0.15, 3.02), plaster_wall)
    block((0, 1.98, 0.12), (6, 0.12, 0.24), dark)
    for x in (-1.6, 0.19, 1.9):
        block((x, 1.98, 1.51), (0.17, 0.18, 3.02), dark)
    for i in range(-13, 13):
        block((0, i * 0.19, -0.035), (6, 0.189, 0.07), ash)
    for i in range(5):
        block((0, (i - 2) * 0.16, 0.775), (1.6, 0.159, 0.05), oak)
    for x in (-0.69, 0.69):
        for y in (-0.32, 0.32):
            block((x, y, 0.377), (0.09, 0.09, 0.754), dark)
    for side in (-1, 1):
        block((0, side * 0.32, 0.704), (1.44, 0.062, 0.105), oak)
        for i in (-1, 0, 1):
            block((0, side * 0.85 + 0.15 * i, 0.43), (0.45, 0.149, 0.04), oak)
        for x in (-0.18, 0.18):
            for d in (-1, 1):
                h = 0.9 if d == 1 else 0.41
                block((x, side * (0.85 + 0.18 * d), h / 2), (0.053, 0.056, h), dark)
        for z in (0.69, 0.827):
            block((0, 1.03 * side, z), (0.39, 0.038, 0.086), oak)
    light((-1.4, -0.54, 2.07), 76, 1.04, (1, 0.629, 0.369), (0, 0, 0.7))
    light((1.45, 0.78, 2.3), 65, 1.45, (0.72, 0.834, 1), (0, 0, 0.73))
    light((-0.4, -1.7, 1.37), 20, 1.18, (1, 0.75, 0.49), (0, -0.8, 0.47))


def place(root, key, pos, yaw):
    obj = read(root / (key + ".glb"), pos)
    obj.rotation_mode = "XYZ"
    obj.rotation_euler.z = radians(yaw)
    return obj


def pair(root, key, pos, yaw, near, game, aim):
    set_up("preview" in sys.argv)
    place(root, key, pos, yaw)
    view(root / "proof/vicino.png", near, aim, 50, False)
    view(root / "proof/gioco.png", game, aim, 50, True)
