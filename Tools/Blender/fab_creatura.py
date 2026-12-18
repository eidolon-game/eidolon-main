# La Gola (23 nov) - unisce un modello e le sue animazioni FBX scaricati da Fab in un solo FBX pronto per gola_nemici_import.py
# (azioni chiamate Idle, Walk, Run, Attack1, Attack2, Hit, Death, Special, Roar).
# blender -b --python fab_creatura.py -- <fbx_uscita> <fbx_modello> Clip=anim.fbx Clip2=anim2.fbx ...
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
out, mesh = argv[0], argv[1]
clips = [a.split("=", 1) for a in argv[2:]]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=mesh, automatic_bone_orientation=False, ignore_leaf_bones=False)
arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
arm.name = "Armature"; arm.data.name = "Armature"
fatte = {}
for clip, f in clips:
    if f in fatte:
        a = fatte[f].copy(); a.name = clip; a.use_fake_user = True; continue
    prima = set(bpy.data.objects); prima_az = set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=f, automatic_bone_orientation=False, ignore_leaf_bones=False)
    nuove = [a for a in bpy.data.actions if a not in prima_az]
    if not nuove: print("[FAB] nessuna azione in", f); continue
    act = nuove[0]; act.name = clip; act.use_fake_user = True; fatte[f] = act
    for a in nuove[1:]: bpy.data.actions.remove(a)
    for o in [o for o in bpy.data.objects if o not in prima]: bpy.data.objects.remove(o, do_unlink=True)
    print("[FAB]", clip, "<-", os.path.basename(f), "frame", tuple(act.frame_range))
# serve un'azione attiva (senza, l'esportatore non scrive nessuna animazione), ma quella attiva non esce come clip separata:
# si attiva una copia di servizio di Idle, cosi' Idle vera esce con le altre
arm.animation_data_create()
base = next((a for a in bpy.data.actions if a.name == "Idle"), None) or bpy.data.actions[0]
servizio = base.copy(); servizio.name = "ZZ_Servizio"; arm.animation_data.action = servizio
for o in bpy.context.scene.objects: o.select_set(o.type in ("ARMATURE", "MESH"))
bpy.ops.export_scene.fbx(filepath=out, use_selection=True, add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True,
                         bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True, object_types={"ARMATURE", "MESH"},
                         mesh_smooth_type="FACE", path_mode="COPY", embed_textures=False)
print("[FAB] scritto", out, "azioni", [a.name for a in bpy.data.actions])
