# Ripetere il confronto della Mantide

## Quale modello è stato misurato

| Versione | Identità |
|---|---|
| [Voce storica di finitura](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/migration/file.tsv#L1779) | Blob Git `994ff01efad9c0ce68211173c42747d3b7ee1ce0` |
| A · `Reference.glb` rigenerato | Blob Git `f8f9d6855693d88aff82ea1441ff9cfc0a4d936d` |
| A · SHA-256 | `badfda4214d42405495935931c41fcf8303c48b2f6e50a4eec032e238fd676f8` |
| B · [LintelMantis.glb](LintelMantis.glb), SHA-256 | `34a8d910da0e7d03fa31328b1411c1623774cfac2d39871b57e84c8949e370fc` |

A e il blob storico della finitura differiscono. Il confronto usa A ricostruito dalla [ricetta della Mantide](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/scripts/creatures/make_lintel_mantis.py), dalle [superfici del catalogo](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/scripts/assets/refine_catalog_surfaces.py#L116-L158) a 1024 e dalla [finitura della specie](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/scripts/creatures/refine_catacomb_armor.py#L271-L299). L’originale fuori dal checkout non è stato usato come GLB di controllo. Il [manifesto](manifest.json) collega i cinque script Eidolon ai rispettivi blob su `main`. I soli metodi condivisi di costruzione, materiale e anteprima vengono caricati dal generatore della Mantide.

In due esportazioni grezze le sfere avevano ordinamento diverso e piccoli scarti delle normali. [build.py](build.py) ordina i vertici e i triangoli delle 13 sfere con lo stesso verso delle facce, conserva posizioni e UV e ricalcola le normali lisce pesate per angolo prima della finitura. Il prodotto intermedio `ordered.glb` ha SHA-256 `c7eab46af20c1b9184d7d4995b1b3be8a87dcc01d3322a817d1b0b7afc5c9b89`. Questo rende ripetibile la prova nel presente ambiente. La causa dello scarto dal blob storico rimane indeterminata.

## Procedura

Linux Cloud, Blender 4.3.2 CPU con importatore ed esportatore glTF, Python 3.12.14, NumPy 2.3.5, Pillow 13.0.0, FFmpeg 7.1.5 con libx264, drawtext e DejaVu Sans. Dalla radice del checkout della bozza, con i sorgenti del manifesto disponibili, eseguire in Bash. Gli intermedi restano nella cartella temporanea esterna. Il PNG di anteprima generato dalla ricetta storica resta escluso dalla prova.

```bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
d=ContentSource/ReviewLintelMantis
w=$(mktemp -d)
(cd "$d" && sha256sum -c SHA256SUMS)
python3 -B "$d/build.py" "$w"
sha256sum "$w/ordered.glb" "$w/Reference.glb" "$w/LintelMantis.glb"
git hash-object "$w/Reference.glb"
cmp "$d/LintelMantis.glb" "$w/LintelMantis.glb"
mantis_blender() {
    local script=$1
    shift
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/$script.py" -- "$@"
}
mantis_blender verify "$w/Reference.glb" "$d/LintelMantis.glb" "$w/readback"
cmp "$w/readback/checks.json" "$d/proof/checks.json"
cmp "$w/readback/samples.csv" "$d/proof/samples.csv"
for mode in all motion; do
    mantis_blender render "$w/Reference.glb" "$w/a" before "$mode"
    mantis_blender render "$d/LintelMantis.glb" "$w/b" after "$mode"
done
bash "$d/movie.sh" "$w/a" "$w/b" "$w/motion.mp4"
```

Per verificare i pixel a prescindere dai metadati PNG, usare `ffmpeg -v error -i file.png -pix_fmt rgb24 -f rawvideo - | sha256sum`. Se cambiano le impronte dei GLB, conservare le versioni degli strumenti e chiarire lo scarto prima di associare i risultati a un altro file.

## Verifica esterna

- **Intervento.** [rig.py](rig.py) opera sul GLB A riaperto. Sostituisce solo i due profili e gli otto denti, aggiunge due coppe al polso e prolunga l’anello terminale dei sei piedi fino al piano. Una radice fissa e due catene da tre ossa comandano spalla, piega e lama. Sei canali di rotazione, 58 chiavi da 0 a 57 a 60 Hz, un solo peso per vertice. L’esportazione mantiene le tangenti dove ci sono normali in texture. La compattazione toglie le tracce costanti verificate, il genitore identità della mesh e gli attributi inutilizzati degli occhi.
- **Budget di #146.** Limiti di incremento di 4.000 triangoli e 3 MiB. Risultato +352 e +613.972 byte. Gli SHA-256 delle 14 immagini incorporate corrispondono. L’esportatore segnala nodi immagine multipli per texture. I parametri dei sette materiali, le associazioni alle mappe per impronta e il campionatore sono stati confrontati dopo l’export. Khronos glTF Validator 2.0.0-dev.3.10, `validateBytes`, limite 20.000 messaggi. A ha 0 errori, 0 avvisi e 8 note su UV e tangenti inutilizzate. B ha zero segnalazioni.
- **Movimento reale.** [verify.py](verify.py) apre i due GLB separatamente. Su B campiona i vertici deformati a 120 Hz incluse le mezze chiavi. [CSV](proof/samples.csv) e [JSON](proof/checks.json). Al fotogramma 46 i due vertici inizialmente più alti delle lame si sono abbassati di 107,50 cm. Distanza minima tra le punte 47,87 cm. Gli appoggi di A erano a +8,615 mm. In B lo scarto massimo assoluto dei sei minimi dal piano è inferiore a 0,001 mm. Il gruppo fisso ha spostamento nullo. Alla partenza ogni vertice di A esclusi lame, denti e piedi trova un vertice di B entro 0,001 mm.
- **Contatti.** In tutte le 115 pose le superfici dei quattro innesti adiacenti si sovrappongono come previsto. Il test triangolare sulle coppie elencate nello script non rileva incroci fra lame, né delle lame con corpo o braccia superiori. Non esclude tutte le compenetrazioni interne. Rispetto al vano ricostruito in asse restano almeno 11,70 cm di lato, 12,54 cm dietro e 50,60 cm in alto. La mesh rimane arretrata dal bordo anteriore di almeno 24,67 cm. Rotazione verso bersagli laterali e uscita dalla mensola non provate.
- **Immagini.** [render.py](render.py) mantiene scala metrica, origine al piano della mensola, asse −Y locale verso ovest di mappa. Mensola 2 × 2 m a 1,80 m sul pavimento. Soffitto della stanza a 4,20 m. Camere e luci comuni per coppia, Cycles CPU, AgX, seme 177, 20 campioni per immagine 1280 × 720 e 5 per ciascuna vista 640 × 360 del filmato. Nessun compositing o denoise. La misura del profilo usa la proiezione dei vertici senza test di occlusione. [movie.sh](movie.sh) affianca la vista statica e la sequenza B. Didascalie fuori campo, fotogrammi ripetuti per il rallentatore. File da 8,55 s a 60 Hz.

## Prova da affidare a Brendon

**Import Unreal 5.9.0, gioco e profilazione NON ESEGUITI.** Nessuna integrazione durante lo studio.

1. Verificare commit e impronta in [#146](https://github.com/eidolon-game/eidolon-main/issues/146). In isolamento controllare unità, orientamento, bind, tangenti, colori, normali, sette ossa, campionamento e durata. Misurare memoria delle mappe, mipmap, costo di skinning e rendering con gli altri attori. Valutare LOD.
2. Verificare la distanza fra il piano di appoggio e la [quota dell’attore di 60 cm sul marker](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Dungeons/EidolonLintelGameMode.cpp#L4-L11). Controllare la [scala 1,15 × 0,93 × 0,74](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Dungeons/EidolonLintelMantis.cpp#L20-L48), le lame provvisorie e il marker. Sovrapporre gli elementi attuali al rig duplicherebbe il segnale. Lo studio usa scala 1 e nessun proxy aggiunto.
3. Nel percorso autorizzato provare lettura dalla camera effettiva con il protagonista, ombre, suono, blocco del bersaglio, schivata laterale e spazio alle estremità della mensola. Verificare il [raccordo ancora da definire](checkpoint.md) al moto di picchiata di 0,42 s, l’uscita oltre il bordo prima del calo in quota, collisioni, atterraggio e recupero. Tenere separati l’esito di import e quello di gioco.
