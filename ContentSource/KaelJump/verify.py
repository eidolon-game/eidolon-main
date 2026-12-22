"""Re-read A_Kael_Jump, bind to the verified public pilot for local Blender QA."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

import bpy
import numpy as np
from mathutils import Vector

R02 = "0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("r02", type=Path)
parser.add_argument("source", type=Path)
parser.add_argument("out", type=Path)
parser.add_argument("--view", choices=["near", "rear"])
parser.add_argument("--compose", action="store_true")
parser.add_argument("--frames", type=int, nargs="+")
parser.add_argument("--samples", type=int, default=9)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
args.out.mkdir(parents=True, exist_ok=True)
if not __debug__:
    raise RuntimeError("Assertions required")


def read(path):
    data = path.read_bytes()
    magic, version, total, size, kind = struct.unpack_from("<4sIII4s", data)
    assert (magic, version, total, kind) == (b"glTF", 2, len(data), b"JSON")
    return hashlib.sha256(data).hexdigest(), json.loads(data[20 : 20 + size]), data[28 + size :]


def array(doc, raw, index):
    a = doc["accessors"][index]
    view = doc["bufferViews"][a["bufferView"]]
    assert a["componentType"] == 5126 and "byteStride" not in view
    n = dict(SCALAR=1, VEC3=3, VEC4=4, MAT4=16)[a["type"]]
    off = view.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(raw, "<f4", n * a["count"], off).reshape(-1, n)


def import_rig(path):
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()), bone_heuristic="BLENDER")
    new = set(bpy.context.scene.objects) - before
    (rig,) = [o for o in new if o.type == "ARMATURE"]
    return rig, new


def load():
    sha, doc, raw = read(args.source)
    identity, ref, body = read(args.r02)
    assert identity == R02
    assert len(doc["skins"]) == len(doc["meshes"]) == 1
    assert len(doc["nodes"]) == 19 and doc["nodes"][17] == dict(name="Kael", children=[16])
    (marker,) = doc["meshes"][0]["primitives"]
    assert doc["accessors"][marker["indices"]]["count"] == 136 * 3
    assert doc["accessors"][marker["attributes"]["POSITION"]]["count"] == 17 * 6
    assert not {"materials", "textures", "images", "extensionsUsed"} & set(doc)
    assert all("uri" not in b for b in doc["buffers"])
    skin, old = doc["skins"][0], ref["skins"][0]
    ids = skin["joints"]
    assert len(ids) == 17 and ids == old["joints"] and set(ids) == set(range(17))
    assert all(doc["nodes"][i] == ref["nodes"][i] for i in ids)
    assert doc["nodes"][ids[0]]["name"] == "Root" and doc["nodes"][ids[1]]["name"] == "Pelvis"
    assert np.array_equal(
        array(doc, raw, skin["inverseBindMatrices"]), array(ref, body, old["inverseBindMatrices"])
    )
    (take,) = doc["animations"]
    assert take["name"] == "A_Kael_Jump"
    expected = {(i, "rotation") for i in ids[1:]} | {(ids[1], "translation")}
    for chan in take["channels"]:
        key = chan["target"]
        expected.remove((key["node"], key["path"]))
        s = take["samplers"][chan["sampler"]]
        assert s["interpolation"] == "LINEAR"
        t = array(doc, raw, s["input"]).ravel()
        a = array(doc, raw, s["output"])
        assert len(a) == len(t) == 193 and max(abs(t - np.arange(193) / 120)) < 1e-6
        assert np.isfinite(a).all() and np.allclose(a[0], a[-1], atol=1e-6)
        if key["path"] == "rotation":
            assert max(abs(np.linalg.norm(a, axis=1) - 1)) < 1e-6
            assert min(np.sum(a[1:] * a[:-1], axis=1)) > 0
    assert not expected
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 60
    rig, markers = import_rig(args.source)
    (action,) = bpy.data.actions
    assert tuple(action.frame_range) == (0, 96)
    pilot, objects = import_rig(args.r02)
    assert set(rig.data.bones.keys()) == set(pilot.data.bones.keys())
    for b in rig.data.bones:
        assert np.allclose(b.matrix_local, pilot.data.bones[b.name].matrix_local, atol=1e-6)
    for o in markers:
        o.hide_render = True
    pilot.animation_data_clear()
    pilot.animation_data_create().action = action
    return scene, rig, pilot, objects, sha


def look(o, p):
    o.rotation_euler = (Vector(p) - o.location).to_track_quat("-Z", "Y").to_euler()


def render(scene, pilot):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = args.samples
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = False
    scene.cycles.seed = 19
    scene.render.use_persistent_data = True
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = 512
    scene.render.resolution_y = 608
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.color = (0.17, 0.23, 0.32)
    near = args.view == "near"
    # Curved, seamless floor far beyond the motion envelope.
    sweep = (
        [(-15.0, 0.0)]
        + [(3.0 + 2 * math.sin(t), 2.0 - 2 * math.cos(t)) for t in np.linspace(0, math.pi / 2, 41)]
        + [(5.0, 12.0)]
    )
    aim = Vector((-3.7, 1.0, 0.0) if near else (0.45, -3.50, 0.0)).normalized()
    perp = Vector((aim.y, -aim.x, 0.0))
    verts = [aim * y + perp * x + Vector((0, 0, z)) for y, z in sweep for x in (-14.0, 14.0)]
    floor = bpy.data.meshes.new("Studio")
    floor.from_pydata(verts, [], [(i, i + 1, i + 3, i + 2) for i in range(0, len(verts) - 2, 2)])
    ground = bpy.data.objects.new("Studio", floor)
    scene.collection.objects.link(ground)
    for poly in floor.polygons:
        poly.use_smooth = True
    mat = bpy.data.materials.new("Pavimento di misura")
    mat.diffuse_color = (0.075, 0.108, 0.135, 1)
    ground.data.materials.append(mat)

    def area(p, power, radius, color):
        bpy.ops.object.light_add(type="AREA", location=p)
        light = bpy.context.object
        light.data.energy = power
        light.data.shape = "DISK"
        light.data.size = radius
        light.data.color = color
        look(light, (0, 0, 1.12))

    area((2.4, -3.4, 4.8), 590, 3.3, (1, 0.8, 0.63))
    area((-2.5, 1.6, 3.5), 660, 2.1, (0.64, 0.8, 1))
    area((1.1, 3.9, 3.2), 280, 3, (1, 0.84, 0.72))
    area((-1, -2.3, 1.7), 85, 2.5, (0.7, 0.8, 1))
    bpy.ops.object.camera_add(location=(3.7, -1.0, 1.19) if near else (-0.45, 3.50, 1.56))
    cam = bpy.context.object
    scene.camera = cam
    cam.data.lens = 62 if near else 37
    look(cam, (0, -0.078, 0.915 if near else 1.48))
    for f in args.frames or range(0, 97, 2):
        scene.frame_set(f)
        # Illustration ONLY for the rear camera. No change to Root or any source.
        t = min(61, max(0, f - 15)) / 60.0
        pilot.location.z = 0 if near else 4.90 * t * (61 / 60.0 - t)
        scene.render.filepath = str((args.out / f"{args.view}{f:03d}.png").resolve())
        bpy.ops.render.render(write_still=True)


def measure(scene, rig, pilot, objects, sha):
    (sole,) = [o for o in objects if o.name == "Kael | Guardolo"]
    neutral = np.array([v.co[:] for v in sole.data.vertices])
    soles = {}
    for side, sign in [("L", 1), ("R", -1)]:
        ids = np.flatnonzero((neutral[:, 0] * sign > 0) & (abs(neutral[:, 2]) < 1e-5))
        toe = ids[np.argmin(neutral[ids, 1])]
        soles[side] = (ids, toe)
    assert all(len(ids) == 97 for ids, _ in soles.values())
    graph = bpy.context.evaluated_depsgraph_get()
    rows, roots, poses, toes = [], [], [], []
    for sample in range(385):
        f = sample / 4
        scene.frame_set(sample // 4, subframe=f % 1)
        bones = pilot.pose.bones
        roots.append(np.array(pilot.matrix_world @ bones["Root"].matrix))
        poses.append(
            max(
                np.max(abs(np.array(b.matrix) - np.array(bones[b.name].matrix)))
                for b in rig.pose.bones
            )
        )
        boot = sole.evaluated_get(graph)
        pts = np.array([(boot.matrix_world @ v.co)[:] for v in boot.data.vertices])
        assert np.isfinite(pts).all() and len(pts) == len(neutral)
        row = dict(
            frame=f,
            pelvis_mm=bones["Pelvis"].head.z * 1000,
            knee_split_mm=(bones["Shin.R"].head.y - bones["Shin.L"].head.y) * 1000,
            wrists_mm=(bones["Hand.R"].head.z - bones["Hand.L"].head.z) * 1000,
        )
        tips = []
        for side, (ids, toe) in soles.items():
            row[side + "_mm"] = 1000 * float(min(pts[ids, 2]))
            tips.append(pts[toe])
        toes.append(tips)
        rows.append({k: round(v, 5) for k, v in row.items()})
    root_delta = float(np.max(abs(np.array(roots) - roots[0])))
    bind_delta = float(max(poses))
    locked = [i for i, r in enumerate(rows) if r["frame"] <= 15 or r["frame"] >= 76]
    free = [i for i, r in enumerate(rows) if 15 < r["frame"] < 76]
    tip_drift = np.linalg.norm(np.array(toes)[locked, :, :2] - np.array(toes)[0, :, :2], axis=2)
    support = max(abs(rows[i][side + "_mm"]) for i in locked for side in soles)
    clearance = min(rows[i][side + "_mm"] for i in free for side in soles)
    result = dict(
        file="A_Kael_Jump.glb",
        sha256=sha,
        bytes=args.source.stat().st_size,
        rig="Kael R02 (#88)",
        reference_sha256=R02,
        blender=bpy.app.version_string,
        joints=17,
        rest_and_inverse_bind_equal=True,
        takes=1,
        tracks=17,
        markers_triangles=136,
        source_hz=120,
        samples=193,
        seconds=1.6,
        frame_hz=60,
        release=15,
        contact=76,
        root_transform_max_delta=root_delta,
        pose_matrix_max_delta=bind_delta,
        sole_vertices={s: len(k) for s, (k, t) in soles.items()},
        validation_hz=240,
        validation_samples=len(rows),
        peak_planted_height_error_mm=support,
        peak_toe_xy_drift_mm=round(float(tip_drift.max()) * 1000, 5),
        min_airborne_clearance_mm=clearance,
        ue_tested=False,
    )
    print(json.dumps(result, indent=2))
    for i in [0, 32, 60, 61, 64, 180, 188, 300, 303, 304, 324, 384]:
        print(rows[i])
    assert root_delta < 1e-6 and bind_delta < 1e-5
    assert rows[0] == dict(rows[-1], frame=0.0)
    assert support < 1 and tip_drift.max() < 0.001 and clearance > 0
    assert min(rows[180]["L_mm"], rows[180]["R_mm"]) > 100
    assert rows[32]["pelvis_mm"] < 760 and rows[324]["pelvis_mm"] < 740
    assert rows[180]["knee_split_mm"] > 150
    result["local_samples"] = rows
    (args.out / "checks.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


def compose(directory):
    """Use only the resulting frames. The second pass repeats frames at 1/3 speed."""
    import subprocess

    def label(text, x, y, size, color="f5f1e6", bold=False):
        font = "DejaVu Sans" + ("\\:style=Bold" if bold else "")
        return (
            f"drawtext=font='{font}':text='{text}':fontsize={size}:fontcolor=0x{color}:x={x}:y={y}"
        )

    def encode(files, graph, opts):
        assert all(f.is_file() for f in files)
        command = ["ffmpeg", "-loglevel", "error", "-n", "-filter_complex_threads", "2"]
        for f in files:
            command.extend(["-i", str(f)])
        subprocess.run(command + ["-filter_complex", graph, "-map", "[out]"] + opts, check=True)

    dark = "0x101c25"
    brass = "f2bb77"
    frames = [8, 15, 46, 76, 81, 96]
    words = ["Carico", "Stacco", "Volo", "Contatto", "Assorbimento", "Recupero"]
    labels = []
    for i, (f, word) in enumerate(zip(frames, words)):
        labels.append(
            f"[{i}:v]pad=516:680:2:0:{dark},"
            + label(f"{i + 1:02}   {word}", 16, 630, 25, bold=True)
            + ","
            + label(f"F{f:02}     {f / 60:.3f} s".replace(".", ","), 330, 633, 20, brass)
            + f"[p{i}]"
        )
    sheet = ";".join(labels) + ";" + "".join(f"[p{i}]" for i in range(6))
    sheet += (
        "xstack=inputs=6:layout=0_0|516_0|1032_0|0_680|516_680|1032_680,"
        f"pad=1584:1490:18:110:{dark},"
        + label("KAEL    /    SALTO", 30, 32, 40, bold=True)
        + ","
        + label(
            "PRIMA DISCESA     •     R02     /     BLENDER     /     60 FPS", 820, 45, 22, brass
        )
        + "[out]"
    )
    encode(
        [directory / "poster" / f"near{f:03}.png" for f in frames],
        sheet,
        ["-frames:v", "1", str(directory / "poses.png")],
    )
    for view in ["near", "rear"]:
        files = sorted((directory / "final").glob(view + "*.png"))
        assert [p.stem for p in files] == [f"{view}{f:03}" for f in range(0, 97, 2)]
    both = (
        f"[0:v][1:v]hstack=inputs=2,pad=1024:728:0:68:{dark},"
        + label("KAEL    /    SALTO", 20, 20, 25, bold=True)
        + ","
        + label("BLENDER     •     R02", 460, 25, 18, "b9d2de")
        + ","
        + label("01     Gesto locale   /   radice fissa", 18, 694, 18, brass)
        + ","
        + label("02     Arco di prova esterno al GLB", 531, 694, 18, brass)
        + ",split=2[a][b];[a]"
        + label("1×     TEMPO REALE", 782, 24, 18, bold=True)
        + ",tpad=stop_mode=clone:stop=14[fast];[b]"
        + label("⅓×     RALLENTATO", 782, 24, 18, bold=True)
        + ",setpts=3*PTS,fps=30,tpad=stop_mode=clone:stop=12[slow];"
        "[fast][slow]concat=n=2:v=1:a=0,format=yuv420p[out]"
    )
    cmd = ["ffmpeg", "-n", "-loglevel", "error", "-filter_complex_threads", "2"]
    for view in ["near", "rear"]:
        cmd.extend(
            [
                "-threads",
                "2",
                "-framerate",
                "30",
                "-pattern_type",
                "glob",
                "-i",
                str(directory / "final" / (view + "*.png")),
            ]
        )
    subprocess.run(
        cmd
        + [
            "-filter_complex",
            both,
            "-map",
            "[out]",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "2",
            "-crf",
            "17",
            "-movflags",
            "+faststart",
            str(directory / "jump.mp4"),
        ],
        check=True,
    )


if args.compose:
    compose(args.out)
else:
    s, rig, pilot, objects, sha = load()
    if args.view:
        render(s, pilot)
    else:
        measure(s, rig, pilot, objects, sha)
