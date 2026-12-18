"""FORME EVOLUTE dei boss: parte dal .blend del corpo base (stesse ossa, stesse animazioni), ricolora i materiali,
aggiunge pezzi rigidi pesati su un osso e riesporta come SK_<Forma_Evoluta>.fbx.
Ogni forma evoluta deve leggersi diversa a colpo d'occhio: palette nuova + un dettaglio forte che fa 'aura'."""
import sys, math, random; sys.path.insert(0,'./bl')
import bpy, bmesh
from mathutils import Vector as V
from creature import export_rig_fbx, OUT
import props

class Evo:
    def __init__(self, base, new):
        bpy.ops.wm.open_mainfile(filepath=f"./bl/blend/{base}.blend")
        self.base=base; self.new=new
        self.rig=bpy.data.objects["Armature"]; self.mesh=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==self.rig or o.type=='MESH'][0]
        if base==new and self.rig.get("gola_refined"): raise RuntimeError(f"{base}: già rifinito una volta (rilanciare refine accumulerebbe le parti). Rigenera prima la base con monsters_v*.py + add_command.py")
        self.extra=[]
    def m(self, key):
        for mt in self.mesh.data.materials:
            if mt and (mt.name==f"M_{self.base}_{key}" or mt.name==key): return mt
        return None
    def recolor(self, key, col=None, rough=None, metal=None, emit=None, strength=4.0):
        mt=self.m(key)
        if not mt: print("  (manca materiale",key,")"); return
        b=mt.node_tree.nodes.get("Principled BSDF")
        if col: b.inputs["Base Color"].default_value=(*col,1); mt.diffuse_color=(*col,1)
        if rough is not None: b.inputs["Roughness"].default_value=rough
        if metal is not None: b.inputs["Metallic"].default_value=metal
        if emit: b.inputs["Emission Color"].default_value=(*emit,1); b.inputs["Emission Strength"].default_value=strength
        return mt
    def newmat(self, key, col, rough=0.5, metal=0.0, emit=None, strength=4.0):
        mt=bpy.data.materials.new(f"M_{self.new}_{key}"); mt.use_nodes=True; b=mt.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal; mt.diffuse_color=(*col,1)
        if emit: b.inputs["Emission Color"].default_value=(*emit,1); b.inputs["Emission Strength"].default_value=strength
        return mt
    def bone(self, *names):
        bs=self.rig.data.bones
        for n in names:
            if n in bs: return bs[n]
        for n in names:
            for b in bs:
                if n.lower() in b.name.lower(): return b
        raise KeyError(names)
    def center(self, bone):
        """baricentro dei vertici pesati su quell'osso (dove sta davvero la carne)"""
        vg=self.mesh.vertex_groups.get(bone.name)
        if not vg: return (bone.head_local+bone.tail_local)/2
        i=vg.index; acc=V((0,0,0)); n=0
        for v in self.mesh.data.vertices:
            for g in v.groups:
                if g.group==i and g.weight>0.5: acc+=v.co; n+=1
        return acc/n if n else (bone.head_local+bone.tail_local)/2
    def extent(self, bone):
        vg=self.mesh.vertex_groups.get(bone.name); c=self.center(bone); r=0.0
        if vg:
            i=vg.index
            for v in self.mesh.data.vertices:
                if any(g.group==i and g.weight>0.5 for g in v.groups): r=max(r,(v.co-c).length)
        return r or (bone.tail_local-bone.head_local).length*0.5
    def add(self, obj, bone, mt):
        bpy.context.view_layer.objects.active=obj; obj.select_set(True); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        obj.data.materials.clear(); obj.data.materials.append(mt)
        for p in obj.data.polygons: p.use_smooth=True
        vg=obj.vertex_groups.new(name=bone.name); vg.add(list(range(len(obj.data.vertices))),1.0,'REPLACE')
        self.extra.append(obj); return obj
    def sphere(self, loc, r, bone, mt, scale=(1,1,1)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=18,ring_count=10); o=bpy.context.object; o.scale=scale; return self.add(o,bone,mt)
    def cone(self, a, b, r1, r2, bone, mt, v=10): return self.add(props._cone(V(a),V(b),r1,r2,v),bone,mt)
    def bbox(self):
        vs=[v.co for v in self.mesh.data.vertices]; mn=V([min(v[i] for v in vs) for i in range(3)]); mx=V([max(v[i] for v in vs) for i in range(3)]); return mn,mx
    def save(self):
        if self.extra:
            bpy.ops.object.select_all(action='DESELECT')
            for o in self.extra: o.select_set(True)
            self.mesh.select_set(True); bpy.context.view_layer.objects.active=self.mesh; bpy.ops.object.join()
        for mt in self.mesh.data.materials:
            if mt and mt.name.startswith(f"M_{self.base}_"): mt.name=mt.name.replace(f"M_{self.base}_",f"M_{self.new}_")
        self.mesh.name="SK_"+self.new; self.mesh.data.name="SK_"+self.new
        if self.base==self.new: self.rig["gola_refined"]=1
        bpy.ops.wm.save_as_mainfile(filepath=f"./bl/blend/{self.new}.blend")
        path=f"{OUT}/Creatures/SK_{self.new}.fbx"; export_rig_fbx(self.rig,self.mesh,path); print("OK",self.new,len(self.mesh.data.vertices)); return path

# ------------------------------------------------------------------ forme evolute
def Cuore_di_Ghiaccio_Rovente():
    e=Evo("Cuore_di_Ghiaccio","Cuore_di_Ghiaccio_Rovente")
    e.recolor("ghiaccio",(0.95,0.32,0.06),0.15,0,(1.0,0.3,0.03),5)       # il ghiaccio è diventato vetro fuso
    e.recolor("cuore",(1,0.85,0.5),0.1,0,(1.0,0.75,0.35),12)             # il cuore è bianco-caldo
    e.recolor("skin",(0.05,0.04,0.04),0.85)                              # carne carbonizzata
    return e.save()

def Surtr_dalla_Fiamma_Nera():
    e=Evo("Surtr_Capovolto","Surtr_dalla_Fiamma_Nera")
    e.recolor("fiamma_nera",(0.08,0.0,0.15),0.3,0,(0.45,0.05,1.0),9)
    e.recolor("ossidiana",(0.015,0.015,0.02),0.08,0.4)
    e.recolor("Pelle",(0.06,0.045,0.05),0.6)
    fl=e.newmat("corona",(0.05,0.0,0.1),0.3,0,(0.55,0.1,1.0),10)
    hd=e.bone("head"); c=e.center(hd); r=e.extent(hd)
    for k in range(9):                                                   # corona di fiamme nere
        a=k/9*math.tau; b=c+V((math.cos(a)*r*0.7,math.sin(a)*r*0.7,r*0.55))
        e.cone(b,b+V((math.cos(a)*r*0.35,math.sin(a)*r*0.35,r*(1.3+0.5*(k%2)))),r*0.16,0,hd,fl,8)
    return e.save()

def Il_Patto_Spezzato():
    e=Evo("Il_Patto","Il_Patto_Spezzato")
    e.recolor("skin",(0.1,0.08,0.06),0.5)
    e.recolor("cuore",(0.9,0.6,0.15),0.2,0.6,(1.0,0.55,0.1),10)
    gold=e.newmat("schegge",(0.85,0.6,0.2),0.25,1.0,(0.9,0.5,0.1),3)
    mn,mx=e.bbox(); b=e.rig.data.bones[0]; rng=random.Random(3); rad=max(mx.x-mn.x,mx.y-mn.y)*0.5; cx=(mn+mx)/2
    for k in range(18):                                                  # schegge d'oro del contratto infranto che orbitano attorno al corpo
        a=rng.random()*math.tau; z=rng.uniform(mn.z+0.25*(mx.z-mn.z),mx.z*0.95); p=V((cx.x+math.cos(a)*rad*1.6,cx.y+math.sin(a)*rad*1.6,z))
        d=V((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-1,1))).normalized(); L=rad*rng.uniform(0.25,0.45)
        e.cone(p-d*L,p+d*L,L*0.35,0,b,gold,4)
    return e.save()

def Ouroboros_Spezzato():
    e=Evo("Ouroboros_di_Cenere","Ouroboros_Spezzato")
    e.recolor("skin",(0.08,0.065,0.06),0.9)
    e.recolor("scuti",(0.9,0.3,0.05),0.4,0,(1.0,0.32,0.04),5)            # ogni scaglia è una brace
    e.recolor("ventre",(0.25,0.08,0.03),0.6,0,(0.6,0.12,0.02),2)
    e.recolor("eye",(1,1,0.9),0.1,0,(1,0.95,0.7),10)
    return e.save()

def Chimera_dai_Tre_Cuori():
    e=Evo("Chimera","Chimera_dai_Tre_Cuori")
    e.recolor("skin",(0.22,0.1,0.07),0.55)
    e.recolor("horn",(0.08,0.06,0.05),0.3)
    heart=e.newmat("cuori",(0.6,0.03,0.03),0.25,0,(1.0,0.08,0.05),8); rib=e.newmat("costole",(0.85,0.8,0.7),0.4)
    b=e.bone("spine_04","chest"); zc=e.bone("legFL_01").head_local.z-0.12
    pts=[v.co for v in e.mesh.data.vertices if abs(v.co.x)<0.15 and abs(v.co.z-zc)<0.1]
    front=min(p.y for p in pts); r=0.14
    # tre cuori che pulsano fuori dal petto squarciato, tra le zampe anteriori, con le costole aperte come una gabbia
    for dx,dz in ((-0.17,0.06),(0.17,0.06),(0.0,-0.13)):
        e.sphere(V((dx,front+0.04,zc+dz)),r,b,heart,(1,0.8,1.15))
    for sx in(1,-1):
        for k in range(3):
            z=zc+0.18-0.14*k; e.cone(V((sx*0.12,front+0.12,z)),V((sx*0.36,front-0.12,z+0.07)),0.025,0.006,b,rib,6)
    return e.save()

def Re_delle_Ossa_Cave():
    e=Evo("Gashadokuro","Re_delle_Ossa_Cave")
    e.recolor("bone",(0.22,0.19,0.15),0.6)
    e.recolor("M_Occhi",(0.2,0.5,1.0),0.1,0,(0.3,0.65,1.0),12)
    gold=e.newmat("corona",(0.85,0.62,0.22),0.25,1.0)
    soul=e.newmat("fuoco_anime",(0.1,0.3,0.6),0.2,0,(0.3,0.7,1.0),8)
    hd=e.bone("head"); c=e.center(hd); r=e.extent(hd)
    for k in range(10):
        a=k/10*math.tau; b=c+V((math.cos(a)*r*0.72,math.sin(a)*r*0.72,r*0.62))
        e.cone(b,b+V((math.cos(a)*r*0.12,math.sin(a)*r*0.12,r*(0.55+0.3*(k%2)))),r*0.1,0,hd,gold,6)
        if k%2==0: e.sphere(b+V((0,0,r*(0.95))),r*0.07,hd,soul)
    bpy.ops.mesh.primitive_torus_add(major_radius=r*0.74,minor_radius=r*0.06,location=c+V((0,0,r*0.6))); e.add(bpy.context.object,hd,gold)
    return e.save()

def Cronomante_che_Vede():
    e=Evo("Cronomante_Cieco","Cronomante_che_Vede")
    e.recolor("M_Occhi",(1,0.8,0.3),0.1,0,(1,0.75,0.25),14)
    e.recolor("tunica",(0.05,0.07,0.2),0.7); e.recolor("ottone",(0.9,0.7,0.3),0.2,1.0)
    eye=e.newmat("occhi_tempo",(1,0.85,0.4),0.1,0,(1,0.8,0.3),10); iris=e.newmat("iride",(0.02,0.02,0.02),0.2)
    hd=e.bone("head"); c=e.center(hd); r=e.extent(hd)
    for k in range(12):                                                  # dodici occhi come le ore, in cerchio dietro la testa
        a=k/12*math.tau; p=c+V((math.cos(a)*r*1.7,r*0.6,math.sin(a)*r*1.7+r*0.2))
        e.sphere(p,r*0.13,hd,eye); e.sphere(p+V((0,-r*0.1,0)),r*0.06,hd,iris)
    bpy.ops.mesh.primitive_torus_add(major_radius=r*1.7,minor_radius=r*0.03,location=c+V((0,r*0.65,r*0.2)),rotation=(math.pi/2,0,0)); e.add(bpy.context.object,hd,e.m("ottone") or eye)
    return e.save()

def Il_Pastore_che_Cammina():
    e=Evo("Il_Pastore_Pietrificato","Il_Pastore_che_Cammina")
    e.recolor("Pelle",(0.38,0.36,0.33),0.9)
    e.recolor("lichene",(0.45,0.03,0.02),0.5,0,(0.9,0.08,0.02),4)        # la pietra si spacca: sotto c'è carne viva
    e.recolor("M_Occhi",(1,0.3,0.1),0.1,0,(1,0.25,0.05),10)
    return e.save()

def La_Prima_Gola_Sazia():
    e=Evo("La_Prima_Gola","La_Prima_Gola_Sazia")
    e.recolor("Pelle",(0.5,0.13,0.13),0.25)                               # gonfia, lucida, piena
    e.recolor("denti",(0.95,0.8,0.45),0.2,0.8)
    e.recolor("M_Occhi",(1,0.85,0.4),0.1,0,(1,0.7,0.2),8)
    return e.save()

def Nuckelavee_Scorticato():
    e=Evo("Nuckelavee","Nuckelavee_Scorticato")
    e.recolor("vena",(0.75,0.85,0.1),0.3,0,(0.8,1.0,0.1),5)              # il sangue nero brilla di giallo
    e.recolor("sangue",(0.4,0.0,0.02),0.08)
    e.recolor("skin",(0.55,0.12,0.1),0.3)
    return e.save()

def Camazotz_di_Xibalba():
    e=Evo("Camazotz","Camazotz_di_Xibalba")
    e.recolor("Pelle",(0.03,0.03,0.035),0.15,0.2)                         # ossidiana
    e.recolor("membrana",(0.08,0.02,0.03),0.4,0,(0.35,0.02,0.05),2)
    e.recolor("oro_maya",(0.15,0.75,0.45),0.2,0.6,(0.1,0.9,0.5),6)         # giada che arde
    e.recolor("eye",(1,0.1,0.05),0.1,0,(1,0.1,0.05),10)
    return e.save()

def Bakunawa_Mangialune():
    e=Evo("Bakunawa","Bakunawa_Mangialune")
    e.recolor("luna",(0.85,0.9,1.0),0.1,0,(0.8,0.9,1.0),16)
    e.recolor("scuti",(0.55,0.58,0.65),0.25,0.9)
    e.recolor("fin",(0.2,0.25,0.5),0.3,0,(0.3,0.4,1.0),2)
    e.recolor("eye",(0.8,0.9,1),0.1,0,(0.8,0.9,1),10)
    return e.save()

def Falag_che_Inghiotte():
    e=Evo("Falag","Falag_che_Inghiotte")
    e.recolor("skin",(0.12,0.03,0.03),0.5)
    e.recolor("ventre",(0.8,0.2,0.05),0.4,0,(1.0,0.25,0.03),5)
    e.recolor("scuti",(0.05,0.03,0.03),0.25,0.4)
    e.recolor("eye",(1,0.5,0.05),0.1,0,(1,0.5,0.05),12)
    return e.save()

def La_Lingua_che_Assaggia():
    e=Evo("La_Lingua","La_Lingua_che_Assaggia")
    e.recolor("papille",(0.9,0.3,0.45),0.3,0,(1.0,0.25,0.4),4)
    e.recolor("saliva",(0.7,0.95,0.6),0.02,0,(0.5,1.0,0.4),3)
    return e.save()

def _surface_points(e, bones, n, seed, side=None):
    """punti sulla pelle (vertice + normale) dei vertici pesati su quelle ossa"""
    idx=[e.mesh.vertex_groups[b].index for b in bones if b in e.mesh.vertex_groups]; rng=random.Random(seed)
    vs=[v for v in e.mesh.data.vertices if any(g.group in idx and g.weight>0.5 for g in v.groups) and (side is None or side(v))]
    out=[]
    for _ in range(n):
        v=rng.choice(vs); out.append((v.co.copy(), v.normal.copy(), max(v.groups, key=lambda g: g.weight).group))
    return out

def Madre_dai_Mille_Figli():
    """Madre di Pietra evoluta: i figli di pietra non sono più nel ventre, le sono aggrappati addosso a decine, con gli occhi accesi."""
    e=Evo("Madre_di_Pietra","Madre_dai_Mille_Figli")
    e.recolor("Pelle",(0.3,0.28,0.26),0.85)
    stone=e.newmat("figli",(0.42,0.4,0.37),0.9); eye=e.newmat("occhi_figli",(1,0.75,0.3),0.1,0,(1,0.7,0.25),8)
    gname=lambda gi: e.mesh.vertex_groups[gi].name
    pts=[]
    for k,(bn,n) in enumerate((("spine05",4),("spine04",4),("spine03",4),("spine02",3),("pelvis.L",2),("pelvis.R",2),("upperleg01.L",3),("upperleg01.R",3),("upperarm01.L",2),("upperarm01.R",2),("lowerleg01.L",2),("lowerleg01.R",2))):
        if bn in e.mesh.vertex_groups: pts+=_surface_points(e,[bn],n,31+k)
    for p,nr,gi in pts:
        b=e.rig.data.bones[gname(gi)]; s=random.Random(int(p.x*1000+p.z*777)).uniform(0.09,0.15)
        body=p+nr*s*0.6; head=body+nr*s*0.5+V((0,0,s*0.9))
        e.sphere(body,s,b,stone,(0.8,0.8,1.15)); e.sphere(head,s*0.62,b,stone)
        side=V((0,0,1)).cross(nr).normalized() if abs(nr.z)<0.95 else V((1,0,0))
        for sx in(1,-1):
            e.cone(body+side*sx*s*0.6,p+side*sx*s*1.4-nr*s*0.2,s*0.22,s*0.12,b,stone,6)          # braccine aggrappate
            e.sphere(head+nr*s*0.5+side*sx*s*0.22,s*0.1,b,eye)
    return e.save()

def Hafgufa_lArcipelago():
    """Hafgufa evoluta: il dorso è diventato un arcipelago vero, con rovine di torri annegate, alberi morti e fuochi di naufraghi."""
    e=Evo("Hafgufa","Hafgufa_lArcipelago")
    e.recolor("isola",(0.2,0.19,0.17),0.9); e.recolor("alga",(0.1,0.3,0.12),0.9)
    rock=e.m("isola"); wood=e.newmat("legno_morto",(0.12,0.1,0.08),0.9); fire=e.newmat("fuochi",(1,0.4,0.05),0.3,0,(1,0.45,0.08),10)
    rng=random.Random(5)
    for i,bn in enumerate(["spine_02","spine_03","spine_04","spine_05","spine_06","spine_07"]):
        if bn not in e.rig.data.bones: continue
        b=e.rig.data.bones[bn]; c=(b.head_local+b.tail_local)/2; top=max((v.co.z for v in e.mesh.data.vertices if (v.co.xy-c.xy).length<1.2),default=c.z+1)
        p=V((c.x+rng.uniform(-0.4,0.4),c.y+rng.uniform(-0.4,0.4),top-0.1))
        if i%2==0:                                                        # torre annegata in rovina
            bpy.ops.mesh.primitive_cylinder_add(radius=0.45,depth=2.2,vertices=10,location=p+V((0,0,1.0))); t=bpy.context.object
            bm=bmesh.new(); bm.from_mesh(t.data)
            for v in bm.verts:
                if v.co.z>0.6: v.co.z-=rng.uniform(0,0.9)
            bm.to_mesh(t.data); bm.free(); e.add(t,b,rock)
        else:                                                             # albero morto
            q=p+V((0,0,1.8)); e.cone(p,q,0.12,0.03,b,wood,7)
            for k in range(4): a=k*1.6+rng.random(); e.cone(q-V((0,0,0.6+0.25*k)),q-V((0,0,0.6+0.25*k))+V((math.cos(a)*0.8,math.sin(a)*0.8,0.35)),0.04,0.005,b,wood,5)
        e.sphere(p+V((0.7,0.3,0.15)),0.14,b,fire)                         # fuoco di naufraghi
    return e.save()

def Grootslang_giovane():
    """il piccolo del Grootslang: pelle più chiara e fangosa, niente zanne lunghe ancora, occhi grandi e gialli, gemme incastrate
    nella pelle (il Grootslang adulto custodisce le gemme della caverna; il giovane se le porta addosso)"""
    e=Evo("Grootslang","Grootslang_giovane")
    e.recolor("skin",(0.33,0.27,0.16),0.6); e.recolor("frill",(0.5,0.35,0.12),0.5); e.recolor("tusk",(0.92,0.88,0.75),0.35)
    e.recolor("eye",(1.0,0.85,0.2),0.1,0,(1.0,0.8,0.15),8)
    gem=e.newmat("gemme",(0.15,0.75,0.55),0.05,0,(0.1,0.7,0.5),4); rng=random.Random(12)
    for bn in ("spine_02","spine_03","spine_04"):
        b=e.rig.data.bones[bn]; vg=e.mesh.vertex_groups.get(bn)
        if not vg: continue
        vs=[v for v in e.mesh.data.vertices if any(g.group==vg.index and g.weight>0.6 for g in v.groups) and v.normal.z>0.4]
        for _ in range(5):
            v=rng.choice(vs); bpy.ops.mesh.primitive_ico_sphere_add(radius=rng.uniform(0.05,0.09),subdivisions=1,location=v.co+v.normal*0.02); e.add(bpy.context.object,b,gem)
    return e.save()

def Bukavac_Urlante():
    """il Bukavac che comanda il lago (forma base del boss): più vecchio, pelle color fango scuro quasi nero,
    verruche chiare come pietre, sacco vocale enorme e gonfio che già brilla"""
    e=Evo("Bukavac","Bukavac_Urlante")
    e.recolor("skin",(0.07,0.075,0.06),0.45); e.recolor("verruche",(0.45,0.42,0.33),0.85); e.recolor("corno",(0.03,0.025,0.02),0.3)
    e.recolor("sacco_gola",(0.75,0.55,0.2),0.25,0,(0.9,0.55,0.1),3); e.recolor("eye",(1,0.5,0.05),0.1,0,(1,0.45,0.05),10)
    sac=e.m("sacco_gola"); idx=[i for i,mt in enumerate(e.mesh.data.materials) if mt==sac][0]
    vs=set()
    for p in e.mesh.data.polygons:
        if p.material_index==idx: vs.update(p.vertices)
    vv=[e.mesh.data.vertices[i] for i in vs]; c=sum((v.co for v in vv),V((0,0,0)))/len(vv)
    for v in vv: v.co=c+(v.co-c)*1.45                                    # il sacco vocale gonfio
    return e.save()

ALL=[Cuore_di_Ghiaccio_Rovente,Surtr_dalla_Fiamma_Nera,Il_Patto_Spezzato,Ouroboros_Spezzato,Chimera_dai_Tre_Cuori,Re_delle_Ossa_Cave,Cronomante_che_Vede,
     Il_Pastore_che_Cammina,La_Prima_Gola_Sazia,Nuckelavee_Scorticato,Camazotz_di_Xibalba,Bakunawa_Mangialune,Falag_che_Inghiotte,La_Lingua_che_Assaggia,Madre_dai_Mille_Figli,Hafgufa_lArcipelago,Grootslang_giovane,Bukavac_Urlante]
if __name__=="__main__":
    names=sys.argv[1:]
    for f in (ALL if names in ([],["all"]) else [f for f in ALL if f.__name__ in names]):
        try: f()
        except Exception as ex:
            import traceback; print("FAIL",f.__name__,ex); traceback.print_exc()
