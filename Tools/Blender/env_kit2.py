"""KIT AMBIENTE 2: Soglia (la città sull'orlo), pavimenti/muri della Bocca, del Mare, della Selva di Brace."""
import sys; sys.path.insert(0,'./bl')
from env_kit import *

def _emissive_cracks(o, m_crack, sc=3.0, th=0.05, seed=0):
    me=o.data; me.materials.append(m_crack); idx=len(me.materials)-1
    for p in me.polygons:
        if abs(noise.noise(p.center*sc+V((seed,0,0))))<th: p.material_index=idx
def rock2(sx,sy,sz,loc,amp,sc,seed,m,crack=None,cth=0.05,csc=1.5,vox=0.05,ratio=0.3):
    """roccia senza spuntoni: remesh denso -> rumore frattale liscio -> smooth -> crepe -> decimate"""
    o=prim("cube",size=1,location=loc); o.scale=(sx,sy,sz); applyall(o)
    b=o.modifiers.new("b",'BEVEL'); b.width=min(sx,sy,sz)*0.15; b.segments=4; applyall(o)
    r=o.modifiers.new("r",'REMESH'); r.mode='VOXEL'; r.voxel_size=vox; applyall(o)
    o.data.update()
    nrm=[v.normal.copy() for v in o.data.vertices]
    for v,n in zip(o.data.vertices,nrm): v.co+=n*amp*noise.fractal(v.co*sc+V((seed,seed*0.3,0)),0.8,2.0,5)
    sm=o.modifiers.new("sm",'SMOOTH'); sm.factor=0.5; sm.iterations=4; applyall(o)
    setmat(o,m)
    if crack: _emissive_cracks(o,crack,csc,cth,seed)
    d=o.modifiers.new("d",'DECIMATE'); d.ratio=ratio; applyall(o)
    return o
def clr():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes):
        if m.users==0: bpy.data.meshes.remove(m)
def plank(a, b, w, t, m):
    a=V(a); b=V(b); d=b-a; o=prim("cube",size=1,location=(a+b)/2); o.scale=(w,d.length,t)
    o.rotation_euler=d.to_track_quat('Y','Z').to_euler(); applyall(o); setmat(o,m); return o
def roof(w, d, h, z, m, over=0.35):
    """tetto a due falde con tegole a file"""
    ps=[]
    for sx in(-1,1):
        L=math.hypot(w/2+over,h); n=int(L/0.22)
        for i in range(n):
            t=(i+0.5)/n; x=sx*(w/2+over)*(1-t); zz=z+h*t
            r=prim("cube",size=1,location=(x,0,zz)); r.scale=(0.26,d+over*2,0.05); r.rotation_euler=(0,sx*math.atan2(h,w/2+over),0); applyall(r); setmat(r,m); ps.append(r)
    ridge=props._cyl(V((0,-d/2-over,z+h+0.03)),V((0,d/2+over,z+h+0.03)),0.09,8); setmat(ridge,m); ps.append(ridge)
    return ps

def soglia():
    clear()
    st=mat("M_Soglia_Pietra",(0.42,0.39,0.35),0.85); wd=mat("M_Soglia_Legno",(0.28,0.18,0.1),0.75); wdk=mat("M_Soglia_Legno_Scuro",(0.14,0.09,0.05),0.8)
    pl=mat("M_Soglia_Intonaco",(0.68,0.62,0.52),0.9); tl=mat("M_Soglia_Tegole",(0.32,0.13,0.08),0.7); ir=mat("M_Soglia_Ferro",(0.18,0.17,0.16),0.45,0.85)
    cl=mat("M_Soglia_Tela",(0.55,0.12,0.08),0.9); gl=mat("M_Soglia_Fiamma",(1,0.6,0.25),0.4,0,(1.0,0.55,0.15))
    rng=random.Random(3)
    # ---------- CASA (6 x 5 m, pianterreno in pietra, piano in graticcio, tetto) ----------
    W,D=6.0,5.0; ps=[]
    for sx in(-1,1):
        ps.append(rock_block(0.5,D,3.0,V((sx*(W/2-0.25),0,1.5)),0.03,2.5,sx*3,0.05,0.3,st))
    for sy in(-1,1):
        ps.append(rock_block(W,0.5,3.0,V((0,sy*(D/2-0.25),1.5)),0.03,2.5,sy*7,0.05,0.3,st))
    door=prim("cube",size=1,location=(0,-D/2,1.1)); door.scale=(1.2,0.6,2.2); applyall(door)
    bo=ps[2].modifiers.new("b",'BOOLEAN'); bo.object=door; bo.operation='DIFFERENCE'; active(ps[2]); bpy.ops.object.modifier_apply(modifier="b"); bpy.data.objects.remove(door)
    ps.append(props._box(V((0,-D/2+0.2,1.1)),(1.15,0.08,2.15))); setmat(ps[-1],wdk)
    up=prim("cube",size=1,location=(0,0,3.0+1.3)); up.scale=(W+0.4,D+0.4,2.6); applyall(up); setmat(up,pl); ps.append(up)
    for x in [-W/2-0.2+i*(W+0.4)/6 for i in range(7)]:
        for sy in(-1,1): ps.append(plank((x,sy*(D/2+0.22),3.0),(x,sy*(D/2+0.22),5.6),0.18,0.12,wd))
    for sy in(-1,1):
        for z in(3.05,4.3,5.55): ps.append(plank((-W/2-0.2,sy*(D/2+0.22),z),(W/2+0.2,sy*(D/2+0.22),z),0.18,0.14,wd))
        ps.append(plank((-W/2,sy*(D/2+0.22),3.05),(-W/2+(W+0.4)/6,sy*(D/2+0.22),4.3),0.14,0.12,wd))
    for sx in(-1,1):
        win=props._box(V((sx*1.6,-D/2-0.25,4.3)),(0.8,0.06,1.0)); setmat(win,gl); ps.append(win)
        for k in range(3): ps.append(plank((sx*1.6-0.4+k*0.4,-D/2-0.3,3.8),(sx*1.6-0.4+k*0.4,-D/2-0.3,4.8),0.06,0.06,wdk))
    ps+=roof(W+0.4,D+0.4,2.4,5.6,tl)
    for sy in(-1,1):   # timpani
        hw=(W+0.4)/2; y=sy*(D/2+0.15); me=bpy.data.meshes.new("timp")
        me.from_pydata([(-hw,y-0.1,5.6),(hw,y-0.1,5.6),(0,y-0.1,8.0),(-hw,y+0.1,5.6),(hw,y+0.1,5.6),(0,y+0.1,8.0)],[],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)])
        g=bpy.data.objects.new("timp",me); bpy.context.collection.objects.link(g); setmat(g,pl); ps.append(g)
    ps.append(rock_block(0.8,0.8,1.6,V((W/2-0.8,D/2-0.6,6.9)),0.02,3,5,0.04,0.3,st))   # camino
    save("Soglia_Casa",ps)
    # ---------- TORRE di guardia ----------
    clr(); ps=[]
    t=props._cyl(V((0,0,0)),V((0,0,11)),2.2,24); r=t.modifiers.new("r",'REMESH'); r.mode='VOXEL'; r.voxel_size=0.08; applyall(t)
    for v in t.data.vertices: v.co+=v.normal*0.08*noise.fractal(v.co*1.5,1,2,4)
    setmat(t,st); ps.append(t)
    for k in range(12):
        a=k/12*TAU; ps.append(rock_block(0.7,0.6,0.8,V((math.cos(a)*2.3,math.sin(a)*2.3,11.4)),0.02,3,k,0.05,0.3,st)) if k%2==0 else None
    cone=prim("cone",radius1=2.9,depth=4.5,vertices=24,location=(0,0,13.9)); setmat(cone,tl); ps.append(cone)
    for z in(4,7.5):
        for a in(0,2.1,4.2): ps.append(props._box(V((math.cos(a)*2.21,math.sin(a)*2.21,z)),(0.3,0.3,0.9))); ps[-1].rotation_euler=(0,0,a); setmat(ps[-1],gl)
    ps.append(props._box(V((0,-2.2,1.2)),(1.2,0.3,2.4))); setmat(ps[-1],wdk)
    fl=props._cyl(V((0,0,16)),V((0,0,18.5)),0.05,6); setmat(fl,ir); ps.append(fl)
    fg=prim("plane",size=1,location=(0.7,0,18.0)); fg.scale=(1.4,1,0.8); fg.rotation_euler=(math.pi/2,0,0); setmat(fg,cl); ps.append(fg)
    save("Soglia_Torre",ps)
    # ---------- TEMPIO della Luce ----------
    clr(); ps=[]; tw=mat("M_Tempio_Marmo",(0.82,0.8,0.74),0.45); gd=mat("M_Tempio_Oro",(0.85,0.65,0.25),0.3,1)
    for k in range(3): ps.append(rock_block(10-k*0.8,8-k*0.8,0.3,V((0,0,0.15+k*0.3)),0.01,2,k,0.05,0.3,tw))
    for i in range(6):
        for sy in(-1,1):
            x=-4+i*1.6; c=props._cyl(V((x,sy*3.0,0.9)),V((x,sy*3.0,6.4)),0.35,20); setmat(c,tw); ps.append(c)
            ps.append(props._box(V((x,sy*3.0,6.55)),(0.9,0.9,0.3))); setmat(ps[-1],tw)
    ps.append(props._box(V((0,0,7.0)),(10,7.4,0.7))); setmat(ps[-1],tw)
    ps+=roof(10,7.4,1.8,7.35,tw,0.2)
    sun=prim("torus",major_radius=1.0,minor_radius=0.12,location=(0,-3.75,8.0),rotation=(math.pi/2,0,0)); setmat(sun,gd); ps.append(sun)
    for k in range(12):
        a=k/12*TAU; ps.append(props._cone(V((math.cos(a)*1.1,-3.75,8.0+math.sin(a)*1.1)),V((math.cos(a)*1.7,-3.75,8.0+math.sin(a)*1.7)),0.1,0,4)); setmat(ps[-1],gd)
    cel=props._box(V((0,0.5,3.6)),(7.0,4.5,5.4)); setmat(cel,tw); ps.append(cel)
    save("Soglia_Tempio",ps)
    # ---------- bancarella, pozzo, lampione, staccionata, carro, barili ----------
    clr(); ps=[]
    for x in(-1.2,1.2):
        for y in(-0.8,0.8): ps.append(plank((x,y,0),(x,y,2.4 if y<0 else 2.0),0.12,0.12,wd))
    ps.append(props._box(V((0,-0.2,0.9)),(2.6,1.2,0.1))); setmat(ps[-1],wd)
    tela=prim("plane",size=1,location=(0,0,2.25)); tela.scale=(2.9,2.1,1); tela.rotation_euler=(-0.2,0,0); applyall(tela)
    sd=tela.modifiers.new("s",'SUBSURF'); sd.levels=2; applyall(tela)
    for v in tela.data.vertices: v.co.z-=0.12*(1-abs(math.cos(v.co.x*2.2)))
    so=tela.modifiers.new("so",'SOLIDIFY'); so.thickness=0.02; applyall(tela); setmat(tela,cl); ps.append(tela)
    for k in range(5):
        b=prim("uv_sphere",radius=0.12,location=(-0.9+k*0.45,-0.35,1.05)); setmat(b,mat("M_Frutta%d"%k,(rng.uniform(0.3,0.8),rng.uniform(0.1,0.4),0.05),0.6)); ps.append(b)
    save("Soglia_Bancarella",ps)
    clr(); ps=[]
    w=props._cyl(V((0,0,0)),V((0,0,0.9)),1.0,20); r=w.modifiers.new("r",'REMESH'); r.mode='VOXEL'; r.voxel_size=0.04; applyall(w)
    for v in w.data.vertices: v.co+=v.normal*0.03*noise.fractal(v.co*4,1,2,3)
    hole=props._cyl(V((0,0,0.1)),V((0,0,1.2)),0.75,20); bo=w.modifiers.new("b",'BOOLEAN'); bo.object=hole; bo.operation='DIFFERENCE'; applyall(w); bpy.data.objects.remove(hole); setmat(w,st); ps.append(w)
    for sx in(-1,1): ps.append(plank((sx*0.9,0,0.8),(sx*0.9,0,2.5),0.14,0.14,wd))
    ps.append(props._cyl(V((-0.95,0,2.2)),V((0.95,0,2.2)),0.1,10)); setmat(ps[-1],wdk)
    ps+=roof(2.2,1.4,0.7,2.5,tl,0.1)
    ps.append(props._cyl(V((0.3,0,0.9)),V((0.3,0,2.1)),0.012,4)); setmat(ps[-1],ir)
    b=props._cyl(V((0.3,0,0.75)),V((0.3,0,1.05)),0.15,10); setmat(b,wdk); ps.append(b)
    save("Soglia_Pozzo",ps)
    clr(); ps=[props._cyl(V((0,0,0)),V((0,0,3.6)),0.07,10)]; setmat(ps[0],ir)
    ps.append(plank((0,0,3.4),(0,-0.6,3.4),0.05,0.05,ir))
    ln=props.lantern(V((0,-0.6,3.25)),ir,gl)
    if isinstance(ln,list): ps+=ln
    else: ps.append(ln)
    for o in ps:
        if not o.data.materials: setmat(o,gl)
    save("Soglia_Lampione",ps)
    clr(); ps=[]
    for k in range(4): ps.append(plank((-1.3+k*0.866,0,0),(-1.3+k*0.866,0,1.2+rng.uniform(-0.05,0.05)),0.12,0.12,wd))
    for z in(0.45,0.95): ps.append(plank((-1.3,0,z),(1.3,0,z+rng.uniform(-0.05,0.05)),0.08,0.06,wd))
    save("Soglia_Staccionata",ps)
    clr(); ps=[]
    ps.append(props._box(V((0,0,0.9)),(1.4,2.6,0.15))); setmat(ps[0],wd)
    for sx in(-1,1):
        ps.append(props._box(V((sx*0.7,0,1.2)),(0.08,2.6,0.5))); setmat(ps[-1],wd)
        for sy in(-0.8,0.8):
            wh=prim("cylinder",radius=0.6,depth=0.12,vertices=16,location=(sx*0.82,sy,0.6),rotation=(0,math.pi/2,0)); setmat(wh,wdk); ps.append(wh)
            hub=prim("torus",major_radius=0.58,minor_radius=0.04,location=(sx*0.89,sy,0.6),rotation=(0,math.pi/2,0)); setmat(hub,ir); ps.append(hub)
    for sx in(-0.3,0.3): ps.append(plank((sx,-1.3,0.9),(sx*0.3,-3.0,0.7),0.08,0.08,wd))
    for k in range(3): b=props._cyl(V((rng.uniform(-0.3,0.3),rng.uniform(-0.8,0.8),0.98)),V((0,0,0)),0.01,3); bpy.data.objects.remove(b)
    for k in range(3):
        p=V((-0.3+k*0.3,0.4,0.98)); br=props._cyl(p,p+V((0,0,0.7)),0.25,12); setmat(br,wd); ps.append(br)
        for z in(0.15,0.55): rr=prim("torus",major_radius=0.25,minor_radius=0.015,location=p+V((0,0,z))); setmat(rr,ir); ps.append(rr)
    save("Soglia_Carro",ps)

def bocca_tiles():
    clear(); fl=mat("M_Bocca_Carne",(0.45,0.12,0.12),0.35); vn=mat("M_Bocca_Vene",(0.25,0.03,0.06),0.4,0,(0.25,0.0,0.02)); th=mat("M_Bocca_Dente",(0.85,0.8,0.68),0.35)
    o=prim("grid",x_subdivisions=60,y_subdivisions=60,size=T,location=(0,0,0))
    for v in o.data.vertices: v.co.z=0.12*noise.fractal(v.co*1.6,1,2,4)+0.05*abs(noise.noise(v.co*6))
    so=o.modifiers.new("s",'SOLIDIFY'); so.thickness=0.25; applyall(o); setmat(o,fl); _emissive_cracks(o,vn,2.2,0.035)
    save("Bocca_Pavimento",[o])
    clr()
    o=rock2(T,0.9,H,V((0,0.1,H/2)),0.25,0.8,9,fl,vn,0.03,1.6)
    ps=[o]; rng=random.Random(5)
    for k in range(10):   # file di denti che spuntano dalle pareti
        p=V((rng.uniform(-1.1,1.1),-0.38,rng.uniform(0.4,4.2))); t=props._cone(p,p+V((rng.uniform(-0.1,0.1),-rng.uniform(0.25,0.55),rng.uniform(-0.15,0.05))),rng.uniform(0.08,0.14),0.01,8); setmat(t,th); ps.append(t)
    save("Bocca_Muro",ps)
    clr(); ps=[]
    c=props._cone(V((0,0,0)),V((0,0,H)),0.65,0.12,16); r=c.modifiers.new("r",'REMESH'); r.mode='VOXEL'; r.voxel_size=0.04; applyall(c)
    for v in c.data.vertices: v.co+=v.normal*0.04*noise.fractal(v.co*3,1,2,3)
    setmat(c,th); ps.append(c); gum=prim("torus",major_radius=0.7,minor_radius=0.25,location=(0,0,0.1)); setmat(gum,fl); ps.append(gum)
    save("Bocca_Dente_Colonna",ps)

def mare_tiles():
    clear(); wd=mat("M_Mare_Legno_Fradicio",(0.2,0.16,0.11),0.45); al=mat("M_Mare_Alghe",(0.08,0.2,0.1),0.5); ir=mat("M_Mare_Chiodi",(0.3,0.15,0.08),0.6,0.7)
    ps=[]; rng=random.Random(2); n=10; w=T/n
    for i in range(n):
        x=-T/2+w*(i+0.5); z=rng.uniform(-0.02,0.02)
        p=plank((x,-T/2+0.02,z),(x,T/2-0.02,z+rng.uniform(-0.03,0.03)),w*0.94,0.08,wd); ps.append(p)
        for y in(-1.0,1.0): nb=prim("uv_sphere",radius=0.018,location=(x,y,z+0.045)); setmat(nb,ir); ps.append(nb)
    for k in range(6):
        p=V((rng.uniform(-1.2,1.2),rng.uniform(-1.2,1.2),0.05)); a=prim("ico_sphere",radius=0.15,subdivisions=2,location=p); a.scale=(rng.uniform(1,3),rng.uniform(0.6,1.4),0.15); setmat(a,al); ps.append(a)
    save("Mare_Pavimento",ps)
    clr(); rk=mat("M_Mare_Scoglio",(0.2,0.22,0.22),0.6); sh=mat("M_Mare_Conchiglie",(0.75,0.7,0.6),0.4)
    o=rock2(2.0,1.6,1.8,V((0,0,0.8)),0.3,1.0,4,rk); ps=[o]
    for k in range(14):
        p=V((rng.uniform(-0.9,0.9),rng.uniform(-0.7,0.7),rng.uniform(0.2,1.5))); s=prim("cone",radius1=0.06,depth=0.08,vertices=8,location=p); setmat(s,sh); ps.append(s)
    save("Mare_Scoglio",ps)

def brace_tiles():
    clear(); ash=mat("M_Brace_Cenere",(0.12,0.1,0.09),0.95); lava=mat("M_Brace_Lava",(0.9,0.3,0.05),0.5,0,(1.0,0.35,0.04))
    o=prim("grid",x_subdivisions=60,y_subdivisions=60,size=T)
    for v in o.data.vertices: v.co.z=0.06*noise.fractal(v.co*1.8,1,2,4)
    so=o.modifiers.new("s",'SOLIDIFY'); so.thickness=0.2; applyall(o); setmat(o,ash); _emissive_cracks(o,lava,2.6,0.045)
    ps=[o]; rng=random.Random(8)
    for k in range(12):   # braci
        p=V((rng.uniform(-1.2,1.2),rng.uniform(-1.2,1.2),0.03)); e=prim("ico_sphere",radius=rng.uniform(0.03,0.07),subdivisions=1,location=p); setmat(e,lava); ps.append(e)
    save("Brace_Pavimento",ps)
    clr(); bs=mat("M_Brace_Basalto",(0.08,0.07,0.07),0.7)
    o=rock2(1.6,1.3,1.4,V((0,0,0.6)),0.25,1.2,6,bs,lava,0.04,1.8,0.04)
    save("Brace_Roccia_Lava",[o])
    clr(); o=rock2(T,0.9,H,V((0,0.1,H/2)),0.3,0.8,12,bs,lava,0.03,1.4); save("Brace_Muro",[o])

if __name__=="__main__":
    w=sys.argv[-1]
    if w in("all","soglia"): soglia()
    if w in("all","bocca","rest"): bocca_tiles()
    if w in("all","mare","rest"): mare_tiles()
    if w in("all","brace","rest"): brace_tiles()
