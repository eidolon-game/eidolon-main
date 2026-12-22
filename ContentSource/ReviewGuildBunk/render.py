"""Read the visual GLB only. The fixed interior is a temporary lighting rig."""
import json
from math import pi
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
PLACEMENTS=HERE.parents[1]/'Content/Eidolon/Environment/FirstDescent/assembly-studies.json'


def read(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    obj,=bpy.context.scene.objects
    assert obj.type=='MESH'
    return obj


def surface(name,low,high,scale,strength):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    shader=nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value=.79
    coord=nodes.new('ShaderNodeTexCoord')
    mult=nodes.new('ShaderNodeVectorMath')
    mult.operation='MULTIPLY'
    mult.inputs[1].default_value=scale
    links.new(coord.outputs['Object'],mult.inputs[0])
    noise=nodes.new('ShaderNodeTexNoise')
    noise.inputs['Detail'].default_value=5.
    noise.inputs['Roughness'].default_value=.66
    links.new(mult.outputs[0],noise.inputs[0])
    ramp=nodes.new('ShaderNodeValToRGB')
    for i,e in enumerate(ramp.color_ramp.elements):
        e.position=(.298,.703)[i]
        e.color=(*(low if not i else high),1)
    links.new(noise.outputs[0],ramp.inputs[0])
    links.new(ramp.outputs[0],shader.inputs['Base Color'])
    bump=nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value=.009
    bump.inputs['Strength'].default_value=strength
    links.new(noise.outputs[0],bump.inputs['Height'])
    links.new(bump.outputs[0],shader.inputs['Normal'])
    return mat


def block(pos,size,mat,r=.006):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos)
    o=bpy.context.object
    o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if r:
        bevel=o.modifiers.new('Break edge','BEVEL')
        bevel.width=r
        bevel.segments=2
        bevel.harden_normals=True
    o.data.materials.append(mat)


def rig():
    rng=Random(2194)
    wall=surface('Lime',(.116,.107,.077),(.327,.297,.213),(1,1,1),.44)
    recess=surface('Joists',(.014,.008,.006),(.064,.036,.017),(4,4,.24),.41)
    plank=[]
    for f in (.8,.87,1.12,1,1.24):
        plank.append(surface('Board',(.039*f,.019*f,.009*f),(.162*f,.088*f,.041*f),(.4,9,5),.38))
    block((0,0,-.127),(10,16,.20),recess)
    for j in range(33):
        y=j*.23-4.1
        for i in range(-2,3):
            block((i*2.27+.55*(j%3),y,-.020),(2.264,.227,.04),rng.choice(plank),.003)
    # Studio walls, not a proposed floor plan.
    for side in (-1,1):
        x=3.35*side
        block((x,0,1.68),(.16,12,3.36),wall)
        for y in (.36,3.08,-1.6):
            block((side*3.235,y,1.64),(.157,.18,3.28),recess)
        for z in (.115,.79,2.6):
            block((side*3.214,0,z),(.109,9,.16 if z!=.79 else .073),recess)
        for j in range(-8,15):
            block((side*3.244,.216*j,.42),(.064,.211,.69),recess,.003)
    block((0,3.39,1.7),(7,.18,3.4),wall)
    block((0,3.24,.396),(6.7,.1,.792),recess)
    for i in range(32):
        block((i*.213-3.31,3.177,.433),(.209,.038,.724),recess,.003)
    for height in (.084,.80,2.56):
        block((0,3.11,height),(6.6,.138,.11),recess)
    for x in (-3.08,-1.83,-.78,.78,1.83,3.08):
        block((x,3.157,1.67),(.165,.264,3.34),recess,.012)
        block((x,3.097,2.54),(.213,.27,.31),recess,.012)
    for y in (-.72,1.1,2.9):
        block((0,y,3.04),(6.7,.20,.25),recess)
    block((0,0,3.31),(7,10,.13),recess)


def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()


def light(pos,target,rgb,power,size):
    bpy.ops.object.light_add(type='AREA',location=pos)
    o=bpy.context.object
    o.data.shape='DISK'
    o.data.size=size
    o.data.color=rgb
    o.data.energy=power
    aim(o,target)


def setup(path,dawn):
    obj=read(path)
    sc=bpy.context.scene
    studies=json.loads(PLACEMENTS.read_text())
    study,=[s for s in studies['studies'] if s['id']=='env_study_dormitory']
    places=[p for p in study['placements'] if p['asset_id']=='env_asset_dorm_bunk']
    assert len(places)==2
    other=obj.copy()
    sc.collection.objects.link(other)
    for o,place in zip((obj,other),places):
        o.location=Vector(place['position_cm'])*.01
        o.rotation_mode='XYZ'
        o.rotation_euler.z=pi*place['yaw_deg']/180
    rig()
    if dawn:
        light((.9,-1.85,2.66),(-2.6,1.91,1.2),(1,.77,.49),700,.97)
        light((0,1.36,2.79),(-2.8,2,1.3),(.63,.8,1),194,2.35)
        light((-2.53,2.86,2.45),(-2.38,1.4,1.3),(1,.82,.58),36,1.1)
    else:
        for side in (-1,1):
            light((side*1.92,2.72,1.98),(side*2.74,2.05,.78),(1,.564,.258),43,.59)
            light((side*1.86,.49,2.52),(side*2.77,1.68,.96),(.5,.681,1),46,.96)
        light((0,-1.82,2.63),(0,1.6,.78),(.62,.765,1),115,2.75)
        light((0,1.37,1.26),(-2.7,1.85,.58),(.95,.80,.65),39,1.26)
        light((0,1.37,1.26),(2.7,1.85,.58),(.95,.80,.65),39,1.26)
    sc.world=bpy.data.worlds.new('Study')
    sc.world.color=(.023,.036,.059) if not dawn else (.07,.091,.137)
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.seed=76
    sc.cycles.use_animated_seed=False
    sc.cycles.use_denoising=False
    sc.cycles.use_adaptive_sampling=False
    sc.cycles.max_bounces=1
    sc.render.resolution_percentage=100
    sc.render.use_persistent_data=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.use_compositing=False
    bpy.ops.object.camera_add()
    sc.camera=bpy.context.object
    sc.camera.data.sensor_width=36
    sc.camera.data.sensor_fit='HORIZONTAL'
    return sc


VIEWS={'room':((.08,-3.14,1.57),(-.03,2,1.01),21),
       'side':((.19,.39,1.49),(-2.70,1.87,.89),23.5),
       'detail':((-1.63,1.54,.922),(-2.70,2.08,.47),30)}
VIEWS['dawn']=VIEWS['room']


def render(path,out,label,mode):
    out.mkdir(parents=True,exist_ok=True)
    for day in (False,True):
        views=[k for k in VIEWS if (k=='dawn')==day and mode in ('test','all',k)]
        if not views:
            continue
        sc=setup(path,day)
        for view in views:
            eye,target,lens=VIEWS[view]
            sc.camera.location=eye
            aim(sc.camera,target)
            sc.camera.data.lens=lens
            sc.cycles.samples=6 if mode=='test' else 64
            sc.render.resolution_x,sc.render.resolution_y=(848,477) if mode=='test' else (1280,720)
            sc.render.filepath=str((out/f'{view}_{label}.png').resolve())
            bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    src,out,label,mode=sys.argv[sys.argv.index('--')+1:]
    render(Path(src),Path(out),label,mode)
