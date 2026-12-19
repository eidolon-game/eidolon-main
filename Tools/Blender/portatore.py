"""Eseguito in Blender in background. Copie di lavoro solo in Saved."""
import base64
import json
import sys
from pathlib import Path
import bpy

src, dst = map(Path, sys.argv[-2:])
dst.mkdir(exist_ok=True, parents=True)
tex = json.loads((src/'Dati/Tessuti.js').read_text('utf8').split('=',1)[1].strip().rstrip(';'))
print("MAPPE", list(tex))
for name, uri in tex.items():
    assert name.isidentifier() and uri.startswith('data:image/')
    name = {'Uomo':'Pelle_M_Giovane','Donna':'Pelle_F_Giovane','Occhi':'Occhi_lightblue'}.get(name,name)
    data = base64.b64decode(uri.split(',',1)[1], validate=True)
    suffix = '.png' if data.startswith(b'\x89PNG') else '.jpg'
    (dst/('T_PG_'+name+suffix)).write_bytes(data)

materials = {}
for path in sorted((src/'Corna').glob('*.glb'))+sorted((src/'Gioielli').glob('*.glb')):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    meshes = [o for o in bpy.context.scene.objects if o.type=='MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        mat = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mat
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes)>1:
        bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj = bpy.context.object
    obj.name = 'SM_PG_'+path.stem
    slots = {}
    for i, m in enumerate(obj.data.materials):
        m.name = 'SlotPG'+str(i)
        bs = next((node for node in m.node_tree.nodes if node.type=='BSDF_PRINCIPLED'),None) if m.node_tree else None
        slots[m.name] = [list(bs.inputs['Base Color'].default_value), bs.inputs['Metallic'].default_value,
                         bs.inputs['Roughness'].default_value] if bs else [list(m.diffuse_color), m.metallic, m.roughness]
    assert slots
    materials[obj.name] = slots
    bpy.ops.export_scene.fbx(filepath=str(dst/(obj.name+'.fbx')),use_selection=True,
        apply_scale_options='FBX_SCALE_ALL',axis_forward='-Y',axis_up='Z',
        mesh_smooth_type='OFF',add_leaf_bones=False,bake_anim=False)
assert len(materials)==20
(dst/'rigidi.json').write_text(json.dumps(materials,indent=2),'utf8')
print('PORTATORE OK',len(materials),len(tex))
