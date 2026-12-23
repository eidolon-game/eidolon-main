"""One local shape follows the existing hinge. All original actions are linked by name."""

from pathlib import Path
import sys
import bpy
import numpy as np

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(H.parent))
from Stop import build as b
from Stop.build import m as m

BASE = b.H / "studio.blend"
SHA = "692ad64a358fa87eeaac151dfa944dcb27a06d6f1892ece5f75653c2e0658113"
BODY = "SM_MineBorer_Body"
KEY = "Ventre del muscolo"
STUDY = W / "Piastra_R02.blend"


def shape(v, ids):
    field = np.zeros_like(v)
    move = np.array([-0.65, 0.45, -1.0])
    field[ids] = m.smooth((v[ids, 2:3] - 1.12) / 0.65) * move * (0.065 / np.linalg.norm(move))
    return field


def weight(c, t):
    # The first seven degrees take up clearance. Relax the leg only under a raised rim.
    opening = c.body(t)[2]
    angle = np.degrees(m.META["rear_open_from_rest"]["radians"] * opening)
    return float(m.smooth((60.0 - angle) / 53.0))


def names(label, side):
    return "Tessuto_" + label if side == "B" else "Tessuto_Originale"


def activate(s, label, side="B"):
    s.objects[BODY].data.shape_keys.animation_data.action = bpy.data.actions[names(label, side)]
    b.activate(s, label)


def build():
    assert b.sha(BASE) == SHA
    ob, v, tri, mat, w, groups, low = m.read(W)
    ids = np.flatnonzero((groups == 3) & np.isin(np.arange(len(v)), tri[mat == 1]))
    delta = shape(v, ids)
    s, k = b.hero.load_pilot(W.parent / "Kael.glb")
    player = list(s.objects)
    k.name = "Kael"
    for t in list(k.animation_data.nla_tracks):
        k.animation_data.nla_tracks.remove(t)
    with bpy.data.libraries.load(str(BASE)) as (src, lib):
        lib.objects = [
            m.RIG,
            *["SM_MineBorer_" + n for n in m.PIV],
            "Giocatore",
            "Percorso",
            "Ostacolo",
        ]
        lib.actions = [
            p + label for label in b.CASES for p in ("", "Percorso_", "Giocatore_", "R02_")
        ]
    for o in lib.objects:
        s.collection.objects.link(o)
    for act in lib.actions:
        act.use_fake_user = True
    for o in player:
        if not o.parent:
            o.parent = s.objects["Giocatore"]
    obj = s.objects[BODY]
    assert np.max(abs(b.points(obj) + m.BODY - v)) < 1e-5
    obj.shape_key_add(name="Basis")
    key = obj.shape_key_add(name=KEY, from_mix=False)
    key.data.foreach_set("co", (b.points(obj) + delta).astype("f").ravel())
    obj.data.shape_keys.animation_data_create()
    for label in ["Originale", *b.CASES]:
        act = b.new("Tessuto_" + label)
        fc = act.fcurves.new(key.path_from_id("value"))
        if label == "Originale":
            times = [0, 480]
            weights = [0.0, 0.0]
        else:
            c = b.Lane(label)
            times = np.r_[
                0, c.h + 15 + np.arange(81) / 10, c.ready - 8 + np.arange(81) / 10, c.end + 4
            ]
            weights = [weight(c, t) for t in times]
        fc.keyframe_points.add(len(times))
        fc.keyframe_points.foreach_set("co", np.c_[times, weights].astype("f").ravel())
        for pt in fc.keyframe_points:
            pt.interpolation = "LINEAR"
        fc.update()
    activate(s, b.B)
    k.hide_set(True)
    s.objects[m.RIG].hide_set(True)
    for t, tag in [
        (84, "Carica"),
        (118, "Passo · impatto"),
        (133, "Apertura"),
        (239, "Chiusura"),
        (247, "Rientro"),
        (375, "Riposo"),
    ]:
        s.timeline_markers.new(tag, frame=t)
    s.frame_set(134)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(STUDY), compress=True)
    for o in player:
        if o != k:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    k.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
