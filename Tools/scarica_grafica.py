"""Ricezione esplicita di un singolo allegato di eidolon-main. Solo lettura GitHub."""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import urlsplit
from ricevi_grafica import MAX_ZIP, MIB, PROGETTO, locale, ricevi

BASE = 'https://api.github.com/repos/eidolon-game/eidolon-main/releases/assets/'


def apri(url, formato, iniziale=True):
    parsed = urlsplit(url)
    if (parsed.scheme != 'https' or parsed.username or parsed.password or parsed.port not in (443,None)
            or not parsed.hostname or not (parsed.hostname == 'api.github.com' if iniziale
                                          else parsed.hostname.endswith('.githubusercontent.com'))):
        raise ValueError('Destinazione non autorizzata')
    headers = {'User-Agent':'LaGola-Ricezione', 'Accept':formato}
    if iniziale and os.environ.get('GH_TOKEN'):
        headers['Authorization'] = 'Bearer '+os.environ['GH_TOKEN']
    conn = http.client.HTTPSConnection(parsed.hostname,timeout=90)
    try:
        conn.request('GET',parsed.path+('?'+parsed.query if parsed.query else ''),headers=headers)
        response = conn.getresponse()
        if response.status == 200:
            return response
        if iniziale and response.status in (301,302,303,307,308):
            redirect = response.getheader('Location')
            response.close()
            conn.close()
            return apri(redirect,formato,False)
        raise ValueError('Risposta GitHub HTTP '+str(response.status))
    except Exception:
        conn.close()
        raise


def scarica(asset_id, sha, size, deposito):
    if asset_id <= 0 or not 0 < size < MAX_ZIP or not re.fullmatch('[a-fA-F0-9]{64}',sha):
        raise ValueError('Verificare ID, dimensione e SHA-256 della consegna')
    sha = sha.lower()
    deposito = locale(deposito)
    if deposito.is_relative_to(PROGETTO) or any((p/'.git').exists() for p in (deposito,*deposito.parents)):
        raise ValueError('Usare il deposito esterno al progetto')
    url = BASE+str(asset_id)
    with apri(url,'application/vnd.github+json') as r:
        info = json.loads(r.read(MIB))
    if (info.get('id')!=asset_id or info.get('state')!='uploaded' or info.get('size')!=size
            or info.get('digest') not in (None,'sha256:'+sha)
            or not str(info.get('name','')).lower().endswith('.zip')):
        raise ValueError('Metadati diversi dalla consegna')
    deposito.mkdir(parents=True,exist_ok=True)
    archive = deposito/sha/'pacchetto.zip'
    if archive.exists():
        return ricevi(archive,sha,size,asset_id,deposito)
    with tempfile.TemporaryDirectory(dir=deposito,prefix='transito-') as tmp:
        path = Path(tmp)/'download.zip'
        with apri(url,'application/octet-stream') as r, path.open('xb') as f:
            totale = 0
            digest = hashlib.sha256()
            while chunk := r.read(MIB):
                totale += len(chunk)
                if totale > size:
                    raise ValueError('Contenuto oltre il limite dichiarato')
                f.write(chunk)
                digest.update(chunk)
            if totale!=size or digest.hexdigest()!=sha:
                raise ValueError('Download incompleto o SHA-256 errato')
        ricevuta = ricevi(path,sha,size,asset_id,deposito)
    return ricevuta


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asset-id',type=int,required=True)
    parser.add_argument('--sha256',required=True)
    parser.add_argument('--bytes',type=int,required=True)
    parser.add_argument('--deposito',type=Path,required=True)
    args = parser.parse_args()
    print(scarica(args.asset_id,args.sha256,args.bytes,args.deposito))
