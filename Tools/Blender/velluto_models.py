"""IL VELLUTO e LA CASA DEL PECCATO — succubi, regine, cortigiane e il marito della missione.
Regola fissa: sensuali ma MAI porno. Niente nudo: corsetti, abiti, veli, rete. Tutte adulte.
Corpi: snelle o curvy leggere (un po' più di seno e glutei), pochissima pancia, nessuna grassa."""
import sys; sys.path.insert(0,'./bl')
from humanoid import *
import props, random, math
from monsters_v4 import _hair_long
from npcs import Hgt, zr, hair_short, hair_bun, braid, wings, M
from npcs import skirt as _skirt
def skirt(h, m, **kw):
    """gonna che segue il corpo: prende i pesi dalle ossa di fianchi e cosce (data transfer dal corpo) e li ammorbidisce.
    Legata rigida a un osso non va: nelle animazioni vere pelvis_root e spine05 ruotano di ~83 gradi (gonna a ombrello)."""
    o=_skirt(h, m, **kw)
    ob,_b=h.hard.pop()
    applyall(ob)
    mod=ob.modifiers.new("dt",'DATA_TRANSFER'); mod.object=h.mesh; mod.use_vert_data=True; mod.data_types_verts={'VGROUP_WEIGHTS'}
    mod.vert_mapping='POLYINTERP_NEAREST'; mod.layers_vgroup_select_src='ALL'; mod.layers_vgroup_select_dst='NAME'
    active(ob); bpy.ops.object.datalayout_transfer(modifier="dt"); bpy.ops.object.modifier_apply(modifier="dt")
    active(ob); bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
    for vg in ob.vertex_groups: ob.vertex_groups.active_index=vg.index; bpy.ops.object.vertex_group_smooth(group_select_mode='ACTIVE', factor=0.8, repeat=12)
    bpy.ops.object.mode_set(mode='OBJECT')
    try: bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    except Exception: pass
    a=ob.modifiers.new("Armature",'ARMATURE'); a.object=h.rig
    h.garments=list(getattr(h,"garments",[]))+[ob]
    return ob

# ---------------------------------------------------------------- colori nel nome del materiale
# In Unreal i materiali importati dall'FBX non espongono il colore come parametro: il gioco lo legge dal nome ("_cRRGGBB").
import creature as _cr
def _hex(col): return "".join("%02x" % max(0,min(255,int(round(c*255)))) for c in col[:3])
_mat_orig=_cr.Creature.mat
def _mat_col(self, key, col, rough=0.6, metal=0.0, emit=None):
    m=_mat_orig(self, key, col, rough, metal, emit); m.name=f"M_{self.name}_{key}_c{_hex(col)}"; return m
_cr.Creature.mat=_mat_col
_hum_init=Humanoid.__init__
def _hum_init_col(self, name, keys=None, scales=None, skin=(0.78,0.58,0.47), size=1.0, morphs_keep=False):
    _hum_init(self, name, keys, scales, skin, size, morphs_keep); self.mats["skin"].name=f"M_{name}_Pelle_c{_hex(skin)}"
Humanoid.__init__=_hum_init_col

# ---------------------------------------------------------------- pezzi comuni

def liscia(h, nomi=("Corsetto",), it=6):
    """liscia un po' i capi aderenti: il cuoio rigido non segue ogni forma del corpo"""
    import bmesh
    for g in getattr(h,"garments",[]):
        if not g or not any(g.name.startswith(n) for n in nomi) or g.data.shape_keys: continue
        me=g.data; bm=bmesh.new(); bm.from_mesh(me)
        inner=[v for v in bm.verts if not v.is_boundary]
        for _ in range(it): bmesh.ops.smooth_vert(bm,verts=inner,factor=0.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
        bm.normal_update()
        for v in inner: v.co+=v.normal*0.003
        bm.to_mesh(me); bm.free()

def ali_pipistrello(h, col=(0.05,0.03,0.05), k=1.0):
    """piccole ali da pipistrello chiuse sulla schiena"""
    sp=h.rig.data.bones["spine02"]; m=h.mat("ali",col,0.3); ps=[]; s=Hgt(h)/1.75*k
    for sx in (1,-1):
        root=sp.tail_local+V((sx*0.06*s,0.1*s,0.02*s))
        tip=root+V((sx*0.22*s,0.08*s,0.2*s)); low=root+V((sx*0.16*s,0.06*s,-0.18*s))
        import bmesh
        me=bpy.data.meshes.new("ala"); bm=bmesh.new()
        vs=[bm.verts.new(p) for p in (root,tip,root+V((sx*0.18*s,0.1*s,0.02*s)),low)]
        bm.faces.new(vs); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("ala",me); bpy.context.collection.objects.link(o)
        so=o.modifiers.new("s",'SOLIDIFY'); so.thickness=0.006; applyall(o)
        osso=props._cone(root,tip,0.008,0.003,6)
        ps+= [o,osso]
    o=join(ps); setmat(o,m); return h.part(o,"spine02")
def corna(h, col=(0.06,0.05,0.06), lun=0.11, curva=0.5):
    """due piccole corna che vanno all'indietro, attaccate alla testa"""
    hd=h.rig.data.bones["head"]; c=hd.head_local.lerp(hd.tail_local,0.78); L=h.blen("head"); ps=[]
    for sx in (1,-1):
        a=c+V((sx*0.045*L/0.2,-0.02*L/0.2,0.03*L/0.2)); mid=a+V((sx*0.02,0.05*curva,lun*0.6)); tip=mid+V((sx*0.01,0.07*curva,lun*0.35))
        ps.append(props._cone(a,mid,0.017,0.011,10)); ps.append(props._cone(mid,tip,0.011,0.0,10))
    o=join(ps); setmat(o,h.mat("corna",col,0.35,0.2)); return h.part(o,"head")

def frustino(h, col=(0.04,0.03,0.03)):
    """frustino nella mano destra: manico corto e corda che scende"""
    b=h.rig.data.bones.get("wrist.R") or h.rig.data.bones.get("hand_r") or h.rig.data.bones.get("lowerarm02.R") or h.rig.data.bones.get("lowerarm01.R")
    if b is None: return
    p=b.tail_local; ps=[props._cone(p+V((0,0,0.02)),p+V((0,0,-0.18)),0.012,0.01,8)]
    q=p+V((0,0,-0.18))
    for i in range(6): n=q+V((0.01*math.sin(i),0.015*i,-0.09)); ps.append(props._cone(q,n,0.006,0.005,6)); q=n
    o=join(ps); setmat(o,h.mat("frustino",col,0.4)); return h.part(o,b.name)

def collarino(h, m):
    nb=h.rig.data.bones.get("neck01") or h.rig.data.bones["head"]; c=nb.head_local.lerp(nb.tail_local,0.2)
    r=prim("torus",major_radius=0.062,minor_radius=0.008,location=c); r.scale=(1.0,0.9,1.0); r.data.materials.append(m); return h.part(r,nb.name)

def corona(h, m, punte=7, alta=0.07, gemma=None):
    hd=h.rig.data.bones["head"]; c=hd.head_local.lerp(hd.tail_local,0.86); L=h.blen("head"); R=0.095*L/0.2
    ps=[prim("torus",major_radius=R,minor_radius=0.008,location=c)]
    for k in range(punte):
        a=k/punte*TAU; base=c+V((math.cos(a)*R,math.sin(a)*R,0)); ps.append(props._cone(base,base+V((0,0,alta*(1.3 if k==0 else 1))),0.012,0.0,6))
    o=join(ps); setmat(o,m)
    h.part(o,"head")
    if gemma: g=prim("uv_sphere",radius=0.014,location=c+V((0,-R,0.02)),segments=12,ring_count=8); g.data.materials.append(gemma); h.part(g,"head")

def occhi(h, col):
    """occhi che brillano appena (viola o rossi): due piccole lenti emissive davanti agli occhi"""
    hd=h.rig.data.bones["head"]; c=hd.head_local.lerp(hd.tail_local,0.42); L=h.blen("head"); m=h.mat("occhi",col,0.2,0,tuple(x*2.2 for x in col))
    for sx in (1,-1):
        s=prim("uv_sphere",radius=0.0075*L/0.2,location=c+V((sx*0.032*L/0.2,-0.088*L/0.2,0.006)),segments=10,ring_count=6); s.data.materials.append(m); h.part(s,"head")

def capelli_metallici(h, col, stile="lunghi", lun=0.9):
    """capelli dai colori accesissimi e metallizzati (metallic alto + un filo di emissivo)"""
    em=tuple(c*0.25 for c in col)
    if stile=="corti": o=hair_short(h,col,1.15)
    elif stile=="raccolti": o=hair_bun(h,col)
    elif stile=="caschetto": o=_hair_long(h,col,length=0.28,n=13,spread=2.8)
    else: o=_hair_long(h,col,length=lun,n=13,spread=2.6)
    m=h.mat("capelli_met",col,0.22,0.9,em)
    for obj,b in h.hard[-1:]:
        obj.data.materials.clear(); obj.data.materials.append(m)
    return o

def _body_keys(base, extra=None):
    k={"Femminile":1,"Addome_Tonico":1.0,"Fianchi":0.35,"Seno":0.45,"Glutei":0.5,"Magro":0.25,"Labbra":0.55,"Naso_Piccolo":0.5,"Cosce":0.15}
    k.update(base or {}); k.update(extra or {}); return k

# ---------------------------------------------------------------- SUCCUBI
def _succube(name, keys=None, pelle=(0.9,0.8,0.78), cuoio=(0.035,0.03,0.035), accento=(0.55,0.02,0.05), capelli=(0.05,0.03,0.06),
             stivali_alti=False, ali=True, scala=1.03, occhi_col=(0.75,0.15,1.0), velo=(0.18,0.02,0.15)):
    h=Humanoid(name,keys=_body_keys({"Orecchie_Elfo":1.2},keys),scales={"root":scala},skin=pelle); H=Hgt(h)
    m_cuoio=h.mat("cuoio_lucido",cuoio,0.48,0.0); m_acc=h.mat("cuoio_rosso",accento,0.3); m_rete=h.mat("calze_rete",(0.16,0.15,0.17),0.75)
    m_velo=h.mat("velo",velo,0.5); m_guanti=h.mat("guanti",cuoio,0.5)
    g=[dict(name="Corsetto",regions=["torso","pelvis"],thick=0.016,zmin=zr(h,0.54),zmax=zr(h,0.81),m=m_cuoio,push=0.012),
       dict(name="Fascia",regions=["torso"],thick=0.02,zmin=zr(h,0.6),zmax=zr(h,0.625),m=m_acc,push=0.02),
       dict(name="Pantaloncini",regions=["pelvis","thigh","torso"],thick=0.014,zmin=zr(h,0.43),zmax=zr(h,0.575),m=m_cuoio,push=0.008),
       dict(name="Calze",regions=["thigh","calf"],thick=0.004,zmin=zr(h,0.06),zmax=zr(h,0.46),m=m_rete),
       dict(name="Stivali",regions=["calf","foot"],thick=0.012,zmax=zr(h,0.5 if stivali_alti else 0.13),m=m_cuoio,push=0.006),
       dict(name="Guanti",regions=["hand","lowerarm"],thick=0.006,m=m_guanti),
       dict(name="Velo",regions=["pelvis","thigh"],thick=0.008,zmin=zr(h,0.32),zmax=zr(h,0.57),m=m_velo,pred=lambda c: c.y>0.01 or abs(c.x)>0.13,push=0.03)]
    h.wear(g); liscia(h,("Corsetto","Pantaloncini"))
    # tacchi: piccoli coni sotto il tallone
    for s in ("L","R"):
        fb=h.rig.data.bones.get(f"foot.{s}")
        if fb: hp=fb.head_local+V((0,0.03,-fb.head_local.z+0.035)); t=props._cone(hp+V((0,0,0.03)),hp+V((0,0,-0.03)),0.012,0.006,8); t.data.materials.append(m_cuoio); h.part(t,fb.name)
    corna(h); collarino(h,m_acc); occhi(h,occhi_col)
    if ali: ali_pipistrello(h)
    return h

def Succube():
    h=_succube("Succube"); _hair_long(h,(0.06,0.03,0.07),length=0.8,n=12); frustino(h); h.finish("caster"); return h
def Succube_Padrona():
    h=_succube("Succube_Padrona",keys={"Seno":0.55,"Glutei":0.55},cuoio=(0.12,0.01,0.03),accento=(0.02,0.02,0.02),stivali_alti=True,scala=1.08,occhi_col=(1.0,0.12,0.1))
    _hair_long(h,(0.35,0.02,0.05),length=0.95,n=13); frustino(h); h.finish("caster"); return h
def Matrona_Velluto():
    h=_succube("Matrona_Velluto",keys={"Seno":0.6,"Glutei":0.6,"Fianchi":0.45},cuoio=(0.16,0.03,0.2),accento=(0.8,0.6,0.2),stivali_alti=True,scala=1.12)
    hair_bun(h,(0.03,0.02,0.03)); corona(h,h.mat("diadema",(0.85,0.65,0.25),0.2,1.0),punte=5,alta=0.04); frustino(h); h.finish("caster"); return h

# ---------------------------------------------------------------- LE REGINE DEL VELLUTO (una per elemento + Morrigan)
def _regina(name, capelli, abito, accento, stile="lunghi", lun=1.0, pelle=(0.9,0.8,0.78), occhi_col=(0.9,0.2,0.9), keys=None, gemma=(1,1,1)):
    h=Humanoid(name,keys=_body_keys({"Orecchie_Elfo":1.0,"Seno":0.5,"Glutei":0.5},keys),scales={"root":1.1},skin=pelle)
    m_abito=h.mat("abito",abito,0.5,0.0); m_acc=h.mat("accento",accento,0.25,0.6); m_velo=h.mat("velo_regina",tuple(c*0.6 for c in abito),0.45)
    g=[dict(name="Corpetto",regions=["torso","pelvis"],thick=0.016,zmin=zr(h,0.52),zmax=zr(h,0.82),m=m_abito,push=0.012),
       dict(name="Cintura",regions=["torso"],thick=0.017,zmin=zr(h,0.585),zmax=zr(h,0.61),m=m_acc,push=0.009),
       dict(name="Sottogonna",regions=["pelvis","thigh","torso"],thick=0.012,zmin=zr(h,0.42),zmax=zr(h,0.56),m=m_abito,push=0.006),
       dict(name="Guanti",regions=["hand","lowerarm"],thick=0.006,m=m_abito),
       dict(name="Scarpe",regions=["foot"],thick=0.012,m=m_acc,push=0.005),
       dict(name="Velo",regions=["upperarm","torso"],thick=0.008,zmin=zr(h,0.6),zmax=zr(h,0.84),m=m_velo,pred=lambda c: c.y>0.02,push=0.03)]
    h.wear(g); liscia(h,("Corpetto",)); skirt(h,m_abito,bottom_f=0.1,flare=2.1,pleats=18)
    corna(h,(0.04,0.03,0.04),lun=0.13); collarino(h,m_acc); occhi(h,occhi_col)
    capelli_metallici(h,capelli,stile,lun)
    corona(h,m_acc,punte=7,gemma=h.mat("gemma",gemma,0.1,0.2,tuple(c*1.5 for c in gemma)))
    ali_pipistrello(h,k=1.15)
    h.finish("caster"); return h

REGINE={
 "Regina_Fuoco": lambda: _regina("Regina_Fuoco",(1.0,0.08,0.05),(0.08,0.01,0.01),(0.7,0.05,0.03),"lunghi",1.0,occhi_col=(1,0.3,0.05),gemma=(1,0.2,0.05)),
 "Regina_Gelo":  lambda: _regina("Regina_Gelo",(0.55,0.85,1.0),(0.03,0.03,0.04),(0.85,0.92,1.0),"lunghi",0.9,pelle=(0.9,0.88,0.92),occhi_col=(0.5,0.85,1),gemma=(0.6,0.9,1)),
 "Regina_Acqua": lambda: _regina("Regina_Acqua",(0.03,0.2,1.0),(0.02,0.04,0.12),(0.1,0.35,0.9),"lunghi",1.1,occhi_col=(0.2,0.5,1),gemma=(0.1,0.4,1)),
 "Regina_Tuono": lambda: _regina("Regina_Tuono",(1.0,0.78,0.15),(0.03,0.03,0.03),(0.95,0.75,0.2),"corti",occhi_col=(1,0.9,0.3),gemma=(1,0.85,0.2)),
 "Regina_Erba":  lambda: _regina("Regina_Erba",(0.08,1.0,0.25),(0.02,0.08,0.03),(0.15,0.6,0.2),"lunghi",1.2,occhi_col=(0.3,1,0.4),gemma=(0.2,1,0.3)),
 "Regina_Vento": lambda: _regina("Regina_Vento",(0.82,0.85,0.9),(0.05,0.05,0.07),(0.75,0.78,0.85),"lunghi",1.05,occhi_col=(0.85,0.9,1),gemma=(0.85,0.9,1)),
 "Regina_Sacro": lambda: _regina("Regina_Sacro",(1.0,0.98,0.92),(0.92,0.9,0.85),(0.95,0.75,0.3),"raccolti",occhi_col=(1,0.95,0.7),keys={"Testa_Ovale":0.6},gemma=(1,0.95,0.7)),   # bianchi platino, ma è giovane
 "Regina_Vuoto": lambda: _regina("Regina_Vuoto",(0.55,0.05,1.0),(0.03,0.01,0.05),(0.4,0.05,0.7),"caschetto",occhi_col=(0.7,0.2,1),gemma=(0.6,0.1,1)),
 "Morrigan":     lambda: _regina("Morrigan",(0.05,0.05,0.07),(0.02,0.01,0.02),(0.45,0.02,0.04),"lunghi",1.35,occhi_col=(1,0.1,0.15),keys={"Seno":0.55,"Glutei":0.55},gemma=(0.9,0.05,0.1)),
}

# ---------------------------------------------------------------- LE TRENTA CORTIGIANE DELLA CASA DEL PECCATO
# (nome, colore dell'abito come in GolaVelluto.cpp, capelli (colore, stile), corpo, pelle)
CORTIGIANE=[
 ("Rosalba",(0.7,0.12,0.12),((0.55,0.08,0.04),"lunghi"),{"Seno":0.5},(0.92,0.8,0.74)),
 ("Ilaria",(0.55,0.55,0.75),((0.35,0.22,0.12),"raccolti"),{"Magro":0.5,"Seno":0.25},(0.9,0.8,0.75)),
 ("Morgana",(0.25,0.1,0.35),((0.04,0.03,0.05),"lunghi"),{"Seno":0.45},(0.88,0.82,0.8)),
 ("Bianca",(0.9,0.88,0.85),((0.85,0.75,0.55),"lunghi"),{"Seno":0.4},(0.96,0.9,0.88)),
 ("Zelia",(0.85,0.5,0.1),((0.1,0.06,0.03),"treccia"),{"Glutei":0.6,"Fianchi":0.5},(0.62,0.44,0.32)),
 ("Vera",(0.35,0.35,0.3),((0.4,0.3,0.2),"corti"),{"Muscoli":0.3,"Seno":0.3},(0.85,0.72,0.62)),
 ("Ninfa",(0.2,0.6,0.35),((0.2,0.75,0.35),"lunghi"),{"Magro":0.4},(0.92,0.85,0.8)),
 ("Clotilde",(0.45,0.08,0.15),((0.25,0.12,0.08),"raccolti"),{"Seno":0.55,"Glutei":0.5},(0.88,0.76,0.7)),
 ("Perla",(0.85,0.85,0.95),((0.95,0.92,0.85),"lunghi"),{"Seno":0.45},(0.94,0.88,0.86)),
 ("Sabina",(0.2,0.35,0.55),((0.15,0.1,0.06),"treccia"),{"Glutei":0.5},(0.78,0.62,0.5)),
 ("Lucrezia",(0.55,0.15,0.45),((0.75,0.6,0.3),"raccolti"),{"Seno":0.5},(0.93,0.84,0.8)),
 ("Tea",(0.6,0.45,0.3),((0.45,0.3,0.15),"raccolti"),{"Magro":0.3},(0.88,0.76,0.66)),
 ("Giada",(0.1,0.5,0.3),((0.06,0.05,0.04),"caschetto"),{"Magro":0.4,"Seno":0.35},(0.86,0.8,0.7)),
 ("Fiamma",(0.95,0.3,0.05),((0.9,0.25,0.05),"lunghi"),{"Seno":0.5,"Glutei":0.5},(0.94,0.82,0.76)),
 ("Selene",(0.7,0.75,0.9),((0.8,0.82,0.88),"lunghi"),{"Magro":0.45},(0.93,0.9,0.92)),
 ("Marta",(0.5,0.4,0.35),((0.3,0.2,0.12),"raccolti"),{"Muscoli":0.35,"Glutei":0.5},(0.82,0.68,0.58)),
 ("Ondina",(0.15,0.55,0.7),((0.1,0.3,0.4),"lunghi"),{"Seno":0.4},(0.88,0.82,0.78)),
 ("Viola",(0.45,0.25,0.65),((0.25,0.15,0.3),"lunghi"),{"Magro":0.35},(0.9,0.82,0.8)),
 ("Agata",(0.3,0.15,0.1),((0.12,0.07,0.04),"caschetto"),{"Seno":0.35},(0.84,0.7,0.6)),
 ("Elettra",(0.95,0.85,0.2),((0.95,0.82,0.4),"corti"),{"Magro":0.45,"Seno":0.3},(0.92,0.84,0.78)),
 ("Nives",(0.8,0.9,1.0),((0.92,0.92,0.95),"treccia"),{"Seno":0.4},(0.96,0.93,0.92)),
 ("Dalia",(0.85,0.35,0.5),((0.3,0.12,0.06),"lunghi"),{"Glutei":0.55,"Fianchi":0.45},(0.88,0.74,0.66)),
 ("Ginevra",(0.75,0.6,0.35),((0.7,0.5,0.25),"lunghi"),{"Seno":0.4},(0.92,0.84,0.78)),
 ("Mora",(0.3,0.18,0.12),((0.04,0.03,0.03),"raccolti"),{"Glutei":0.65,"Fianchi":0.5,"Tratti_Africani":1.0},(0.4,0.27,0.2)),
 ("Iole",(0.2,0.4,0.15),((0.06,0.06,0.05),"caschetto"),{"Muscoli":0.25},(0.85,0.75,0.65)),
 ("Livia",(0.65,0.2,0.25),((0.45,0.1,0.06),"lunghi"),{"Seno":0.5},(0.9,0.8,0.74)),
 ("Orsola",(0.45,0.3,0.2),((0.55,0.35,0.15),"treccia"),{"Muscoli":0.45,"Glutei":0.55},(0.86,0.72,0.6)),
 ("Cinzia",(0.35,0.3,0.5),((0.15,0.1,0.08),"corti"),{"Magro":0.35},(0.88,0.78,0.7)),
 ("Miele",(0.95,0.7,0.25),((0.8,0.55,0.2),"lunghi"),{"Seno":0.55,"Glutei":0.55},(0.94,0.82,0.7)),
 ("Notte",(0.05,0.04,0.08),((0.02,0.02,0.03),"lunghi"),{"Seno":0.45},(0.86,0.8,0.82)),
]
def _scala(nome): return 0.96+0.08*((sum(map(ord,nome))%5)/4)   # altezze diverse

def cortigiana(i):
    nome,abito,(cap,stile),corpo,pelle=CORTIGIANE[i]
    extra={"Tratti_Asiatici":1.0} if nome in ("Giada","Selene") else {}
    h=Humanoid(f"Cortigiana_{nome}",keys=_body_keys(corpo,extra),scales={"root":_scala(nome)},skin=pelle)
    m_seta=h.mat("seta",abito,0.55,0.0); m_velo=h.mat("velo",tuple(min(1,c*1.2+0.05) for c in abito),0.45); m_oro=h.mat("oro",(0.85,0.65,0.25),0.25,1)
    lunga = (i%3)!=1   # alcune con la gonna lunga e lo spacco, altre col vestito al ginocchio
    g=[dict(name="Corpetto",regions=["torso","pelvis"],thick=0.016,zmin=zr(h,0.52),zmax=zr(h,0.81),m=m_seta,push=0.012),
       dict(name="Scarpe",regions=["foot"],thick=0.012,m=m_oro if i%2 else m_seta,push=0.005)]
    g.append(dict(name="Sottogonna",regions=["pelvis","thigh","torso"],thick=0.012,zmin=zr(h,0.42),zmax=zr(h,0.56),m=m_seta,push=0.006))
    g.append(dict(name="Velo",regions=["upperarm","lowerarm"],thick=0.006,m=m_velo,push=0.012))
    h.wear(g); liscia(h,("Corpetto",)); skirt(h,m_seta,bottom_f=0.1 if lunga else 0.3,flare=2.0 if lunga else 1.6,pleats=16)
    if stile=="corti": hair_short(h,cap,1.1)
    elif stile=="raccolti": hair_bun(h,cap)
    elif stile=="treccia": hair_short(h,cap,1.05); braid(h,cap,0,0.6)
    elif stile=="caschetto": _hair_long(h,cap,length=0.25,n=13,spread=2.8)
    else: _hair_long(h,cap,length=0.85,n=12)
    # un dettaglio a testa: gemme per Perla, fiori per Dalia, collana d'oro per le altre
    nb=h.rig.data.bones.get("neck01") or h.rig.data.bones["head"]; c=nb.head_local.lerp(nb.tail_local,0.3)
    r=prim("torus",major_radius=0.06,minor_radius=0.005,location=c); r.data.materials.append(m_oro); h.part(r,nb.name)
    if nome in ("Perla","Dalia"):
        hd=h.rig.data.bones["head"]; top=hd.head_local.lerp(hd.tail_local,0.7)
        col=(0.95,0.95,1.0) if nome=="Perla" else (0.95,0.3,0.45); m=h.mat("decoro",col,0.2,0.3 if nome=="Perla" else 0,tuple(x*0.3 for x in col))
        for k in range(6):
            a=k/6*math.pi+math.pi*0.1; s=prim("uv_sphere",radius=0.016,location=top+V((math.cos(a)*0.08,0.03,math.sin(a)*0.03+0.02)),segments=10,ring_count=6); s.data.materials.append(m); h.part(s,"head")
    h.finish("caster"); return h

# ---------------------------------------------------------------- IL MARITO (missione della moglie)
def Marito():
    h=Humanoid("Marito",keys={"Maschile":1,"Magro":0.7,"Gracile":0.5,"Naso_Grande":0.3},skin=(0.86,0.8,0.78)); m=M(h)
    camicia=h.mat("camicia",(0.85,0.82,0.75),0.9)
    h.wear([dict(name="Camicia",regions=["torso","upperarm","lowerarm"],thick=0.015,zmin=zr(h,0.5),m=camicia,pred=lambda c: not (c.y<-0.06 and abs(c.x)<0.035 and c.z>zr(h,0.7)),push=0.006),   # camicia aperta sul petto
            dict(name="Calzoni",regions=["pelvis","thigh","calf","torso"],thick=0.018,zmax=zr(h,0.6),m=h.mat("calzoni",(0.25,0.2,0.18),0.9),push=0.006),
            dict(name="Scarpe",regions=["foot"],thick=0.02,m=m["boots"],push=0.005)])
    hair_short(h,(0.25,0.18,0.12),0.9)
    h.finish("civilian"); return h

ALL={"Succube":Succube,"Succube_Padrona":Succube_Padrona,"Matrona_Velluto":Matrona_Velluto,"Marito":Marito}
ALL.update(REGINE)
for i,c in enumerate(CORTIGIANE): ALL[f"Cortigiana_{c[0]}"]=(lambda i=i: cortigiana(i))

if __name__=="__main__":
    names=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    if names==["all"]: names=list(ALL)
    for n in names:
        try:
            clear(); random.seed(hash(n)%1000); c=ALL[n](); p=c.export(); print("OK",n,len(c.mesh.data.vertices),p,flush=True)
        except Exception as e:
            import traceback; print("FAIL",n,e,flush=True); traceback.print_exc()
