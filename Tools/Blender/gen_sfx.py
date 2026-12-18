"""La Gola - generatore procedurale di suoni (numpy -> WAV 44.1 kHz 16 bit).
Ambienti (loop senza cuciture, stereo) + effetti (mono, 3D).
Uso: python3 gen_sfx.py  -> Content_Raw/Audio/S_*.wav
"""
import numpy as np, os, wave, struct
from scipy.signal import butter, lfilter, fftconvolve
SR = 44100; OUT = "/mnt/user-data/outputs/LaGola_UE/Content_Raw/Audio"; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

def t(sec): return np.arange(int(round(SR*sec)))/SR
def tn(n): return np.arange(int(n))/SR
def noise(sec): return rng.standard_normal(int(round(SR*sec)))
def brown(sec):
    n = np.cumsum(noise(sec)); n -= np.linspace(n[0], n[-1], n.size); return n/ (np.abs(n).max()+1e-9)
def lp(x, fc, o=2): b,a = butter(o, min(fc,SR/2-1)/(SR/2), 'low'); return lfilter(b,a,x)
def hp(x, fc, o=2): b,a = butter(o, max(fc,10)/(SR/2), 'high'); return lfilter(b,a,x)
def bp(x, lo, hi, o=2): b,a = butter(o, [max(lo,10)/(SR/2), min(hi,SR/2-1)/(SR/2)], 'band'); return lfilter(b,a,x)
def env(sec, a=0.01, d=0.1, s=0.0, r=0.2, hold=0.0):
    n=int(round(SR*sec)); e=np.zeros(n); i=0
    A=int(SR*a); D=int(SR*d); H=int(SR*hold); R=int(SR*r)
    e[:A]=np.linspace(0,1,A); i=A
    e[i:i+D]=np.linspace(1,s,D); i+=D
    e[i:i+H]=s; i+=H
    e[i:i+R]=np.linspace(s,0,min(R,n-i)); return e[:n]
def lfo(sec, f, ph=0): return 0.5+0.5*np.sin(2*np.pi*f*t(sec)+ph)
def norm(x, g=0.9): m=np.abs(x).max(); return x/m*g if m>0 else x
def loopify(x, xf=1.0):
    """Crossfade la coda sull'inizio: loop senza click."""
    n=int(SR*xf); a=x[:n]; b=x[-n:]; w=np.linspace(0,1,n)
    y=x[:-n].copy(); y[:n]=a*w + b*(1-w); return y
def reverb(x, sec=0.8, wet=0.3):
    ir = noise(sec)*np.exp(-np.linspace(0,6,int(round(SR*sec)))); ir=lp(ir,4000)
    y = fftconvolve(x, ir)[:x.size]; return x*(1-wet)+norm(y, np.abs(x).max())*wet
def save(name, x, stereo=False):
    x = np.clip(x, -1, 1)
    p=f"{OUT}/S_{name}.wav"
    with wave.open(p,'w') as w:
        w.setnchannels(2 if stereo else 1); w.setsampwidth(2); w.setframerate(SR)
        if stereo and x.ndim==1: x=np.stack([x,x],1)
        w.writeframes((x*32767).astype('<i2').tobytes())
    print("W", name, round(x.shape[0]/SR,2), "s")
def pops(sec, rate, lo=800, hi=3000, dur=0.02):
    """scoppiettii casuali (fuoco, bolle)"""
    y=np.zeros(int(round(SR*sec))); n=int(rate*sec)
    for _ in range(n):
        i=rng.integers(0, y.size-int(SR*dur)); f=rng.uniform(lo,hi); d=int(SR*dur*rng.uniform(0.5,1.5))
        y[i:i+d]+=np.sin(2*np.pi*f*tn(d))*np.exp(-np.linspace(0,8,d))*rng.uniform(0.3,1)
    return y
def drips(sec, rate, lo=1200, hi=2600):
    y=np.zeros(int(round(SR*sec)))
    for _ in range(int(rate*sec)):
        i=rng.integers(0,y.size-SR//4); d=SR//5; f=rng.uniform(lo,hi); tt=tn(d)
        y[i:i+d]+=np.sin(2*np.pi*(f*(1+0.6*np.exp(-tt*40)))*tt)*np.exp(-tt*25)*rng.uniform(0.2,0.6)
    return y
def stereo(l, r): return np.stack([l,r],1)

# ---------------- AMBIENTI (loop 12 s) ----------------
L=12.0
def amb_sale():     # vento tra cristalli di sale, tintinnii
    w = bp(noise(L), 300, 1500)*(0.3+0.7*lp(np.abs(noise(L)),0.3)) ; w=lp(w,2000)
    tink = pops(L, 1.2, 3000, 6000, 0.15)*0.25
    return norm(reverb(w*0.6+tink, 1.5, 0.4))
def amb_bosco():    # fronde rovesciate che frusciano, scricchiolii
    r = hp(noise(L), 2000)*(0.2+0.8*lp(np.abs(noise(L)),0.5)); r=lp(r,7000)*0.5
    creak = pops(L, 0.5, 80, 220, 0.4)*0.3
    return norm(reverb(r+creak,1.0,0.25))
def amb_lago():     # gocce, acqua che lambisce
    lap = lp(noise(L), 400)*lfo(L,0.18)*0.7
    return norm(reverb(lap + drips(L, 1.5)*0.8, 2.0, 0.5))
def amb_caldera():  # rombo di lava, bolle, vento gelido
    rum = lp(brown(L), 80)*1.2
    bub = pops(L, 3, 150, 500, 0.06)*0.5
    wind = bp(noise(L), 500, 2500)*lfo(L,0.11,1)*0.25
    return norm(rum+bub+wind)
def amb_mare():     # onde pensili
    w = lp(noise(L), 900)*(lfo(L,0.12)**2)*0.9 + lp(noise(L),300)*0.3
    return norm(reverb(w,1.2,0.3))
def amb_pietra():   # bordone di caverna, gocce, muschio che respira
    tt=t(L); dr = (np.sin(2*np.pi*55*tt)+0.5*np.sin(2*np.pi*82.5*tt))*0.25*(0.7+0.3*lfo(L,0.07))
    return norm(reverb(dr + drips(L,0.8,600,1400)*0.5 + lp(noise(L),120)*0.3, 2.5, 0.5))
def amb_sole():     # ronzio bianco, scintillio
    tt=t(L); hum = sum(np.sin(2*np.pi*f*tt+p)*g for f,p,g in [(110,0,0.3),(165,1,0.2),(220,2,0.15),(330,0.5,0.1)])
    shim = hp(noise(L), 6000)*lfo(L,0.3)*0.08
    return norm(hum*(0.8+0.2*lfo(L,0.2))+shim)
def amb_tempo():    # tic-tac, ingranaggi
    y=np.zeros(int(SR*L)); per=int(SR*1.0)
    for i in range(0, y.size-SR//10, per):
        d=SR//25; f=2200 if (i//per)%2==0 else 1600; y[i:i+d]+=np.sin(2*np.pi*f*tn(d))*np.exp(-np.linspace(0,10,d))*0.5
    gear = bp(noise(L), 150, 400)*(0.5+0.5*np.sin(2*np.pi*2.3*t(L)))*0.25
    return norm(reverb(y+gear,1.8,0.4))
def amb_ventre():   # battito, gorgoglio, carne umida
    y=np.zeros(int(SR*L)); per=int(SR*1.1)
    for i in range(0, y.size-SR//3, per):
        for off,g in [(0,1.0),(int(SR*0.18),0.7)]:
            d=SR//6; k=i+off; y[k:k+d]+=np.sin(2*np.pi*48*tn(d))*np.exp(-np.linspace(0,7,d))*g*0.8
    gur = lp(pops(L, 4, 60, 240, 0.12),600)*0.4 + lp(noise(L),200)*lfo(L,0.4)*0.25
    return norm(y+gur)
def amb_bocca():    # respiro lento, saliva, un ringhio lontano
    br = lp(noise(L), 700)*(lfo(L,0.1)**1.5)*0.8
    sal = drips(L, 1.0, 400, 900)*0.5
    tt=t(L); gr = lp(np.sign(np.sin(2*np.pi*38*tt))*0.3, 300)*lfo(L,0.08,2)**3
    return norm(reverb(br+sal+gr,2.5,0.5))
def amb_brace():    # crepitio della Selva di Brace
    hiss = hp(noise(L), 3000)*0.12*(0.6+0.4*lp(np.abs(noise(L)),2))
    return norm(hiss + pops(L, 14, 1000, 5000, 0.02)*0.7 + lp(brown(L),150)*0.3)
def amb_soglia():   # città: vento, brusio lontano, campana
    wind = bp(noise(L), 200, 900)*lfo(L,0.09)*0.4
    murm = bp(noise(L), 250, 600)*lp(np.abs(noise(L)),3)*0.25
    bell=np.zeros(int(SR*L)); d=SR*3; tt=tn(d); i=SR*2
    bell[i:i+d]+=(np.sin(2*np.pi*440*tt)+0.5*np.sin(2*np.pi*660*tt)+0.3*np.sin(2*np.pi*1100*tt))*np.exp(-tt*1.5)*0.25
    return norm(reverb(wind+murm+bell,2.0,0.35))
AMB = dict(Sale=amb_sale, Bosco=amb_bosco, Lago=amb_lago, Caldera=amb_caldera, Mare=amb_mare, Pietra=amb_pietra,
           Sole=amb_sole, Tempo=amb_tempo, Ventre=amb_ventre, Bocca=amb_bocca, Brace=amb_brace, Soglia=amb_soglia)
for k,f in AMB.items():
    m = loopify(f(), 1.5); r = loopify(norm(f()), 1.5) if k in ("Sale","Mare","Bosco") else m
    save(f"Amb_{k}", stereo(m, r*0.9+m*0.1), stereo=True)

# ---------------- EFFETTI ----------------
def sfx_colpo_carne():  # tonfo umido
    d=0.25; tt=t(d); return norm(lp(noise(d),500)*env(d,0.002,0.08,0.2,0.15) + np.sin(2*np.pi*90*tt*np.exp(-tt*6))*env(d,0.001,0.12,0,0.1)*0.8)
def sfx_colpo_metallo():
    d=0.6; tt=t(d); y=sum(np.sin(2*np.pi*f*tt)*np.exp(-tt*k) for f,k in [(1800,9),(2700,12),(4100,16),(620,6)])*0.3
    return norm(y*env(d,0.001,0.1,0.3,0.45)+hp(noise(d),3000)*env(d,0.001,0.03,0,0.02)*0.5)
def sfx_blocco():
    d=0.5; tt=t(d); y=sum(np.sin(2*np.pi*f*tt)*np.exp(-tt*k) for f,k in [(900,8),(1350,11),(2100,14)])*0.35
    return norm(y+lp(noise(d),800)*env(d,0.001,0.06,0,0.05)*0.9)
def sfx_freccia():
    d=0.35; w=bp(noise(d),1500,6000)*env(d,0.02,0.1,0.4,0.2); return norm(w*(1+np.sin(2*np.pi*18*t(d))*0.4))
def sfx_sparo():
    d=0.8; tt=t(d); crack=hp(noise(d),1200)*env(d,0.0005,0.04,0,0.03); boom=lp(noise(d),250)*env(d,0.002,0.3,0.2,0.4)
    return norm(reverb(crack*0.9+boom*1.2+np.sin(2*np.pi*70*tt)*np.exp(-tt*8)*0.6,0.6,0.35))
def sfx_ruggito():
    d=1.4; tt=t(d); f=90*(1+0.5*np.exp(-tt*2))*(1+0.05*np.sin(2*np.pi*6*tt))
    ph=2*np.pi*np.cumsum(f)/SR; y=np.sign(np.sin(ph))*0.5+np.sin(ph*2)*0.3+lp(noise(d),1500)*0.35
    return norm(reverb(bp(y,80,2500)*env(d,0.05,0.3,0.7,0.6),1.2,0.4))
def sfx_morte_mostro():
    d=1.6; tt=t(d); f=160*np.exp(-tt*1.2)+40; ph=2*np.pi*np.cumsum(f)/SR
    y=np.sign(np.sin(ph))*0.4+lp(noise(d),900)*0.4; return norm(reverb(bp(y,60,2000)*env(d,0.03,0.5,0.5,0.9),1.5,0.45))
def sfx_urlo_goblin():
    d=0.7; tt=t(d); f=600+300*np.sin(2*np.pi*4*tt)+400*np.exp(-tt*3); ph=2*np.pi*np.cumsum(f)/SR
    y=np.sin(ph)*0.5+np.sin(ph*2.01)*0.25+hp(noise(d),2000)*0.15; return norm(reverb(y*env(d,0.02,0.2,0.6,0.3),0.8,0.3))
def sfx_passo():
    d=0.15; return norm(lp(noise(d),600)*env(d,0.002,0.05,0.1,0.08))
def sfx_pozione():
    d=0.6; y=np.zeros(int(SR*d))
    for i,f in [(0,300),(int(SR*0.2),260),(int(SR*0.4),340)]:
        k=SR//8; tt=tn(k); y[i:i+k]+=np.sin(2*np.pi*f*(1+0.8*np.exp(-tt*30))*tt)*np.exp(-tt*20)*0.6
    return norm(y+lp(noise(d),400)*0.1*env(d,0.1,0.2,0.3,0.2))
def sfx_magia():
    d=1.0; tt=t(d); sw=bp(noise(d),800,8000)*env(d,0.15,0.3,0.3,0.4)
    chime=sum(np.sin(2*np.pi*f*tt+p)*np.exp(-tt*3) for f,p in [(880,0),(1320,1),(1760,2),(2640,0.3)])*0.12
    return norm(reverb(sw*(1+0.5*np.sin(2*np.pi*(5+30*tt)*tt))+chime,1.5,0.5))
def sfx_esplosione():
    d=1.5; tt=t(d); return norm(reverb(lp(noise(d),150)*env(d,0.002,0.5,0.3,0.9)*1.5+hp(noise(d),1500)*env(d,0.001,0.08,0,0.1)+np.sin(2*np.pi*45*tt)*np.exp(-tt*4),1.0,0.4))
def sfx_cassa():
    d=0.9; creak=bp(noise(d),300,1200)*(0.5+0.5*np.sin(2*np.pi*55*t(d)))*env(d,0.05,0.3,0.4,0.3)
    tt=t(d); chime=sum(np.sin(2*np.pi*f*tt)*np.exp(-(tt-0.5).clip(0)*4)*(tt>0.5) for f in [1047,1319,1568])*0.15
    return norm(creak*0.6+chime)
def sfx_porta():
    d=1.2; tt=t(d); y=bp(noise(d),120,600)*(0.6+0.4*np.sin(2*np.pi*(30+10*tt)*tt))*env(d,0.1,0.4,0.5,0.4)
    return norm(reverb(y+lp(noise(d),200)*env(d,0.001,0.1,0,0.1)*(tt>0.9)*2,1.5,0.4))
def sfx_colpo_giocatore():
    d=0.4; tt=t(d); return norm(lp(noise(d),700)*env(d,0.002,0.1,0.2,0.2)+np.sin(2*np.pi*120*tt*np.exp(-tt*5))*env(d,0.001,0.15,0,0.1))
def sfx_fuoco_freddo():
    d=1.2; tt=t(d); return norm(reverb(hp(noise(d),4000)*env(d,0.05,0.4,0.3,0.5)*0.4+sum(np.sin(2*np.pi*f*tt)*np.exp(-tt*2) for f in [2093,2637,3136])*0.15,2.0,0.5))
def sfx_livello():
    d=1.8; tt=t(d); y=np.zeros(tt.size)
    for i,f in enumerate([523,659,784,1047]):
        s=int(SR*0.18*i); k=tt.size-s; y[s:]+=np.sin(2*np.pi*f*tn(k))*np.exp(-tn(k)*2.5)*0.3
    return norm(reverb(y,2.0,0.5))
def sfx_boss():  # corno di guerra: il boss ti ha visto
    d=2.2; tt=t(d); f=110*(1+0.02*np.sin(2*np.pi*5*tt)); ph=2*np.pi*np.cumsum(f)/SR
    y=(np.sin(ph)+0.5*np.sin(2*ph)+0.3*np.sin(3*ph)+0.2*np.sin(4*ph))*env(d,0.2,0.5,0.8,0.8); return norm(reverb(bp(y,80,3000)+lp(noise(d),100)*0.3,2.5,0.5))
def sfx_cavalcatura():
    d=0.9; y=np.zeros(int(SR*d))
    for i in range(4):
        s=int(SR*0.2*i); k=SR//10; y[s:s+k]+=(lp(noise(k/SR),500)*env(k/SR,0.002,0.04,0.1,0.05))[:k]*0.8
    return norm(y)
SFX = dict(Colpo_Carne=sfx_colpo_carne, Colpo_Metallo=sfx_colpo_metallo, Blocco=sfx_blocco, Freccia=sfx_freccia, Sparo=sfx_sparo,
           Ruggito=sfx_ruggito, Morte_Mostro=sfx_morte_mostro, Urlo_Goblin=sfx_urlo_goblin, Passo=sfx_passo, Pozione=sfx_pozione,
           Magia=sfx_magia, Esplosione=sfx_esplosione, Cassa=sfx_cassa, Porta=sfx_porta, Colpo_Giocatore=sfx_colpo_giocatore,
           Fuoco_Freddo=sfx_fuoco_freddo, Livello=sfx_livello, Boss=sfx_boss, Cavalcatura=sfx_cavalcatura)
for k,f in SFX.items(): save(k, f())
print("DONE", len(AMB), "ambienti", len(SFX), "effetti")
