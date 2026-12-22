"""Studio views of an empty garment. No character, fitting dummy or runtime scene."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector

VIEWS={
    'front':((.255,-.887,.803),(0,0,.605),60),
    'medium':((-.78,-1.88,.94),(0,0,.615),50),
    'close':((-.168,-.438,.692),(0,-.060,.594),65),
    'back':((-.713,.672,.753),(0,0,.607),64),
}


def read(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    obj,=[o for o in bpy.context.scene.objects if o.type=='MESH']
    return obj


def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()


def light(loc,power,color,size):
    bpy.ops.object.light_add(type='AREA',location=loc)
    o=bpy.context.object
    o.data.shape='DISK'
    o.data.color=color
    o.data.energy=power
    o.data.size=size
    aim(o,(0,0,.61))


def render(path,out,label,mode):
    read(path)
    out.mkdir(exist_ok=True,parents=True)
    sc=bpy.context.scene
    light((-.82,-.88,1.52),39,(1,.86,.71),.64)
    light((.72,-.49,.81),10,(.74,.87,1),.86)
    light((.38,.65,1.10),26,(1,.92,.84),.49)
    sc.world=bpy.data.worlds.new('Neutral fill')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.131,.119,.107,1)
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.seed=162
    sc.cycles.samples=3 if mode=='test' else 32
    sc.cycles.max_bounces=2
    sc.cycles.use_adaptive_sampling=False
    sc.cycles.use_denoising=False
    sc.render.use_compositing=False
    sc.render.use_persistent_data=True
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.resolution_percentage=100
    sc.render.resolution_x,sc.render.resolution_y=(720,520) if mode=='test' else (1440,1040)
    bpy.ops.object.camera_add()
    sc.camera=bpy.context.object
    sc.camera.data.sensor_width=36
    sc.camera.data.sensor_fit='HORIZONTAL'
    for name,(eye,target,lens) in VIEWS.items():
        if mode not in ('test','all',name):
            continue
        sc.camera.location=eye
        aim(sc.camera,target)
        sc.camera.data.lens=lens
        sc.render.filepath=str((out/f'{name}_{label}.png').resolve())
        bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    src,out,label,mode=sys.argv[sys.argv.index('--')+1:]
    render(Path(src),Path(out),label,mode)
