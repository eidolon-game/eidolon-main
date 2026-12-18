"""KIT AMBIENTE 3: arredo dei biomi profondi (Pietra Viva, Sole Nero, Rovescio del Tempo, Ventre, Bosco Rovesciato)."""
import sys; sys.path.insert(0,'./bl')
from env_kit2 import *
from env_kit2 import _emissive_cracks
import bocca

def statues():
    for k in range(3):
        clear(); st=mat("M_Statua_Pietra",(0.42,0.41,0.38),0.85); mos=mat("M_Statua_Muschio",(0.2,0.3,0.12),0.95)
        o=bocca.screaming_body(70+k)
        # pietrificati: un poco di erosione, un piedistallo e muschio
        r=o.modifiers.new("r",'REMESH'); r.mode='VOXEL'; r.voxel_size=0.012; applyall(o)
        o.data.update()
        for v in o.data.vertices: v.co+=v.normal*0.008*noise.fractal(v.co*12+V((k,0,0)),1,2,3)
        d=o.modifiers.new("d",'DECIMATE'); d.ratio=0.25; applyall(o); setmat(o,st); o.location.z+=0.35; applyall(o)
        _emissive_cracks(o,mos,6.0,0.06,k)
        ped=rock2(0.9,0.9,0.35,V((0,0,0.175)),0.02,3,k,st)
        save(f"Pietra_Statua_{k+1}",[o,ped])
def sole():
    clear(); blk=mat("M_Sole_Ossidiana",(0.02,0.02,0.025),0.15,0.3); gd=mat("M_Sole_Oro",(0.9,0.68,0.25),0.25,1.0); glow=mat("M_Sole_Corona",(1,0.7,0.3),0.4,0,(1,0.55,0.15))
    ob=props._box(V((0,0,2.0)),(0.7,0.7,4.0),bev=0.05); setmat(ob,blk); tip=props._cone(V((0,0,4.0)),V((0,0,4.6)),0.5,0,4); tip.rotation_euler=(0,0,math.pi/4); applyall(tip); setmat(tip,blk)
    disk=prim("cylinder",radius=0.55,depth=0.06,vertices=48,location=(0,-0.38,3.0),rotation=(math.pi/2,0,0)); setmat(disk,blk)
    ring=prim("torus",major_radius=0.58,minor_radius=0.05,location=(0,-0.38,3.0),rotation=(math.pi/2,0,0)); setmat(ring,glow)
    rays=[]
    for k in range(16): a=k/16*TAU; rays.append(props._cone(V((math.cos(a)*0.62,-0.38,3.0+math.sin(a)*0.62)),V((math.cos(a)*(0.95 if k%2 else 0.8),-0.38,3.0+math.sin(a)*(0.95 if k%2 else 0.8))),0.05,0,4)); setmat(rays[-1],gd)
    base=rock2(1.3,1.3,0.3,V((0,0,0.15)),0.02,3,2,blk)
    save("Sole_Obelisco",[ob,tip,disk,ring,base]+rays)
    clr(); fr=props._box(V((0,0,1.4)),(1.1,0.12,2.8),bev=0.05); setmat(fr,gd)
    gl=props._box(V((0,-0.07,1.4)),(0.95,0.02,2.6),bev=0); setmat(gl,mat("M_Sole_Specchio",(0.6,0.6,0.65),0.02,1.0))
    for k in range(4):   # crepe del vetro
        a=props._cyl(V((random.uniform(-0.4,0.4),-0.085,random.uniform(0.3,2.5))),V((random.uniform(-0.4,0.4),-0.085,random.uniform(0.3,2.5))),0.006,4); setmat(a,blk); fr=join([fr,a])
    save("Sole_Specchio",[fr,gl])
def tempo():
    clear(); br=mat("M_Tempo_Ottone",(0.62,0.45,0.18),0.3,1.0); dk=mat("M_Tempo_Ferro",(0.15,0.14,0.13),0.4,0.9)
    def gear(r,teeth,th,loc,rot=(0,0,0),m=br):
        g=prim("cylinder",radius=r,depth=th,vertices=teeth*2,location=(0,0,0))
        ps=[g]
        for k in range(teeth): a=k/teeth*TAU; t=props._box(V((math.cos(a)*(r+0.06*r),math.sin(a)*(r+0.06*r),0)),(0.18*r,0.12*r,th),rot=(0,0,a),bev=0.1); ps.append(t)
        hole=prim("cylinder",radius=r*0.25,depth=th*1.2,vertices=16); o=join(ps); b=o.modifiers.new("b",'BOOLEAN'); b.object=hole; b.operation='DIFFERENCE'; applyall(o); bpy.data.objects.remove(hole)
        for k in range(5):
            a=k/5*TAU; h2=prim("cylinder",radius=r*0.18,depth=th*1.2,vertices=12,location=(math.cos(a)*r*0.6,math.sin(a)*r*0.6,0)); b=o.modifiers.new("b",'BOOLEAN'); b.object=h2; b.operation='DIFFERENCE'; applyall(o); bpy.data.objects.remove(h2)
        o.rotation_euler=rot; o.location=loc; applyall(o); setmat(o,m); return o
    save("Tempo_Ingranaggio",[gear(1.2,24,0.18,V((0,0,1.3)),(math.pi/2,0,0)),gear(0.6,14,0.14,V((1.45,0.1,0.75)),(math.pi/2,0,0.2),dk),gear(0.35,10,0.12,V((-1.05,0.05,2.25)),(math.pi/2,0,0.5))])
    clr(); wd=mat("M_Tempo_Legno",(0.18,0.1,0.06),0.6); face=mat("M_Tempo_Quadrante",(0.85,0.8,0.65),0.5)
    body=props._box(V((0,0,1.1)),(0.6,0.4,2.2),bev=0.04); setmat(body,wd); head=props._box(V((0,0,2.45)),(0.75,0.45,0.6),bev=0.06); setmat(head,wd)
    dial=prim("cylinder",radius=0.24,depth=0.02,vertices=32,location=(0,-0.23,2.45),rotation=(math.pi/2,0,0)); setmat(dial,face)
    h1=props._box(V((0.05,-0.245,2.5)),(0.02,0.005,0.16),rot=(0,0.8,0),bev=0); h2=props._box(V((-0.08,-0.245,2.42)),(0.015,0.005,0.2),rot=(0,-2.1,0),bev=0)
    for o in(h1,h2): setmat(o,dk)
    pend=props._cyl(V((0,-0.1,2.1)),V((0.15,-0.1,1.0)),0.01,6); setmat(pend,br); bob=prim("cylinder",radius=0.1,depth=0.02,vertices=20,location=(0.15,-0.1,0.95),rotation=(math.pi/2,0,0)); setmat(bob,br)
    o=join([body,head]); o.rotation_euler=(0,0.12,0); applyall(o)   # pendolo storto, orologio inclinato
    save("Tempo_Orologio_Rotto",[o,dial,h1,h2,pend,bob])
def ventre():
    clear(); fl=mat("M_Ventre_Sacca",(0.55,0.25,0.22),0.25,0,(0.15,0.02,0.02)); vn=mat("M_Ventre_Vena",(0.3,0.02,0.06),0.3,0,(0.4,0.0,0.05))
    b=Body("sacche",res=0.03,thr=0.5); rng=random.Random(3)
    for k in range(9):
        p=V((rng.uniform(-0.8,0.8),rng.uniform(-0.8,0.8),rng.uniform(0.2,0.8))); b.ball(p,rng.uniform(0.25,0.45),(1,1,1.3))
    o=b.bake(voxel=0.03,ratio=0.5); setmat(o,fl); _emissive_cracks(o,vn,3.0,0.05,1)
    save("Ventre_Sacche",[o])
def bosco():
    clear(); rt=mat("M_Bosco_Radice",(0.18,0.13,0.08),0.85); glow=mat("M_Bosco_Spore",(0.5,0.9,0.6),0.4,0,(0.3,0.8,0.5))
    b=Body("radici",res=0.015,thr=0.5); rng=random.Random(5); tips=[]
    for k in range(10):   # radici che pendono dal soffitto (pivot in alto a z=0, scendono)
        p=V((rng.uniform(-0.6,0.6),rng.uniform(-0.6,0.6),0.0)); L=rng.uniform(1.4,3.0)
        for i in range(60):
            t=i/59; q=p+V((0.25*math.sin(t*5+k),0.25*math.cos(t*4+k),-L*t)); b.ball(q,0.09*(1-0.6*t)+0.03)
        tips.append(p+V((0.25*math.sin(5+k),0.25*math.cos(4+k),-L)))
    o=b.bake(voxel=0.02,ratio=0.4); setmat(o,rt); ps=[o]
    for t in tips: s=prim("ico_sphere",radius=0.06,subdivisions=2,location=t); setmat(s,glow); ps.append(s)
    save("Bosco_Radici_Pendenti",ps)
if __name__=="__main__":
    w=sys.argv[-1]
    if w in("all","statue"): statues()
    if w in("all","sole"): sole()
    if w in("all","tempo"): tempo()
    if w in("all","ventre"): ventre()
    if w in("all","bosco"): bosco()
