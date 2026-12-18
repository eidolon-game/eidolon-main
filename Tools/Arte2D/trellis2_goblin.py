# Manda un'immagine (RGBA, sfondo trasparente) a TRELLIS 2 GGUF dentro il ComfyUI di D:\Trellis2_Gola (avviato con --port 8189)
# e aspetta il .glb. I GGUF richiedono anche il nodo ComfyUI-GGUF; SDNQ (int8) no.
# Impostazioni per la GTX 1660 Ti da 6 GB: pipeline 512, Q4_K_M, attenzione sdpa, low_vram.
# Uso: python trellis2_goblin.py <nome_in_input.png> <prefisso_uscita> [quant=Q4_K_M | sdnq_int8_svd32 | sdnq_int8_svd64] [pipeline=512] [texture=2048]
import json, sys, time, urllib.request, uuid

img, pref = sys.argv[1], sys.argv[2]
quant = sys.argv[3] if len(sys.argv) > 3 else "Q4_K_M"
pipe = sys.argv[4] if len(sys.argv) > 4 else "512"
tex = int(sys.argv[5]) if len(sys.argv) > 5 else 2048
URL = "http://127.0.0.1:8189"

p = {
    "1": {"class_type": "Trellis2LoadImageWithTransparency_GGUF", "inputs": {"image": img}},
    "2": {"class_type": "Trellis2PreProcessImage_GGUF", "inputs": {"image": ["1", 2], "padding": 0, "remove_background": False}},
    "3": ({"class_type": "Trellis2LoadModel_SDNQ", "inputs": {"modelname": "TRELLIS.2-4B", "model_format": quant,
          "backend": "sdpa", "device": "cuda", "low_vram": True, "keep_models_loaded": False,
          "use_quantized_matmul": False, "torch_compile": False}} if quant.startswith("sdnq") else
          {"class_type": "Trellis2LoadModel_GGUF", "inputs": {"modelname": "TRELLIS.2-4B", "model_format": "GGUF " + quant,
          "backend": "sdpa", "device": "cuda", "low_vram": True, "keep_models_loaded": False}}),
    "4": {"class_type": "Trellis2MeshWithVoxelGenerator_GGUF", "inputs": {"pipeline": ["3", 0], "image": ["2", 0], "seed": 12345,
          "pipeline_type": pipe, "sparse_structure_steps": 12, "shape_steps": 12, "texture_steps": 12, "max_num_tokens": 49152,
          "sparse_structure_resolution": 32, "max_views": 4, "generate_texture_slat": True, "use_tiled_decoder": True, "sampler": "euler"}},
    "5": {"class_type": "Trellis2PostProcessAndUnWrapAndRasterizer_GGUF", "inputs": {"mesh": ["4", 0], "bvh": ["4", 1],
          "mesh_cluster_threshold_cone_half_angle_rad": 60.0, "mesh_cluster_refine_iterations": 0, "mesh_cluster_global_iterations": 1,
          "mesh_cluster_smooth_strength": 1, "texture_size": tex, "remesh": True, "remesh_band": 1.0, "remesh_project": 0.0,
          "target_face_num": 60000, "simplify_method": "Cumesh", "fill_holes": True, "texture_alpha_mode": "OPAQUE",
          "dual_contouring_resolution": "Auto", "double_side_material": False, "remove_floaters": True, "bake_on_vertices": False, "use_custom_normals": False,
          "uv_unwrap_method": "Xatlas", "remove_inner_faces": True}},
    "6": {"class_type": "Trellis2ExportMesh_GGUF", "inputs": {"trimesh": ["5", 0], "filename_prefix": pref, "file_format": "glb"}},
}

def chiedi(path, data=None):
    req = urllib.request.Request(URL + path, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())

cid = str(uuid.uuid4())
try:
    pid = chiedi("/prompt", {"prompt": p, "client_id": cid})["prompt_id"]
except urllib.error.HTTPError as e:
    print("RIFIUTATO", e.read().decode()[:3000]); sys.exit(1)
print("inviato", pid, flush=True)
t0 = time.time()
while True:
    time.sleep(10)
    h = chiedi("/history/" + pid)
    if pid in h:
        st = h[pid].get("status", {})
        print("stato", st.get("status_str"), "dopo %.0f s" % (time.time() - t0))
        for m in st.get("messages", []):
            if m[0] == "execution_error":
                print("ERRORE", m[1].get("node_type"), m[1].get("exception_message"))
                print("".join(m[1].get("traceback", []))[-3000:])
        print(json.dumps(h[pid].get("outputs", {}), ensure_ascii=False)[:1500])
        break
