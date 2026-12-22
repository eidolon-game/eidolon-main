"""Controlled GLB readback. Empty test stage or measured ledge only, no runtime."""
import bpy
import sys
from pathlib import Path
from mathutils import Vector

VIEWS={
    'portrait':((.43,-2.16,1.47),(0,-.112,1.115),46),
    'close':((2.47,-2.60,1.81),(0,-.348,1.248),46),
    'perch':((-.47,-3.43,.52),(0,-.05,1.02),27),
    'distance':((.4,-4.93,-.15),(0,-.16,.94),26),
    'motion':((1.78,-3.62,1.48),(0,-.109,.925),33)
}


def read(path,revision):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=60
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    meshes=[o for o in sc.objects if o.type=='MESH' and o.name!='Icosphere']
    if revision:
        arm,=[o for o in sc.objects if o.type=='ARMATURE']
        act,=bpy.data.actions
        assert act.frame_range[:]==(0.,57.)
        arm.animation_data.use_nla=False
        arm.animation_data.action=act
    else:
        assert len(meshes)==84 and not bpy.data.actions
        arm=None
    sc.frame_set(0)
    return sc,arm,meshes


def stone():
    mat=bpy.data.materials.new('Temporary limestone')
    mat.use_nodes=True
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    shader=nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value=.86
    tc=nodes.new('ShaderNodeTexCoord')
    broad=nodes.new('ShaderNodeTexNoise')
    broad.inputs['Scale'].default_value=1.8
    broad.inputs['Detail'].default_value=5.
    grain=nodes.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value=78
    grain.inputs['Detail'].default_value=3.
    for noise in (broad,grain):
        links.new(tc.outputs['Object'],noise.inputs[0])
    ramp=nodes.new('ShaderNodeValToRGB')
    for i,c in enumerate(((.034,.037,.044),(.122,.112,.095))):
        e=ramp.color_ramp.elements[i]
        e.position=(.30,.717)[i]
        e.color=(*c,1)
    links.new(broad.outputs[0],ramp.inputs[0])
    links.new(ramp.outputs[0],shader.inputs['Base Color'])
    bump=nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value=.0033
    bump.inputs['Strength'].default_value=.45
    links.new(grain.outputs[0],bump.inputs['Height'])
    links.new(bump.outputs[0],shader.inputs['Normal'])
    return mat


def stage(ledge):
    material=stone()
    def block(location,size):
        bpy.ops.mesh.primitive_cube_add(size=1,location=location)
        o=bpy.context.object
        o.dimensions=size
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        o.data.materials.append(material)
        bevel=o.modifiers.new('Small edge','BEVEL')
        bevel.width=.009
        bevel.segments=2
        bevel.harden_normals=True
    if ledge:
        # Ledge top is local z=0. The arena is 1.8 m below it. No game scene.
        block((0,0,-.90),(2,2,1.8))
        block((0,1,.30),(2.25,.25,4.2))
        block((0,0,2.49),(2,2,.18))
        for side in (-1,1):
            block((side,0,.30),(.25,2.25,4.2))
            block((side*2.625,-1,.30),(3,.25,4.2))
        block((0,-3,-1.89),(8,8,.18))
        block((0,-3,2.49),(8,4,.18))
    else:
        block((0,0,-.09),(180,180,.18))
        block((0,6,5),(120,.2,10))
        block((-6,0,5),(.2,120,10))


def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()


def light(pos,power,size,color):
    bpy.ops.object.light_add(type='AREA',location=pos)
    o=bpy.context.object
    o.data.energy=power
    o.data.shape='DISK'
    o.data.size=size
    o.data.color=color
    aim(o,(0,-.12,1.03))


def setup(path,revision,ledge):
    sc,_,_=read(path,revision)
    stage(ledge)
    light((-.63,-1.82,2.04),125,1.1,(1,.76,.51))
    light((.55,.59,1.83),68,.61,(.46,.72,1))
    light((.58,-1.65,1.05),64,1.34,(.76,.90,1))
    sc.world=bpy.data.worlds.new('Ambient')
    sc.world.color=(.067,.078,.111)
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.max_bounces=1
    sc.cycles.seed=177
    sc.cycles.use_animated_seed=False
    sc.cycles.use_denoising=False
    sc.cycles.use_adaptive_sampling=False
    sc.render.use_compositing=False
    sc.render.use_persistent_data=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    bpy.ops.object.camera_add()
    sc.camera=bpy.context.object
    sc.camera.data.sensor_width=36
    sc.camera.data.sensor_fit='HORIZONTAL'
    return sc


def render(path,out,label,mode):
    out.mkdir(parents=True,exist_ok=True)
    # Static A has one pose. Both animated exports are compared at rest and at f46.
    plan=[('portrait',0,'portrait_'+label),('distance',0,'distance_'+label+'0')]
    if label!='A':
        plan.extend((k,46,k+'_'+label) for k in ('close','perch','distance'))
    if mode=='motion':
        assert label in ('B','C')
        plan=[('motion',f,f'{label}_{f:02d}') for f in range(58)]
    elif mode in VIEWS:
        plan=[p for p in plan if p[0]==mode]
    elif mode=='test':
        plan=[p for p in plan if p[0] in ('portrait','perch','distance')]
    for ledge in (False,True):
        shots=[p for p in plan if (p[0] in ('distance','perch'))==ledge]
        if not shots:
            continue
        sc=setup(path,label!='A',ledge)
        for key,frame,filename in shots:
            eye,target,lens=VIEWS[key]
            sc.camera.location=eye
            aim(sc.camera,target)
            sc.camera.data.lens=lens
            sc.cycles.samples={'motion':5,'test':4}.get(mode,26 if key=='portrait' else 20)
            sc.render.resolution_x,sc.render.resolution_y=(640,360) if mode in ('test','motion') else (1280,720)
            sc.frame_set(frame)
            sc.render.filepath=str((out/(filename+'.png')).resolve())
            bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    path,out,label,mode=sys.argv[sys.argv.index('--')+1:]
    assert label in ('A','B','C') and mode in (*VIEWS,'test','all')
    render(Path(path),Path(out),label,mode)
