'''Abel in fondo alla Gola. Offline con Python -B tests/lg_varchi_22_ui.py Roboto-Regular.ttf.'''
from pathlib import Path
from functools import lru_cache
import re
import struct
import sys
from itertools import product
from math import hypot, sin, cos, radians

root=Path(__file__).resolve().parents[1]
src=root/"Source/LaGola"
hud=(src/"GolaHUD.cpp").read_text(encoding="utf-8-sig")
finale=(src/"GolaFinale.cpp").read_text(encoding="utf-8-sig")
family=(src/"GolaFamigliaFinale.inl").read_text(encoding="utf-8-sig")
def quote(text,begin):
    return re.search(r'TEXT\("('+re.escape(begin)+r'[^"]*)"\)',text)[1]
assert "CurrentFloor = 101;" in finale and 'InteriorKind = TEXT("finale_fondo")' in finale
for token in ("Mondo->CurrentFloor == 101 && Mondo->FinFase == 1",
              "if (!bMzDuello && !GolaHudNinnaAlFondo(GM) && !TipCur.IsEmpty()",
              "if (GolaHudDuelloAbel(GM)) return;", "if (!bMzDuello && !bMzFotoPresa && GM->AreaT",
              "GM->Log[MzJ] == GM->WorldMsg", "MzBlocchi.Insert(", "MzPrimaArea = MzBlocchi.Num()",
              "MzAltezza + MzCosto > H * 0.45f", "FMath::Min3(S, W / 1080.f, H / 625.f)",
              "W * 0.46f", "20 * Scala * S", "MzTH + 2.f", "MzPassoAbel * MzRigheAbel.Num() + 5 * S",
              "P->BarraMossa", "P->AttivaModalita()", "GolaPosturaRotta(GM->ActiveBoss)", "P->ToggleLock()",
              "if (!bMzDuello || P->ModoAtt >= 0 || P->ModoScelto >= 0)", "MzOccupati.Emplace(FVector2D(MzX0"):
    assert token in hud,token
goal=hud.split('void AGolaHUD::DrawObjective(',1)[1].split('void AGolaHUD::DrawDialogue(',1)[0]
assert goal.index("if (GolaHudDuelloAbel(GM))") < goal.index("MzDelta.Rotation().Yaw") < goal.index("return;\n\t}") < goal.index("Canvas->Project(Pt)")
assert "!Where.IsZero() && MzDelta.Size2D() >= 300.f" in goal
tips=hud.split("void AGolaHUD::TickTips(",1)[1].split("\n}",1)[0]
assert tips.index("TipT -= Dt") < tips.index("if (GolaHudDuelloAbel(GM)) return;") < tips.index("TipsDone.Add")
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
title=quote(finale,"PIANO 101")
sub=quote(finale,"sale bianco")
intro=quote(finale,"In fondo alla Gola")
mira=quote(finale,"Mira è lì.")
parents=[quote(family,"Abel ferisce "+who) for who in ("Isaia","Eva")]
wave=quote(finale,"Abel chiama il gigante")
reveal=[quote(finale,x) for x in ("Abel ride.","Il sale sotto","«Il villaggio")]
variants=[([title,sub],[intro]),([title,sub],[intro,mira])]+[([title,sub],[intro,q]) for q in parents]
variants+=[([quote(finale,"Abel, la voce"),quote(finale,"Varn dorme ancora")],[wave]),([],reveal)]
samples=0
max_bottom=0
sizes=[(960,540),(1024,768),(1280,720),(1366,768),(1600,900),(1920,1080),(2560,1440),(3440,1440),(3840,2160)]
for (w,h),pct,extra,(header,narrative),states in product(sizes,range(80,131,5),(1,1.08),variants,(0,1,3,4,6)):
    s=min(min(2.4,max(.8,h/720*1.15))*pct/100,w/1080,h/625)
    left=w*.54-44*s
    assert 516*s < left and 22*s + w*.45 < left
    def block(text,sc):
        lines=wrap(text,sc*s*extra,w*.46)
        return len(lines)*max(20*sc*s,height*sc*s+2)+5*s
    size=16*s+sum(block(line,sc) for line,sc in zip(header,(1.2,1.0)))
    size+=block(narrative[-1],1.15)
    for older in reversed(narrative[:-1]):
        size+=block(older,1.05)
        assert size<=h*.45, (w,h,pct,extra,older,size)
    bottom=14*s+size
    max_bottom=max(max_bottom,bottom/h)
    assert bottom<h*.48 and 16*s+height*1.15*s < size
    # Tutti gli stati e la penalità di vita. Nessuna intersezione con barre, comandi, oggetti o registro.
    y=(144+28*((states+2)//3)+36)*s
    assert (130+28*(states//3)+26+.8*height)*s < y
    assert y+32*s<h-211*s
    for label in ("Affronta Abel","Affronta Abel    19 m"):
        assert (18+54+width(label)*1.3*extra)*s < left
    assert w/2-280*s > 0 and w/2+280*s < w-184*s
    assert h-120*s > bottom
    if w==960 and pct==100 and extra==1 and narrative[-1]==mira and not states:
        print(f"960x540 100%: colonna x={left:.1f}..{w-20*s:.1f}, y={14*s:.1f}..{bottom:.1f}, fine obiettivo x={(18+54+width(label)*1.3)*s:.1f}")
        print("Righe di racconto:",len(wrap(intro,1.05*s,w*.46)), "+",len(wrap(mira,1.15*s,w*.46)))
    samples+=1
# Simulazione dell'ordine: la battuta attiva compare già in testa a Log.
for header,narrative in variants:
    for combat in ([],["azione","richiamo"]):
        current=narrative[-1]
        stack=list(reversed(combat))+[current]
        index=len(stack)
        stack.extend(reversed(header))
        for prior in reversed(narrative):
            if prior!=current:
                stack.insert(index,prior)
                index+=1
        assert stack[::-1]==header+narrative+combat
# La freccia iniziale, ad altezza 0.46 H nella foto, non deve più entrare nella colonna.
assert max_bottom<.46
for yaw in range(360):
    dx,dy=sin(radians(yaw)),-cos(radians(yaw))
    for sign in (-1,1):
        radius=hypot(dx*6+sign*dy*7,dy*6-sign*dx*7)+1.5
        assert radius<12 and radius<16
print(f"OK {samples} casi, 360 direzioni, fondo massimo colonna {max_bottom:.1%} dello schermo. Solo geometria nominale, nessun rendering UE.")
