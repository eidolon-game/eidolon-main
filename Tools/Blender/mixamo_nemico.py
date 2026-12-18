# (22 nov) UN MOSTRO DA MIXAMO: personaggio realistico + le sue animazioni -> Content_Raw/Nemici/<Nome>/SK_<Nome>.fbx (stesse convenzioni dei nemici provvisori:
# muso a -Y, piedi a Z=0, alto "misura vera / Def.Scale", azioni coi nomi del gioco). Poi Content/Python/gola_nemici_import.py lo porta in /Game/LaGola/Nemici/<Nome>.
# Uso: blender -b --python mixamo_nemico.py -- <cartella con gli FBX scaricati "with skin"> <Nome> <altezza vera in m> <Def.Scale>
# I file vanno scaricati da Mixamo sullo STESSO personaggio, FBX, with skin, 30 fps, camminata e corsa "In Place". Il nome del file decide la clip:
#   idle -> Idle | walk -> Walk | run -> Run | attack/slash/punch/swip/bite/stab/kick (i primi tre in ordine alfabetico) -> Attack1..3
#   hit/react/impact -> Hit | death/dying -> Death | roar/scream/taunt/yell -> Roar | jump/dodge/roll -> Special
import bpy, sys, os, math, json
from mathutils import Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
CART, NOME, ALT, SCALA = argv[0], argv[1], float(argv[2]), float(argv[3])
OUT = "D:/LaGola/Content_Raw/Nemici"

def clip_di(fn):
    f = fn.lower()
    for k, v in (("death", "Death"), ("dying", "Death"), ("idle", "Idle"), ("walk", "Walk"), ("run", "Run"), ("hit", "Hit"), ("react", "Hit"), ("impact", "Hit"),
                 ("roar", "Roar"), ("scream", "Roar"), ("taunt", "Roar"), ("yell", "Roar"), ("jump", "Special"), ("dodge", "Special"), ("roll", "Special")):
        if k in f: return v
    for k in ("attack", "slash", "punch", "swip", "bite", "stab", "kick", "strike", "swing"):
        if k in f: return "Attack"
    return None

files = sorted(f for f in os.listdir(CART) if f.lower().endswith(".fbx"))
bpy.ops.wm.read_factory_settings(use_empty=True)
rig = mesh = None; azioni = {}; nattacchi = 0
for fn in files:
    c = clip_di(fn)
    if not c: print("[MIXAMO] ignoro", fn); continue
    if c == "Attack":
        nattacchi += 1
        if nattacchi > 3: continue
        c = "Attack%d" % nattacchi
    if c in azioni: continue
    prima = set(bpy.data.objects); prima_az = set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=os.path.join(CART, fn), automatic_bone_orientation=False, ignore_leaf_bones=True)
    nuovi = [o for o in bpy.data.objects if o not in prima]; az = [a for a in bpy.data.actions if a not in prima_az]
    if not az: print("[MIXAMO] nessuna azione in", fn)
    if rig is None:
        rig = next((o for o in nuovi if o.type == 'ARMATURE'), None); mesh = [o for o in nuovi if o.type == 'MESH']
    else:
        for o in nuovi: bpy.data.objects.remove(o, do_unlink=True)
    if az: az[0].name = "NEW_" + c; azioni[c] = az[0]
    for a in az[1:]: bpy.data.actions.remove(a)
if rig is None or not mesh: raise SystemExit("[MIXAMO] nessun personaggio trovato in %s" % CART)
# una sola mesh (pelle, vestiti, capelli uniti)
bpy.ops.object.select_all(action='DESELECT')
for m in mesh: m.select_set(True)
bpy.context.view_layer.objects.active = mesh[0]
if len(mesh) > 1: bpy.ops.object.join()
mesh = mesh[0]
# scala: alto ALT/SCALA (il gioco moltiplica per Def.Scale), piedi a terra, centrato
rig.animation_data.action = azioni.get("Idle") or next(iter(azioni.values()))
bpy.context.scene.frame_set(0); rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
vs = [mesh.matrix_world @ v.co for v in mesh.data.vertices]
mnz = min(v.z for v in vs); mxz = max(v.z for v in vs); cx = sum(v.x for v in vs) / len(vs); cy = sum(v.y for v in vs) / len(vs)
s = (ALT / SCALA) / max(0.01, mxz - mnz)
M = Matrix.Scale(s, 4) @ Matrix.Translation((-cx, -cy, -mnz))
rig.matrix_world = M @ rig.matrix_world
if mesh.parent != rig: mesh.matrix_world = M @ mesh.matrix_world
bpy.context.view_layer.update()
for o in (rig, mesh):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
# le azioni portano la radice (Hips) in metri del file: dopo l'applicazione della scala i movimenti dell'anca vanno scalati allo stesso modo
for a in azioni.values():
    for fc in a.fcurves:
        if fc.data_path.endswith("location"):
            for k in fc.keyframe_points: k.co[1] *= s; k.handle_left[1] *= s; k.handle_right[1] *= s
for c, a in azioni.items(): a.name = c; a.use_fake_user = True
rig.data.pose_position = 'POSE'; rig.animation_data.action = None
rig.name = "Armature"; mesh.name = "SK_" + NOME
cart = os.path.join(OUT, NOME); os.makedirs(cart, exist_ok=True); fbx = os.path.join(cart, "SK_%s.fbx" % NOME)
bpy.ops.object.select_all(action='DESELECT'); mesh.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Y', axis_up='Z', add_leaf_bones=False,
    bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.5,
    mesh_smooth_type='FACE', path_mode='COPY', embed_textures=True, primary_bone_axis='Y', secondary_bone_axis='X')
print("[MIXAMO] %s: %s clip %s, scala %.3f" % (NOME, fbx, sorted(azioni.keys()), s))
