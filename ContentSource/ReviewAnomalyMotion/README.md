# Prima Discesa · il punto da esaminare dopo il varco

[Studio 12 · #134](https://github.com/eidolon-game/eidolon-main/issues/134) · **[Movimento A/B](proof/motion.mp4)** · [Anomaly.glb](Anomaly.glb) · [Misure](proof/checks.json) · [Indice](checkpoint.md) · [Verifica per Brendon](acceptance.md)

Nella [regia proposta, tratto A–B](https://github.com/eidolon-game/eidolon-main/blob/ecc81672d209046dd999cc84a1860a8d53000ad2/docs/game/prima-discesa-regia-cinque-minuti.md#storyboard), a circa 01:00–01:28 della campagna il giocatore deve riconoscere il punto da esaminare sulla sinistra e ritrovare l’arco di risalita. La prova isolata #103 si ferma prima. Questo studio riguarda esclusivamente le **26 particelle dell’anomalia** già animate nel prototipo web. Nessun cambiamento a mappa, attori, marker, obiettivi, interazioni o tempi.

## Due GLB reimportati a camera fissa

| A · Moto originale su un piano | B · Revisione localizzata sulla parete |
| --- | --- |
| [![A dal varco](proof/approach_before.png)](proof/approach_before.png) | [![B dal varco](proof/approach_after.png)](proof/approach_after.png) |
| [![A dalla spalla](proof/shoulder_before.png)](proof/shoulder_before.png) | [![B dalla spalla](proof/shoulder_after.png)](proof/shoulder_after.png) |
| [![A nel dettaglio](proof/detail_before.png)](proof/detail_before.png) | [![B nel dettaglio](proof/detail_after.png)](proof/detail_after.png) |

La camera, la luce, il pivot, la scala e la chiave **40 a 1,60 s** sono comuni in ogni coppia. Distanze in pianta dal centro del paramento a circa **5,02 m** dal varco, **4,22 m** dalla spalla e **2,12 m** da vicino. Focali 18, 18 e 20 mm su 36 mm. Nella [clip](proof/motion.mp4) la vista dalla spalla è sopra e il dettaglio sotto. Il movimento viene dai due file esportati. La camera resta ferma.

### Tre differenze da guardare

1. **Localizzazione.** Gli ovali di A attraversano tutta l’altezza della parete senza seguire la pietra. A metà evento ordino le particelle per quota. Undici diventano scie sui sei giunti orizzontali e cinque verticali centrali. La luce sale con ritardi diversi e si ritira dal basso. Il muro resta fermo.
2. **Profondità.** In A le particelle hanno due raggi fissi e la stessa tinta. In B le altre quindici mantengono la salita, si allontanano dal muro e perdono luminosità sui bordi. La distanza fra il centro più vicino e quello più lontano nel tempo raggiunge 46,4 cm. L’atlante ha un solo materiale con alfa ed emissione.
3. **Rientro.** Gli ovali di A tornano alla base ancora visibili. I quindici elementi liberi di B si riducono prima di tornare. Anche l’inizio e la fine di B sono a scala minima, per lasciare l’arco come riferimento alla ripresa. La durata di 3,2 s prende spunto dal [tempo dell’effetto web](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/web/first-descent/src/world.js#L118-L124). Una sola attivazione di studio, senza collegamento a eventi di gioco.

### Fonte e limiti del confronto

[Originale](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/web/first-descent/src/art.js#L230-L239) · [Origine degli effetti](../../Studio/Tools/web/first-descent/README.md#L52-L54) · [Registro](../../docs/studio/production/asset-register.md#L33) · [Manifesto](manifest.json) · [Impronte](SHA256SUMS)

[trace.mjs](trace.mjs) verifica l’impronta di `art.js` e la corrispondenza nel bundle. Isola il ciclo grafico e la funzione deterministica `rand`. Non avvia il gioco. [build.py](build.py) genera A in una cartella temporanea e B da [motion.py](motion.py). In A posizioni e raggi dei 26 ovali coincidono con gli 81 campioni. In entrambi un’unità locale equivale a un metro. A è posto 25,3 cm davanti al piano del pivot del modulo. Colore e bordi passano attraverso una texture e l’emissione del GLB. Il confronto esclude il bagliore generale, il rombo dell’interazione e la deformazione dello schermo. Non riproduce l’intero Canvas.

Il [set esterno](render.py) riprende gli assi, la parete e le viste di [#113](https://github.com/eidolon-game/eidolon-main/blob/86ce85a4c02ac785e16d1876e33fc754188a8fd6/ContentSource/FirstDescentStone/render.py#L154-L193). Il supporto coincide con l’origine della parete a (−2,68, −3,10, 0) m, ruotata di 90° attorno a Z nel set. L’asse X locale corre verso l’uscita. L’ancora della missione resta indipendente. Il candidato contiene solo l’effetto. Nessun modulo del kit è incluso. La vista dalla spalla è una posizione di laboratorio senza attore. I risultati non misurano la capacità dei giocatori di trovare il percorso.

## Budget per attivazione

| Dato del GLB | A | B |
| --- | ---: | ---: |
| Byte | 36.988 | 125.772 |
| Nodi con mesh / triangoli con istanze | 26 / 52 | 26 / 52 |
| Mesh distinte / materiali | 1 / 1 | 5 / 1 |
| Immagine RGBA | 64² | 256² |
| Canali di animazione | 26 | 52 |
| Chiavi per canale / durata | 81 / 3,2 s | 81 / 3,2 s |

B resta entro 128 KiB, 1.000 triangoli, un materiale e una texture 256². Richiede **88.784 byte in più** rispetto alla trasposizione piana. I costi principali da verificare sono la trasparenza, le sovrapposizioni e le trasformazioni dei 26 nodi. Le due rappresentazioni GLB non misurano le prestazioni del Canvas o del motore.

## Riproduzione

Bash, Node 24.22.3, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, Blender 4.3.2 Cycles CPU, FFmpeg/ffprobe 7.1.5 e DejaVu Sans Bold. Partire dalla radice del checkout con il commit di #113 disponibile. Le quattro copie di contesto restano temporanee.

```bash
set -e
d=ContentSource/ReviewAnomalyMotion
o=$(mktemp -d)
kit=86ce85a4c02ac785e16d1876e33fc754188a8fd6
mkdir "$o/context" "$o/proof"
(cd "$d" && sha256sum -c SHA256SUMS)
for m in Arco Parete Pilastro Lastricato; do
    git show "$kit:ContentSource/FirstDescentStone/SM_A01_$m.glb" > "$o/context/$m.glb"
done
python -B "$d/build.py" "$o/A.glb" "$o/B.glb"
cmp "$o/B.glb" "$d/Anomaly.glb"
python -B "$d/verify.py" "$o/B.glb" "$o/context" "$o/checks.json" "$d/proof"
cmp "$o/checks.json" "$d/proof/checks.json"
render_anomaly() {
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/render.py" -- "$@"
}
for label in before after; do
    file="$o/A.glb"
    if [ "$label" = after ]; then file="$o/B.glb"; fi
    render_anomaly "$file" "$o/context" "$o/proof" "$label" still
    for view in shoulder detail; do
        render_anomaly "$file" "$o/context" "$o/frames" "$label" "$view"
    done
done
render_anomaly encode "$o/frames" "$o/proof/motion.mp4"
python -B "$d/verify.py" "$o/B.glb" "$o/context" "$o/rebuilt.json" "$o/proof"
```

Con gli undici commit già disponibili in Git, `python -B "$d/imports.py" "$o/imports.json"` ripete il [censimento delle dipendenze](proof/imports.json). I pixel rigenerati possono variare fra ambienti.

**Import UE 5.9.0 e partita NON ESEGUITI.** In attesa della revisione di Simba.
