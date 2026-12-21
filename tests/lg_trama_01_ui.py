"""LG-TRAMA-01-ui. Controlli statici e geometrici offline, senza compilare o avviare UE."""
from functools import lru_cache
import os
import json
from pathlib import Path
import re
import struct
import sys

if not __debug__:
    raise SystemExit("Eseguire senza -O")
ui = Path(__file__).resolve().parents[1]
story = ui
cpp = (ui/"Source/LaGola/GolaHUD.cpp").read_text(encoding="utf-8")
api = story/"Source/LaGola/GolaNinna"
header = api.with_suffix(".h").read_text(encoding="utf-8")
data = api.with_suffix(".cpp").read_text(encoding="utf-8")
for sig in ("int32 GolaPagineTotali();","FString GolaPagina(int32 I);","FString GolaVerso(int32 I);"):
    assert sig in header
assert '#include "GolaNinna.h"' in cpp
def collection(name):
    block = data.split(name+"[] = {",1)[1].split("};",1)[0]
    matches = re.findall(r'TEXT\(("(?:\\.|[^"\\])*")\)\s*(,|$)?',block)
    texts, text = [], ""
    for tok,comma in matches:
        text+=json.loads(tok)
        if comma:
            texts.append(text)
            text=""
    return texts+([text] if text else [])
pages, verses = collection("Pagine"), collection("Versi")
assert len(pages)==20 and len(verses)==7
assert "E.M." in pages[18] and "\n" in pages[19]
reader = cpp.split("// Ordine visivo delle schede.",1)[1].split("if (GM->MenuKind != 1)",1)[0]
for token in ("Diario del Lanternaio", "Ninna nanna di Soglia","BestiaryEntry", "BestiaryKills.GetKeys",
              "GM->MenuSel = 0", "bLoreOn", "MzVoci.IsEmpty()", "MzVoci.IsValidIndex", "ParseIntoArrayLines", "GolaPagineTotali()",
              "MzPos = 0; MzPos < MzTotale", "MzPos == 18 ? 19 : MzPos == 19 ? 18 : MzPos",
              "MzI = 1; MzI <= 7", "MzSchede[] = { 0, 2, 1 }", "MzTab + 2) % 3","MzTab + 1) % 3"):
    assert token in reader, token
for flag,fun in (("pagina","GolaPagina"),("verso","GolaVerso")):
    gate = f'if (!GM->Flags.Contains(FString::Printf(TEXT("{flag}_%d"), MzI))) continue;'
    assert reader.index(gate)<reader.index(fun+"(MzI)")
    assert cpp.count(fun+"(MzI)")==1
for token in ("GM->LorePage", "pagine su", "pagina %d di %d", "Pagina %d", "Verso %d"):
    assert token not in cpp
for token in ("Flags.Add","Flags.Remove","GolaSetteVersi","ninna_nyx","ninna_erebo","Canta","Abel","Varn","E.M.","CurDlg", "OpenMenu("):
    assert token not in reader
assert not re.search(r'TEXT\("[^"]*%d',reader.replace('TEXT("pagina_%d")','').replace('TEXT("verso_%d")',''))
for token in ("EKeys::Gamepad_LeftShoulder", "EKeys::Gamepad_RightShoulder", "Left()", "Right()", "Up()", "Down()", "Confirm()", "Back()", "Click()"):
    assert token in reader
for token in ("bPauseOpen && JP({ EKeys::Gamepad_FaceButton_Top })","JP({ EKeys::L })", "GM->OpenMenu(3)", "GM->MenuKind == 0 && !bPauseOpen && GM->bPaused", 'GM->CurDlg.Id == TEXT("ninna")','GM->CurDlg.Id == TEXT("pagina")','Mondo->CurrentFloor == 101','Mondo->Flags.Contains(TEXT("ninna_nyx")) || Mondo->Flags.Contains(TEXT("ninna_erebo"))','GM->FinAbel.Get()', 'if (!MzAbel || MzAbel->bDead) return;', 'TEXT("Affronta Abel")', 'else if (!GM->CurrentObjective', 'GM->QteAttivo() && !GolaHudNinnaAlFondo(GM)', '!GolaHudNinnaAlFondo(GM) && !TipCur.IsEmpty()'):
    assert token in cpp, token
assert cpp.count("!GolaHudNinnaAlFondo(GM) && GM->CurrentFloor > 0")==2
print("OK API Missioni, filtri prima della lettura, nessun contatore, comandi, rami al 101")
# Modello di navigazione per salvataggi vuoti, sparsi, completi e combinazioni di versi.
order = [*range(18),19,18]
assert sorted(order)==list(range(20))
for flags in [set(),{0},{18},{19},{0,17,18,19},set(range(20)),{-1,2,20,45}]:
    visible=[i for i in order if i in flags]
    assert set(visible)==flags.intersection(range(20))
    for cap in (12,14,15):
        for sel in range(len(visible)):
            first=max(0,min(sel-cap//2,len(visible)-cap))
            assert first<=sel<first+cap
            assert ((sel+1)%len(visible)-1)%len(visible)==sel
for mask in range(128):
    found={i+1 for i in range(7) if mask>>i & 1}
    shown=[verses[i-1] for i in range(1,8) if i in found]
    assert shown==[verses[i-1] for i in sorted(found)]
print("OK modello per 7 insiemi di pagine e 128 combinazioni dei versi")

# Larghezze unitarie dal font TrueType del motore. Nessun avvio del motore.
if len(sys.argv) < 2 and not os.getenv("GOLA_FONT_UI"):
    raise SystemExit("Indicare il percorso di Roboto-Regular.ttf oppure impostare GOLA_FONT_UI")
font = Path(sys.argv[1] if len(sys.argv)>1 else os.environ["GOLA_FONT_UI"]).read_bytes()
def u(p):
    return struct.unpack_from(">H",font,p)[0]
tables={a.decode():o for a,c,o,n in struct.iter_unpack(">4sIII",font[12:12+16*u(4)])}
cm=tables["cmap"]
p=cm+next(n for i,j,n in struct.iter_unpack(">HHI",font[cm+4:cm+4+8*u(cm+2)]) if (i,j)==(3,1))
assert u(p)==4
n=u(p+6)//2
em=u(tables["head"]+18)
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
        return (10*96/72)*u(tables["hmtx"]+4*min(g,u(tables["hhea"]+34)-1))/em
    raise AssertionError(c)
def rows(t,size,span):
    result=[]
    for para in t.splitlines():
        row=""
        for word in para.split():
            assert width(word)*size<=span
            cand=(row+" "+word).strip()
            if width(cand)*size>span:
                result.append(row)
                row=word
            else:
                row=cand
        if row:
            result.append(row)
    assert " ".join(result)==" ".join(t.split())
    return len(result)
def geometry(w,h,zoom,extra):
    original=min(2.4,max(.8,h/720*1.15))*zoom
    s=min(original,h/570,w/840)
    panel=min(w/s-40,940)
    tall=min(h/s-40,570)
    cap=int((tall-58-18-76)/29)
    assert cap>0 and cap*29+76<tall-58
    assert max(map(width,("Diario del Lanternaio","Ninna nanna di Soglia","Bestiario")))*1.15*extra < panel/3-14
    mid=width("Su / giù   Sfoglia     Invio   Avanti")*extra
    assert 24+width("Sinistra / destra   Schede")*extra < (panel-mid)/2
    assert (panel+mid)/2 < panel-142
    assert sum(rows(v,1.25*extra,panel-80) for v in verses)<=cap
    maxr=0
    for page in pages:
        for i in range(25,17,-1):
            sc=i/20
            r=rows(page,sc*extra,panel*.68-56)
            if r*22*sc <= tall-58-76-12:
                break
        else:
            raise AssertionError((w,h,zoom,r))
        maxr=max(maxr,r)
    for item in pages+verses:
        r=rows(item,1.15*extra,min(w/original-40,940)-56)
        assert 104+24*r+26 < h/original
    return cap,maxr
sizes=[(960,540),(1024,768),(1280,720),(1366,768),(1600,900),(1920,1080),(2560,1440),(3440,1440),(3840,2160)]
count=0
for w,h in sizes:
    for pct in range(80,131,5):
        for extra in (1,1.08):
            cap,maximum=geometry(w,h,pct/100,extra)
            count+=1
            if pct==100 and extra==1:
                print(f"{w}x{h}  righe indice {cap}, massimo righe pagina {maximum}")
print(f"OK {count} assetti geometrici su testi effettivi di Missioni, 80-130%, larghezza nominale e +8%.")
print("Verifiche statiche e modello indipendente. Nessuna esecuzione C++, prova di input reale o verifica visiva in UE.")
