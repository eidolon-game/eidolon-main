"""Umanoidi La Gola: protagonista, NPC e mostri umanoidi sul corpo CC0 MakeHuman (stesso scheletro, stesse animazioni)."""
import sys; sys.path.insert(0,'./bl')
from creature import *
import mh_body
from outfit import garment, finalize
SIDE={"L":1,"R":-1}
def bn(n,s): return f"{n}.{s}"
def humanoid_anims(c, style="warrior"):
    """c: oggetto con .rig (Creature-like). Stile: warrior / beast (curvo, artigli) / caster / civilian."""
    beast = style=="beast"
    def base(P, hunch=0.0, armdown=0.75):
        for s,sg in SIDE.items():
            P.setdefault(bn("upperarm01",s),[]).append((Y,sg*armdown))
            P.setdefault(bn("lowerarm01",s),[]).append((X,-0.25))
        if hunch:
            for b in ("spine03","spine02","spine01"): P.setdefault(b,[]).append((X,hunch/3))
            P.setdefault("neck01",[]).append((X,-hunch*0.6))
        return P
    H=0.35 if beast else 0.0
    # ---- braccia "a mira": ruota l'osso dalla direzione di riposo a una direzione voluta (spazio armatura: avanti = -Y, sinistra = +X, su = +Z),
    #      partendo dalla posa a braccia giù dell'idle così non c'è scatto quando l'animazione entra
    from mathutils import Quaternion as _Q, Vector as _V
    def _rest(b): bb=c.rig.data.bones[b]; return (bb.tail_local-bb.head_local).normalized()
    def _aa(q): ax,ang=q.to_axis_angle(); return [(tuple(ax),ang)]
    def arm(P, s, d_up, d_lo, k):
        sg=SIDE[s]; u=bn("upperarm01",s); l=bn("lowerarm01",s)
        qbu=_Q(_V(Y),sg*0.75); qbl=_Q(_V(X),-0.25)
        qau=_rest(u).rotation_difference(_V(d_up).normalized())
        qal=_rest(l).rotation_difference(qau.inverted()@_V(d_lo).normalized())
        P[u]=_aa(qbu.slerp(qau,k)); P[l]=_aa(qbl.slerp(qal,k))
    def rest_arm(P, s): arm(P, s, (0,0,-1), (0,0,-1), 0.0)
    def idle(t):
        a=TAU*t; P={}
        P["spine02"]=[(X,0.015*S(a))]; P["spine01"]=[(X,0.01*S(a))]; P["head"]=[(Z,0.1*S(a*0.5)),(X,0.03*S(a))]
        P["pelvis_root"]=[(Z,0.03*S(a*0.5))]
        for s,sg in SIDE.items(): P[bn("upperarm01",s)]=[(X,0.03*S(a+sg))]
        base(P,H); return P,{"root":(0,0,-0.004*S(a))}
    c.action("Idle",60,idle)
    def walk(t,amp=0.5,run=False):
        a=TAU*t; P={}
        for s,sg in SIDE.items():
            ph=a+(0 if s=="L" else math.pi)
            P[bn("upperleg01",s)]=[(X,-amp*S(ph))]
            P[bn("lowerleg01",s)]=[(X,amp*(1.5 if run else 1.1)*max(0,S(ph+1.6)))]
            P[bn("foot",s)]=[(X,-0.25*amp*S(ph+0.8))]
            P[bn("upperarm01",s)]=[(X,amp*0.7*S(ph))]
            if run: P[bn("lowerarm01",s)]=[(X,-1.2)]
        P["spine05"]=[(Z,0.06*amp*S(a))]; P["spine02"]=[(Z,-0.1*amp*S(a)),(X,(0.25 if run else 0.04))]
        P["pelvis_root"]=[(Z,0.08*amp*S(a))]
        base(P,H*(1.4 if run else 1)); return P,{"root":(0,0,-0.03*amp*abs(C(a)))}
    c.action("Walk",32,lambda t: walk(t,0.45))
    c.action("Run",20,lambda t: walk(t,0.85,True))
    def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
    def attack(t):   # fendente orizzontale destro
        w=ease(t/0.35); h=ease((t-0.35)/0.15); r=ease((t-0.65)/0.35); k=(w-h)*(1-r); f=h*(1-r)
        P={}
        P["upperarm01.R"]=[(X,-1.3*w*(1-r)),(Z,(-1.1*k+1.0*f))]; P["lowerarm01.R"]=[(X,-0.9*k-0.3*f)]
        P["spine02"]=[(Z,(-0.45*k+0.5*f))]; P["spine04"]=[(Z,(-0.2*k+0.25*f))]
        P["upperleg01.R"]=[(X,0.3*f)]; P["upperleg01.L"]=[(X,-0.45*f)]; P["lowerleg01.L"]=[(X,0.4*f)]
        base(P,H); return P,{"root":(0,-0.25*f,-0.05*f)}
    c.action("Attack",30,attack,loop=False)
    def attack2(t):  # colpo pesante dall'alto (due mani)
        w=ease(t/0.45); h=ease((t-0.45)/0.15); r=ease((t-0.7)/0.3); k=(w-h)*(1-r); f=h*(1-r)
        P={}
        for s,sg in SIDE.items(): P[bn("upperarm01",s)]=[(X,-2.6*k-0.9*f),(Y,-sg*0.3*k)]; P[bn("lowerarm01",s)]=[(X,-0.8*k)]
        P["spine02"]=[(X,-0.3*k+0.45*f)]; P["spine04"]=[(X,-0.15*k+0.2*f)]
        P["upperleg01.L"]=[(X,-0.5*f)]; P["lowerleg01.L"]=[(X,0.5*f)]; P["upperleg01.R"]=[(X,0.25*f)]
        base(P,H); return P,{"root":(0,-0.3*f,-0.1*f)}
    c.action("Attack2",36,attack2,loop=False)
    def attack3(t):  # affondo
        w=ease(t/0.3); h=ease((t-0.3)/0.12); r=ease((t-0.6)/0.4); k=(w-h)*(1-r); f=h*(1-r)
        P={"upperarm01.R":[(X,0.5*k-1.4*f)],"lowerarm01.R":[(X,-1.6*k)],"spine02":[(Z,-0.3*k+0.2*f),(X,0.2*f)],
           "upperleg01.L":[(X,-0.7*f)],"lowerleg01.L":[(X,0.8*f)],"upperleg01.R":[(X,0.4*f)]}
        base(P,H); return P,{"root":(0,-0.45*f,-0.12*f)}
    c.action("Attack3",26,attack3,loop=False)
    def block(t):
        k=ease(t*4) if t<0.25 else 1.0
        P={"upperarm01.L":[(X,-1.2*k),(Z,-0.6*k)],"lowerarm01.L":[(X,-1.5*k)],"upperarm01.R":[(X,-0.9*k)],"lowerarm01.R":[(X,-1.3*k)],
           "spine02":[(X,0.15*k)],"upperleg01.L":[(X,-0.3*k)],"lowerleg01.L":[(X,0.4*k)],"lowerleg01.R":[(X,0.4*k)]}
        base(P,H); return P,{"root":(0,0,-0.06*k)}
    c.action("Block",20,block)
    def dodge(t):    # capriola in avanti
        k=ease(t/0.9); P={"pelvis_root":[(X,-TAU*k)],"spine02":[(X,0.9*S(math.pi*t))],"neck01":[(X,0.6*S(math.pi*t))]}
        for s,sg in SIDE.items(): P[bn("upperleg01",s)]=[(X,-1.6*S(math.pi*t))]; P[bn("lowerleg01",s)]=[(X,2.2*S(math.pi*t))]; P[bn("upperarm01",s)]=[(X,-1.0*S(math.pi*t))]
        base(P,0); return P,{"root":(0,-1.6*k,-0.55*S(math.pi*t))}
    c.action("Dodge",22,dodge,loop=False)
    def backstep(t):
        k=S(math.pi*t); P={"spine02":[(X,-0.2*k)],"upperleg01.R":[(X,0.6*k)],"lowerleg01.R":[(X,0.6*k)],"upperleg01.L":[(X,-0.2*k)]}
        base(P,H); return P,{"root":(0,0.9*ease(t),0.08*k)}
    c.action("Backstep",16,backstep,loop=False)
    def hurt(t):
        k=S(math.pi*t); P={"spine02":[(X,-0.3*k),(Z,0.2*k)],"spine04":[(X,-0.15*k)],"head":[(X,-0.35*k),(Z,0.3*k)],
           "upperarm01.L":[(Y,0.5*k)],"upperarm01.R":[(Y,-0.5*k)]}
        base(P,H); return P,{"root":(0,0.12*k,0)}
    c.action("Hurt",14,hurt,loop=False)
    def death(t):
        k=ease(t/0.75); b=S(min(1,t/0.4)*math.pi)
        P={"root":[(X,-1.5*k)],"spine02":[(X,-0.3*b)],"head":[(X,-0.5*k),(Z,0.4*k)],
           "upperleg01.L":[(X,-0.5*b)],"lowerleg01.L":[(X,1.0*b)],"upperleg01.R":[(X,-0.2*k)],
           "upperarm01.L":[(Y,1.2*k)],"upperarm01.R":[(Y,-1.0*k)],"lowerarm01.R":[(X,-0.6*k)],"jaw":[(X,0.25*k)]}
        return P,{"root":(0,0.25*k,0)}
    c.action("Death",48,death,loop=False)
    def cast(t):     # potere: carica a due mani e scaglia in avanti
        ch=ease(t/0.45); rl=ease((t-0.45)/0.12); rec=ease((t-0.75)/0.25); k=ch*(1-rl); f=rl*(1-rec)
        P={}
        for s,sg in SIDE.items(): P[bn("upperarm01",s)]=[(X,-0.6*k-1.45*f),(Z,sg*0.5*k-sg*0.25*f)]; P[bn("lowerarm01",s)]=[(X,-1.7*k-0.1*f)]; P[bn("hand",s.lower())]=[(X,-0.5*f)]
        P["spine02"]=[(X,-0.2*k+0.25*f)]; P["head"]=[(X,0.1*k)]
        P["upperleg01.L"]=[(X,-0.35*f)]; P["lowerleg01.L"]=[(X,0.4*f)]
        base(P,0); return P,{"root":(0,-0.1*f,-0.05*(k+f))}
    c.action("Cast",36,cast,loop=False)
    def cast_aoe(t): # potere ad area: braccia al cielo poi pugni a terra
        up=ease(t/0.4); dn=ease((t-0.4)/0.15); rec=ease((t-0.75)/0.25); k=up*(1-dn); f=dn*(1-rec)
        P={}
        for s,sg in SIDE.items(): P[bn("upperarm01",s)]=[(X,-2.8*k-1.2*f)]; P[bn("lowerarm01",s)]=[(X,-0.3*k)]; P[bn("upperleg01",s)]=[(X,-1.0*f)]; P[bn("lowerleg01",s)]=[(X,1.6*f)]
        P["spine02"]=[(X,-0.3*k+0.6*f)]
        return P,{"root":(0,0,0.1*k-0.45*f)}
    c.action("CastAOE",40,cast_aoe,loop=False)
    def eat(t):
        P={"spine03":[(X,0.5)],"spine02":[(X,0.4)],"head":[(X,0.2+0.15*S(TAU*t*3))],"jaw":[(X,0.15+0.15*S(TAU*t*3))]}
        for s,sg in SIDE.items(): P[bn("upperleg01",s)]=[(X,-1.9)]; P[bn("lowerleg01",s)]=[(X,2.4)]; P[bn("foot",s)]=[(X,-0.5)]; P[bn("upperarm01",s)]=[(X,-1.0+0.3*S(TAU*t*3+sg))]; P[bn("lowerarm01",s)]=[(X,-1.2)]
        return P,{"root":(0,0,-0.5)}
    c.action("Eat",40,eat)
    def talk(t):     # parla gesticolando: una mano si apre davanti, l'altra resta giù, la testa annuisce
        a=TAU*t; g=0.5+0.5*S(a*2)
        P={"head":[(X,0.06*S(a*2)),(Z,0.12*S(a))],"jaw":[(X,0.12*max(0,S(a*6)))]}
        arm(P,"R",(-0.3,-0.35,-0.85),(-0.15,-0.9,0.1+0.3*g),0.9); rest_arm(P,"L")
        return P,{}
    c.action("Talk",60,talk)
    def sit(t):
        P={}
        for s,sg in SIDE.items(): P[bn("upperleg01",s)]=[(X,-1.5)]; P[bn("lowerleg01",s)]=[(X,1.5)]; P[bn("upperarm01",s)]=[(X,-0.4)]; P[bn("lowerarm01",s)]=[(X,-0.6)]
        P["spine02"]=[(X,0.1+0.02*S(TAU*t))]; base(P,0); return P,{"root":(0,0.05,-0.45)}
    c.action("Sit",60,sit)
    def ride(t):     # a cavallo: gambe divaricate sulla sella, mani alle redini, rimbalzo del trotto
        a=TAU*t; b=abs(S(a*2))
        P={"spine02":[(X,0.18+0.05*b)],"spine03":[(X,0.05)],"head":[(X,-0.1-0.04*b)]}
        for s,sg in SIDE.items():
            P[bn("upperleg01",s)]=[(X,-1.25),(Z,sg*0.42)]; P[bn("lowerleg01",s)]=[(X,1.35+0.1*b)]; P[bn("foot",s)]=[(X,-0.35)]
            P[bn("upperarm01",s)]=[(X,-0.75)]; P[bn("lowerarm01",s)]=[(X,-1.0+0.08*b)]
        return P,{"root":(0,0,0.035*b)}
    c.action("Ride",30,ride)
    def shoot_bow(t):   # arco: braccio sinistro teso avanti, il destro tende la corda fino al mento, rilascia
        draw=ease(t/0.45); rel=ease((t-0.62)/0.1); rec=ease((t-0.8)/0.2); k=draw*(1-rec); P={}
        arm(P,"L",(0.12,-1,0.08),(0.1,-1,0.08),k)
        arm(P,"R",(-0.8,-0.15-0.25*(1-draw),0.12),(0.85-0.6*rel,-0.45-0.4*rel,0.15),k)
        P["head"]=[(Z,0.12*k)]; P["spine02"]=[(Z,-0.12*k)]
        return P,{}
    c.action("Shoot_Bow",30,shoot_bow,loop=False)
    def shoot_pistol(t):   # pistola: braccio destro teso, colpo, rinculo verso l'alto, torna
        aim=ease(t/0.2); kick=max(0.0,1-abs(t-0.32)/0.1); rec=ease((t-0.7)/0.3); k=aim*(1-rec); P={}
        arm(P,"R",(-0.08,-1,0.05+0.25*kick),(-0.05,-1,0.08+0.6*kick),k); rest_arm(P,"L")
        P["spine02"]=[(X,-0.06*kick*k)]; P["head"]=[(Z,-0.08*k)]
        return P,{}
    c.action("Shoot_Pistol",24,shoot_pistol,loop=False)
    def reload(t):   # ricarica: mani davanti al petto, testa bassa
        k=S(math.pi*min(1,t)); w=0.15*S(TAU*t*3); P={"head":[(X,0.35*k)],"spine02":[(X,0.1*k)]}
        arm(P,"L",(0.3,-0.45,-0.85),(-0.65+w,-0.75,0.15),k); arm(P,"R",(-0.3,-0.45,-0.85),(0.65+w,-0.75,0.1),k)
        return P,{}
    c.action("Reload",40,reload,loop=False)
    def drink(t):   # beve: porta la fiala alla bocca, testa indietro
        k=S(math.pi*min(1,t)); P={"head":[(X,-0.35*k)],"neck01":[(X,-0.12*k)]}
        arm(P,"R",(-0.25,-0.55,-0.8),(0.3,-0.25,0.92),k); rest_arm(P,"L")
        return P,{}
    c.action("Drink",36,drink,loop=False)
    def work(t):     # martellare/lavorare (fabbro, minatore): il destro alza e cala, il sinistro tiene il pezzo sull'incudine
        a=TAU*t; f=max(0.0,S(a)); hit=max(0.0,-S(a))
        P={"spine02":[(X,0.22+0.08*hit)],"head":[(X,0.25)]}
        arm(P,"R",(-0.25,-0.55,0.15+0.75*f-0.55*hit),(-0.1,-0.45+0.2*f,0.6*f-0.85*hit),1.0)
        arm(P,"L",(0.25,-0.45,-0.85),(-0.2,-0.95,-0.2),1.0)
        return P,{}
    c.action("Work",36,work)
    def scream(t):   # urlo del capo: ordine al branco
        k=S(math.pi*t); P={"spine02":[(X,-0.35*k)],"neck01":[(X,-0.4*k)],"jaw":[(X,0.5*k)]}
        for s,sg in SIDE.items(): P[bn("upperarm01",s)]=[(Y,sg*-0.9*k),(X,-0.6*k)]; P[bn("lowerarm01",s)]=[(X,-0.8*k)]
        base(P,0); return P,{}
    c.action("Command",40,scream,loop=False)
class Humanoid(Creature):
    """costruisce su MakeHuman invece che su metaball"""
    def __init__(self, name, keys=None, scales=None, skin=(0.78,0.58,0.47), size=1.0, morphs_keep=False):
        self.name=name; self.size=size; self.hard=[]; self.tags={}; self.mats={}
        body,rig=mh_body.build(name="SK_"+name)
        bpy.context.scene.render.fps=FPS
        for kb in body.data.shape_keys.key_blocks: kb.slider_min=-2; kb.slider_max=4
        for k,v in (keys or {}).items(): body.data.shape_keys.key_blocks[k].value=v
        self.mesh=body; self.rig=rig
        if not morphs_keep:  # cuoce le morph (mostri/NPC)
            active(body); body.shape_key_add(name="__mix",from_mix=True)
            mixco=[d.co.copy() for d in body.data.shape_keys.key_blocks["__mix"].data]
            body.shape_key_clear()
            for v,co in zip(body.data.vertices,mixco): v.co=co
            # lo scheletro segue il corpo vero (più basso, più largo, più vecchio...)
            for m in [m for m in body.modifiers if m.type=='ARMATURE']: body.modifiers.remove(m)
            mh_body.refit_skeleton(body, rig, "SK_"+name, keys or {})
            m=body.modifiers.new("Armature",'ARMATURE'); m.object=rig
        body.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*skin,1); body.data.materials[0].diffuse_color=(*skin,1)
        body.data.materials[0].name="M_%s_Pelle"%name
        self.mats["skin"]=body.data.materials[0]
        if scales: self.reproportion(scales)
    def reproportion(self, scales):
        """scales: {osso: (sx,sy,sz) o s}: scala in posa e applica come nuova posa di riposo (anatomia diversa, stesso scheletro)"""
        rig=self.rig; body=self.mesh
        for n,s in scales.items():
            pb=rig.pose.bones.get(n)
            if pb: pb.scale=(s,s,s) if isinstance(s,(int,float)) else s
        bpy.context.view_layer.update()
        active(body); mod=[m for m in body.modifiers if m.type=='ARMATURE'][0]
        bpy.ops.object.modifier_apply(modifier=mod.name)
        active(rig); bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT')
        m=body.modifiers.new("Armature",'ARMATURE'); m.object=rig
        # i piedi tornano a terra
        mn=min((body.matrix_world@v.co).z for v in body.data.vertices)
        if abs(mn)>0.001:
            for v in body.data.vertices: v.co.z-=mn
            active(rig); bpy.ops.object.mode_set(mode='EDIT')
            for e in rig.data.edit_bones:
                if e.name!="root": e.head.z-=mn; e.tail.z-=mn
            bpy.ops.object.mode_set(mode='OBJECT')
    def at(self, bone, t=0.0, off=(0,0,0)):
        b=self.rig.data.bones[bone]; return b.head_local.lerp(b.tail_local,t)+V(off)
    def blen(self, bone): b=self.rig.data.bones[bone]; return (b.tail_local-b.head_local).length
    def wear(self, gdefs):
        gs=[]
        for d in gdefs: gs.append(garment(self.mesh,**d))
        finalize(gs); self.garments=[g for g in gs if g]
        return self.garments
    def finish(self, style="warrior", join_all=True):
        rig=self.rig; o=self.mesh
        parts=[]
        for obj,b in self.hard:
            applyall(obj); vg=obj.vertex_groups.new(name=b); vg.add(list(range(len(obj.data.vertices))),1.0,'REPLACE'); parts.append(obj)
        objs=[o]+getattr(self,"garments",[])+parts
        if join_all and len(objs)>1:
            for g in objs[1:]:
                for m in list(g.modifiers):
                    if m.type=='ARMATURE': g.modifiers.remove(m)
            bpy.ops.object.select_all(action='DESELECT')
            for x in objs: x.select_set(True)
            bpy.context.view_layer.objects.active=o; bpy.ops.object.join()
        o=bpy.context.view_layer.objects.active if join_all and len(objs)>1 else o
        o.name="SK_"+self.name; o.parent=rig
        if not any(m.type=='ARMATURE' for m in o.modifiers): m=o.modifiers.new("Armature",'ARMATURE'); m.object=rig
        smooth_by_angle(o); self.mesh=o
        humanoid_anims(self, style)
        return o

def bone_mesh(a, b, r, knob=1.6, res=None):
    """osso lungo realistico: diafisi sottile + epifisi nodose (metaball, poi mesh)"""
    a=V(a); b=V(b); bd=Body("bone",res=res or max(0.004,r*0.5),thr=0.5)
    L=(b-a).length; n=max(3,int(L/(r*0.5)))
    for k in range(n+1):
        t=k/n; w=1.0+ (knob-1)*max(0,1-min(t,1-t)*6)
        bd.ball(a.lerp(b,t),r*w*1.4,stiff=2.0)
    o=bd.bake(voxel=max(0.003,r*0.45),ratio=0.6); return o
def make_skeleton(h, bone_col=(0.82,0.78,0.68), salt=False, scale=1.0):
    """sostituisce la carne con uno scheletro vero costruito sulle ossa del rig"""
    m=h.mat("bone",bone_col,0.55); r0=0.014*scale
    body=h.mesh; rig=h.rig
    long=[("upperarm01",1.0),("upperarm02",1.0),("lowerarm01",0.75),("lowerarm02",0.75),("upperleg01",1.45),("upperleg02",1.45),("lowerleg01",1.1),("lowerleg02",1.1),("clavicle",0.7)]
    for s in("L","R"):
        for nm,f in long:
            b=rig.data.bones.get(f"{nm}.{s}")
            if b: h.part(bone_mesh(b.head_local,b.tail_local,r0*f),b.name,m)
            if nm in("lowerarm01","lowerleg01") and b:   # radio/ulna, tibia/fibula: secondo osso
                off=V((0.012*scale*(1 if s=="L" else -1),0.0,0)); h.part(bone_mesh(b.head_local+off,b.tail_local+off,r0*f*0.55),b.name,m)
        # mani e piedi: ossa delle dita dai bones del rig
        for b in rig.data.bones:
            if b.name.endswith("."+s) and any(k in b.name for k in("finger","metacarpal","toe")):
                h.part(bone_mesh(b.head_local,b.tail_local,r0*0.28),b.name,m)
        fb=rig.data.bones.get(f"foot.{s}")
        if fb: h.part(bone_mesh(fb.head_local,fb.tail_local,r0*0.6),fb.name,m)
    # colonna: vertebre
    for nm in("spine05","spine04","spine03","spine02","spine01","neck01","neck02","neck03"):
        b=rig.data.bones[nm]
        for k in range(3):
            p=b.head_local.lerp(b.tail_local,k/3)
            v=prim("cylinder",radius=r0*1.2,depth=r0*0.9,vertices=10,location=p+V((0,0.01*scale,0))); sp=prim("cone",radius1=r0*0.5,depth=r0*2.2,vertices=6,location=p+V((0,0.03*scale,-0.005*scale)),rotation=(math.radians(110),0,0))
            h.part(join([v,sp]),nm,m)
    # gabbia toracica: costole ad arco
    s3=rig.data.bones["spine03"]; s1=rig.data.bones["spine01"]
    for i in range(10):
        p=s3.head_local.lerp(s1.tail_local,i/11)+V((0,0.02*scale,0)); w=(0.11+0.03*S(i/9*math.pi))*scale; d=(0.09+0.02*S(i/9*math.pi))*scale
        for sx in(1,-1):
            pts=[p+V((sx*w*S(a*math.pi/2*1.05),-d*(1-C(a*math.pi/2*1.05))*1.0-0.0,-0.03*scale*a)) for a in [k/8 for k in range(9)]]
            cv=bpy.data.curves.new("rib",'CURVE'); cv.dimensions='3D'; sp=cv.splines.new('POLY'); sp.points.add(len(pts)-1)
            for k,q in enumerate(pts): sp.points[k].co=(*q,1)
            cv.bevel_depth=r0*0.35; cv.bevel_resolution=2; ob=bpy.data.objects.new("rib",cv); bpy.context.collection.objects.link(ob)
            active(ob); bpy.ops.object.convert(target='MESH'); h.part(ob,"spine02" if i<5 else "spine01",m)
    st=prim("cube",size=1,location=s3.head_local.lerp(s1.tail_local,0.5)+V((0,-0.1*scale,0))); st.scale=(0.025*scale,0.012*scale,0.16*scale); applyall(st); h.part(st,"spine02",m)
    # bacino
    pr=rig.data.bones["pelvis_root"].head_local
    pb=Body("pelvis",res=0.006*scale,thr=0.5)
    for sx in(1,-1): pb.ball(pr+V((sx*0.08*scale,0.01*scale,0.02*scale)),0.06*scale,(1.0,0.5,1.0)); pb.ball(pr+V((sx*0.09*scale,0,-0.05*scale)),0.03*scale)
    pb.ball(pr+V((0,0.03*scale,0)),0.04*scale,(0.8,0.6,1.2)); pb.ball(pr+V((0,0,0)),0.05*scale,(1.6,0.6,0.5),neg=True)
    h.part(pb.bake(voxel=0.004*scale,ratio=0.6),"pelvis_root",m)
    # cranio
    hd=rig.data.bones["head"]; hc=hd.head_local.lerp(hd.tail_local,0.45)
    sk=Body("skull",res=0.005*scale,thr=0.5)
    sk.ball(hc+V((0,0.01*scale,0.02*scale)),0.1*scale,(0.85,1.0,0.95)); sk.ball(hc+V((0,-0.05*scale,-0.04*scale)),0.06*scale,(1.0,0.9,0.8))
    for sx in(1,-1): sk.ball(hc+V((sx*0.035*scale,-0.08*scale,0.0)),0.03*scale,neg=True); sk.ball(hc+V((sx*0.055*scale,-0.06*scale,-0.03*scale)),0.03*scale)
    sk.ball(hc+V((0,-0.095*scale,-0.03*scale)),0.015*scale,neg=True)
    h.part(sk.bake(voxel=0.003*scale,ratio=0.6),"head",m)
    jw=rig.data.bones.get("jaw")
    if jw:
        jb=Body("jaw",res=0.004*scale,thr=0.5)
        for sx in(1,-1): jb.cap(jw.head_local+V((sx*0.05*scale,0.0,0)),jw.tail_local+V((sx*0.025*scale,0,0)),0.012*scale)
        h.part(jb.bake(voxel=0.003*scale,ratio=0.6),"jaw",m)
        for k in range(8):
            a=(k/7-0.5)*1.6; p=jw.tail_local+V((S(a)*0.03*scale,C(a)*0.012*scale,0.012*scale)); h.part(prim("cylinder",radius=0.004*scale,depth=0.012*scale,vertices=6,location=p),"jaw",h.mats.get("tooth") or h.mat("tooth",(0.9,0.86,0.75),0.3))
    if salt:
        cm=h.mat("salt",(0.92,0.92,0.95),0.25)
        random.seed(hash(h.name)%1000)
        for _ in range(40):
            bb=random.choice([b for b in rig.data.bones if b.name.split(".")[0] in ("upperarm01","lowerarm01","upperleg01","lowerleg01","spine02","spine01","head","clavicle")])
            p=bb.head_local.lerp(bb.tail_local,random.random())+V((random.uniform(-1,1)*0.02*scale,random.uniform(-1,1)*0.02*scale,0))
            c=prim("ico_sphere",radius=random.uniform(0.008,0.02)*scale,subdivisions=1,location=p); c.scale=(1,1,random.uniform(1.5,3)); c.rotation_euler=(random.random(),random.random(),0); h.part(c,bb.name,cm)
    # elimina la carne
    me=body.data; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=bm.verts[:],context='VERTS'); bm.to_mesh(me); bm.free()
