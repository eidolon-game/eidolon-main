# Riduce il checkpoint SDXL: pesi 2D+ della UNet in float8_e4m3fn (il resto resta com'e'),
# cosi' il file passa da ~6.9 GB a ~4.4 GB e si carica dall'HDD con meno RAM.
# Scrive in streaming (un tensore alla volta) per non riempire i 16 GB di RAM.
import sys, json, struct, torch
from safetensors import safe_open
src, dst = sys.argv[1], sys.argv[2]
DT = {torch.float16: "F16", torch.float32: "F32", torch.bfloat16: "BF16", torch.float8_e4m3fn: "F8_E4M3", torch.int64: "I64", torch.int32: "I32"}
SZ = {"F16": 2, "F32": 4, "BF16": 2, "F8_E4M3": 1, "I64": 8, "I32": 4}
with safe_open(src, framework="pt") as f:
    keys = list(f.keys()); meta = f.metadata() or {}
    plan, off = {}, 0
    for k in keys:
        sl = f.get_slice(k); shape = sl.get_shape(); dt = sl.get_dtype()
        conv = k.startswith("model.diffusion_model.") and len(shape) >= 2 and dt in ("F16", "F32", "BF16")
        ndt = "F8_E4M3" if conv else dt
        n = SZ[ndt]
        for s in shape: n *= s
        plan[k] = {"dtype": ndt, "shape": shape, "data_offsets": [off, off + n]}; off += n
    hdr = dict(plan); hdr["__metadata__"] = meta
    hb = json.dumps(hdr, separators=(",", ":")).encode()
    hb += b" " * ((8 - len(hb) % 8) % 8)
    with open(dst, "wb") as o:
        o.write(struct.pack("<Q", len(hb))); o.write(hb)
        for k in keys:
            t = f.get_tensor(k)
            if plan[k]["dtype"] == "F8_E4M3": t = t.to(torch.float8_e4m3fn)
            b = t.contiguous().reshape(-1).view(torch.uint8).numpy().tobytes() if t.numel() else b""
            assert len(b) == plan[k]["data_offsets"][1] - plan[k]["data_offsets"][0], k
            o.write(b); del t, b
print("ok", len(keys), off)
