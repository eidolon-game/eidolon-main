# Ripetere la prova · Zecca d’ossario

## Identità del confronto

| Oggetto | SHA-256 |
|---|---|
| [GLB dettagliato S06 nel registro storico](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/studio/production/recupero-s06/FONTI.md#L27) | `3b734ec28da25dce1c810d82b9f4d538e4b17eca5a81edf08ccd8f1114003e6e` |
| A · `Reference.glb` generato per questa prova | `f31f1283eae0ada38f601fabbdae95a812d7b015ca50808ebbf4b2e15a6eb0ac` |
| B · [OssuaryTick.glb](OssuaryTick.glb) | `5fc55a028c0db2d23222fefee3023c76415d709eef8016bbe8f0a3763354a0b2` |

Il controllo deriva dai quattro sorgenti originali [tracciati nella migrazione](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/migration/file.tsv#L2694-L2700), fissati in [build.py](build.py) e [manifest.json](manifest.json). Il GLB storico ha un’impronta diversa. Il confronto con la [scheda storica](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/recovery/secondary/tick/proof/binary.json) restituisce gli stessi 16.785.772 byte, conteggi di triangoli, vertici, ossa, materiali e SHA-256 di BC, N e ORM per A. [Un precedente reimpacchettamento](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/recovery/secondary/tick/proof/repack.json) segnalava uno scarto sulle tangenti. La causa della differenza attuale resta indeterminata. Tutte le differenze A/B qui riportate usano A rigenerato.

## Procedura esterna

Linux Cloud, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, Blender 4.3.2 CPU con importatore glTF, FFmpeg 7.1.5 con libx264, drawtext e DejaVu Sans. Dalla radice del checkout del commit della bozza, con le ricette S06 disponibili e una cartella temporanea nuova fuori dal repository, eseguire in Bash quanto segue.

```bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
d=ContentSource/ReviewOssuaryTick
w=$(mktemp -d)
(cd "$d" && sha256sum -c SHA256SUMS)
python3 -B "$d/build.py" "$w"
sha256sum "$w/Reference.glb" "$w/OssuaryTick.glb"
cmp "$w/OssuaryTick.glb" "$d/OssuaryTick.glb"
tick_blender() {
    local script=$1
    shift
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/$script.py" -- "$@"
}
tick_blender verify "$w/Reference.glb" "$d/OssuaryTick.glb" "$w/result"
cmp "$w/result/checks.json" "$d/proof/checks.json"
cmp "$w/result/contacts.csv" "$d/proof/contacts.csv"
for mode in all motion; do
    tick_blender render "$w/Reference.glb" "$w/a" before "$mode"
    tick_blender render "$d/OssuaryTick.glb" "$w/b" after "$mode"
done
bash "$d/movie.sh" "$w/a" "$w/b" "$w/motion.mp4"
```

Se le impronte divergono, conservare ambiente e file di controllo e chiarire lo scarto prima di attribuire le misure a un altro GLB. I PNG di Blender includono metadati variabili. Per confrontare i pixel usare `ffmpeg -v error -i file.png -pix_fmt rgb24 -f rawvideo - | sha256sum`. Le due viste iniziali del filmato, prima della compressione, hanno lo stesso SHA-256 RGB `a8f22d481aed5d88a9825dff85a15c32e79205a5fc833203eb241f5a09815953`.

## Cosa controllare

- **File.** [verify.py](verify.py) confronta i dati binari e gli accessori della camminata completa di 15 s, le primitive, i nodi, la skin e i pesi. Solo 264 indici di influenza a peso zero sono azzerati. Aggiunti i sette target delle viste di buffer e distinti i nomi delle immagini `T_Tick17_*`. Validator Khronos glTF 2.0.0-dev.3.10 con `validateBytes` e `maxIssues=20000` su A restituisce 0 errori, 264 avvisi `ACCESSOR_JOINTS_USED_ZERO_WEIGHT` e 7 suggerimenti `BUFFER_VIEW_TARGET_MISSING`. Su B tutti i conteggi sono zero.
- **Moto.** I due GLB si aprono in sessioni di dati pulite. A usa il riposo della camminata. B anima 28 rotazioni e la traslazione dello scudo, radice fissa. [windup.py](windup.py) risolve otto catene a due segmenti con bersagli fissi. Il corpo si alza brevemente, arretra e si abbassa, poi si assesta negli ultimi istanti. Nessun ciclo automatico e nessuna variante dell’attacco.
- **Campionamento.** [CSV](proof/contacts.csv) a 120 Hz, 79 pose incluse le mezze chiavi, da 0 a 0,65 s per versione. Scarto iniziale di tutti i vertici pari a 0 mm. Per ogni uncino si seguono i 25 vertici dominati da `Hook` sotto 0,1 mm alla partenza. Massimo spostamento 3D 0,04612 mm, quota minima della mesh −0,02253 mm. Si tratta di un piccolo scostamento tra chiavi. Limiti di studio inferiori a 0,5 mm di scorrimento e 0,2 mm di penetrazione.
- **Deformazioni.** Per ciascuna posa si confrontano le 28 coppie di zampe distinte sui triangoli assegnati per peso dominante. Nessuna sovrapposizione rilevata. Le 1.392 facce che toccano gli 808 vertici a pesi misti conservano fra 0,594 e 1,389 volte l’area iniziale. Il controllo non esclude ogni contatto interno con scudo o mandibole né misura forze.
- **Inquadrature.** [render.py](render.py) applica per coppia gli stessi parametri, scala metrica, luci fisse e AgX. Cycles, seme 177, 24 campioni per PNG a 1280 × 720, fotogramma 33 su 60 Hz. Il profilo proiettato deriva dai vertici in camera senza test di occlusione. Filmato su piano libero a 640 × 360 per lato, 6 campioni, 40 pose per clip. Nessun denoise o compositing. [movie.sh](movie.sh) affianca le due viste, scrive fuori dalle immagini, tiene gli estremi e ripete fotogrammi al rallentatore. Il file contiene 406 fotogrammi a 60 Hz. Valutare i dettagli sulle immagini fisse.

## Prova ancora richiesta a Brendon

**Import Unreal 5.9.0, riproduzione in gioco e profilazione · NON ESEGUITI.** Nessuna build o modifica runtime in Cloud.

1. Confermare commit, percorso e impronta nel [ticket #144](https://github.com/eidolon-game/eidolon-main/issues/144). Importare separatamente dai pacchetti S06. Controllare unità, 29 ossa, assi, bind, tangenti, BC sRGB, normale +Y e relativo canale verde, ORM lineare, materiale unico, due clip e campionamento. La camminata diagnostica contiene uno spostamento di radice che non va sommato a quello del controller. Il LOD1 storico resta fuori dalla consegna.
2. Verificare la [quota di spawn](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Dungeons/EidolonAuthoredAbyssGameMode.cpp#L218-L220) a [30 cm sul marker](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Dungeons/EidolonOssuaryGameMode.cpp#L4-L11) e le [scale dell’attore](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Dungeons/EidolonOssuaryTick.cpp#L10-L76) di 0,72 × 0,78 × 0,50 a riposo e 0,80 × 0,76 × 0,33 in carica. Applicarle al rig introdurrebbe un secondo schiacciamento. Lo studio mantiene gli appoggi a terra e la scala 1. In asse restano almeno 13,36 cm per lato e 66,33 cm sopra nella proiezione sul varco. Mancano prova di attraversamento, rotazione verso il bersaglio, collisioni e verifica con l’attore.
3. Nella discesa successiva autorizzata verificare la lettura dal percorso reale con protagonista, illuminazione della mappa, occlusioni e audio. Controllare la fase di direzione bloccata, i 650 ms disponibili e il raccordo al salto di 320 ms, la schivata laterale, il recupero e le condizioni di ripresa. Salto, atterraggio e aggancio alla pietra non sono animati qui. Misurare costo di skinning, memoria, LOD, mipmap e tempi con gli altri attori presenti. Tenere separati import, prova di gioco e decisione artistica nel ticket.
