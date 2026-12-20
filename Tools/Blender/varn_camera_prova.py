"""Camera del cuore, verifica in officina con i cinque GLB di produzione.

blender --background --factory-startup --threads 1 --python-exit-code 1
        --python varn_camera_prova.py -- CARTELLA_ARTE CARTELLA_RESE [nome ...]
"""
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import varn_prova as scene
from varn_camera import ANGLES, PULSE, polar
sys.path.pop(0)


def place(obj, pos, a=0., size=1.):
    obj.location = scene.S @ Vector(pos)
    obj.rotation_euler = (0.,0.,-a)
    obj.scale = (size,1.,1.)
    return obj


def copy_item(src):
    out = src.copy()
    bpy.context.collection.objects.link(out)
    return out


def main(args):
    root,output = map(Path,args[:2])
    names = set(args[2:])
    output.mkdir(exist_ok=True,parents=True)
    view = scene.stage()
    view.world.color = (.01,.014,.026)
    view.view_settings.exposure = .14
    scene.NAMES = ("Catino","Arteria","Afflusso","Cuore","Tizzone")
    shell,first,path,core,ember = scene.pieces(root)
    if len(shell.data.polygons)!=34050:
        raise RuntimeError("Verificare il modello della camera")
    place(core,PULSE)
    place(ember,PULSE)
    legs = []
    for i,angle in enumerate(ANGLES):
        edge = first if not i else copy_item(first)
        route = path if not i else copy_item(path)
        v = polar(angle,13.,1.2)
        place(edge,v,angle)
        place(route,(v[0],v[1],0.),math.atan2(9.-v[1],-v[0]),math.hypot(v[0],9.-v[1])/10.)
        legs.append((edge,route))
    # Luce di lavoro. La sola luce in gioco la gestisce FinaleDentro.
    bpy.ops.object.light_add(type="POINT", location=(0.,0.,7.))
    fire = bpy.context.object
    fire.data.energy = 5100.
    fire.data.color = (1.,.51,.35)
    fire.data.shadow_soft_size = 3.45
    bpy.ops.object.camera_add()
    cam = view.camera = bpy.context.object
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.clip_start, cam.data.clip_end = .06, 170.
    for name,p,q,fov,n,ending in (
        ("Sala",(-1.15,-11.21,3.73),(-1.15,9.,.52),90.,3,None),
        ("Canale",(-6.48,.06,2.4),(-11.25,6.52,1.9),73.,3,None),
        ("Cuore",(.67,2.,2.15),(.0,9.,2.45),62.,0,None),
        ("Brucia",(.67,2.,2.15),(.0,9.,2.45),62.,0,"cenere"),
        ("Bevi",(.67,2.,2.15),(.0,9.,2.45),62.,0,"vuoto")):
        if names and name not in names:
            continue
        dest = output/(name+".png")
        if dest.exists():
            raise FileExistsError(dest)
        for k,(a,b) in enumerate(legs):
            a.hide_render = b.hide_render = k>=n
        core.hide_render = ending is not None
        ember.hide_render = ending!="cenere"
        cam.location = scene.S @ Vector(p)
        scene.aim(cam,scene.S @ Vector(q))
        cam.data.angle = math.radians(fov)
        view.render.filepath = str(dest)
        bpy.ops.render.render(write_still=True)
        print(f"VARN camera {name}",flush=True)


if __name__=="__main__":
    main(sys.argv[sys.argv.index("--")+1:])
