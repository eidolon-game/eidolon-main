"""Read the visual GLB only. The fixed interior is a temporary lighting rig."""
from hashlib import sha256
from math import radians
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import Vector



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


COUNTER_SHA='43ef6736b2fa5e946c194ff4b76a9c13c72effefa65f875709fac8b99f0c8c46'


def pair(path,desk):
    assert sha256(desk.read_bytes()).hexdigest()==COUNTER_SHA
    book=read(path)
    book.location=(-.33,-.06,1.05)
    book.rotation_mode='XYZ'
    book.rotation_euler.z=radians(7)
    bpy.ops.import_scene.gltf(filepath=str(desk.resolve()))
    counter,=[o for o in bpy.context.scene.objects if o!=book]
    bpy.context.view_layer.update()
    return book,counter


def setup(path,desk,rake):
    pair(path,desk)
    sc=bpy.context.scene
    rig()
    light((1.32,1.59,2.86),(.22,0,1.10),(.59,.76,1),85,1.54)
    light((1.94,-1.67,2.37),(.72,0,.9),(1,.59,.32),90,1.18)
    light((.10,-2.52,1.26),(0,0,.64),(1,.86,.71),40,1.85)
    if rake:
        light((-2.29,-.72,1.43),(0,0,.42),(1,.82,.55),146,.60)
    else:
        light((-2.44,-1.76,2.7),(-.1,0,.68),(1,.84,.59),259,1.64)
    sc.world=bpy.data.worlds.new('Study')
    sc.world.color=(.069,.080,.111)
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


VIEWS={'approach':((.14,-2.13,1.68),(-.07,0,1.05),50),
       'reader':((-.38,-.79,1.77),(-.33,-.06,1.069),51),
       'folio':((-.425,-.300,1.62),(-.305,-.062,1.077),58),
       'edge':((.022,-.553,1.193),(-.224,-.164,1.07),54)}


def render(path,desk,out,label,mode):
    out.mkdir(parents=True,exist_ok=True)
    for raking in (False,True):
        views=[k for k in VIEWS if (k=='edge')==raking and mode in ('test','all',k)]
        if not views:
            continue
        sc=setup(path,desk,raking)
        for view in views:
            eye,target,lens=VIEWS[view]
            sc.camera.location=eye
            aim(sc.camera,target)
            sc.camera.data.lens=lens
            sc.cycles.samples=4 if mode=='test' else 26
            sc.render.resolution_x,sc.render.resolution_y=(768,432) if mode=='test' else (1280,720)
            sc.render.filepath=str((out/f'{view}_{label}.png').resolve())
            bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    src,desk,out,label,mode=sys.argv[sys.argv.index('--')+1:]
    render(Path(src),Path(desk),Path(out),label,mode)
