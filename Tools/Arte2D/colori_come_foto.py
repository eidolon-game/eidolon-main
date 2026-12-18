# Porta i colori della texture di un modello verso quelli della foto di riferimento.
# Confronta la vista frontale resa (sfondo trasparente) con la foto (con la sua maschera) in spazio Lab, separando la pelle
# (tinte verdi) dal resto (straccio, cuoio, lama), e applica alla texture la stessa correzione (media e spread di L, a, b).
# Uso: python colori_come_foto.py <foto.png> <mask.png> <render_misura.png> <texture_in.png> <texture_out.png> [forza=1] [contrasto=0]
import sys, numpy as np
from PIL import Image

foto, mask, rend, tin, tout = sys.argv[1:6]
FORZA = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
CONTRASTO = float(sys.argv[7]) if len(sys.argv) > 7 else 0.0   # 0 = sposta solo le medie; 1 = adegua anche lo spread (rischioso: lo spread della foto e' anche luce)

def srgb2lab(c):
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

def lab2srgb(lab):
    fy = (lab[..., 0] + 16) / 116; fx = fy + lab[..., 1] / 500; fz = fy - lab[..., 2] / 200
    f = np.stack([fx, fy, fz], -1)
    xyz = np.where(f > 0.206893, f ** 3, (f - 16 / 116) / 7.787) * np.array([0.95047, 1.0, 1.08883])
    Mi = np.array([[3.2406, -1.5372, -0.4986], [-0.9689, 1.8758, 0.0415], [0.0557, -0.2040, 1.0570]])
    c = np.clip(xyz @ Mi.T, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)

def carica(p):
    return np.asarray(Image.open(p).convert("RGBA")).astype(np.float64) / 255.0

def pelle(lab):  # tinte verde-oliva: a* negativo, b* positivo
    return (lab[..., 1] < -2) & (lab[..., 2] > 6)

F = carica(foto)[..., :3]; Fm = np.asarray(Image.open(mask).convert("L")) > 127
R = carica(rend); Rm = R[..., 3] > 0.99
Lf, Lr = srgb2lab(F)[Fm], srgb2lab(R[..., :3])[Rm]
classi = {}
for nome, sf, sr in (("pelle", pelle(Lf), pelle(Lr)), ("resto", ~pelle(Lf), ~pelle(Lr))):
    a, b = Lf[sf], Lr[sr]
    classi[nome] = (b.mean(0), b.std(0), a.mean(0), a.std(0))
    print(nome, "foto", np.round(a.mean(0), 1), np.round(a.std(0), 1), "| modello", np.round(b.mean(0), 1), np.round(b.std(0), 1),
          "| quota foto %.2f modello %.2f" % (sf.mean(), sr.mean()))

T = carica(tin); Tl = srgb2lab(T[..., :3])
out = Tl.copy()
# peso morbido pelle/resto sulla texture (cosi' non ci sono bordi netti tra le due correzioni)
wp = np.clip((-Tl[..., 1] - 0.0) / 6, 0, 1) * np.clip((Tl[..., 2] - 3) / 8, 0, 1)
for nome, w in (("pelle", wp), ("resto", 1 - wp)):
    mr, sr, mf, sf = classi[nome]
    k = 1 + CONTRASTO * (np.clip(sf / np.maximum(sr, 1e-3), 0.5, 1.6) - 1)
    corr = (Tl - mr) * k + mf
    out += (corr - Tl) * (w * FORZA)[..., None]  # out = Tl + w*(c_pelle-Tl) + (1-w)*(c_resto-Tl)
res = T.copy(); res[..., :3] = lab2srgb(out)
Image.fromarray((np.clip(res, 0, 1) * 255 + 0.5).astype(np.uint8)).save(tout)
print("salvata", tout)
