# La Gola - generatore di concept 2D via API locale di ComfyUI.
# Uso: python genera.py lavori.json [--solo nome1,nome2] [--seed N] [--forza]
# Salva in D:\LaGola\Content_Raw\Arte2D\<categoria>\<nome>.png con <nome>.txt accanto.
import json, sys, time, random, urllib.request, urllib.parse, os, argparse

SERVER = "http://127.0.0.1:8188"
OUT = r"D:\LaGola\Content_Raw\Arte2D"
CKPT = "DreamShaperXL_Lightning-SFW_unet-fp8.safetensors"
MODELLO_INFO = ("DreamShaper XL Lightning SFW (Lykon, Hugging Face Lykon/dreamshaper-xl-lightning), "
                "licenza CreativeML OpenRAIL++-M; UNet convertita in fp8 (Tools/Arte2D/converti_fp8.py), calcolo in fp32")

STILE = ("dark fantasy concept art, hyperrealistic, grim and somber, gritty tactile materials, "
         "dramatic chiaroscuro lighting, desaturated muted palette, cinematic, extremely detailed, "
         "sharp focus, masterpiece")
# Tavole frontali per la modellazione: fondo grigio chiaro uniforme, figura intera.
STILE_STUDIO = ("dark fantasy character concept art, hyperrealistic, gritty tactile materials, "
                "full body visible from head to feet, entire figure in frame with margin, "
                "plain flat light grey seamless studio backdrop, soft even studio lighting, "
                "muted palette, extremely detailed, sharp focus, masterpiece")
NEG_STUDIO = "cropped, cut off, feet out of frame, close-up, dark background, scenery, environment, fog"
NEG = ("text, letters, words, caption, watermark, logo, signature, username, frame, border, ui, "
       "deformed hands, extra fingers, missing fingers, extra limbs, mutated, disfigured, bad anatomy, "
       "blurry, lowres, jpeg artifacts, cartoon, anime, chibi, cute, bright colors, oversaturated, "
       "nsfw, nude, naked, nipples, cleavage, multiple views, collage, split image")


def post(path, data):
    req = urllib.request.Request(SERVER + path, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


def get(path):
    return urllib.request.urlopen(SERVER + path, timeout=120).read()


def workflow(prompt, neg, w, h, seed, steps, cfg):
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["1", 1]}},
        "4": {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "5": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": steps, "cfg": cfg,
              "sampler_name": "dpmpp_sde", "scheduler": "karras", "denoise": 1.0,
              "model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0]}},
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {"filename_prefix": "gola", "images": ["6", 0]}},
    }


def genera(job, seed, forza):
    cat, nome = job["categoria"], job["nome"]
    cartella = os.path.join(OUT, cat)
    os.makedirs(cartella, exist_ok=True)
    png = os.path.join(cartella, nome + ".png")
    if os.path.exists(png) and not forza:
        print("salto", png); return
    studio = "neutral grey studio background" in job["prompt"]
    prompt = job["prompt"] + ", " + job.get("stile", STILE_STUDIO if studio else STILE)
    neg = NEG + (", " + NEG_STUDIO if studio else "") + (", " + job["neg"] if job.get("neg") else "")
    w, h = job.get("w", 1024), job.get("h", 1024)
    steps, cfg = job.get("steps", 6), job.get("cfg", 2.0)
    t0 = time.time()
    pid = post("/prompt", {"prompt": workflow(prompt, neg, w, h, seed, steps, cfg)})["prompt_id"]
    while True:
        time.sleep(2)
        hist = json.loads(get("/history/" + pid))
        if pid in hist:
            st = hist[pid].get("status", {})
            if st.get("status_str") == "error":
                print("ERRORE", nome, json.dumps(st)[:2000]); return
            outs = hist[pid]["outputs"]
            if outs: break
    img = outs["7"]["images"][0]
    q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img["subfolder"], "type": img["type"]})
    with open(png, "wb") as f:
        f.write(get("/view?" + q))
    from PIL import Image
    if max(Image.open(png).convert("L").getextrema()) < 10:
        os.remove(png); print("NERA (NaN in fp16?)", nome, flush=True); return
    with open(os.path.join(cartella, nome + ".txt"), "w", encoding="utf-8") as f:
        f.write(f"Soggetto: {job.get('titolo', nome)}\n")
        f.write(f"Prompt: {prompt}\n\nNegativo: {neg}\n\n")
        f.write(f"Seed: {seed}\nRisoluzione: {w}x{h}\nPassi: {steps}  CFG: {cfg}  Campionatore: dpmpp_sde karras\n")
        f.write(f"Modello: {MODELLO_INFO}\nGenerato: {time.strftime('%Y-%m-%d %H:%M')} con ComfyUI (API locale) su GTX 1660 Ti\n")
    print(f"ok {png} seed={seed} {time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("lavori")
    ap.add_argument("--solo", default="")
    ap.add_argument("--seed", type=int, default=-1)
    ap.add_argument("--forza", action="store_true")
    a = ap.parse_args()
    jobs = json.load(open(a.lavori, encoding="utf-8"))
    solo = [s for s in a.solo.split(",") if s]
    for j in jobs:
        if solo and j["nome"] not in solo: continue
        s = a.seed if a.seed >= 0 else j.get("seed", random.randint(1, 2**31 - 1))
        try:
            genera(j, s, a.forza or bool(solo))
        except Exception as e:
            print("ERRORE", j["nome"], e, flush=True)
            if "10061" in str(e) or "refused" in str(e).lower() or "timed out" in str(e): sys.exit(2)
