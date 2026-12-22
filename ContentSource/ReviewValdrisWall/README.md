# Prima Discesa · la prima cinta di Valdris

**Studio Blender 09** · [Ticket #128](https://github.com/eidolon-game/eidolon-main/issues/128) · [Clip affiancata](proof/return.mp4) · [Court.glb](Court.glb) · [Rapporto tecnico](proof/checks.json) · [Ordine di importazione proposto](checkpoint.md)

Al rientro in città si vede una parete di 7,56 m dietro la Gilda e la casa Veyr. Nel GLB originale si distinguono soprattutto pannelli verticali e merli identici. La proposta articola la cinta in venti campate cieche con contrafforti e archi di scarico. La muratura resta continua, senza aprire passaggi. La linea dei tetti resta in primo piano.

## Quattro coppie sul reimport

| [Master originale](../FirstDescent/SM_Descent_Court.glb) | [Studio 09](Court.glb) |
| --- | --- |
| [![Dall’imbocco alla Gilda, prima](proof/return_before.png)](proof/return_before.png) | [![Dall’imbocco alla Gilda, dopo](proof/return_after.png)](proof/return_after.png) |
| [![Piazza verso casa Veyr, prima](proof/court_before.png)](proof/court_before.png) | [![Piazza verso casa Veyr, dopo](proof/court_after.png)](proof/court_after.png) |
| [![Scorcio della cinta, prima](proof/approach_before.png)](proof/approach_before.png) | [![Scorcio della cinta, dopo](proof/approach_after.png)](proof/approach_after.png) |
| [![Parete e giunti, prima](proof/detail_before.png)](proof/detail_before.png) | [![Contrafforte e apparecchio murario, dopo](proof/detail_after.png)](proof/detail_after.png) |

[Clip di 2 secondi, master a sinistra](proof/return.mp4) · Stesso spostamento della camera, da piazza a cinta, 48 fotogrammi a 24 fps. Il modello è statico. Le quattro immagini per lato e la clip partono dai GLB riletti separatamente. Identici scala, posa, luci, camera, esposizione e campionamento per ogni coppia.

## Perché questo asset

La [prima cinta nel registro](../../docs/studio/production/asset-register.md#L29) è parte del [Court originale](../../Studio/Tools/environment/valdris_court.py#L77-L105). I tratti D e H della [regia proposta in #111](https://github.com/eidolon-game/eidolon-main/blob/ecc81672d209046dd999cc84a1860a8d53000ad2/docs/game/prima-discesa-regia-cinque-minuti.md) riportano il giocatore dall’imbocco verso il banco tra 1 min 40 s e 2 min e verso casa tra 3 min 25 s e 3 min 45 s. I tempi e la posizione di arrivo sono proposte da verificare. I GLB di FirstDescent sono statici. La clip dello Strisciante è già sotto #101/#104. Non ho individuato un effetto ambientale animato libero e già funzionante in questo tratto.

[Diagnosi prima dell’intervento](https://github.com/eidolon-game/eidolon-main/issues/128#issuecomment-7936845096) · Tre cambiamenti sul sorgente di studio.

- **Profilo da lontano.** I 52 merli della stessa altezza diventano 20 più alti sui sostegni e 32 più bassi fra le campate. Mantengono l’altezza massima di 8,655 m. Le copertine hanno spigoli inclinati.
- **Profondità di scorcio.** Al posto delle fughe verticali passanti fra i 104 pannelli, un fondo continuo e giunti coperti dai contrafforti. Ogni arco ha undici conci, chiave sporgente, imposte e zoccolo. Le campate restano regolari e visibilmente ripetute.
- **Materiale da vicino.** Il disegno a celle cede il posto a corsi di altezza variabile, giunti sfalsati, segni di scolo e deposito al piede. Il rilievo minuto delle pietre di fondo viene dalle mappe. Conci degli archi, contrafforti, cornici e merli hanno geometria propria. La trama del fondo rimane più morbida della cornice a distanza ravvicinata.

## Quanto si vede

[Set ripetibile](render.py) · Le posizioni di Hall e Descent e le cinque luci d’area seguono la [ricetta della piazza](../../Studio/Tools/environment/review_first_descent.py#L59-L83). La [posa di Veyr](../../scripts/create_valdris_prologue.py#L108-L113) è convertita negli stessi assi. Ho aggiunto cielo uniforme e luce solare comuni alle due riprese per distinguere i profili. La prima camera usa la posizione in pianta di `abyss_entrance` con altezza di studio 1,68 m. Le altre viste sono scelte di studio. Le facciate provengono tutte da main. Veyr si vede anche di taglio, con il limite originale di una facciata priva del volume della casa nel set. Nessun attore o variante narrativa.

| Vista | Altezza camera | Ottica | Cinta prima | Cinta dopo |
| --- | ---: | ---: | ---: | ---: |
| Rientro verso la Gilda | 1,68 m | 24 mm | 23,00% | 22,72% |
| Piazza verso Veyr | 1,70 m | 26 mm | 51,15% | 50,68% |
| Scorcio | 1,66 m | 20 mm | 70,73% | 70,40% |
| Dettaglio | 1,74 m | 27 mm | 99,97% | 100,00% |

Il [controllo](verify.py) campiona la prima superficie visibile su una griglia di 160 × 90 raggi per camera con sensore orizzontale da 36 mm. La quota degli edifici resta 20,80% nella prima vista e 2,79% nella seconda. È una misura di copertura in questo set. La lettura degli obiettivi va provata con il giocatore.

In un controllo separato, 6.580 raggi puntano dal cortile ai quattro lati, a cinque altezze, ogni 10 cm e in corrispondenza dei giunti originali. Gli attraversamenti a vuoto scendono da 800 a zero. Il test include deliberatamente i giunti, anche quando coincidono con la griglia. Il numero non indica una percentuale di superficie aperta. Nessuna modifica alle collisioni. La superficie arretrata può distare circa 17 cm dal bordo del volume esistente. Vedere [verifiche con Brendon](acceptance.md).

## Budget della copia completa

| Dato | Master | Studio 09 | Differenza |
| --- | ---: | ---: | ---: |
| Triangoli della cinta | 15.600 | 14.128 | −1.472 |
| Triangoli di Court | 60.960 | 59.488 | −2,41% |
| Vertici indicizzati glTF | 116.769 | 122.019 | +5.250 |
| Primitive / materiali | 3 / 3 | 4 / 4 | +1 / +1 |
| Immagini | 3 | 6 | +3 |
| Texel di base | 786.432 | 2.359.296 | +1.572.864 |
| GLB in byte | 7.208.452 | 8.437.128 | +1.228.676 |

L’atlante dedicato `Court09-wall-*` comprende colore JPEG 1024 × 1024, normale PNG 512 × 512 e rugosità/metallicità PNG 512 × 512. A quattro byte per texel, senza compressione né mipmap, le tre mappe aggiungerebbero 6 MiB. Memoria effettiva e tempi in UE restano da misurare. La geometria della cinta passa da 260 a 652 solidi nello stesso nodo.

[build.py](build.py) identifica il perimetro per quote e dimensioni nel GLB originale. [wall.py](wall.py) genera geometria e mappe da parametri. Le 756 parti della pavimentazione, comprese le fasce chiare, conservano posizione, normali, UV e tangenti per tutti i 45.360 triangoli. Identici anche i tre materiali preesistenti, le loro immagini, il nodo e gli ingombri. Il generatore scrive un file separato. La logica di lettura e di controllo riprende il [precedente studio Veyr](https://github.com/eidolon-game/eidolon-main/tree/255a51649372993940a3aa42aed6482cdc95cb89/ContentSource/ReviewVeyrDoor) e il set deriva dallo [studio della Gilda](https://github.com/eidolon-game/eidolon-main/tree/fb97d0805950ce320ae9d89e30029aa21f6d7930/ContentSource/ReviewGuildStandard).

## Riproduzione

[Manifest](manifest.json) · [SHA-256](SHA256SUMS) · [Confronto di tutte le bozze precedenti](proof/imports.json)

Dalla radice della revisione, con Bash, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, Blender 4.3.2 Cycles CPU, FFmpeg e ffprobe 7.1.5 e DejaVu Sans Bold. AgX, 32 campioni per le immagini, 8 per fotogramma della clip.

```bash
set -e
d=ContentSource/ReviewValdrisWall
src=ContentSource/FirstDescent/SM_Descent_Court.glb
out=$(mktemp -d)
(cd "$d" && sha256sum -c SHA256SUMS)
python -B "$d/build.py" "$out/Court.glb"
cmp "$out/Court.glb" "$d/Court.glb"
python -B "$d/verify.py" "$out/Court.glb" "$out/checks.json" "$d/proof"
cmp "$out/checks.json" "$d/proof/checks.json"
render_court_wall() {
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/render.py" -- "$@"
}
for label in before after
do
    asset="$src"
    if [ "$label" = after ]; then asset="$out/Court.glb"; fi
    render_court_wall "$asset" "$out/proof" "$label" still
    render_court_wall "$asset" "$out/frames" "$label" film
done
render_court_wall encode "$out/frames" "$out/proof"
python -B "$d/verify.py" "$out/Court.glb" "$out/rebuilt.json" "$out/proof"
```

Il confronto preventivo si rigenera separatamente con `python -B "$d/imports.py" "$out/imports.json"` se le otto revisioni di [imports.py](imports.py) sono presenti nella copia Git. Lo script legge i blob locali senza scaricare file. Le impronte delle prove consegnate si controllano con `SHA256SUMS`. Metadati, campionamento e compressione di una nuova ripresa possono dipendere dall’ambiente.

**Import UE e partita NON ESEGUITI.** Studio Cloud in attesa della revisione di Simba.
