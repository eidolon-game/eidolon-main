"""SELVA DI BRACE: alberi di fuoco (corteccia carbonizzata con crepe di lava, chiome di fiamme), felci e erba di brace, baccelli di lava."""
import sys; sys.path.insert(0,'./bl')
from common import *
from mathutils import noise
OUTM=OUT+"/Meshes"; TAU=2*math.pi
def branches(b, p, d, L, r, depth, rng, tips):
    q=p+d*L; n=max(3,int(L/(r*0.6)))
    for k in range(n+1):
        t=k/n; bend=V((noise.noise(p*3+V((t,0,0)))*0.15*L,noise.noise(p*3+V((0,t,0)))*0.15*L,0))
        b.ball(p.lerp(q,t)+bend*math.sin(t*math.pi),r*(1-0.35*t)*1.25,stiff=2.0)
    if depth==0 or r<0.03: tips.append(q); return
    for i in range(rng.randint(2,3)):
        a=rng.uniform(0,TAU); up=rng.uniform(0.25,0.75)
        nd=(d*0.55+V((math.cos(a),math.sin(a),0))*(1-up)+V((0,0,up))).normalized()
        branches(b,q,nd,L*rng.uniform(0.55,0.78),r*0.62,depth-1,rng,tips)
def flame(p, h, w, seed):
    """lingua di fuoco: profilo a goccia rovesciata, attorcigliata, punta in alto"""
    me=bpy.data.meshes.new("fl"); bm=bmesh.new(); rings=[]; NR=12; NS=8
    for i in range(NR+1):
        t=i/NR; r=w*math.sin(math.pi*min(1,t*0.8+0.2))*(1-t)**0.7+0.002
        cx=math.sin(t*3.2+seed)*w*0.7*t; cy=math.cos(t*2.7+seed)*w*0.7*t
        rings.append([bm.verts.new((p.x+cx+math.cos(k/NS*TAU)*r,p.y+cy+math.sin(k/NS*TAU)*r,p.z+t*h)) for k in range(NS)])
    for i in range(NR):
        for k in range(NS): bm.faces.new([rings[i][k],rings[i][(k+1)%NS],rings[i+1][(k+1)%NS],rings[i+1][k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("fl",me); bpy.context.collection.objects.link(o); return o
def fire_tree(name, seed, H=7.0, R=0.45):
    clear(); rng=random.Random(seed)
    b=Body("tronco",res=0.04,thr=0.5); tips=[]
    # radici
    for k in range(6):
        a=k/6*TAU+rng.uniform(-0.3,0.3); p=V((0,0,0.4)); q=V((math.cos(a)*R*3.5,math.sin(a)*R*3.5,-0.1))
        for i in range(10): t=i/9; b.ball(p.lerp(q,t)+V((0,0,0.3*math.sin(t*math.pi))),R*(0.9-0.6*t),stiff=2.0)
    branches(b,V((0,0,0)),V((rng.uniform(-0.15,0.15),rng.uniform(-0.15,0.15),1)).normalized(),H*0.45,R,4,rng,tips)
    o=b.bake(voxel=0.035,ratio=1.0)
    d=o.modifiers.new("d",'DISPLACE'); tx=bpy.data.textures.new("bark",'CLOUDS'); tx.noise_scale=0.12; tx.noise_depth=4; d.texture=tx; d.strength=0.06; applyall(o)
    dd=o.modifiers.new("x",'DECIMATE'); dd.ratio=0.3; applyall(o)
    bark=mat("M_Brace_Corteccia",(0.03,0.025,0.022),0.9); lava=mat("M_Brace_Crepe",(1.0,0.25,0.02),0.4,0,(1.0,0.32,0.03))
    o.data.materials.append(bark); o.data.materials.append(lava)
    for p in o.data.polygons:   # crepe di lava: bande di rumore lungo il tronco
        c=p.center; n=abs(noise.noise(V((c.x*2.5,c.y*2.5,c.z*0.6))+V((seed,0,0))))
        p.material_index=1 if n<0.06 else 0
    bpy.ops.object.shade_smooth()
    parts=[o]
    fl=mat("M_Brace_Fiamma",(1.0,0.45,0.05),0.5,0,(1.0,0.45,0.06)); fl2=mat("M_Brace_Fiamma_Calda",(1.0,0.8,0.3),0.5,0,(1.0,0.75,0.25))
    for t in tips:   # chioma di fiamme sulle punte dei rami
        for k in range(rng.randint(3,6)):
            p=t+V((rng.uniform(-0.5,0.5),rng.uniform(-0.5,0.5),rng.uniform(-0.3,0.4)))
            f=flame(p,rng.uniform(0.5,1.3),rng.uniform(0.12,0.3),rng.random()*6); setmat(f,fl if rng.random()<0.7 else fl2); parts.append(f)
    pod=mat("M_Brace_Baccello",(0.9,0.15,0.02),0.3,0,(1,0.3,0.02))
    for t in rng.sample(tips,min(5,len(tips))):   # baccelli di lava appesi
        s=prim("uv_sphere",radius=0.12,location=t+V((0,0,-0.45)),segments=12,ring_count=8); s.scale=(0.8,0.8,1.3); applyall(s); setmat(s,pod); parts.append(s)
        st=prim("cylinder",radius=0.01,depth=0.4,location=t+V((0,0,-0.2)),vertices=6); setmat(st,bark); parts.append(st)
    o=join(parts); o.name="SM_"+name; export_static(o,f"{OUTM}/SM_{name}.fbx"); print(name,len(o.data.polygons))
def fern(name, seed):
    clear(); rng=random.Random(seed); parts=[]
    g=mat("M_Brace_Felce",(0.45,0.07,0.02),0.6,0,(0.8,0.15,0.02))
    for k in range(9):
        a=k/9*TAU+rng.uniform(-0.2,0.2); L=rng.uniform(0.6,1.0)
        cv=bpy.data.curves.new("f",'CURVE'); cv.dimensions='3D'; sp=cv.splines.new('BEZIER'); sp.bezier_points.add(2)
        pts=[V((0,0,0)),V((math.cos(a)*L*0.5,math.sin(a)*L*0.5,L*0.55)),V((math.cos(a)*L,math.sin(a)*L,L*0.25))]
        for i,pp in enumerate(pts): bp=sp.bezier_points[i]; bp.co=pp; bp.handle_left_type=bp.handle_right_type='AUTO'
        cv.bevel_depth=0.008; ob=bpy.data.objects.new("f",cv); bpy.context.collection.objects.link(ob); active(ob); bpy.ops.object.convert(target='MESH'); parts.append(ob)
        for j in range(12):   # foglioline
            t=0.15+j*0.07; p=pts[0].lerp(pts[1],t*1.4) if t<0.5 else pts[1].lerp(pts[2],(t-0.5)*2)
            for sx in(-1,1):
                lf=prim("plane",size=0.12*(1-t*0.7),location=p); lf.scale=(0.35,1,1); lf.rotation_euler=(0.5,0,a+sx*1.2); applyall(lf); parts.append(lf)
    o=join(parts); setmat(o,g); o.name="SM_"+name; export_static(o,f"{OUTM}/SM_{name}.fbx"); print(name)
def ember_grass(name, seed):
    clear(); rng=random.Random(seed); parts=[]
    g=mat("M_Brace_Erba",(0.6,0.1,0.02),0.6,0,(1.0,0.25,0.03))
    for k in range(70):
        p=V((rng.uniform(-0.6,0.6),rng.uniform(-0.6,0.6),0)); h=rng.uniform(0.15,0.45)
        b=prim("cone",radius1=0.012,depth=h,vertices=4,location=p+V((0,0,h/2))); b.rotation_euler=(rng.uniform(-0.4,0.4),rng.uniform(-0.4,0.4),rng.random()*6); applyall(b); parts.append(b)
    o=join(parts); setmat(o,g); o.name="SM_"+name; export_static(o,f"{OUTM}/SM_{name}.fbx"); print(name)
if __name__=="__main__":
    for i in range(3): fire_tree(f"Albero_Fuoco_{i+1}", 11+i, H=6.0+i*1.5, R=0.38+0.08*i)
    fern("Felce_Brace",5); ember_grass("Erba_Brace",6)
