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

def restore(source, index, dati_gola=False):
    source = source.resolve(strict=True)
    records = json.loads(index.read_text(encoding='utf-8'))
    allowed = {'Content/LaGola/Maps/Gola.umap'}
    raw = {'Content_Raw/Dati/' + name for name in ('armi.json', 'stanze.txt', 'ultime_parole.txt')}
    if dati_gola:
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
    parser.add_argument('--dati-gola', action='store_true', help="Ripristina solo catalogo, stanze e frasi dei padroni")
    args = parser.parse_args()
    restore(args.source,args.index,args.dati_gola)
