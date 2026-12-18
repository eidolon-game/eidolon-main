# Ritocco (inpainting) di una zona di un'immagine con ComfyUI: ritaglia la zona, la ingrandisce,
# la rigenera con una maschera morbida e la incolla di nuovo.
# Uso: python ritocco.py <in.png> <out.png> x0 y0 x1 y1 "<prompt>" [seed] [denoise=0.8] ["<negativo>"]
import sys, json, time, io, random, urllib.request, urllib.parse, uuid
from PIL import Image, ImageFilter, ImageDraw
sys.path.insert(0, __import__("os").path.dirname(__file__))
from genera import SERVER, CKPT, NEG, STILE_STUDIO

def post(path, data):
    r = urllib.request.Request(SERVER + path, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(r, timeout=60).read())

def upload(img, name):
    b = io.BytesIO(); img.save(b, "PNG"); body = b.getvalue()
    bnd = uuid.uuid4().hex
    data = (f"--{bnd}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{name}\"\r\nContent-Type: image/png\r\n\r\n").encode() + body + \
           f"\r\n--{bnd}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{bnd}--\r\n".encode()
    r = urllib.request.Request(SERVER + "/upload/image", data=data, headers={"Content-Type": f"multipart/form-data; boundary={bnd}"})
    return json.loads(urllib.request.urlopen(r, timeout=60).read())["name"]

def main():
    src, dst = sys.argv[1], sys.argv[2]
    x0, y0, x1, y1 = map(int, sys.argv[3:7])
    prompt = sys.argv[7]
    seed = int(sys.argv[8]) if len(sys.argv) > 8 else random.randint(1, 2**31 - 1)
    den = float(sys.argv[9]) if len(sys.argv) > 9 else 0.8
    neg = NEG + (", " + sys.argv[10] if len(sys.argv) > 10 else "")
    im = Image.open(src).convert("RGB")
    crop = im.crop((x0, y0, x1, y1))
    cw, ch = crop.size
    sc = 1024 / max(cw, ch)
    W, H = (int(cw * sc) // 64) * 64, (int(ch * sc) // 64) * 64
    big = crop.resize((W, H), Image.LANCZOS)
    # maschera: tutto il ritaglio tranne un bordo di 6% (sfumato), alpha=0 dove rigenerare
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rectangle([int(W * .06), int(H * .06), int(W * .94), int(H * .94)], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(W * .03))
    rgba = big.copy(); rgba.putalpha(Image.eval(m, lambda v: 255 - v))
    nome = upload(rgba, "ritocco_in.png")
    wf = {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["1", 1]}},
        "4": {"class_type": "LoadImage", "inputs": {"image": nome}},
        "5": {"class_type": "VAEEncode", "inputs": {"pixels": ["4", 0], "vae": ["1", 2]}},
        "6": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["5", 0], "mask": ["4", 1]}},
        "7": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 8, "cfg": 2.0, "sampler_name": "dpmpp_sde", "scheduler": "karras",
              "denoise": den, "model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["6", 0]}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["1", 2]}},
        "9": {"class_type": "SaveImage", "inputs": {"filename_prefix": "ritocco", "images": ["8", 0]}},
    }
    pid = post("/prompt", {"prompt": wf})["prompt_id"]
    while True:
        time.sleep(2)
        h = json.loads(urllib.request.urlopen(SERVER + "/history/" + pid, timeout=60).read())
        if pid in h and h[pid].get("outputs"): break
        if pid in h and h[pid].get("status", {}).get("status_str") == "error":
            raise SystemExit("errore: " + json.dumps(h[pid]["status"])[:1500])
    o = h[pid]["outputs"]["9"]["images"][0]
    out = Image.open(io.BytesIO(urllib.request.urlopen(SERVER + "/view?" + urllib.parse.urlencode(o), timeout=60).read())).convert("RGB")
    small = out.resize((cw, ch), Image.LANCZOS)
    mm = m.resize((cw, ch), Image.LANCZOS)
    im.paste(small, (x0, y0), mm)
    im.save(dst)
    with open(dst[:-4] + ".txt", "a", encoding="utf-8") as f:
        f.write(f"\nRitocco zona {x0},{y0},{x1},{y1}: prompt={prompt} | seed={seed} denoise={den} | modello {CKPT}\n")
    print("ok", dst, "seed", seed)

if __name__ == "__main__":
    main()
