"""ARMI di La Gola: una mesh per ogni arma dell'albero evolutivo (31). Impugnatura all'origine, arma lungo +Z (socket hand_r)."""
import sys; sys.path.insert(0,'./bl')
from common import *
from mathutils import noise
import props
OUTW=OUT+"/Weapons"; os.makedirs(OUTW,exist_ok=True); TAU=2*math.pi
M={}
def mm(k,col,r=0.5,met=0.0,em=None):
    if k not in M or M[k].name not in bpy.data.materials: M[k]=mat("M_W_"+k,col,r,met,em)
    return M[k]
def steel(): return mm("acciaio",(0.62,0.62,0.64),0.28,1.0)
def dark(): return mm("ferro_scuro",(0.18,0.18,0.19),0.4,1.0)
def gold(): return mm("oro",(0.9,0.68,0.25),0.25,1.0)
def leather(): return mm("cuoio",(0.22,0.12,0.06),0.7)
def wood(): return mm("legno",(0.32,0.2,0.1),0.75)
def bone(): return mm("osso",(0.85,0.8,0.68),0.5)
def ember(): return mm("brace",(1,0.3,0.03),0.4,0,(1,0.35,0.04))
def frost(): return mm("brina",(0.7,0.88,1),0.1,0,(0.25,0.5,0.9))
def salt(): return mm("sale",(0.95,0.95,0.98),0.3,0,(0.8,0.8,0.9))
def holy(): return mm("sacro",(1,0.95,0.7),0.3,0,(1,0.9,0.5))
def void(): return mm("vuoto",(0.35,0.05,0.5),0.3,0,(0.6,0.1,0.9))
def thunder(): return mm("tuono",(0.5,0.8,1),0.2,0,(0.5,0.8,1))
def green(): return mm("vita",(0.3,0.8,0.25),0.4,0,(0.2,0.7,0.15))
def blade(L=0.85, W=0.05, T=0.008, curve=0.0, wavy=0.0, cleaver=0.0, tipcut=0.18, fuller=True, m=None):
    """lama: sezione a diamante, rastremata, eventualmente curva/ondulata/mannaia"""
    me=bpy.data.meshes.new("bl"); bm=bmesh.new(); N=40; rows=[]
    for i in range(N+1):
        t=i/N; z=0.12+L*t
        w=W*(1+cleaver*t*1.6)*(1 if t<1-tipcut else max(0.02,(1-t)/tipcut))
        if wavy: w*=1+0.35*wavy*math.sin(t*18)
        x0=curve*L*(t**2)
        th=T*(1-0.6*t)
        ring=[bm.verts.new((x0+w,0,z)),bm.verts.new((x0,th,z)),bm.verts.new((x0-w*(1-cleaver*0.6),0,z)),bm.verts.new((x0,-th,z))]
        rows.append(ring)
    for i in range(N):
        for k in range(4): bm.faces.new([rows[i][k],rows[i][(k+1)%4],rows[i+1][(k+1)%4],rows[i+1][k]])
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("bl",me); bpy.context.collection.objects.link(o)
    setmat(o,m or steel()); return o
def hilt(guard=0.2, gm=None, grip=0.2, pommel="sphere", gstyle="bar"):
    ps=[]
    if gstyle=="bar": g=props._box(V((0,0,0.1)),(guard,0.035,0.025))
    elif gstyle=="wing":
        g=prim("torus",major_radius=guard*0.5,minor_radius=0.014,location=(0,0,0.1)); g.scale=(1,0.5,0.35); applyall(g)
    else: g=props._box(V((0,0,0.1)),(guard*0.6,0.05,0.04))
    setmat(g,gm or dark()); ps.append(g)
    gr=props._cyl(V((0,0,-grip+0.08)),V((0,0,0.09)),0.017,12); setmat(gr,leather()); ps.append(gr)
    for k in range(6): r=prim("torus",major_radius=0.018,minor_radius=0.003,location=(0,0,-grip+0.1+k*grip/6.5)); applyall(r); setmat(r,leather()); ps.append(r)
    pm=prim("uv_sphere",radius=0.028,location=(0,0,-grip+0.06),segments=16,ring_count=8) if pommel=="sphere" else props._box(V((0,0,-grip+0.06)),(0.04,0.04,0.05))
    setmat(pm,gm or dark()); ps.append(pm); return ps
def deco_cracks(o, m, freq=6, th=0.12, seed=0):
    """crepe emissive (brace/sale/vuoto) sulla lama: assegna facce per rumore"""
    o.data.materials.append(m); idx=len(o.data.materials)-1
    if not o.get("subdiv"):   # suddividi una sola volta (le crepe vengono più nitide, non a scalini)
        ss=o.modifiers.new("s","SUBSURF"); ss.levels=3; ss.subdivision_type="SIMPLE"; applyall(o); o["subdiv"]=1
    for p in o.data.polygons:
        if abs(noise.noise(p.center*freq*3.0+V((seed,0,0))))<th*0.55: p.material_index=idx   # vene sottili
def crystals(n, zr, m, r=0.02, seed=1, spread=0.05):
    rng=random.Random(seed); out=[]
    for _ in range(n):
        z=rng.uniform(*zr); p=V((rng.uniform(-spread,spread),rng.uniform(-0.01,0.01),z))
        c=props._cone(p,p+V((rng.uniform(-0.05,0.05),rng.uniform(-0.03,0.03),rng.uniform(0.02,0.07))),r*rng.uniform(0.6,1.2),0,5); setmat(c,m); out.append(c)
    return out
def export(name, parts):
    o=join(parts); o.name="SM_W_"+name; bpy.ops.object.shade_smooth()
    export_static(o,f"{OUTW}/SM_W_{name}.fbx"); print("W",name,len(o.data.polygons),flush=True)
def fresh(): clear(); M.clear()
# ======================= SPADE =======================
def S_Spada_Corta(): fresh(); export("Spada_Corta",[blade(0.62,0.042)]+hilt(0.17))
def S_Lama_di_Brace():
    fresh(); b=blade(0.78,0.048,m=dark()); deco_cracks(b,ember(),7,0.1,1); export("Lama_di_Brace",[b]+hilt(0.2,gstyle="block")+crystals(4,(0.15,0.3),ember(),0.012,3,0.03))
def S_Filo_dInverno():
    fresh(); b=blade(0.85,0.036,m=mm("acc_freddo",(0.75,0.85,0.95),0.15,1.0)); deco_cracks(b,frost(),5,0.06,2); export("Filo_dInverno",[b]+hilt(0.22,gm=mm("arg",(0.8,0.85,0.9),0.2,1),gstyle="wing")+crystals(8,(0.08,0.2),frost(),0.015,4))
def S_Lama_del_Sale():
    fresh(); b=blade(0.8,0.045,m=mm("nero",(0.06,0.06,0.07),0.3,1.0)); deco_cracks(b,salt(),9,0.05,5); export("Lama_del_Sale",[b]+hilt(0.2,gm=salt())+crystals(5,(0.14,0.5),salt(),0.01,6,0.02))
def S_Mannaia_del_Cacciatore():
    fresh(); b=blade(0.72,0.05,T=0.012,cleaver=1.0,tipcut=0.08,m=dark()); fur=prim("torus",major_radius=0.03,minor_radius=0.018,location=(0,0,-0.02)); setmat(fur,mm("pelo",(0.3,0.22,0.15),1.0))
    export("Mannaia_del_Cacciatore",[b,fur]+hilt(0.22,grip=0.28,pommel="box",gstyle="block"))
def S_Lingua_di_Surtr():
    fresh(); b=blade(0.95,0.055,wavy=1.0,m=mm("ossidiana",(0.03,0.02,0.02),0.2,0.6)); deco_cracks(b,ember(),4,0.18,7); export("Lingua_di_Surtr",[b]+hilt(0.24,gm=ember(),gstyle="wing")+crystals(10,(0.3,0.95),ember(),0.014,8,0.06))
def S_Zanna_di_Yuki():
    fresh(); b=blade(1.0,0.028,curve=0.12,m=mm("acc_freddo",(0.85,0.9,1),0.1,1)); deco_cracks(b,frost(),3,0.08,9); export("Zanna_di_Yuki",[b]+hilt(0.08,gm=mm("arg",(0.85,0.88,0.95),0.2,1),grip=0.3,gstyle="block"))
def S_Spada_dei_Nomi():
    fresh(); b=blade(0.9,0.05,m=steel()); deco_cracks(b,holy(),12,0.04,10); export("Spada_dei_Nomi",[b]+hilt(0.28,gm=gold(),gstyle="wing")+crystals(3,(0.1,0.13),holy(),0.02,11,0.01))
def S_Giudizio_delle_Bestie():
    fresh(); b=blade(0.95,0.06,T=0.014,cleaver=0.7,m=dark()); deco_cracks(b,ember(),6,0.08,12)
    tf=[props._cone(V((0.05,0,0.25+k*0.12)),V((0.11,0,0.3+k*0.12)),0.012,0,5) for k in range(5)]
    for t in tf: setmat(t,bone())
    export("Giudizio_delle_Bestie",[b]+tf+hilt(0.3,gm=bone(),grip=0.3,gstyle="block"))
def S_Lama_del_Patto():
    fresh(); b=blade(1.05,0.05,wavy=0.3,m=bone()); deco_cracks(b,gold(),10,0.06,13); deco_cracks(b,void(),3,0.05,14)
    ey=prim("uv_sphere",radius=0.03,location=(0,0,0.1),segments=16,ring_count=8); setmat(ey,void())
    export("Lama_del_Patto",[b,ey]+hilt(0.32,gm=gold(),gstyle="wing")+crystals(6,(0.2,0.9),void(),0.012,15,0.06))
# ======================= MAZZE E MARTELLI =======================
def shaft(L=0.75, m=None):
    s=props._cyl(V((0,0,-0.15)),V((0,0,L)),0.02,12); setmat(s,m or wood()); g=props._cyl(V((0,0,-0.15)),V((0,0,0.12)),0.023,12); setmat(g,leather()); return [s,g]
def flanged(z, r=0.07, n=7, m=None):
    ps=[]
    core=prim("uv_sphere",radius=r*0.6,location=(0,0,z),segments=16,ring_count=8); setmat(core,m or dark()); ps.append(core)
    for k in range(n):
        a=k/n*TAU; f=props._box(V((math.cos(a)*r*0.6,math.sin(a)*r*0.6,z)),(r*0.9,0.012,r*1.8),rot=(0,0,a)); setmat(f,m or dark()); ps.append(f)
    return ps
def hammer_head(z, w=0.24, h=0.12, d=0.12, m=None):
    b=props._box(V((0,0,z)),(w,d,h),bev=0.12); setmat(b,m or dark()); return [b]
def S_Mazza_di_Ferro(): fresh(); export("Mazza_di_Ferro",shaft()+flanged(0.72))
def S_Mazza_del_Giudizio():
    fresh(); p=shaft(m=mm("arg",(0.8,0.8,0.82),0.25,1))+flanged(0.74,0.08,8,mm("arg",(0.8,0.8,0.82),0.25,1))
    for k in range(4): w=prim("cylinder",radius=0.025,depth=0.01,location=(math.cos(k*1.57)*0.06,math.sin(k*1.57)*0.06,0.6),rotation=(math.pi/2,0,k*1.57)); setmat(w,mm("cera",(0.6,0.05,0.05),0.6)); p.append(w)
    c=props._cyl(V((0,0,0.84)),V((0,0,0.93)),0.012); setmat(c,mm("candela",(0.95,0.92,0.8),0.6)); fl=prim("uv_sphere",radius=0.012,location=(0,0,0.95),segments=8,ring_count=6); fl.scale=(1,1,2); setmat(fl,holy())
    export("Mazza_del_Giudizio",p+[c,fl])
def S_Martello_di_Vorrmund():
    fresh(); p=shaft(0.8,dark())+hammer_head(0.82,0.26,0.13,0.13,dark())
    for sx in(1,-1):
        for k in range(3): r=props._box(V((sx*0.06*k/2+sx*0.02,-0.066,0.82)),(0.012,0.004,0.08),bev=0); setmat(r,thunder()); p.append(r)
    export("Martello_di_Vorrmund",p)
def S_Clava_dOsso(): fresh(); p=props.bone_club(V((0,0,0)),0.85,bone(),dark()); export("Clava_dOsso",[p])
def S_Martello_del_Concilio():
    fresh(); a=mm("arg",(0.85,0.85,0.88),0.2,1); p=shaft(0.9,a)+hammer_head(0.92,0.3,0.15,0.15,a)
    cr=props._box(V((0,-0.08,0.92)),(0.02,0.005,0.11),bev=0); cr2=props._box(V((0,-0.08,0.94)),(0.07,0.005,0.02),bev=0)
    for x in(cr,cr2): setmat(x,holy()); p.append(x)
    export("Martello_del_Concilio",p)
def S_Maglio_della_Caldera():
    fresh(); p=shaft(0.95,dark())+hammer_head(1.0,0.34,0.18,0.18,mm("ghiaccio",(0.7,0.85,0.95),0.05,0))+crystals(10,(0.95,1.08),frost(),0.03,21,0.17)
    export("Maglio_della_Caldera",p)
def S_Baluardo_del_Patto():
    fresh(); p=shaft(1.0,bone())+hammer_head(1.02,0.36,0.2,0.18,gold())+crystals(8,(1.0,1.12),void(),0.025,22,0.18)
    ey=prim("uv_sphere",radius=0.04,location=(0,-0.09,1.02),segments=16,ring_count=8); setmat(ey,void()); p.append(ey); export("Baluardo_del_Patto",p)
# ======================= ARCHI =======================
def bow(L=1.3, curve=0.18, recurve=0.0, m=None, extra=None, string=True):
    pts=[]; N=24
    for i in range(N+1):
        t=i/N*2-1; z=t*L/2; y=-curve*(1-t*t) + recurve*max(0,abs(t)-0.75)*4*0.05
        pts.append(V((0,y,z)))
    cv=bpy.data.curves.new("bow",'CURVE'); cv.dimensions='3D'; sp=cv.splines.new('POLY'); sp.points.add(len(pts)-1)
    for k,q in enumerate(pts): sp.points[k].co=(*q,1); sp.points[k].radius=1.0-0.6*abs(k/N*2-1)
    cv.bevel_depth=0.016; cv.bevel_resolution=3; ob=bpy.data.objects.new("bow",cv); bpy.context.collection.objects.link(ob); active(ob); bpy.ops.object.convert(target='MESH'); setmat(ob,m or wood())
    ps=[ob]
    g=props._cyl(V((0,-curve,-0.08)),V((0,-curve,0.08)),0.024,12); setmat(g,leather()); ps.append(g)
    if string: s=props._cyl(pts[0],pts[-1],0.002,6); setmat(s,mm("corda",(0.85,0.82,0.7),0.8)); ps.append(s)
    return ps,pts
def S_Arco_Corto(): fresh(); p,_=bow(1.1,0.14); export("Arco_Corto",p)
def S_Arco_della_Nebbia(): fresh(); p,pts=bow(1.3,0.16,0.4,mm("nebbia",(0.75,0.8,0.85),0.2,0,(0.3,0.35,0.45))); export("Arco_della_Nebbia",p)
def S_Arco_di_Spine():
    fresh(); p,pts=bow(1.25,0.17,0.2,mm("rovo",(0.2,0.14,0.08),0.8))
    for i in range(2,len(pts)-2,2):
        for s in(1,-1): t=props._cone(pts[i],pts[i]+V((s*0.04,-0.02,0.02)),0.008,0,5); setmat(t,mm("spina",(0.35,0.08,0.05),0.5)); p.append(t)
    export("Arco_di_Spine",p)
def S_Arco_del_Tuono():
    fresh(); p,pts=bow(1.3,0.17,0.2,dark())
    for i in range(3,len(pts)-3,3): t=prim("torus",major_radius=0.024,minor_radius=0.005,location=pts[i]); applyall(t); setmat(t,mm("rame",(0.85,0.45,0.25),0.3,1)); p.append(t)
    p+=crystals(4,(-0.05,0.05),thunder(),0.01,31,0.02); export("Arco_del_Tuono",p)
def S_Arco_di_Nerys():
    fresh(); p,pts=bow(1.45,0.22,1.0,mm("elfico",(0.9,0.88,0.82),0.3,0.3))
    for i in (4,len(pts)-5): l=prim("uv_sphere",radius=0.04,location=pts[i]+V((0,0.02,0)),segments=12,ring_count=6); l.scale=(0.2,1,0.5); applyall(l); setmat(l,holy()); p.append(l)
    export("Arco_di_Nerys",p)
def S_Arco_del_Leshy():
    fresh(); p,pts=bow(1.4,0.2,0.3,wood())
    rng=random.Random(5)
    for i in range(1,len(pts)-1,2): l=prim("uv_sphere",radius=0.03,location=pts[i]+V((rng.uniform(-0.03,0.03),-0.01,0)),segments=8,ring_count=6); l.scale=(1,0.25,0.6); applyall(l); setmat(l,green()); p.append(l)
    export("Arco_del_Leshy",p)
def S_Arco_del_Patto():
    fresh(); p,pts=bow(1.5,0.22,0.8,bone()); p+=crystals(6,(-0.6,0.6),void(),0.012,41,0.01)
    ey=prim("uv_sphere",radius=0.035,location=(0,-0.25,0.12),segments=16,ring_count=8); setmat(ey,gold()); p.append(ey); export("Arco_del_Patto",p)
# ======================= ARMI DA FUOCO RUNICHE =======================
def gun(L=0.9, bore=0.022, stock=True, bell=0.0, body_m=None, barrel_m=None, rune_m=None):
    ps=[]
    b=props._cyl(V((0,0,0.05)),V((0,0,0.05+L)),bore,16); setmat(b,barrel_m or dark()); ps.append(b)
    if bell: bl=props._cone(V((0,0,0.05+L-0.12)),V((0,0,0.05+L+0.06)),bore,bore*bell,16); setmat(bl,barrel_m or dark()); ps.append(bl)
    for k in range(3): r=prim("torus",major_radius=bore*1.15,minor_radius=0.004,location=(0,0,0.15+k*L*0.3)); applyall(r); setmat(r,gold()); ps.append(r)
    w=props._box(V((0,0.025,0.05+L*0.35)),(0.03,0.035,L*0.65)); setmat(w,body_m or wood()); ps.append(w)
    lk=props._box(V((0.022,0.01,0.12)),(0.015,0.05,0.07)); setmat(lk,dark()); ps.append(lk)
    hm=props._cone(V((0.025,0.02,0.16)),V((0.025,0.0,0.22)),0.01,0.004,6); setmat(hm,dark()); ps.append(hm)
    if stock: s=props._box(V((0,0.06,-0.12)),(0.035,0.09,0.32),rot=(0.35,0,0)); setmat(s,body_m or wood()); ps.append(s)
    else: g=props._box(V((0,0.06,-0.04)),(0.032,0.05,0.14),rot=(0.45,0,0)); setmat(g,body_m or wood()); ps.append(g)
    if rune_m:
        for k in range(5): r=props._box(V((0,-bore-0.001,0.2+k*L*0.15)),(0.012,0.003,0.03),bev=0); setmat(r,rune_m); ps.append(r)
    return ps
def S_Archibugio_Runico(): fresh(); export("Archibugio_Runico",gun(0.95,rune_m=thunder()))
def S_Canna_del_Fulmine(): fresh(); p=gun(1.05,rune_m=thunder())+crystals(6,(0.6,1.0),thunder(),0.008,51,0.03); export("Canna_del_Fulmine",p)
def S_Rosa_di_Fata():
    fresh(); p=gun(0.35,0.016,stock=False,body_m=mm("madreperla",(0.9,0.85,0.88),0.3),barrel_m=mm("arg",(0.85,0.85,0.9),0.2,1),rune_m=mm("polvere",(1,0.7,0.9),0.3,0,(1,0.6,0.9)))
    for k in range(5): pt=prim("uv_sphere",radius=0.018,location=(math.cos(k*1.25)*0.025,math.sin(k*1.25)*0.025,0.32),segments=8,ring_count=6); pt.scale=(1,0.4,1); applyall(pt); setmat(pt,mm("petalo",(0.8,0.15,0.3),0.5)); p.append(pt)
    export("Rosa_di_Fata",p)
def S_Bocca_di_Brace(): fresh(); p=gun(0.75,0.03,bell=2.6,rune_m=ember())+crystals(5,(0.7,0.85),ember(),0.01,61,0.04); export("Bocca_di_Brace",p)
def S_Tuono_di_Vorrmund(): fresh(); p=gun(1.15,0.026,bell=1.4,body_m=dark(),rune_m=thunder()); export("Tuono_di_Vorrmund",p)
def S_Canto_di_Nerys(): fresh(); p=gun(0.5,0.018,stock=False,body_m=mm("elfico",(0.9,0.88,0.82),0.3,0.3),barrel_m=gold(),rune_m=holy()); export("Canto_di_Nerys",p)
def S_Archibugio_del_Patto():
    fresh(); p=gun(1.2,0.028,bell=1.6,body_m=bone(),barrel_m=gold(),rune_m=void())
    ey=prim("uv_sphere",radius=0.03,location=(0,-0.04,0.15),segments=16,ring_count=8); setmat(ey,void()); p.append(ey); export("Archibugio_del_Patto",p)
# scudo dello scudiero
def S_Scudo():
    fresh(); s=props.shield(V((0,0,0)),0.4,wood(),dark(),normal=(0,-1,0)); export("Scudo",[s])
ALL=[v for k,v in sorted(globals().items()) if k.startswith("S_")]
if __name__=="__main__":
    for f in ALL:
        try: f()
        except Exception as e:
            import traceback; print("FAIL",f.__name__,e); traceback.print_exc()
