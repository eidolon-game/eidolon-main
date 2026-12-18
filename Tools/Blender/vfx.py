"""MESH PER I POTERI (VFX): forme emissive da usare con materiali additivi/panner in Unreal.
Ogni mesh è centrata all'origine, scala in metri (export in cm)."""
import sys; sys.path.insert(0,'./bl')
from common import *
from mathutils import noise
import props
OUTV=OUT+"/VFX"; os.makedirs(OUTV,exist_ok=True); TAU=2*math.pi
def emi(n,c,s=4.0): return mat("M_VFX_"+n,c,0.3,0,tuple(x*1.0 for x in c))
def out(name, parts):
    o=join(parts) if isinstance(parts,list) else parts
    for m in list(o.modifiers): active(o); bpy.ops.object.modifier_apply(modifier=m.name)
    o.name="SM_VFX_"+name; active(o); bpy.ops.object.shade_smooth(); export_static(o,f"{OUTV}/SM_VFX_{name}.fbx"); print("V",name,len(o.data.polygons),flush=True)
def ribbon(pts, widths, up=V((0,0,1)), thick=0.0):
    """nastro lungo una curva (per fendenti, scie, fulmini)"""
    vs=[];fs=[]
    for i,(p,w) in enumerate(zip(pts,widths)):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); s=t.cross(up).normalized() if abs(t.dot(up))<0.99 else V((1,0,0))
        n=s.cross(t); vs+= [p+n*w*0.5, p-n*w*0.5]
    for i in range(len(pts)-1): fs.append((2*i,2*i+1,2*i+3,2*i+2))
    me=bpy.data.meshes.new("rib"); me.from_pydata(vs,[],fs); o=bpy.data.objects.new("rib",me); bpy.context.collection.objects.link(o)
    if thick: so=o.modifiers.new("s",'SOLIDIFY'); so.thickness=thick; so.offset=0; applyall(o)
    return o
def build():
    clear()
    # FENDENTE: mezzaluna che si assottiglia
    n=40; pts=[V((math.cos(a)*1.4,math.sin(a)*1.4,0)) for a in [math.radians(-70+140*i/(n-1)) for i in range(n)]]
    w=[0.45*math.sin(math.pi*i/(n-1))**0.7+0.01 for i in range(n)]
    o=ribbon(pts,w,V((0,0,1)),0.02); setmat(o,emi("Fendente",(1.0,0.85,0.6))); out("Fendente",[o])
    clear(); o=ribbon(pts,[x*1.4 for x in w],V((0,0,1)),0.03); setmat(o,emi("Fendente_Sangue",(0.9,0.05,0.05))); out("Fendente_Sangue",[o])
    # ONDA D'URTO
    clear(); o=prim("torus",major_radius=1.0,minor_radius=0.12,major_segments=64,minor_segments=12); o.scale=(1,1,0.35); applyall(o)
    for v in o.data.vertices:
        r=V((v.co.x,v.co.y,0));
        if r.length<1.0: v.co+=r.normalized()*0.06*noise.noise(v.co*8)
    setmat(o,emi("Onda",(0.8,0.9,1.0))); out("Onda_Urto",[o])
    # SFERA DI ENERGIA con spine + SCIA
    clear(); c=prim("ico_sphere",radius=0.3,subdivisions=3); ps=[c]
    for k in range(18):
        d=V((random.uniform(-1,1),random.uniform(-1,1),random.uniform(-1,1))).normalized(); ps.append(props._cone(d*0.25,d*random.uniform(0.45,0.7),0.05,0,5))
    o=join(ps); setmat(o,emi("Sfera",(0.6,0.3,1.0))); out("Sfera",[o])
    clear(); o=prim("cone",radius1=0.32,radius2=0.0,depth=2.4,vertices=24,location=(0,1.2,0),rotation=(-math.pi/2,0,0)); setmat(o,emi("Scia",(0.6,0.3,1.0))); out("Scia",[o])
    # SPUNTONI DI GHIACCIO dal terreno
    clear(); ps=[]; rng=random.Random(4)
    for k in range(14):
        a=rng.uniform(0,TAU); r=rng.uniform(0,1.4); b=V((math.cos(a)*r,math.sin(a)*r,-0.1)); tip=b+V((math.cos(a)*0.3*r,math.sin(a)*0.3*r,rng.uniform(0.8,2.4)*(1.2-r*0.4)))
        ps.append(props._cone(b,tip,rng.uniform(0.12,0.28),0,5))
    o=join(ps); setmat(o,emi("Ghiaccio",(0.55,0.85,1.0))); out("Spuntoni_Ghiaccio",[o])
    # COLONNA DI FUOCO attorcigliata
    clear(); ps=[]
    for s in range(3):
        pts=[V((math.cos(t*6+s*TAU/3)*0.35*(1-t*0.5),math.sin(t*6+s*TAU/3)*0.35*(1-t*0.5),t*5)) for t in [i/60 for i in range(61)]]
        ps.append(ribbon(pts,[0.5*(1-i/70) for i in range(61)],V((0,0,1)),0.02))
    ps.append(prim("cone",radius1=0.5,radius2=0.1,depth=5,vertices=24,location=(0,0,2.5)))
    o=join(ps); setmat(o,emi("Fuoco",(1.0,0.45,0.08))); out("Colonna_Fuoco",[o])
    clear(); o=join([prim("cone",radius1=0.5,radius2=0.1,depth=5,vertices=24,location=(0,0,2.5))]+[ribbon([V((math.cos(t*6+s*2.1)*0.35,math.sin(t*6+s*2.1)*0.35,t*5)) for t in [i/60 for i in range(61)]],[0.5*(1-i/70) for i in range(61)],V((0,0,1)),0.02) for s in range(3)])
    setmat(o,emi("Fuoco_Freddo",(0.35,0.85,1.0))); out("Colonna_Fuoco_Freddo",[o])
    # CATENE a spirale (presa / Patto)
    clear(); ps=[]
    def hel(t): return V((math.cos(t*TAU*2)*0.8,math.sin(t*TAU*2)*0.8,t*2.5))
    N=60
    for i in range(N):
        t=i/N; p=hel(t); tg=(hel(t+0.001)-hel(t-0.001)).normalized()
        l=prim("torus",major_radius=0.08,minor_radius=0.022,major_segments=12,minor_segments=6); l.scale=(1,1.7,1); applyall(l)
        q=V((0,1,0)).rotation_difference(tg); rot=q.to_matrix().to_4x4()@mathutils.Matrix.Rotation(math.pi/2*(i%2),4,'Y')
        l.data.transform(rot); l.location=p; applyall(l); ps.append(l)
    o=join(ps); setmat(o,emi("Catene",(1.0,0.75,0.3))); out("Catene",[o])
    # CUPOLA SCUDO esagonale
    clear(); o=prim("ico_sphere",radius=1.6,subdivisions=3)
    for v in o.data.vertices:
        if v.co.z<-0.05: v.co.z=-0.05
    w=o.modifiers.new("w",'WIREFRAME'); w.thickness=0.04; applyall(o); setmat(o,emi("Scudo",(1.0,0.85,0.4))); out("Cupola_Scudo",[o])
    # CERCHIO RUNICO a terra
    clear(); ps=[prim("torus",major_radius=1.8,minor_radius=0.03,major_segments=96,minor_segments=4),prim("torus",major_radius=1.5,minor_radius=0.02,major_segments=96,minor_segments=4)]
    for z in ps: z.scale=(1,1,0.3); applyall(z)
    rng=random.Random(9)
    for k in range(24):   # glifi
        a=k/24*TAU; c=V((math.cos(a)*1.65,math.sin(a)*1.65,0))
        for s in range(rng.randint(2,4)):
            p0=c+V((rng.uniform(-0.07,0.07),rng.uniform(-0.07,0.07),0)); p1=c+V((rng.uniform(-0.08,0.08),rng.uniform(-0.08,0.08),0))
            if (p1-p0).length>0.02: b=props._cyl(p0,p1,0.01,4); ps.append(b)
    for k in range(6):   # stella interna
        a=k/6*TAU; b=(k+2)/6*TAU; ps.append(props._cyl(V((math.cos(a)*1.5,math.sin(a)*1.5,0)),V((math.cos(b)*1.5,math.sin(b)*1.5,0)),0.015,4))
    o=join(ps); setmat(o,emi("Rune",(0.9,0.3,0.15))); out("Cerchio_Runico",[o])
    # TENTACOLI dal suolo (la Gola che afferra)
    clear(); b=Body("t",res=0.04,thr=0.5); rng=random.Random(2)
    for k in range(7):
        a=k/7*TAU+rng.uniform(-0.3,0.3); r0=rng.uniform(0.3,1.1); h=rng.uniform(1.4,2.6)
        for i in range(30):
            t=i/29; p=V((math.cos(a)*r0+math.cos(a+t*3)*0.3*t,math.sin(a)*r0+math.sin(a+t*3)*0.3*t,t*h)); b.ball(p,0.16*(1-t*0.85))
    o=b.bake(voxel=0.035,ratio=0.4); setmat(o,mat("M_VFX_Tentacoli",(0.35,0.06,0.08),0.3,0,(0.4,0.02,0.05))); out("Tentacoli",[o])
    # METEORA
    clear(); o=prim("ico_sphere",radius=0.8,subdivisions=4)
    for v in o.data.vertices: v.co+=v.normal*0.25*noise.fractal(v.co*1.8,1,2,4)
    o.data.materials.append(mat("M_VFX_Meteora_Roccia",(0.08,0.06,0.05),0.8)); lava=emi("Meteora_Lava",(1.0,0.4,0.05)); o.data.materials.append(lava)
    for p in o.data.polygons:
        if abs(noise.noise(p.center*3))<0.08: p.material_index=1
    out("Meteora",[o])
    # FULMINE
    clear(); rng=random.Random(5); pts=[V((0,0,6))]
    while pts[-1].z>0: pts.append(pts[-1]+V((rng.uniform(-0.35,0.35),rng.uniform(-0.35,0.35),-rng.uniform(0.2,0.5))))
    ps=[ribbon(pts,[0.12]*len(pts),V((1,0,0)),0.02)]
    for k in range(4):
        i=rng.randint(3,len(pts)-4); br=[pts[i]]
        for j in range(6): br.append(br[-1]+V((rng.uniform(-0.4,0.4),rng.uniform(-0.4,0.4),-rng.uniform(0.15,0.35))))
        ps.append(ribbon(br,[0.06]*len(br),V((1,0,0)),0.01))
    o=join(ps); setmat(o,emi("Fulmine",(0.75,0.8,1.0))); out("Fulmine",[o])
    # LAME ORBITANTI
    clear(); ps=[]
    for k in range(6):
        a=k/6*TAU; c=V((math.cos(a)*1.2,math.sin(a)*1.2,0)); bl=prim("cone",radius1=0.12,depth=0.9,vertices=4,location=c); bl.scale=(1,0.15,1); bl.rotation_euler=(0,math.pi/2,a+math.pi/2); ps.append(bl)
    o=join(ps); setmat(o,emi("Lame",(0.85,0.85,1.0))); out("Lame_Orbitanti",[o])
    # BOCCA DEL VUOTO (portale con denti)
    clear(); ps=[prim("torus",major_radius=1.5,minor_radius=0.3,major_segments=48,minor_segments=12,rotation=(math.pi/2,0,0))]
    for k in range(24):
        a=k/24*TAU; p=V((math.cos(a)*1.3,0,math.sin(a)*1.3)); ps.append(props._cone(p,p*0.55,0.1,0.01,6))
    disc=prim("circle",radius=1.3,vertices=48,fill_type='NGON',rotation=(math.pi/2,0,0)); disc.data.materials.append(mat("M_VFX_Vuoto",(0.0,0.0,0.0),1.0));
    o=join(ps); setmat(o,mat("M_VFX_Bocca",(0.5,0.08,0.1),0.35,0,(0.6,0.05,0.08))); o=join([o,disc]); out("Bocca_Vuoto",[o])
    # ALI D'OMBRA
    clear(); ps=[]
    for sx in(1,-1):
        for k in range(5):
            a=math.radians(20+k*16); L=1.6+k*0.25; pts=[V((sx*math.cos(a)*L*t,0.1,0.4+math.sin(a)*L*t+0.4*math.sin(t*math.pi)*0.3)) for t in [i/20 for i in range(21)]]
            ps.append(ribbon(pts,[0.35*(1-t*0.9) for t in [i/20 for i in range(21)]],V((0,1,0)),0.01))
    o=join(ps); setmat(o,mat("M_VFX_Ombra",(0.02,0.0,0.04),0.6,0,(0.15,0.0,0.3))); out("Ali_Ombra",[o])
    # MANO DELLA GOLA (artiglio enorme che emerge)
    clear(); b=Body("m",res=0.04,thr=0.5)
    for i in range(12): t=i/11; b.ball(V((0,0,t*1.5)),0.35-0.1*t)
    for f in range(5):
        a=(f-2)*0.35; base=V((math.sin(a)*0.25,0,1.5))
        for i in range(14): t=i/13; b.ball(base+V((math.sin(a)*0.5*t,-0.4*t*t,0.9*t)),0.1*(1-t*0.6))
    o=b.bake(voxel=0.03,ratio=0.4); ps=[o]
    for f in range(5):
        a=(f-2)*0.35; t=0.55; tip=V((math.sin(a)*0.25,0,1.5))+V((math.sin(a)*0.5*t,-0.4*t*t,0.9*t)); ps.append(props._cone(tip,tip+V((math.sin(a)*0.1,-0.3,0.12)),0.06,0,6))
    o=join(ps); setmat(o,mat("M_VFX_Mano",(0.2,0.05,0.06),0.4,0,(0.35,0.02,0.04))); out("Mano_Gola",[o])
    # SANGUE / goccia di cura, ANELLO DI GUARIGIONE
    clear(); o=prim("torus",major_radius=0.9,minor_radius=0.04,major_segments=64,minor_segments=6); ps=[o]
    for k in range(12): a=k/12*TAU; ps.append(prim("ico_sphere",radius=0.06,subdivisions=2,location=(math.cos(a)*0.9,math.sin(a)*0.9,0.3+0.2*math.sin(a*3))))
    o=join(ps); setmat(o,emi("Cura",(0.4,1.0,0.5))); out("Anello_Cura",[o])
if __name__=="__main__": build()
