"""Interrompere lo sprint con la guardia, su base #230."""

import importlib.util, sys
from pathlib import Path
import numpy as np
import bpy
from mathutils import Matrix
from scipy.interpolate import CubicHermiteSpline

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(W / "k"))
from Armed import build as a
from Armed.build import glb, frame as frame
from Heavy import build as heavy

STUDY = W / "Sprint_F_R02.blend"
START, END = 54, 226
# Beginning of deceleration, guard start and end.
CASES = dict(
    Destro=(120, 120, 155),
    Breve=(135, 135, 143),
    Rilascio=(155, 172, 198),
    Sinistro=(165, 165, 199),
)
T = np.arange(4 * START, 4 * END + 1) / 4


def clock(key):
    path = H.parent / "motion.py"
    assert glb.digest(path) == "9cfc32560475adaf24e14a40cf5ade6e50996794bab02d1547ce483bdb338e1c"
    spec = importlib.util.spec_from_file_location("sprint", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    up = CASES[key][0]
    m.UP, m.NORMAL = up, up + 33
    # Shorten the plateau by whole strides, keeping both entry and exit ramps.
    beat = up if up != 155 else 150
    apex = beat + 15.75 if up != 155 else beat + 15.25
    tail = beat + 33 if up != 155 else beat + 32
    m.BEATS = np.r_[m.BEATS[m.BEATS <= beat], apex, np.arange(tail, 307, 18)]
    knots = m.BEATS
    values = 18 * np.arange(-2, len(m.BEATS) - 2)
    if up == 155:
        # Keep the clock through the loaded right toe. A change of input at
        # F155 cannot change the denominator of its ongoing roll at F150.
        lock = 157.5
        index = np.searchsorted(knots, lock)
        knots = np.insert(knots, index, lock)
        values = np.insert(values.astype(float), index, float(m.phase(lock)))
        slopes = [1.2 if f == lock else 1 + 0.2 * m.ramp(f) for f in knots]
    else:
        slopes = [1 + 0.2 * m.ramp(f) for f in knots]
    m.phase = CubicHermiteSpline(knots, values, slopes)
    return m


def place(s, key, side="B"):
    r = s.objects["Kael"]
    r.animation_data.action = bpy.data.actions[side + "_" + key]
    r.parent.animation_data.action = bpy.data.actions["Corsa_" + key]
    s.frame_set(CASES[key][1] + 9)


def setup():
    assert (
        glb.digest(heavy.H / "studio.blend")
        == "f3987cfe5fa03a0a155002aa2ab32e09130b12d4875b23a35820119caacefbb4"
    )
    assert glb.digest(W / "ValdrisRecruitSword.glb") == a.BLADE
    assert (
        glb.digest(W / "Guard.blend")
        == "f72d611b6b0d0afee661cc434ff1816cda5c414965e27bb248ca6928e803c88c"
    )
    s, r = a.m.load_pilot(W.parent / "Kael.glb")
    r.name = "Kael"
    player = list(s.objects)
    for tr in list(r.animation_data.nla_tracks):
        r.animation_data.nla_tracks.remove(tr)
    old = set(r.data.bones.keys())
    a.upper.add_digits(r)
    for path, labels in [
        (heavy.H / "studio.blend", ["B_Centro"]),
        (W / "Guard.blend", ["B_Tenuta"]),
    ]:
        with bpy.data.libraries.load(str(path)) as (_, lib):
            lib.actions = labels
    r.animation_data.action = bpy.data.actions["B_Centro"]
    s.frame_set(0)
    grip = {p.name: p.rotation_quaternion.copy() for p in r.pose.bones if p.name not in old}

    def empty(name):
        o = bpy.data.objects.new(name, None)
        s.collection.objects.link(o)
        o.empty_display_size = 0.04
        return o

    transport = empty("Centro")
    transport.animation_data_create()
    for ob in player:
        if not ob.parent:
            ob.parent = transport
    sword = empty("Valdris")
    sword.parent = r
    sword.parent_type = "BONE"
    sword.parent_bone = "Hand.R"
    sword.matrix_basis = Matrix.Translation((0, -r.data.bones["Hand.R"].length, 0)) @ a.socket(r)
    before = set(s.objects)
    bpy.ops.import_scene.gltf(filepath=str(W / "ValdrisRecruitSword.glb"))
    for o in set(s.objects) - before:
        o.parent = sword
    r.animation_data.action = bpy.data.actions["B_Tenuta"]
    s.frame_set(90)
    D = {p.name: p.matrix.to_3x3() @ p.bone.matrix_local.to_3x3().inverted() for p in r.pose.bones}
    return s, r, player, grip, (r.pose.bones["Pelvis"].head.copy(), D)


def ready(D):
    # Damp the weapon while the left arm maintains the running rhythm.
    for n, angle, spread, gain in [
        ("Arm.R", 7, 18, 0.53),
        ("Forearm.R", -36, 15, 0.31),
        ("Hand.R", -19, 4, 0.10),
    ]:
        rest = a.R("Y", spread) @ a.R("X", angle) @ a.R("Z", -6)
        D[n] = rest.to_quaternion().slerp(D[n].to_quaternion(), gain).to_matrix()


def carry(D, G, f, begin, stop):
    for name, delay in [
        ("Spine", 0),
        ("Chest", 0.5),
        ("Head", 1.25),
        ("Arm", 0.5),
        ("Forearm", 1.0),
        ("Hand", 1.75),
    ]:
        for n in [name] if name in D else [name + ".L", name + ".R"]:
            # Subtract the delayed release response, so a short tap keeps continuous velocity.
            rise = a.ease((f - begin - delay) / 13)
            weight = rise - a.ease((f - stop - delay) / 16)
            run = D[n].to_quaternion()
            goal = G[n].to_quaternion()
            D[n] = run.slerp(
                goal, (0.93 if name not in ("Spine", "Head") else 0.58) * weight
            ).to_matrix()


def take(s, r, key, grip, guard):
    m = clock(key)
    up, begin, stop = CASES[key]
    rest = {p.name: p.head_local.copy() for p in r.data.bones}
    axes = {p.name: p.matrix_local.to_3x3() for p in r.data.bones}
    names = [n for n in axes if n not in grip and n != "Root"]
    transport = bpy.data.actions.new("Corsa_" + key)
    transport.use_fake_user = True
    time = np.arange(16 * START, 16 * END + 1) / 16
    a.keys(transport, "location", [(0, m.track(START)[0] - m.track(f)[0], 0) for f in time], time)
    poses = [m.pose(f, rest) for f in T]
    for side in "AB":
        act = bpy.data.actions.new(side + "_" + key)
        act.use_fake_user = True
        qs = {n: [] for n in names}
        locs = []
        for f, (hip, D) in zip(T, poses):
            D = D.copy()
            ready(D)
            # Keep the trailing left palm clear of the thigh when sprinting.
            phase = float(m.phase(f) % 36)
            flare = 5.5 * m.ramp(f) * a.pulse(phase, 21, 26, 29, 34)
            D["Arm.L"] = a.R("Y", -flare) @ D["Arm.L"]
            if side == "A":
                if begin <= f < stop:
                    hip, D = guard
            else:
                carry(D, guard[1], f, begin, stop)
            locs.append(axes["Pelvis"].inverted() @ (hip - rest["Pelvis"]))
            for n in names:
                par = r.pose.bones[n].parent.name
                q = (
                    (axes[n].inverted() @ D[par].transposed() @ D[n] @ axes[n])
                    .to_quaternion()
                    .normalized()
                )
                if qs[n]:
                    q.make_compatible(qs[n][-1])
                qs[n].append(q)
        for n, arr in qs.items():
            a.keys(act, f'pose.bones["{n}"].rotation_quaternion', arr, T)
        a.keys(act, 'pose.bones["Pelvis"].location', locs, T)
        for n, q in grip.items():
            a.keys(act, f'pose.bones["{n}"].rotation_quaternion', [q, q], [START, END])


def build():
    s, r, player, grip, guard = setup()
    for k in CASES:
        take(s, r, k, grip, guard)
    place(s, "Destro")
    for act in list(bpy.data.actions):
        if act.name.split("_")[-1] not in CASES:
            bpy.data.actions.remove(act)
    s.frame_start, s.frame_end = START, END
    for f, tag in [(72, "Shift"), (105, "650 cm/s")] + [
        (t, "F " + k) for k, (u, t, q) in CASES.items()
    ]:
        s.timeline_markers.new(tag, frame=f)
    r.hide_set(True)
    a.upper.frame_model()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(STUDY), compress=True)
    for o in player:
        if o != r:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    r.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
