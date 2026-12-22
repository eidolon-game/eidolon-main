"""Viste di officina delle pose realmente calcolate dal C++ del gioco.

blender --background --factory-startup --threads 1 --python-exit-code 1
        --python varn_prova.py -- CARTELLA_ARTE POSE_TXT CARTELLA_RESE [nome ...]
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector, Matrix


NAMES = ("Busto", "Testa", "Mandibola", "Costola", "OmeroS", "AvambraccioS", "ManoS",
         "OmeroD", "AvambraccioD", "ManoD", "DitaD", "PolliceD", "Abel", "Pugnali")
S = Matrix.Diagonal(Vector((1, -1, 1)))


def stage():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    view = bpy.context.scene
    view.render.engine = "CYCLES"
    view.cycles.samples = 4
    view.cycles.device = "CPU"
    view.cycles.max_bounces = 2
    view.cycles.use_denoising = False
    view.render.threads_mode = "FIXED"
    view.render.threads = 1
    view.render.resolution_x = 864
    view.render.resolution_y = 486
    view.render.resolution_percentage = 100
    view.render.image_settings.file_format = "PNG"
    view.world = bpy.data.worlds.new("Soglia di sale")
    view.world.color = (.067, .092, .127)
    view.view_settings.exposure = .56
    return view


def aim(obj, point):
    obj.rotation_euler = (point-obj.location).to_track_quat("-Z", "Y").to_euler()


def setup_lights():
    for source, power, color, size in (((78., 94., 125.), 4.21, (1., .82, .64), 8.),
                                        ((-77., -56., 63.), 3.78, (.43, .73, 1.), 5.),
                                        ((-65., 108., 21.), 1.65, (.64, .76, 1.), 10.)):
        bpy.ops.object.light_add(type="SUN", location=source)
        obj = bpy.context.object
        obj.data.energy, obj.data.color, obj.data.angle = power, color, math.radians(size)
        aim(obj, Vector((0, 0, 0)))
    bpy.ops.object.light_add(type="POINT", location=(0., 8., 4.))
    fire = bpy.context.object
    fire.data.energy = 84000.
    fire.data.color = (1., .109, .021)
    fire.data.shadow_soft_size = 11.


def ground():
    # Solo sagoma dell'orlo per leggere penetrazioni e rientro. Non è Soglia.
    points, faces = [], []
    for i in range(128):
        phi = i*math.tau/128
        for radius, h in ((58., -80.), (60., 0.), (170., 0.), (520., -8.)):
            points.append((radius*math.cos(phi), radius*math.sin(phi), h))
        for k in range(3):
            a, b = 4*i+k, 4*((i+1)%128)+k
            faces.append((a, a+1, b+1, b))
    mesh = bpy.data.meshes.new("Orlo di prova")
    mesh.from_pydata(points, [], faces)
    obj = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    mat = bpy.data.materials.new("Lavagna")
    mat.diffuse_color = (.028, .028, .033, 1.)
    mesh.materials.append(mat)


def pieces(root):
    objects = []
    for name in NAMES:
        num = set(bpy.data.objects)
        path = root/"OggettiDungeon"/"Cenere"/f"Varn{name}.glb"
        bpy.ops.import_scene.gltf(filepath=str(path))
        meshes = [o for o in bpy.data.objects if o not in num and o.type == "MESH"]
        if len(meshes) != 1 or meshes[0].parent is not None:
            raise RuntimeError(f"Perno non isolato per {name}")
        objects.append(meshes[0])
    count = sum(len(o.data.polygons) for o in objects)
    print(f"VARN letti {len(objects)} pezzi, {count} facce", flush=True)
    return objects


def place(objects, rows, rib, blades):
    for obj, line, part in zip(objects, rows, NAMES):
        a = list(map(float, line.split()))
        if len(a) != 12:
            raise ValueError(f"Posa incompleta per {part}")
        q = Matrix((a[3:6], a[6:9], a[9:12])).transposed()
        f = (S @ q @ S).to_4x4()
        f.translation = S @ Vector(a[:3])
        obj.matrix_world = f
        obj.hide_render = (part == "Costola" and not rib) or (part == "Pugnali" and not blades)


def main(args):
    root, txt, out = map(Path, args[:3])
    selected = args[3:]
    out.mkdir(exist_ok=True, parents=True)
    view = stage()
    objects = pieces(root)
    setup_lights()
    ground()
    bpy.ops.object.camera_add()
    cam = view.camera = bpy.context.object
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.clip_start, cam.data.clip_end = .06, 1700.
    lines = txt.read_text(encoding="utf-8").splitlines()
    if not lines or len(lines) % (1+len(objects)):
        raise ValueError("File pose troncato")
    for start in range(0, len(lines), len(objects)+1):
        name, *info = lines[start].split()
        if selected and name not in selected:
            continue
        dest = out/(name+".png")
        if dest.exists():
            raise FileExistsError(dest)
        visible_rib, visible_blade, fov, *points = map(float, info)
        place(objects, lines[start+1:start+1+len(objects)], visible_rib, visible_blade)
        cam.location = S @ Vector(points[:3])
        aim(cam, S @ Vector(points[3:]))
        cam.data.angle = math.radians(fov)
        view.render.filepath = str(dest)
        bpy.ops.render.render(write_still=True)
        print(f"VARN vista {name}", flush=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--")+1:])
