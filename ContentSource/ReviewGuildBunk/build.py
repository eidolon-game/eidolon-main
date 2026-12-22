"""Build only the recruit bed, starting with the original generator in this checkout."""
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

import bpy

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.dont_write_bytecode=True
ROOT=HERE.parents[1]
SOURCE=ROOT/'Studio/Tools/environment/build_first_descent_props.py'
MASTER='1fb9e466693f0894a959daa74c2ea63e3a24a227f6c613ac3b1c9106c71b7d28'
NAME='SM_Guild_RecruitBed'


def recipe():
    assert sha256(SOURCE.read_bytes()).hexdigest()==MASTER
    spec=importlib.util.spec_from_file_location('recruit_original',SOURCE)
    src=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(src)
    return src


def build(out,variant):
    assert variant in ('A','B')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    src=recipe()
    needed=['M_OakWorn','M_StrawTicking','M_Wool','M_Linen']
    if variant=='B':
        import bunk
        needed.append('M_IronForged')
        bunk.prepare(src)
    src.MATERIALS={k:src.MATERIALS[k] for k in needed}
    paths=src.write_textures(out/('maps-'+variant))
    if variant=='B':
        for maps,_ in paths.values():
            for key,path in maps.items():
                maps[key]=path.rename(path.with_name('Bunk13-'+path.name))
    src.M.update(src.build_materials(paths))
    src.reset_scene()
    src.SEED[0]=sum(map(ord,NAME))
    objects,hulls=src.build_recruit_bed()
    if variant=='B':
        spec=json.loads((ROOT/'Content/Eidolon/Environment/FirstDescent/kit-manifest.json').read_text())
        bunk_spec,=[a for a in spec['assets'] if a['id']=='env_asset_dorm_bunk']
        assert bunk_spec['size_cm']==[200,90,190] and bunk_spec['pivot']=='bottom_center'
        objects=bunk.adapt(src,objects)
        for mat in src.M.values():
            mat.name='Bunk13-'+mat.name
    obj=src.join(NAME if variant=='A' else 'GuildBunk13',objects)
    for v in obj.data.vertices:
        v.co.z=max(0,v.co.z)
    obj.data.update()
    # Only the visual GLB branch of the original exporter. No FBX, hull or trigger.
    bpy.ops.object.select_all(action='DESELECT')
    tri=obj.modifiers.new('Triangulate for stable tangents','TRIANGULATE')
    tri.keep_custom_normals=True
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    target=out/('Reference.glb' if variant=='A' else 'GuildBunk.glb')
    bpy.ops.export_scene.gltf(filepath=str(target),export_format='GLB',use_selection=True,
        export_apply=True,export_tangents=True,export_image_format='AUTO',export_yup=True)
    print('Exported',variant,target.stat().st_size,sha256(target.read_bytes()).hexdigest())


if __name__=='__main__':
    path,*which=sys.argv[sys.argv.index('--')+1:]
    out=Path(path).resolve()
    out.mkdir(parents=True,exist_ok=True)
    for variant in which or ['A','B']:
        build(out,variant)
