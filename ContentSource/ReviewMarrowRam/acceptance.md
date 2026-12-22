# Come ripetere la prova dell’Ariete

## Identità e origine

| Passaggio | Impronta |
|---|---|
| [Catalogo storico escluso nella migrazione](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/migration/file.tsv#L1785) | Blob Git `90ee177dd95147b43f1b0f242ecb25f00bc743e5` |
| A · `Reference.glb` rigenerato | Blob Git `9bddbce01d67fa382f315a0b036b8949d46f0221` |
| A · SHA-256 | `e16c48dacbdb8269de3afd28d0ae8fb5fb76ea6ef29e6cc965222dc010a7b946` |
| B · [MarrowRam.glb](MarrowRam.glb), SHA-256 | `01a1ca6f3953324bbb46b734e3536bde89835055e2ad3a608a4d8c104ec88a99` |

Il controllo è la ricostruzione statica PBR dai [sei script originali del repository](manifest.json). Differisce dal blob storico. La causa precisa resta indeterminata. Il file escluso non è stato usato. La [ricetta](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/scripts/creatures/make_marrow_ram.py#L12-L102) richiama i metodi comuni per forme, luci, anteprima e superficie a sezioni. Solo la funzione dell’Ariete viene eseguita. L’ordine dei vertici e dei triangoli delle 43 sfere viene stabilizzato prima delle [mappe a 1024](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/scripts/assets/refine_catalog_surfaces.py#L116-L158) e della [finitura specifica](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/scripts/creatures/refine_catacomb_armor.py#L301-L317). [build.py](build.py) conserva il verso delle facce e ricalcola le normali lisce delle sfere pesate per angolo. La preview intermedia del generatore resta fuori dal confronto.

## Procedura esterna

Linux Cloud, Blender 4.3.2 CPU con glTF, Python 3.12.14, NumPy 2.3.5, Pillow 13.0.0. Per il filmato servono FFmpeg 7.1.5 con drawtext, libx264 e DejaVu Sans. Dalla radice del checkout della bozza, in Bash, con i sorgenti indicati nel manifesto disponibili.

```bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
d=ContentSource/ReviewMarrowRam
w=$(mktemp -d)
export BLENDER_USER_EXTENSIONS="$w/extensions"
mkdir -p "$BLENDER_USER_EXTENSIONS"
(cd "$d" && sha256sum -c SHA256SUMS)
python3 -B "$d/build.py" "$w"
git hash-object "$w/Reference.glb"
sha256sum "$w/"*.glb
cmp "$w/MarrowRam.glb" "$d/MarrowRam.glb"
ram_blender() {
    local script=$1
    shift
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/$script.py" -- "$@"
}
ram_blender verify "$w/Reference.glb" "$d/MarrowRam.glb" "$w/reimport"
cmp "$w/reimport/checks.json" "$d/proof/checks.json"
cmp "$w/reimport/samples.csv" "$d/proof/samples.csv"
for mode in all movie; do
    ram_blender render "$w/Reference.glb" "$w/a" A "$mode"
    ram_blender render "$d/MarrowRam.glb" "$w/b" B "$mode"
done
bash "$d/movie.sh" "$w/a" "$w/b" "$w/motion.mp4"
```

Gli intermedi restano fuori dal repository. Per confrontare i pixel escludendo i metadati dei PNG usare `ffmpeg -v error -i file.png -pix_fmt rgb24 -f rawvideo - | sha256sum`. Riferire eventuali scarti di rendering separatamente dall’identità dei GLB.

## Cosa verifica il test

- **Sorgente animata.** [rig.py](rig.py) legge A, sagoma gli otto mezzi zoccoli e fa seguire alle 24 fibre le superfici dei quattro ginocchi. Il resto della geometria in posa iniziale viene confrontato con A per prossimità dei vertici. Scarto massimo inferiore a 0,001 mm. Corpo, capo e quattro catene di tre ossa hanno una radice comune fissa. Un solo peso per vertice. Le articolazioni rigide possono ancora mostrare giunzioni in primo piano.
- **Tempi.** `Ram19_TwoScrapes_115` contiene 70 chiavi per canale a 60 Hz, da 0 a 69 inclusi. Quattordici rotazioni e una traslazione locale del corpo. La fase sinistra occupa 0–0,60 s e la destra 0,60–1,15 s. Il profilo di accelerazione, il trasferimento di peso e la corsa di ogni zoccolo sono proposte dello studio. Si derivano ordine e durata dalle [pose](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Dungeons/EidolonMarrowRam.cpp#L121-L135) e dalle [regole](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Dungeons/EidolonMarrowRamRules.h#L8-L18).
- **Contatto.** [verify.py](verify.py) riapre A e B separatamente. Campiona B a 120 Hz comprese le mezze chiavi. Le [139 righe](proof/samples.csv) riportano i minimi degli zoccoli, lo spostamento longitudinale medio, la punta del cuneo e l’ingombro. Per i tre piedi di sostegno si usa la deriva massima di qualsiasi vertice rispetto all’inizio. Per lo zoccolo attivo si controlla la quota dei vertici della suola durante il tratto arretrato. Prima versione scartata per penetrazione di 4,83 mm. Nella versione consegnata la rotazione inizia dopo il sollevamento e il minimo è −0,2594 mm arrotondato per eccesso in valore assoluto.
- **Esito.** [Misure complete](proof/checks.json). Alzate di 17,34 e 17,33 cm. Raschiate ai fotogrammi 21–33 e 56–67. Proiezione dal punto d’incontro di circa 57 px di alzata e 148 px di calo finale della punta su 720 px. Sono proiezioni geometriche senza test di occlusione. Alle 70 chiavi, 13 coppie di parti adiacenti mantengono sovrapposizione delle superfici. Nessun incrocio tra zoccoli o con capo e busto. Il test non copre tutte le autointersezioni.
- **Budget.** Tetti interni di incremento su A pari a 4.000 triangoli, 4 MiB e massimo 16 ossa. Nessuna nuova immagine. L’esportatore avverte che più nodi concorrono ad alcune texture. Impronte dei sei contenuti immagine, associazioni, materiali, campionatori e tangenti sulle parti mappate sono controllati sul GLB. Khronos glTF Validator 2.0.0-dev.3.10, `validateBytes` con limite di 20.000 messaggi. A ha zero errori, zero avvisi e quattro note sulle tangenti e UV degli occhi senza texture. B elimina tali attributi e le tracce costanti verificate. Zero segnalazioni su B.
- **Riprese.** [render.py](render.py) mantiene scala 1 in metri, suolo a quota zero e direzione locale −Y lungo la carica. La corsia riprende le dimensioni principali del portico su una ricostruzione isolata con camera a 1,42 m. La traversa è dietro la camera. Profilo e tre quarti usano un fondale neutro. Cycles CPU, AgX, seme 177, 16 campioni a 1280 × 720 per le immagini, 5 a 640 × 360 per lato nel filmato. Nessun compositing o denoise. [movie.sh](movie.sh) affianca la posa statica alle chiavi di B con didascalie fuori campo, pause e un passaggio rallentato. 585 fotogrammi a 60 Hz, 9,75 s.

## Passaggio a Brendon dopo QA

**Unreal 5.9.0, gioco e profilazione non eseguiti.** Verificare commit e SHA-256 su [#148](https://github.com/eidolon-game/eidolon-main/issues/148) prima di ogni eventuale prova isolata.

1. Controllare orientamento, unità, radice, 15 ossa, durata delle fasi, compressione delle chiavi, appoggi, riflessi, mipmap e tangenti. Misurare memoria, skinning e costo insieme agli altri attori. Valutare LOD.
2. Verificare i [58 cm aggiunti alla comparsa](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Dungeons/EidolonMarrowRamGameMode.cpp#L25), la [scala dell’attore 1,46 × 1,14 × 0,88 e le forme provvisorie](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Dungeons/EidolonMarrowRam.cpp#L19-L42). Non sovrapporre il segnale dei proxy alla clip. L’ingombro laterale raggiunge 1,002 m dall’asse a scala unitaria. Verificare anche rotazioni oblique, bordo della passerella e vie di fuga.
3. [Il codice](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Dungeons/EidolonMarrowRam.cpp#L80-L109) fissa la direzione all’inizio. Provare leggibilità con il protagonista e la camera effettiva, tempo per la schivata, transizione alla carica di 0,75 s, collisione con la traversa, arresto libero, recupero e fermo. Nessuna di queste interazioni è simulata qui.
