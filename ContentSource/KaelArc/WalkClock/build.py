"""Public R02, authored cycle, two local clocks. 30 fps, 480 samples/s."""

import sys, hashlib, math
import bpy
import numpy as np
from pathlib import Path

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
PILOT = "0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f"
PERIOD = {"A": 500, "B": 480, "C": 480}
SPEED = 0.872
TAKES = {"A": "A_Attesa", "B": "B_Continuo", "C": "C_Appoggi"}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def at(s, f):
    s.frame_set(int(f), subframe=f % 1)


def curve(a, path, values, t):
    for j, x in enumerate(np.array(values).T):
        c = a.fcurves.new(path, index=j)
        pts = c.keyframe_points
        pts.add(len(t))
        pts.foreach_set("co", np.c_[t, x].astype("f").ravel())
        for pt in pts:
            pt.interpolation = "LINEAR"
        c.update()
        c.modifiers.new("CYCLES")


def plant(k, i, anchors):
    # Retain twist and ankle angle. Correct the trajectory near each edge of support.
    mats = {
        p.name: p.matrix.to_3x3() @ p.bone.matrix_local.to_3x3().inverted() for p in k.pose.bones
    }
    channels = {}
    for s, off in [("L", 0), ("R", 240)]:
        u, v, w = [n + "." + s for n in ("Thigh", "Shin", "Foot")]
        hip, knee, ankle = [k.pose.bones[n].head.copy() for n in (u, v, w)]
        t = (i - off) % 480
        r = t if t < 360 else t - 480
        near = max(0, -r, r - 240)
        h = max(0, min(1, (near - 5) / 27))
        if h >= 1:
            continue
        fraction = 1 - h * h * (3 - 2 * h)
        target = anchors[s].copy()
        target.y += SPEED * r / 480
        if near:
            target.z = ankle.z
        target = ankle.lerp(target, fraction)
        axis = target - hip
        norm = axis.normalized()
        a, c = knee - hip, ankle - knee
        pole = (a - norm * a.dot(norm)).normalized()
        distance = (a.length_squared - c.length_squared + axis.length_squared) / (2 * axis.length)
        assert distance < a.length, (s, i, distance, a.length)
        bend = hip + distance * norm + math.sqrt(a.length_squared - distance**2) * pole
        mats[u] = a.rotation_difference(bend - hip).to_matrix() @ mats[u]
        mats[v] = c.rotation_difference(target - bend).to_matrix() @ mats[v]
        for n in [u, v, w]:
            bone = k.pose.bones[n]
            base = bone.bone.matrix_local.to_3x3()
            channels[n] = (
                base.inverted() @ mats[bone.parent.name].transposed() @ mats[n] @ base
            ).to_quaternion()
    return channels


def build():
    model = W.parent / "Kael.glb"
    assert sha(model) == PILOT
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 30
    s.frame_start, s.frame_end = 0, 120
    bpy.ops.import_scene.gltf(filepath=str(model), bone_heuristic="BLENDER")
    k = s.objects["Kael"]
    for tr in list(k.animation_data.nla_tracks):
        k.animation_data.nla_tracks.remove(tr)
    ref = bpy.data.actions["Walk_Kael"]
    assert np.allclose(ref.frame_range, [1.25, 31.25])
    k.animation_data.action = ref
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    anchors = {}
    for side, f in zip("LR", (1.25, 16.25)):
        at(s, f)
        anchors[side] = k.pose.bones["Foot." + side].head.copy()
    for mode, period in PERIOD.items():
        a = bpy.data.actions.new(TAKES[mode])
        a.use_fake_user = True
        for fc in ref.fcurves:
            assert fc.data_path.startswith("pose.bones")
        values = {}
        t = np.arange(period + 1) / 16
        for f in t:
            at(s, (max(1.25, f) if mode == "A" else f + 1.25))
            corrected = plant(k, round(f * 16), anchors) if mode == "C" else {}
            for p in k.pose.bones:
                for prop in ["location", "rotation_quaternion", "scale"]:
                    path = 'pose.bones["' + p.name + '"].' + prop
                    value = (
                        corrected.get(p.name, p.rotation_quaternion)
                        if prop == "rotation_quaternion"
                        else getattr(p, prop)
                    )
                    values.setdefault(path, []).append(list(value))
        for path, rows in values.items():
            v = np.array(rows)
            if path.endswith("rotation_quaternion"):
                for j in range(1, len(v)):
                    if v[j - 1] @ v[j] < 0:
                        v[j] *= -1
            if "Root" in path or path.endswith("scale"):
                assert abs(v - v[0]).max() < 0.00001
                continue
            if path.endswith("location") and "Pelvis" not in path:
                assert abs(v).max() < 0.00001
                continue
            curve(a, path, v, t)
    for o in s.objects:
        o.hide_viewport = False
    k.animation_data.action = bpy.data.actions[TAKES["C"]]
    for a in list(bpy.data.actions):
        if a.name not in TAKES.values():
            bpy.data.actions.remove(a)
    carrier = bpy.data.objects.new("Percorso", None)
    s.collection.objects.link(carrier)
    k.parent = carrier
    carrier.empty_display_size = 0.05
    for f in (0, 120):
        carrier.location = (0, -f * SPEED / 30, 0)
        carrier.keyframe_insert("location", frame=f)
    for fc in carrier.animation_data.action.fcurves:
        for pt in fc.keyframe_points:
            pt.interpolation = "LINEAR"
    for f in range(0, 121, 15):
        s.timeline_markers.new(("C sinistro" if f % 30 == 0 else "C destro"), frame=f)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    k.hide_set(True)
    s.frame_set(30)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(W / "Passo_R02.blend"), compress=True)
    for o in list(s.objects):
        if o != k and o != carrier:
            bpy.data.objects.remove(o, do_unlink=True)
    k.hide_set(False)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
