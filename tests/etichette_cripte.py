"""LG-CAPPELLA-02-ui. Verifica offline della patch e modello geometrico indipendente, Python -B."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import csv, hashlib, re, struct, sys

if not __debug__:
    raise SystemExit("Omettere -O")
home = Path(__file__).resolve().parents[1]
import os
src=(home/"Source/LaGola/GolaHUD.cpp").read_text(encoding="utf-8")
evidence = Path(os.environ["GOLA_FOTO_BASE"]) if os.getenv("GOLA_FOTO_BASE") else None
if evidence and evidence.is_dir():
    with (evidence/"sha256.csv").open(encoding="utf-8-sig") as file:
        hashes={row["Path"].split("\\")[-1]:row["Hash"].lower() for row in csv.DictReader(file)}
    for zone in (1,2):
        for view in (1,2,3):
            photo=evidence/f"zona{zone}_{view}.png"
            raw=photo.read_bytes()
            assert struct.unpack_from(">II",raw,16)==(960,540)
            assert hashlib.sha256(raw).hexdigest()==hashes[photo.name]
    print("OK 6 foto originali 960x540, SHA256 corrispondenti all'archivio")
else:
    print("Archivio immagini non presente. Verifica delle impronte saltata.")

actors=src.split("struct FGolaHudMostro {",1)[1].split("void AGolaHUD::DrawPlay",1)[0]
draw=src.split("void AGolaHUD::DrawPlay",1)[1].split("// SCHEDA DEL PERSONAGGIO",1)[0]
assert (actors+draw).count("TActorIterator<AGolaFoe>")==1
for token in ("IsHidden()", "GetLastRenderTimeOnScreen()", "Corpo->Bounds.Origin", "Schermo.Z <= 0", "Schermo.X >= Larghezza",
              "Schermo.Y >= Altezza", "Lista.Sort(", "A.Agganciato", "A.DistanzaCamera2 < B.DistanzaCamera2",
              "2200.f * 2200.f", "1600.f * 1600.f", "900.f * 900.f", "Nemico->bBoss", 'TEXT("?")', 'TEXT("!")'):
    assert token in actors,token
order=["PC->GetPlayerViewPoint", "GolaHudCandidati(", "MzRaggi >= 12 || MzCentri.Num() >= 8",
       "MzQuery.AddIgnoredActor(MzF)", "LineTraceTestByChannel(MzCamera, MzC.Punto, ECC_Visibility, MzQuery)) continue;",
       "MzC.Agganciato)", "MzOccupati.ContainsByPredicate", "MzOccupati.Add(MzBox)", "Txt(MzC.Segno", "Txt(MzF->Def.Name", "MzF->HP / MzF->MaxHP"]
positions=[draw.index(key) for key in order]
assert positions==sorted(positions)
assert draw.count("LineTraceTestByChannel")==1 and "Canvas->Project(P->LockTarget" not in draw
for token in ("GolaPosturaRotta(MzF)","GolaPosturaFrazione(MzF)",'TEXT("ESECUZIONE")',"GM->BossBarName", "P->Pops.Num()", "P->ToggleLock()","MzBase + 10 * S", "for (float MzY : MzQuote)"):
    assert token in draw,token
objective=src.split("void AGolaHUD::DrawObjective",1)[1].split("void AGolaHUD::DrawDialogue",1)[0]
for token in ("GolaHudRighe(*this, Sub", "MzCampioneH + 2.f", "MzRigaY += MzPassoSub", "QY = Y + MzBoxH", "Y + 17 * S", "MzRigaY += 21 * S"):
    assert token in objective
assert "Sub.Left(" not in objective
print("OK struttura C++, filtro comune prima di tutti gli indicatori, un solo ciclo, budget e priorità")

# Metrica nominale Roboto 10 pt, 96 dpi. Solo lettura di cmap/hmtx, niente rendering.
font=Path(sys.argv[1] if len(sys.argv)>1 else os.environ["GOLA_FONT_UI"]).read_bytes()
def u(p):
    return struct.unpack_from(">H",font,p)[0]
tables={a.decode():o for a,c,o,n in struct.iter_unpack(">4sIII",font[12:12+16*u(4)])}
cm=tables["cmap"]
p=cm+next(n for i,j,n in struct.iter_unpack(">HHI",font[cm+4:cm+4+8*u(cm+2)]) if (i,j)==(3,1))
assert u(p)==4
n=u(p+6)//2
unit=10*96/72/u(tables["head"]+18)
asc,desc=struct.unpack_from(">hh",font,tables["hhea"]+4)
height=(asc-desc)*unit
@lru_cache(None)
def width(t):
    return sum(map(advance,t))
@lru_cache(None)
def advance(c):
    k=ord(c)
    for i in range(n):
        pos=p+14+2*i
        if k>u(pos):
            continue
        start=u(pos+2*n+2)
        assert k>=start
        delta=u(pos+4*n+2)
        r=pos+6*n+2
        g=k if not u(r) else u(r+u(r)+2*(k-start))
        g=(g+delta)&65535
        assert g
        return unit*u(tables["hmtx"]+4*min(g,u(tables["hhea"]+34)-1))
    raise AssertionError(c)
def wrap(t,size,span):
    result=[]
    for word in t.split():
        if result and width(result[-1]+" "+word)*size<=span:
            result[-1]+=" "+word
        else:
            result.append(word)
    assert " ".join(result)==t and all(width(r)*size<=span for r in result)
    return result
short="Il mostro con la chiave tintinna da vicino."
game=(home/"Source/LaGola/GolaGameMode.cpp").read_text(encoding="utf-8-sig")
print("Testo breve presente in GolaGameMode.cpp" if f'Sub = TEXT("{short}")' in game else "Testo breve del PM usato come dato di prova")
# Caso aggiuntivo lungo, indipendente dal testo del PM.
long="Il mostro con la chiave tintinna da vicino. Segui il rumore e raccogli la chiave del piano."
def panel(w,h,s,states,detail,dilation):
    title=wrap("Trova la Chiave del Piano",s*dilation,w*.4)
    lines=wrap(detail,s*.95*dilation,w*.4)
    step=max(19*s,height*.95*s+2)
    box=(23+23*len(title))*s + len(lines)*step
    y=(146+28*((states+2)//3))*s
    if states>3:
        y=max(y-12*s,min(y,h-205*s-box))
    bottom=y-6*s+box
    right=50*s+max([width(t)*s*dilation for t in title]+[width(t)*s*.95*dilation for t in lines])
    last=y+17*s+21*s*len(title)+(len(lines)-1)*step
    assert last+height*.95*s+1.5<bottom<y+box
    assert bottom<h-209*s and right<w-232*s
    assert bottom<(230+28*((states+2)//3))*s
    return len(lines),right,bottom,bottom-(last+height*.95*s+1.5)
sizes=[(960,540),(1024,768),(1280,720),(1366,768),(1600,900),(1920,1080),(2560,1440),(3840,2160)]
count=0
for w,h in sizes:
    for pct in range(80,131,5):
        s=min(2.4,max(.8,h/720*1.15))*pct/100
        for states in range(7):
            for factor in (1,1.08):
                panel(w,h,s,states,short,factor)
                count+=1
for detail in (short,long):
    rows,right,end,margin=panel(960,540,.8625,0,detail,1)
    assert rows==(1 if detail==short else 2)
    print(f"960x540, righe descrizione {rows}, bordo destro {right:.1f}, fondo {end:.1f}, spazio sotto ultima ombra {margin:.1f} px")
print(f"OK pannello, {count} assetti con testo breve, 8 risoluzioni, 80-130%, 0-6 stati, larghezze nominali e +8%")

@dataclass
class Target:
    x:float
    y:float
    distance:float
    bar:bool=True
    alert:bool=True
    locked:bool=False
    broken:bool=False
    screen:bool=True
    cover:bool=False
    name:str="Ratto di sale"
def overlap(a,b):
    return not(a[2]<b[0] or b[2]<a[0] or a[3]<b[1] or b[3]<a[1])
def group(targets):
    # La copertura è un dato di ingresso. Le collisioni del livello si verificano solo nel motore.
    w,h,s=960,540,.8625
    busy=[(0,0,w*.4+52*s,230*s),(w-232*s,0,w,266*s),(0,h-211*s,245*s,h),(420,h*.66,540,h*.66+34*s)]
    accepted=[]
    rays=0
    for t in sorted(targets,key=lambda t:(not t.locked,t.distance)):
        if rays>=12 or len(accepted)>=8:
            break
        if not t.screen or not(0<=t.x<w and 0<=t.y<h):
            continue
        if any((t.x-u.x)**2+(t.y-u.y)**2<(16*s)**2 for u,_ in accepted):
            continue
        rays+=1
        if t.cover:
            continue
        if t.locked:
            busy.append((t.x-14*s,t.y-14*s,t.x+14*s,t.y+14*s))
        half=(max(70 if t.bar else 0,(width(t.name)*.85 if t.bar else 0)+(18 if t.alert else 0),width("ESECUZIONE") if t.broken else 0)*.5+4)*s
        bh=((21 if t.broken else 0)+(23 if t.alert else 18)+(14 if t.broken else 8 if t.bar else 0)+8)*s
        x=min(w-half,max(t.x,half))
        anchor=t.y-35*s
        base=max(0,anchor-bh)
        for y in (base,base+10*s,t.y+18*s if anchor<bh else base-bh-2*s):
            box=(x-half,y,x+half,y+bh)
            if y<0 or y+bh>h*.7 or any(overlap(box,b) for b in busy):
                continue
            assert 0<=box[0]<box[2]<=w
            accepted.append((t,box))
            busy.append(box)
            break
    return accepted,rays
wall=[Target(x,374,i,bar=i<2,cover=True) for i,x in enumerate((274,286,379,439,609))]
assert group(wall)==([],5)
front=Target(480,270,120)
back=Target(482,269,290)
assert group([back,front])[0][0][0]==front and len(group([back,front])[0])==1
back.locked=True
assert group([front,back])[0][0][0]==back
back.cover=True
assert group([back,front])[0][0][0]==front
a,_=group([front,Target(510,270,250,broken=True)])
assert len(a)==2 and not overlap(a[0][1],a[1][1])
assert group([Target(508,27,90)])[0][0][1][1]==0
assert group([Target(-1,270,100),Target(480,250,50,screen=False)])==([],0)
assert group([Target(480,260,i,cover=True) for i in range(100)])[1]==12
many,rays=group([Target(x,y,x+y,bar=False) for x in range(40,940,36) for y in (254,310)])
assert len(many)==8 and rays<=12
print("OK modello gruppi, muro con due barre e tre segni, priorità, bersaglio coperto, bordo, fuori campo, limiti 12 raggi e 8 gruppi")
print("Nessuna esecuzione C++ o misura del tempo nel motore. I risultati geometrici sono stime.")
