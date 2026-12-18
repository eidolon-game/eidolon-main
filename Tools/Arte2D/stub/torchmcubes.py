# Sostituto di torchmcubes (che va compilato) con il marching cubes di scikit-image.
import numpy as np, torch
from skimage.measure import marching_cubes as _mc

def marching_cubes(vol, thresh):
    v = vol.detach().float().cpu().numpy()
    verts, faces, _, _ = _mc(v, level=thresh)
    # torchmcubes restituisce le coordinate in ordine (x,y,z) = indici invertiti
    verts = verts[:, [2, 1, 0]].copy()
    return torch.from_numpy(verts.astype(np.float32)), torch.from_numpy(faces[:, [0, 2, 1]].astype(np.int64))
