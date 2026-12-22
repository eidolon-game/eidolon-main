# Prima Discesa · L’imbocco dell’Abisso a Valdris

[Studio 10 · #130](https://github.com/eidolon-game/eidolon-main/issues/130) · [Confronto in movimento, 2 s](proof/approach.mp4) · [GLB](Descent.glb) · [Misure](proof/checks.json) · [Indice delle bozze](checkpoint.md) · [Prove da fare in Unreal](acceptance.md)

Dalla piazza l’arco ora incornicia una rientranza buia invece di un fondo a filo delle sbarre. Avvicinandosi si distinguono le battute in ferro, le traverse ribattute e le due mensole. La facciata resta chiusa. Nella clip si muove solo la camera.

| Master | Studio 10 |
| --- | --- |
| [![Verso la soglia prima](proof/passage_before.png)](proof/passage_before.png) | [![Verso la soglia dopo](proof/passage_after.png)](proof/passage_after.png) |
| [![Piazza prima](proof/square_before.png)](proof/square_before.png) | [![Piazza dopo](proof/square_after.png)](proof/square_after.png) |
| [![Scorcio prima](proof/side_before.png)](proof/side_before.png) | [![Scorcio dopo](proof/side_after.png)](proof/side_after.png) |
| [![Traverse e fissaggi prima](proof/detail_before.png)](proof/detail_before.png) | [![Traverse e fissaggi dopo](proof/detail_after.png)](proof/detail_after.png) |

## Perché questo asset

Il [registro](../../docs/studio/production/asset-register.md#L29), la [ricetta di Valdris](../../Studio/Tools/environment/valdris_court.py#L56-L75) e il [manifesto](../FirstDescent/manifest.json) identificano il [GLB di partenza](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/ContentSource/FirstDescent/SM_Descent_Descent.glb). L’imbocco è già un [punto di interazione per la discesa](../../Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp#L227-L245). La [proposta di regia #111](https://github.com/eidolon-game/eidolon-main/blob/ecc81672d209046dd999cc84a1860a8d53000ad2/docs/game/prima-discesa-regia-cinque-minuti.md) richiama questo luogo al rientro a Valdris intorno a 1 min 40 s. La direzione effettiva della camera e la presenza dell’imbocco nell’inquadratura al rientro restano da collaudare.

Gli otto GLB di `FirstDescent` sono statici. La clip dello Strisciante è già assegnata a #101/#104. La grata delle Catacombe #119 è un altro oggetto. La [riserva](https://github.com/eidolon-game/eidolon-main/issues/130) copre unicamente la copia di Descent in questa cartella.

## Dal master al candidato

| [Diagnosi prima della modifica](https://github.com/eidolon-game/eidolon-main/issues/130#issuecomment-7937195014) | Intervento osservabile |
| --- | --- |
| Fondo a 6 mm dal retro delle aste e fianchi piatti | Spalle, volta e archi interni chiudono una rientranza profonda. I corsi girano sui fianchi. I 32 raggi fra le aste trovano il fondo a −1,68 m invece di −0,02 m lungo l’asse locale uscente. |
| Nove aste con estremità libere, tre traverse lucide senza agganci | Stesso passo di 23,9 cm. Il telaio arcuato riceve tutte le aste. Fissaggi, rinforzi dietro le sbarre e due giunti centrali. Le nuove mappe distinguono bronzo, ferro, ossido e bordi esposti. |
| Mensole rettangolari e quattro merli sospesi di 1 cm | Piastre rastremate, fasce fissate e teste scanalate. I merli entrano nella cornice di 17 mm e conservano la quota massima. |

[build.py](build.py) individua per centro 21 solidi del master e li sostituisce con le parti di [entrance.py](entrance.py). I rimanenti 83 solidi, inclusi i 40 conci dei due archi, mantengono tutti gli attributi su 4.980 triangoli. Il vano è ricavato nel blocco di fondo. Gli ingombri massimi restano 4,723 × 5,065 × 2,440 m in assi glTF. Il basalto interno è più scuro. Le tre immagini della pietra restano identiche nei byte e conservano la trama a celle visibile in primo piano. Nessuna modifica alle mappe condivise.

La gestione dei GLB e il set riprendono gli strumenti interni di [#129](https://github.com/eidolon-game/eidolon-main/tree/12829d0ff18d2b71a8f66a9fad9079ea2296cc58/ContentSource/ReviewValdrisWall). I profili e la costruzione dei materiali derivano dagli strumenti di [#127](https://github.com/eidolon-game/eidolon-main/tree/255a51649372993940a3aa42aed6482cdc95cb89/ContentSource/ReviewVeyrDoor). Nessuna geometria di altri candidati è inclusa nel GLB.

## Condizioni di confronto

[render.py](render.py) reimporta separatamente i due GLB in Blender con Court, Hall e Veyr originali. La [posa prevista](../../scripts/create_valdris_prologue.py#L108-L113) è la stessa. Si usano cinque luci d’area dello [studio di riferimento](../../Studio/Tools/environment/review_first_descent.py), cielo e sole di studio identici, AgX ed esposizione fissa. La clip confronta 48 coppie di fotogrammi a 24 fps fino alle coordinate orizzontali di `abyss_entrance`. Nessun effetto, attore o modifica della scena di gioco.

| Camera | Distanza in pianta dal pivot | Focale | Copertura prima | Dopo |
| --- | ---: | ---: | ---: | ---: |
| Soglia | 6,30 m | 22 mm | 39,81% | 39,38% |
| Piazza | 14,01 m | 31 mm | 16,40% | 16,22% |
| Scorcio | 6,23 m | 20 mm | 35,25% | 35,16% |
| Dettaglio | 1,70 m | 18 mm | 99,39% | 99,39% |

[verify.py](verify.py) misura la prima superficie visibile su 160 × 90 raggi per ripresa con sensore orizzontale da 36 mm. Il dettaglio usa una camera di studio a 1,68 m di altezza. Lo scarto preesistente di **34,2 cm** tra il fronte delle aste e quello del volume di collisione nominale richiede una [verifica con Brendon](acceptance.md).

## Budget del GLB completo

| Dato | Master | Studio 10 | Differenza |
| --- | ---: | ---: | ---: |
| Triangoli | 6.240 | 7.766 | +1.526 (+24,46%) |
| Vertici indicizzati | 11.484 | 15.489 | +4.005 (+34,87%) |
| Primitive / materiali | 6 / 6 | 6 / 6 | 0 |
| Immagini 512 × 512 | 9 | 9 | 0 |
| Texel di base | 2.359.296 | 2.359.296 | 0 |
| Byte | 3.702.668 | 3.101.932 | −600.736 (−16,22%) |

Le mappe metalliche compresse pesano meno. Il costo geometrico aumenta. Il limite di 7.800 triangoli è una scelta dello studio per contenere la crescita entro il 25%. Memoria e tempi UE restano da misurare. I nove nomi delle immagini e delle texture sono separati con il prefisso `Entrance10-` per evitare omonimie con altre bozze.

## Riproduzione

[Manifest](manifest.json) · [SHA-256](SHA256SUMS) · [Confronto di tutte le bozze precedenti](proof/imports.json)

Dalla radice della revisione, con Bash, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, Blender 4.3.2 Cycles CPU, FFmpeg e ffprobe 7.1.5 e DejaVu Sans Bold. AgX, 32 campioni per le immagini, 8 per fotogramma della clip.

```bash
set -e
d=ContentSource/ReviewAbyssEntrance
src=ContentSource/FirstDescent/SM_Descent_Descent.glb
out=$(mktemp -d)
(cd "$d" && sha256sum -c SHA256SUMS)
python -B "$d/build.py" "$out/Descent.glb"
cmp "$out/Descent.glb" "$d/Descent.glb"
python -B "$d/verify.py" "$out/Descent.glb" "$out/checks.json" "$d/proof"
cmp "$out/checks.json" "$d/proof/checks.json"
render_abyss_entrance() {
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/render.py" -- "$@"
}
for label in before after
do
    asset="$src"
    if [ "$label" = after ]; then asset="$out/Descent.glb"; fi
    render_abyss_entrance "$asset" "$out/proof" "$label" still
    render_abyss_entrance "$asset" "$out/frames" "$label" film
done
render_abyss_entrance encode "$out/frames" "$out/proof"
python -B "$d/verify.py" "$out/Descent.glb" "$out/rebuilt.json" "$out/proof"
```

Il confronto preventivo si rigenera separatamente con `python -B "$d/imports.py" "$out/imports.json"` se le nove revisioni di [imports.py](imports.py) sono presenti nella copia Git. Lo script legge i blob locali senza scaricare file. Le impronte delle prove consegnate si controllano con `SHA256SUMS`. Metadati, campionamento e compressione di una nuova ripresa possono dipendere dall’ambiente.

**Import UE e partita NON ESEGUITI.** Studio Cloud in attesa della revisione di Simba.
