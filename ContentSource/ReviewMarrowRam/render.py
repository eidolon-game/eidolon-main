"""Controlled GLB readback. Empty test stage or portico cutout only, no runtime."""
import bpy
import sys
from pathlib import Path
from mathutils import Vector

# Coordinates in metres, -Y along the lane. The camera at (9,3) looks back at (7,3).
VIEWS={
    'lane':((0,-4,1.42),(0,-.22,.73),34),
    'close':((2.33,-3.52,1.02),(0,-.69,.715),35),
    'profile':((4.22,-.72,.61),(0,-.12,.74),41),
    'motion':((2.53,-3.92,.92),(0,-.22,.73),39)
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
        assert act.frame_range[:]==(0.,69.)
        arm.animation_data.use_nla=False
        arm.animation_data.action=act
    else:
        assert len(meshes)==85 and not bpy.data.actions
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


def stage(lane):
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
    block((0,0,-.1),(16,32 if lane else 24,.2))
    if lane:
        # Laboratory cutout of cells X 5..12, Y 1..5. Keep the entry open to the west.
        # The beam at x=11 is behind the camera. The raised side bridge starts at x=9.
        block((0,-3,3.1),(10,16,.2))
        for sign in (-1,1):
            block((5*sign,-3,1.5),(.25,16,3))
            block((3*sign,5,1.5),(4,.25,3))
            # Narrow western neck (3,3) and (4,3), then the entry chamber.
            block((sign,7,1.5),(.25,4,3))
            block((2*sign,9,1.5),(2,.25,3))
            block((3*sign,12,1.5),(.25,6,3))
        block((0,7,3.1),(2,4,.2))
        block((0,12,3.1),(6,6,.2))
        block((0,15,1.5),(6,.25,3))
        block((-2,-7,.14),(1.5,8,.28))
    else:
        block((0,5,4),(28,.2,9))
        block((-5,0,4),(.2,16,9))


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


def setup(path,revision,lane):
    sc,_,_=read(path,revision)
    stage(lane)
    light((1.78,-2.38,2.74),237,1.5,(1,.78,.57))
    light((-.95,.99,2.43),244,1.25,(.51,.73,1))
    light((-1.33,-2.68,.87),92,1.64,(.78,.86,1))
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
    if mode=='movie':
        jobs=[('motion',i,f'B_{i:02d}') for i in range(70)] if label=='B' else [('motion',0,'A_00')]
    else:
        frames=[(0,'A')] if label=='A' else [(0,'B0'),(11,'B1'),(46,'B2')]
        jobs=[(v,i,v+'_'+key) for v in ('close','profile','lane') if mode in ('all','test',v)
              for i,key in frames]
    for lane in (False,True):
        selected=[job for job in jobs if (job[0]=='lane')==lane]
        if not selected:
            continue
        sc=setup(path,label=='B',lane)
        for key,frame,name in selected:
            eye,target,lens=VIEWS[key]
            sc.camera.location=eye
            aim(sc.camera,target)
            sc.camera.data.lens=lens
            sc.cycles.samples={'test':4,'movie':5}.get(mode,16)
            sc.render.resolution_x,sc.render.resolution_y=(640,360) if mode in ('test','movie') else (1280,720)
            sc.frame_set(frame)
            sc.render.filepath=str((out/(name+'.png')).resolve())
            bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    path,out,label,mode=sys.argv[sys.argv.index('--')+1:]
    assert label in ('A','B') and mode in ('all','test','movie','close','profile','lane')
    render(Path(path),Path(out),label,mode)
