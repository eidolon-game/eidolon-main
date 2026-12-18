# Immagine -> mesh 3D con TripoSR (Stability AI + VAST, licenza MIT), su GTX 1660 Ti.
# Uso: python img2mesh_triposr.py <immagine.png> <uscita.obj> [risoluzione_mc=256]
# Toglie da solo lo sfondo grigio uniforme (niente rembg), salva anche <uscita>_input.png e <uscita>_mask.png.
import os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "stub"))                       # torchmcubes/rembg sostitutivi
sys.path.insert(1, r"D:\ComfyUI_Gola\triposr_src\TripoSR-main")      # codice TripoSR
PESI = r"D:\ComfyUI_Gola\triposr_pesi"

import numpy as np, torch
from PIL import Image
from scipy import ndimage


def togli_sfondo(img):
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    # Sfondo = zona grigia (poco satura) e liscia (poco gradiente) collegata ai bordi dell'immagine.
    sat = a.max(2) - a.min(2)
    g = a.mean(2)
    grad = ndimage.gaussian_filter(np.hypot(ndimage.sobel(g, 0), ndimage.sobel(g, 1)), 2.0)
    cand = (sat < 16) & (grad < 14)
    labc, nc = ndimage.label(cand)
    dim = ndimage.sum(cand, labc, range(1, nc + 1))
    bordo = set(np.unique(np.concatenate([labc[0], labc[-1], labc[:, 0], labc[:, -1]])))
    grandi = [i + 1 for i, s in enumerate(dim) if s > 2500 or (i + 1) in bordo]   # anche i buchi tra gambe e braccia
    bgm = np.isin(labc, grandi)
    fg = ndimage.binary_opening(~bgm, iterations=2)
    lab, n = ndimage.label(fg)
    if n == 0:
        raise SystemExit("nessun soggetto trovato")
    sizes = ndimage.sum(fg, lab, range(1, n + 1))
    keep = np.zeros_like(fg)
    for i, s in enumerate(sizes, 1):
        if s > 0.02 * sizes.max():
            keep |= lab == i
    keep = ndimage.binary_closing(keep, iterations=2)
    buchi, nb = ndimage.label(~keep)
    db = ndimage.sum(~keep, buchi, range(1, nb + 1))
    keep |= np.isin(buchi, [i + 1 for i, s in enumerate(db) if s < 2500])
    # taglia l'ombra a terra: nel 15% piu' basso della figura via i pixel grigi (poco saturi)
    ys = np.where(keep.any(1))[0]
    y0 = int(ys.max() - 0.15 * (ys.max() - ys.min()))
    keep[y0:] &= sat[y0:] >= 22
    keep = ndimage.binary_opening(keep, iterations=1)
    lab2, n2 = ndimage.label(keep)
    if n2 > 1:
        s2 = ndimage.sum(keep, lab2, range(1, n2 + 1))
        keep = np.isin(lab2, [i + 1 for i, s in enumerate(s2) if s > 0.01 * s2.max()])
    alpha = (ndimage.gaussian_filter(keep.astype(np.float32), 1.0) * 255).astype(np.uint8)
    rgba = np.dstack([a.astype(np.uint8), alpha])
    return Image.fromarray(rgba, "RGBA"), keep


def main():
    src, out = sys.argv[1], sys.argv[2]
    res = int(sys.argv[3]) if len(sys.argv) > 3 else 256
    from tsr.system import TSR
    from tsr.utils import resize_foreground

    img = Image.open(src)
    rgba, mask = togli_sfondo(img)
    Image.fromarray((mask * 255).astype(np.uint8)).save(out[:-4] + "_mask.png")
    rgba = resize_foreground(rgba, 0.85)
    f = np.asarray(rgba).astype(np.float32) / 255.0
    f = f[:, :, :3] * f[:, :, 3:4] + (1 - f[:, :, 3:4]) * 0.5
    inp = Image.fromarray((f * 255).astype(np.uint8))
    inp.save(out[:-4] + "_input.png")

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    model = TSR.from_pretrained(PESI, config_name="config.yaml", weight_name="model.ckpt")
    model.renderer.set_chunk_size(4096)
    model.to(dev)
    with torch.no_grad():
        codes = model([inp], device=dev)
        mesh = model.extract_mesh(codes, True, resolution=res)[0]
    mesh.export(out)
    mesh.export(out[:-4] + ".glb")
    print("ok", out, len(mesh.vertices), "vertici", len(mesh.faces), "facce")


if __name__ == "__main__":
    main()
