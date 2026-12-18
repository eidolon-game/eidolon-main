import sys; sys.path.insert(0,'./bl')
import bpy, glob, mathutils
from render import *
from PIL import Image, ImageDraw
fs=sorted(glob.glob("/mnt/user-data/outputs/LaGola_UE/Content_Raw/Env/*.fbx")); fs=[f for f in fs if any(k in f for k in ("Barca_Affondata","Canneto","Pontile_Marcio","Cristalli_Ghiaccio","Esploratore_Congelato","Stalattiti_Ghiaccio","Ancora_Gigante","Costole_Balena","Conchiglia_Gigante"))]
tiles=[]
for f in fs:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f)
    ms=[o for o in bpy.data.objects if o.type=='MESH']; pts=[o.matrix_world@mathutils.Vector(c) for o in ms for c in o.bound_box]
    mn=mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); mx=mathutils.Vector([max(p[i] for p in pts) for i in range(3)]); c=(mn+mx)/2; e=(mx-mn).length
    p="/tmp/e_"+f.split("/")[-1][:-4]+".png"; shot(p,(c.x+e*0.5,c.y-e*0.8,c.z+e*0.35),tuple(c),ortho=e*0.8,res=(320,320)); tiles.append((p,f.split("/")[-1][3:-4]))
cols=3; W=Image.new("RGB",(320*cols,340*((len(tiles)+cols-1)//cols)),(25,25,25)); d=ImageDraw.Draw(W)
for i,(p,n) in enumerate(tiles): W.paste(Image.open(p).convert("RGB"),((i%cols)*320,(i//cols)*340)); d.text(((i%cols)*320+6,(i//cols)*340+322),n,fill=(230,230,230))
W.save("/mnt/user-data/outputs/ambienti_kit5.jpg",quality=85)
