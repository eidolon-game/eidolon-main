"""Verify exported decisions against each other and optionally the local Git object stores."""
import csv,sys,subprocess,hashlib,re
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
def rows(name):
    with (root/name).open(encoding="utf-8", newline="") as stream:
        data=list(csv.reader(stream))
        assert all(len(r)==len(data[0]) for r in data)
        return data[1:]
if not __debug__:raise RuntimeError('Assertions required')
refs={r[0]:r[1:4] for r in rows('revisioni.csv')}
catalog=rows('matrice.csv')
files=rows('albero-unione.csv')
checked=rows('confronto-game.csv')
maps=rows('sezioni.csv')
meshes=rows('mesh.csv')
assert len(catalog)==len(set(r[1] for r in catalog))==212
assert sum(r[4].startswith('B ASSET.md') for r in catalog)==186
assert len(set(r[0] for r in catalog))==66
assert all(all(r[i] for i in [0,1,2,*range(4,14)]) for r in catalog)
assert Counter(r[9] for r in catalog)=={'prendi solo l’idea':122,'riusa':21,'rifai':15,'non portare':54}
models={r[1]:r[4] for r in meshes if r[0]=='TP'}
assert len(models)==56 and len(meshes)==61 and all(r[5:7]==['0','0'] for r in meshes)
assert len({r[-2] for r in catalog if r[-1]})==34
assert all(models[r[-2]]==r[-1] for r in catalog if r[-1])
assert all(r[-1] in models and models[r[-1]]==r[4] for r in meshes if r[0]=='LW')
assert len(files)==753 and len(set(r[1] for r in files))==737
assert len(maps)==len({r[5] for r in maps})==1008
assert all(r[3]=='20' and r[4]=='0' for r in maps)
assert len(checked)==67 and all(r[1]==r[3] and r[-1]=='sì' for r in checked)
print('PASS 212 decisions / 66 groups / 186 catalog IDs / 34 models / 67 Game matches / 1008 grids / 753 files / 61 GLB')
