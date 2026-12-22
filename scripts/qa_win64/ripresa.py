"""Verifica offline due registri Development di Prima Discesa, senza avviare UE.

Per Noah usare PRIMO.log SECONDO.log --save-before COPIA1 --save-after COPIA2.
Per la sola Gilda aggiungere --registro, oppure usare Register.log Resume.log
--registro esito.json per la ricevuta di Tools/prova_ripresa_valdris.ps1.
Usare copie QA separate prese a processi chiusi, mai la cartella SaveGames.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Studio/Tools/scripts"))
try:
    import check_campaign_resume as campaign
finally:
    sys.path.pop(0)


require = campaign.require


def evidence(path, suffix):
    """Limita la lettura ai file di prova nominati esplicitamente."""
    def allowed(candidate):
        return (candidate.suffix.casefold() == suffix and
                not any(part.casefold() == "savegames" for part in candidate.parts))

    require(allowed(path) and allowed(path.resolve()),
            "Fornire solo log, ricevuta o copie di prova fuori da SaveGames")
    require(path.is_file() and not path.is_symlink(), "File di prova mancante o collegamento")
    if suffix == ".sav":
        require(path.stat().st_nlink == 1, "Serve una copia indipendente dello slot QA")
    return path


def runtime(data, phase, registration, editor):
    text = data.decode("utf-8-sig", errors="replace")
    lines = text.splitlines()
    builds = [i for i, line in enumerate(lines) if "LogInit: Build Configuration:" in line]
    exits = [i for i, line in enumerate(lines) if line.rstrip().endswith("LogExit: Exiting.")]
    events = [i for i, line in enumerate(lines) if re.search(r"\bEIDOLON_(QA|CHECKPOINT)\b", line)]
    require(len(builds) == len(exits) == 1 and events and
            lines[builds[0]].rstrip().endswith("Build Configuration: Development") and
            builds[0] < events[0] < events[-1] < exits[0],
            f"{phase} richiede un solo processo Development con chiusura regolare")
    require(all(re.search(r"LogTemp: Display: EIDOLON_(?:QA|CHECKPOINT) \S", lines[i])
                for i in events), f"{phase} contiene eventi fuori dal canale della sonda")
    require(not re.search(r": Error:|result=FAIL|Checkpoint write blocked|Invalid isolated campaign profile",
                          text, re.I), f"{phase} contiene un errore o un salvataggio bloccato")
    # LaGola.uproject, LaGola.exe e -GolaLeggera sono comuni alle due campagne.
    require(not re.search(r"\[(?:RIPRESA|PARTITA)\]|(?<!\S)-(?:provaripresa=|rileggipartita\b|partita\b)|"
                          r"Game class is ['\"]?GolaGameMode\b|"
                          r"(?:LoadMap:|Bringing World|Browse:|Command Line:).*?/Game/LaGola/Maps/", text, re.I),
            f"{phase} contiene una partita di La Gola")
    passes = [i for i, line in enumerate(lines) if "[VALDRIS]" in line]
    if editor or passes:
        require(registration and len(passes) == 1 and events[-2] < passes[0] < events[-1] and
                lines[passes[0]].rstrip().endswith(f"[VALDRIS] pass={phase} result=PASS"),
                f"Esito della sonda {phase} mancante o incoerente")
    start, _, actions = campaign.session(data, int(phase == "Resume"))
    require(re.fullmatch(r"[1-9][0-9]{0,9}", start["pid"]) and int(start["pid"]) <= 0xffffffff,
            f"PID non valido in {phase}")
    expected = "eidolonqa_" + start["profile"].casefold()
    slots = re.findall(r"\b(?:Eidolon(?:Authored)?Campaign01|LaGola_\d+|EidolonQA_[a-f0-9]{32})\b",
                       text, re.I)
    require(all(slot.casefold() == expected for slot in slots) and
            all(name.casefold() == expected for name in re.findall(r"([\w.-]+)\.sav\b", text, re.I)),
            f"{phase} cita un salvataggio inatteso")
    require(all(value.casefold() == start["profile"].casefold() for value in
                re.findall(r'-EidolonSmokeProfile="?([^"\s]*)', text, re.I)),
            f"{phase} dichiara un profilo diverso da quello della sonda")
    return start, actions


def editor_digest(receipt, checked):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), "Campo duplicato nella ricevuta della Gilda")
        return obj

    data = json.loads(evidence(receipt, ".json").read_bytes(), object_pairs_hook=unique)
    require(isinstance(data, dict), "Ricevuta della Gilda non valida")
    checksum = data.pop("checkpoint_sha256", None)
    require(data.pop("runtime", None) == "UnrealEditor -game" and
            data.get("shutdown_and_restart") is True and data == checked,
            "La ricevuta della Gilda non corrisponde ai due registri")
    require(isinstance(checksum, str) and re.fullmatch(r"[0-9a-fA-F]{64}", checksum) and
            checksum.lower() not in ("0" * 64, sha256(b"").hexdigest()),
            "Impronta dello slot della Gilda assente o non valida")
    return checksum.lower()


def verify(first, second, *, registration=False, before=None, after=None, receipt=None):
    editor = receipt is not None
    require((editor and registration and before is None and after is None) or
            (not editor and before is not None and after is not None),
            "Servono due copie QA oppure la ricevuta della sola Gilda")
    a, play = runtime(first, "Register", registration, editor)
    b, resume = runtime(second, "Resume", registration, editor)
    require((b"[VALDRIS]" in first) == (b"[VALDRIS]" in second),
            "Un solo processo dichiara la prova automatica dell'Editor")
    require(a["profile"] == b["profile"], "I due processi usano profili diversi")
    require(a["pid"] != b["pid"], "La ripresa richiede un altro processo")
    require(a["run"].casefold() != b["run"].casefold(), "Identificativo di sessione ripetuto")
    if not editor:
        for copy in (before, after):
            require(copy.name.casefold() == f'EidolonQA_{a["profile"]}.sav'.casefold(),
                    "Copia estranea allo slot QA indicato dai registri")
            evidence(copy, ".sav")
    # Il lettore condiviso controlla l'intera sequenza, incluso il caricamento
    # prima della mappa di ripresa e l'assenza di altre letture o scritture.
    copies = {} if registration else dict(first_descent=True, before=before, after=after)
    checked = campaign.check(first, second, **copies)
    # La sonda può vedere il primo passo prima o dopo il saluto dei Veyr.
    guild = next(i for i, (kind, row) in enumerate(play) if kind == "written" and row["cursor"] == "1")
    require(any(kind == "move" for kind, _ in play[:guild]),
            "Manca il movimento prima della scrittura del registro della Gilda")
    if registration:
        checksum = (editor_digest(receipt, checked) if editor else
                    campaign.slot_digest(a["profile"], before, after))
        checked.update(checkpoint_sha256=checksum, restored_state=resume[0][1], writes=2)
    return dict(checked, esito="OK", percorso="Gilda" if registration else "Prima Discesa",
                prova_slot="ricevuta Editor" if editor else "due copie QA identiche",
                famiglia="veyr_farewell e passaggio al capitolo 2",
                gilda="guild_register", noah="NON ESEGUITO" if registration else "noah_reveal",
                limiti="Gli eventi non verificano singole battute, aspetto dei PNG o partita umana.")


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("primo", type=Path)
    cli.add_argument("secondo", type=Path)
    cli.add_argument("--registro", nargs="?", const=True, type=Path, metavar="ESITO.json",
                     help="Fermarsi alla Gilda. Con la ricevuta Editor omettere le due copie.")
    cli.add_argument("--save-before", type=Path, help="Copia EidolonQA_GUID.sav dopo la prima uscita")
    cli.add_argument("--save-after", type=Path, help="Copia omonima dopo la seconda uscita")
    args = cli.parse_args(argv)
    receipt = args.registro if isinstance(args.registro, Path) else None
    if receipt and (args.save_before or args.save_after):
        cli.error("La ricevuta Editor e le copie sono alternative")
    if not receipt and not (args.save_before and args.save_after):
        cli.error("Specificare entrambe le copie dello slot di prova")
    try:
        result = verify(evidence(args.primo, ".log").read_bytes(),
                        evidence(args.secondo, ".log").read_bytes(),
                        registration=args.registro is not None, receipt=receipt,
                        before=args.save_before, after=args.save_after)
    except (OSError, ValueError, RuntimeError) as error:
        reason = str(error) if isinstance(error, ValueError) else "File di prova non leggibile"
        print(json.dumps(dict(esito="KO", motivo=reason)))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
