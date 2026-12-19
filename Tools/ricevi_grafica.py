"""Verifica e conserva una consegna grafica locale senza estrarre lo ZIP."""
import argparse
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import unicodedata
import uuid
import zipfile
import zlib

PROGETTO = Path(__file__).resolve().parents[1]
MIB = 1024 ** 2
MAX_ZIP = 2048 * MIB
MAX_FILE = 4096 * MIB
MAX_TOTALE = 16384 * MIB
MAX_RAPPORTO = 250
MAX_VOCI = 100_000
RISERVATO = re.compile(r'CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[1-9¹²³]', re.I)


class LettoreZip(io.BufferedReader):
    # ZipFile legge l'indice centrale in una sola chiamata prima di esporre le voci.
    def read(self, size=-1):
        limite = 16 * MIB
        if size > limite:
            raise ValueError('Indice ZIP troppo grande')
        dati = super().read(limite + 1 if size < 0 else size)
        if len(dati) > limite:
            raise ValueError('Lettura ZIP eccessiva')
        return dati


def impronta(stream, limite, copia=None):
    sha = hashlib.sha256()
    totale = 0
    while blocco := stream.read(MIB):
        totale += len(blocco)
        if totale > limite:
            raise ValueError('Dimensione oltre il limite dichiarato')
        sha.update(blocco)
        if copia is not None:
            copia.write(blocco)
    if totale != limite:
        raise ValueError('Dimensione diversa dalla consegna')
    return sha.hexdigest()


def percorso(voce):
    nome = voce.orig_filename
    if nome != voce.filename or re.search(r'[\\<>:"|?*\x00-\x1f]', nome):
        raise ValueError(f'Nome non valido per Windows {nome!r}')
    parti = nome.removesuffix('/').split('/')
    for parte in parti:
        if (not parte or parte.endswith((' ', '.')) or len(parte.encode('utf-16-le')) > 510
                or RISERVATO.fullmatch(parte.split('.')[0].rstrip(' '))):
            raise ValueError(f'Percorso non ammesso {nome!r}')
    if len(parti) > 64 or len(nome) > 1024:
        raise ValueError('Percorso ZIP troppo lungo')
    return unicodedata.normalize('NFC', '/'.join(parti)).casefold()


def controlla(voci):
    if not voci or len(voci) > MAX_VOCI:
        raise ValueError('Numero di voci ZIP non ammesso')
    visti, file, cartelle = set(), set(), set()
    totale = 0
    for voce in voci:
        chiave = percorso(voce)
        genitore = chiave.rpartition('/')[0]
        while genitore:
            cartelle.add(genitore)
            genitore = genitore.rpartition('/')[0]
        if chiave in visti:
            raise ValueError(f'Percorso duplicato {chiave!r}')
        visti.add(chiave)
        cartella = voce.is_dir()
        (cartelle if cartella else file).add(chiave)
        tipo = stat.S_IFMT(voce.external_attr >> 16)
        if (tipo not in (0, stat.S_IFDIR if cartella else stat.S_IFREG)
                or voce.external_attr & 0x408 or (voce.external_attr & 0x10 and not cartella)):
            raise ValueError('Link, reparse point o voce speciale')
        if voce.flag_bits & 0x41 or voce.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
            raise ValueError('ZIP cifrato o compressione non ammessa')
        totale += voce.file_size
        if (voce.file_size > MAX_FILE or totale > MAX_TOTALE
                or voce.file_size > MAX_RAPPORTO * voce.compress_size
                or (cartella and voce.file_size)
                or (voce.compress_type == zipfile.ZIP_STORED and voce.file_size != voce.compress_size)):
            raise ValueError('Dimensioni o rapporto di compressione non ammessi')
    if not file or file & cartelle:
        raise ValueError('Archivio senza file o con conflitto tra file e cartelle')
    return totale


def inventario(stream, sha256, dimensione, asset_id):
    if impronta(stream, dimensione) != sha256:
        raise ValueError('SHA-256 diverso dalla consegna')
    elenco = []
    with zipfile.ZipFile(stream) as archivio:
        totale = controlla(archivio.infolist())
        for voce in archivio.infolist():
            # ZipExtFile tronca al file_size indicato. Chiedere un byte in più
            # smaschera dimensioni ridotte ad arte anche con il CRC del solo prefisso.
            prova = copy.copy(voce)
            prova.file_size += 1
            with archivio.open(prova) as dati:
                sha = impronta(dati, voce.file_size)
            if not voce.is_dir():
                elenco.append({'percorso': voce.filename, 'bytes': voce.file_size, 'sha256': sha})
    return {'asset_id': asset_id, 'sha256': sha256, 'bytes': dimensione,
            'riepilogo': {'numero_file': len(elenco), 'bytes_espansi': totale}, 'file': elenco}


def locale(path):
    path = Path(path)
    if os.name == 'nt' and (not path.is_absolute() or path.drive.upper() != 'D:'):
        raise ValueError('Usare un percorso locale assoluto su D')
    reale = path.resolve()
    if os.name == 'nt' and reale.drive.upper() != 'D:':
        raise ValueError('Il percorso esce da D')
    return reale


def pubblica(path, scrivi):
    # Su Windows rename fallisce se il nome esiste. Un arresto lascia solo un .part.
    nuovo = path.with_name(uuid.uuid4().hex + '.part') if os.name == 'nt' else path
    with nuovo.open('xb') as uscita:
        scrivi(uscita)
    if nuovo != path:
        nuovo.rename(path)


def ricevi(sorgente, sha256, dimensione, asset_id, deposito):
    if (not re.fullmatch('[a-fA-F0-9]{64}', sha256) or type(asset_id) is not int
            or asset_id <= 0 or type(dimensione) is not int or not 0 < dimensione <= MAX_ZIP):
        raise ValueError('SHA-256, dimensione o ID asset non validi')
    sha256 = sha256.lower()
    sorgente, deposito = locale(sorgente), locale(deposito)
    cartella = deposito / sha256
    if (deposito.is_relative_to(PROGETTO) or locale(cartella) != cartella
            or any((p / '.git').exists() for p in (cartella, *cartella.parents))):
        raise ValueError('Il deposito deve essere esterno al progetto e senza collegamenti')
    if not sorgente.is_file() or sorgente.stat().st_size != dimensione:
        raise ValueError('File assente o dimensione discordante')
    copia = cartella / 'pacchetto.zip'
    ricevuta = cartella / f'ricevuta-{asset_id}.json'
    with LettoreZip(sorgente.open('rb', buffering=0)) as originale:
        rapporto = inventario(originale, sha256, dimensione, asset_id)
        dati = (json.dumps(rapporto, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
        cartella.mkdir(parents=True, exist_ok=True)
        for path in (copia, ricevuta):
            if locale(path) != path or path.is_symlink():
                raise ValueError('Collegamento nel deposito')
        if ricevuta.exists() and (ricevuta.stat().st_size != len(dati) or ricevuta.read_bytes() != dati):
            raise ValueError('Ricevuta esistente discordante')
        if copia.exists():
            with copia.open('rb') as salvato:
                if impronta(salvato, dimensione) != sha256:
                    raise ValueError('ZIP esistente discordante')
        else:
            def trasferisci(uscita):
                originale.seek(0)
                if impronta(originale, dimensione, uscita) != sha256:
                    raise ValueError('ZIP cambiato durante la copia')
            pubblica(copia, trasferisci)
        if not ricevuta.exists():
            pubblica(ricevuta, lambda uscita: uscita.write(dati))
    return ricevuta


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('zip', type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--bytes', type=int, required=True)
    parser.add_argument('--asset-id', type=int, required=True)
    parser.add_argument('--deposito', type=Path, required=True)
    args = parser.parse_args()
    try:
        print(ricevi(args.zip, args.sha256, args.bytes, args.asset_id, args.deposito))
    except (OSError, ValueError, zipfile.BadZipFile, zlib.error, NotImplementedError, EOFError) as errore:
        parser.exit(1, f'Consegna respinta. {errore}\n')
