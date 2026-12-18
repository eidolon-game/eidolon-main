"""KIT 8: EDIFICI SPECIALI DI SOGLIA, tutti sull'impronta 6 x 5 m della casa (il gioco li scala come la casa).
Gilda dei Discensori, Fucina di Brannoc, Locanda del Gradino, Erborista, Stalla, Baracca degli esuli. Porta verso -Y."""
import sys; sys.path.insert(0,'./bl')
from env_kit2 import *
import random
W,D=6.0,5.0

def M():
    return dict(st=mat("M_Soglia_Pietra",(0.42,0.39,0.35),0.85), wd=mat("M_Soglia_Legno",(0.28,0.18,0.1),0.75), wdk=mat("M_Soglia_Legno_Scuro",(0.14,0.09,0.05),0.8),
        pl=mat("M_Soglia_Intonaco",(0.68,0.62,0.52),0.9), tl=mat("M_Soglia_Tegole",(0.32,0.13,0.08),0.7), ir=mat("M_Soglia_Ferro",(0.18,0.17,0.16),0.45,0.85),
        red=mat("M_Soglia_Stendardo",(0.5,0.06,0.05),0.85), gl=mat("M_Soglia_Fiamma",(1,0.6,0.25),0.4,0,(1.0,0.55,0.15)), hay=mat("M_Soglia_Fieno",(0.75,0.62,0.3),0.95),
        green=mat("M_Soglia_Verde",(0.15,0.3,0.12),0.8), gold=mat("M_Soglia_Oro",(0.8,0.6,0.22),0.3,1.0))

def walls(ps, m, h, w=W, d=D, door=(1.2,2.2), seed=0):
    for sx in(-1,1): ps.append(rock_block(0.5,d,h,V((sx*(w/2-0.25),0,h/2)),0.03,2.5,seed+sx*3,0.05,0.3,m))
    back=rock_block(w,0.5,h,V((0,d/2-0.25,h/2)),0.03,2.5,seed+7,0.05,0.3,m); ps.append(back)
    front=rock_block(w,0.5,h,V((0,-(d/2-0.25),h/2)),0.03,2.5,seed+9,0.05,0.3,m)
    if door:
        cut=prim("cube",size=1,location=(0,-d/2,door[1]/2)); cut.scale=(door[0],0.8,door[1]); applyall(cut)
        bo=front.modifiers.new("b",'BOOLEAN'); bo.object=cut; bo.operation='DIFFERENCE'; active(front); bpy.ops.object.modifier_apply(modifier="b"); bpy.data.objects.remove(cut)
    ps.append(front); return front

def gable(ps, m, z, h, w=W+0.4, d=D+0.4):
    for sy in(-1,1):
        hw=w/2; y=sy*(d/2-0.25); me=bpy.data.meshes.new("timp")
        me.from_pydata([(-hw,y-0.1,z),(hw,y-0.1,z),(0,y-0.1,z+h),(-hw,y+0.1,z),(hw,y+0.1,z),(0,y+0.1,z+h)],[],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)])
        g=bpy.data.objects.new("timp",me); bpy.context.collection.objects.link(g); setmat(g,m); ps.append(g)

def lit_window(ps, m, x, z, y=-D/2-0.26, w=0.8, h=1.0, frame=None):
    win=props._box(V((x,y,z)),(w,0.06,h)); setmat(win,m["gl"]); ps.append(win)
    for k in range(3): ps.append(plank((x-w/2+k*w/2,y-0.04,z-h/2),(x-w/2+k*w/2,y-0.04,z+h/2),0.06,0.06,frame or m["wdk"]))

def banner(ps, m, x, z, y=-D/2-0.3, L=2.2):
    b=props._box(V((x,y,z-L/2)),(0.9,0.03,L),bev=0.0); setmat(b,m["red"]); ps.append(b)
    ps.append(plank((x-0.55,y,z),(x+0.55,y,z),0.06,0.06,m["wdk"]))
    for k in range(9):   # i denti della Gola ricamati in oro
        a=math.pi*(0.15+0.7*k/8); p=V((x+math.cos(a)*0.28,y-0.03,z-0.7+math.sin(a)*0.28))
        t=props._cone(p,p-V((math.cos(a)*0.09,0,math.sin(a)*0.09)),0.03,0,4); setmat(t,m["gold"]); ps.append(t)

def gilda():
    clr(); m=M(); ps=[]
    walls(ps,m["st"],6.0,door=(2.0,3.0),seed=11)
    d1=props._box(V((-0.5,-D/2+0.25,1.5)),(0.95,0.1,2.95)); d2=props._box(V((0.5,-D/2+0.25,1.5)),(0.95,0.1,2.95)); setmat(d1,m["wdk"]); setmat(d2,m["wdk"]); ps+=[d1,d2]
    for d in (d1,d2):
        for z in (0.6,1.5,2.4): ps.append(props._box(V((d.location.x if False else 0,0,0)),(0.01,0.01,0.01))) if False else None
    for z in(0.7,2.3): ps.append(plank((-1.0,-D/2+0.18,z),(1.0,-D/2+0.18,z),0.1,0.05,m["ir"]))
    for sx in(-1,1):
        banner(ps,m,sx*1.9,5.5)
        lit_window(ps,m,sx*1.9,2.0,w=0.6,h=1.2)
    ps+=roof(W+0.4,D+0.4,2.6,6.0,m["tl"]); gable(ps,m["st"],6.0,2.6)
    # campaniletto con la campana dell'adunata
    tw=rock_block(1.4,1.4,3.0,V((W/2-0.9,D/2-0.9,8.0)),0.02,3,21,0.05,0.3,m["st"]); ps.append(tw)
    bell=prim("cone",radius1=0.35,radius2=0.15,depth=0.5,vertices=16,location=(W/2-0.9,D/2-0.9,9.9)); setmat(bell,m["gold"]); ps.append(bell)
    cap=prim("cone",radius1=1.1,depth=1.4,vertices=4,location=(W/2-0.9,D/2-0.9,11.1)); cap.rotation_euler=(0,0,math.pi/4); setmat(cap,m["tl"]); ps.append(cap)
    # insegna: due picconi incrociati sopra la porta
    for sx in(-1,1):
        h=plank((sx*0.5,-D/2-0.32,3.4),(-sx*0.5,-D/2-0.32,4.4),0.07,0.07,m["wd"]); ps.append(h)
        pk=props._cone(V((-sx*0.5,-D/2-0.32,4.4)),V((-sx*0.85,-D/2-0.32,4.2)),0.06,0,4); setmat(pk,m["ir"]); ps.append(pk)
    save("Soglia_Gilda",ps)

def fucina():
    clr(); m=M(); ps=[]
    # tre muri di pietra, il davanti aperto sotto una tettoia su pali
    for sx in(-1,1): ps.append(rock_block(0.5,D,3.2,V((sx*(W/2-0.25),0,1.6)),0.03,2.5,31+sx,0.05,0.3,m["st"]))
    ps.append(rock_block(W,0.5,3.2,V((0,D/2-0.25,1.6)),0.03,2.5,35,0.05,0.3,m["st"]))
    for x in(-W/2+0.3,0,W/2-0.3): ps.append(plank((x,-D/2+0.2,0),(x,-D/2+0.2,3.2),0.22,0.22,m["wd"]))
    ps+=roof(W+0.4,D+0.4,2.0,3.2,m["tl"]); gable(ps,m["wd"],3.2,2.0)
    ch=rock_block(1.3,1.3,5.5,V((-W/2+1.0,D/2-0.9,4.0)),0.02,3,37,0.05,0.3,m["st"]); ps.append(ch)       # camino grande
    hearth=rock_block(1.6,1.2,1.0,V((-W/2+1.0,D/2-1.0,0.5)),0.02,3,38,0.05,0.3,m["st"]); ps.append(hearth)
    fire=prim("cylinder",radius=0.45,depth=0.08,vertices=16,location=(-W/2+1.0,D/2-1.1,1.04)); setmat(fire,m["gl"]); ps.append(fire)   # braci della forgia
    for k in range(8): e=prim("ico_sphere",radius=0.09,subdivisions=1,location=(-W/2+1.0+random.uniform(-0.3,0.3),D/2-1.1+random.uniform(-0.25,0.25),1.1)); setmat(e,m["gl"]); ps.append(e)
    # incudine sul ceppo
    st=props._cyl(V((0.6,-0.4,0)),V((0.6,-0.4,0.6)),0.3,12); setmat(st,m["wdk"]); ps.append(st)
    an=props._box(V((0.6,-0.4,0.8)),(0.7,0.28,0.3),bev=0.1); setmat(an,m["ir"]); ps.append(an)
    hn=props._cone(V((0.95,-0.4,0.85)),V((1.35,-0.4,0.82)),0.12,0.02,8); setmat(hn,m["ir"]); ps.append(hn)
    # rastrelliera di attrezzi e armi appese al muro di fondo
    ps.append(plank((-0.5,D/2-0.55,2.2),(W/2-0.6,D/2-0.55,2.2),0.08,0.08,m["wd"]))
    for k in range(6):
        x=-0.3+k*0.5; bl=props._box(V((x,D/2-0.6,1.6)),(0.07,0.03,0.95),bev=0.1); setmat(bl,m["ir"]); ps.append(bl)
    # secchio e barile d'acqua per temprare
    br=props._cyl(V((-0.6,-1.2,0)),V((-0.6,-1.2,0.9)),0.38,14); setmat(br,m["wd"]); ps.append(br)
    wt=prim("cylinder",radius=0.34,depth=0.02,vertices=14,location=(-0.6,-1.2,0.86)); setmat(wt,mat("M_Soglia_Acqua",(0.1,0.15,0.18),0.05)); ps.append(wt)
    save("Soglia_Fucina",ps)

def locanda():
    clr(); m=M(); ps=[]
    walls(ps,m["st"],3.0,seed=41)
    door=props._box(V((0,-D/2+0.2,1.1)),(1.15,0.08,2.15)); setmat(door,m["wdk"]); ps.append(door)
    up=prim("cube",size=1,location=(0,0,4.3)); up.scale=(W+0.4,D+0.4,2.6); applyall(up); setmat(up,m["pl"]); ps.append(up)
    for x in [-W/2-0.2+i*(W+0.4)/6 for i in range(7)]:
        for sy in(-1,1): ps.append(plank((x,sy*(D/2+0.22),3.0),(x,sy*(D/2+0.22),5.6),0.18,0.12,m["wd"]))
    for sx in(-1,1): lit_window(ps,m,sx*1.9,1.6,w=0.8,h=0.9); lit_window(ps,m,sx*1.6,4.3)
    lit_window(ps,m,0,4.3)
    # balconata di legno sul davanti
    ps.append(props._box(V((0,-D/2-0.9,3.0)),(W+0.4,1.3,0.12),bev=0.1)); setmat(ps[-1],m["wd"])
    for x in [-W/2+i*W/8 for i in range(9)]: ps.append(plank((x,-D/2-1.5,3.0),(x,-D/2-1.5,3.9),0.06,0.06,m["wdk"]))
    ps.append(plank((-W/2,-D/2-1.5,3.9),(W/2,-D/2-1.5,3.9),0.1,0.08,m["wd"]))
    for sx in(-1,1): ps.append(plank((sx*(W/2-0.1),-D/2-1.45,0),(sx*(W/2-0.1),-D/2-1.45,3.0),0.2,0.2,m["wd"]))
    ps+=roof(W+0.4,D+0.4,2.4,5.6,m["tl"]); gable(ps,m["pl"],5.6,2.4)
    # insegna appesa: un boccale
    ps.append(plank((W/2-0.4,-D/2-1.5,2.6),(W/2+0.8,-D/2-1.5,2.6),0.08,0.08,m["wdk"]))
    sg=props._box(V((W/2+0.5,-D/2-1.5,2.15)),(0.7,0.05,0.6),bev=0.1); setmat(sg,m["wd"]); ps.append(sg)
    mug=props._cyl(V((W/2+0.5,-D/2-1.56,1.95)),V((W/2+0.5,-D/2-1.56,2.3)),0.12,10); setmat(mug,m["gold"]); ps.append(mug)
    for k,(x,y) in enumerate(((-2.2,-3.3),(-1.6,-3.4),(2.0,-3.2))):   # barili davanti alla porta
        b=props._cyl(V((x,y,0)),V((x,y,1.0)),0.38,14); setmat(b,m["wd"]); ps.append(b)
        for z in(0.15,0.85): r=prim("torus",major_radius=0.39,minor_radius=0.025,location=(x,y,z)); setmat(r,m["ir"]); ps.append(r)
    ps.append(rock_block(0.8,0.8,1.6,V((W/2-0.8,D/2-0.6,6.9)),0.02,3,45,0.04,0.3,m["st"]))
    save("Soglia_Locanda",ps)

def erborista():
    clr(); m=M(); ps=[]
    walls(ps,m["pl"],3.4,seed=51)
    door=props._box(V((0,-D/2+0.2,1.1)),(1.15,0.08,2.15)); setmat(door,m["green"]); ps.append(door)
    for sx in(-1,1): lit_window(ps,m,sx*1.8,1.8)
    ps+=roof(W+0.4,D+0.4,2.2,3.4,m["tl"]); gable(ps,m["pl"],3.4,2.2)
    # mazzi di erbe a seccare sotto la gronda e vasi alla porta
    rng=random.Random(5)
    ps.append(plank((-W/2,-D/2-0.6,3.1),(W/2,-D/2-0.6,3.1),0.05,0.05,m["wdk"]))
    for k in range(14):
        x=-W/2+0.3+k*(W-0.6)/13; col=mat(f"M_Soglia_Erba_{k%3}",[(0.25,0.4,0.15),(0.45,0.4,0.2),(0.4,0.2,0.3)][k%3],0.9)
        h=props._cone(V((x,-D/2-0.6,3.08)),V((x,-D/2-0.6,2.55-rng.uniform(0,0.2))),0.09,0.02,6); setmat(h,col); ps.append(h)
    for k,(x,y) in enumerate(((-1.2,-3.0),(1.2,-3.0),(1.7,-2.9),(-1.7,-2.95))):
        p=props._cone(V((x,y,0)),V((x,y,0.45)),0.18,0.25,10); setmat(p,mat("M_Soglia_Coccio",(0.5,0.25,0.15),0.8)); ps.append(p)
        f=prim("ico_sphere",radius=0.28,subdivisions=1,location=(x,y,0.7)); f.scale=(1,1,0.8); setmat(f,m["green"]); ps.append(f)
    save("Soglia_Erborista",ps)

def stalla():
    clr(); m=M(); ps=[]
    for sx in(-1,1):   # pareti di assi
        for k in range(12): y=-D/2+0.2+k*(D-0.4)/11; ps.append(plank((sx*(W/2-0.1),y,0),(sx*(W/2-0.1),y,3.0),0.42,0.1,m["wd"]))
    for k in range(14): x=-W/2+0.2+k*(W-0.4)/13; ps.append(plank((x,D/2-0.1,0),(x,D/2-0.1,3.0),0.42,0.1,m["wd"]))
    for sx in(-1,1):   # portoni aperti
        ps.append(props._box(V((sx*2.2,-D/2-0.6,1.4)),(1.4,0.1,2.8),rot=(0,0,sx*0.9),bev=0.05)); setmat(ps[-1],m["wdk"])
    ps+=roof(W+0.4,D+0.4,2.6,3.0,m["tl"]); gable(ps,m["wd"],3.0,2.6)
    for k,(x,y,z) in enumerate(((-2.0,1.5,0.4),(-2.0,0.6,0.4),(-2.0,1.05,1.2),(2.1,1.6,0.4))):   # balle di fieno
        b=props._box(V((x,y,z)),(1.1,0.8,0.8),bev=0.15); setmat(b,m["hay"]); ps.append(b)
    tr=props._box(V((1.6,-0.5,0.35)),(0.6,2.0,0.5),bev=0.1); setmat(tr,m["wd"]); ps.append(tr)       # abbeveratoio
    save("Soglia_Stalla",ps)

def baracca():
    clr(); m=M(); ps=[]; rng=random.Random(9)
    for sx in(-1,1):
        for k in range(10): y=-D/2+0.2+k*(D-0.4)/9; ps.append(plank((sx*(W/2-0.1),y,0),(sx*(W/2-0.1),y,2.2+rng.uniform(-0.15,0.1)),0.48,0.08,m["wdk"]))
    for k in range(12):
        x=-W/2+0.2+k*(W-0.4)/11
        for sy in(-1,1):
            if sy<0 and abs(x)<0.6: continue
            ps.append(plank((x,sy*(D/2-0.1),0),(x,sy*(D/2-0.1),2.2+rng.uniform(-0.2,0.1)),0.48,0.08,m["wdk"]))
    tarp=prim("plane",size=1,location=(0,0,2.5)); tarp.scale=(W+0.8,D+0.6,1); tarp.rotation_euler=(0.12,0,0); applyall(tarp)
    so=tarp.modifiers.new("s",'SOLIDIFY'); so.thickness=0.03; applyall(tarp); setmat(tarp,mat("M_Soglia_Telo",(0.3,0.28,0.22),0.95)); ps.append(tarp)
    cur=props._box(V((0,-D/2-0.05,1.1)),(1.1,0.03,2.1)); setmat(cur,m["red"]); ps.append(cur)   # tenda al posto della porta
    save("Soglia_Baracca",ps)

if __name__=="__main__":
    clear(); random.seed(1)
    for f in (gilda,fucina,locanda,erborista,stalla,baracca): f()
