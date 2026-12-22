"""Controlled GLB readback. Empty test stage or measured niche only, no runtime."""
import bpy
import sys
from pathlib import Path
from mathutils import Vector

VIEWS={
    'profile':((1.5,-.78,.56),(0,0,.16),41),
    'niche':((-.27,-2.48,.78),(0,-.15,.237),50),
    'distance':((.33,-3.85,1.44),(0,-.27,.31),32),
    'motion':((1.16,-1.58,.66),(0,-.02,.164),47)
}


def read(path,revision):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=60
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    arm,=[o for o in sc.objects if o.type=='ARMATURE']
    skin,=[o for o in sc.objects if o.type=='MESH' and o.name!='Icosphere']
    assert len(arm.pose.bones)==29
    anim=arm.animation_data
    anim.use_nla=False
    anim.action=None
    for bone in arm.pose.bones:
        bone.matrix_basis.identity()
    prefix='Tick17_Windup_065' if revision else 'S06_Approach_15s'
    action,=[a for a in bpy.data.actions if a.name.startswith(prefix)]
    anim.action=action
    assert action.frame_range[:]==(0.,39. if revision else 900.)
    sc.frame_set(0)
    return sc,arm,skin


def stone():
    mat=bpy.data.materials.new('Temporary limestone')
    mat.use_nodes=True
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    shader=nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value=.86
    tc=nodes.new('ShaderNodeTexCoord')
    broad=nodes.new('ShaderNodeTexNoise')
    broad.inputs['Scale'].default_value=3.3
    broad.inputs['Detail'].default_value=5.
    grain=nodes.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value=78
    grain.inputs['Detail'].default_value=3.
    for noise in (broad,grain):
        links.new(tc.outputs['Object'],noise.inputs[0])
    ramp=nodes.new('ShaderNodeValToRGB')
    for i,c in enumerate(((.023,.027,.033),(.184,.152,.116))):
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


def stage(niche):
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
    block((0,-2,-.09),(32,32,.18))
    if niche:
        # Relative to marker (1900,900,0) cm. Facing local -Y, aperture at -1 m.
        block((0,1,1.5),(2,.25,3))
        block((0,0,3.09),(2,2,.18))
        for side in (-1,1):
            block((side,0,1.5),(.25,2,3))
            block((side*.775,-1,1.5),(.45,.25,3))
            block((side*1.65,-1,1.5),(1.30,.25,3))
        block((0,-1,2.05),(1.10,.25,1.90))


def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()


def light(pos,power,size,color):
    bpy.ops.object.light_add(type='AREA',location=pos)
    o=bpy.context.object
    o.data.energy=power
    o.data.shape='DISK'
    o.data.size=size
    o.data.color=color
    aim(o,(0,0,.19))


def setup(path,revision,niche):
    sc,_,_=read(path,revision)
    stage(niche)
    light((-.54,-.61,1.27),31,.79,(1,.81,.59))
    light((.56,.62,.91),36,.61,(.51,.73,1))
    light((.34,-1.68,.52),12,.77,(1,.82,.71))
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
    for niche in (False,True):
        views=[k for k in VIEWS if (k in ('distance','niche'))==niche and
               (mode==k or (mode in ('test','all') and k!='motion'))]
        if not views:
            continue
        sc=setup(path,label=='after',niche)
        for key in views:
            eye,target,lens=VIEWS[key]
            sc.camera.location=eye
            aim(sc.camera,target)
            sc.camera.data.lens=lens
            sc.cycles.samples={'motion':6,'test':4}.get(mode,24)
            sc.render.resolution_x,sc.render.resolution_y=(640,360) if mode in ('test','motion') else (1280,720)
            for f in (range(40) if key=='motion' else [33]):
                sc.frame_set(f)
                filename=f'{label}_{f:02d}' if key=='motion' else f'{key}_{label}'
                sc.render.filepath=str((out/(filename+'.png')).resolve())
                bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    path,out,label,mode=sys.argv[sys.argv.index('--')+1:]
    assert label in ('before','after') and mode in (*VIEWS,'test','all')
    render(Path(path),Path(out),label,mode)
