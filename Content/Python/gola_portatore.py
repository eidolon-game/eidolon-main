"""Importa il Portatore animato. Non sovrascrive i modelli già presenti."""
from pathlib import Path
import json
import os
import unreal as ue

src = Path(os.environ["GOLA_ATELIER"])
dst = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_saved_dir())) / 'Portatore'
lib = ue.EditorAssetLibrary
tools = ue.AssetToolsHelpers.get_asset_tools()
root = '/Game/LaGola/Protagonista'
skeleton = lib.load_asset('/Game/LaGola/Creatures/Gola_Corpo/SK_Gola_Corpo_Skeleton')
assert skeleton
rows = json.loads((src/'Inventario.json').read_text('utf8'))
rigid = json.loads((dst/'rigidi.json').read_text('utf8'))
assert len(rows)==31 and len(rigid)==20
def log(msg):
    ue.log_warning('[PORTATORE] '+msg)

def load(path, folder, kind):
    objpath = folder+'/'+path.stem
    if not lib.does_asset_exist(objpath):
        task = ue.AssetImportTask()
        task.filename = path.as_posix()
        task.destination_path = folder
        task.destination_name = path.stem
        task.automated = True
        task.replace_existing = False
        task.save = True
        if kind != ue.Texture2D:
            sk = kind == ue.SkeletalMesh
            o = ue.FbxImportUI()
            o.set_editor_property('automated_import_should_detect_type',False)
            o.mesh_type_to_import = ue.FBXImportType.FBXIT_SKELETAL_MESH if sk else ue.FBXImportType.FBXIT_STATIC_MESH
            o.import_mesh = True
            o.import_as_skeletal = sk
            o.import_animations = o.import_materials = o.import_textures = False
            if sk:
                o.skeleton = skeleton
                o.set_editor_property('create_physics_asset',False)
                data = o.skeletal_mesh_import_data
                data.set_editor_property('import_morph_targets', True)
                data.set_editor_property('use_t0_as_ref_pose',False)
            else:
                data = o.static_mesh_import_data
                data.set_editor_property('combine_meshes',True)
                data.set_editor_property('auto_generate_collision',False)
            data.set_editor_property('convert_scene_unit',True)
            data.set_editor_property('normal_import_method',ue.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
            task.options = o
        tools.import_asset_tasks([task])
    obj = lib.load_asset(objpath)
    if not isinstance(obj,kind):
        raise RuntimeError(objpath)
    return obj

repair = os.environ.get('GOLA_PORTATORE_RIPARA')=='1'
meshes = {}
for row in sorted(rows,key=lambda x:x['pezzo']!='Corpo'):
    name = 'SK_PG_'+row['pezzo']
    obj = load(src/'FBX'/(name+'.fbx'), root, ue.SkeletalMesh)
    assert obj.get_editor_property('skeleton')==skeleton, name
    names = [str(x.get_editor_property('material_slot_name')) for x in obj.get_editor_property('materials')]
    count = len(obj.get_all_morph_target_names()) if hasattr(obj,'get_all_morph_target_names') else -1
    log(f"{name} {names} morph {count}/{row['morph']}")
    meshes[name] = obj
for name in ([] if repair else rigid):
    obj = load(dst/(name+'.fbx'),root,ue.StaticMesh)
    meshes[name] = obj
    log(f'{name} {obj.get_bounds().origin} {obj.get_material_slot_names() if hasattr(obj,"get_material_slot_names") else obj.get_num_sections(0)}')

textures = {}
for path in ([] if repair else sorted(dst.glob('T_PG_*.*'))):
    key = path.stem[5:]
    obj = load(path,root+'/Tex',ue.Texture2D)
    obj.set_editor_property('max_texture_size',2048)
    obj.set_editor_property('never_stream',False)
    mode = {'Trama':ue.TextureCompressionSettings.TC_NORMALMAP,'Ruvido':ue.TextureCompressionSettings.TC_MASKS}
    obj.set_editor_property('compression_settings',mode.get(key,ue.TextureCompressionSettings.TC_DEFAULT))
    obj.set_editor_property('srgb',key not in mode)
    lib.save_loaded_asset(obj)
    textures[key] = obj
if not repair:
    assert len(textures)==16
    log('MESH 31 + 20 TEXTURE 16')
# Quattro famiglie di superfici più le varianti con maschera o trama.
mel = ue.MaterialEditingLibrary
mp = ue.MaterialProperty
matdir = root+'/Mat'
masters = {}

def master(family):
    if family in masters:
        return masters[family]
    name = 'M_PG_Atelier_'+family
    if repair:
        mat = lib.load_asset(matdir+'/'+name)
        if not mat:
            raise RuntimeError(name)
        return mat
    if lib.does_asset_exist(matdir+'/'+name):
        m = lib.load_asset(matdir+'/'+name)
        mel.delete_all_material_expressions(m)
    else:
        m = tools.create_asset(name,matdir,ue.Material,ue.MaterialFactoryNew())
    def node(cls,x,y,**attrs):
        result = mel.create_material_expression(m,cls,x,y)
        for k,v in attrs.items():
            result.set_editor_property(k,v)
        return result
    def scalar(key,v,y):
        return node(ue.MaterialExpressionScalarParameter,-680,y,parameter_name=key,default_value=v)
    def link(a,b,port,channel=''):
        if not mel.connect_material_expressions(a,channel,b,port):
            raise RuntimeError(f'{family} {a} -> {b} {port}')
    def out(a,prop,channel=''):
        if not mel.connect_material_property(a,channel,prop):
            raise RuntimeError(f'{family} -> {prop}')
    def multiply(a,b,x,y,channel=''):
        result = node(ue.MaterialExpressionMultiply,x,y)
        link(a,result,'A',channel)
        link(b,result,'B')
        return result

    m.set_editor_property('two_sided',family not in ['Pelle','Occhi'])
    tint = node(ue.MaterialExpressionVectorParameter,-500,320,parameter_name='Tinta',
                default_value=ue.LinearColor(1,1,1,1))
    fabric = family=='Trama'
    if family in ('Solido','Chioma'):
        color = tint
        if family=='Chioma':
            color = multiply(tint,scalar('Base',.24,450),-280,270)
    else:
        param,key = {'Pelle':('Pelle','Pelle_M_Giovane'),'Occhi':('Occhi','Occhi_lightblue'),
                     'Capelli':('Capelli','Ciglia'),'Stoffa':('Stoffa','Tunica'),
                     'Trama':('Stoffa','Tonaca')}[family]
        t = node(ue.MaterialExpressionTextureSampleParameter2D,-1450,0,
                 parameter_name=param,texture=textures[key])
        if family=='Capelli':
            m.set_editor_property('blend_mode',ue.BlendMode.BLEND_MASKED)
            m.set_editor_property('opacity_mask_clip_value',.33)
            out(t,mp.MP_OPACITY_MASK,'A')
        if fabric:
            uv = node(ue.MaterialExpressionTextureCoordinate,-1750,400,u_tiling=3.2,v_tiling=3.2)
            link(uv,t,'UVs')
            normal = node(ue.MaterialExpressionTextureSample,-1350,550,texture=textures['Trama'],
                          sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_NORMAL)
            link(uv,normal,'UVs')
            scale = node(ue.MaterialExpressionConstant3Vector,-970,670,
                         constant=ue.LinearColor(.66,.66,1,1))
            out(multiply(normal,scale,-750,660,'RGB'),mp.MP_NORMAL)
            rough = node(ue.MaterialExpressionTextureSample,-1350,950,texture=textures['Ruvido'],
                         sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_MASKS)
            link(uv,rough,'UVs')
            out(rough,mp.MP_ROUGHNESS,'G')
        if family in ('Capelli','Stoffa','Trama'):
            gray = node(ue.MaterialExpressionDesaturation,-980,30)
            link(t,gray,'','RGB')
            fraction = node(ue.MaterialExpressionScalarParameter,-1360,350,parameter_name='Grigio',default_value=0)
            link(fraction,gray,'Fraction')
            color = multiply(gray,tint,-280,75)
        else:
            color = multiply(t,tint,-280,75,'RGB')
    if family in ('Capelli','Chioma'):
        color = multiply(color,scalar('Forza',1,560),-100,150)
    out(color,mp.MP_BASE_COLOR)
    if not fabric:
        out(scalar('Ruvida',{'Pelle':.55,'Occhi':.24,'Stoffa':.78}.get(family,.63),860),mp.MP_ROUGHNESS)
    if family=='Solido':
        out(scalar('Metallo',0,980),mp.MP_METALLIC)
    if family!='Solido':
        for usage in (ue.MaterialUsage.MATUSAGE_SKELETAL_MESH,ue.MaterialUsage.MATUSAGE_MORPH_TARGETS):
            mel.set_material_usage(m,usage)
    mel.recompile_material(m)
    if not lib.save_loaded_asset(m,False):
        raise RuntimeError(name)
    masters[family]=m
    return m

instances = {}
def instance(name,family,key=None,values=None):
    if name in instances:
        return instances[name]
    parent = master(family)
    name_mi = 'MI_PG_Atelier_'+name
    path = matdir+'/'+name_mi
    if repair:
        mat = lib.load_asset(path)
        if not mat:
            raise RuntimeError(path)
        return mat
    mi = lib.load_asset(path) if lib.does_asset_exist(path) else tools.create_asset(
        name_mi,matdir,ue.MaterialInstanceConstant,ue.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi,parent)
    if key:
        param = 'Capelli' if family=='Capelli' else 'Stoffa'
        mel.set_material_instance_texture_parameter_value(mi,param,textures[key])
    if values:
        c,metal,rough = values
        mel.set_material_instance_vector_parameter_value(mi,'Tinta',ue.LinearColor(*c))
        mel.set_material_instance_scalar_parameter_value(mi,'Metallo',metal)
        mel.set_material_instance_scalar_parameter_value(mi,'Ruvida',rough)
    mel.update_material_instance(mi)
    if not lib.save_loaded_asset(mi,False):
        raise RuntimeError(name_mi)
    instances[name]=mi
    return mi

def surface(slot):
    key = slot.removeprefix('M_PG_')
    if key in ['Pelle','Occhi']:
        return master(key)
    if key.startswith('Sopr'):
        key = 'Sopr'
    if key.startswith(('Cap_','Barba_')) and key not in ('Cap_braid01','Cap_short04'):
        return master('Chioma')
    if key=='Guanti':
        return instance(key,'Stoffa','Stivali')
    family = ('Capelli' if key.startswith(('Cap_','Sopr','Ciglia')) else
              'Trama' if key in ('Cappuccio','Tonaca','Maglione') else 'Stoffa')
    return instance(key,family,key)

for name,obj in meshes.items():
    if name in rigid:
        slots = obj.get_editor_property('static_materials')
        for i,slot in enumerate(slots):
            key = str(slot.get_editor_property('material_slot_name'))
            values = rigid[name][key]
            obj.set_material(i,instance(name[6:]+'_'+key,'Solido',values=values))
    else:
        # Iterando un Array UE Python si ottengono copie delle struct.
        # Conservare le copie modificate e riassegnarle, poi rileggere il risultato.
        slots = []
        expected = []
        for slot in obj.get_editor_property('materials'):
            mat = surface(str(slot.get_editor_property('material_slot_name')))
            slot.set_editor_property('material_interface',mat)
            slots.append(slot)
            expected.append(mat.get_path_name())
        obj.set_editor_property('materials',slots)
        saved = [slot.get_editor_property('material_interface') for slot in obj.get_editor_property('materials')]
        if [m.get_path_name() if m else None for m in saved] != expected:
            raise RuntimeError('Materiali non applicati '+name)
    if not slots or not lib.save_loaded_asset(obj,False):
        raise RuntimeError(name)
    if name not in rigid:
        package = dst.parent.parent/'Content/LaGola/Protagonista'/(name+'.uasset')
        data = package.read_bytes()
        if not all(path.split('.')[0].encode('ascii') in data for path in expected):
            raise RuntimeError('Materiali non persistiti '+name)
    log('vestito '+name)
if repair:
    log('PASS materiali ricollegati a 31 mesh animate')
else:
    log(f'PASS 31 parti, 20 ornamenti, 16 texture, {len(masters)} materiali e {len(instances)} istanze')
