"""Fixed-camera comparison. Every moving object comes from the imported GLB."""
from math import pi, cos, sin
from pathlib import Path
from random import Random
import subprocess
import sys

import bpy
from mathutils import Vector

FPS, FRAMES = 24, 75
# Camera, aim height, horizontal field in mm on a 36 mm sensor, W, H.
VIEWS = {
    'passage': ((.48,-3.55,1.58),1.09,31,1440,900),
    'detail': ((.04,-1.65,1.63),1.50,31,1280,960),
    'side': ((1.94,-.69,1.64),1.40,32,1280,960),
    'film': ((0,-1.82,1.58),1.45,34,672,576),
}


def read(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, FRAMES
    bpy.ops.import_scene.gltf(filepath=str(Path(path).resolve()))
    sc.frame_set(0)
    flame, = [o for o in sc.objects if o.name.endswith('-flame')]
    sparks = sorted([o for o in sc.objects if '-spark-' in o.name],key=lambda s:s.name)
    assert len(sparks)==6
    return sc,flame,sparks


def material(label,color,rough,metallic,frequency,strength):
    mat = bpy.data.materials.new(label)
    mat.use_nodes = True
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    shader=nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value=rough
    shader.inputs['Metallic'].default_value=metallic
    coords=nodes.new('ShaderNodeTexCoord')
    field=nodes.new('ShaderNodeTexNoise')
    field.inputs['Scale'].default_value=frequency
    field.inputs['Detail'].default_value=5
    field.inputs['Roughness'].default_value=.68
    links.new(coords.outputs['Object'],field.inputs['Vector'])
    ramp=nodes.new('ShaderNodeValToRGB')
    for k,element in enumerate(ramp.color_ramp.elements):
        element.position=(.306,.704)[k]
        element.color=(*[c*(.45,1.48)[k] for c in color],1)
    links.new(field.outputs[0],ramp.inputs[0])
    links.new(ramp.outputs[0],shader.inputs['Base Color'])
    bump=nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value=.014
    bump.inputs['Strength'].default_value=strength
    links.new(field.outputs[0],bump.inputs['Height'])
    links.new(bump.outputs[0],shader.inputs['Normal'])
    return mat


def finish(mat,bevel=0):
    obj=bpy.context.object
    obj.data.materials.append(mat)
    if bevel:
        b=obj.modifiers.new('Edge','BEVEL')
        b.width,b.segments=bevel,2
        b.harden_normals=True
    return obj


def block(center,span,mat,b=.012):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center)
    ob=bpy.context.object
    ob.dimensions=span
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(mat,b)


def turned(h,top,r1,r2,mat,b=.004,n=16):
    bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r1,radius2=r2,
                                    depth=top-h,location=(0,0,(top+h)/2))
    return finish(mat,b)


def rig():
    # Common analytical support matching the original local canvas proportions.
    rng=Random(193)
    rock=[material('Masonry '+str(i),(.14*s,.153*s,.164*s),.91,0,7,.51)
          for i,s in enumerate((.77,.85,1,1.16))]
    dark=material('Recess',(.036,.041,.042),.98,0,18,.43)
    iron=material('Wrought iron',(.074,.058,.048),.54,.68,29,.19)
    brass=material('Brass',(.42,.213,.071),.48,.73,31,.19)
    coal=material('Charcoal',(.015,.012,.010),.88,0,41,.43)
    block((0,1.058,1.5),(8,.24,4.2),dark)
    block((0,0,-.1),(9,7,.19),dark)
    for row in range(10):
        x=-4.2+rng.random()*.75
        while x<4.0:
            w=rng.uniform(.51,1.21)
            block((x+w/2,rng.uniform(.827,.887),.211+.422*row),
                  (w-.012,.4,.408),rng.choice(rock),rng.uniform(.008,.024))
            x+=w
    for sign in (-1,1):
        x=sign*1.34
        for i in range(8):
            block((x,.51,.224+.448*i),(.46,.41,.438),rng.choice(rock),.021)
        for z in (.11,2.21):
            block((x,.49,z),(.59,.51,.16),rock[2],.012)
    for i in range(7):
        for j in range(3):
            block(((i-3)*.85+j%2*.32,.29-j*.69,-.055),(.842,.683,.11),rock[i%4])
    block((-2.75,-.58,1.3),(.56,3.5,3.2),rock[0],.02)
    scale=.86
    turned(0,1.17*scale,.151*scale,.15*scale,iron,n=12)
    for z in (.12,.28,1.0):
        turned((z-.07)*scale,z*scale,.19*scale,.19*scale,brass)
    turned(1.0*scale,1.36*scale,.16*scale,.35*scale,iron,.007,24)
    turned(1.295*scale,1.34*scale,.339*scale,.348*scale,brass,.004,24)
    for k in range(12):
        a=2*pi*k/12
        x,y=cos(a),sin(a)
        obj=block((x*.210,y*.210,1.001),(.017,.026,.29),iron,.004)
        obj.rotation_euler=(0,.483,a)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.011,
                                              location=(x*.295,y*.295,1.132))
        finish(iron)
    for _ in range(48):
        r=.247*rng.random()**.5
        t=2*pi*rng.random()
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,
            radius=rng.uniform(.035,.069),location=(r*cos(t),r*sin(t),1.143),
            rotation=(rng.random(),rng.random(),rng.random()))
        ob=finish(coal)
        ob.scale.z=.48


def aim(o,z):
    o.rotation_euler=(Vector((0,0,z))-o.location).to_track_quat('-Z','Y').to_euler()


def setup(path):
    sc,flame,sparks=read(path)
    # Measure the emitted surface, with the same fixed laboratory bounce on both sides.
    for obj in [flame,*sparks]:
        obj.visible_shadow=False
        obj.visible_diffuse=False
        obj.visible_glossy=False
        obj.active_material.cycles.emission_sampling='NONE'
    rig()
    sc.world=bpy.data.worlds.new('Cool interior')
    sc.world.color=(.025,.038,.056)
    # Constant bounce and key in A and B. No light keyframes.
    for pos,rgb,energy,size,kind in [
            ((-.04,-.13,1.48),(1,.28,.052),39,.093,'POINT'),
            ((-2.1,-1.9,2.65),(.41,.62,1),86,2.2,'AREA'),
            ((2.9,-1.36,2.5),(.44,.73,1),64,1.7,'AREA'),
            ((.25,-2.25,1.9),(1,.63,.32),29,1.8,'AREA')]:
        bpy.ops.object.light_add(type=kind,location=pos)
        o=bpy.context.object
        o.data.color,o.data.energy=rgb,energy
        if kind=='AREA':
            o.data.shape='DISK'
            o.data.size=size
            aim(o,1.2)
        else:
            o.data.shadow_soft_size=size
    bpy.ops.object.camera_add()
    sc.camera=bpy.context.object
    sc.camera.data.sensor_width=36
    sc.render.engine='CYCLES'
    sc.render.use_persistent_data=True
    sc.cycles.device='CPU'
    sc.cycles.seed=96
    sc.cycles.use_animated_seed=False
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.cycles.transparent_max_bounces=12
    sc.cycles.adaptive_threshold=.046
    sc.view_settings.view_transform='Khronos PBR Neutral'
    sc.view_settings.look='None'
    sc.view_settings.exposure=-.42
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.use_nodes=True
    nt=sc.node_tree
    nt.nodes.clear()
    view=nt.nodes.new('CompositorNodeRLayers')
    haze=nt.nodes.new('CompositorNodeGlare')
    haze.glare_type='FOG_GLOW'
    haze.quality='HIGH'
    haze.threshold=.86
    haze.size=7
    haze.mix=.0
    out=nt.nodes.new('CompositorNodeComposite')
    nt.links.new(view.outputs['Image'],haze.inputs[0])
    nt.links.new(haze.outputs[0],out.inputs[0])
    return sc


def shoot(sc,view,path,frame,mode):
    xyz,z,lens,w,h=VIEWS[view]
    sc.camera.location=xyz
    sc.camera.data.lens=lens
    aim(sc.camera,z)
    sc.render.resolution_x,sc.render.resolution_y=w,h
    sc.render.resolution_percentage=50 if mode=='test' else 100
    sc.cycles.samples={'test':8,'film':10}.get(mode,36)
    sc.frame_set(frame)
    sc.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)


def static_pass(sc, folder, label):
    """Cache the common static rig for film frames. Retain its depth as a holdout."""
    xyz,z,lens,w,h=VIEWS['film']
    sc.camera.location=xyz
    sc.camera.data.lens=lens
    aim(sc.camera,z)
    sc.render.resolution_x,sc.render.resolution_y=w,h
    sc.render.resolution_percentage=100
    sc.cycles.samples=48
    meshes=[o for o in sc.objects if o.type=='MESH']
    moving=[o for o in meshes if o.name.startswith(('Profile11-','Torch11-'))]
    assert len(moving)==7
    for obj in moving:
        obj.hide_render=True
    sc.render.use_compositing=False
    path=folder/(label+'_rig.exr')
    sc.render.image_settings.file_format='OPEN_EXR'
    sc.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    for obj in meshes:
        obj.hide_render=False
        if obj not in moving:
            obj.is_holdout=True
    sc.render.film_transparent=True
    sc.render.use_compositing=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    nt=sc.node_tree
    image=nt.nodes.new('CompositorNodeImage')
    image.image=bpy.data.images.load(str(path))
    combine=nt.nodes.new('CompositorNodeAlphaOver')
    nt.links.new(image.outputs[0],combine.inputs[1])
    nt.links.new(nt.nodes.get('Render Layers').outputs[0],combine.inputs[2])
    nt.links.new(combine.outputs[0],nt.nodes.get('Glare').inputs[0])


def render(src,out,label,mode):
    assert label in ('before','after')
    assert mode in ('test','still','film','frame')
    out.mkdir(parents=True,exist_ok=True)
    sc=setup(src)
    if mode=='film':
        static_pass(sc,out,label)
        for i in range(FRAMES):
            shoot(sc,'film',out/f'{label}_{i:03d}.png',i,mode)
    else:
        for view in (['detail'] if mode=='frame' else ['detail','passage','side']):
            shoot(sc,view,out/f'{view}_{label}.png',14,mode)


def encode(frames, path):
    inputs=[]
    for label in ('before','after'):
        assert all((frames/f'{label}_{i:03d}.png').exists() for i in range(FRAMES))
        inputs+=['-framerate','24','-i',str(frames/(label+'_%03d.png'))]
    font='fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    overlay=(
        'hstack,pad=iw:ih+92:0:54:color=0x101b22,'
        f"drawtext={font}:text='A    /    PROFILO 2D IN GLB':fontsize=20:x=25:y=16:fontcolor=0xffdba5,"
        f"drawtext={font}:text='B    /    FIAMMA 3D':fontsize=20:x=w/2+25:y=16:fontcolor=0xa2ddda,"
        f"drawtext={font}:text='PRIMA DISCESA     ·     TORCIA     /     STUDIO 11':fontsize=14:x=25:y=h-27:fontcolor=0xe0e8e8,"
        f"drawtext={font}:text='BLENDER     ·     CAMERA FISSA     ·     24 FPS':fontsize=14:x=w-tw-26:y=h-27:fontcolor=0xe0e8e8")
    subprocess.run(['ffmpeg','-v','error','-n',*inputs,'-filter_complex',overlay,'-frames:v',
                    str(FRAMES),'-c:v','libx264','-pix_fmt','yuv420p','-crf','17',
                    '-movflags','+faststart',str(path)],check=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if args[0]=='encode':
        encode(Path(args[1]),Path(args[2]))
    else:
        render(Path(args[0]),Path(args[1]),args[2],args[3])
