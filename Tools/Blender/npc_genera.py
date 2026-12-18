# -*- coding: utf-8 -*-
"""La Gola - genera i CORPI BASE degli NPC con MPFB2 (MakeHuman per Blender), in batch e senza interfaccia.

Piano completo: Docs/NPC_TESTE_COMPONIBILI.md. Istruzioni d'uso: Docs/NPC_GENERA_ISTRUZIONI.md.

Per ogni "tipo di corpo" (uomo adulto, donna adulta, anziano, anziana, ragazzo, ragazza, poi a caso) lo script:
  1. crea un umano MPFB con fenotipo da borgo medievale (genere, eta' 16-70, peso, muscoli, altezza, etnia mista
     plausibile per una citta' "europea" ma varia);
  2. gli mette pelle CC0 coerente (genere/eta'/etnia), occhi col colore a caso, sopracciglia, ciglia, denti, lingua,
     capelli (se ci sono negli asset di sistema) e vestiti semplici (se qualcuno va bene);
  3. aggiunge lo scheletro "game_engine" (nomi tipo manichino UE4: Root, pelvis, spine_01...);
  4. CUOCE il fenotipo nella forma di base e aggiunge ~55 morph del viso come SHAPE KEY con nomi nostri
     (N_Gobba_pos, B_LabbroSup_neg, ...), trasferiti anche a occhi, sopracciglia, ciglia, denti, lingua e capelli;
  5. esporta un FBX (corpo + parti, stesso scheletro), un JSON con l'elenco delle shape key e gli intervalli
     consigliati, e un'anteprima PNG (EEVEE, piccola: corpo fronte, corpo 3/4, testa 3/4, testa con morph a caso).

Uso (MAI insieme a Unreal: 16 GB di RAM):
  blender.exe -b --factory-startup --python-exit-code 1 --python npc_genera.py -- [opzioni]
Opzioni:
  --count N         quanti tipi di corpo (default 6)
  --seed S          seme (default 1000): stesso seme = stessi corpi
  --out DIR         cartella di uscita (default D:\\LaGola\\Content_Raw\\NPC)
  --dry-run         elenca soltanto cosa farebbe (niente installazioni, niente file scritti)
  --no-render       niente anteprime PNG
  --no-clothes      niente vestiti
  --tieni-corpo     non cancellare il corpo sotto i vestiti (di default si cancella, come fa MPFB con le maschere)
  --keep-blend      salva anche il .blend di ogni tipo (per controlli a mano; pesa)
  --solo-installa   installa estensione e asset pack, poi esce
  --mpfb-zip P      zip dell'estensione (default D:\\Fab_Download\\MakeHuman\\add-on-mpfb-v2.0.18.zip)
  --packs-dir P     cartella degli asset pack zip (default D:\\Fab_Download\\MakeHuman)
  --data-dir P      cartella dati utente MPFB su D: (default D:\\Fab_Download\\MakeHuman\\mpfb_data)
Log: ogni riga utile comincia con "[NPC]".
"""
import sys, os, json, math, random, time, gc, zipfile, importlib, traceback, re
from pathlib import Path

try:
    import bpy  # type: ignore
    import bmesh  # type: ignore
    HA_BPY = True
except Exception:  # lo si puo' lanciare anche fuori da Blender, ma solo con --dry-run
    bpy = None
    bmesh = None
    HA_BPY = False

try:
    import numpy as np
except Exception:
    np = None


# ----------------------------------------------------------------------------------------------------------------
# Registro
# ----------------------------------------------------------------------------------------------------------------
T0 = time.time()


def log(*parti):
    print("[NPC] %6.1fs " % (time.time() - T0) + " ".join(str(p) for p in parti), flush=True)


def errore(msg, exc=None):
    log("ERRORE:", msg)
    if exc is not None:
        for riga in traceback.format_exception(type(exc), exc, exc.__traceback__):
            for r in riga.rstrip().splitlines():
                print("[NPC]   " + r, flush=True)


def ram_mb():
    """RAM usata dal processo (Windows, senza psutil). -1 se non si riesce."""
    try:
        import ctypes
        from ctypes import wintypes

        class PMC(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                        ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                        ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]
        c = PMC()
        c.cb = ctypes.sizeof(PMC)
        h = ctypes.windll.kernel32.GetCurrentProcess()
        if ctypes.windll.psapi.GetProcessMemoryInfo(h, ctypes.byref(c), c.cb):
            return int(c.WorkingSetSize / (1024 * 1024))
    except Exception:
        pass
    return -1


# ----------------------------------------------------------------------------------------------------------------
# Argomenti
# ----------------------------------------------------------------------------------------------------------------
def leggi_argomenti():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = {
        "count": 6, "seed": 1000, "out": r"D:\LaGola\Content_Raw\NPC",
        "dry_run": False, "render": True, "clothes": True, "tieni_corpo": False, "keep_blend": False,
        "solo_installa": False,
        "mpfb_zip": r"D:\Fab_Download\MakeHuman\add-on-mpfb-v2.0.18.zip",
        "packs_dir": r"D:\Fab_Download\MakeHuman",
        "data_dir": r"D:\Fab_Download\MakeHuman\mpfb_data",
    }
    i = 0
    while i < len(argv):
        k = argv[i]
        v = argv[i + 1] if i + 1 < len(argv) else None
        if k == "--count": a["count"] = max(1, int(v)); i += 1
        elif k == "--seed": a["seed"] = int(v); i += 1
        elif k == "--out": a["out"] = v; i += 1
        elif k == "--mpfb-zip": a["mpfb_zip"] = v; i += 1
        elif k == "--packs-dir": a["packs_dir"] = v; i += 1
        elif k == "--data-dir": a["data_dir"] = v; i += 1
        elif k == "--dry-run": a["dry_run"] = True
        elif k == "--no-render": a["render"] = False
        elif k == "--no-clothes": a["clothes"] = False
        elif k == "--tieni-corpo": a["tieni_corpo"] = True
        elif k == "--keep-blend": a["keep_blend"] = True
        elif k == "--solo-installa": a["solo_installa"] = True
        else: log("argomento sconosciuto ignorato:", k)
        i += 1
    return a


# ----------------------------------------------------------------------------------------------------------------
# Asset pack (CC0) da installare nella cartella dati di MPFB su D:
# ----------------------------------------------------------------------------------------------------------------
PACCHETTI = [
    "makehuman_system_assets_cc0.zip",
    "skins01_cc0.zip", "skins02_cc0.zip", "skins03_cc0.zip",
    "nose01_cc0.zip", "cheek01_cc0.zip", "ears01_cc0.zip",
    "bodyparts01_cc0.zip", "suits02_cc0.zip",
]
# accetta anche nomi senza "_cc0" (es. nose01.zip)
SOTTOCARTELLE_ASSET = {"skins", "eyes", "eyebrows", "eyelashes", "hair", "teeth", "tongue", "clothes", "proxymeshes",
                       "targets", "custom", "poses", "rigs", "ink_layers", "packs", "expressions"}


# ----------------------------------------------------------------------------------------------------------------
# I MORPH DEL VISO: nome nostro -> target MakeHuman (nomi verificati sulla cartella data/targets di MPFB 2.0.18)
# (nome, categoria, target_neg, target_pos, simmetrico_LR, (min, max) consigliati)
#  - bipolare: due shape key  <nome>_neg  e  <nome>_pos   (in UE: peso<0 -> _neg = -peso)
#  - unipolare (target_neg None): una sola shape key  <nome>_pos
#  - simmetrico: unisce l-<target> e r-<target> in un'unica shape key
# Gli intervalli sono "da folla": quasi tutti i volti stanno a meta' intervallo (distribuzione a campana in C++).
# ----------------------------------------------------------------------------------------------------------------
MORPH = [
    # Naso (10)
    ("N_Lunghezza",     "naso",   "nose-scale-vert-decr",      "nose-scale-vert-incr",      False, (-0.6, 0.7)),
    ("N_Larghezza",     "naso",   "nose-scale-horiz-decr",     "nose-scale-horiz-incr",     False, (-0.5, 0.7)),
    ("N_Narici",        "naso",   "nose-nostrils-width-decr",  "nose-nostrils-width-incr",  False, (-0.5, 0.7)),
    ("N_Ponte",         "naso",   "nose-width1-decr",          "nose-width1-incr",          False, (-0.5, 0.6)),
    ("N_Sporgenza",     "naso",   "nose-scale-depth-decr",     "nose-scale-depth-incr",     False, (-0.5, 0.6)),
    ("N_Gobba",         "naso",   "nose-hump-decr",            "nose-hump-incr",            False, (-0.4, 0.9)),
    ("N_Punta",         "naso",   "nose-point-down",           "nose-point-up",             False, (-0.6, 0.5)),
    ("N_PuntaLarga",    "naso",   "nose-point-width-decr",     "nose-point-width-incr",     False, (-0.5, 0.8)),
    ("N_Volume",        "naso",   "nose-volume-decr",          "nose-volume-incr",          False, (-0.5, 0.7)),
    ("N_Ali",           "naso",   "nose-flaring-decr",         "nose-flaring-incr",         False, (-0.4, 0.6)),
    # Bocca (7)
    ("B_Larghezza",     "bocca",  "mouth-scale-horiz-decr",    "mouth-scale-horiz-incr",    False, (-0.5, 0.6)),
    ("B_LabbroSup",     "bocca",  "mouth-upperlip-volume-decr", "mouth-upperlip-volume-incr", False, (-0.6, 0.6)),
    ("B_LabbroInf",     "bocca",  "mouth-lowerlip-volume-decr", "mouth-lowerlip-volume-incr", False, (-0.6, 0.6)),
    ("B_Sporgenza",     "bocca",  "mouth-trans-backward",      "mouth-trans-forward",       False, (-0.5, 0.5)),
    ("B_Angoli",        "bocca",  "mouth-angles-down",         "mouth-angles-up",           False, (-0.6, 0.4)),
    ("B_ArcoCupido",    "bocca",  "mouth-cupidsbow-decr",      "mouth-cupidsbow-incr",      False, (-0.5, 0.6)),
    ("B_Filtro",        "bocca",  "mouth-philtrum-volume-decr", "mouth-philtrum-volume-incr", False, (-0.5, 0.5)),
    # Mento e mascella (7)
    ("M_Mascella",      "mento",  "chin-bones-decr",           "chin-bones-incr",           False, (-0.5, 0.7)),
    ("M_AngoloMascella", "mento", "chin-jaw-drop-decr",        "chin-jaw-drop-incr",        False, (-0.5, 0.5)),
    ("M_Sporgenza",     "mento",  "chin-prominent-decr",       "chin-prominent-incr",       False, (-0.6, 0.6)),
    ("M_Altezza",       "mento",  "chin-height-decr",          "chin-height-incr",          False, (-0.5, 0.6)),
    ("M_Larghezza",     "mento",  "chin-width-decr",           "chin-width-incr",           False, (-0.5, 0.6)),
    ("M_Fossetta",      "mento",  None,                        "chin-cleft-incr",           False, (0.0, 0.7)),
    ("M_Triangolo",     "mento",  None,                        "chin-triangle",             False, (0.0, 0.6)),
    # Zigomi e guance (4, simmetrici)
    ("G_Zigomi",        "guance", "cheek-bones-decr",          "cheek-bones-incr",          True,  (-0.5, 0.7)),
    ("G_ZigomiAltezza", "guance", "cheek-trans-down",          "cheek-trans-up",            True,  (-0.5, 0.5)),
    ("G_Volume",        "guance", "cheek-volume-decr",         "cheek-volume-incr",         True,  (-0.8, 0.6)),
    ("G_Interno",       "guance", "cheek-inner-decr",          "cheek-inner-incr",          True,  (-0.5, 0.5)),
    # Occhi (8, simmetrici)
    ("O_Dimensione",    "occhi",  "eye-scale-decr",            "eye-scale-incr",            True,  (-0.5, 0.4)),
    ("O_Distanza",      "occhi",  "eye-trans-in",              "eye-trans-out",             True,  (-0.4, 0.4)),
    ("O_Altezza",       "occhi",  "eye-trans-down",            "eye-trans-up",              True,  (-0.4, 0.4)),
    ("O_Inclinazione",  "occhi",  "eye-corner2-down",          "eye-corner2-up",            True,  (-0.5, 0.5)),
    ("O_Palpebra",      "occhi",  "eye-eyefold-down",          "eye-eyefold-up",            True,  (-0.6, 0.5)),
    ("O_Profondita",    "occhi",  "eye-push1-in",              "eye-push1-out",             True,  (-0.5, 0.4)),
    ("O_Epicanto",      "occhi",  "eye-epicanthus-in",         "eye-epicanthus-out",        True,  (-0.3, 0.5)),
    ("O_Borse",         "occhi",  "eye-bag-decr",              "eye-bag-incr",              True,  (-0.3, 0.8)),
    # Sopracciglia e fronte (6)
    ("S_Altezza",       "fronte", "eyebrows-trans-down",       "eyebrows-trans-up",         False, (-0.5, 0.5)),
    ("S_Angolo",        "fronte", "eyebrows-angle-down",       "eyebrows-angle-up",         False, (-0.5, 0.5)),
    ("S_Arcata",        "fronte", "eyebrows-trans-backward",   "eyebrows-trans-forward",    False, (-0.4, 0.8)),
    ("F_Altezza",       "fronte", "forehead-scale-vert-decr",  "forehead-scale-vert-incr",  False, (-0.5, 0.5)),
    ("F_Inclinazione",  "fronte", "forehead-trans-backward",   "forehead-trans-forward",    False, (-0.5, 0.4)),
    ("F_Tempie",        "fronte", "forehead-temple-decr",      "forehead-temple-incr",      False, (-0.6, 0.4)),
    # Orecchie (5, simmetriche)
    ("E_Dimensione",    "orecchie", "ear-scale-decr",          "ear-scale-incr",            True,  (-0.5, 0.6)),
    ("E_Sventola",      "orecchie", "ear-wing-decr",           "ear-wing-incr",             True,  (-0.4, 0.8)),
    ("E_Lobo",          "orecchie", "ear-lobe-decr",           "ear-lobe-incr",             True,  (-0.5, 0.6)),
    ("E_Rotazione",     "orecchie", "ear-rot-backward",        "ear-rot-forward",           True,  (-0.4, 0.4)),
    ("E_Punta",         "orecchie", None,                      "ear-shape-pointed",         True,  (0.0, 0.0)),   # fantasy: mai per gli umani
    # Testa e collo (7)
    ("T_Larghezza",     "testa",  "head-scale-horiz-decr",     "head-scale-horiz-incr",     False, (-0.4, 0.5)),
    ("T_Lunghezza",     "testa",  "head-scale-vert-decr",      "head-scale-vert-incr",      False, (-0.4, 0.5)),
    ("T_Grasso",        "testa",  "head-fat-decr",             "head-fat-incr",             False, (-0.7, 0.7)),
    ("T_Eta",           "testa",  "head-age-decr",             "head-age-incr",             False, (-0.5, 0.8)),
    ("T_Quadrata",      "testa",  None,                        "head-square",               False, (0.0, 0.6)),
    ("C_DoppioMento",   "testa",  None,                        "neck-double-incr",          False, (0.0, 0.7)),
    ("C_Collo",         "testa",  "neck-scale-horiz-decr",     "neck-scale-horiz-incr",     False, (-0.4, 0.6)),
    # Asimmetria leggera (2): rende i volti piu' veri
    ("A_Occhio",        "asimmetria", None,                    "asym-eye-1-r",              False, (0.0, 0.5)),
    ("A_Guancia",       "asimmetria", None,                    "asym-cheek-1-l",            False, (0.0, 0.5)),
]

# Parti che devono seguire i morph del viso (tipi oggetto MPFB). I vestiti no: troppo costoso e quasi inutile.
TIPI_CHE_SEGUONO = ("Eyes", "Eyebrows", "Eyelashes", "Teeth", "Tongue", "Hair")


def file_target(base, simmetrico):
    """Nomi dei file target (senza .target.gz) per un target del nostro elenco."""
    if base is None:
        return []
    if simmetrico:
        return ["l-" + base, "r-" + base]
    return [base]


def chiavi_del_morph(m):
    """[(nome_shape_key, polo, [file target], (min, max) del polo)]"""
    nome, cat, neg, pos, sym, (mn, mx) = m
    out = []
    if neg is not None:
        out.append((nome + "_neg", "neg", file_target(neg, sym), (0.0, abs(min(mn, 0.0)))))
    out.append((nome + "_pos", "pos", file_target(pos, sym), (0.0, max(mx, 0.0))))
    return out


# ----------------------------------------------------------------------------------------------------------------
# Tipi di corpo: popolazione di un borgo medievale "europeo" ma varia
# ----------------------------------------------------------------------------------------------------------------
MODELLI = [
    ("UomoAdulto",   "m", (25, 45)),
    ("DonnaAdulta",  "f", (22, 42)),
    ("UomoAnziano",  "m", (50, 70)),
    ("DonnaAnziana", "f", (50, 70)),
    ("Ragazzo",      "m", (16, 22)),
    ("Ragazza",      "f", (16, 22)),
]


def anni_in_valore(anni):
    """Eta' MakeHuman: 0 -> 1 anno, 0.1875 -> 11, 0.5 -> 25, 1.0 -> 90."""
    if anni < 25:
        return max(0.1875, 0.1875 + (anni - 11.0) / 14.0 * 0.3125)
    return min(1.0, 0.5 + (anni - 25.0) / 65.0 * 0.5)


def campana(rnd, a, b):
    """Valore tra a e b con distribuzione a campana (media di 3 uniformi)."""
    t = (rnd.random() + rnd.random() + rnd.random()) / 3.0
    return a + (b - a) * t


def genera_fenotipo(i, seme):
    rnd = random.Random(seme)
    if i < len(MODELLI):
        nome, sesso, (amin, amax) = MODELLI[i]
    else:
        sesso = rnd.choice("mf")
        amin, amax = 16, 70
        nome = ("Uomo" if sesso == "m" else "Donna") + "Vario"
    anni = int(round(campana(rnd, amin, amax)))
    maschio = sesso == "m"
    gender = rnd.uniform(0.85, 1.0) if maschio else rnd.uniform(0.0, 0.15)
    # gente del popolo: piu' magra della media, muscoli da lavoro, piu' bassa di oggi
    peso = campana(rnd, 0.2, 0.75)
    if anni > 45:
        peso = min(0.85, peso + rnd.uniform(0.0, 0.15))
    muscoli = campana(rnd, 0.35, 0.8) if maschio else campana(rnd, 0.3, 0.65)
    if anni > 55:
        muscoli = max(0.2, muscoli - 0.15)
    altezza = campana(rnd, 0.35, 0.65) if maschio else campana(rnd, 0.3, 0.55)
    proporzioni = campana(rnd, 0.35, 0.65)
    # etnia: per lo piu' "caucasica", ma con una parte di tratti misti (citta' di passaggio, mercanti, schiavi liberati)
    r = rnd.random()
    if r < 0.70:
        cauc = rnd.uniform(0.80, 0.97)
    elif r < 0.92:
        cauc = rnd.uniform(0.55, 0.80)
    else:
        cauc = rnd.uniform(0.25, 0.55)
    resto = 1.0 - cauc
    quota_afr = rnd.random()
    afr = resto * quota_afr
    asi = resto - afr
    feno = {
        "gender": round(gender, 3),
        "age": round(anni_in_valore(anni), 3),
        "muscle": round(muscoli, 3),
        "weight": round(peso, 3),
        "proportions": round(proporzioni, 3),
        "height": round(altezza, 3),
        "cupsize": round(rnd.uniform(0.35, 0.6), 3) if not maschio else 0.5,
        "firmness": round(max(0.2, rnd.uniform(0.4, 0.65) - (0.15 if anni > 45 else 0.0)), 3) if not maschio else 0.5,
        "race": {"caucasian": round(cauc, 3), "african": round(afr, 3), "asian": round(asi, 3)},
    }
    return {"nome": "Umano_%02d_%s" % (i + 1, nome), "sesso": sesso, "anni": anni, "fenotipo": feno, "seme": seme}


# ----------------------------------------------------------------------------------------------------------------
# Installazione: estensione MPFB e asset pack
# ----------------------------------------------------------------------------------------------------------------
def trova_modulo_mpfb():
    import addon_utils  # type: ignore
    try:
        mods = addon_utils.modules(refresh=True)
    except TypeError:
        mods = addon_utils.modules()
    for m in mods:
        n = m.__name__
        if n == "mpfb" or n.endswith(".mpfb"):
            return n
    return None


def installa_e_abilita_mpfb(zip_path):
    import addon_utils  # type: ignore
    try:
        log("cartella estensioni utente:", bpy.utils.user_resource('EXTENSIONS'))
    except Exception:
        pass
    nome = trova_modulo_mpfb()
    if nome is None:
        if not os.path.isfile(zip_path):
            raise RuntimeError("MPFB non installato e zip non trovato: " + zip_path)
        log("installo MPFB da", zip_path, "nel repository user_default")
        try:
            bpy.ops.extensions.package_install_files(filepath=zip_path, repo="user_default", enable_on_install=False)
        except Exception as e:
            errore("package_install_files non riuscito (provo comunque a cercare il modulo)", e)
        nome = trova_modulo_mpfb()
        if nome is None:
            raise RuntimeError("MPFB installato ma il modulo non si trova (atteso bl_ext.user_default.mpfb)")
    if nome not in bpy.context.preferences.addons:
        log("abilito", nome)
        addon_utils.enable(nome, default_set=True, persistent=True)
    if nome not in bpy.context.preferences.addons:
        raise RuntimeError("non riesco ad abilitare " + nome)
    log("MPFB pronto:", nome)
    return nome


class Mpfb:
    """Raccoglie i servizi MPFB importati dal pacchetto dell'estensione."""

    def __init__(self, nome_modulo):
        self.nome = nome_modulo
        self.root = importlib.import_module(nome_modulo)
        s = importlib.import_module(nome_modulo + ".services")
        self.HumanService = s.HumanService
        self.TargetService = s.TargetService
        self.AssetService = s.AssetService
        self.ClothesService = s.ClothesService
        self.ObjectService = s.ObjectService
        self.LocationService = s.LocationService
        self.RigService = s.RigService
        self.Mhclo = importlib.import_module(nome_modulo + ".entities.clothes.mhclo").Mhclo
        self.GeneralObjectProperties = importlib.import_module(nome_modulo + ".entities.objectproperties").GeneralObjectProperties
        log("MPFB versione", getattr(self.root, "VERSION", "?"))


def imposta_cartella_dati(mp, data_home):
    """Porta la cartella dati utente di MPFB su D: (preferenza mpfb_user_data) e ricostruisce i percorsi."""
    os.makedirs(data_home, exist_ok=True)
    ok = False
    try:
        ok = mp.root.set_preference("mpfb_user_data", data_home)
    except Exception as e:
        errore("set_preference mpfb_user_data", e)
    if not ok:
        log("ATTENZIONE: preferenza mpfb_user_data non impostata; uso la cartella predefinita dell'estensione")
    # LocationService e' un singleton costruito all'avvio dell'estensione: lo si ricostruisce sul posto
    try:
        mp.LocationService.__init__()
        mp.LocationService.ensure_relevant_directories_exist()
    except Exception as e:
        errore("ricostruzione di LocationService", e)
    ud = mp.LocationService.get_user_data()
    log("dati utente MPFB:", ud)
    if str(ud).upper().startswith("C:"):
        log("ATTENZIONE: i dati MPFB sono su C: (Brendon vuole tutto su D:). Controlla BLENDER_USER_RESOURCES nel .bat")
    return ud


def zip_valido(path):
    """None se lo zip e' leggibile, altrimenti il motivo (es. ancora in scaricamento)."""
    try:
        with zipfile.ZipFile(path, "r") as z:
            nomi = z.namelist()
        if not nomi:
            return "vuoto"
        return None
    except zipfile.BadZipFile as e:
        return "zip incompleto o rovinato (ancora in scaricamento?): %s" % e
    except Exception as e:
        return str(e)


def trova_pacchetti(packs_dir):
    out = []
    for n in PACCHETTI:
        p = os.path.join(packs_dir, n)
        if not os.path.isfile(p):
            alt = os.path.join(packs_dir, n.replace("_cc0", ""))
            if os.path.isfile(alt):
                p = alt
        out.append((n, p if os.path.isfile(p) else None))
    return out


def estrai_pacchetto(zip_path, dest):
    """Estrae come fa MPFB (packs/ alla radice), togliendo una cartella in piu' se c'e'; protegge da percorsi '..'."""
    with zipfile.ZipFile(zip_path, "r") as z:
        membri = [m for m in z.infolist() if not m.filename.startswith("__MACOSX")]
        nomi = [m.filename for m in membri]
        radici = set(n.split("/")[0] for n in nomi if n.split("/")[0])
        togli = ""
        if not any(n.startswith("packs/") for n in nomi) and not (radici & SOTTOCARTELLE_ASSET):
            if len(radici) == 1:
                r = next(iter(radici))
                if any(n.startswith(r + "/packs/") for n in nomi) or \
                        any(n.split("/")[1] in SOTTOCARTELLE_ASSET for n in nomi if n.count("/") >= 1 and n.startswith(r + "/")):
                    togli = r + "/"
            if not togli:
                raise RuntimeError("struttura non riconosciuta (radici: %s)" % sorted(radici)[:8])
        dest_abs = os.path.abspath(dest)
        n_file = 0
        for m in membri:
            rel = m.filename[len(togli):] if togli and m.filename.startswith(togli) else m.filename
            if not rel or rel.endswith("/"):
                continue
            finale = os.path.abspath(os.path.join(dest_abs, rel))
            if not finale.startswith(dest_abs + os.sep):
                log("  salto percorso sospetto:", m.filename)
                continue
            os.makedirs(os.path.dirname(finale), exist_ok=True)
            with z.open(m) as src, open(finale, "wb") as dst:
                while True:
                    blocco = src.read(1 << 20)
                    if not blocco:
                        break
                    dst.write(blocco)
            n_file += 1
    return n_file


def installa_pacchetti(packs_dir, user_data, data_home, dry=False):
    segni = os.path.join(data_home, "_pacchetti_installati")
    if not dry:
        os.makedirs(segni, exist_ok=True)
        os.makedirs(user_data, exist_ok=True)
    installati = []
    for nome, p in trova_pacchetti(packs_dir):
        if p is None:
            log("pacchetto assente:", nome)
            continue
        st = os.stat(p)
        firma = "%d %d" % (st.st_size, int(st.st_mtime))
        segno = os.path.join(segni, os.path.basename(p) + ".ok")
        if os.path.isfile(segno):
            try:
                if open(segno, encoding="utf-8").read().strip() == firma:
                    log("pacchetto gia' installato:", os.path.basename(p))
                    installati.append(os.path.basename(p))
                    continue
            except Exception:
                pass
        motivo = zip_valido(p)
        if motivo:
            log("SALTO", os.path.basename(p), "->", motivo)
            continue
        if dry:
            log("(prova) installerei", os.path.basename(p), "in", user_data)
            continue
        try:
            n = estrai_pacchetto(p, user_data)
            with open(segno, "w", encoding="utf-8") as f:
                f.write(firma)
            log("installato", os.path.basename(p), "(%d file)" % n)
            installati.append(os.path.basename(p))
        except Exception as e:
            errore("installazione di " + os.path.basename(p), e)
    return installati


# ----------------------------------------------------------------------------------------------------------------
# Indice dei target e degli asset
# ----------------------------------------------------------------------------------------------------------------
def indice_target_da_cartella(cartella):
    idx = {}
    for p in Path(cartella).rglob("*.target.gz"):
        idx[p.name[:-len(".target.gz")]] = str(p)
    for p in Path(cartella).rglob("*.target"):
        idx.setdefault(p.name[:-len(".target")], str(p))
    return idx


def indice_target_da_zip(zip_path):
    idx = {}
    with zipfile.ZipFile(zip_path, "r") as z:
        for n in z.namelist():
            if "/targets/" in n and n.endswith(".target.gz"):
                idx[os.path.basename(n)[:-len(".target.gz")]] = "zip:" + n
    return idx


def verifica_morph(idx):
    mancanti = []
    for m in MORPH:
        for (nome_sk, polo, files, rng) in chiavi_del_morph(m):
            for f in files:
                if f not in idx:
                    mancanti.append((nome_sk, f))
    return mancanti


def elenca_asset(mp, sottocartella, estensione):
    """[{nome, percorso, frammento}] cercando nelle radici dati di MPFB (senza miniature: niente bpy.utils.previews)."""
    out = []
    try:
        radici = mp.AssetService.get_asset_roots(sottocartella)
    except Exception as e:
        errore("radici asset " + sottocartella, e)
        return out
    visti = set()
    for r in radici:
        for p in Path(r).rglob("*." + estensione):
            if p.name in visti:
                continue
            visti.add(p.name)
            out.append({"nome": p.stem.lower(), "percorso": str(p), "frammento": p.parent.name + "/" + p.name})
    out.sort(key=lambda d: d["frammento"])
    return out


def uuid_mhclo(percorso):
    try:
        with open(percorso, "r", encoding="utf8", errors="replace") as f:
            for riga in f:
                if riga.lower().startswith("uuid "):
                    return riga.split(None, 1)[1].strip()
    except Exception:
        pass
    return None


def contiene(nome, parole):
    return any(p in nome for p in parole)


def etichetta_genere(feno):
    return "female" if feno["gender"] < 0.5 else "male"


def etichetta_eta(feno):
    a = feno["age"]
    if a < 0.65:
        return "young"
    if a < 0.85:
        return "middleage"
    return "old"


def etichetta_razza(feno):
    for k, v in feno["race"].items():
        if v > 0.5:
            return k
    return None


def sceglie_pelle(rnd, pelli, feno):
    # (13 nov) via le "pelli" che sono tute, tatuaggi o costumi (es. mc-skinsuit, bodysuit): solo pelle vera
    pelli = [p for p in (pelli or []) if not any(k in p["nome"].lower() for k in ("suit", "tattoo", "armor", "scifi", "costume", "paint"))] or pelli
    if not pelli:
        return None
    g, e, r = etichetta_genere(feno), etichetta_eta(feno), etichetta_razza(feno)

    def punti(n):
        s = 0
        nn = n.replace("female", "")
        if g == "female" and "female" in n: s += 2
        if g == "male" and "male" in nn: s += 2
        if e in n: s += 2
        if r:
            sinonimi = {"caucasian": ("caucasian", "light", "european", "white"),
                        "african": ("african", "dark", "black"),
                        "asian": ("asian", "medium")}[r]
            nr = n.replace("caucasian", "_cauc_") if r == "asian" else n
            if any(sx in nr for sx in sinonimi): s += 3
        if contiene(n, ("default", "litsphere", "template", "makeup", "tattoo")): s -= 5
        return s
    migliori = max(punti(p["nome"]) for p in pelli)
    scelte = [p for p in pelli if punti(p["nome"]) == migliori]
    return rnd.choice(scelte)


def sceglie_capelli(rnd, capelli, sesso):
    if not capelli:
        return None
    vietati = ("mohawk", "punk", "emo", "afro_puff", "spike")
    lunghi = ("long", "ponytail", "braid", "bun", "bob", "updo")
    corti = ("short", "crew", "buzz", "male", "fade")
    buoni = [c for c in capelli if not contiene(c["nome"], vietati)] or capelli
    if sesso == "m":
        if rnd.random() < 0.15:
            return None  # calvo: comune tra gli uomini del popolo
        pref = [c for c in buoni if contiene(c["nome"], corti)]
    else:
        pref = [c for c in buoni if contiene(c["nome"], lunghi)]
    return rnd.choice(pref or buoni)


def sceglie_vestiti(rnd, vestiti):
    """(13 nov) Sempre vestiti, solo capi medievali: o la tonaca (cappuccio abbassato o senza), o il completo da popolano
    (tunica + pantaloni + stivali "viking"). Niente roba moderna, niente corpi scoperti."""
    if not vestiti:
        return []
    per_nome = {v["nome"].lower(): v for v in vestiti}
    def trova(*chiavi):
        for k in chiavi:
            for n, v in per_nome.items():
                if k in n: return v
        return None
    tonaca = per_nome.get("donitz_monk_robe")   # la tonaca vera (i "monk_robe_hood*" sono solo cappucci)
    tunica, pantaloni, stivali = trova("viking_tunic"), trova("viking_pants"), trova("viking_boots")
    popolano = [x for x in (tunica, pantaloni, stivali) if x]
    if len(popolano) == 3 and (not tonaca or rnd.random() < 0.65):
        return popolano
    if tonaca:
        return [tonaca] + ([stivali] if stivali else [])
    return popolano   # se mancano entrambi l'export viene scartato (vedi controllo "vestito")


def sceglie_colore_occhi(rnd, materiali):
    """Colori da popolazione europea medievale: castani i piu', poi azzurri, verdi/nocciola, grigi."""
    if not materiali:
        return None
    pesi = [("brown", 45), ("blue", 25), ("green", 12), ("hazel", 8), ("grey", 6), ("gray", 6), ("light", 4)]
    tot = sum(p for _, p in pesi)
    x = rnd.uniform(0, tot)
    scelto = "brown"
    for k, p in pesi:
        x -= p
        if x <= 0:
            scelto = k
            break
    cand = [m for m in materiali if scelto in os.path.basename(m).lower()]
    return rnd.choice(cand or materiali)


def preferisci(rnd, elenco, parole):
    if not elenco:
        return None
    pref = [e for e in elenco if contiene(e["nome"], parole)]
    return rnd.choice(pref or elenco)


# ----------------------------------------------------------------------------------------------------------------
# Costruzione dell'umano
# ----------------------------------------------------------------------------------------------------------------
def costruisci_info(mp, tipo, asset, rnd, con_vestiti):
    feno = tipo["fenotipo"]
    info = {
        "name": tipo["nome"],
        "phenotype": json.loads(json.dumps(feno)),
        "rig": "game_engine",
        "eyes": "", "eyebrows": "", "eyelashes": "", "tongue": "", "teeth": "", "hair": "", "proxy": "",
        "targets": [], "clothes": [],
        "skin_mhmat": "", "skin_material_type": "GAMEENGINE",
        "eyes_material_type": "GAMEENGINE", "clothes_material_type": "GAMEENGINE",
        "skin_material_settings": {}, "eyes_material_settings": {},
        "expressions": [], "alternative_materials": {},
    }
    scelti = {}
    pelle = sceglie_pelle(rnd, asset["skins"], feno)
    if pelle:
        info["skin_mhmat"] = pelle["frammento"]; scelti["pelle"] = pelle["frammento"]
    occhi = preferisci(rnd, asset["eyes"], ("low",))
    if occhi:
        info["eyes"] = occhi["frammento"]; scelti["occhi"] = occhi["frammento"]
        try:
            alt = mp.AssetService.alternative_materials_for_asset(occhi["frammento"], "eyes")
            col = sceglie_colore_occhi(rnd, alt)
            u = uuid_mhclo(occhi["percorso"])
            if col and u:
                fr = os.path.basename(os.path.dirname(col)) + "/" + os.path.basename(col)
                info["alternative_materials"][u] = fr
                scelti["colore_occhi"] = fr
        except Exception as e:
            errore("colore degli occhi", e)
    for chiave, parole in (("eyebrows", ()), ("eyelashes", ()), ("teeth", ("base", "teeth")), ("tongue", ())):
        x = preferisci(rnd, asset[chiave], parole) if parole else (rnd.choice(asset[chiave]) if asset[chiave] else None)
        if x:
            info[chiave] = x["frammento"]; scelti[chiave] = x["frammento"]
    cap = sceglie_capelli(rnd, asset["hair"], tipo["sesso"])
    if cap:
        info["hair"] = cap["frammento"]; scelti["capelli"] = cap["frammento"]
        try:
            alt = mp.AssetService.alternative_materials_for_asset(cap["frammento"], "hair")
            u = uuid_mhclo(cap["percorso"])
            if alt and u and rnd.random() < 0.7:
                col = rnd.choice(alt)
                info["alternative_materials"][u] = os.path.basename(os.path.dirname(col)) + "/" + os.path.basename(col)
                scelti["colore_capelli"] = info["alternative_materials"][u]
        except Exception as e:
            errore("colore dei capelli", e)
    if con_vestiti:
        for v in sceglie_vestiti(rnd, asset["clothes"]):
            info["clothes"].append(v["frammento"])
        scelti["vestiti"] = list(info["clothes"])
        if not info["clothes"]:
            raise RuntimeError("nessun vestito medievale disponibile: corpo NON esportato (regola: sempre vestiti)")
    return info, scelti


def oggetti_del_personaggio(rig, basemesh):
    radice = rig if rig is not None else basemesh
    out = [radice]
    for o in bpy.data.objects:
        p = o.parent
        while p is not None:
            if p == radice:
                out.append(o)
                break
            p = p.parent
    return out


def tipo_oggetto(mp, o):
    try:
        return mp.ObjectService.get_object_type(o)
    except Exception:
        return ""


def coordinate(me):
    n = len(me.vertices)
    buf = np.empty(n * 3, dtype=np.float32)
    me.vertices.foreach_get("co", buf)
    return buf.reshape(n, 3)


def coordinate_chiave(kb):
    n = len(kb.data)
    buf = np.empty(n * 3, dtype=np.float32)
    kb.data.foreach_get("co", buf)
    return buf.reshape(n, 3)


def attiva(o):
    try:
        if bpy.context.object and bpy.context.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
    except Exception:
        pass
    for x in bpy.context.selected_objects:
        x.select_set(False)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)


def aggiungi_chiavi_viso(mp, basemesh, idx_target):
    """Cuoce il fenotipo nella forma base, poi carica i morph del viso con i nostri nomi. Ritorna l'elenco creato."""
    TS = mp.TargetService
    attiva(basemesh)
    if basemesh.data.shape_keys:
        TS.bake_targets(basemesh)   # le macro ($md...) diventano la forma di base
    create, mancanti = [], []
    for m in MORPH:
        for (nome_sk, polo, files, rng) in chiavi_del_morph(m):
            percorsi = [idx_target.get(f) for f in files]
            if not files or any(p is None for p in percorsi):
                mancanti.append(nome_sk)
                log("  target mancante per", nome_sk, files)
                continue
            try:
                if len(percorsi) == 1:
                    sk = TS.load_target(basemesh, percorsi[0], weight=0.0, name=nome_sk)
                    sk.name = nome_sk
                else:
                    tmp = [TS.load_target(basemesh, p, weight=1.0, name="_tmp_%d" % k) for k, p in enumerate(percorsi)]
                    for kb in basemesh.data.shape_keys.key_blocks:
                        if kb.name not in [t.name for t in tmp]:
                            kb.value = 0.0
                    sk = basemesh.shape_key_add(name=nome_sk, from_mix=True)
                    for t in tmp:
                        basemesh.shape_key_remove(basemesh.data.shape_keys.key_blocks[t.name])
                    sk = basemesh.data.shape_keys.key_blocks[nome_sk]
                sk.value = 0.0
                sk.slider_min = 0.0
                sk.slider_max = 1.0
                create.append(nome_sk)
            except Exception as e:
                errore("shape key " + nome_sk, e)
                mancanti.append(nome_sk)
    log("  shape key del viso sul corpo:", len(create), "(mancanti %d)" % len(mancanti))
    return create, mancanti


def trasferisci_chiavi_alle_parti(mp, basemesh, rig, nomi_chiavi):
    """Per ogni parte (occhi, sopracciglia, ciglia, denti, lingua, capelli): rifitta la parte con ogni morph a 1
    usando ClothesService.fit_clothes_to_human e salva la forma come shape key con lo stesso nome."""
    kbs = basemesh.data.shape_keys.key_blocks
    base = coordinate_chiave(kbs[0])
    delta_corpo = {n: coordinate_chiave(kbs[n]) - base for n in nomi_chiavi if n in kbs}
    risultato = {}
    for o in oggetti_del_personaggio(rig, basemesh):
        if o.type != "MESH" or o == basemesh:
            continue
        t = tipo_oggetto(mp, o)
        if t not in TIPI_CHE_SEGUONO:
            continue
        try:
            frammento = mp.GeneralObjectProperties.get_value("asset_source", entity_reference=o)
            percorso = mp.AssetService.find_asset_absolute_path(frammento, str(t).lower())
            mh = mp.Mhclo()
            mh.load(percorso)
            mh.clothes = o
        except Exception as e:
            errore("mhclo di %s (%s)" % (o.name, t), e)
            continue
        if o.data.shape_keys:
            log("  %s ha gia' shape key: salto" % o.name)
            continue
        rif = set()
        for v in mh.verts.values():
            rif.update(int(x) for x in v["verts"])
        for sc in (mh.x_scale, mh.y_scale, mh.z_scale):
            if sc:
                rif.update((int(sc[0]), int(sc[1])))
        rif = np.array(sorted(i for i in rif if i < len(base)), dtype=np.int64)
        neutra = coordinate(o.data).copy()
        forme = {}
        for n in nomi_chiavi:
            d = delta_corpo.get(n)
            if d is None or rif.size == 0 or float(np.abs(d[rif]).max()) < 1e-6:
                continue
            kbs[n].value = 1.0
            try:
                mp.ClothesService.fit_clothes_to_human(o, basemesh, mh, set_parent=False)
                forme[n] = coordinate(o.data).copy()
            except Exception as e:
                errore("fit di %s con %s" % (o.name, n), e)
            kbs[n].value = 0.0
        # rimette la forma neutra e crea le shape key
        o.data.vertices.foreach_set("co", neutra.reshape(-1))
        o.data.update()
        if forme:
            o.shape_key_add(name="Basis", from_mix=False)
            for n, co in forme.items():
                if float(np.abs(co - neutra).max()) < 1e-6:
                    continue
                sk = o.shape_key_add(name=n, from_mix=False)
                sk.data.foreach_set("co", co.reshape(-1))
                sk.value = 0.0
        risultato[o.name] = sorted(forme.keys())
        log("  %s (%s): %d shape key" % (o.name, t, len(forme)))
    return risultato


def pulisci_corpo(mp, basemesh, tieni_corpo):
    """Cancella davvero la geometria di aiuto e (se richiesto) il corpo sotto i vestiti; toglie MASK e SUBSURF."""
    me = basemesh.data
    nomi_gruppi = {g.index: g.name for g in basemesh.vertex_groups}
    da_nascondere = set()
    body_idx = None
    for g in basemesh.vertex_groups:
        if g.name == "body":
            body_idx = g.index
    for mod in basemesh.modifiers:
        if mod.type == "MASK" and mod.invert_vertex_group and mod.vertex_group and not tieni_corpo:
            da_nascondere.add(mod.vertex_group)
    via = []
    for v in me.vertices:
        gruppi = [nomi_gruppi.get(g.group) for g in v.groups if g.weight > 0.0]
        if body_idx is not None and not any(g.group == body_idx for g in v.groups):
            via.append(v.index)
        elif da_nascondere and any(g in da_nascondere for g in gruppi):
            via.append(v.index)
    log("  vertici da togliere dal corpo:", len(via), "su", len(me.vertices), "(sotto i vestiti: %s)" % sorted(da_nascondere))
    if via:
        attiva(basemesh)
        basemesh.active_shape_key_index = 0
        bpy.ops.object.mode_set(mode="EDIT")
        bm = bmesh.from_edit_mesh(me)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[i] for i in via], context="VERTS")
        bmesh.update_edit_mesh(me)
        bpy.ops.object.mode_set(mode="OBJECT")
    for o in oggetti_del_personaggio(basemesh.parent, basemesh):
        if o.type != "MESH":
            continue
        for mod in list(o.modifiers):
            if mod.type in ("MASK", "SUBSURF"):
                o.modifiers.remove(mod)


def esporta_fbx(rig, basemesh, percorso):
    oggetti = oggetti_del_personaggio(rig, basemesh)
    for x in bpy.context.selected_objects:
        x.select_set(False)
    for o in oggetti:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = rig or basemesh
    if not hasattr(bpy.ops.export_scene, "fbx"):
        import addon_utils  # type: ignore
        addon_utils.enable("io_scene_fbx", default_set=True)
    bpy.ops.export_scene.fbx(
        filepath=percorso, use_selection=True, object_types={"ARMATURE", "MESH"},
        use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=False,
        add_leaf_bones=False, primary_bone_axis="Y", secondary_bone_axis="X",
        use_armature_deform_only=False, armature_nodetype="NULL",
        bake_anim=False, path_mode="COPY", embed_textures=False,
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z", axis_up="Y")
    log("  FBX:", percorso, "(%d KB)" % (os.path.getsize(percorso) // 1024))


# ----------------------------------------------------------------------------------------------------------------
# Anteprima (EEVEE, piccola)
# ----------------------------------------------------------------------------------------------------------------
def imposta_motore(scena):
    for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH"):
        try:
            scena.render.engine = e
            log("  motore anteprima:", e)
            break
        except Exception:
            continue
    try:
        scena.eevee.taa_render_samples = 16
    except Exception:
        pass


def anteprima(rig, basemesh, percorso_png, rnd):
    scena = bpy.context.scene
    imposta_motore(scena)
    W, H = 320, 480
    scena.render.resolution_x, scena.render.resolution_y = W, H
    scena.render.resolution_percentage = 100
    scena.render.image_settings.file_format = "PNG"
    try:
        scena.view_settings.view_transform = "AgX"
    except Exception:
        pass
    mondo = bpy.data.worlds.get("npc_mondo") or bpy.data.worlds.new("npc_mondo")
    scena.world = mondo
    try:
        mondo.use_nodes = True
        bg = mondo.node_tree.nodes.get("Background")
        bg.inputs[0].default_value = (0.32, 0.32, 0.33, 1.0)
        bg.inputs[1].default_value = 0.6
    except Exception:
        mondo.color = (0.32, 0.32, 0.33)
    from mathutils import Vector  # type: ignore
    # altezza e testa
    attiva(basemesh)
    zs =[(basemesh.matrix_world @ v.co).z for v in basemesh.data.vertices]
    alto, basso = max(zs), min(zs)
    testa = Vector((0.0, 0.0, alto - 0.12))
    if rig is not None and "head" in rig.data.bones:
        b = rig.data.bones["head"]
        testa = rig.matrix_world @ ((b.head_local + b.tail_local) * 0.5)
    luci = []
    for nome, energia, rot in (("chiave", 3.0, (0.9, 0.0, 0.6)), ("riempi", 1.0, (1.1, 0.0, -2.2))):
        ld = bpy.data.lights.new("npc_" + nome, "SUN")
        ld.energy = energia
        lo = bpy.data.objects.new("npc_" + nome, ld)
        lo.rotation_euler = rot
        scena.collection.objects.link(lo)
        luci.append(lo)
    cd = bpy.data.cameras.new("npc_cam")
    cam = bpy.data.objects.new("npc_cam", cd)
    scena.collection.objects.link(cam)
    scena.camera = cam

    def punta(oggetto, bersaglio):
        d = bersaglio - oggetto.location
        oggetto.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

    # MPFB: il personaggio guarda verso -Y (da verificare: se l'anteprima mostra la nuca, girare di 180 gradi)
    viste = []
    centro = Vector((0.0, 0.0, (alto + basso) * 0.5))
    alt_c = alto - basso
    for nome, ang, fuoco, bersaglio, dist in (
            ("corpo_fronte", 0.0, 50.0, centro, alt_c * 1.9),
            ("corpo_34", 40.0, 50.0, centro, alt_c * 1.9),
            ("testa_34", 35.0, 85.0, testa, 0.75),
            ("testa_morph", 0.0, 85.0, testa, 0.7)):
        a = math.radians(ang)
        cam.location = bersaglio + Vector((math.sin(a) * dist, -math.cos(a) * dist, 0.02 * dist))
        cd.lens = fuoco
        punta(cam, bersaglio)
        valori = {}
        if nome == "testa_morph":
            valori = morph_a_caso(rnd)
            applica_valori(rig, basemesh, valori)
        f = percorso_png[:-4] + "_" + nome + ".png"
        scena.render.filepath = f
        bpy.ops.render.render(write_still=True)
        if valori:
            applica_valori(rig, basemesh, {k: 0.0 for k in valori})
        viste.append(f)
    componi(viste, percorso_png, W, H)
    for f in viste:
        try:
            os.remove(f)
        except Exception:
            pass
    for o in luci + [cam]:
        bpy.data.objects.remove(o, do_unlink=True)
    log("  anteprima:", percorso_png)


def morph_a_caso(rnd):
    valori = {}
    for (nome, cat, neg, pos, sym, (mn, mx)) in MORPH:
        t = (rnd.random() + rnd.random() + rnd.random()) / 3.0  # campana tra 0 e 1
        w = mn + (mx - mn) * t
        if w < 0 and neg is not None:
            valori[nome + "_neg"] = -w
        elif w > 0:
            valori[nome + "_pos"] = w
    return valori


def applica_valori(rig, basemesh, valori):
    for o in oggetti_del_personaggio(rig, basemesh):
        if o.type == "MESH" and o.data.shape_keys:
            kbs = o.data.shape_keys.key_blocks
            for k, v in valori.items():
                if k in kbs:
                    kbs[k].value = v


def componi(file_viste, uscita, W, H):
    """Mette le 4 viste in una griglia 2x2 (in Blender le righe dei pixel vanno dal basso verso l'alto)."""
    tela = np.zeros((H * 2, W * 2, 4), dtype=np.float32)
    posti = [(1, 0), (1, 1), (0, 0), (0, 1)]  # (riga dal basso, colonna): le prime due viste in alto
    for f, (riga, col) in zip(file_viste, posti):
        if not os.path.isfile(f):
            continue
        im = bpy.data.images.load(f)
        if im.size[0] != W or im.size[1] != H:
            bpy.data.images.remove(im)
            continue
        px = np.empty(W * H * 4, dtype=np.float32)
        im.pixels.foreach_get(px)
        tela[riga * H:(riga + 1) * H, col * W:(col + 1) * W] = px.reshape(H, W, 4)
        bpy.data.images.remove(im)
    out = bpy.data.images.new("npc_anteprima", W * 2, H * 2, alpha=False)
    out.pixels.foreach_set(tela.reshape(-1))
    out.filepath_raw = uscita
    out.file_format = "PNG"
    out.save()
    bpy.data.images.remove(out)


# ----------------------------------------------------------------------------------------------------------------
# Pulizia della memoria tra un umano e l'altro
# ----------------------------------------------------------------------------------------------------------------
def svuota_scena():
    try:
        if bpy.context.object and bpy.context.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
    except Exception:
        pass
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials, bpy.data.images, bpy.data.node_groups,
                 bpy.data.cameras, bpy.data.lights, bpy.data.worlds, bpy.data.textures, bpy.data.actions,
                 bpy.data.shape_keys if hasattr(bpy.data, "shape_keys") else []):
        for b in list(coll):
            try:
                if b.users == 0:
                    coll.remove(b)
            except Exception:
                pass
    for _ in range(3):
        try:
            bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
        except Exception:
            break
    gc.collect()


# ----------------------------------------------------------------------------------------------------------------
# Un tipo di corpo
# ----------------------------------------------------------------------------------------------------------------
def genera_tipo(mp, tipo, asset, idx_target, a):
    nome = tipo["nome"]
    rnd = random.Random(tipo["seme"] * 31 + 7)
    log("=== %s: %s, %d anni, fenotipo %s" % (nome, "uomo" if tipo["sesso"] == "m" else "donna", tipo["anni"],
                                            json.dumps(tipo["fenotipo"])))
    info, scelti = costruisci_info(mp, tipo, asset, rnd, a["clothes"])
    log("  asset:", json.dumps(scelti, ensure_ascii=False))
    impost = mp.HumanService.get_default_deserialization_settings()
    impost["subdiv_levels"] = 0
    impost["load_clothes"] = a["clothes"]
    impost["override_rig"] = "PRESET"
    impost["override_skin_model"] = "PRESET"
    impost["material_instances"] = "NEVER"
    basemesh = mp.HumanService.deserialize_from_dict(info, impost)
    rig = basemesh.parent
    if rig is None or rig.type != "ARMATURE":
        log("  ATTENZIONE: nessuno scheletro: provo add_builtin_rig")
        rig = mp.HumanService.add_builtin_rig(basemesh, "game_engine", import_weights=True)
    log("  umano creato, RAM %d MB" % ram_mb())
    create, mancanti = aggiungi_chiavi_viso(mp, basemesh, idx_target)
    parti = trasferisci_chiavi_alle_parti(mp, basemesh, rig, create)
    pulisci_corpo(mp, basemesh, a["tieni_corpo"])
    # nomi per Unreal: l'oggetto armatura si chiama "Armature" cosi' UE non aggiunge un osso radice in piu'
    rig.name = "Armature"
    basemesh.name = "SK_%s_Corpo" % nome
    os.makedirs(a["out"], exist_ok=True)
    fbx = os.path.join(a["out"], "SK_%s.fbx" % nome)
    esporta_fbx(rig, basemesh, fbx)
    png = os.path.join(a["out"], "SK_%s_anteprima.png" % nome)
    if a["render"]:
        try:
            anteprima(rig, basemesh, png, rnd)
        except Exception as e:
            errore("anteprima di " + nome, e)
            png = None
    else:
        png = None
    if a["keep_blend"]:
        try:
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a["out"], "SK_%s.blend" % nome), copy=True)
        except Exception as e:
            errore("salvataggio .blend", e)
    # JSON
    chiavi = []
    for m in MORPH:
        for (nome_sk, polo, files, rng) in chiavi_del_morph(m):
            if nome_sk not in create:
                continue
            chiavi.append({"nome": nome_sk, "morph": m[0], "polo": polo, "categoria": m[1], "target": files,
                           "min": rng[0], "max": rng[1],
                           "parti": sorted(k for k, v in parti.items() if nome_sk in v)})
    dati = {
        "nome": nome, "seme": tipo["seme"], "sesso": tipo["sesso"], "anni": tipo["anni"],
        "fenotipo": tipo["fenotipo"], "asset": scelti, "scheletro": "game_engine (radice 'Root')",
        "fbx": fbx, "anteprima": png,
        "morph": [{"nome": m[0], "categoria": m[1], "neg": (m[0] + "_neg") if m[2] else None, "pos": m[0] + "_pos",
                   "intervallo": list(m[5]), "simmetrico": m[4]} for m in MORPH],
        "shape_key": chiavi, "mancanti": mancanti,
        "oggetti": [o.name for o in oggetti_del_personaggio(rig, basemesh)],
        "licenza": "corpo, target e asset di sistema MakeHuman: CC0 (controllare i pacchetti in Docs/CREDITI_ASSET.txt)",
    }
    with open(os.path.join(a["out"], "SK_%s.json" % nome), "w", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False, indent=1)
    log("  JSON scritto; RAM %d MB" % ram_mb())
    return dati


# ----------------------------------------------------------------------------------------------------------------
# Principale
# ----------------------------------------------------------------------------------------------------------------
def prova_a_secco(a):
    log("MODALITA' PROVA (--dry-run): nessuna installazione, nessun file scritto")
    log("zip MPFB:", a["mpfb_zip"], "presente" if os.path.isfile(a["mpfb_zip"]) else "ASSENTE")
    nome = None
    if HA_BPY:
        try:
            nome = trova_modulo_mpfb()
        except Exception as e:
            errore("ricerca modulo MPFB", e)
    log("MPFB gia' installato:", nome or "no (verrebbe installato nel repository user_default)")
    log("cartella dati MPFB prevista:", a["data_dir"], "(i pacchetti in", os.path.join(a["data_dir"], "data") + ")")
    for n, p in trova_pacchetti(a["packs_dir"]):
        if p is None:
            log("  pacchetto", n, ": assente")
        else:
            m = zip_valido(p)
            log("  pacchetto", os.path.basename(p), ":", "ok, verrebbe installato" if not m else m)
    idx = {}
    if os.path.isfile(a["mpfb_zip"]) and not zip_valido(a["mpfb_zip"]):
        idx = indice_target_da_zip(a["mpfb_zip"])
    log("target nel pacchetto MPFB:", len(idx))
    if idx:
        manc = verifica_morph(idx)
        log("morph:", len(MORPH), "-> shape key:", sum(len(chiavi_del_morph(m)) for m in MORPH),
            "| target mancanti:", manc if manc else "nessuno")
    for i in range(a["count"]):
        t = genera_fenotipo(i, a["seed"] + i * 7919)
        log("  tipo %d: %s, %s, %d anni -> %s" % (i + 1, t["nome"], t["sesso"], t["anni"], json.dumps(t["fenotipo"])))
        log("     esporterebbe", os.path.join(a["out"], "SK_%s.fbx" % t["nome"]), "+ .json + _anteprima.png")


def principale():
    a = leggi_argomenti()
    log("avvio npc_genera:", json.dumps(a))
    if a["dry_run"]:
        prova_a_secco(a)
        return 0
    if np is None:
        log("ERRORE: numpy non disponibile")
        return 1
    if not HA_BPY:
        log("ERRORE: senza --dry-run va lanciato dentro Blender")
        return 1
    try:
        nome_mod = installa_e_abilita_mpfb(a["mpfb_zip"])
        mp = Mpfb(nome_mod)
        user_data = imposta_cartella_dati(mp, a["data_dir"])
    except Exception as e:
        errore("installazione/avvio di MPFB", e)
        return 1
    installati = installa_pacchetti(a["packs_dir"], user_data, a["data_dir"])
    try:
        mp.AssetService.update_all_asset_lists()
    except Exception as e:
        errore("update_all_asset_lists (non grave)", e)
    if a["solo_installa"]:
        log("solo installazione: fatto. Pacchetti:", installati)
        return 0
    if "makehuman_system_assets_cc0.zip" not in installati and "makehuman_system_assets.zip" not in installati:
        log("ATTENZIONE: asset di sistema non installati: niente pelle/occhi/sopracciglia/capelli (solo il corpo)")
    try:
        idx = indice_target_da_cartella(mp.LocationService.get_mpfb_data("targets"))
    except Exception as e:
        errore("indice dei target", e)
        return 1
    manc = verifica_morph(idx)
    log("target trovati:", len(idx), "| mancanti per i nostri morph:", manc if manc else "nessuno")
    asset = {
        "skins": elenca_asset(mp, "skins", "mhmat"),
        "eyes": elenca_asset(mp, "eyes", "mhclo"),
        "eyebrows": elenca_asset(mp, "eyebrows", "mhclo"),
        "eyelashes": elenca_asset(mp, "eyelashes", "mhclo"),
        "teeth": elenca_asset(mp, "teeth", "mhclo"),
        "tongue": elenca_asset(mp, "tongue", "mhclo"),
        "hair": elenca_asset(mp, "hair", "mhclo"),
        "clothes": elenca_asset(mp, "clothes", "mhclo"),
    }
    for k, v in asset.items():
        log("asset %-9s %3d  %s" % (k, len(v), ", ".join(x["nome"] for x in v[:12]) + (" ..." if len(v) > 12 else "")))
    os.makedirs(a["out"], exist_ok=True)
    indice = []
    errori = 0
    for i in range(a["count"]):
        tipo = genera_fenotipo(i, a["seed"] + i * 7919)
        try:
            svuota_scena()
            d = genera_tipo(mp, tipo, asset, idx, a)
            indice.append({"nome": d["nome"], "fbx": d["fbx"], "json": os.path.join(a["out"], "SK_%s.json" % d["nome"]),
                           "anteprima": d["anteprima"], "sesso": d["sesso"], "anni": d["anni"]})
        except Exception as e:
            errori += 1
            errore("tipo " + tipo["nome"], e)
        finally:
            svuota_scena()
            log("  dopo la pulizia: RAM %d MB" % ram_mb())
    with open(os.path.join(a["out"], "npc_indice.json"), "w", encoding="utf-8") as f:
        json.dump({"seme": a["seed"], "tipi": indice, "errori": errori}, f, ensure_ascii=False, indent=1)
    log("FINE: %d tipi esportati, %d errori, uscita in %s" % (len(indice), errori, a["out"]))
    return 0 if errori == 0 else 2


if __name__ == "__main__":
    codice = 1
    try:
        codice = principale()
    except Exception as e:
        errore("errore non previsto", e)
        codice = 1
    if HA_BPY and bpy.app.background:
        sys.exit(codice)
