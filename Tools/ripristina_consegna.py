"""Ripristino locale dei pacchetti Unreal da una consegna privata già verificata."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]
def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

# Impronte degli indici privati della consegna. L'indice fa parte del lotto,
# insieme ai materiali e alle texture effettivamente prodotti da Unreal.
PERSONAGGI = {
    '8a1320813e6c874d6a79fb1384fe274b176d18a2bdb0978fa060ff1be2ad32b1':
        ('Content/Eidolon/Characters/Kael/R03Fit/', 49),
    '5cc36d0e610187ef9733ed80770e60777f20f453b0e442659f0a404530988482':
        ('Content/LaGola/NPC/Umani/', 111),
    '7f325f152175d5bf2d4687e74e1e282f04c51250c8807d66242e18a8029143d1':
        ('Content/Eidolon/Characters/Kael/R03Fit/', 49),
}


def restore(source, index, dati_gola=False, personaggi=False):
    source = source.resolve(strict=True)
    data = index.read_bytes()
    records = json.loads(data)
    allowed = {'Content/LaGola/Maps/Gola.umap'}
    raw = {'Content_Raw/Dati/' + name for name in ('armi.json', 'stanze.txt', 'ultime_parole.txt')}
    if personaggi:
        if dati_gola:
            raise ValueError("Scegliere un solo tipo di consegna")
        group = PERSONAGGI.get(hashlib.sha256(data).hexdigest())
        if not group:
            raise ValueError("Indice dei personaggi non riconosciuto")
        folder, count = group
        if len(records) != count or any(not k.startswith(folder) or not k.endswith('.uasset') for k in records):
            raise ValueError("Indice dei personaggi incompleto")
    elif dati_gola:
        if set(records) != raw:
            raise ValueError("Indice incompleto o non valido per i dati della Gola")
    elif not allowed.issubset(records):
        raise ValueError("Manca il riferimento alla mappa Gola")
    for rel, expected in records.items():
        path = Path(rel)
        if path.is_absolute() or '..' in path.parts or ':' in rel or path.as_posix()!=rel:
            raise ValueError("Percorso non valido")
        if not dati_gola and not (rel.startswith(('Content/LaGola/', 'Content/Eidolon/')) and path.suffix in ('.umap','.uasset') or
                rel.startswith('Content_Raw/UI/') and path.suffix in ('.png','.txt')):
            raise ValueError(rel)
        src = (source / rel).resolve(strict=True)
        dst = (ROOT / rel).resolve()
        if not src.is_relative_to(source) or not dst.is_relative_to(ROOT) or src == dst:
            raise ValueError(rel)
        if dst.exists():
            if digest(dst) != expected:
                raise RuntimeError("Conflitto locale, nessuna sovrascrittura: " + rel)
            continue
        if digest(src) != expected:
            raise RuntimeError("Impronta sorgente diversa: " + rel)
        dst.parent.mkdir(parents=True, exist_ok=True)
        with src.open('rb') as r, dst.open('xb') as w:
            shutil.copyfileobj(r,w,1024 * 1024)
        if digest(dst) != expected:
            raise RuntimeError("Verificare la copia: " + rel)
    print("Risorse locali verificate", len(records))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('index',type=Path,help="File JSON privato con percorsi e SHA-256")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--personaggi', action='store_true', help="Ripristina un lotto di comparse o Kael")
    mode.add_argument('--dati-gola', action='store_true', help="Ripristina solo catalogo, stanze e frasi dei padroni")
    args = parser.parse_args()
    restore(args.source, args.index, args.dati_gola, args.personaggi)
