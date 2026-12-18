"""RIFINITURA dei mostri umanoidi che sembravano corpi nudi qualunque: lavora sui loro .blend (stesse ossa e animazioni,
anche Command), aggiunge il dettaglio che li rende riconoscibili e riesporta lo stesso SK_."""
import sys, math, random; sys.path.insert(0,'./bl')
import bpy, bmesh
from mathutils import Vector as V, noise
from evolve import Evo
import props

def crack(e, key, mt, sc=3.0, th=0.06):
    """facce del materiale 'key' scelte da un rumore -> materiale 'mt' (crepe, venature)"""
    src=e.m(key); me=e.mesh.data
    if not src: return
    si=[i for i,m in enumerate(me.materials) if m==src][0]; me.materials.append(mt); ti=len(me.materials)-1
    for p in me.polygons:
        if p.material_index==si and abs(noise.noise(p.center*sc))<th: p.material_index=ti

def islands_except_largest(e, key, mt):
    """i pezzi staccati con il materiale 'key' (denti, spine...) prendono 'mt'; il corpo (il pezzo più grande) resta"""
    me=e.mesh.data; src=e.m(key); si=[i for i,m in enumerate(me.materials) if m==src][0]
    me.materials.append(mt); ti=len(me.materials)-1
    bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); seen=set(); comps=[]
    for f in bm.faces:
        if f.index in seen or f.material_index!=si: continue
        stack=[f]; comp=[]; seen.add(f.index)
        while stack:
            g=stack.pop(); comp.append(g.index)
            for ed in g.edges:
                for h in ed.link_faces:
                    if h.index not in seen and h.material_index==si: seen.add(h.index); stack.append(h)
        comps.append(comp)
    bm.free(); comps.sort(key=len, reverse=True)
    for comp in comps[1:]:
        for fi in comp: me.polygons[fi].material_index=ti

def Statua_che_Respira():
    e=Evo("Statua_che_Respira","Statua_che_Respira")
    e.recolor("Pelle",(0.52,0.5,0.47),0.92)
    crack(e,"Pelle",e.newmat("respiro",(0.9,0.55,0.25),0.4,0,(1.0,0.55,0.2),5),2.6,0.05)   # dalle crepe esce luce calda, come un respiro
    return e.save()

def Madre_di_Pietra():
    e=Evo("Madre_di_Pietra","Madre_di_Pietra")
    e.recolor("Pelle",(0.4,0.38,0.35),0.9)
    crack(e,"Pelle",e.newmat("ventre_ambra",(0.9,0.5,0.15),0.3,0,(1.0,0.55,0.15),4),2.0,0.045)
    return e.save()

def Il_Tuo_Riflesso():
    e=Evo("Il_Tuo_Riflesso","Il_Tuo_Riflesso")
    e.recolor("Pelle",(0.85,0.87,0.92),0.04,1.0)
    crack(e,"Pelle",e.newmat("crepe_specchio",(0.02,0.02,0.03),0.6),4.5,0.035)            # lo specchio è incrinato
    return e.save()

def Cieco_Luminoso():
    e=Evo("Cieco_Luminoso","Cieco_Luminoso")
    orb=e.newmat("aureola",(1,0.95,0.8),0.1,0,(1,0.95,0.75),10)
    hd=e.bone("head"); c=e.center(hd); r=e.extent(hd)
    for k in range(9):    # aureola di occhi-luce che vedono al posto suo
        a=k/9*math.tau; e.sphere(c+V((math.cos(a)*r*1.9,r*0.4,math.sin(a)*r*1.9+r*0.5)),r*0.16,hd,orb)
    crack(e,"Pelle",e.newmat("luce_interna",(1,1,0.9),0.1,0,(1,0.95,0.8),8),3.0,0.03)
    return e.save()


def Vecchio_Bambino():
    """un bambino con la faccia di un vecchio: camicia da notte strappata, bambola di pezza stretta in mano, ciuffi bianchi, occhi spenti"""
    e=Evo("Vecchio_Bambino","Vecchio_Bambino")
    e.recolor("lino",(0.92,0.9,0.82),0.95); e.recolor("Occhi",(0.02,0.02,0.02),0.9)
    hd=e.bone("head"); c=e.center(hd); r=e.extent(hd)
    white=e.newmat("ciuffi",(0.92,0.9,0.85),0.6); ez=c.z+r*0.15; _strands(e,[hd.name],22,white,L=(0.05,0.14),r=0.004,seed=7,pred=lambda v: v.co.z>ez and v.normal.z<0.5 and v.co.y>c.y-r*0.1)
    # bambola di pezza nella mano destra (corpo a scatola morbida, testa a sfera, bottoni)
    hb=e.bone("hand.R","hand.r","hand"); hc=e.center(hb)
    pez=e.newmat("pezza",(0.55,0.35,0.3),0.95); bot=e.newmat("bottoni",(0.05,0.05,0.05),0.3)
    body=props._box(hc+V((0,-0.02,-0.08)),(0.05,0.035,0.09),bev=0.4); e.add(body,hb,pez)
    e.sphere(hc+V((0,-0.02,0.0)),0.032,hb,pez)
    for sx in (-1,1): e.sphere(hc+V((sx*0.012,-0.05,0.005)),0.005,hb,bot); e.cone(hc+V((sx*0.04,-0.02,-0.04)),hc+V((sx*0.075,-0.02,-0.09)),0.012,0.009,hb,pez,6)
    # strappi della camicia: isole di pelle che "escono" (crepe scure sul lino)
    crack(e,"lino",e.newmat("strappi",(0.22,0.18,0.16),0.95),4.0,0.05)
    return e.save()


def Golem_di_Muschio():
    """golem vero: pietra verde-grigia con muschio a chiazze, lastre di roccia incastrate sulle spalle/avambracci/schiena, muschio che pende, occhi di muschio acceso"""
    e=Evo("Golem_di_Muschio","Golem_di_Muschio"); rng=random.Random(3)
    e.recolor("Pelle",(0.33,0.34,0.29),1.0); e.recolor("muschio",(0.16,0.34,0.08),0.95)
    moss=e.newmat("muschio_chiazze",(0.14,0.32,0.07),0.95); crack(e,"Pelle",moss,3.2,0.13)
    crev=e.newmat("crepe_scure",(0.04,0.04,0.03),1.0); crack(e,"Pelle",crev,9.0,0.018)
    rock=e.newmat("lastre",(0.42,0.42,0.38),0.9)
    # lastre di roccia: tronchi di cono bassi lungo la normale della pelle (sembrano incastrate)
    for bn,n,rr in (("spine03",4,0.11),("spine02",3,0.1),("upperarm01.L",3,0.08),("upperarm01.R",3,0.08),("lowerarm01.L",3,0.07),("lowerarm01.R",3,0.07),("upperleg01.L",2,0.09),("upperleg01.R",2,0.09),("head",2,0.06),("shoulder01.L",2,0.09),("shoulder01.R",2,0.09)):
        try: b=e.bone(bn)
        except KeyError: continue
        vg=e.mesh.vertex_groups.get(b.name)
        if not vg: continue
        vs=[v for v in e.mesh.data.vertices if any(g.group==vg.index and g.weight>0.6 for g in v.groups)]
        for _ in range(n):
            if not vs: break
            v=rng.choice(vs); p=v.co; nn=v.normal; r=rr*rng.uniform(1.3,1.9)
            e.cone(p-nn*0.03,p+nn*rng.uniform(0.04,0.08),r,r*rng.uniform(0.4,0.7),b,rock,rng.choice((5,6,7)))
    # muschio che pende da braccia, petto e bacino
    hang=e.newmat("muschio_pendente",(0.35,0.5,0.12),0.9)
    _strands(e,["lowerarm01.L","lowerarm01.R","upperarm01.L","upperarm01.R","spine02","pelvis_root"],45,hang,L=(0.15,0.4),r=0.013,seed=11,below=True)
    # occhi: due cavità con muschio che brilla
    hd=e.bone("head"); c=e.center(hd); r=e.extent(hd); glow=e.newmat("occhi_muschio",(0.4,1.0,0.3),0.2,0,(0.4,1.0,0.3),6)
    for sx in (-1,1): e.sphere(c+V((sx*r*0.32,-r*0.78,r*0.12)),r*0.1,hd,glow)
    return e.save()


def Ombra_Staccata():
    """l'ombra che si è staccata: brandelli di buio che pendono da braccia e schiena, fumo che sale dalle spalle, occhi più vivi"""
    e=Evo("Ombra_Staccata","Ombra_Staccata")
    e.recolor("Pelle",(0.01,0.01,0.015),0.95); 
    try: e.recolor("eye",(0.9,0.9,1.0),0.1,0,(0.9,0.9,1.0),12)
    except Exception: pass
    dark=e.newmat("brandelli",(0.0,0.0,0.01),1.0)
    _strands(e,["lowerarm01.L","lowerarm01.R","upperarm01.L","upperarm01.R","spine03","spine02","head"],70,dark,L=(0.15,0.55),r=0.016,seed=5,below=True)
    # fumo che sale: coni sottili verso l'alto dalle spalle e dalla testa
    hd=e.bone("head"); c=e.center(hd); r=e.extent(hd); rng=random.Random(9)
    for bn in ("shoulder01.L","shoulder01.R","head"):
        try: b=e.bone(bn)
        except KeyError: continue
        bc=e.center(b)
        for _ in range(6):
            p=bc+V((rng.uniform(-0.06,0.06),rng.uniform(-0.06,0.06),0.0)); q=p+V((rng.uniform(-0.08,0.08),rng.uniform(-0.08,0.08),rng.uniform(0.2,0.45)))
            e.cone(p,q,0.014,0.0,b,dark,6)
    return e.save()


def _saddle(name):
    """sella di cuoio con pomo e paletta, sottopancia, staffe e redini fino al muso — misurata sul corpo vero"""
    e=Evo(name,name); me=e.mesh.data
    sp=e.bone("spine_03","spine_02"); yc=(sp.head_local.y+sp.tail_local.y)/2
    import collections
    cnt=collections.Counter(p.material_index for p in me.polygons); bi=cnt.most_common(1)[0][0]   # il corpo = materiale con più facce (niente crini)
    pc=[p.center for p in me.polygons if p.material_index==bi]
    back=[c for c in pc if abs(c.x)<0.08 and abs(c.y-yc)<0.12]; zt=max(c.z for c in back)
    side=[c for c in pc if abs(c.y-yc)<0.25 and abs(c.z-(zt-0.35))<0.15]; xw=max(abs(c.x) for c in side)
    belly=[c for c in pc if abs(c.x)<0.1 and abs(c.y-yc)<0.25]; zb=min(c.z for c in belly)
    cuoio=e.newmat("sella",(0.3,0.17,0.08),0.6); ferro=e.newmat("staffe",(0.4,0.4,0.42),0.3,1.0); corda=e.newmat("redini",(0.2,0.12,0.06),0.8)
    W=xw*1.15; L=0.62; c=V((0,yc,zt-0.01))
    seat=props._box(c,(W,L,0.09),bev=0.35); e.add(seat,sp,cuoio)
    pom=props._box(c+V((0,-L*0.42,0.1)),(W*0.5,0.09,0.14),bev=0.4); e.add(pom,sp,cuoio)
    can=props._box(c+V((0,L*0.42,0.09)),(W*0.75,0.08,0.13),bev=0.4); e.add(can,sp,cuoio)
    # sottopancia: anello attorno al corpo
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0,minor_radius=0.025,location=(0,yc,(zt+zb)/2),rotation=(math.pi/2,0,0)); g=bpy.context.object; g.scale=(xw+0.02,(zt-zb)/2+0.01,1); e.add(g,sp,cuoio)
    # staffe
    for sx in (-1,1):
        a=V((sx*(xw+0.02),yc,zt-0.1)); b=V((sx*(xw+0.06),yc,zb+0.25))
        e.cone(a,b,0.012,0.012,sp,cuoio,6)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.07,minor_radius=0.012,location=b+V((0,0,-0.05)),rotation=(0,math.pi/2,0)); st=bpy.context.object; e.add(st,sp,ferro)
    # redini: dal muso alla sella
    try:
        hd=e.bone("head0","head"); mz=hd.head_local.lerp(hd.tail_local,0.7)
        for sx in (-1,1):
            p0=mz+V((sx*0.12,0,-0.05)); p1=c+V((sx*0.12,-L*0.5,0.08)); mid=(p0+p1)/2+V((0,0,-0.15))
            e.cone(p0,mid,0.008,0.008,hd,corda,5); e.cone(mid,p1,0.008,0.008,sp,corda,5)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.16,minor_radius=0.012,location=mz,rotation=(0,0,0)); br=bpy.context.object; br.scale=(1,1.3,1); e.add(br,hd,corda)
    except KeyError: pass
    return e.save()
def Cavalcatura_Cavallo(): return _saddle("Cavalcatura_Cavallo")
def Cavalcatura_Cervo(): return _saddle("Cavalcatura_Cervo")
def Cavalcatura_Cinghiale(): return _saddle("Cavalcatura_Cinghiale")


def Il_Patto():
    """Il Patto: il tronco pallido con i volti ha venature d'oro che brillano (il patto è scritto nella corteccia),
    catene di ferro che lo cingono a spirale e un cuore che pulsa più forte; le cavità dei volti sono buie."""
    e=Evo("Il_Patto","Il_Patto")
    gold=e.newmat("venature_oro",(1,0.85,0.45),0.3,0.6,(1,0.8,0.35),5); crack(e,"Pelle",gold,1.1,0.045)
    dark=e.newmat("cavita",(0.05,0.04,0.04),1.0); crack(e,"Pelle",dark,4.5,0.012)
    iron=e.newmat("catene",(0.3,0.3,0.32),0.45,1.0); root=e.bone("tronco","root")
    me=e.mesh.data
    def rad(z):   # raggio reale del tronco a quell'altezza
        vs=[v.co for v in me.vertices if abs(v.co.z-z)<0.25 and (v.co.x**2+v.co.y**2)**0.5<2.2]
        return max((V((v.x,v.y,0)).length for v in vs),default=1.2)
    for turn in range(2):
        pts=[]; z0=1.2+turn*2.2
        for i in range(26):
            a=i/25*math.tau*1.5; z=z0+i/25*1.6; r=rad(z)+0.04
            pts.append(V((math.cos(a)*r,math.sin(a)*r,z)))
        ch=props.chains(pts,0.05,iron); e.add(ch,root,iron)
    e.recolor("cuore",(1,0.85,0.5),0.3,0,(1,0.75,0.3),12)
    return e.save()


def _hood_evo(e, mt, open_front=True, r_mul=0.66):
    """cappuccio a calotta + pellegrina sulle spalle, costruito attorno all'osso head (come per i cittadini)"""
    hb=e.bone("head"); c=e.center(hb)+V((0,0.0,0.01))
    vg=e.mesh.vertex_groups.get(hb.name); ds=sorted((v.co-c).length for v in e.mesh.data.vertices if vg and any(g.group==vg.index and g.weight>0.5 for g in v.groups))
    r=(ds[int(len(ds)*0.6)]*1.2 if ds else e.extent(hb)*0.78)*(r_mul/0.66)   # raggio del cranio (mediana: ignora corna, quadranti e altre parti attaccate)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=36,ring_count=20,radius=r,location=c); sk=bpy.context.object; sk.scale=(1.08,1.2,1.15)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    bm=bmesh.new(); bm.from_mesh(sk.data)
    kill=[f for f in bm.faces if (open_front and f.calc_center_median().y<-r*0.2 and -r*0.95<f.calc_center_median().z<r*0.35) or f.calc_center_median().z<-r*0.85]   # davanti aperto solo all'altezza del viso: sopra resta la visiera
    bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(sk.data); bm.free()
    so=sk.modifiers.new("s",'SOLIDIFY'); so.thickness=0.018; so.offset=1
    bpy.context.view_layer.objects.active=sk; bpy.ops.object.modifier_apply(modifier="s"); e.add(sk,hb,mt)
    try: nb=e.bone("neck01","neck"); nz=nb.head_local.z
    except KeyError: nb=hb; nz=hb.head_local.z
    bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=r*1.9,radius2=r*1.0,depth=r*1.3,end_fill_type='NOTHING',location=(c.x,c.y+0.02,nz-r*0.25)); pe=bpy.context.object
    so=pe.modifiers.new("s",'SOLIDIFY'); so.thickness=0.014; bpy.context.view_layer.objects.active=pe; bpy.ops.object.modifier_apply(modifier="s"); e.add(pe,nb,mt)

def Esploratore_Smarrito():
    """l'esploratore della Gilda che non è più tornato: cappuccio vero, mantello logoro, lanterna spenta e corda in spalla"""
    e=Evo("Esploratore_Smarrito","Esploratore_Smarrito")
    cl=e.newmat("mantello_logoro",(0.16,0.16,0.14),0.95); _hood_evo(e,cl)
    try: e.recolor("cloak",(0.16,0.16,0.14),0.95)
    except Exception: pass
    sp=e.bone("spine02","spine"); rope=e.newmat("corda",(0.55,0.45,0.3),0.9); c=e.center(sp); r=e.extent(sp)
    bpy.ops.mesh.primitive_torus_add(major_radius=r*0.75,minor_radius=0.02,location=c+V((0,0,0.02)),rotation=(0.35,0,0)); t=bpy.context.object; t.scale=(1,0.5,1); e.add(t,sp,rope)   # corda a tracolla
    crack(e,"Pelle",e.newmat("fango",(0.25,0.2,0.15),1.0),5.0,0.02)
    return e.save()

def Pellegrino_Senza_Volto():
    """il pellegrino senza volto: cappuccio che nasconde il nulla, saio, rosario di pietre"""
    e=Evo("Pellegrino_Senza_Volto","Pellegrino_Senza_Volto")
    saio=e.newmat("saio",(0.3,0.26,0.2),1.0); _hood_evo(e,saio,open_front=True,r_mul=0.7)
    hd=e.bone("head"); c=e.center(hd); r=e.extent(hd)
    void=e.newmat("vuoto_volto",(0.0,0.0,0.0),1.0); e.sphere(c+V((0,-r*0.35,0)),r*0.62,hd,void,scale=(1,0.6,1.1))   # dentro il cappuccio: buio
    stone=e.newmat("rosario",(0.4,0.38,0.35),0.8); sp=e.bone("spine03","spine02","spine"); sc=e.center(sp); sr=e.extent(sp)
    for i in range(14):
        a=i/14*math.tau; e.sphere(sc+V((math.sin(a)*sr*0.8,-sr*0.55-abs(math.cos(a))*0.04,-0.05-abs(math.sin(a))*sr*0.5)),0.018,sp,stone)
    return e.save()


def Il_Pastore_Pietrificato():
    """statua del pastore: cappuccio di pietra, licheni, crepe scure, una colomba di pietra sulla spalla (stava guardando il gregge quando la Gola lo ha fermato)"""
    e=Evo("Il_Pastore_Pietrificato","Il_Pastore_Pietrificato")
    st=e.newmat("pietra_statua",(0.42,0.42,0.38),0.95); _hood_evo(e,st,open_front=True,r_mul=0.7)
    crack(e,"Pelle",e.newmat("licheni",(0.45,0.5,0.3),1.0),3.0,0.08); crack(e,"Pelle",e.newmat("crepe",(0.12,0.12,0.1),1.0),8.0,0.02)
    try:
        sh=e.bone("shoulder01.L","clavicle.L"); c=e.center(sh); r=e.extent(sh)
        e.sphere(c+V((0,0,r*0.9)),r*0.35,sh,st,scale=(0.8,1.4,0.8)); e.sphere(c+V((0,-r*0.45,r*1.2)),r*0.18,sh,st)   # colomba: corpo + testa
    except KeyError: pass
    return e.save()


def Jotun_Caldera():
    """gigante della Caldera: pelle di ghiaccio con crepe azzurre che brillano, cristalli sulle spalle e sulla schiena, barba di ghiaccioli"""
    e=Evo("Jotun_Caldera","Jotun_Caldera"); rng=random.Random(5)
    glow=e.newmat("crepe_ghiaccio",(0.6,0.9,1.0),0.1,0,(0.5,0.85,1.0),4); crack(e,"Pelle",glow,2.5,0.035)
    ice=e.newmat("cristalli_ghiaccio",(0.75,0.9,1.0),0.05,0)
    for bn,n in (("shoulder01.L",5),("shoulder01.R",5),("spine03",6),("spine02",4),("head",3)):
        try: b=e.bone(bn)
        except KeyError: continue
        vg=e.mesh.vertex_groups.get(b.name)
        if not vg: continue
        vs=[v for v in e.mesh.data.vertices if any(g.group==vg.index and g.weight>0.6 for g in v.groups) and v.normal.z>-0.2]
        for _ in range(n):
            if not vs: break
            v=rng.choice(vs); p=v.co; nn=(v.normal+V((0,0,0.6))).normalized(); L=rng.uniform(0.12,0.3)
            e.cone(p-nn*0.03,p+nn*L,rng.uniform(0.03,0.06),0.0,b,ice,6)
    try:
        jaw=e.bone("jaw","head"); _strands(e,[jaw.name],18,ice,L=(0.08,0.22),r=0.012,seed=3,below=True)
    except KeyError: pass
    return e.save()


def Sirena_Rovescia():
    """la sirena al contrario: pinne a cresta su avambracci e polpacci, branchie scure sul collo, squame che brillano a chiazze"""
    e=Evo("Sirena_Rovescia","Sirena_Rovescia")
    fin=e.newmat("pinne",(0.25,0.55,0.6),0.3,0.2,(0.2,0.5,0.6),1.5); crack(e,"squame",e.newmat("squame_lucenti",(0.5,0.85,0.9),0.1,0.6,(0.3,0.7,0.8),2),6.0,0.04)
    for bn in ("lowerarm01.L","lowerarm01.R","lowerleg01.L","lowerleg01.R"):
        try: b=e.bone(bn)
        except KeyError: continue
        a=b.head_local; t=b.tail_local; d=(t-a); side=V((0,1,0))   # cresta sul lato posteriore
        for i in range(7):
            f=i/6; p=a.lerp(t,0.15+0.7*f); L=0.06+0.05*math.sin(f*math.pi)
            e.cone(p+side*0.02,p+side*(0.02+L)+V((0,0,-0.01)),0.014,0.0,b,fin,5)
    return e.save()


def Strzyga():
    """la strzyga: piume scure sul torso e sulle braccia, occhi d'oro da gufo, artigli ai piedi"""
    e=Evo("Strzyga","Strzyga")
    piume=e.newmat("piume",(0.12,0.1,0.1),0.9); crack(e,"Pelle",piume,3.0,0.16)
    _strands(e,["spine03","spine02","upperarm01.L","upperarm01.R","shoulder01.L","shoulder01.R"],60,piume,L=(0.06,0.16),r=0.012,seed=21)
    hd=e.bone("head"); gold=e.newmat("occhi_gufo",(1,0.8,0.2),0.1,0,(1,0.75,0.2),6)
    for sd in ("L","R"):
        try: eb=e.bone(f"eye.{sd}"); e.sphere(eb.head_local+V((0,-0.012,0)),0.017,hd,gold)
        except KeyError: pass
    art=e.newmat("artigli",(0.1,0.08,0.06),0.4)
    for bn in ("foot.L","foot.R"):
        try: b=e.bone(bn)
        except KeyError: continue
        t=b.tail_local
        for k in (-1,0,1): e.cone(t+V((k*0.03,0.0,0.01)),t+V((k*0.045,-0.09,-0.005)),0.012,0.0,b,art,6)
    return e.save()

def Fata_Spenta():
    """la fata spenta: la luce se n'è andata, restano venature grigie dove brillava, un vestito di petali secchi, polvere di ali"""
    e=Evo("Fata_Spenta","Fata_Spenta")
    vene=e.newmat("vene_spente",(0.25,0.25,0.28),0.6,0,(0.35,0.4,0.5),0.6); crack(e,"Pelle",vene,4.0,0.05)
    pet=e.newmat("petali_secchi",(0.45,0.4,0.3),0.95); sp=e.bone("spine03","spine02"); c=e.center(sp); r=e.extent(sp); rng=random.Random(4)
    pel=e.bone("pelvis_root","pelvis","root"); pc=e.center(pel); pr=e.extent(pel)
    for i in range(22):   # gonna di petali che pende dal bacino
        a=i/22*math.tau; p=pc+V((math.cos(a)*pr*0.85,math.sin(a)*pr*0.6,-0.02)); q=p+V((math.cos(a)*0.06,math.sin(a)*0.05,-rng.uniform(0.2,0.35)))
        e.cone(p,q,0.035,0.012,pel,pet,4)
    for i in range(12):   # corpetto di petali
        a=i/12*math.tau; p=c+V((math.cos(a)*r*0.75,math.sin(a)*r*0.55,0.05)); q=p+V((0,0,-0.16))
        e.cone(p,q,0.028,0.01,sp,pet,4)
    return e.save()

def Berretto_Rosso():
    """il berretto rosso: sangue fresco sul cappello, sulle mani e sugli stivali di ferro; pelle grigia e piagata"""
    e=Evo("Berretto_Rosso","Berretto_Rosso")
    blood=e.newmat("sangue",(0.35,0.02,0.02),0.25); crack(e,"Pelle",e.newmat("piaghe",(0.4,0.25,0.22),0.9),5.0,0.03)
    for bn in ("hand.L","hand.R","lowerarm01.L","lowerarm01.R"):
        try: b=e.bone(bn)
        except KeyError: continue
        vg=e.mesh.vertex_groups.get(b.name)
        if not vg: continue
        me=e.mesh.data; src=e.m("Pelle"); si=[i for i,m in enumerate(me.materials) if m==src][0]; me.materials.append(blood); ti=len(me.materials)-1
        for p in me.polygons:
            if p.material_index==si and all(any(g.group==vg.index and g.weight>0.5 for g in me.vertices[v].groups) for v in p.vertices): p.material_index=ti
    try: e.recolor("cappello",(0.5,0.03,0.02),0.3)
    except Exception: pass
    return e.save()


def Cronomante_Cieco():
    """il cronomante cieco: cappuccio della tunica, benda sugli occhi, rune d'ottone che brillano sulla veste, ingranaggi alla cintura"""
    e=Evo("Cronomante_Cieco","Cronomante_Cieco")
    tun=e.m("tunica") or e.newmat("tunica",(0.15,0.12,0.3),0.9); _hood_evo(e,tun,open_front=True,r_mul=0.72)
    rune=e.newmat("rune_tempo",(0.8,0.6,0.25),0.3,0.8,(0.9,0.6,0.2),3); crack(e,"tunica",rune,5.0,0.03)
    hd=e.bone("head"); benda=e.newmat("benda",(0.1,0.1,0.1),0.9)
    try:
        el=e.bone("eye.L"); er=e.bone("eye.R"); c=(el.head_local+er.head_local)/2+V((0,-0.012,0.0))
        bpy.ops.mesh.primitive_torus_add(major_radius=0.1,minor_radius=0.018,location=c+V((0,0.09,0)),rotation=(math.pi/2,0,0)); t=bpy.context.object; t.scale=(1,0.45,1.0); e.add(t,hd,benda)
    except KeyError: pass
    br=e.m("ottone") or e.newmat("ottone",(0.6,0.45,0.2),0.3,1)
    pel=e.bone("pelvis_root","pelvis","root"); pc=e.center(pel); pr=e.extent(pel)
    for i,a in enumerate((0.3,-0.3,1.9)):   # ingranaggi appesi alla cintura
        p=pc+V((math.sin(a)*pr*0.9,-math.cos(a)*pr*0.75,-0.02)); bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=0.045+0.01*i,depth=0.012,location=p,rotation=(math.pi/2,0,a)); g=bpy.context.object; e.add(g,pel,br)
    return e.save()


def Discensore_Gelato():
    """il discensore congelato: brina che cresce a chiazze, ghiaccioli che pendono da braccia e mento, occhi bianchi"""
    e=Evo("Discensore_Gelato","Discensore_Gelato")
    brina=e.newmat("brina",(0.85,0.93,1.0),0.7); crack(e,"Pelle",brina,3.5,0.12)
    ice=e.newmat("ghiaccioli",(0.7,0.88,1.0),0.05,0,(0.5,0.7,0.9),0.8)
    _strands(e,["lowerarm01.L","lowerarm01.R","jaw","spine02"],26,ice,L=(0.05,0.16),r=0.01,seed=8,below=True)
    try: e.recolor("Occhi",(0.9,0.95,1.0),0.1,0,(0.8,0.9,1.0),2)
    except Exception: pass
    return e.save()

def Discensore_Rango_S():
    """il discensore di rango S: corazza con fregi d'oro, cicatrici di luce dove la Gola lo ha toccato, mantello corto"""
    e=Evo("Discensore_Rango_S","Discensore_Rango_S")
    oro=e.newmat("fregi_oro",(0.9,0.7,0.3),0.25,1.0); 
    for key in ("Pelle","corazza","acciaio","argento"):
        try: crack(e,key,oro,4.0,0.025)
        except Exception: pass
    cic=e.newmat("cicatrici_luce",(0.9,0.6,1.0),0.2,0,(0.8,0.4,1.0),3); crack(e,"Pelle",cic,7.0,0.012)
    sp=e.bone("spine03","spine02"); c=e.center(sp); r=e.extent(sp); mant=e.newmat("mantello_corto",(0.25,0.05,0.08),0.9)
    bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r*1.5,radius2=r*0.9,depth=0.55,end_fill_type='NOTHING',location=(c.x,c.y+r*0.35,c.z-0.12)); cp=bpy.context.object
    import bmesh as _bm; bm=_bm.new(); bm.from_mesh(cp.data); kill=[f for f in bm.faces if f.calc_center_median().y<0.0]; _bm.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(cp.data); bm.free()
    so=cp.modifiers.new("s",'SOLIDIFY'); so.thickness=0.012; bpy.context.view_layer.objects.active=cp; bpy.ops.object.modifier_apply(modifier="s"); e.add(cp,sp,mant)
    return e.save()

def Soldato_di_Domani():
    """il soldato di domani: la corazza ha fessure da cui esce la luce del tempo, e cavi che scendono lungo le braccia"""
    e=Evo("Soldato_di_Domani","Soldato_di_Domani")
    luce=e.newmat("luce_tempo",(0.5,0.4,1.0),0.1,0,(0.45,0.3,1.0),5)
    for key in ("ferro_futuro","Pelle"):
        try: crack(e,key,luce,5.0,0.03)
        except Exception: pass
    cavo=e.newmat("cavi",(0.08,0.08,0.1),0.5,0.3)
    for sd in ("L","R"):
        try:
            a=e.bone(f"upperarm01.{sd}"); b=e.bone(f"lowerarm01.{sd}"); p0=a.head_local+V((0,0.03,0)); p1=a.tail_local+V((0,0.035,0)); p2=b.tail_local+V((0,0.03,0))
            e.cone(p0,p1,0.008,0.008,a,cavo,6); e.cone(p1,p2,0.008,0.008,b,cavo,6)
        except KeyError: pass
    return e.save()


def _water_horse(name):
    """il kelpie: alghe e acqua che gocciolano dal ventre e dalla criniera, occhi verdi di palude, pelle lucida di bagnato"""
    e=Evo(name,name)
    try: e.recolor("Pelle",None,0.15)
    except Exception: pass
    alga=e.newmat("alghe",(0.1,0.25,0.12),0.6); _strands(e,["spine_01","spine_02","spine_03","spine_04","neck0_01","neck0_02","head0"],70,alga,L=(0.1,0.4),r=0.012,seed=12,below=True)
    goccia=e.newmat("acqua",(0.6,0.8,0.85),0.05,0); _strands(e,["spine_02","spine_03","head0"],20,goccia,L=(0.04,0.1),r=0.006,seed=13,below=True)
    try: e.recolor("eye",(0.2,0.9,0.4),0.1,0,(0.2,0.9,0.4),6)
    except Exception: pass
    return e.save()
def Kelpie(): return _water_horse("Kelpie")
def Each_uisge(): return _water_horse("Each_uisge")


def Surtr_Capovolto():
    """Surtr capovolto: la pelle è crosta di lava con crepe che brillano, dalle spalle sale fumo nero, la corona è di brace"""
    e=Evo("Surtr_Capovolto","Surtr_Capovolto"); rng=random.Random(17)
    lava=e.newmat("lava",(1.0,0.45,0.1),0.4,0,(1.0,0.35,0.05),6); crack(e,"Pelle",lava,3.0,0.05)
    crosta=e.newmat("crosta",(0.12,0.08,0.07),1.0); crack(e,"Pelle",crosta,2.0,0.12)
    fumo=e.newmat("fumo",(0.03,0.03,0.03),1.0)
    for bn in ("shoulder01.L","shoulder01.R","head"):
        try: b=e.bone(bn)
        except KeyError: continue
        bc=e.center(b)
        for _ in range(5):
            p=bc+V((rng.uniform(-0.07,0.07),rng.uniform(-0.07,0.07),0.02)); q=p+V((rng.uniform(-0.1,0.1),rng.uniform(-0.1,0.1),rng.uniform(0.25,0.5)))
            e.cone(p,q,0.02,0.0,b,fumo,6)
    for key in ("corona","oro","ferro"):
        try: e.recolor(key,(0.9,0.3,0.05),0.5,0.3,(1.0,0.4,0.05),5); break
        except Exception: pass
    return e.save()


def Qalupalik():
    """la qalupalik: cappuccio dell'amauti con bordo di pelliccia, alghe gelate che gocciolano dalle maniche, mani palmate verde scuro"""
    e=Evo("Qalupalik","Qalupalik")
    fur=e.m("amauti") or e.newmat("amauti",(0.75,0.7,0.6),0.95); _hood_evo(e,fur,open_front=True,r_mul=0.72)
    trim=e.m("bordo") or e.newmat("bordo",(0.35,0.28,0.2),1.0); _strands(e,["head"],40,trim,L=(0.03,0.07),r=0.006,seed=2,pred=lambda v: v.co.y<-0.02)
    alga=e.newmat("alghe_gelate",(0.2,0.35,0.3),0.4); _strands(e,["lowerarm01.L","lowerarm01.R","pelvis_root"],24,alga,L=(0.08,0.25),r=0.008,seed=6,below=True)
    palm=e.newmat("palme",(0.12,0.25,0.18),0.5)
    for bn in ("hand.L","hand.R"):
        try: b=e.bone(bn); c=e.center(b); r=e.extent(b); e.sphere(c+V((0,-r*0.3,0)),r*0.55,b,palm,scale=(1.2,1.0,0.25))
        except KeyError: pass
    return e.save()


def Annis_Faccia_Blu():
    """Annis faccia blu: scialle a cappuccio di stracci neri, capelli grigi e radi, verruche scure, denti di ferro"""
    e=Evo("Annis_Faccia_Blu","Annis_Faccia_Blu")
    rag=e.newmat("stracci",(0.06,0.05,0.06),1.0); _hood_evo(e,rag,open_front=True,r_mul=0.74)
    hair=e.newmat("capelli_grigi",(0.6,0.6,0.58),0.7); hd=e.bone("head"); c=e.center(hd)
    _strands(e,["head"],30,hair,L=(0.15,0.4),r=0.005,seed=9,pred=lambda v: v.co.z>c.z-0.02 and v.normal.z<0.5 and v.co.y>c.y-0.02)
    crack(e,"Pelle",e.newmat("verruche",(0.1,0.12,0.2),0.8),9.0,0.015)
    try: e.recolor("Denti",(0.3,0.3,0.32),0.3,1.0)
    except Exception: pass
    return e.save()


def Leshy_Antico():
    """il leshy antico: corteccia screpolata con linfa che brilla verde, muschio che pende, funghi sulle spalle, occhi di lucciola"""
    e=Evo("Leshy_Antico","Leshy_Antico"); rng=random.Random(23)
    linfa=e.newmat("linfa",(0.4,0.9,0.3),0.3,0,(0.3,0.9,0.2),4); crack(e,"Pelle",linfa,6.0,0.02)
    cort=e.newmat("corteccia_scura",(0.12,0.09,0.06),1.0); crack(e,"Pelle",cort,2.2,0.14)
    moss=e.newmat("muschio_pendente",(0.3,0.5,0.15),0.9); _strands(e,["lowerarm01.L","lowerarm01.R","upperarm01.L","upperarm01.R","spine02","spine03","head"],55,moss,L=(0.1,0.35),r=0.01,seed=5,below=True)
    fungo=e.newmat("funghi",(0.8,0.55,0.3),0.7); gambo=e.newmat("gambo",(0.9,0.85,0.75),0.8)
    for bn,n in (("shoulder01.L",4),("shoulder01.R",4),("spine03",5),("head",3)):
        try: b=e.bone(bn)
        except KeyError: continue
        vg=e.mesh.vertex_groups.get(b.name)
        if not vg: continue
        vs=[v for v in e.mesh.data.vertices if any(g.group==vg.index and g.weight>0.6 for g in v.groups) and v.normal.z>0.2]
        for _ in range(n):
            if not vs: break
            v=rng.choice(vs); p=v.co; nn=v.normal; h=rng.uniform(0.03,0.07); r=rng.uniform(0.02,0.045)
            e.cone(p,p+nn*h,0.008,0.008,b,gambo,6); e.cone(p+nn*h,p+nn*(h+r*0.6),r,0.0,b,fungo,8)
    return e.save()


def Hobgoblin():
    """l'hobgoblin: pittura di guerra rossa, collana di teschi, cicatrici chiare, pelle più scura dei goblin"""
    e=Evo("Hobgoblin","Hobgoblin")
    paint=e.newmat("pittura_guerra",(0.6,0.05,0.05),0.8); crack(e,"Pelle",paint,2.0,0.06)
    scar=e.newmat("cicatrici",(0.55,0.7,0.45),0.9); crack(e,"Pelle",scar,9.0,0.012)
    bone=e.newmat("teschi",(0.85,0.8,0.7),0.6); sp=e.bone("spine03","spine02"); c=e.center(sp); r=e.extent(sp)
    try:
        nk=props.skull_necklace(c+V((0,0,r*0.35)),r*0.75,m_bone=bone,n=7); e.add(nk,sp,bone)
    except Exception as ex: print("collana:",ex)
    return e.save()


def Goblin():
    """il goblin: fango e sporco a chiazze, strisce di pittura gialla, un orecchino d'osso, denti gialli"""
    e=Evo("Goblin","Goblin")
    crack(e,"Pelle",e.newmat("fango",(0.2,0.18,0.1),1.0),4.0,0.05); crack(e,"Pelle",e.newmat("pittura_gialla",(0.8,0.7,0.1),0.8),2.5,0.03)
    bone=e.newmat("osso",(0.85,0.8,0.7),0.6); hd=e.bone("head"); c=e.center(hd); r=e.extent(hd)
    try:
        bpy.ops.mesh.primitive_torus_add(major_radius=0.018,minor_radius=0.004,location=c+V((r*0.95,0.0,-r*0.15)),rotation=(0,math.pi/2,0)); t=bpy.context.object; e.add(t,hd,bone)
    except Exception: pass
    try: e.recolor("Denti",(0.75,0.7,0.4),0.6)
    except Exception: pass
    return e.save()


def Capitano_Ossa():
    """il capitano d'ossa: mantello lacero rosso scuro, ruggine sulle piastre, sale cristallizzato sulle ossa"""
    e=Evo("Capitano_Ossa","Capitano_Ossa")
    try: crack(e,"iron",e.newmat("ruggine",(0.35,0.15,0.08),1.0),5.0,0.08)
    except Exception: pass
    try: crack(e,"bone",e.newmat("sale_cristalli",(0.95,0.95,0.9),0.3),6.0,0.05)
    except Exception: pass
    sp=e.bone("spine03","spine02"); c=e.center(sp); r=e.extent(sp); mant=e.newmat("mantello_lacero",(0.3,0.05,0.06),0.95)
    bpy.ops.mesh.primitive_cone_add(vertices=20,radius1=r*1.6,radius2=r*0.95,depth=0.8,end_fill_type='NOTHING',location=(c.x,c.y+r*0.35,c.z-0.25)); cp=bpy.context.object
    import bmesh as _bm; bm=_bm.new(); bm.from_mesh(cp.data); rng=random.Random(2)
    kill=[f for f in bm.faces if f.calc_center_median().y<0.0 or (f.calc_center_median().z<-0.25 and rng.random()<0.45)]   # davanti aperto, orlo strappato
    _bm.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(cp.data); bm.free()
    so=cp.modifiers.new("s",'SOLIDIFY'); so.thickness=0.012; bpy.context.view_layer.objects.active=cp; bpy.ops.object.modifier_apply(modifier="s"); e.add(cp,sp,mant)
    return e.save()


def Scheletro_Sale():
    """lo scheletro di sale: cristalli di sale che crescono dalle ossa (spalle, costole, cranio), ossa incrostate di bianco"""
    e=Evo("Scheletro_Sale","Scheletro_Sale"); rng=random.Random(31)
    try: crack(e,"bone",e.newmat("incrostazione",(0.97,0.97,0.93),0.35),4.0,0.12)
    except Exception: pass
    salt=e.newmat("cristalli_sale",(0.98,0.98,0.95),0.08,0,(0.9,0.9,0.85),0.3)
    for bn,n in (("shoulder01.L",4),("shoulder01.R",4),("spine03",5),("spine02",4),("head",4),("upperleg01.L",2),("upperleg01.R",2)):
        try: b=e.bone(bn)
        except KeyError: continue
        vg=e.mesh.vertex_groups.get(b.name)
        if not vg: continue
        vs=[v for v in e.mesh.data.vertices if any(g.group==vg.index and g.weight>0.6 for g in v.groups)]
        for _ in range(n):
            if not vs: break
            v=rng.choice(vs); p=v.co; nn=v.normal; L=rng.uniform(0.05,0.14); r=rng.uniform(0.012,0.028)
            e.cone(p-nn*0.01,p+nn*L,r,r*0.35,b,salt,6)
    return e.save()


def Salamandra_Brina():
    """la salamandra di brina: cresta di cristalli di ghiaccio lungo la schiena e la coda, brina a chiazze, ghiaccioli sotto il mento"""
    e=Evo("Salamandra_Brina","Salamandra_Brina"); rng=random.Random(41)
    try: crack(e,"skin",e.newmat("brina",(0.85,0.92,1.0),0.6),5.0,0.08)
    except Exception: pass
    ice=e.newmat("cristalli",(0.75,0.9,1.0),0.05,0,(0.5,0.75,1.0),0.6)
    for bn in ("spine_01","spine_02","spine_03","spine_04","neck0_01","tail_01","tail_02","tail_03"):
        try: b=e.bone(bn)
        except KeyError: continue
        vg=e.mesh.vertex_groups.get(b.name)
        if not vg: continue
        vs=[v for v in e.mesh.data.vertices if any(g.group==vg.index and g.weight>0.6 for g in v.groups) and v.normal.z>0.6]
        for _ in range(3):
            if not vs: break
            v=rng.choice(vs); p=v.co; L=rng.uniform(0.05,0.14); e.cone(p-V((0,0,0.01)),p+V((0,0,L)),rng.uniform(0.012,0.025),0.0,b,ice,6)
    try: _strands(e,["jaw0","head0"],10,ice,L=(0.03,0.08),r=0.006,seed=4,below=True)
    except Exception: pass
    return e.save()


def Gashadokuro():
    """il gashadokuro: catene arrugginite che pendono dalle costole, muschio e terra sulle ossa, occhi di fuoco fatuo"""
    e=Evo("Gashadokuro","Gashadokuro")
    try: crack(e,"bone",e.newmat("terra_ossa",(0.3,0.25,0.18),1.0),3.0,0.1)
    except Exception: pass
    iron=e.newmat("catene_ruggine",(0.3,0.18,0.12),0.8,0.6); sp=e.bone("spine03","spine02"); c=e.center(sp); r=e.extent(sp); rng=random.Random(8)
    for k in range(4):
        a=(k/4)*math.tau+0.4; p0=c+V((math.cos(a)*r*0.8,math.sin(a)*r*0.6,-r*0.2)); p1=p0+V((rng.uniform(-0.1,0.1),rng.uniform(-0.1,0.1),-rng.uniform(0.5,1.0)))
        try: ch=props.chains([p0,(p0+p1)/2+V((0.05,0,0)),p1],0.025,iron); e.add(ch,sp,iron)
        except Exception as ex: print("catena",ex)
    try: e.recolor("eye",(0.5,0.9,1.0),0.1,0,(0.4,0.9,1.0),8)
    except Exception: pass
    return e.save()


def Barghest():
    """il barghest: fumo nero che sale dalla schiena, occhi di brace, zampe che bruciano"""
    e=Evo("Barghest","Barghest"); rng=random.Random(51)
    fumo=e.newmat("fumo_nero",(0.02,0.02,0.02),1.0)
    for bn in ("spine_02","spine_03","neck0_01","head0"):
        try: b=e.bone(bn)
        except KeyError: continue
        bc=e.center(b)
        for _ in range(5):
            p=bc+V((rng.uniform(-0.08,0.08),rng.uniform(-0.1,0.1),0.05)); q=p+V((rng.uniform(-0.1,0.1),rng.uniform(-0.1,0.1),rng.uniform(0.2,0.45)))
            e.cone(p,q,0.018,0.0,b,fumo,6)
    try: e.recolor("eye",(1.0,0.4,0.05),0.1,0,(1.0,0.35,0.05),10)
    except Exception: pass
    brace=e.newmat("brace_zampe",(1.0,0.3,0.05),0.5,0,(1.0,0.3,0.05),4)
    for bn in ("legFL_03","legFR_03","legBL_03","legBR_03"):
        try: b=e.bone(bn); vg=e.mesh.vertex_groups.get(b.name)
        except KeyError: continue
        if not vg: continue
        me=e.mesh.data; src=e.m("skin")
        if not src: break
        si=[i for i,m in enumerate(me.materials) if m==src][0]; me.materials.append(brace); ti=len(me.materials)-1
        for p in me.polygons:
            if p.material_index==si and all(any(g.group==vg.index and g.weight>0.5 for g in me.vertices[v].groups) for v in p.vertices) and abs(noise.noise(p.center*8))<0.25: p.material_index=ti
    return e.save()

def Lupo_Basalto():
    """il lupo di basalto: crepe di lava sulla pelle di pietra, cresta di scaglie di ossidiana, occhi arancio"""
    e=Evo("Lupo_Basalto","Lupo_Basalto")
    try: crack(e,"skin",e.newmat("lava_lupo",(1.0,0.4,0.05),0.4,0,(1.0,0.3,0.05),5),4.0,0.03)
    except Exception: pass
    try: e.recolor("eye",(1.0,0.5,0.1),0.1,0,(1.0,0.45,0.1),8)
    except Exception: pass
    return e.save()

def Ricordo_Mangiato():
    e=Evo("Ricordo_Mangiato","Ricordo_Mangiato")
    sh=e.newmat("frammenti",(0.75,0.8,0.9),0.1,0,(0.4,0.5,0.7),3); rng=random.Random(9)
    for bn in ("spine02","spine03","head","upperarm01.L","upperarm01.R","upperleg01.L"):
        if bn not in e.rig.data.bones: continue
        b=e.rig.data.bones[bn]; c=e.center(b); r=e.extent(b)
        for k in range(5):   # pezzi di ricordo che si staccano e gli fluttuano attorno
            d=V((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-0.5,1))).normalized(); p=c+d*r*rng.uniform(1.3,1.9)
            e.cone(p,p+V((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-1,1))).normalized()*r*0.35,r*0.12,0,b,sh,4)
    return e.save()

def Dente_del_Patto():
    e=Evo("Dente_del_Patto","Dente_del_Patto")
    islands_except_largest(e,"Pelle",e.newmat("denti",(0.92,0.88,0.76),0.3))
    e.recolor("Pelle",(0.55,0.22,0.24),0.35)                                                # carne di gengiva
    return e.save()

def La_Prima_Gola():
    e=Evo("La_Prima_Gola","La_Prima_Gola")
    void=e.newmat("gola_vuoto",(0.0,0.0,0.0),1.0); teeth=e.m("denti")
    hd=e.bone("head"); c=e.center(hd); r=e.extent(hd)
    front=min((v.co.y for v in e.mesh.data.vertices if (v.co.xz-c.xz).length<r*0.5),default=c.y-r)
    mc=V((c.x,front-r*0.02,c.z))
    e.sphere(mc,r*0.62,hd,void,(1,0.25,1))                                                   # il viso è un buco nero
    for ring,(rr,L,n) in enumerate(((0.66,0.32,22),(0.45,0.26,16))):                        # due corone di denti verso il centro
        for k in range(n):
            a=k/n*math.tau+ring*0.15; p=mc+V((math.cos(a)*r*rr,-r*0.05*(1-ring),math.sin(a)*r*rr))
            e.cone(p,p+V((-math.cos(a)*r*L,r*0.12,-math.sin(a)*r*L)),r*0.06,0,hd,teeth,6)
    return e.save()

def _strands(e, bones, n, mt, L=(0.2,0.45), r=0.012, seed=1, below=False, pred=None):
    """ciocche/alghe che pendono dalla PELLE delle ossa indicate (partono da un vertice vero, scendono mosse)"""
    rng=random.Random(seed); pools={}
    for bn in bones:
        vg=e.mesh.vertex_groups.get(bn)
        if not vg or bn not in e.rig.data.bones: continue
        pools[bn]=[v for v in e.mesh.data.vertices if any(g.group==vg.index and g.weight>0.6 for g in v.groups) and (v.normal.z<0.3 if below else True) and (pred is None or pred(v))]
    keys=[k for k,v in pools.items() if v]
    for _ in range(n):
        if not keys: return
        bn=rng.choice(keys); v=rng.choice(pools[bn]); b=e.rig.data.bones[bn]
        p=v.co+v.normal*0.004; ln=rng.uniform(*L)
        q=p+v.normal*0.02+V((rng.uniform(-0.03,0.03),rng.uniform(-0.03,0.03),-ln)); mid=(p+q)/2+v.normal*0.015
        e.cone(p,mid,r,r*0.7,b,mt,6); e.cone(mid,q,r*0.7,0.0,b,mt,6)

def Yuki_Onna():
    e=Evo("Yuki_Onna","Yuki_Onna")
    e.recolor("Pelle",(0.62,0.7,0.82),0.25); e.recolor("kimono",(0.97,0.98,1.0),0.5,0,(0.2,0.25,0.35),1.5); e.recolor("hair",(0.015,0.015,0.02),0.35)
    crack(e,"Pelle",e.newmat("brina",(0.7,0.85,1.0),0.1,0,(0.4,0.7,1.0),4),3.5,0.03)
    ice=e.newmat("ghiaccioli",(0.75,0.9,1.0),0.05,0,(0.2,0.4,0.6),2)
    # kimono vero: gonna lunga che si allarga fino a terra e maniche larghe che pendono (pezzi rigidi: lei fluttua, non cammina)
    km=e.m("kimono"); mn,mx=e.bbox(); Hh=mx.z-mn.z; zw=mn.z+0.56*Hh
    ws=[v.co for v in e.mesh.data.vertices if abs(v.co.z-zw)<0.02 and abs(v.co.x)<0.2*Hh/1.75]; rw=max((V((v.x,v.y,0)).length for v in ws),default=0.15)+0.008
    pel=e.bone("pelvis_root","spine05","root")
    bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=rw*1.9,radius2=rw,depth=zw-mn.z-0.02,end_fill_type='NOTHING',location=(0,0.01,(zw+mn.z+0.02)/2))
    sk=bpy.context.object; so=sk.modifiers.new("s",'SOLIDIFY'); so.thickness=0.012
    bm=bmesh.new(); bm.from_mesh(sk.data)
    for v in bm.verts:   # pieghe verticali
        a=math.atan2(v.co.y,v.co.x); f=1+0.05*math.sin(a*14)*(0.5-v.co.z/(zw-mn.z))
        v.co.x*=f; v.co.y*=f
    bm.to_mesh(sk.data); bm.free(); e.add(sk,pel,km)
    for s_,sx in (("L",1),("R",-1)):
        b=e.rig.data.bones.get(f"lowerarm01.{s_}")
        if not b: continue
        c=e.center(b); bpy.ops.mesh.primitive_cone_add(vertices=20,radius1=0.13,radius2=0.05,depth=0.42,end_fill_type='NOTHING',location=c+V((0,0.02,-0.16)))
        sl=bpy.context.object; sl.modifiers.new("s",'SOLIDIFY').thickness=0.008; e.add(sl,b,km)
    obi=e.newmat("obi",(0.35,0.55,0.75),0.4); bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=rw+0.004,depth=0.09,location=(0,0.01,zw+0.03)); e.add(bpy.context.object,pel,obi)
    return e.save()

def Annegata():
    e=Evo("Annegata","Annegata")
    e.recolor("Pelle",(0.5,0.6,0.62),0.15); e.recolor("veste",(0.35,0.4,0.38),0.2); e.recolor("hair",(0.05,0.07,0.05),0.2)
    alga=e.newmat("alghe",(0.06,0.2,0.1),0.4); drop=e.newmat("gocce",(0.7,0.85,0.9),0.02,0,(0.05,0.1,0.12),1)
    _strands(e,["head","upperarm01.L","upperarm01.R","spine03","spine02"],22,alga,(0.15,0.4),0.014,7)
    _strands(e,["hand_l","hand_r","head"],12,drop,(0.03,0.06),0.008,9)
    crack(e,"Pelle",e.newmat("vene_annegata",(0.15,0.2,0.35),0.3),5.0,0.04)
    return e.save()

def Annegato_Sospeso():
    e=Evo("Annegato_Sospeso","Annegato_Sospeso")
    e.recolor("Pelle",(0.48,0.56,0.58),0.15)
    alga=e.m("alga") or e.newmat("alghe",(0.06,0.2,0.1),0.4)
    _strands(e,["head","upperarm01.L","upperarm01.R","spine03","upperleg01.L","upperleg01.R"],26,alga,(0.2,0.55),0.014,11)
    crack(e,"Pelle",e.newmat("vene_annegato",(0.15,0.2,0.35),0.3),5.0,0.04)
    return e.save()

def Ghoul():
    e=Evo("Ghoul","Ghoul")
    e.recolor("Pelle",(0.45,0.47,0.4),0.45)
    crack(e,"Pelle",e.newmat("marcio",(0.25,0.08,0.06),0.3),3.0,0.06)            # chiazze di carne marcia
    crack(e,"Pelle",e.newmat("costole_esposte",(0.82,0.78,0.65),0.5),7.0,0.025)   # ossa che affiorano
    return e.save()

def Ghoul_Anziano():
    e=Evo("Ghoul_Anziano","Ghoul_Anziano")
    e.recolor("Pelle",(0.38,0.4,0.36),0.5)
    crack(e,"Pelle",e.newmat("marcio",(0.2,0.06,0.05),0.3),2.6,0.07)
    crack(e,"Pelle",e.newmat("costole_esposte",(0.82,0.78,0.65),0.5),6.0,0.03)
    eye=e.newmat("occhi_fame",(1.0,0.75,0.2),0.1,0,(1.0,0.7,0.15),8)
    hd=e.bone("head"); c=e.center(hd); r=e.extent(hd)
    for sx in(1,-1): e.sphere(c+V((sx*r*0.32,-r*0.85,r*0.15)),r*0.09,hd,eye)                # occhi gialli che brillano di fame
    return e.save()

def Re_dei_Goblin():
    """il re: mantello rosso strappato dalle spalle ai polpacci, cintura di teschi-trofeo (di discensori)"""
    e=Evo("Re_dei_Goblin","Re_dei_Goblin")
    red=e.newmat("mantello_re",(0.45,0.04,0.04),0.8); bone=e.newmat("trofei",(0.85,0.8,0.68),0.5)
    sp=e.bone("spine02","spine03"); mn,mx=e.bbox(); Hh=mx.z-mn.z
    back=max(v.co.y for v in e.mesh.data.vertices if abs(v.co.z-(mn.z+0.78*Hh))<0.03 and abs(v.co.x)<0.12)   # schiena (+Y)
    top=mn.z+0.8*Hh; bot=mn.z+0.22*Hh; w=0.26*Hh/1.9
    me=bpy.data.meshes.new("cape"); bm=bmesh.new(); rows=[]
    for i in range(9):
        t=i/8; z=top+(bot-top)*t; ww=w*(1+0.6*t); row=[]
        for j in range(9):
            u=j/8-0.5; x=u*2*ww; y=back+0.03+0.07*t+0.03*math.cos(u*3.1)
            if t>0.8 and (j%3==1): z2=z+0.05*Hh/1.9   # orlo strappato
            else: z2=z
            row.append(bm.verts.new((x,y,z2)))
        rows.append(row)
    for i in range(8):
        for j in range(8): bm.faces.new((rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j]))
    bm.to_mesh(me); bm.free(); cape=bpy.data.objects.new("cape",me); bpy.context.collection.objects.link(cape)
    cape.modifiers.new("s",'SOLIDIFY').thickness=0.015; e.add(cape,sp,red)
    pel=e.bone("pelvis_root","spine05","root"); zb=mn.z+0.53*Hh
    ring=[v.co for v in e.mesh.data.vertices if abs(v.co.z-zb)<0.02 and abs(v.co.x)<0.3]
    for k in range(7):
        a=-1.2+2.4*k/6; d=V((math.sin(a),-math.cos(a),0)); rr=max((V((v.x,v.y,0)).dot(d) for v in ring),default=0.18)
        p=V((0,0,zb))+d*(rr+0.04); e.sphere(p,0.055*Hh/1.9,pel,bone,(0.9,1,1.05))
    return e.save()

ALL=[Barghest,Lupo_Basalto,Gashadokuro,Salamandra_Brina,Scheletro_Sale,Capitano_Ossa,Goblin,Hobgoblin,Leshy_Antico,Annis_Faccia_Blu,Qalupalik,Surtr_Capovolto,Kelpie,Each_uisge,Discensore_Gelato,Discensore_Rango_S,Soldato_di_Domani,Cronomante_Cieco,Strzyga,Fata_Spenta,Berretto_Rosso,Sirena_Rovescia,Jotun_Caldera,Il_Pastore_Pietrificato,Esploratore_Smarrito,Pellegrino_Senza_Volto,Il_Patto,Cavalcatura_Cavallo,Cavalcatura_Cervo,Cavalcatura_Cinghiale,Statua_che_Respira,Madre_di_Pietra,Il_Tuo_Riflesso,Cieco_Luminoso,Vecchio_Bambino,Golem_di_Muschio,Ombra_Staccata,Ricordo_Mangiato,Dente_del_Patto,La_Prima_Gola,Yuki_Onna,Annegata,Annegato_Sospeso,Ghoul,Ghoul_Anziano,Re_dei_Goblin]
if __name__=="__main__":
    names=sys.argv[1:]
    for f in (ALL if not names else [f for f in ALL if f.__name__ in names]):
        try: f()
        except Exception as ex:
            import traceback; print("FAIL",f.__name__,ex); traceback.print_exc()
