# Kael · salto in Prima Discesa

[Sorgente GLB](A_Kael_Jump.glb) · [Video Blender](proof/jump.mp4) · [Misure](proof/checks.json) · [Consegna e prove per Brendon](checkpoint.md) · [Ticket #150](https://github.com/eidolon-game/eidolon-main/issues/150)

Una sola azione originale, `A_Kael_Jump`. Kael abbassa il bacino, carica gli avampiedi, spinge le braccia in avanti e raccoglie il ginocchio sinistro. La gamba destra resta indietro. Al contatto il busto e le ginocchia assorbono il peso prima del recupero. L'azione è locale. La capsula conserva l'intera traiettoria.

![Sei fotogrammi del GLB riletto in Blender e applicato a Kael R02](proof/poses.png)

## Come leggere la prova

Il [video](proof/jump.mp4) mostra la stessa azione a velocità reale e poi a un terzo. A sinistra la vista laterale conserva il riferimento locale del GLB. A destra la camera di studio è dietro il personaggio, a 3,50 m lungo l'asse longitudinale, con offset laterale di 45 cm e quota di 1,56 m. Solo in questa vista il verificatore sposta il corpo di prova lungo un arco verticale ideale di 1,266 m. Lo calcola in metri con `4,90 × t × (61/60 − t)` nel tratto di volo, senza avanzamento né collisioni. La traiettoria è esterna al GLB. La ripresa non è un test di gioco.

| Fase | Fotogramma a 60 fps da zero | Tempo locale | Riscontro in Blender |
|---|---:|---:|---|
| Ingresso | 0 | 0,000 s | Bacino a 91,6 cm |
| Carico | 8 | 0,133 s | Bacino a 74,2 cm, piedi a terra |
| Ultimo appoggio prima dello stacco | 15 | 0,250 s | Sollevamento dei talloni con le punte in appoggio |
| Raccolta | 46 | 0,767 s | Suole a 30,55 cm e 13,94 cm dal piano locale, ginocchia sfalsate di 19,72 cm in avanti |
| Primo contatto | 76 | 1,267 s | Ritorno sulle punte di entrambi gli stivali |
| Assorbimento | 81 | 1,350 s | Bacino a 71,5 cm |
| Recupero | 96 | 1,600 s | Ritorno alla posa di ingresso |

**Sorgente** · 66.248 byte, 193 istanti a 120 Hz, 16 tracce di rotazione e una di traslazione locale del bacino. Nessuna chiave su `Root`, sull'oggetto o sulla scala. Asse verticale glTF +Y, avanti +Z, sinistra del corpo +X. In Blender +Z, −Y e +X rispettivamente. Unità in metri. La sola geometria nel file sono 17 marcatori di controllo originali (136 triangoli) pesati sulle articolazioni per mantenere leggibile la skin negli importatori. Escluderli dalla produzione. Nessuna mesh del personaggio, materiale, immagine, azione aggiuntiva o dipendenza esterna nel GLB.

**Riferimento** · [Kael R02 del pilota #88](https://github.com/eidolon-game/eidolon-main/issues/88), [file pubblico alla revisione concordata](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb), [provenienza e licenze](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/LICENZE.md). Gerarchia, trasformazioni di riposo e matrici inverse di legame delle 17 articolazioni verificate contro R02. Le prove visuali usano localmente corpo e materiali R02. Il progetto conserva i diritti originali. Il generatore legge il rig del pilota e crea da zero movimento e marcatori. Nessun binario R03 è richiesto o allegato.

**Verifica del GLB** · Blender 4.3.2, importazioni separate di sorgente e pilota. L'azione del GLB è assegnata direttamente al secondo rig. Confrontate le pose dei due rig in 385 istanti a 240 Hz. Trasformazione di Root invariata. Sulla mesh deformata `Kael | Guardolo` si misurano 97 vertici della superficie inferiore per stivale. Nelle finestre di appoggio 0–15 e 76–96 lo scarto verticale assoluto massimo del punto più basso è 0,534 mm e lo spostamento orizzontale massimo della punta è 0,190 mm arrotondato per eccesso. La rotazione sul punto d'appoggio alza intenzionalmente il tallone. Gli istanti intermedi del volo campionati hanno luce positiva sotto entrambe le suole. Queste misure sono locali al rig e non valutano lo scorrimento rispetto alla stanza in partita.

## Ripetizione offline

Linux Cloud, Python 3.12, NumPy 2.3.5, SciPy 1.17.0, Blender 4.3.2 CPU. Per le sole tavole e il video servono anche FFmpeg 7.1.5 con libx264, drawtext e carattere DejaVu Sans. Partire da questa directory con `R02` impostato al percorso assoluto del GLB R02 autorizzato e `OUT` a una directory nuova esterna al checkout. I due script controllano l'impronta del pilota.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1
sha256sum -c SHA256SUMS
mkdir -p "$OUT"
python3 -B jump.py "$R02" "$OUT/rebuilt.glb"
cmp A_Kael_Jump.glb "$OUT/rebuilt.glb"
blender -b -t 4 --factory-startup --python-exit-code 1 -P verify.py -- "$R02" "$PWD/A_Kael_Jump.glb" "$OUT"
cmp proof/checks.json "$OUT/checks.json"
```

La ricetta fissa le impronte dei dati di ingresso. Differenze di versione o di aritmetica in virgola mobile possono richiedere il confronto numerico dei rapporti. Per rigenerare i render nella stessa directory di prova usare i comandi seguenti. Il montaggio legge 49 campioni per camera a 30 fps e conserva i fotogrammi originali durante il rallentamento.

```bash
for vista in near rear
do
  blender -b -t 4 --factory-startup --python-exit-code 1 -P verify.py -- "$R02" "$PWD/A_Kael_Jump.glb" "$OUT/final" --view "$vista" --samples 9
done
blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- "$R02" "$PWD/A_Kael_Jump.glb" "$OUT/poster" --view near --samples 24 --frames 8 15 46 76 81 96
blender -b -t 1 --factory-startup --python-exit-code 1 -P verify.py -- "$R02" "$PWD/A_Kael_Jump.glb" "$OUT" --compose
```
