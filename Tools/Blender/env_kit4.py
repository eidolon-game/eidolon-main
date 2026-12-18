"""KIT 4: trappole e arredo da dungeon (gabbie appese, catene a muro, ossari, candele, altare di sangue)."""
import sys; sys.path.insert(0,'./bl')
from env_kit2 import *
from env_kit2 import _emissive_cracks

def traps():
    clear(); ir=mat("M_Trappola_Ferro",(0.22,0.2,0.18),0.45,0.9); rust=mat("M_Trappola_Ruggine",(0.35,0.16,0.08),0.7,0.4); bl=mat("M_Trappola_Sangue",(0.35,0.02,0.02),0.3)
    plate=props._box(V((0,0,0.03)),(2.3,2.3,0.06),bev=0.05); setmat(plate,ir); ps=[plate]
    for i in range(7):
        for j in range(7):
            x=-1.0+i*0.333; y=-1.0+j*0.333; h=prim("cylinder",radius=0.07,depth=0.02,vertices=10,location=(x,y,0.065)); setmat(h,mat("M_Trappola_Buco",(0.02,0.02,0.02),0.9)); ps.append(h)
    save("Trappola_Piastra",ps)
    clr(); ps=[]
    for i in range(7):
        for j in range(7):
            x=-1.0+i*0.333; y=-1.0+j*0.333; c=props._cone(V((x,y,0)),V((x,y,0.75)),0.055,0,6); setmat(c,rust if (i+j)%3 else bl); ps.append(c)
    save("Trappola_Punte",ps)   # le punte: il codice le alza e le abbassa
    clr(); ps=[props._cyl(V((0,0,0)),V((0,0,-2.6)),0.03,8)]; setmat(ps[0],ir)
    vs=[(0,0,-2.6)]+[(0.9*math.cos(a),0,-2.6+0.9*math.sin(a)) for a in [math.pi+math.pi*k/24 for k in range(25)]]
    me=bpy.data.meshes.new("lama"); me.from_pydata(vs,[],[tuple(range(len(vs)))]); bl_=bpy.data.objects.new("lama",me); bpy.context.collection.objects.link(bl_)
    so=bl_.modifiers.new("s",'SOLIDIFY'); so.thickness=0.04; so.offset=0; applyall(bl_); setmat(bl_,ir); ps.append(bl_)
    edge=[props._cyl(V((0.9*math.cos(a0),0,-2.6+0.9*math.sin(a0))),V((0.9*math.cos(a1),0,-2.6+0.9*math.sin(a1))),0.012,4) for a0,a1 in [(math.pi+math.pi*k/24,math.pi+math.pi*(k+1)/24) for k in range(24)]]
    for e in edge: setmat(e,rust); ps.append(e)
    save("Lama_Pendolo",ps)   # pivot in alto (va appesa al soffitto)

def decor():
    clr(); ir=mat("M_Dec_Ferro",(0.2,0.19,0.18),0.5,0.85); bone=mat("M_Dec_Osso",(0.82,0.78,0.66),0.6); wax=mat("M_Dec_Cera",(0.9,0.86,0.75),0.6); fl=mat("M_Dec_Fiamma",(1,0.7,0.3),0.4,0,(1,0.6,0.2))
    blood=mat("M_Dec_Sangue",(0.3,0.01,0.02),0.2,0,(0.15,0.0,0.0)); stone=mat("M_Dec_Pietra",(0.33,0.31,0.29),0.85)
    # gabbia appesa con scheletro rannicchiato (pivot in alto)
    ps=[]
    for k in range(10): a=k/10*TAU; b=props._cyl(V((math.cos(a)*0.45,math.sin(a)*0.45,-0.6)),V((math.cos(a)*0.45,math.sin(a)*0.45,-2.0)),0.015,6); setmat(b,ir); ps.append(b)
    for z in(-0.6,-1.3,-2.0): r=prim("torus",major_radius=0.45,minor_radius=0.02,location=(0,0,z)); setmat(r,ir); ps.append(r)
    top=props._cone(V((0,0,-0.6)),V((0,0,-0.2)),0.47,0.05,10); setmat(top,ir); ps.append(top)
    fl_=prim("cylinder",radius=0.46,depth=0.03,vertices=10,location=(0,0,-2.0)); setmat(fl_,ir); ps.append(fl_)
    ps.append(props.chains([V((0,0,-0.2)),V((0,0,0.0))],0.02,ir))
    b=Body("sk",res=0.012,thr=0.5)
    for k in range(8): b.ball(V((0.05*math.sin(k),0.15-0.04*k,-1.75+0.05*k)),0.05)   # spina curva
    b.ball(V((0,-0.12,-1.45)),0.09); [b.ball(V((sx*0.12,0.05,-1.85)),0.05) for sx in(1,-1)]
    o=b.bake(voxel=0.012,ratio=0.5); setmat(o,bone); ps.append(o)
    save("Gabbia_Appesa",ps)
    # catene a muro con manette (faccia verso -Y)
    clr(); ps=[]
    for sx in(-0.5,0.5):
        anc=props._box(V((sx,0.0,2.4)),(0.12,0.06,0.12)); setmat(anc,ir); ps.append(anc)
        ps.append(props.chains([V((sx,-0.05,2.35)),V((sx*0.8,-0.25,1.4)),V((sx*0.6,-0.2,1.0))],0.035,ir))
        m=prim("torus",major_radius=0.06,minor_radius=0.018,location=(sx*0.6,-0.2,0.94)); setmat(m,ir); ps.append(m)
    save("Catene_Muro",ps)
    # ossario: mucchio di ossa e teschi
    clr(); ps=[]; rng=random.Random(4)
    for k in range(40):
        p=V((rng.uniform(-0.7,0.7),rng.uniform(-0.7,0.7),0)); p.z=0.5*(1-min(1,p.length/0.9))*rng.uniform(0.5,1.0)+0.04
        d=V((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-0.3,0.3))).normalized()
        ln=rng.uniform(0.25,0.45); o=props._cyl(p-d*ln/2,p+d*ln/2,0.02,6); setmat(o,bone); ps.append(o)
        for e in(-1,1): k_=prim("uv_sphere",radius=0.035,location=p+d*e*ln/2,segments=8,ring_count=5); setmat(k_,bone); ps.append(k_)
    for k in range(6):
        p=V((rng.uniform(-0.5,0.5),rng.uniform(-0.5,0.5),0.0)); p.z=0.45*(1-min(1,p.length/0.9))+0.08
        sk=Body("t",res=0.01,thr=0.5); sk.ball(p,0.09,(0.9,1.05,1.0)); sk.ball(p+V((0,-0.06,-0.06)),0.05)
        for sx in(1,-1): sk.ball(p+V((sx*0.035,-0.08,0.0)),0.025,neg=True)
        s=sk.bake(voxel=0.01,ratio=0.5); setmat(s,bone); ps.append(s)
    save("Ossario",ps)
    # candelabro di candele colate
    clr(); ps=[]; rng=random.Random(7)
    base=rock2(0.9,0.6,0.25,V((0,0,0.12)),0.02,3,2,stone); ps.append(base)
    for k in range(14):
        p=V((rng.uniform(-0.38,0.38),rng.uniform(-0.25,0.25),0.25)); h=rng.uniform(0.1,0.45); c=props._cyl(p,p+V((0,0,h)),rng.uniform(0.025,0.045),10); setmat(c,wax); ps.append(c)
        f=prim("uv_sphere",radius=0.018,location=p+V((0,0,h+0.03)),segments=8,ring_count=6); f.scale=(1,1,2); setmat(f,fl); ps.append(f)
    save("Candele",ps)
    # altare di sangue
    clr(); ps=[rock2(1.6,0.9,0.95,V((0,0,0.47)),0.04,2.5,9,stone)]
    top=props._box(V((0,0,0.98)),(1.75,1.0,0.1),bev=0.1); setmat(top,stone); ps.append(top)
    pool=prim("cylinder",radius=0.35,depth=0.02,vertices=24,location=(0,0,1.04)); pool.scale=(1.4,0.9,1); setmat(pool,blood); ps.append(pool)
    for sx in(-0.7,0.7):
        for k in range(3): c=props._cyl(V((sx,0.3-0.3*k,1.03)),V((sx,0.3-0.3*k,1.03+0.1+0.08*k)),0.03,8); setmat(c,wax); ps.append(c)
    save("Altare_Sangue",ps)
if __name__=="__main__": clear(); traps(); decor()
