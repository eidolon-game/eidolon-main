"""Inventario FBX e pacchetti di GolaFoe, senza Unreal. Python 3.10+."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import struct
import sys


def indice(path):
    """Segue gli offset FBX fino a Takes, senza leggere geometrie o curve."""
    with path.open("rb") as f:
        size = path.stat().st_size
        if f.read(23) != b"Kaydara FBX Binary  \0\x1a\0":
            raise ValueError("firma FBX binaria assente")
        versione, = struct.unpack("<I", f.read(4))
        header = struct.Struct("<QQQB" if versione >= 7500 else "<IIIB")

        def nodi(fine):
            while f.tell() + header.size <= fine:
                end, _, lung, k = header.unpack(f.read(header.size))
                if not end:
                    break
                tag = f.read(k)
                if end < f.tell() + lung or end > fine:
                    raise ValueError("offset FBX fuori nodo")
                yield tag, end, lung
                f.seek(end)

        for nome, fine, lung in nodi(size):
            if nome != b"Takes":
                continue
            f.seek(lung, 1)
            clip = []
            for chiave, _, n in nodi(fine):
                if chiave != b"Take":
                    continue
                if n < 6 or n > 1024 or f.read(1) != b"S" or struct.unpack("<I", f.read(4))[0] != n-5:
                    raise ValueError("nome Take non valido")
                azione = f.read(n-5).decode("utf-8").split("|")[-1]
                if not re.fullmatch(r"[A-Za-z0-9_]+", azione) or azione in clip:
                    raise ValueError("Take ambiguo o duplicato")
                clip.append(azione)
            if clip:
                return sorted(clip)
    raise ValueError("indice Takes assente o vuoto")


def catalogo(progetto, raw, vr):
    src = progetto / "Source" / "LaGola"
    foe = (src / "GolaFoe.cpp").read_text(encoding="utf-8-sig")
    game = (src / "GolaGameMode.cpp").read_text(encoding="utf-8-sig")
    rig, statici = vr.tabella(foe, "CreatureFor"), vr.tabella(foe, "MeshFor")
    if foe.index("/Game/LaGola/Nemici/%s/SK_") > foe.index("/Game/LaGola/Creatures/%s/SK_"):
        raise ValueError("Precedenza cambiata in GolaFoe")
    def risorsa(nome):
        return rig.get(nome, nome.replace(" ", "_").replace("'", "").replace("-", "_"))

    nomi = defaultdict(set)
    for nome, ident in rig.items():
        nomi[ident].add(nome)
    blocco = foe.split("static FString CreatureFor(", 1)[1].split("static const TMap", 1)[0]
    for nome, ident in re.findall(r'TEXT\("([^"]+)"\)\)\s*return TEXT\("([^"]+)"\)', blocco):
        nomi[ident].add(nome)
        rig[nome] = ident
    velluto = (src / "GolaVelluto.cpp").read_text(encoding="utf-8-sig")
    titoli = re.findall(r'\{\s*TEXT\("([^"]*Regina[^"]*)"\),\s*FLinearColor', velluto)
    if 'Def.Name == TEXT("Regina delle Succubi")' not in foe or 'CreatureAsset = CreatureFor(BossName)' not in foe:
        raise ValueError("Verificare il modello delle regine in GolaFoe")
    for nome, ident in re.findall(r'\{\s*TEXT\("([^"]+)"\),\s*TEXT\("([^"]+)"\)\s*\}', blocco):
        titolo, = [t for t in titoli if t.startswith(nome)]
        nomi[ident].add(titolo)
        rig[titolo] = ident
    for ident in raw:
        if ident.startswith("Cortigiana_") and "Cortigiana_" in blocco:
            nomi[ident].add(ident.replace("_", " ", 1))
    for ident in ("Pesta_Scopa", "Pesta_Rastrello"):
        if f'TEXT("{ident}")' in foe:
            nomi[ident].add("Pesta")
    boss = []
    for riga, testo in enumerate(game.splitlines(), 1):
        s = testo.strip()
        if s.startswith("Mobs.Add("):
            mob = re.search(r'Mob\(TEXT\("([^"]+)"\)', s)
            if not mob:
                raise ValueError(f"Nemico non riconosciuto alla riga {riga}")
            if mob[1] != "Pesta":
                nomi[risorsa(mob[1])].add(mob[1])
        if not s.startswith("Boss("):
            continue
        b = re.match(r'Boss\(TEXT\("([^"]+)"\),\s*TEXT\("([^"]+)"\),\s*(\d+),\s*(true|false),\s*Mob\(TEXT\("([^"]+)"\)', s)
        if not b:
            raise ValueError(f"Boss non riconosciuto alla riga {riga}")
        for nome, tipo in [(b[5], "base"), (b[2], "evoluto")]:
            nomi[risorsa(nome)].add(nome)
            boss.append(dict(nome=nome, titolo=b[1], base=b[5], piano=int(b[3]), fonte=riga,
                             tipo=("miniboss" if b[4] == "true" else "boss") + " " + tipo, forma="?"))
    if not boss or rig.get("Abel") != "Camazotz_di_Xibalba":
        raise ValueError("Rivedere i riferimenti di trama")
    return nomi, boss, rig, statici


def pacchetto(arch, vr, ident, clip, necessari):
    prove = []
    for ramo in ("Nemici", "Creatures"):
        path = vr.percorso(ident, ramo)
        p = arch.controlla(path, "SkeletalMesh")
        prove.append([path, p["stato"]])
        if p["stato"] == "assente":
            continue
        rig = p.get("scheletro")
        problemi = {}
        if p["stato"] == "ok":
            for azione in sorted(set(clip) | necessari):
                a = arch.controlla(path.rsplit("/", 1)[0] + f"/A_{ident}_{azione}", "AnimSequence")
                if a["stato"] != "ok":
                    problemi[azione] = a["stato"]
                elif a["scheletro"] != rig:
                    problemi[azione] = "scheletro diverso"
        stato = ("incerto" if p["stato"] != "ok" else "parziale" if necessari.intersection(problemi)
                 else "ruoli_ok" if problemi or not clip else "completo")
        return dict(stato=stato, prove=prove, ramo=ramo, scheletro=rig, lacune=problemi)
    return dict(stato="assente", prove=prove)


def inventario(progetto, cartella, content, vr, imp, patto=False):
    raw = {p.stem[3:]: p for p in sorted(cartella.glob("SK_*.fbx"))}
    if not raw or len({n.lower() for n in raw}) != len(raw):
        raise ValueError("Origine vuota o nomi ambigui")
    nomi, boss, rig, statici = catalogo(progetto, raw, vr)
    arch = vr.Archivio(content)
    if patto:
        src = progetto / "Source" / "LaGola"
        game, chest = [(src / f).read_text(encoding="utf-8-sig") for f in ("GolaGameMode.cpp", "GolaChest.cpp")]
        cripte = vr.catalogo(game, chest)
        regina, = nomi["Morrigan"]
        successivi = [dict(nome=regina, base="Regina delle Succubi", tipo="regina", piano=69, forma="?")]
        successivi += [v for v in boss if v["piano"] in (80, 95)]
        for voce in cripte + successivi:
            vr.risolvi(voce, rig, statici, arch)
        if {v["codice"] for v in successivi} != imp.PADRONI_PATTO:
            raise ValueError("Le destinazioni dei padroni del Patto sono cambiate")
        richiesti = {v["codice"] for v in cripte + successivi}
        raw = {n: p for n, p in raw.items() if n in richiesti}
    voci = {}
    for ident, path in raw.items():
        if not re.fullmatch(r"[A-Za-z0-9_]+", ident) or path.resolve().parent != cartella.resolve():
            raise ValueError("Sorgente inattesa")
        v = voci[ident] = dict(file=path.name, byte=path.stat().st_size, nomi=sorted(nomi.get(ident, ())))
        try:
            v["clip"] = indice(path)
        except (ValueError, struct.error) as e:
            v.update(clip=[], errore=str(e))
        necessari = imp.ruoli(ident)
        v["ruoli_fbx_assenti"] = sorted(necessari.difference(v["clip"]))
        v["destinazione"] = f"{imp.cr.RADICE}/{ident}"
        v.update(pacchetto(arch, vr, ident, v["clip"], necessari))
        dest = content / "LaGola" / "Creatures" / ident
        if v["stato"] != "assente":
            v["azione"] = "conserva" if v["stato"] == "completo" else "verifica"
        elif not v["nomi"]:
            v["azione"] = "fuori_perimetro"
        elif ident == "Mimic" or ident.startswith("Ratto_"):
            v["azione"] = "speciale"
        elif v["ruoli_fbx_assenti"] or dest.resolve() != dest or (dest.exists() and (not dest.is_dir() or any(dest.iterdir()))):
            v["azione"] = "verifica"
        else:
            v["azione"] = "candidato"

    if patto:
        return rapporto_patto(cripte, successivi, voci, arch, vr, imp)
    for voce in boss:
        vr.risolvi(voce, rig, statici, arch)
    speciali = [vr.risolvi(dict(nome=n, base=n, tipo="speciale", forma="?"), rig, statici, arch)
                for n in ("Mimic", "Ratto Madre", "Ratto di sale", "Abel", "Rahu", "Nyx", "Erebo", "Mira")]
    mancanti = {k: dict(nomi=sorted(nomi[k]), **pacchetto(arch, vr, k, [], imp.RUOLI))
                for k in sorted(nomi.keys() - raw.keys())}
    candidati = {k for k, v in voci.items() if v["azione"] == "candidato"}
    gruppi = {}
    for gruppo, lista in imp.PRIMI.items():
        insieme = [n for n in lista if n in candidati]
        if insieme:
            gruppi[gruppo] = insieme
            candidati.difference_update(insieme)
    for n in [b["codice"] for b in boss] + sorted(candidati):
        if n in candidati:
            gruppi["singolo_" + n] = [n]
            candidati.remove(n)
    return dict(sintesi=dict(fbx=len(raw), byte=sum(v["byte"] for v in voci.values()),
                riferiti=sum(bool(v["nomi"]) for v in voci.values()),
                stati_riferiti=Counter(v["stato"] for v in voci.values() if v["nomi"]),
                stati=Counter(v["stato"] for v in voci.values()), azioni=Counter(v["azione"] for v in voci.values()),
                senza_fbx=len(mancanti), boss=Counter(v["esito"] for v in boss)),
                gruppi=gruppi, boss=boss, speciali=speciali, senza_fbx=mancanti, inventario=voci)


def controlla_scelta(voce, voci, arch, vr, imp):
    """Un ripiego valido non dimostra che la forma richiesta sia installata."""
    ident = voce["codice"]
    corpo = voce["corpo"]
    if voce["esito"] == "rig Mimic":
        morso = arch.controlla(vr.MORSO, "AnimSequence")
        ok = morso["stato"] == "ok" and morso.get("scheletro") == voce["scheletro"]
        return dict(ok=ok, clip=["Morso"] if ok else [], percorso=vr.MORSO)
    if voce["esito"] == "ratto procedurale":
        return dict(ok=False, motivo="Ratto statico prioritario, controllare separatamente il rig con rattivecchi")
    if voce["esito"] != "rig":
        return dict(ok=False, motivo="Forma dedicata non caricata", clip=[])
    if not corpo.endswith(f"/SK_{ident}") or ident not in voci:
        return dict(ok=False, motivo="Corpo o FBX non riscontrato")
    dati = voci[ident]
    necessari = imp.ruoli(ident)
    if voce["tipo"].startswith(("boss", "miniboss")):
        necessari = necessari | {"Command"}
    # Anche una clip opzionale già presente può avere precedenza nel gioco.
    cartella = corpo.rsplit("/", 1)[0]
    presenti, problemi = [], {}
    opzionali = {"Attack1", "Attack3", "Hit", "Special", "Jump", "Command"}
    for azione in sorted(set(dati["clip"]) | necessari | opzionali):
        path = f"{cartella}/A_{ident}_{azione}"
        p = arch.controlla(path, "AnimSequence")
        if p["stato"] == "assente" and azione not in necessari and azione not in dati["clip"]:
            continue
        if p["stato"] != "ok":
            problemi[azione] = p["stato"]
        elif p["scheletro"] != voce["scheletro"]:
            problemi[azione] = "scheletro diverso"
        else:
            presenti.append(azione)
    ok = not problemi and dati["stato"] == "completo" and dati["scheletro"] == voce["scheletro"]
    return dict(ok=ok, clip=presenti, problemi=problemi, necessari=sorted(necessari))


def rapporto_patto(cripte, successivi, voci, arch, vr, imp):
    for voce in cripte + successivi:
        voce["verifica"] = controlla_scelta(voce, voci, arch, vr, imp)
    lacune = [v["nome"] for v in cripte if not v["verifica"]["ok"]]
    corpi = defaultdict(list)
    for voce in cripte:
        if voce["scheletro"]:
            corpi[voce["corpo"]].append(voce["nome"])
    condivisi = {k: v for k, v in corpi.items() if len(v) > 1}
    gruppi, esclusioni = {}, {}
    for gruppo, lista in imp.PATTO.items():
        azioni = {n: voci.get(n, {}).get("azione", "FBX assente") for n in lista}
        if all(a == "candidato" for a in azioni.values()):
            gruppi[gruppo] = list(lista)
        else:
            esclusioni[gruppo] = azioni
    risolti = [v for v in cripte if v["verifica"]["ok"]]
    return dict(sintesi=dict(cripte=len(cripte), confermati=len(risolti), lacune=lacune,
                             clip=sum(len(v["verifica"]["clip"]) for v in risolti),
                             forme_condivise=condivisi, gruppi=list(gruppi)),
                cripte=cripte, successivi=successivi, gruppi=gruppi, esclusioni=esclusioni,
                inventario=voci, pacchetti=arch.prove)


def scrivi(path, dati):
    with path.open("x", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--progetto", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--fbx", type=Path, required=True)
    parser.add_argument("--content", type=Path, required=True)
    parser.add_argument("--rapporto", type=Path)
    parser.add_argument("--patto", action="store_true",
                        help="Controlla le Cripte e propone solo Morrigan, Ouroboros e Prima Gola")
    parser.add_argument("--gruppo")
    parser.add_argument("--manifest", type=Path)
    a = parser.parse_args()
    if bool(a.gruppo) != bool(a.manifest):
        parser.error("Specificare insieme gruppo e manifest")
    progetto = a.progetto.resolve(strict=True)
    sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "Content/Python"),
                     str(progetto / "Content/Python"), str(progetto / "Tools")]
    import verifica_rig_cripte as vr
    import gola_discesa_rig as imp
    rapporto = inventario(progetto, a.fbx.resolve(strict=True), a.content.resolve(strict=True), vr, imp, a.patto)
    print(json.dumps(rapporto["sintesi"], ensure_ascii=False))
    if a.gruppo:
        if a.gruppo not in rapporto["gruppi"]:
            parser.error("Gruppo non disponibile o già presente")
        dati = imp.piano(a.fbx, a.gruppo, rapporto["gruppi"][a.gruppo])
        for nome, voce in dati["sorgenti"].items():
            if voce["clip"] != rapporto["inventario"][nome]["clip"]:
                raise ValueError(f"Takes e AnimStack discordi per {nome}")
        scrivi(a.manifest, dati)
    if a.rapporto:
        scrivi(a.rapporto, rapporto)


if __name__ == "__main__":
    main()
