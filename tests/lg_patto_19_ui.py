'''Sette Ceri, controllo statico e dimensioni nominali. Eseguire con Python -B.'''
import re
import struct
import sys
from functools import lru_cache
from itertools import product
from math import radians, sin, cos, dist
from pathlib import Path

root = Path(__file__).resolve().parents[1]
def source(path):
    return (root/path).read_text(encoding='utf-8-sig')

def cpp(name):
    return source("Source/LaGola/Gola"+name+".cpp")

def ordered(s, *terms):
    start=0
    for token in terms:
        start=s.index(token,start)+len(token)

hud, ninna, gm, borgo = map(cpp,["HUD","Ninna","GameMode","Borgo"])
ordered(gm,"void AGolaGameMode::EnterCity()", "CurrentFloor = 0;", "BuildCity();","GolaIndiziPiano(this);")
ordered(gm,"void AGolaGameMode::BuildCity()", "BuildCityDistricts(House);")
ordered(cpp("City"),"void AGolaGameMode::BuildCityDistricts(", "BuildBorgo(Used, House);")
ordered(borgo,"void AGolaGameMode::BuildBorgo(", "if (M) Interactables.Add({M, Kind, Label})",
        "for (const FServDef& Sv : GServizi)", "const FVector C = BPol(Sv.Rr, Sv.Aa)",
        'Cartello(C + (Sv.Tipo == 3 ? FVector(120, -510, 0) : FVector(0, -1000.f, 0)), FString(TEXT("luogo:servizio")), FString::Printf(TEXT("%s — %s"), Sv.Nome, Sv.Desc))')
assert "static constexpr bool bLoreOn = true" in source("Source/LaGola/GolaGameMode.h")
ordered(gm,"void AGolaGameMode::Interact(", "Best = FocusInteractable(P)", "K = Best->Kind",
        "if (bLoreOn && GolaIndizioUsa(this, K, P)) return;", "FedeInteract(K, P)")
ordered(gm,"FInteractable* AGolaGameMode::FocusInteractable(", "I.Actor->IsHidden()", "Dist > 340.f",
        "FMath::Abs(D.Z) > 300.f", "FocusActor = Best ? Best->Actor : nullptr")
ordered(ninna,"void GolaIndiziPiano(", "if (GM->InInterior())", "if (GM->CurrentFloor == 0)",
        'Cartello.Kind == TEXT("luogo:servizio")', 'IsValid(Cartello.Actor)', 'Cartello.Label.StartsWith(TEXT("Cappella dei Sette Ceri — "))',
        'Cartello.Kind = TEXT("ninna:ceri")', 'Cartello.Label += TEXT("\\nSotto le candele')
ordered(ninna,'const bool bCeri = K == TEXT("ninna:ceri")', '&& !bCeri) return false;', 'Voce.Actor == GM->FocusActor.Get()',
        "if (!Scelto) return true;", "if (bCeri)", "GM->CurrentFloor != 0 || GM->InInterior()", "GM->Msg(Descrizione)", "return true;", "if (bTobia)")
assert not re.search(r'Flags|AddXP|Verso|SetActorHidden|FocusActor.Reset', ninna.split("if (bCeri)")[1].split("if (bTobia)")[0])
ordered(hud, "P->NearChest()", "GM->FocusInteractable(P)", 'I->Kind == TEXT("ninna:ceri")',
        "if (!bMzFotoPresa", 'I->Label.Split(TEXT("\\n")', '*K(TEXT("usa")), *MzNome',
        "GolaHudRighe(*this, MzIncisione, FS(), 1.15f * S, MzLimite)", "MzOccupati.Emplace", "Txt(MzRighe[MzI]", "} else Pr =")
assert 'TEXT("usa"), TEXT("E"), TEXT("A")' in hud
assert '("IA_Interact", "E")' in source("Content/Python/gola_input.py")
assert "('IA_Interact', 'Gamepad_FaceButton_Bottom')" in source("Content/Python/gola_input_pad.py")
ordered(cpp("Character"), "void AGolaCharacter::InteractPressed()", "GM->Interact(this);")
assert 'Lb.FindChar(TEXT(\'—\'), Cut)' in hud
name, history_text, radius, angle = re.search(r'TEXT\("(Cappella dei Sette Ceri)"\), TEXT\("([^"]+)"\), (\d+).f, (\d+).f, 3',borgo).groups()
inscription = re.search(r'Cartello.Label \+= TEXT\("\\n([^"]+)"\)',ninna)[1]
assert inscription == "Sotto le candele leggi «Sette ceri, sette versi. Chi li canta tutti fa dormire il pozzo.»"
assert ninna.count(inscription)==1
assert "BGola(0.f, 10500.f, 0.f)" in borgo and "C + FVector(0, -420, 0)" in borgo
x,y = int(radius)*cos(radians(int(angle))), 10500+int(radius)*sin(radians(int(angle)))
assert "Sv.Tipo == 3 ? FVector(120, -510, 0)" in borgo and "Sv.Tipo == 3 ? FVector(0, -630, 0)" in borgo
assert dist((x+120,y-510),(x,y-630)) <= 340 and dist((x+120,y-510),(x,y-420)) <= 340
print(f"OK catena Soglia, cartello ({x+120:.0f},{y-510:.0f}), focus, E/A, nessun progresso. Candele a 150 cm dal cartello.")
# TTF come in tests/verifica_layout_gola.py. FS 10 pt, FM stimato a 13 pt, a 96 dpi.
if len(sys.argv) != 2:
    raise SystemExit("Passare il percorso di Engine/Content/Slate/Fonts/Roboto-Regular.ttf")
font = Path(sys.argv[1]).read_bytes()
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
for term in ("FMath::Min(600 * S, W * 0.58f - 40 * S)", "(42 + MzRighe.Num() * 23) * S", "H * 0.715f - 12 * S",
             "(32 + MzI * 23) * S", "W * 0.48f, FM(), 1.f", "24 * S, 1)"):
    assert term in hud
cases=0
maximum=0
minimum=10000
for (w,h), pct, key, extra in product([(960,540),(1024,768),(1280,720),(1366,768),(1600,900),(1920,1080),(2560,1440),(3440,1440),(3840,2160)],range(80,131,5),('E','A'),(1,1.08)):
    scale=min(2.4,max(.8,h/720*1.15))*pct/100
    fm=1.3*scale
    title=f"[{key}]  {name}"
    limit=min(600*scale,w*.58-40*scale)
    lines=wrap(inscription,1.15*scale*extra,limit)
    maximum=max(maximum,len(lines))
    assert width(title)*fm*extra <= limit
    assert height*fm < 25*scale and height*1.15 < 23
    bottom=min(.66*h+34*scale,.715*h-12*scale)
    top=bottom-(42+23*len(lines))*scale
    assert 0<top<bottom and limit+40*scale<=w*.58+.001
    assert top+(32+23*(len(lines)-1)+1.15*height)*scale < bottom
    gap=.715*h-6*scale-bottom
    assert gap > 0
    minimum=min(gap,minimum)
    history=wrap(history_text,fm*extra,.48*w)
    assert .76*h+((len(history)-1)*24+height*1.3)*scale < h
    if w==960 and pct==100 and key=='E' and extra==1:
        old=width(title+" — "+history_text+" "+inscription)*fm+40*scale
        print(f"960x540 100%: prima {old:.1f} px, ora {limit+40*scale:.1f} px, y {top:.1f}..{bottom:.1f}, {len(lines)} righe",lines)
        assert old > w
    cases+=1
print(f"OK {cases} configurazioni, massimo {maximum} righe di iscrizione, margine minimo sui messaggi {minimum:.1f} px. Simulazione, nessun avvio UE.")
