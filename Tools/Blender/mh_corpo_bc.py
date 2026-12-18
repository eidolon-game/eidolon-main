# (20 nov) Texture del corpo MetaHuman: pelle + biancheria di lino dalla maschera della biancheria del plugin (Saved/MHtex/biancheria.png, esportata da gola_mh_tex_esporta.py). Poi gola_mh_tex_importa.py.
import bpy, numpy as np
im = bpy.data.images.load("D:/LaGola/Saved/MHtex/biancheria.png")
w, h = im.size; px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
lum = px[..., :3].mean(axis=2)
m = np.clip((lum - 0.445) / 0.04, 0, 1)            # 1 = biancheria (zone chiare), 0 = pelle
m = m * m * (3 - 2 * m)
rng = np.random.default_rng(7); n = rng.normal(0, 1, (h // 16 + 1, w // 16 + 1)).astype(np.float32)
n = np.kron(n, np.ones((16, 16), dtype=np.float32))[:h, :w]
k = np.ones(41, dtype=np.float32) / 41
for ax in (0, 1): n = np.apply_along_axis(lambda r: np.convolve(r, k, mode="same"), ax, n)
pelle = np.array([0.66, 0.47, 0.37], dtype=np.float32); lino = np.array([0.36, 0.32, 0.26], dtype=np.float32)   # (20 nov) pelle piu scura: nelle luci dello studio usciva bianca
dett = (lum - lum.mean())[..., None] * 0.8          # pieghe e cuciture della biancheria
col = pelle[None, None, :] * (1 - m[..., None]) + (lino[None, None, :] + dett) * m[..., None]
col *= (1 + 0.035 * n)[..., None]
out = np.concatenate([np.clip(col, 0, 1), np.ones((h, w, 1), np.float32)], axis=2)
o = bpy.data.images.new("corpo", w, h, alpha=False); o.pixels = out.ravel().tolist()
o.filepath_raw = "D:/LaGola/Content_Raw/MetaHuman/T_MH_Corpo_BC.png"; o.file_format = "PNG"; o.save()
print("SALVATO", w, h, float(m.mean()))
