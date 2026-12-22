"""Blender 4.3.2, factory import of one GLB. Cameras never track the subject."""
from pathlib import Path
import sys
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Studio/Tools/scripts/review_visual"))
from leech_camera import aim, setup

SHOTS = {
    "game": ((0, -2.97, 1.56), (0, -.055, 1.18), 18),
    "near": ((-.77, -2.97, 2.48), (0, -.62, 1.86), 65),
}

source, directory, mode, label = sys.argv[sys.argv.index("--") + 1:]
out = Path(directory).resolve()
out.mkdir(parents=True, exist_ok=True)
if mode == 'blend':
    # Standalone editable copy. No studio objects, external maps or link to a checkout.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 24
    s.frame_start, s.frame_end = 0, 144
    s.unit_settings.system = 'METRIC'
    bpy.ops.import_scene.gltf(filepath=str(Path(source).resolve()), merge_vertices=False)
    s.frame_set(65)
    bpy.ops.file.pack_all()
    for im in bpy.data.images:
        if im.packed_file:
            im.filepath_raw = '//' + im.name
    # The glTF importer may create an Icosphere as a custom bone display.
    rig = next(ob for ob in s.objects if ob.type == 'ARMATURE')
    for bone in rig.pose.bones:
        bone.custom_shape = None
    helper = bpy.data.objects.get('Icosphere')
    if helper:
        bpy.data.objects.remove(helper, do_unlink=True)
    rig.show_in_front = True
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.shading.type = 'MATERIAL'
            space.region_3d.view_location = (0, -.2, 1.22)
            space.region_3d.view_distance = 3.65
            space.region_3d.view_rotation = (0.7986, 0.6018, 0, 0)
    target = out/'MortarLeech.blend'
    if target.exists():
        raise FileExistsError(target)
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True, relative_remap=False)
    sys.exit(0)
if mode not in ('still', 'game', 'near'):
    raise ValueError(mode)
film = mode in SHOTS
s, camera, lights = setup(Path(source).resolve(), 960 if film else 1920, 2 if film else 16)
s.render.threads = 8
s.cycles.use_denoising = True
s.cycles.max_bounces = 2
s.cycles.use_adaptive_sampling = False
s.frame_start, s.frame_end = 0, 144
for (light, _), energy in zip(lights, [265, 85, 65, 245], strict=True):
    light.data.energy = energy
for view in ([mode] if film else SHOTS):
    eye, target, lens = SHOTS[view]
    camera.location = eye
    aim(camera, target)
    camera.data.lens = lens
    for frame in (range(46, 86) if film else [65]):
        s.frame_set(frame)
        suffix = f"{frame:03}" if film else label
        s.render.filepath = str(out / f"{view}_{suffix}.png")
        bpy.ops.render.render(write_still=True)
