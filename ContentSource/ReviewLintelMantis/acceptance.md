# Ripetere il confronto della Mantide

## Quale modello è stato misurato

| Versione | Identità |
|---|---|
| [Voce storica di finitura](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/migration/file.tsv#L1779) | Blob Git `994ff01efad9c0ce68211173c42747d3b7ee1ce0` |
| A · `Reference.glb` rigenerato | Blob Git `f8f9d6855693d88aff82ea1441ff9cfc0a4d936d` |
| A · SHA-256 | `badfda4214d42405495935931c41fcf8303c48b2f6e50a4eec032e238fd676f8` |
| B · [Bozza ceb3420](https://github.com/eidolon-game/eidolon-main/blob/ceb34200e0cda4c3415decf9a81ba2b44096ee37/ContentSource/ReviewLintelMantis/LintelMantis.glb), `Draft.glb`, SHA-256 | `34a8d910da0e7d03fa31328b1411c1623774cfac2d39871b57e84c8949e370fc` |
| C · [LintelMantis.glb](LintelMantis.glb), SHA-256 | `b79c215a9381a3c0181949a5e2c3550ee2351a6bb596f5ba0278f191cf54d2cf` |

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
sha256sum "$w/ordered.glb" "$w/Reference.glb" "$w/Draft.glb" "$w/LintelMantis.glb"
git hash-object "$w/Reference.glb"
cmp "$d/LintelMantis.glb" "$w/LintelMantis.glb"
mantis_blender() {
    local script=$1
    shift
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/$script.py" -- "$@"
}
mantis_blender verify "$w/Reference.glb" "$w/Draft.glb" "$d/LintelMantis.glb" "$w/readback"
cmp "$w/readback/checks.json" "$d/proof/checks.json"
cmp "$w/readback/samples.csv" "$d/proof/samples.csv"
mantis_blender render "$w/Reference.glb" "$w/a" A all
for mode in all motion; do
    mantis_blender render "$w/Draft.glb" "$w/b" B "$mode"
    mantis_blender render "$d/LintelMantis.glb" "$w/c" C "$mode"
done
bash "$d/movie.sh" "$w/b" "$w/c" "$w/motion.mp4"
```

`distance_A0.png` corrisponde a `proof/distance_before.png`. Per B, `close_B.png`, `perch_B.png` e `distance_B.png` corrispondono ai tre `*_after.png` del primo studio. La rilettura ha riprodotto i pixel RGB di questi quattro file senza sostituirli. Gli altri render dello studio A/B restano al [commit di B](https://github.com/eidolon-game/eidolon-main/blob/ceb34200e0cda4c3415decf9a81ba2b44096ee37/ContentSource/ReviewLintelMantis/acceptance.md). Per verificare i pixel a prescindere dai metadati PNG, usare `ffmpeg -v error -i file.png -pix_fmt rgb24 -f rawvideo - | sha256sum`. Se cambiano le impronte dei GLB, conservare le versioni degli strumenti e chiarire lo scarto prima di associare i risultati a un altro file.

## Verifica esterna

- **Passo B.** [rig.py](rig.py) riapre A, sostituisce i profili delle lame e gli otto denti, aggiunge le due coppe al polso e porta l’anello terminale dei sei piedi fino al piano. Radice fissa e due catene da tre ossa. Sei canali di rotazione, 58 chiavi da 0 a 57 a 60 Hz, un peso per vertice. La compattazione elimina le tracce costanti verificate e il genitore identità della mesh. Le tangenti restano su tutte le superfici con mappa delle normali.
- **Passo C.** [finish.py](finish.py) interviene nella stessa costruzione prima dell’unione delle parti. Mantiene nucleo toracico, testa, antenne, mandibole, ali, addome, zampe e tendini. Sostituisce cilindro e coste con quattro placche, raccorda le spalle e sagoma gomiti, coppe e occhi. Le variazioni di colore usano `COLOR_0` RGBA8 normalizzato opaco su chitina, placche e occhi. Il canale occupa 101.460 byte di dati. Si eliminano i canali bianchi superflui. Sugli occhi la rugosità scende da 0,45 a 0,273 e la tinta varia verso i bordi. Verificare i riflessi con l’illuminazione effettiva.
- **Budget di #146.** Limiti rispetto ad A di +4.000 triangoli e +3 MiB. C ha 2.208 triangoli in meno e 469.256 byte in più di A. Rispetto a B diminuiscono entrambi. Le 14 immagini mantengono le stesse impronte. L’esportatore segnala nodi immagine multipli per texture. Il controllo dei sei materiali con mappe include parametri, associazioni per SHA-256 e campionatori in A, B e C. Khronos glTF Validator 2.0.0-dev.3.10, `validateBytes`, limite 20.000 messaggi. A ha 0 errori, 0 avvisi e 8 note su UV e tangenti inutilizzate. B e C hanno zero segnalazioni.
- **Movimento.** [verify.py](verify.py) riapre i tre GLB separatamente. Confronta in B e C gerarchia, matrici inverse di bind, tempi e rotazioni per impronta. Campiona la deformazione a 120 Hz incluse le mezze chiavi e confronta le coordinate dei triangoli di entrambe le lame in tutte le 115 pose. Il [CSV](proof/samples.csv) riporta una serie per versione. Le grandezze coincidono in ogni riga corrispondente. Il [JSON](proof/checks.json) include le impronte e i 51 elementi di A controllati in C per posizione dei vertici, incluse le quattro parti delle antenne. Lo scarto massimo dei punti conservati è inferiore a 0,001 mm.
- **Preavviso.** Al fotogramma 46 i due vertici inizialmente più alti delle lame si sono abbassati di 107,50 cm. Distanza minima fra punte 47,87 cm. Il profilo superiore proiettato scende di 31,82 px rispetto ad A nella vista dal percorso. Gli appoggi di A erano a +8,615 mm. In B e C lo scarto massimo assoluto dei sei minimi dal piano è inferiore a 0,001 mm. Il gruppo fisso ha spostamento nullo.
- **Contatti.** In tutte le 115 pose le superfici dei sei innesti adiacenti, comprese le spalle, si sovrappongono come previsto. Il test triangolare sulle coppie elencate nello script non rileva incroci fra lame, né delle lame con corpo o braccia superiori. Non esclude tutte le compenetrazioni interne. Rispetto al vano ricostruito in asse restano almeno 11,70 cm di lato, 12,54 cm dietro e 50,60 cm in alto. La mesh rimane arretrata dal bordo anteriore di almeno 24,67 cm. Rotazione verso bersagli laterali e uscita dalla mensola non provate.
- **Immagini.** [render.py](render.py) mantiene scala metrica, origine al piano della mensola, asse −Y locale verso ovest di mappa. Mensola 2 × 2 m a 1,80 m sul pavimento. Soffitto della stanza a 4,20 m. Camere e luci comuni per coppia, Cycles CPU, AgX, seme 177, 26 campioni per ritratto, 20 per le altre viste 1280 × 720 e 5 per ciascuna vista 640 × 360 del filmato. Nessun compositing o denoise. La misura del profilo usa la proiezione dei vertici senza test di occlusione. [movie.sh](movie.sh) affianca B e C. Didascalie fuori campo, fotogrammi ripetuti per il rallentatore. File da 514 fotogrammi a 60 Hz (8,57 s con pause).

## Prova da affidare a Brendon

**Import Unreal 5.9.0, gioco e profilazione NON ESEGUITI.** Nessuna integrazione durante lo studio.

1. Verificare commit e impronta in [#146](https://github.com/eidolon-game/eidolon-main/issues/146). In isolamento controllare unità, orientamento, bind, tangenti, colori, normali, sette ossa, campionamento e durata. Assicurarsi che i tre materiali moltiplichino il colore di base per `COLOR_0` lineare e che gli altri quattro conservino la tinta. Confrontare gli occhi su fondo chiaro e in ombra. Misurare memoria delle mappe, mipmap, costo di skinning e rendering con gli altri attori. Valutare LOD.
2. Verificare la distanza fra il piano di appoggio e la [quota dell’attore di 60 cm sul marker](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Dungeons/EidolonLintelGameMode.cpp#L4-L11). Controllare la [scala 1,15 × 0,93 × 0,74](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Dungeons/EidolonLintelMantis.cpp#L20-L48), le lame provvisorie e il marker. Sovrapporre gli elementi attuali al rig duplicherebbe il segnale. Lo studio usa scala 1 e nessun proxy aggiunto.
3. Nel percorso autorizzato provare lettura dalla camera effettiva con il protagonista, ombre, suono, blocco del bersaglio, schivata laterale e spazio alle estremità della mensola. Verificare il [raccordo ancora da definire](checkpoint.md) al moto di picchiata di 0,42 s, l’uscita oltre il bordo prima del calo in quota, collisioni, atterraggio e recupero. Tenere separati l’esito di import e quello di gioco.
