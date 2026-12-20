"""Modello di ricambio a confronto con la regola precedente, senza Unreal."""
from pathlib import Path
import math
import re
new=(Path(__file__).resolve().parents[1]/"Source/LaGola/GolaCity.cpp").read_text(encoding="utf-8")
def visible(p):
    # Camera in (0,0), orientata verso +X. Tutte le distanze in metri.
    d=math.hypot(*p)
    return d<2.5 or p[0]/d>.2

def exchange(current, actor, agent, target, opening=None, available=24, inside=False, fallen=False, covered=True, drawn=False):
    """Una casella contendibile, altre 23 occupate e protette. Escluso il ladro."""
    for token in ("CrowdFar = 4500.f", "CrowdFar + 500.f", "if (InVista(A.Pos))",
                  "D2 <= 2500.f * 2500.f", "C.Key < Ld * 0.5f", "MzRiservati.Contains(b)",
                  "MzCoperto(185.f) || !MzCoperto(20.f)", "int32 MzRaggi = 24;"):
        assert token in new
    src = visible(actor) and (math.hypot(*actor)<50 or (current and (not covered or drawn or available<21)))
    if fallen and src:
        return False,0
    dist=math.hypot(*target)
    if dist>45:
        return False,0
    rays=0
    if visible(target) and (current or dist<35):
        minimum=int(re.search(r"MzRaggi < (\d+)",new).group(1)) if current else 2
        heights=[1.85,.2]
        if current and "!MzCoperto(110.f)" in new:
            heights.append(1.1)
        assert len(heights)==minimum
        if dist<=25 or available<minimum:
            return False,0
        # Finestra a meta' del tratto. Occhio a 1.6 m, terreno piatto.
        for h in heights:
            rays+=1
            if opening and opening[0]<(1.6+h)/2<opening[1]:
                return False,rays
    if fallen:
        return True,rays
    d=math.hypot(*agent)
    kept=(visible(agent) or not inside) and d<50
    kept |= src and "MzCorpiInVista.Contains(B.Agent)" in new and current
    if not kept:
        return True,rays
    protected=visible(agent) or (src and "MzCorpiInVista.Contains(Wi)" in new and current)
    return not protected and dist**2<d**2*.5,rays

cases=[
    ("907, visibile a 51.09 m",(51.09,0),(51.2,0),(-12,0),dict(covered=False),True,False),
    ("4742, oltre 55 m, disegnato",(55.59,0),(55.6,0),(-12,0),dict(drawn=True),True,False),
    ("visibilita ignota, raggi per gli ingressi",(51,0),(51,0),(-12,0),dict(available=20),True,False),
    ("caduto lontano in vista",(65,0),(65,0),(-8,0),dict(fallen=True,covered=False),True,False),
    ("arrivo davanti oltre 35 m",(-51,0),(-51,0),(44,0),dict(opening=(0.,2.)),True,False),
    ("finestra, riuso da -39 a +27 m",(-39,0),(-39,0),(27,0),dict(opening=(1.,1.60)),True,False),
    ("stessa distanza, muro pieno",(-39,0),(-39,0),(27,0),{},True,True),
    ("testa libera",(-39,0),(-39,0),(27,0),dict(opening=(1.61,1.9)),False,False),
    ("piedi liberi",(-39,0),(-39,0),(27,0),dict(opening=(.7,1.0)),False,False),
    ("entro 25 m",(-39,0),(-39,0),(25,0),{},False,False),
    ("due soli raggi residui",(-39,0),(-39,0),(27,0),dict(available=2),True,False),
    ("corpo prima del limite e agente oltre",(49.99,0),(50.03,0),(-12,0),{},True,False),
    ("corpo e agente oltre il limite",(50.03,0),(50.06,0),(-12,0),{},True,True),
    ("donatore in vista",(29,0),(29.03,0),(-10,0),{},False,False),
    ("entrambi dietro",(-39,0),(-39,0),(-10,0),{},True,True),
    ("caduto in vista",(11,0),(11,0),(-8,0),dict(fallen=True),False,False),
    ("caduto alle spalle",(-11,0),(-11,0),(-8,0),dict(fallen=True),True,True),
    ("margine del cono, pool pieno",(2.01,9.79),(1.99,9.79),(-5,0),{},True,False),
    ("destinazione troppo lontana",(-49,0),(-49,0),(-46,0),{},False,False),
]
for name,actor,agent,target,options,before,after in cases:
    for source,expected in [(False,before),(True,after)]:
        result,rays=exchange(source,actor,agent,target,**options)
        assert result==expected and rays<=options.get("available",24), (name,result,expected)
    print("OK",name,"riuso",before,"->",after)
for source in (False,True):
    rays=24
    for _ in range(100):
        _,used=exchange(source,(-39,0),(-39,0),(27,0),available=rays)
        rays-=used
        assert rays>=0
    assert rays==0
print("OK",len(cases),"casi prima/dopo, limite 24 raggi rispettato")
