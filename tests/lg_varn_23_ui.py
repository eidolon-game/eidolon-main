'''Varn, verifica fuori motore. Python -B tests/lg_varn_23_ui.py Roboto-Regular.ttf.'''
from pathlib import Path
from functools import lru_cache
from itertools import product
import sys
import re
import struct

root = Path(__file__).resolve().parents[1]
def source(p):
    return (root/p).read_text(encoding="utf-8-sig")

def section(text, a, b):
    return text.split(a,1)[1].split(b,1)[0]

hud=source("Source/LaGola/GolaHUD.cpp")
if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("Usare Python senza -O e fornire il percorso del font Roboto-Regular.ttf")
# Le parentesi dei rami inseriti devono chiudersi prima di pausa e dialoghi.
def depth(text):
    cleaned=re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'','',text,flags=re.S)
    balance=0
    for ch in cleaned:
        balance+=(ch=='{')-(ch=='}')
        assert balance>=0
    return balance
f=source("Source/LaGola/GolaFinale.cpp")
gm=source("Source/LaGola/GolaGameMode.h")
char=source("Source/LaGola/GolaCharacter.cpp")
pad=source("Content/Python/gola_input_pad.py")
def quotes(s):
    return re.findall(r'TEXT\("([^"]*)"\)',s)
play=section(hud,'void AGolaHUD::DrawPlay(float W, float H) {', '\n}\n')
ordinary=section(play,"if (!bMzScena) {","} // fine del disegno ordinario")
for item in ("P->NearChest()", "GM->FocusInteractable(P)", "DrawMinimappaRotonda", 'TEXT("SUGGERIMENTO")',
             "P->Pops", "GM->Log[", "GM->BossBarName", "DrawObjective(W, H)", "GM->ShoutMsg"):
    assert item in ordinary,item
for token in ("GM->FinFase == 3 || GM->FinFase == 5 || (GM->FinFase == 4 && GM->InDialogue())",
              "GM->FinPasso != 8 && !GM->InDialogue() && !bPauseOpen && !GM->bPaused", "!bControls && !bDebugOpen",
              "!bMzScena && bAlmeno", "!bMzScena && GM->FinFase != 4", "GM->FinFase != 4 && MzJ < GM->Log.Num()",
              "GM->QteOk < GM->QteN && GM->QteT > 0.f && GM->QteMax > 0.f", "GM->QteT / GM->QteMax",
              "GM->QteOk, GM->QteN", "GM->QteKind <= 2", "MzPad[GM->QteKind]", "QteTesto(GM->QteKind)",
              "MzAlto = (18 + 24 * MzRighe.Num() + (bMzGesto ? 56 : 0)) * S", "H - 76 * S", "H - 40 * S"):
    assert token in play,token
assert depth(play)==0 and depth(ordinary)==0
assert depth(play.split("if (GM->InDialogue()) DrawDialogue(W, H)")[0])==0
assert play.index("fine del disegno ordinario")<play.index("DrawDialogue(W, H)")<play.index("DrawPause(W, H)")
assert play.index("P->MossaSpeciale()")<play.rindex("if (!bMzScena)")<play.index("P->BarraMossa")
assert "Mondo->FinFase == 4" in section(hud,"static bool GolaHudDuelloAbel(","\n}")
assert 'TEXT("fin_cuore") || GM->CurDlg.Id == TEXT("fin_epilogo")' in hud
prompt=section(ordinary,"// prompt d'interazione","else if (AGolaChest*")
for token in ("GM->FinFase == 4", "GM->FinPasso == 0", "P->HP > 0.f", "!GM->bPaused", "GM->MenuKind == 0",
              '!GM->Flags.Contains(TEXT("fin_bevi"))','!GM->Flags.Contains(TEXT("fin_brucia"))',
              'GM->FinSquarci < 3 && MzI->Kind == TEXT("fin_squarcia")','GM->FinSquarci == 3 && MzI->Kind == TEXT("fin_fuoco")',
              'IsValid(MzI->Actor)', '!MzI->Actor->IsHidden()'):
    assert token in prompt,token
assert 'GM->FinFase == 4 ? H - 275 * S' in ordinary
cases=0
for phase,step,cuts,kind,closed,dialogue,paused,valid,alive in product((3,4,5),range(3),range(4),
        ("fin_squarcia","fin_fuoco","fire","npc"),(None,"fin_bevi","fin_brucia"),*[range(2)]*4):
    visible=(phase==4 and step==0 and not closed and not dialogue and not paused and valid and alive
             and ((cuts<3 and kind=="fin_squarcia") or (cuts==3 and kind=="fin_fuoco")))
    expected=phase==4 and not (step or closed or dialogue or paused) and valid and alive and kind==("fin_fuoco" if cuts==3 else "fin_squarcia")
    assert bool(visible)==bool(expected)
    cases+=1
print(f"OK {cases} casi di interazione compresi falò, scelte concluse, bersagli nascosti e pausa")
# Prima del segnale, dopo la settima risposta, a tempo scaduto e durante la scelta di Nerys non mostrare tasti.
checked=shown=0
for phase,step,kind,done,seconds,maximum,paused,talking in product((2,3,4,5),(0,8),(-1,0,1,2,3),(-1,0,6,7),(-.1,0,.1,1.9),(0,1.9),(0,1),(0,1)):
    active=phase==3 and step!=8 and not (paused or talking) and kind>=0 and kind<=2 and 0<=done<7 and seconds>0 and maximum>0
    if active:
        assert 0<seconds/maximum<=1
        shown+=1
    checked+=1
assert shown==12
print(f"OK modello dei gesti, {checked-shown} esclusioni e {shown} comandi attivi")
voices=quotes(section(f,"static const TCHAR* Cosa[] = {","};"))
helper=section(hud,"static FString GolaHudVoceVarn(", "\n}")
prefix=quotes(section(helper,"Inizi[] = {","};"))
assert len(voices)==len(prefix)==7 and 'Mondo->Log[J].StartsWith(Inizio)' in helper
for i,phrase in enumerate(voices):
    recent=["«Hai visto mio fratello, laggiù? Aveva una sciarpa rossa.»","Fatto! (1/7)","Capitano Dorn",voices[i-1],phrase]
    assert [z for z in recent if z.startswith(prefix[i])]==[phrase]
assert len(set(prefix))==7
opening=next(q for q in quotes(f) if q.startswith("Il silenzio dura"))
ending=next(q for q in quotes(f) if q.startswith("Affondi la lama"))
for q in (opening,ending):
    assert any(q.startswith(p) for p in quotes(helper) if p)
keys=quotes(section(gm,"QteTesto(int32 K)","; }"))
pads=quotes(section(play,"MzPad[] = {","};"))
assert len(pads)==len(keys)==3
for i,(action,button,key) in enumerate([("Attack","RightTrigger","RT"),("Roll","FaceButton_Right","B"),("Interact","FaceButton_Bottom","A")]):
    assert f"('IA_{action}', 'Gamepad_{button}')" in pad and f"QtePremi({i}, this)" in char
    assert pads[i].endswith(f"[{key}]") and keys[i].split("!")[0]==pads[i].split("!")[0]
print("OK 7 battute anche con passanti, 3 azioni tastiera e pad")
font=Path(sys.argv[1]).read_bytes()
def u(p):
    return struct.unpack_from('>H', font, p)[0]
tables = {a.decode():o for a,c,o,n in struct.iter_unpack('>4sIII',font[12:12+16*u(4)])}
cm = tables['cmap']
p = cm + next(n for i,j,n in struct.iter_unpack('>HHI',font[cm+4:cm+4+8*u(cm+2)]) if (i,j)==(3,1))
assert u(p)==4
n = u(p+6)//2
em = u(tables['head']+18)
asc, desc = struct.unpack_from('>hh',font,tables['hhea']+4)
px = 10*96/72
height = px*(asc-desc)/em
@lru_cache(None)
def advance(c):
    k = ord(c)
    for i in range(n):
        pos = p+14+2*i
        if k > u(pos):
            continue
        start = u(pos+2*n+2)
        assert k>=start
        delta = u(pos+4*n+2)
        r = pos+6*n+2
        g = k if not u(r) else u(r+u(r)+2*(k-start))
        g = (g+delta) & 65535
        assert g
        return px*u(tables['hmtx']+4*min(g,u(tables['hhea']+34)-1))/em
@lru_cache(None)
def width(t):
    return sum(map(advance,t))
def wrap(t, sc, maxw):
    lines=[]
    for word in t.split():
        if lines and width(lines[-1]+' '+word)*sc <= maxw:
            lines[-1]+=' '+word
        else:
            lines.append(word)
    assert ' '.join(lines)==t
    assert all(width(line)*sc <= maxw for line in lines)
    return lines
sizes=[(960,540),(1024,768),(1280,720),(1366,768),(1600,900),(1920,1080),(2560,1440),(3440,1440),(3840,2160)]
top=1
count=0
for (w,h),pct,extra in product(sizes,range(80,131,5),(1,1.08)):
    scale=min(2.4,max(.8,h/720*1.15))*pct/100
    s=min(max(scale,h/645),w/970,h/590)
    avail=min(w*.84,880*s)-40*s
    assert height*1.22 < 24 and height*1.3*1.35 < 36
    for phrase in [opening,*voices,ending]:
        lines=wrap(phrase,1.22*s*extra,avail)
        active=phrase in voices
        y=h-(16+18+24*len(lines)+56*active)*s
        top=min(top,y/h)
        assert y>=h*.76 and (not active or y+9*s+len(lines)*24*s<h-76*s)
        if w==960 and pct==100 and extra==1 and phrase==voices[-1]:
            print(f"Occhio 960x540, fascia y={y:.1f}..{h-16*s:.1f}, barra y={h-40*s:.1f}..{h-30*s:.1f}")
        for key in keys+pads:
            assert (width(key)*1.3*1.35+width("6 / 7     1.9 s")*1.2)*extra*s+24*s < avail
            count+=1
    v=min(scale,w/1080,h/625)
    assert (236+54)*v < h-275*v and h-241*v < h-211*v
    for title in ("[E]  Squarcia la vena del gigante","[A]  Cuore di Varn","Raggiungi il cuore di Varn    19 m"):
        assert (18+54+width(title)*1.3*extra)*v < .54*w-44*v
    maxw=min(.72*w,980*scale)-48*scale
    for line in [q for q in quotes(f) if q.startswith(("Il battito riempie","Abel si scioglie","Abel si sbriciola","Il cuore di Abel","Basta il canto","Con Erebo","«Sale nero"))]:
        if line.startswith("Abel si scioglie"):
            line+=next(q for q in quotes(f) if q.startswith(" Con Eva"))
        rows=len(wrap(line,1.2*scale*extra,maxw))
        ph=110+28+20*(rows-1)
        assert h>(ph+30)*scale and 52+20*rows+22<ph-24
print(f"OK {count} geometrie nominali. Inizio fascia mai sopra {top:.1%} dell'altezza. Nessun avvio UE.")
