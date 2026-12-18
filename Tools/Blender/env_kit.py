"""KIT AMBIENTE per biomi: muro (2.6 x 4.6 m), pavimento (2.6 x 2.6), pilastro, arco/porta, decorazioni. Più pezzi comuni (porte, scale, casse, torce, falò)."""
import sys; sys.path.insert(0,'./bl')
from common import *
from mathutils import noise
import props
OUTE=OUT+"/Env"; os.makedirs(OUTE,exist_ok=True); TAU=2*math.pi; T=2.6; H=4.6
def rock_block(sx,sy,sz,loc,amp,sc,seed,vox=0.05,ratio=0.35,m=None):
    o=prim("cube",size=1,location=loc); o.scale=(sx,sy,sz); applyall(o)
    b=o.modifiers.new("b",'BEVEL'); b.width=min(sx,sy,sz)*0.08; b.segments=3; applyall(o)
    r=o.modifiers.new("r",'REMESH'); r.mode='VOXEL'; r.voxel_size=vox; applyall(o)
    for v in o.data.vertices: v.co+=v.normal*amp*(noise.fractal(v.co*sc+V((seed,seed*0.3,0)),1.0,2.0,4))
    d=o.modifiers.new("d",'DECIMATE'); d.ratio=ratio; applyall(o)
    if m: setmat(o,m)
    return o
def masonry_wall(m_stone, m_mortar=None, seed=0, rows=7, rough=0.04):
    """muro di blocchi squadrati sfalsati (tile 2.6 x 4.6, spessore 0.6, faccia verso -Y)"""
    rng=random.Random(seed); ps=[]; z=0
    hh=H/rows
    for r in range(rows):
        x=-T/2; off=rng.uniform(0.1,0.5) if r%2 else 0
        x-=off
        while x<T/2:
            w=rng.uniform(0.5,0.9); x0=max(x,-T/2); x1=min(x+w,T/2)
            if x1-x0>0.08: ps.append(rock_block((x1-x0)*0.97,0.55,hh*0.95,V(((x0+x1)/2,rng.uniform(-0.02,0.02),z+hh/2)),rough,2.5,rng.random()*50,0.035,0.3,m_stone))
            x+=w
        z+=hh
    back=prim("cube",size=1,location=(0,0.15,H/2)); back.scale=(T,0.3,H); applyall(back); setmat(back,m_mortar or m_stone); ps.append(back)
    return ps
def cave_wall(m, seed=0, amp=0.35, sc=0.9):
    o=rock_block(T,0.9,H,V((0,0.1,H/2)),amp,sc,seed,0.06,0.3,m); return [o]
def flag_floor(m, seed=0, n=3, gap=0.025):
    rng=random.Random(seed); ps=[]; s=T/n
    for i in range(n):
        for j in range(n):
            ps.append(rock_block(s-gap,s-gap,0.18,V((-T/2+s*(i+0.5)+rng.uniform(-0.02,0.02),-T/2+s*(j+0.5),-0.09+rng.uniform(-0.015,0.015))),0.015,3,rng.random()*40,0.03,0.25,m))
    return ps
def pillar(m, r=0.4, seed=0, capital=True, mcap=None):
    ps=[props._cyl(V((0,0,0.3)),V((0,0,H-0.3)),r,16)]
    for z in(0.15,H-0.15): b=props._box(V((0,0,z)),(r*2.6,r*2.6,0.3)); ps.append(b)
    o=join(ps); r2=o.modifiers.new("r",'REMESH'); r2.mode='VOXEL'; r2.voxel_size=0.04; applyall(o)
    for v in o.data.vertices: v.co+=v.normal*0.03*noise.fractal(v.co*3+V((seed,0,0)),1,2,3)
    d=o.modifiers.new("d",'DECIMATE'); d.ratio=0.3; applyall(o); setmat(o,m); return [o]
def arch(m, seed=0):
    ps=[]
    for sx in(-1,1): ps.append(rock_block(0.5,0.7,3.2,V((sx*1.05,0,1.6)),0.03,2,seed+sx,0.04,0.3,m))
    for k in range(9):
        a=math.pi*k/8; c=V((math.cos(a)*1.05,0,3.2+math.sin(a)*0.9)); ps.append(rock_block(0.42,0.72,0.35,c,0.02,2,seed+k,0.04,0.3,m))
        ps[-1].rotation_euler=(0,-(a-math.pi/2),0)
    top=rock_block(T,0.7,H-4.1,V((0,0,4.1+(H-4.1)/2)),0.03,2,seed,0.05,0.3,m); ps.append(top)
    return ps
def save(name, parts):
    for p in parts:
        active(p); bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
        for mo in list(p.modifiers): bpy.ops.object.modifier_apply(modifier=mo.name)
    o=join(parts); o.name="SM_"+name; bpy.ops.object.shade_smooth(); export_static(o,f"{OUTE}/SM_{name}.fbx"); print("E",name,len(o.data.polygons),flush=True)
# ============================================== BIOMI
def biome_sale():
    clear(); st=mat("M_Sale_Pietra",(0.36,0.34,0.31),0.8); sl=mat("M_Sale_Cristallo",(0.92,0.92,0.95),0.3)
    p=masonry_wall(st,seed=1)
    rng=random.Random(2)
    for _ in range(26):   # croste di sale
        c=V((rng.uniform(-1.2,1.2),-0.3,rng.uniform(0.05,1.6 if rng.random()<0.7 else 4.4)))
        k=props._cone(c,c+V((rng.uniform(-0.1,0.1),-rng.uniform(0.05,0.18),rng.uniform(0.05,0.25))),rng.uniform(0.03,0.08),0,5); setmat(k,sl); p.append(k)
    save("Sale_Muro",p)
    clear(); st=mat("M_Sale_Pietra",(0.36,0.34,0.31),0.8); save("Sale_Pavimento",flag_floor(st,3))
    clear(); st=mat("M_Sale_Pietra",(0.36,0.34,0.31),0.8); save("Sale_Pilastro",pillar(st,0.38,4))
    clear(); st=mat("M_Sale_Pietra",(0.36,0.34,0.31),0.8); save("Sale_Arco",arch(st,5))
    clear(); st=mat("M_Sale_Lapide",(0.42,0.4,0.37),0.85)   # lapide elfica
    lp=rock_block(0.7,0.18,1.1,V((0,0,0.55)),0.02,3,6,0.02,0.3,st)
    bm=bmesh.new(); bm.from_mesh(lp.data)
    for v in bm.verts:
        if v.co.z>0.85: v.co.x*=max(0.2,1-(v.co.z-0.85)*2.5)
    bm.to_mesh(lp.data); bm.free(); save("Sale_Lapide",[lp])
    clear(); ir=mat("M_Braciere_Ferro",(0.15,0.13,0.12),0.5,0.9); fi=mat("M_Braciere_Fuoco",(1,0.5,0.1),0.5,0,(1,0.5,0.1))
    ps=[props._cyl(V((0,0,0)),V((0,0,1.0)),0.04)]
    for k in range(3): a=k/3*TAU; ps.append(props._cyl(V((0,0,0.2)),V((math.cos(a)*0.35,math.sin(a)*0.35,0.0)),0.025))
    bowl=prim("uv_sphere",radius=0.3,location=(0,0,0),segments=20,ring_count=10); bm=bmesh.new(); bm.from_mesh(bowl.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>0.05],context='VERTS'); bm.to_mesh(bowl.data); bm.free(); bowl.location=(0,0,1.05); so=bowl.modifiers.new("s",'SOLIDIFY'); so.thickness=0.02; ps.append(bowl)
    for x in ps: setmat(x,ir)
    for k in range(7): f=prim("cone",radius1=0.07,depth=0.35,location=(math.cos(k)*0.12,math.sin(k)*0.12,1.25),vertices=8); setmat(f,fi); ps.append(f)
    save("Braciere",ps)
def biome_bosco():
    clear(); r=mat("M_Bosco_Roccia",(0.17,0.2,0.14),0.85); rt=mat("M_Bosco_Radici",(0.22,0.15,0.09),0.8); ms=mat("M_Bosco_Muschio",(0.15,0.3,0.08),0.95)
    p=cave_wall(r,11)
    rng=random.Random(12)
    for _ in range(10):   # radici che scendono dal soffitto lungo il muro
        x=rng.uniform(-1.2,1.2); bd=Body("rad",res=0.03,thr=0.5)
        for i in range(14): t=i/13; bd.ball(V((x+math.sin(t*5+x)*0.12,-0.4-0.1*math.sin(t*3),H-t*rng.uniform(1.5,3.8))),0.07*(1-0.6*t))
        p.append(bd.bake(voxel=0.03,ratio=0.4)); setmat(p[-1],rt)
    save("Bosco_Muro",p)
    clear(); r=mat("M_Bosco_Roccia",(0.17,0.2,0.14),0.85); save("Bosco_Pavimento",[rock_block(T,T,0.3,V((0,0,-0.15)),0.06,1.5,13,0.05,0.25,r)])
    for i in range(2):   # albero rovesciato (dal soffitto)
        clear(); bk=mat("M_Bosco_Corteccia",(0.2,0.14,0.09),0.85); lf=mat("M_Bosco_Foglie",(0.12,0.3,0.1),0.8)
        rng=random.Random(20+i); bd=Body("tree",res=0.05,thr=0.5); tips=[]
        def br(p,d,L,r,dep):
            q=p+d*L; n=max(3,int(L/(r*0.6)))
            for k in range(n+1): bd.ball(p.lerp(q,k/n),r*(1-0.3*k/n)*1.3)
            if dep==0: tips.append(q); return
            for _ in range(rng.randint(2,3)):
                a=rng.uniform(0,TAU); nd=(d*0.6+V((math.cos(a),math.sin(a),0))*0.6+V((0,0,-0.3))).normalized(); br(q,nd,L*0.65,r*0.62,dep-1)
        br(V((0,0,H)),V((0,0,-1)),2.0,0.35,3)
        o=bd.bake(voxel=0.04,ratio=0.3); setmat(o,bk); ps=[o]
        for t in tips:
            for _ in range(4): l=prim("ico_sphere",radius=rng.uniform(0.25,0.45),subdivisions=2,location=t+V((rng.uniform(-0.3,0.3),rng.uniform(-0.3,0.3),rng.uniform(-0.4,0))));
            l.scale=(1,1,0.7); setmat(l,lf); ps.append(l)
        save(f"Albero_Rovesciato_{i+1}",ps)
    clear(); f=mat("M_Fungo_Vuoto",(0.3,0.5,0.9),0.4,0,(0.2,0.45,1.0)); ps=[]
    rng=random.Random(30)
    for k in range(7):
        h=rng.uniform(0.15,0.5); x=rng.uniform(-0.3,0.3); y=rng.uniform(-0.3,0.3)
        st=props._cyl(V((x,y,0)),V((x,y,h)),0.02); cap=prim("uv_sphere",radius=h*0.35,location=(x,y,h),segments=16,ring_count=8); cap.scale=(1,1,0.45); applyall(cap)
        setmat(st,mat("M_Fungo_Gambo",(0.8,0.8,0.75),0.6)); setmat(cap,f); ps+=[st,cap]
    save("Funghi_Vuoto",ps)
def biome_lago():
    clear(); r=mat("M_Lago_Roccia",(0.08,0.11,0.13),0.25); save("Lago_Muro",cave_wall(r,41,0.3,1.1))
    clear(); r=mat("M_Lago_Roccia",(0.08,0.11,0.13),0.25); save("Lago_Pavimento",[rock_block(T,T,0.3,V((0,0,-0.15)),0.04,1.2,42,0.05,0.25,r)])
    clear(); br=mat("M_Campana_Bronzo",(0.35,0.25,0.12),0.35,1.0); ve=mat("M_Campana_Verde",(0.2,0.35,0.3),0.6)
    prof=[(0.0,0.04),(0.1,0.06),(0.15,0.25),(0.4,0.3),(0.75,0.36),(0.9,0.5),(0.95,0.52),(1.0,0.5)]
    me=bpy.data.meshes.new("bell"); bm=bmesh.new(); rings=[]
    for z,r0 in prof: rings.append([bm.verts.new((math.cos(k/24*TAU)*r0*1.2,math.sin(k/24*TAU)*r0*1.2,1.4-z*1.2)) for k in range(24)])
    for i in range(len(rings)-1):
        for k in range(24): bm.faces.new([rings[i][k],rings[i][(k+1)%24],rings[i+1][(k+1)%24],rings[i+1][k]])
    bm.to_mesh(me); bm.free(); b=bpy.data.objects.new("bell",me); bpy.context.collection.objects.link(b); s=b.modifiers.new("s",'SOLIDIFY'); s.thickness=0.04; applyall(b)
    b.rotation_euler=(0.5,0.2,0); setmat(b,br); b.data.materials.append(ve)
    for p in b.data.polygons:
        if noise.noise(p.center*4)>0.2: p.material_index=1
    save("Campana_Annegata",[b])
    clear(); st=mat("M_Ponte_Pietra",(0.18,0.2,0.2),0.6); save("Ponte_Rotto",arch(st,44))
def biome_caldera():
    clear(); ic=mat("M_Ghiaccio",(0.65,0.82,0.95),0.05); save("Caldera_Muro",cave_wall(ic,51,0.3,0.7))
    clear(); ic=mat("M_Ghiaccio",(0.65,0.82,0.95),0.05); save("Caldera_Pavimento",[rock_block(T,T,0.3,V((0,0,-0.15)),0.03,0.8,52,0.05,0.25,ic)])
    clear(); ic=mat("M_Ghiaccio_Guglia",(0.75,0.9,1),0.05,0,(0.1,0.25,0.45)); rng=random.Random(53); ps=[]
    for k in range(9): a=rng.uniform(0,TAU); r0=rng.uniform(0,0.6); h=rng.uniform(1.2,4.0); c=V((math.cos(a)*r0,math.sin(a)*r0,0)); ps.append(props._cone(c,c+V((rng.uniform(-0.3,0.3),rng.uniform(-0.3,0.3),h)),rng.uniform(0.15,0.4),0,6))
    for p in ps: setmat(p,ic)
    save("Guglia_Ghiaccio",ps)
    clear(); fi=mat("M_Fuoco_Freddo",(0.4,0.85,1),0.3,0,(0.3,0.8,1.0)); rng=random.Random(54); ps=[]
    for k in range(12):
        p=V((rng.uniform(-0.6,0.6),rng.uniform(-0.6,0.6),0)); f=prim("cone",radius1=rng.uniform(0.08,0.2),depth=rng.uniform(0.4,1.2),vertices=8,location=p+V((0,0,0.3))); setmat(f,fi); ps.append(f)
    save("Fuoco_Freddo_Fiamme",ps)
def biome_mare():
    clear(); co=mat("M_Corallo_Roccia",(0.35,0.25,0.3),0.7); cr=mat("M_Corallo",(0.85,0.35,0.3),0.5); p=cave_wall(co,61,0.3,1.0); rng=random.Random(62)
    for _ in range(20):
        c=V((rng.uniform(-1.2,1.2),-0.35,rng.uniform(0.2,4.4))); bd=Body("cor",res=0.02,thr=0.5)
        for i in range(8): t=i/7; bd.ball(c+V((math.sin(t*4)*0.05,-0.15*t,0.3*t)),0.04*(1-0.5*t))
        o=bd.bake(voxel=0.02,ratio=0.4); setmat(o,cr); p.append(o)
    save("Mare_Muro",p)
    clear(); w=mat("M_Relitto_Legno",(0.2,0.15,0.1),0.85); ps=[]   # scafo di galeone appeso
    for k in range(12):
        a=math.pi*(k/11); c=V((0,(k-5.5)*0.5,0)); rib=prim("torus",major_radius=1.6-abs(k-5.5)*0.15,minor_radius=0.07,location=c,rotation=(math.pi/2,0,0)); applyall(rib)
        bm=bmesh.new(); bm.from_mesh(rib.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>0.3],context='VERTS'); bm.to_mesh(rib.data); bm.free(); setmat(rib,w); ps.append(rib)
    keel=props._box(V((0,0,-1.55)),(0.15,6.2,0.15)); setmat(keel,w); ps.append(keel)
    mast=props._cyl(V((0,0.5,-1.5)),V((0,0.5,-6.5)),0.12); setmat(mast,w); ps.append(mast)
    save("Relitto_Appeso",ps)
def biome_pietra():
    clear(); ba=mat("M_Basalto",(0.12,0.12,0.13),0.7); ps=[]; rng=random.Random(71)
    for i in range(7):
        x=-T/2+0.2+i*0.37; h=H*rng.uniform(0.85,1.05); c=prim("cylinder",radius=0.22,depth=h,vertices=6,location=(x,rng.uniform(-0.08,0.08),h/2)); setmat(c,ba); ps.append(c)
    save("Pietra_Muro",ps)
    clear(); ba=mat("M_Basalto",(0.12,0.12,0.13),0.7); ps=[]
    for i in range(5):
        for j in range(5):
            c=prim("cylinder",radius=0.3,depth=0.3,vertices=6,location=(-1.04+i*0.52+(j%2)*0.26,-1.04+j*0.45,-0.15+random.uniform(-0.03,0.03))); setmat(c,ba); ps.append(c)
    save("Pietra_Pavimento",ps)
def biome_sole():
    clear(); ob=mat("M_Ossidiana",(0.01,0.01,0.015),0.05); save("Sole_Muro",[rock_block(T,0.8,H,V((0,0.1,H/2)),0.12,0.6,81,0.06,0.3,ob)])
    clear(); mb=mat("M_Marmo_Abbagliante",(0.95,0.94,0.9),0.2,0,(0.25,0.25,0.22)); save("Sole_Pavimento",flag_floor(mb,82,4,0.01))
def biome_tempo():
    clear(); ce=mat("M_Cenere_Pietra",(0.42,0.39,0.36),0.9); br=mat("M_Ottone",(0.6,0.45,0.2),0.3,1); p=masonry_wall(ce,seed=91)
    for k in range(3):   # ingranaggi incastrati nel muro
        g=prim("cylinder",radius=0.35+0.15*k,depth=0.08,vertices=40,location=(-0.8+k*0.8,-0.32,1.0+k*1.2),rotation=(math.pi/2,0,0)); applyall(g)
        bm=bmesh.new(); bm.from_mesh(g.data)
        for v in bm.verts:
            a=math.atan2(v.co.z-(1.0+k*1.2),v.co.x-(-0.8+k*0.8)); r=V((v.co.x-(-0.8+k*0.8),0,v.co.z-(1.0+k*1.2))).length
            if r>0.2: s=1+0.12*(1 if math.sin(a*20)>0 else 0); v.co.x=(-0.8+k*0.8)+(v.co.x-(-0.8+k*0.8))*s; v.co.z=(1.0+k*1.2)+(v.co.z-(1.0+k*1.2))*s
        bm.to_mesh(g.data); bm.free(); setmat(g,br); p.append(g)
    save("Tempo_Muro",p)
    clear(); gl=mat("M_Vetro",(0.8,0.9,0.95),0.05); sa=mat("M_Sabbia_Tempo",(0.85,0.75,0.5),0.8); br=mat("M_Ottone",(0.6,0.45,0.2),0.3,1)
    me=bpy.data.meshes.new("hg"); bm=bmesh.new(); rings=[]
    for i in range(21):
        t=i/20; z=t*1.6; r=0.05+0.4*abs(math.sin(t*math.pi))**0.5*(1 if abs(t-0.5)>0.03 else 0.1)
        rings.append([bm.verts.new((math.cos(k/20*TAU)*r,math.sin(k/20*TAU)*r,z+0.1)) for k in range(20)])
    for i in range(20):
        for k in range(20): bm.faces.new([rings[i][k],rings[i][(k+1)%20],rings[i+1][(k+1)%20],rings[i+1][k]])
    bm.to_mesh(me); bm.free(); g=bpy.data.objects.new("hg",me); bpy.context.collection.objects.link(g); setmat(g,gl)
    s=prim("cone",radius1=0.32,depth=0.4,location=(0,0,1.35),vertices=20); s.rotation_euler=(math.pi,0,0); setmat(s,sa)
    ps=[g,s]
    for z in(0.05,1.75): d=props._cyl(V((0,0,z-0.05)),V((0,0,z+0.05)),0.5,24); setmat(d,br); ps.append(d)
    for k in range(4): a=k/4*TAU+0.4; ps.append(props._cyl(V((math.cos(a)*0.45,math.sin(a)*0.45,0.05)),V((math.cos(a)*0.45,math.sin(a)*0.45,1.75)),0.03)); setmat(ps[-1],br)
    save("Clessidra",ps)
def biome_ventre():
    clear(); fl=mat("M_Ventre_Carne",(0.45,0.15,0.17),0.35); ve=mat("M_Ventre_Vene",(0.25,0.05,0.12),0.3)
    o=rock_block(T,0.9,H,V((0,0.1,H/2)),0.25,1.3,101,0.06,0.3,fl); o.data.materials.append(ve)
    for p in o.data.polygons:
        if abs(noise.noise(p.center*3.5))<0.05: p.material_index=1
    save("Ventre_Muro",[o])
    clear(); fl=mat("M_Ventre_Carne",(0.45,0.15,0.17),0.35); save("Ventre_Pavimento",[rock_block(T,T,0.3,V((0,0,-0.15)),0.08,1.2,102,0.05,0.25,fl)])
    clear(); bo=mat("M_Costola",(0.82,0.77,0.65),0.5); ps=[]
    for sx in(-1,1):
        cv=bpy.data.curves.new("rib",'CURVE'); cv.dimensions='3D'; sp=cv.splines.new('POLY'); pts=[V((sx*1.3,0,0)),V((sx*1.35,0,1.5)),V((sx*1.1,0,3.2)),V((sx*0.5,0,4.3)),V((0,0,4.5))]; sp.points.add(len(pts)-1)
        for k,q in enumerate(pts): sp.points[k].co=(*q,1)
        cv.bevel_depth=0.14; cv.bevel_resolution=4; ob=bpy.data.objects.new("rib",cv); bpy.context.collection.objects.link(ob); active(ob); bpy.ops.object.convert(target='MESH'); setmat(ob,bo); ps.append(ob)
    save("Ventre_Costola_Arco",ps)
# ============================================== PEZZI COMUNI
def common():
    clear(); w=mat("M_Porta_Legno",(0.2,0.13,0.07),0.8); ir=mat("M_Porta_Ferro",(0.15,0.14,0.13),0.45,0.9); ps=[]
    for k in range(5): ps.append(props._box(V((-0.8+k*0.4,0,1.5)),(0.38,0.12,3.0),bev=0.05))
    for p in ps: setmat(p,w)
    for z in(0.5,1.5,2.5): b=props._box(V((0,-0.08,z)),(2.0,0.04,0.12)); setmat(b,ir); ps.append(b)
    for z in(0.5,1.5,2.5):
        for x in(-0.8,-0.4,0,0.4,0.8): r=prim("uv_sphere",radius=0.025,location=(x,-0.11,z),segments=8,ring_count=6); setmat(r,ir); ps.append(r)
    ring=prim("torus",major_radius=0.1,minor_radius=0.015,location=(0.6,-0.14,1.3),rotation=(math.pi/2,0,0)); setmat(ring,ir); ps.append(ring)
    fr=arch(mat("M_Porta_Pietra",(0.3,0.29,0.27),0.85),7); ps+=fr
    save("Porta_Ingresso",ps)
    clear(); st=mat("M_Scale_Pietra",(0.3,0.29,0.27),0.85); dk=mat("M_Buio",(0.0,0.0,0.0),1.0); ps=[]
    for k in range(10): ps.append(rock_block(1.8,0.38,0.22,V((0,k*0.36,-0.2*k-0.11)),0.01,3,k,0.03,0.3,st))
    hole=props._box(V((0,2.5,-1.5)),(2.2,2.0,2.2),bev=0); setmat(hole,dk); ps.append(hole)
    ps+=arch(st,8)
    save("Scale_Uscita",ps)
    # casse
    for nm,s,lux in(("Cassa_Piccola",0.7,False),("Cassa_Grande",1.2,True)):
        clear(); w=mat("M_Cassa_Legno",(0.28,0.17,0.08),0.75); ir=mat("M_Cassa_Ferro",(0.2,0.18,0.15),0.4,0.9); gd=mat("M_Cassa_Oro",(0.9,0.7,0.25),0.25,1.0)
        body=props._box(V((0,0,0.25*s)),(s,0.6*s,0.5*s),bev=0.05); setmat(body,w)
        lid=prim("cylinder",radius=0.3*s,depth=s,vertices=24,location=(0,0,0),rotation=(0,math.pi/2,0)); applyall(lid)
        bm=bmesh.new(); bm.from_mesh(lid.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-0.001],context='VERTS'); bm.to_mesh(lid.data); bm.free(); lid.scale=(1,1,0.6); applyall(lid); lid.location=(0,0,0.5*s); setmat(lid,w)
        ps=[body,lid]
        for x in(-0.35*s,0.35*s):
            bd=prim("torus",major_radius=0.33*s,minor_radius=0.02*s,major_segments=32,minor_segments=6,location=(0,0,0),rotation=(0,math.pi/2,0)); bd.scale=(1,1.0,1.15); applyall(bd); bd.location=(x,0,0.4*s); setmat(bd,gd if lux else ir); ps.append(bd)
        lk=props._box(V((0,-0.31*s,0.45*s)),(0.1*s,0.03*s,0.12*s)); setmat(lk,gd if lux else ir); ps.append(lk)
        save(nm,ps)
    clear(); ir=mat("M_Torcia_Ferro",(0.15,0.13,0.12),0.5,0.9); wd=mat("M_Torcia_Legno",(0.25,0.15,0.08),0.8); fi=mat("M_Torcia_Fuoco",(1,0.55,0.15),0.5,0,(1,0.55,0.15))
    ps=[props._box(V((0,0.05,2.0)),(0.15,0.04,0.3)),props._cyl(V((0,0.03,2.0)),V((0,-0.2,2.25)),0.02)]
    for p in ps: setmat(p,ir)
    t=props._cyl(V((0,-0.16,2.1)),V((0,-0.28,2.55)),0.035); setmat(t,wd); ps.append(t)
    f=prim("cone",radius1=0.07,depth=0.3,location=(0,-0.29,2.7),vertices=10); setmat(f,fi); ps.append(f)
    save("Torcia_Muro",ps)
    clear(); st=mat("M_Falo_Pietre",(0.3,0.29,0.27),0.85); wd=mat("M_Falo_Legna",(0.18,0.1,0.05),0.85); fi=mat("M_Falo_Fuoco",(1,0.5,0.1),0.5,0,(1,0.5,0.1)); ps=[]
    for k in range(10): a=k/10*TAU; ps.append(rock_block(0.22,0.2,0.16,V((math.cos(a)*0.55,math.sin(a)*0.55,0.08)),0.02,6,k,0.02,0.3,st))
    for k in range(5): a=k/5*TAU; l=props._cyl(V((math.cos(a)*0.4,math.sin(a)*0.4,0.05)),V((0,0,0.5)),0.05); setmat(l,wd); ps.append(l)
    for k in range(6): f=prim("cone",radius1=0.12,depth=0.55,location=(math.cos(k)*0.08,math.sin(k)*0.08,0.45),vertices=10); setmat(f,fi); ps.append(f)
    bed=props._box(V((1.2,0.3,0.06)),(0.7,1.8,0.12)); setmat(bed,mat("M_Giaciglio",(0.35,0.28,0.2),0.95)); ps.append(bed)
    save("Falo_Bivacco",ps)
    clear(); ir=mat("M_Cancello_Ferro",(0.12,0.11,0.1),0.45,0.95); ru=mat("M_Rune_Boss",(0.9,0.2,0.1),0.4,0,(1,0.2,0.08)); ps=[]
    for k in range(9): ps.append(props._cyl(V((-1.6+k*0.4,0,0)),V((-1.6+k*0.4,0,4.0)),0.05)); setmat(ps[-1],ir); sp=props._cone(V((-1.6+k*0.4,0,4.0)),V((-1.6+k*0.4,0,4.4)),0.07,0,6); setmat(sp,ir); ps.append(sp)
    for z in(1.0,2.6): b=props._box(V((0,0,z)),(3.5,0.08,0.12)); setmat(b,ir); ps.append(b)
    for k in range(6): r=props._box(V((-1.4+k*0.56,-0.07,1.8)),(0.08,0.02,0.3),bev=0); setmat(r,ru); ps.append(r)
    ps+=arch(mat("M_Porta_Pietra",(0.3,0.29,0.27),0.85),9)
    save("Cancello_Boss",ps)
JOBS={"sale":biome_sale,"bosco":biome_bosco,"lago":biome_lago,"caldera":biome_caldera,"mare":biome_mare,"pietra":biome_pietra,"sole":biome_sole,"tempo":biome_tempo,"ventre":biome_ventre,"comuni":common}
if __name__=="__main__":
    for k in (sys.argv[1:] or JOBS.keys()):
        try: JOBS[k]()
        except Exception as e:
            import traceback; print("FAIL",k,e); traceback.print_exc()
