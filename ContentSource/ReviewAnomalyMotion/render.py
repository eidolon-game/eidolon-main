"""Compare two GLBs. Read-only context from PR 113, in the same laboratory axes."""
from hashlib import sha256
from math import pi, sin, cos, radians
from pathlib import Path
import sys
import subprocess

import bpy
from mathutils import Vector

CONTEXT={
    'Parete':'cf9fd3777c64db804dac7560faa4f426e8371bb23982de4351ffa540b5e6e110',
    'Arco':'b7769998cf7898d6a1c40f80ed78cf5e7d43bdf5a8103a5a148ffdab105d8494',
    'Pilastro':'6a1b816f7e1f9eb0c4bda1857cfbb2a098fec590c55e47fe23f70bfe495d84b7',
    'Lastricato':'5c783930aa0207dfb66ebc68ac345e005a21aba2791f9d0befbef2df05150015'}
WALL=(-2.68,-3.1,0)
angle=radians(35)
front=Vector((-cos(angle),sin(angle),0))
eye=Vector((-1.7,-3,1.56))-3.5*front+.45*Vector((sin(angle),cos(angle),0))
VIEWS={
    'shoulder':(eye,eye+front,18),
    'approach':((0,-7.45,1.56),(0,0,1.56),18),
    'detail':((-.44,-3.59,1.54),(-2.50,-3.08,1.411),20)}
FRAME=40


def read(src):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=25
    sc.frame_start,sc.frame_end=0,80
    bpy.ops.import_scene.gltf(filepath=str(src.resolve()))
    root,=[o for o in sc.objects if not o.parent]
    objects=sorted(root.children,key=lambda o:o.name)
    assert len(objects)==26
    sc.frame_set(0)
    return sc,root,objects


def aim(obj,at):
    obj.rotation_euler=(Vector(at)-obj.location).to_track_quat('-Z','Y').to_euler()


def setup(src,folder):
    sc,root,points=read(src)
    root.rotation_mode='XYZ'
    root.rotation_euler.z=pi/2
    root.location=WALL
    for ob in points:
        ob.visible_shadow=False
        ob.visible_diffuse=False
        ob.visible_glossy=False
        ob.active_material.cycles.emission_sampling='NONE'
    loaded={}
    def put(name,xyz,angle=0):
        if name not in loaded:
            path=folder/(name+'.glb')
            assert sha256(path.read_bytes()).hexdigest()==CONTEXT[name]
            bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
            ob,=bpy.context.selected_objects
            loaded[name]=ob
        else:
            ob=loaded[name].copy()
            sc.collection.objects.link(ob)
        ob.rotation_mode='XYZ'
        ob.rotation_euler.z=angle
        ob.location=xyz
        return ob
    put('Arco',(0,0,0))
    target=put('Parete',WALL,pi/2)
    put('Parete',(-2.68,-7.1,0),pi/2)
    put('Parete',(3.25,-3.1,0),pi/2)
    for s in (-1,1):
        put('Pilastro',(s*2.35,-.67,0))
        put('Parete',(s*3.888,0,0))
        put('Parete',(s*1.25,2.4,0),pi/2)
    put('Parete',(0,4.25,0))
    for x in (-2,0,2):
        for y in (-7,-5,-3,-1,1,3):
            put('Lastricato',(x,y,-.18))
    def flag(center,span):
        bpy.ops.mesh.primitive_cube_add(size=1,location=center)
        block=bpy.context.object
        block.dimensions=span
        block.data.materials.append(bpy.data.materials['M_A01_Ardesia'])
    for s in (-1,1):
        flag((s*3.34,-3,1.5),(.48,6,3))
        flag((s*2.25,-6.12,1.5),(2.5,.24,3))
        flag((s*1.12,-7.12,1.5),(.24,2.24,3))
    flag((0,-1.5,3.05),(8,14,.1))
    flag((0,-7.06,3.4),(5,.24,.8))
    for pos,at,w,color,size in [
            ((-.5,-5.56,2.8),(.2,-6.8,1.4),85,(1,.46,.24),1.25),
            ((-1.85,-4.55,2.54),(-2.8,-1.6,1.2),56,(1,.56,.32),1.3),
            ((.85,-4.2,2.6),(0,0,1.5),140,(.51,.76,1),2.3),
            ((1.98,-1.55,1.74),(.5,0,1.55),42,(.47,.73,1),1),
            ((-.62,2.83,2.69),(.2,3.76,1.19),168,(1,.61,.29),1.1)]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        ob=bpy.context.object
        ob.data.color,ob.data.energy,ob.data.size=color,w,size
        ob.data.shape='DISK'
        aim(ob,at)
    sc.world=bpy.data.worlds.new('Study')
    sc.world.color=(.024,.038,.069)
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.use_denoising=False
    sc.cycles.seed=234
    sc.cycles.use_animated_seed=False
    sc.cycles.max_bounces=0
    sc.cycles.transparent_max_bounces=12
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
    return sc,points,target


def pose(sc,view,width,samples):
    eye,at,focal=VIEWS[view]
    sc.camera.location=eye
    aim(sc.camera,at)
    sc.camera.data.lens=focal
    sc.render.resolution_x,sc.render.resolution_y=width,width*9//16
    sc.cycles.samples=samples


def shoot(sc,out,key):
    sc.frame_set(key)
    sc.render.filepath=str(out.resolve())
    bpy.ops.render.render(write_still=True)


def render(src,folder,out,label,mode):
    out.mkdir(exist_ok=True,parents=True)
    assert label in ('before','after')
    sc,points,target=setup(src,folder)
    if mode in ('test','still'):
        for view in VIEWS:
            pose(sc,view,864 if mode=='test' else 1280,6 if mode=='test' else 32)
            shoot(sc,out/f'{view}_{label}.png',FRAME)
    else:
        film(sc,points,target,out,label,mode)


def film(sc,points,target,out,label,view):
    # All hero pixels are re-rendered each frame. Keep wall occlusion in Cycles.
    assert view in ('shoulder','detail')
    pose(sc,view,640,32)
    for ob in points:
        ob.hide_render=True
    path=out/f'{view}_{label}.exr'
    sc.render.image_settings.file_format='OPEN_EXR'
    shoot(sc,path,0)
    for ob in sc.objects:
        if ob.type=='MESH':
            ob.hide_render = ob not in points and ob!=target
    target.is_holdout=True
    sc.render.film_transparent=True
    sc.use_nodes=True
    sc.render.use_compositing=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    nt=sc.node_tree
    nt.nodes.clear()
    layer=nt.nodes.new('CompositorNodeRLayers')
    image=nt.nodes.new('CompositorNodeImage')
    image.image=bpy.data.images.load(str(path))
    combine=nt.nodes.new('CompositorNodeAlphaOver')
    composite=nt.nodes.new('CompositorNodeComposite')
    nt.links.new(image.outputs[0],combine.inputs[1])
    nt.links.new(layer.outputs[0],combine.inputs[2])
    nt.links.new(combine.outputs[0],composite.inputs[0])

    sc.cycles.samples=12
    for i in range(80):
        shoot(sc,out/f'{view}_{label}_{i:03d}.png',i)


def encode(frames,path):
    inputs=[]
    for view in ('shoulder','detail'):
        for label in ('before','after'):
            assert all((frames/f'{view}_{label}_{i:03d}.png').exists() for i in range(80))
            inputs+=['-framerate','25','-i',str(frames/f'{view}_{label}_%03d.png')]
    font='fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    def caption(text,x,color):
        return f"drawtext={font}:text='{text}':fontsize=20:x={x}:y=13:fontcolor={color}"
    grid='[0:v][1:v]hstack[a];[2:v][3:v]hstack[b];[a][b]vstack,pad=1280:770:0:50:color=0x0c181e,'
    grid+=caption('A   /   MOTO ORIGINALE IN PIANO',21,'0xffd195')+','
    grid+=caption('B   /   PARTICELLE SUI GIUNTI',661,'0x83ede8')
    subprocess.run(['ffmpeg','-v','error','-n',*inputs,'-filter_complex',grid,'-frames:v',
                    '80','-c:v','libx264','-pix_fmt','yuv420p','-crf','14',
                    '-movflags','+faststart',str(path)],check=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if args[0]=='encode':
        encode(Path(args[1]),Path(args[2]))
    else:
        render(*map(Path,args[:3]),*args[3:])
