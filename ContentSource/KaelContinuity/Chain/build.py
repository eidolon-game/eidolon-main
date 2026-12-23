"""Begin the second launch without releasing the previous plant early."""

from pathlib import Path
import math
import sys
import bpy
from mathutils import Vector
import importlib.util

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
spec = importlib.util.spec_from_file_location("direction", H.parent / "Direction/build.py")
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)
m, upper = d.m, d.upper
REF = H.parent / "UpperBody/KaelArms.blend"
PHASES = [120, 122, 126]
A = "A_Taglio_120"


def name(phase):
    return "B_Ripresa_" + str(phase)


# Reference timeline is rebased so all second launches occur at F102.
# A lateral acceleration changes the tangent only while the input is held.
# STOP is a release in flight. Momentum is retained after release.
def track(f, phase, accel=0.0, stop=115):
    if f <= 102:
        x, h, speed = m.track(f - 102 + phase)
        return (0.0, m.track(phase)[0] - x, h), 0.0
    x, h, speed = m.track(f)
    t = max(0.0, (min(f, m.LAND) - 105) / 60)
    tau = min(t, (stop - 105) / 60)
    side = accel * tau
    dx = side * (t - 0.5 * tau)
    yaw = math.atan2(side, 8.5)
    extra = max(0.0, x - m.D2)
    return (dx + extra * math.sin(yaw), m.D1 - min(x, m.D2) - extra * math.cos(yaw), h), yaw


def stage(s, phase, accel=0.0, stop=115, follow=True):
    parent = s.objects["Spostamento esterno"]
    parent.animation_data_clear()
    for i in range(72 * 8, 168 * 8 + 1):
        f = i / 8
        pos, yaw = track(f, phase, accel, stop)
        parent.location = pos
        parent.rotation_euler.z = yaw if follow else 0
        parent.keyframe_insert("location", frame=f)
        parent.keyframe_insert("rotation_euler", index=2, frame=f)
    for fc in parent.animation_data.action.fcurves:
        for pt in fc.keyframe_points:
            pt.interpolation = "LINEAR"
    s.timeline_markers.clear()
    for f, tag in [
        (204 - phase, "Q 1"),
        (217 - phase, "FootLeft 1"),
        (102, "Q 2"),
        (114, "Raccordo"),
        (115, "FootLeft 2"),
        (125, "FootRight"),
        (142, "FootLeft"),
        (155, "FootRight"),
        (162, "Riposo"),
    ]:
        s.timeline_markers.new(tag, frame=f)
    if accel:
        s.timeline_markers.new("Cambio in aria", frame=105)
        if stop < m.LAND:
            s.timeline_markers.new("Rilascio", frame=stop)
    s.frame_set(106)


def create():
    assert d.hashlib.sha256(REF.read_bytes()).hexdigest() == d.SOURCE
    s, r = m.load_pilot(W.parent / "Kael.glb")
    upper.add_digits(r)
    for o in s.objects:
        o.hide_viewport = o != r
    with bpy.data.libraries.load(str(REF)) as (_, lib):
        lib.actions = [upper.B]
    base = bpy.data.actions[upper.B]
    r.animation_data.action = base
    names = [p.name for p in r.pose.bones if p.name != "Root"]

    def pose(f):
        s.frame_set(int(f), subframe=f % 1)
        return r.pose.bones["Pelvis"].location.copy(), {
            n: r.pose.bones[n].rotation_quaternion.copy() for n in names
        }

    for phase in PHASES:
        act = base.copy()
        act.name = name(phase)
        act.use_fake_user = True
        for fc, old in zip(act.fcurves, base.fcurves):
            points = fc.keyframe_points
            source = old.keyframe_points
            for i in range(102 * 4 + 1):
                points[i].co.y = source[max(0, i + (phase - 102) * 4)].co.y
            fc.update()
        if phase == 120:
            abrupt = act.copy()
            abrupt.name = A
            abrupt.use_fake_user = True
            for fc, old in zip(abrupt.fcurves, base.fcurves):
                fc.keyframe_points[408].co.y = old.keyframe_points[408].co.y
                fc.update()
        curves = {
            (fc.data_path.split('"')[1], fc.array_index, fc.data_path.endswith("location")): fc
            for fc in act.fcurves
        }
        for i in range(409, 456):
            f = i * 0.25
            u = f - 102
            # Keep the first derivative of the incoming swing, then damp the reference.
            incoming, src = pose(phase + 2.25 * (1 - math.exp(-u / 2.25)))
            dst, goal = pose(f)
            _, intercept = pose(f + 5 * (1 - d.smooth(u / 11)))
            loc = incoming.lerp(dst, d.smooth((u - 0.8) / 9.6))
            if phase == 126:
                flex = 0.007 * d.smooth(u / 3.6) * d.smooth((9.0 - u) / 3.6)
                loc += r.data.bones["Pelvis"].matrix_local.inverted().to_3x3() @ Vector(
                    (0, 0, flex)
                )
            for n in names:
                part = n.split(".")[0]
                if part in ("Thigh", "Shin", "Foot", "Pelvis"):
                    t = d.smooth(u / (9.25 if part == "Pelvis" else 8.6))
                    q = src[n].slerp(goal[n], t)
                else:
                    onset = {"Forearm": 0.4, "Hand": 0.85}.get(
                        part, 0 if part in ("Arm", "Spine", "Chest", "Head") else 1.1
                    )
                    t = d.accelerate((u - onset) / 10.7)
                    q = src[n].slerp(intercept[n], t)
                for j in range(4):
                    curves[n, j, False].keyframe_points[i].co.y = q[j]
            for j in range(3):
                curves["Pelvis", j, True].keyframe_points[i].co.y = loc[j]
        for fc in act.fcurves:
            fc.update()
    r.animation_data.action = bpy.data.actions[name(120)]
    for tr in list(r.animation_data.nla_tracks):
        r.animation_data.nla_tracks.remove(tr)
    for act in list(bpy.data.actions):
        if act.name not in [A] + [name(p) for p in PHASES]:
            bpy.data.actions.remove(act)
    parent = bpy.data.objects.new("Spostamento esterno", None)
    s.collection.objects.link(parent)
    parent.empty_display_size = 0.04
    for o in list(s.objects):
        o.hide_viewport = False
        if o != parent and not o.parent:
            o.parent = parent
    s.frame_start, s.frame_end = 72, 168
    stage(s, 120, 5.12)
    upper.frame_model()
    r.hide_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(W / "Doppia_R02.blend"), compress=True)
    for o in list(s.objects):
        if o not in (r, parent):
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    r.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    create()


def inspect_case(phase, accel=5.12, stop=115, abrupt=False):
    assert phase in PHASES
    s = bpy.context.scene
    assert not abrupt or phase == 120
    s.objects["Kael"].animation_data.action = bpy.data.actions[A if abrupt else name(phase)]
    stage(s, phase, accel, stop, not abrupt)
