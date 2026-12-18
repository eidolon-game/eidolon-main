"""Porta nella Gola il lavoro di Simone (repo eidolon-game) da un commit preciso.
Uso: python Eidolon/Strumenti/importa_eidolon.py <cartella clone eidolon-game> [commit]
Copia: regole C++ senza Unreal, prove, piani d'autore, dati della campagna. Poi scrive Eidolon/piani_autore.txt.
Non modificare a mano le cartelle Source, tests e Dati: si rigenerano da qui."""
import json, pathlib, shutil, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
BASE = pathlib.Path(__file__).resolve().parents[1]
REPO = sys.argv[1]
SHA = subprocess.check_output(["git", "-C", REPO, "rev-parse", sys.argv[2] if len(sys.argv) > 2 else "origin/studio/cloud-foundation"], text=True).strip()

def git(*a): return subprocess.check_output(["git", "-C", REPO, *a])
elenco = git("ls-tree", "-r", "--name-only", SHA).decode("utf8").splitlines()

def pulisci(p):
    if p.exists(): shutil.rmtree(p)
    p.mkdir(parents=True)

def rett(r): return {(x, y) for x in range(r["minimum"][0], r["maximum"][0] + 1) for y in range(r["minimum"][1], r["maximum"][1] + 1)}

def piano(n, d):
    """-> numero, nome, celle, entrata, uscita, segni extra"""
    nome = (d.get("display_name") or d.get("title") or {"it": "Prima Discesa"})["it"]; extra = {}   # il piano 1 non ha un nome nei dati
    if "cells" in d:
        celle = {tuple(c) for c in d["cells"]}; e, u = tuple(d["entry"]), tuple(d["exit"])
        if d.get("checkpoint"): extra[tuple(d["checkpoint"])] = "L"
        if isinstance(d.get("secret"), list): extra[tuple(d["secret"])] = "T"
    elif "arena" in d:   # piano 20: stanze in centimetri attorno all'asse y = 0
        celle = set()
        for k in ("approach", "arena", "outlet"):
            x0, x1 = d[k]["x_cm"]; m = round(d[k]["half_width_cm"] / 200)
            celle |= {(x, y) for x in range(x0 // 200, -(-x1 // 200)) for y in range(-m, m)}
        a = d["anchors_cm"]; cel = lambda p: (p[0] // 200, p[1] // 200); e, u = cel(a["player_start"]), cel(a["exit"]); extra[cel(a["checkpoint_start"])] = "L"
    else:                # piano 21: rettangoli di celle
        celle = set().union(*(rett(d[k]) for k in ("arrival", "approach", "gallery", "outlet")), *(rett(r) for r in d["recesses"]))
        a = d["anchors_cm"]; cel = lambda p: (p[0] // 200, p[1] // 200); e, u = cel(a["player_start"]), cel(a["exit"])
    if n == 17:   # i ponti sono descritti a parte; qui sono passerelle sempre aperte (il ponte girevole di Simone e un meccanismo ancora da portare)
        for x0, y0, x1, y1 in ((13, 10, 19, 11), (24, 11, 28, 12), (21, 14, 22, 18)):
            for x in range(x0, x1 + 1):
                for y in range(y0, y1 + 1): celle.add((x, y)); extra[(x, y)] = "="
    assert e in celle and u in celle, n
    visti, coda = {e}, [e]
    for x, y in coda:
        for c in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if c in celle and c not in visti: visti.add(c); coda.append(c)
    assert u in visti, f"piano {n}: uscita non raggiungibile"
    if visti != celle: print(f"piano {n}: {len(celle - visti)} celle isolate ignorate: {sorted(celle - visti)}")
    return n, nome, visti, e, u, {k: v for k, v in extra.items() if k in visti and k not in (e, u)}

regole, prove, dati = BASE / "Source" / "Eidolon", BASE / "tests", BASE / "Dati"   # stessi percorsi del repo di Simone: le prove includono ../Source/Eidolon/...
for p in (regole, prove, dati): pulisci(p)
nr = 0
for f in elenco:
    nome = f.split("/")[-1]
    if f.startswith("Source/Eidolon/") and f.endswith(".h"):
        t = git("show", f"{SHA}:{f}")
        if any(k in t for k in (b"CoreMinimal", b"UCLASS", b"GENERATED_BODY", b"USTRUCT", b"Engine/", b"EngineUtils", b"GameFramework/")): continue
        if not (nome.endswith("Rules.h") or "Progression" in nome or b"namespace" in t): continue
        (regole / f[len("Source/Eidolon/"):]).parent.mkdir(parents=True, exist_ok=True); (regole / f[len("Source/Eidolon/"):]).write_bytes(t); nr += 1
    elif f.startswith("tests/") and f.endswith(".cpp"): (prove / nome).write_bytes(git("show", f"{SHA}:{f}"))
    elif f.startswith("Content/Eidolon/Data/") and f.endswith(".json"):
        q = dati / f[len("Content/Eidolon/Data/"):]; q.parent.mkdir(parents=True, exist_ok=True); q.write_bytes(git("show", f"{SHA}:{f}"))
out = ["# PIANI D'AUTORE DI SIMONE (Eidolon), generato da Eidolon/Strumenti/importa_eidolon.py: non modificare a mano.",
       f"# Origine: eidolon-game {SHA}", "# Una cella = 2 m nel disegno originale. # roccia  . pavimento  E arrivo  U uscita  L luce  T forziere  = ponte", ""]
for q in sorted((dati / "Dungeons").glob("abyss_*_authored.json")):
    n, nome, celle, e, u, extra = piano(int(q.name.split("_")[1]), json.loads(q.read_text("utf8")))
    x0, y0 = min(c[0] for c in celle), min(c[1] for c in celle); x1, y1 = max(c[0] for c in celle), max(c[1] for c in celle)
    out.append(f"@piano {n} | {nome}")
    out += ["".join("E" if (x, y) == e else "U" if (x, y) == u else extra.get((x, y), ".") if (x, y) in celle else "#" for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)] + [""]
(BASE / "piani_autore.txt").write_text("\n".join(out), "utf8", newline="\n")
(BASE / "ORIGINE.txt").write_text(f"eidolon-game {SHA}\n", "utf8", newline="\n")
print(f"da {SHA[:7]}: {nr} file di regole, {len(list(prove.iterdir()))} prove, {sum(l.startswith('@') for l in out)} piani")
