# TripoSG (VAST, MIT): immagine RGBA -> mesh (solo forma, niente colori). Installato in D:\TripoSG_Gola.
# Niente RMBG (licenza non commerciale): l'immagine deve avere gia' lo sfondo trasparente.
# Niente diso (va compilato): si usa l'estrazione gerarchica con marching cubes di scikit-image.
# Uso: D:\TripoSG_Gola\venv\Scripts\python.exe triposg_goblin.py <in_rgba.png> <out.glb> [passi=50] [seme=42]
import os, sys, types, time
REPO = r"D:\TripoSG_Gola\repo"
sys.path[:0] = [REPO, os.path.join(REPO, "scripts")]
sys.modules["diso"] = types.SimpleNamespace(DiffDMC=None)   # serve solo al decoder "flash"
import numpy as np, torch, trimesh
from huggingface_hub import snapshot_download
import triposg.schedulers.scheduling_rectified_flow, triposg.models.autoencoders, triposg.models.transformers  # registrati prima di from_pretrained (diffusers recente)
from triposg.pipelines.pipeline_triposg import TripoSGPipeline
from image_process import prepare_image

src, out = sys.argv[1], sys.argv[2]
passi = int(sys.argv[3]) if len(sys.argv) > 3 else 50
seme = int(sys.argv[4]) if len(sys.argv) > 4 else 42
pesi = r"D:\TripoSG_Gola\pesi\TripoSG"
snapshot_download(repo_id="VAST-AI/TripoSG", local_dir=pesi)
t0 = time.time()
pipe = TripoSGPipeline.from_pretrained(pesi).to("cuda", torch.float16)
img = prepare_image(src, bg_color=np.array([1.0, 1.0, 1.0]), rmbg_net=None)
img.save(os.path.splitext(out)[0] + "_ingresso.png")
with torch.no_grad():
    o = pipe(image=img, generator=torch.Generator(device="cuda").manual_seed(seme), num_inference_steps=passi,
             guidance_scale=7.0, use_flash_decoder=False).samples[0]
m = trimesh.Trimesh(o[0].astype(np.float32), np.ascontiguousarray(o[1]))
m.export(out)
print("FATTO", out, len(m.vertices), "vertici", len(m.faces), "facce", "%.0f s" % (time.time() - t0),
      "picco VRAM %.2f GB" % (torch.cuda.max_memory_allocated() / 1e9))
