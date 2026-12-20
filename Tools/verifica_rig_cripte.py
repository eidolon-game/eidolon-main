"""Inventario statico delle Cripte (Python 3.10+, senza Unreal, sola lettura).

python -B Tools/verifica_rig_cripte.py --progetto . --content Content
--json per la prova completa. --strict restituisce 1 per lacune o riusi del corpo.
Esito 2 per input non valido. Le proposte non intervengono nella scelta del gioco.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import struct
import sys

MAGIA = bytes.fromhex("c1832a9e")
LIMITE = 128 * 1024
MIMIC = "Eidolon/Vivi/Mimic/SK_Mimic"
MORSO = "Eidolon/Vivi/Mimic/A_Mimic_Morso"
FONTI = ("GolaGameMode", "GolaFoe", "GolaChest", "GolaAssetReali", "GolaBossVita")
# Proposte di silhouette da valutare. Non sono associazioni attive né rig intercambiabili.
PROPOSTE = {
    "Ghoul": "Eidolon/FirstDescent/Rig/SK_CrawlerStrike",
    "Ghoul Anziano": "LaGola/NPC/Umani/SK_Umano_03_UomoAnziano",
    "Soldato di Aurenne": "NPC_Capitano_Dorn",
    "Hobgoblin": "Goblin", "Re dei Goblin": "Goblin",
    "Capitano d'Ossa": "Scheletro_Sale", "Capobranco": "Barghest",
    "Ratto Madre": "Ratto_Sale",
    "Annis Faccia Blu": "LaGola/NPC/Umani/SK_Umano_04_DonnaAnziana",
    "Annis dalle Mille Dita": "NPC_Vedova_Irma",
    "Gashadokuro": "Scheletro_Sale", "Re delle Ossa Cave": "Scheletro_Sale",
}


def stringa(testo):
    b = testo.encode("ascii") + b"\0"
    return struct.pack("<I", len(b)) + b


def riferimento(dati):
    """Tag Skeleton dell'Asset Registry, non il primo nome somigliante nel file."""
    tag = stringa("Skeleton")
    for m in re.finditer(re.escape(tag), dati):
        i = m.end()
        if i + 4 > len(dati):
            continue
        n = struct.unpack_from("<I", dati, i)[0]
        if not 1 <= n <= 2048 or i + 4 + n > len(dati):
            continue
        valore = dati[i + 4:i + 4 + n]
        ref = re.fullmatch(rb"/Script/Engine\.Skeleton'/Game/([\w/-]+)\.([\w-]+)'\x00", valore)
        if ref and ref[1].split(b"/")[-1] == ref[2]:
            return ref[1].decode("ascii")
    return None


class Archivio:
    def __init__(self, content):
        self.root = content.resolve(strict=True)
        if not self.root.is_dir() or not (self.root / "LaGola").is_dir():
            raise ValueError("Indicare Content con la sottocartella LaGola")
        self.prove = {}

    def controlla(self, nome, classe):
        if nome in self.prove:
            return self.prove[nome]
        if not re.fullmatch(r"[\w-]+(?:/[\w-]+)*", nome):
            raise ValueError("Percorso di pacchetto non valido")
        file = (self.root / (nome + ".uasset")).resolve()
        if not file.is_relative_to(self.root):
            raise ValueError("Pacchetto esterno a Content")
        p = self.prove[nome] = {"classe_attesa": classe, "stato": "assente"}
        try:
            with file.open("rb") as f:
                dati = f.read(LIMITE)
                p["byte"] = f.seek(0, 2)
                if p["byte"] >= 8:
                    f.seek(-4, 2)
                coda = f.read(4)
        except FileNotFoundError:
            return p
        p["sha256_prefisso"] = hashlib.sha256(dati).hexdigest()
        firma = stringa(file.stem) + stringa("/Script/Engine." + classe)
        if dati.startswith(b"version https://git-lfs.github.com/spec/"):
            p["stato"] = "puntatore LFS"
        elif not dati.startswith(MAGIA) or coda != MAGIA:
            p["stato"] = "firma o coda UE non valida"
        elif firma not in dati:
            p["stato"] = "oggetto e classe non confermati"
        elif classe in ("SkeletalMesh", "AnimSequence"):
            osso = p["scheletro"] = riferimento(dati)
            if not osso:
                p["stato"] = "riferimento scheletro non confermato"
            elif self.controlla(osso, "Skeleton").get("classe_attesa") != "Skeleton":
                p["stato"] = "riferimento circolare"
            elif self.prove[osso]["stato"] != "ok":
                p["stato"] = "scheletro non confermato"
            else:
                p["stato"] = "ok"
        else:
            p["stato"] = "ok"
        return p


def tabella(cpp, funzione):
    blocco = cpp.split(" " + funzione + "(const FString& Name)", 1)[-1]
    m = re.search(r"static const TMap<FString, FString> M\s*=\s*\{(.*?)\};", blocco, re.S)
    if not m or blocco == cpp:
        raise ValueError(f"Tabella {funzione} non riconosciuta")
    return dict(re.findall(r'\{\s*TEXT\("([^"]+)"\),\s*TEXT\("([^"]+)"\)\s*\}', m[1]))


def catalogo(game, chest):
    # Legge il formato di BuildDB. Una riga non riconosciuta non deve sparire dal rapporto.
    righe = []
    mob = re.compile(r'Mob\(TEXT\("([^"]+)"\),\s*EGolaFam::\w+,\s*(\d+),\s*(\d+),'
                     r'(?:[^,]+,){4}\s*([\d.]+)f?\s*,\s*(?:\w+\([^)]*\)|[^,]+),\s*(\d+),')
    boss = re.compile(r'Boss\(TEXT\("([^"]+)"\),\s*TEXT\("([^"]+)"\),\s*(\d+),\s*(true|false),')
    for num, riga in enumerate(game.splitlines(), 1):
        riga = re.sub(r"/\*.*?\*/", "", riga).strip()
        if not riga.startswith(("Mobs.Add(", "Boss(")):
            continue
        b, m = boss.match(riga), mob.search(riga)
        if not m or (riga.startswith("Boss(") and not b):
            raise ValueError(f"Formato BuildDB da aggiornare alla riga {num}")
        nome, minimo, massimo, scala, forma = m.groups()
        if b and not 1 <= int(b[3]) <= 10:
            continue
        if not b and (int(minimo) > 10 or int(massimo) < 1):
            continue
        voce = dict(nome=nome, base=nome, fonte=f"GolaGameMode.cpp:{num}",
                    piani=[max(1, int(minimo)), min(10, int(massimo))],
                    scala=float(scala), forma=int(forma), tipo="nemico")
        if b:
            voce.update(tipo="miniboss" if b[4] == "true" else "boss", tana=int(b[3]))
            righe.append(voce)
            voce = dict(voce, nome=b[2], scala=round(voce["scala"] * 1.25, 4),
                        tipo=voce["tipo"] + " evoluto")
        righe.append(voce)
    nomi = {v["nome"] for v in righe}
    tipi = Counter(v["tipo"] for v in righe)
    if (tipi["nemico"] < 14 or tipi["boss"] < 1 or tipi["miniboss"] < 1
            or len(nomi) != len(righe)):
        raise ValueError("Catalogo incompleto o duplicato")
    r = next((i for i, t in enumerate(chest.splitlines(), 1) if 'M.Name = TEXT("Mimic")' in t), None)
    if not r:
        raise ValueError("Mimic della cassa non riconosciuto")
    righe.append(dict(nome="Mimic", base="Mimic", fonte=f"GolaChest.cpp:{r}",
                      piani=[1, 10], tipo="cassa", scala=1., forma=0))
    return righe


def percorso(nome, radice="Creatures"):
    return f"LaGola/{radice}/{nome}/SK_{nome}"


def risolvi(voce, rig, statici, archivio, rattivecchi=False):
    nome, base = voce["nome"], voce["base"]

    def codice(n):
        return rig.get(n, n.replace(" ", "_").replace("'", "").replace("-", "_"))

    tentativi = []
    if "Ratto" in base and not rattivecchi:
        for suffisso in ("_2k", "_2k_Unito", "", "_a", "_a_LOD0"):
            tentativi.append(("ratto procedurale", "LaGola/PH/street_rat/street_rat_2k/"
                               "StaticMeshes/street_rat" + suffisso))
    if nome == "Mimic":
        tentativi.append(("rig Mimic", MIMIC))
    for ident in dict.fromkeys((codice(nome), codice(base))):
        for cartella in ("Nemici", "Creatures"):
            ramo = "rig" if ident == codice(nome) else "rig base"
            tentativi.append((ramo, percorso(ident, cartella)))
    if nome in statici:
        tentativi.append(("statico", "LaGola/Meshes/SM_" + statici[nome]))

    voce.update(codice=codice(nome), catena=[], corpo=None, scheletro=None,
                esito="primitive", avvisi=[])
    for ramo, pacco in tentativi:
        classe = "SkeletalMesh" if ramo.startswith("rig") else "StaticMesh"
        p = archivio.controlla(pacco, classe)
        stato = p["stato"]
        if pacco == MIMIC and stato == "ok":
            morso = archivio.controlla(MORSO, "AnimSequence")
            if morso["stato"] != "ok" or morso["scheletro"] != p["scheletro"]:
                stato = "prerequisito Mimic non confermato"
        voce["catena"].append([ramo, pacco, stato])
        if voce["corpo"] is not None:
            continue
        if stato == "ok":
            voce.update(corpo=pacco, scheletro=p.get("scheletro"), esito=ramo)
        elif stato != "assente":
            voce["avvisi"].append(f"{pacco} - {stato}, scelta incerta")
    if voce["esito"] == "primitive":
        voce["corpo"] = f"Cilindro e sfera (forma {voce['forma']})"
    if not voce["scheletro"]:
        voce["avvisi"].append("senza rig confermato nel percorso selezionato")
    if voce["esito"] == "rig base":
        voce["avvisi"].append("evoluzione sul corpo base")
    if voce["esito"] == "rig Mimic":
        voce["condizione"] = "Durata e compressione del morso da verificare in Unreal"
    if voce["tipo"] == "miniboss evoluto":
        voce["condizione"] = "Voce di catalogo, BossApplicaStadi esclude i miniboss"
    return voce


def riepiloga(voci, archivio):
    gruppi = defaultdict(list)
    for v in voci:
        gruppi[v["corpo"]].append(v["nome"])
    condivisi = {k: g for k, g in gruppi.items() if len(g) > 1}
    for v in voci:
        if v["corpo"] in condivisi:
            v["avvisi"].append("sagoma condivisa")
        alt = PROPOSTE.get(v["nome"])
        if alt and v["avvisi"]:
            nome = alt if "/" in alt else percorso(alt)
            p = archivio.controlla(nome, "SkeletalMesh")
            if p["stato"] == "ok" and nome != v["corpo"]:
                v["proposta"] = dict(corpo=nome, scheletro=p["scheletro"],
                                     gia_usato_da=gruppi.get(nome, []))
    ipotesi = defaultdict(list)
    for v in voci:
        ipotesi[v.get("proposta", v)["corpo"]].append(v["nome"])
    return dict(conteggi=dict(Counter(v["esito"] for v in voci)), condivisi=condivisi,
                condivisi_con_proposte={k: g for k, g in ipotesi.items() if len(g) > 1},
                con_avvisi=sum(bool(v["avvisi"]) for v in voci), creature=voci,
                pacchetti=archivio.prove)


def verifica(progetto, content, rattivecchi=False):
    arch = Archivio(content)
    sorgenti = {k: (progetto / "Source/LaGola" / (k + ".cpp")).read_bytes() for k in FONTI}
    testi = {k: dati.decode("utf-8-sig") for k, dati in sorgenti.items()}
    foe = testi["GolaFoe"]
    # La simulazione di Build è circoscritta a queste regole del gameplay.
    controlli = {
        "GolaFoe": ["/Game/LaGola/Meshes/SM_%s", "/Game/" + MIMIC, "/Game/" + MORSO,
                    'GolaMeshPH(TEXT("street_rat"))',
                    "/Game/LaGola/Nemici/%s/SK_%s", "/Game/LaGola/Creatures/%s/SK_%s",
                    "GfCaricaMimic()", "else SKf = LoadSK(CreatureAsset)",
                    "CreatureAsset = CreatureFor(Def.Name); SKf = LoadSK(CreatureAsset)",
                    "Def.Scale *= 1.25f; Build()"],
        "GolaGameMode": ["if (!D.bMini) BossApplicaStadi"],
        "GolaAssetReali": ['TEXT("_2k"), TEXT("_2k_Unito"), TEXT(""), TEXT("_a"), TEXT("_a_LOD0")'],
        "GolaBossVita": ["F->Evolve(GM->Bosses[Br.Index])"],
    }
    for file, sequenza in controlli.items():
        pos = -1
        for token in sequenza:
            pos = testi[file].find(token, pos + 1)
            if pos < 0:
                raise ValueError(f"Regola da ricontrollare in {file}.cpp - {token}")
    rig, statici = tabella(foe, "CreatureFor"), tabella(foe, "MeshFor")
    voci = catalogo(testi["GolaGameMode"], testi["GolaChest"])
    for v in voci:
        risolvi(v, rig, statici, arch, rattivecchi)
    return dict(rattivecchi=rattivecchi, limite_prefisso=LIMITE,
                fonti_sha256={k + ".cpp": hashlib.sha256(d).hexdigest() for k, d in sorgenti.items()},
                **riepiloga(voci, arch))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--progetto", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--content", type=Path, required=True)
    parser.add_argument("--rattivecchi", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    try:
        esito = verifica(args.progetto, args.content, args.rattivecchi)
    except (OSError, ValueError) as err:
        parser.error(str(err))
    if args.json:
        print(json.dumps(esito, indent=2, sort_keys=True))
    else:
        print("Stima da pacchetti locali. Proposte non attive. Percorsi relativi a Content.")
        for v in esito["creature"]:
            print(v["nome"], v["esito"], v["corpo"], v["scheletro"] or "-", sep=" | ")
            for a in v["avvisi"]:
                print("  !", a)
            if "condizione" in v:
                print("  ?", v["condizione"])
            if "proposta" in v:
                print("  Proposta", v["proposta"]["corpo"])
        print("Riepilogo", esito["conteggi"], "con avvisi", esito["con_avvisi"])
    return int(args.strict and esito["con_avvisi"] > 0)


if __name__ == "__main__":
    sys.exit(main())
