# Prepara i colori per la proiezione sul modello 3D a partire dal riferimento frontale:
#  - <out>_fronte.png : il riferimento con luci/ombre larghe equalizzate (niente stacco tra davanti e lati)
#  - <out>_retro.png  : colori "per zona" senza i tratti del viso (pelle, rosa di orecchie/ginocchia, straccio, cuoio, metallo),
#                       da proiettare su lati e retro sotto il dettaglio procedurale
#  - <out>_pelle.txt  : colore medio della pelle in luce piena (lineare)
# Uso: python delight.py <ref.png> <mask.png> <out_prefisso>
import sys, numpy as np
from PIL import Image
from scipy import ndimage

ref, mask, out = sys.argv[1:4]
a = np.asarray(Image.open(ref).convert("RGB")).astype(np.float32) / 255.0
H, W, _ = a.shape
m = np.asarray(Image.open(mask).convert("L")) > 127
mi = ndimage.binary_erosion(m, iterations=3)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
mx, mn = a.max(2), a.min(2)
sat = (mx - mn) / np.maximum(mx, 1e-4)
lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)

# --- classi di colore
ys, xs = np.nonzero(m)
x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
hh = y1 - y0
riga = np.arange(H)[:, None]; col = np.arange(W)[None, :]
pelle = mi & (g >= r * 0.97) & (sat > 0.12)                       # verde oliva: in luce G ~ R > B
cuoio = mi & ~pelle & (r > g * 1.05) & (lum <= 0.17) & (sat > 0.25)
rosa = mi & ~pelle & (r > g * 1.05) & (riga < y0 + 0.22 * hh) & (lum > 0.15)   # orecchie (e naso)
lama = mi & ~pelle & (sat < 0.17) & (col < x0 + 0.28 * (x1 - x0)) & (riga > y0 + 0.62 * hh)
straccio = mi & ~pelle & ~cuoio & ~rosa & ~lama & (lum > 0.1)
grigio = straccio | lama

def media(sel, q=(55, 90)):
    l = lum[sel]
    lo, hi = np.percentile(l, q[0]), np.percentile(l, q[1])
    s = sel & (lum >= lo) & (lum <= hi)
    return np.median(a[s], axis=0), float(np.median(lum[s]))

c_pelle, L_t = media(pelle, (50, 88))
c_rosa, _ = media(rosa)
c_cuoio, _ = media(cuoio, (40, 90))
c_str, _ = media(straccio, (40, 85))
c_lama, _ = media(lama, (50, 95))

# --- fronte: equalizza la luminosita' a bassa frequenza
sig = 18
num = ndimage.gaussian_filter(lum * m, sig)
den = ndimage.gaussian_filter(m.astype(np.float32), sig)
lb = num / np.maximum(den, 1e-3)
k = np.clip(L_t / np.maximum(lb, 1e-3), 0.75, 1.5)
f = np.clip(a * k[..., None], 0, 1)
f[~m] = a[~m]


# --- retro: lo stesso colore del fronte (straccio, cintura, pelle, rughe, unghie, lama), proiettato anche da dietro;
#     solo il viso (occhi, naso, bocca) e' sostituito con la pelle della fronte, che finisce sulla nuca
retro = f.copy()
cx = (x0 + x1) / 2; lw = 0.16 * (x1 - x0)
ra, rb = int(y0 + 0.115 * hh), int(y0 + 0.285 * hh)     # dagli occhi al mento
ca, cb = int(cx - lw), int(cx + lw)
fa, fb = int(y0 + 0.035 * hh), int(y0 + 0.11 * hh)       # fronte
patch = f[fa:fb, ca:cb]
rep = np.concatenate([patch, patch[::-1]] * (1 + (rb - ra) // (2 * (fb - fa))), axis=0)[: rb - ra]
mm = np.zeros((H, W), np.float32); mm[ra:rb, ca:cb] = 1
mm = (ndimage.gaussian_filter(mm, 10) * m)[..., None]
full = retro.copy(); full[ra:rb, ca:cb] = rep
retro = retro * (1 - mm) + full * mm
# fuori dalla sagoma: il colore del pixel interno piu' vicino (cosi' i bordi del modello non prendono il grigio dello sfondo)
bordo = m & ~ndimage.binary_erosion(m, iterations=6)
lf = f @ np.array([0.2126, 0.7152, 0.0722], np.float32)
sat0 = (a.max(2) - a.min(2)) / np.maximum(a.max(2), 1e-4)
alone = ((bordo & (sat < 0.12) & (lf > 0.4)) | ((sat0 < 0.07) & (lum > 0.4))) & ~((col < x0 + 0.28 * (x1 - x0)) & (riga > y0 + 0.62 * hh))
ms = mi & ~alone   # niente aloni chiari del bordo (ma la lama resta)
_, (iy, ix) = ndimage.distance_transform_edt(~ms, return_indices=True)
lati = np.stack([ndimage.gaussian_filter(retro[..., i], 7) for i in range(3)], -1)
for nome_img, im_ in (("_fronte.png", f), ("_retro.png", retro), ("_lati.png", lati)):
    im2 = im_[iy, ix]
    im2[ms] = im_[ms]
    Image.fromarray((np.clip(im2, 0, 1) * 255).astype(np.uint8)).save(out + nome_img)

lin = np.where(c_pelle <= 0.04045, c_pelle / 12.92, ((c_pelle + 0.055) / 1.055) ** 2.4)
with open(out + "_pelle.txt", "w") as fo:
    fo.write("%.5f %.5f %.5f\n" % tuple(lin))
for n, c in [("pelle", c_pelle), ("rosa", c_rosa), ("cuoio", c_cuoio), ("straccio", c_str), ("lama", c_lama)]:
    print(n, np.round(c * 255).astype(int))
