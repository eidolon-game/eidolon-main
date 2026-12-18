# Scarica da Poly Haven (CC0, nessun account) modelli glTF e texture PBR per La Gola, in D:\Fab_Download\PolyHaven\<tipo>\<id>\
# Uso: python polyhaven_scarica.py <models|textures|hdris> <risoluzione 1k|2k|4k> id1 id2 ...
import json, os, sys, urllib.request

tipo, res, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
BASE = os.path.join(r"D:\Fab_Download\PolyHaven", tipo)
UA = {"User-Agent": "LaGola-asset-fetch/1.0"}

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()

def salva(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0: return
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    data = get(url); open(dest, "wb").write(data)

ok = 0
for i in ids:
    try:
        f = json.loads(get(f"https://api.polyhaven.com/files/{i}"))
        out = os.path.join(BASE, i)
        if tipo == "hdris":
            e = f["hdri"][res]["hdr"]; salva(e["url"], os.path.join(out, os.path.basename(e["url"])))
        elif tipo == "models":
            g = f["gltf"][res]["gltf"]
            salva(g["url"], os.path.join(out, os.path.basename(g["url"])))
            for rel, inc in g.get("include", {}).items(): salva(inc["url"], os.path.join(out, rel))
        else:   # textures: diffuse, normale GL, ARM (AO/roughness/metal) e altezza, in png
            for m in ("Diffuse", "nor_gl", "arm", "Displacement", "Rough", "AO"):
                if m in f and res in f[m]:
                    e = f[m][res].get("png") or f[m][res].get("jpg")
                    if e: salva(e["url"], os.path.join(out, os.path.basename(e["url"])))
        ok += 1
    except Exception as ex:
        print("ERRORE", i, ex)
print("scaricati", ok, "di", len(ids))
