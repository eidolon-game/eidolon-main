"""La Gola — doppiaggio provvisorio con Piper (TTS gratuito su CPU).

Raccoglie dal codice (Source/LaGola/*.cpp) le battute che il gioco doppia, calcola il nome del file
come AGolaGameMode::VoiceHash / VoiceLine (FNV-1a 32 bit sul testo con gli spazi normalizzati, UTF-8)
e genera in Content_Raw/Audio/Voci i V_<hash>_<M|F>.wav che mancano. L'import in Unreal lo fa poi
Content/Python/gola_voice_import.py (importa solo i file nuovi).

Uso (con il Python del venv di Piper, su D:):
  D:\\Programmi\\Piper\\venv\\Scripts\\python.exe -I D:\\LaGola\\Tools\\voci_piper.py            -> elenca quante mancano
  D:\\Programmi\\Piper\\venv\\Scripts\\python.exe -I D:\\LaGola\\Tools\\voci_piper.py --verifica -> controlla l'hash su battute note
  D:\\Programmi\\Piper\\venv\\Scripts\\python.exe -I D:\\LaGola\\Tools\\voci_piper.py --genera   -> genera i wav mancanti
  opzioni: --max N (solo le prime N), --elenco FILE (scrive l'elenco delle mancanti)

Cosa doppia il gioco (vedi GolaGameMode.cpp VoiceLine e GolaHUD.cpp):
  - Msg(S) con « »: si doppia il testo fra la prima « e la » seguente; chi parla = il testo prima dei ':'.
  - battute di Maud (bottega) e Brannoc (fucina): solo il testo fra « ».
  - righe dei dialoghi (FGolaNode.Line): il testo fra « », oppure la riga intera se non ha « » (tranne DECISIONE).
  - le grida dei mostri (Shout) e i messaggi del giocatore (Say) NON sono doppiati.
Voce: F se il nome di chi parla contiene una delle parole di VoiceLine (sela, maud, mira, ...), altrimenti M.
Quando chi parla non si capisce dal testo, si generano entrambe le voci (come nel primo doppiaggio).
"""
import os, re, sys, glob, wave, itertools

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(PROJ, "Source", "LaGola")
RAW = os.path.join(PROJ, "Content_Raw", "Audio", "Voci")
UAS = os.path.join(PROJ, "Content", "LaGola", "Audio", "Voci")
LOGS = os.path.join(PROJ, "Saved", "Logs")
PIPER = r"D:\Programmi\Piper\voci"
VOCE = {"F": os.path.join(PIPER, "it_IT-paola-medium.onnx"), "M": os.path.join(PIPER, "it_IT-riccardo-x_low.onnx")}

# parole che in VoiceLine rendono femminile chi parla (copiate da GolaGameMode.cpp: tenerle allineate)
FEMMINILI = ["sela", "ghorza", "ysolde", "orwen", "maud", "erborist", "irma", "vedova", "nerys", "hilde", "maestra",
             "madre", "mamma", "mira", "sorella", "donna", "ragazza", "strega", "annis"]


def voice_hash(t):
    """AGolaGameMode::VoiceHash: spazi compressi a uno, niente spazi ai bordi, FNV-1a 32 bit sui byte UTF-8."""
    n = " ".join(t.split())
    h = 0x811C9DC5
    for b in n.encode("utf-8"):
        h = ((h ^ b) * 0x01000193) & 0xFFFFFFFF
    return "%08x" % h


def genere(speaker):
    s = speaker.lower()
    return "F" if any(w in s for w in FEMMINILI) else "M"


# ---------------------------------------------------------------- lettura dei sorgenti
LIT = re.compile(r'TEXT\("((?:[^"\\]|\\.)*)"\)')
CONCAT = re.compile(r'TEXT\("(?:[^"\\]|\\.)*"\)(?:\s*TEXT\("(?:[^"\\]|\\.)*"\))+')


def unesc(s):
    return re.sub(r'\\(.)', lambda m: {"n": "\n", "t": "\t"}.get(m.group(1), m.group(1)), s)


def literals(code):
    """Tutte le stringhe TEXT("..."), unendo quelle scritte una dopo l'altra (TEXT("a") TEXT("b"))."""
    out = [unesc(m.group(1)) for m in LIT.finditer(code)]
    for m in CONCAT.finditer(code):
        out.append("".join(unesc(x) for x in LIT.findall(m.group(0))))
    return out


def body(code, start):
    """Il corpo { ... } che comincia dopo la posizione start."""
    i = code.find("{", start)
    if i < 0: return ""
    d = 0
    for j in range(i, len(code)):
        if code[j] == "{": d += 1
        elif code[j] == "}":
            d -= 1
            if d == 0: return code[i:j + 1]
    return code[i:]


def statement(code, start):
    """Da start fino al ';' che chiude l'istruzione (fuori da parentesi)."""
    d = 0
    for j in range(start, len(code)):
        c = code[j]
        if c in "({[": d += 1
        elif c in ")}]": d -= 1
        elif c == ";" and d <= 0: return code[start:j]
    return code[start:]


def parlabile(t):
    t2 = t.strip()
    return len(t2) >= 4 and re.search(r"[A-Za-zÀ-ÿ]", t2) and "%" not in t2 and "{" not in t2


def chi_parla(lit, pos):
    """Se la stringa comincia con 'Nome: «', il nome (come fa Msg); altrimenti None = sconosciuto."""
    pre = lit[:pos]
    co = pre.find(":")
    if co <= 0 or "%" in pre[:co] or not pre[0].isalpha(): return None
    return pre[:co]


def raccogli():
    """{testo: set di generi}"""
    battute = {}

    def add(testo, gen):
        testo = " ".join(testo.split())
        if not parlabile(testo): return
        battute.setdefault(testo, set()).update(gen)

    files = {os.path.basename(f): open(f, encoding="utf-8-sig", errors="replace").read() for f in glob.glob(os.path.join(SRC, "*.cpp"))}
    # 1) tutto ciò che sta fra « » (Msg, Maud, Brannoc, righe di dialogo con virgolette)
    for code in files.values():
        for lit in literals(code):
            for m in re.finditer(r"«([^«»]*)»", lit):
                sp = chi_parla(lit, m.start())
                add(m.group(1), {genere(sp)} if sp is not None else {"M", "F"})
    # 2) righe di dialogo intere (senza « »): voce sconosciuta -> M e F
    def intere(chunk):
        for lit in literals(chunk):
            t = lit.strip()   # una frase vera: con spazi e la punteggiatura finale (non gli id come "fam_mamma")
            if "«" not in t and "»" not in t and " " in t and t[-1:] in ".!?…": add(t, {"M", "F"})
    dlg = files.get("GolaDialogue.cpp", "")
    for m in re.finditer(r'\bN\(\s*TEXT\("(?:[^"\\]|\\.)*"\)\s*,\s*((?:TEXT\("(?:[^"\\]|\\.)*"\)\s*)+)', dlg):
        intere(m.group(1))
    for fname, func in [("GolaFamily.cpp", "AGolaGameMode::FamilyLine")]:   # Greeting e WorldComment hanno sempre « »
        code = files.get(fname, ""); i = code.find(func + "(")
        if i >= 0: intere(body(code, i))
    for fname, pat in [("GolaFamily.cpp", r"\b(?:Say|MiraNode)\("), ("GolaGameMode.cpp", r"\bNd2\.Line\s*="), ("GolaGameMode.cpp", r"\bN\.Line\s*=")]:
        code = files.get(fname, "")
        for m in re.finditer(pat, code):
            st = statement(code, m.start())
            k = st.find("Ch(")   # le scelte del giocatore non si doppiano
            intere(st if k < 0 else st[:k])
    for arr in ["GLore", "GIndizi"]:   # pagine del diario e indizi della setta: righe di dialogo intere
        for code in files.values():
            m = re.search(r"\b" + arr + r"\s*\[\s*\w*\s*\]\s*=", code)
            if m: intere(statement(code, m.start()))
    # 3) battute con un nome dentro (Printf): si espandono con gli elenchi del codice
    def elenco(fname, pat):
        m = re.search(pat, files.get(fname, ""), re.S)
        return [unesc(x) for x in LIT.findall(statement(files[fname], m.start()))] if m else []
    cavalli = elenco("GolaMounts.cpp", r"static const TCHAR\* Nomi\[\]")
    baba = [x for x in re.findall(r'\{\s*TEXT\("([^"]*)"\)\s*,\s*\d', statement(files.get("GolaCity.cpp", ""), files.get("GolaCity.cpp", "").find("GBaba[]")))]
    pc = files.get("GolaFishing.cpp", ""); pesci = re.findall(r'\{\s*TEXT\("([^"]*)"\)\s*,\s*[\d|\s]+,\s*[\d.]+f', statement(pc, pc.find("GPesci[]")))
    espansioni = [  # (genere, formato del codice, elenchi per i %s)
        ("M", "%s e %s... tra tre giorni avrai un puledro.", [cavalli, cavalli]),          # Allevatore
        ("M", "È nato! %s sta già in piedi.", [["Figlio di " + c for c in cavalli]]),        # Stalliere
        ("M", "%s è tuo. Trattalo bene, o torna da me.", [baba]),                            # Baba
        ("M", "%s. Bello. Due minuti.", [pesci]),                                            # Cuoco
    ]
    tutto = "\n".join(files.values())
    for g, fmt, liste in espansioni:
        if fmt not in tutto or not all(liste):
            print("ATTENZIONE: espansione non trovata nel codice:", fmt); continue
        for combo in itertools.product(*liste):
            t = fmt
            for v in combo: t = t.replace("%s", v, 1)
            battute.setdefault(" ".join(t.split()), set()).add(g)
    # 4) rete di sicurezza: le righe "voce mancante" dei log, se il testo non è troncato (l'hash deve tornare)
    for lf in glob.glob(os.path.join(LOGS, "*.log")):
        try: txt = open(lf, encoding="utf-8", errors="replace").read()
        except OSError: continue
        for m in re.finditer(r'voce mancante V_([0-9a-f]{8})_([MF]) per "(.*)"', txt):
            if voice_hash(m.group(3)) == m.group(1): battute.setdefault(" ".join(m.group(3).split()), set()).add(m.group(2))
    return battute


def presenti():
    s = set()
    for d, ext in [(RAW, ".wav"), (UAS, ".uasset")]:
        if os.path.isdir(d):
            s |= {f[:-len(ext)] for f in os.listdir(d) if f.startswith("V_") and f.endswith(ext)}
    return s


def mancanti(battute):
    have = presenti(); out = []
    for t, gs in sorted(battute.items()):
        for g in sorted(gs):
            nm = "V_%s_%s" % (voice_hash(t), g)
            if nm not in have: out.append((nm, g, t))
    return out


def verifica():
    """Battute note: il nome calcolato deve esistere già (o comparire nei log)."""
    have = presenti(); ok = True
    for t, g in [("Entra, entra. Pulisciti i piedi: la Gola si attacca alle suole.", "F"),
                 ("Tocchi il ferro, paghi il ferro. Cosa vuoi?", "M")]:
        nm = "V_%s_%s" % (voice_hash(t), g); esiste = nm in have
        print("%-62s -> %s %s" % (t[:60], nm, "OK (esiste)" if esiste else "NON TROVATO")); ok &= esiste
    for t, h in [("Guarda pure. Toccare costa, ma guardare no.", "16ab6316"), ("Carpa grigia. Bello. Due minuti.", "c1cc668f"),
                 ("il cavallo è tuo.", "c4496935")]:   # nomi letti nei log del collaudo
        r = voice_hash(t); print("%-62s -> %s (log %s) %s" % (t, r, h, "OK" if r == h else "DIVERSO")); ok &= r == h
    return ok


def testo_tts(t):
    t = t.replace("*", " ").replace("—", ", ").replace("…", "...")
    return " ".join(t.split())


def genera(lista):
    from piper import PiperVoice
    voci = {}
    os.makedirs(RAW, exist_ok=True)
    for i, (nm, g, t) in enumerate(lista):
        if g not in voci: voci[g] = PiperVoice.load(VOCE[g])
        dst = os.path.join(RAW, nm + ".wav"); tmp = dst + ".tmp"
        with wave.open(tmp, "wb") as w: voci[g].synthesize_wav(testo_tts(t), w)
        os.replace(tmp, dst)
        if i % 25 == 0 or i == len(lista) - 1: print("[%d/%d] %s  %s" % (i + 1, len(lista), nm, t[:60]), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "--verifica" in a: sys.exit(0 if verifica() else 1)
    b = raccogli(); man = mancanti(b)
    n_file = sum(len(g) for g in b.values())
    print("battute nel codice: %d (file voce attesi %d), file presenti %d, mancanti %d" % (len(b), n_file, len(presenti()), len(man)))
    if "--max" in a: man = man[:int(a[a.index("--max") + 1])]
    if "--elenco" in a:
        with open(a[a.index("--elenco") + 1], "w", encoding="utf-8") as f:
            for nm, g, t in man: f.write("%s\t%s\n" % (nm, t))
    if "--genera" in a: genera(man)
