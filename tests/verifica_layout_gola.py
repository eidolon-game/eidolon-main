"""Prova offline. Eseguire con Python -B, nessun pacchetto da installare."""
from pathlib import Path
import argparse
import re
import struct
from functools import lru_cache

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("font", type=Path, help="Percorso a Engine/Content/Slate/Fonts/Roboto-Regular.ttf")
args = parser.parse_args()
src = Path(__file__).resolve().parents[1] / "Source/LaGola"
hud = (src / "GolaHUD.cpp").read_text(encoding="utf-8-sig")
for fragment in ['W * 0.4f', '23 + 23 * MzTitolo.Num() + 19 * MzDettaglio.Num()',
                 'QY = Y + MzBoxH', 'LY += MzPasso', '0.66f - 3 * S',
                 'GolaHudRaggioMappa(H, S) + 84 * S', '16 * S, 19 * S', 'Rad = GolaHudRaggioMappa(H, S)', '84 + 4 * 16 + 3', 'H - 205 * S - MzBoxH', '0.95f * MzPasso / (19 * S)', 'Hud.GetTextSize']:
    assert fragment in hud, fragment

gm = (src / 'GolaGameMode.cpp').read_text(encoding='utf-8')
acts = re.findall(r'TEXT\("(ATTO [^"]+)"\)', gm)
assert len(acts) == 10
title, sub = [re.search(r'TEXT\("(' + s + r'[^"]*)"\)', gm)[1] for s in ('Trova la Chiave del Piano', 'Il mostro con la chiave')]
area, saved = "AREA 1 — l'accampamento", "Salvato (automatico)."
# Misure nominali del font locale, senza kerning o arrotondamento del rasterizzatore.
font = args.font.read_bytes()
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

def check(w,h,zoom,act,states,extra=1.0,show=False):
    s = min(2.4,max(.8,h/720*1.15))*zoom
    limit = .40*w
    titles = wrap(title,s*extra,limit)
    details = wrap(sub,.95*s*extra,limit)
    y = (146 + (28*(1+(states-1)//3) if states else 0))*s
    box_top = y - 6*s
    sub_step = max(19*s,height*.95*s+2)
    box_h = (23 + 23*len(titles))*s + sub_step*len(details)
    if states>3:
        y = max(y-12*s,min(y,h-205*s-box_h))
        box_top = y-6*s
        assert box_top >= 180*s
    box_end = box_top + box_h
    qy = y+box_h
    last = y+(17+21*len(titles))*s+sub_step*(len(details)-1)
    assert last+height*.95*s+1.5 <= box_end < qy
    assert box_end <= h-209*s, (w,h,zoom,states,box_end,h-209*s)
    box_right = 50*s + max(width(line)*size*extra for lines,size in [(titles,s),(details,.95*s)] for line in lines)
    lx = w-20*s
    assert box_right < lx-limit and box_right < w-224*s
    rad = min(92*s,max(82*s,(h*.66-(84+4*16+3)*s)*.5))
    if zoom<=1.2:
        assert rad==92*s
    start = ly = 2*rad+84*s
    key_end = (26+36+.85*height)*s+2*rad+1.5
    assert key_end < ly
    end = .66*h-3*s
    step = min(19*s,max(16*s,(end-ly)/4))
    scale = .95*step/19
    assert height*scale+1.5 < step
    shown = []
    for msg in [area,act,saved]:
        lines = wrap(msg,scale*extra,limit)
        if ly+len(lines)*step > end+.01:
            continue
        shown.append(msg)
        if show:
            for i,line in enumerate(lines):
                print(f'  y={ly+i*step:.1f}  {line}')
        ly += step*len(lines)
    assert area in shown and act in shown, (w,h,zoom,act,shown)
    assert ly<=end+.01 and ly<.66*h and ly<.715*h-6*s
    assert saved in shown, (w,h,zoom,act,shown,step)
    if show:
        print(f'  Obiettivo da {box_top:.1f} a {box_end:.1f}, prima missione successiva y={qy:.1f}')
        for i,line in enumerate(details):
            print(f'  y={last+(i+1-len(details))*sub_step:.1f}  {line}')
    return len(details),key_end,start,ly,end,len(shown)
print("Controlli statici. Modello Roboto Regular 10 pt, 96 dpi. Coordinate in pixel, ombra 1.5 px.")
print("Prima, a 960x540, stima larghezza indizio e atto (limite colonna 384 px)")
print(round(width(sub)*.95*.8625,1),round(width(acts[0])*.95*.8625,1))
print("Dopo, a 960x540, scala normale e nessun comando al centro")
check(960,540,1,acts[0],0,show=True)
print("Risoluzione     righe indizio   fine chiave   inizio/fine registro    limite    avvisi")
sizes = [(960,540),(1280,720),(1366,768),(1600,900),(1920,1080),(2560,1440),(3840,2160)]
total = omitted = 0
for w,h in sizes:
    d,k,a,b,z,v=check(w,h,1,acts[0],0)
    print(f'{w:4}x{h:<4} {d:14} {k:13.1f} {a:11.1f} {b:9.1f} {z:10.1f} {v:8}')
    for pct in range(80,131,5):
        zoom = pct / 100
        for act in acts:
            for states in (0,1,6):
                for extra in (1,1.08):
                    *_,count = check(w,h,zoom,act,states,extra)
                    total += 1
                    omitted += int(count<3)
print(f'OK {total} combinazioni con tutte le introduzioni, 0/1/6 stati, scala 80-130%, spazio per comando e sottotitoli, larghezze nominali e +8%.')
print(f'Avvisi completi di area e atto in ogni caso. Salvataggio più vecchio omesso in {omitted} casi per lasciare libero il comando.')
print('Simulazione geometrica indipendente dal motore. Non verifica la resa a schermo né esegue il C++.')
