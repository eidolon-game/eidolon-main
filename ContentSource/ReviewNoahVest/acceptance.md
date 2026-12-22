# Verifica esterna e passaggio QA

## Riferimento e metodo

- **Origine.** EIDOLON Development Studio, diritti riservati. [Codice migrato](../../Studio/Tools/character_art/generate_garments.py) e [scheda](../../Studio/Tools/character_art/cycle02-evidence.json#L116-L138) indicati in [file.tsv](../../docs/migration/file.tsv#L2731-L2732). Stato storico `generated_prototype` e `proposed_not_registered`. [build.py](build.py) verifica l’impronta della ricetta, invoca solo `mesh_for('noah_civilian_vest')` e verifica il GLB prima di adattarne la superficie. Nessuna generazione degli altri quattro costumi.
- **Controllo.** Il SHA-256 rigenerato coincide con quello storico, `28efdfd6dcc13d017b5881df0a31dbae609b8ec6dc19d72042b3c847bca144c0`. Sono identici i 441 vertici e i 768 triangoli attesi. Nessun archivio storico necessario. La variante consegnata ha SHA-256 `c372b9cef11f7ce840fac4cbb71bcb42f52d5934d3c92fae962d2c983a70a5b1`.
- **Blender 4.3.2.** Ogni GLB viene importato in una scena temporanea vuota. Scala unitaria e origine del generatore, metri, Y alto e +Z avanti in glTF, Z alto e −Y avanti in Blender. Le [misure](proof/checks.json) usano gli assi XYZ di Blender, quindi larghezza, profondità e altezza. L’orlo scende da 47,04 a 46,26 cm e la spalla arriva a 74,14 cm. Le chiusure sporgono sul davanti. Nessun ridimensionamento per allineare artificialmente i due contorni.
- **Confronto.** [Quattro viste](render.py), 1440 × 1040, Cycles CPU, 4 thread, seme 162, 32 campioni, due rimbalzi, AgX Medium High Contrast. Stesso fondale neutro, luci e macchina per ogni coppia. Nessuna riduzione del rumore o compositing. Distanze camera–bersaglio di 0,944, 2,061, 0,991 e 0,425 m. Il dettaglio taglia intenzionalmente il capo. La vista a 50 mm conserva una proiezione di circa 232 × 284 px per la revisione. Le camere sono di studio.
- **Formato.** Khronos glTF Validator 2.0.0-dev.3.10, zero errori e avvisi su entrambi. Il controllo ha tre suggerimenti sui buffer e un’informazione sulle UV inutilizzate. Nessuna indicazione per la revisione. Il GLB incorpora colore, normale e ORM. UV sovrapposte intenzionalmente fra pannelli, ripetizione U sulla bordatura, nessuna UV dedicata alle lightmap. JPEG 4:4:4 con perdita anche per dati lineari. Verificare artefatti di compressione, cuciture e contaminazione fra fasce con le mipmap.
- **Geometria.** [verify.py](verify.py) confronta le posizioni dei triangoli importati con i dati binari entro 0,0001 mm. Verifica aree positive, UV non degeneri, normali e tangenti della revisione, associazioni e budget. Dopo saldatura diagnostica a sette decimali in metri restano tre contorni aperti intenzionali, due giromanica e un bordo continuo attorno a scollo, davanti e orlo. Il tessuto è un foglio a doppio lato. Non è un volume chiuso.
- **Contatti statici.** Il controllo BVH separa le 16 parti secondo l’ordine dei triangoli. Nessuna coppia di triangoli senza vertici comuni si interseca all’interno di ciascuna parte nel test. Bordature, rinforzi, alamari e cordoncini si compenetrano intenzionalmente nei raccordi. Tutti i gruppi verificati presentano contatti. Il conteggio delle coppie non misura profondità, tenuta o deformazione della stoffa.

## Ripetizione in Cloud

Dalla radice della revisione, con Python 3.12.14, NumPy 2.3.5, trimesh 4.11.1, Matplotlib 3.10.8, Pillow 13.0.0. Blender 4.3.2 con Python 3.13.5, NumPy 2.2.4 e Pillow 11.1.0. Ripetibilità binaria verificabile a parità di versioni e piattaforma Linux, inclusa la libreria JPEG.

```bash
set -eu
d=ContentSource/ReviewNoahVest
tmp=$(mktemp -d)
export MPLCONFIGDIR="$tmp/mpl" PYTHONDONTWRITEBYTECODE=1
(cd "$d" && sha256sum -c SHA256SUMS)
python3 -B "$d/build.py" "$tmp"
cmp "$d/NoahVest.glb" "$tmp/NoahVest.glb"
vest_check() {
    script="$1"
    shift
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/$script.py" -- "$@"
}
vest_check verify "$tmp/Reference.glb" "$d/NoahVest.glb" "$tmp/checks.json"
cmp "$tmp/checks.json" "$d/proof/checks.json"
vest_check render "$tmp/Reference.glb" "$tmp/frames" before all
vest_check render "$d/NoahVest.glb" "$tmp/frames" after all
```

Sostituire `all` con `medium`, `front`, `back` o `close` per una sola vista. Confrontare i pixel RGB decodificati per escludere variazioni dei metadati PNG. La [finestra](proof/window.json) è una fotografia della ricognizione prima della prenotazione, separata dalle misure del modello.

## Prove ancora richieste

**Unreal 5.9.0, build e partita NON ESEGUITI** per perimetro. Nessun rig o clip nella fonte. Le quattro immagini per variante non dimostrano un movimento. Nessuna nuova scena, attore o decisione sul costume.

1. Simone e il referente artistico devono confermare la proposta e il ruolo del costume. Il profilo suggerisce 96 cm di statura e 23 cm di spalle. Non si può dedurre la vestibilità da queste sole quote.
2. Su corpo e rig dedicati autorizzati verificare giromanica, collo, sovrapposizione con la tunica, contatto degli alamari, corsa, abbraccio e gesto di risposta. Controllare pesi, spessori, clipping e deformazione in particolare presso gli scalfi. Nessun adattamento di un adulto.
3. Con Brendon, su copia di prova separata, verificare scala, asse, doppio lato, normali, sRGB solo sul colore, ORM lineare e ripetizione UV. Provare la lettura del blu nel set, lo sfarfallio del filo, ombre, mipmap, LOD, memoria e tempo GPU. Tenere distinte approvazione visiva e presenza effettiva dopo il rientro. Lasciare intatti salvataggio e prove #95/#96.
