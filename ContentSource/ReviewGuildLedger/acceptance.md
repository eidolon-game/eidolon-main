# Verifica dello studio 15

## Base osservata

- [Sorgente geometria](../../Studio/Tools/recovery/guild-ledger/make.py) e [materiali](../../Studio/Tools/recovery/guild-ledger/atlas.py) tracciati nella [migrazione](../../docs/migration/file.tsv), verificati per SHA-256 prima della generazione. Il codice della revisione riusa soltanto parti delle due ricette fissate. La nuova carta e la scrittura sono generate nel sorgente. Nessuna dipendenza da font, scansioni, scene salvate o pacchetti esterni di asset.
- S05 è il **prima** di questo confronto, corrispondente al B dettagliato nella nomenclatura storica. SHA-256 storico `c1fec78640d6de213f4b163a9a59976d27e7c8d025ba97c310605b5ef5710fb3`. Controllo rigenerato `eea0f37c49da74671bbe64723f473ac06237658236ebe4d374ec43751e41dac4`. Il confronto vale per questi sorgenti e versioni di strumenti. Originale storico non confrontato direttamente.
- L’unico GLB consegnato è `GuildLedger.glb`, SHA-256 `63ad7f9811b36b4b1a13faf20cfe626a0e1214605123c8367353456688759082`. Il [banco](https://github.com/eidolon-game/eidolon-main/blob/c86348d4f3979f2aada21353f7a402f353cf881e/ContentSource/ReviewGuildDesk/GuildDesk.glb) è esterno, identico nei due set. Origine al centro della coperta, metri in Blender, Z alto, lettore sul lato −Y. Trasformazione relativa fissata dalla [riga 32](../../Studio/Tools/environment/build_first_descent_props.py#L32), (−0,33, −0,06, 1,05) m e +7° Z. Il piano di #139 è già livellato. L’offset di +1,332 mm di una prova precedente con un altro piano non è stato applicato.
- Nessuna animazione di base nel modello. Quattro coppie statiche sullo stesso set temporaneo. Blender 4.3.2, Cycles CPU, 26 campioni, seme 76, 1280 × 720, AgX Medium High Contrast, campionamento adattivo e riduzione del rumore disattivati. Leggero rumore residuo. [Proiezioni in pixel](proof/checks.json) prima del ritaglio a schermo. Il registro occupa circa 435 × 108 px nella vista di avvicinamento, con obiettivo da 50 mm.

## Misure ripetibili

- [Verifica](verify.py) dei dati GLB e degli oggetti reimportati. Posizioni uniche e conteggio triangoli corrispondenti, normali e tangenti di lunghezza unitaria entro 0,001. Nessun triangolo UV piatto o bordo aperto dopo saldatura diagnostica delle posizioni identiche. La legatura resta un insieme di componenti a contatto o sovrapposti. Il controllo non esclude ogni possibile intersezione interna.
- **Appoggio.** 49 × 33 raggi verticali all’interno della coperta, scarto minimo 0 mm. In entrambe le versioni 1.555 campioni entro 0,01 mm dal piano. I 62 residui cadono lungo le fughe a Y −170 e +20 mm, rispettivamente 30 e 32. Di questi, 29 raggi passano sotto il piano fra le assi. Nessuna sovrapposizione rilevata con triangoli del banco che superano 1.050,1 mm in quota. Misura geometrica in posa statica, senza test di collisione.
- **Inchiostro.** Nella zona d’intestazione la frazione di texel con verde sotto 105 su 255 aumenta da 8,89% a 76,35%. Nel corpo da 8,08% a 10,86%. Misura sull’atlante colore decodificato, utile a localizzare il contrasto. Non quantifica la leggibilità in partita. Il confronto visivo resta il criterio.
- Khronos glTF Validator 2.0.0-dev.3.10 su entrambi i GLB, zero errori e avvisi. Il riferimento ha cinque indicazioni informative `BUFFER_VIEW_TARGET_MISSING`. La revisione specifica gli usi dei buffer e ha zero indicazioni. Nessuna estensione richiesta o animazione. [Rapporto](proof/checks.json).

## Riproduzione in Cloud

Dalla radice di una copia isolata della revisione, con il commit #139 già disponibile. Python 3.12.14, NumPy 2.3.5, Pillow 13.0.0, SciPy 1.17.0. Python Blender 3.13.5 con NumPy 2.2.4 e Pillow 11.1.0. Il generatore originale crea anche FBX e LOD1 soltanto nell’area temporanea. Per confrontare le impronte usare la stessa piattaforma Linux e le stesse versioni.

```bash
set -eu
d=ContentSource/ReviewGuildLedger
tmp=$(mktemp -d)
(cd "$d" && sha256sum -c SHA256SUMS)
git --no-lazy-fetch cat-file blob c86348d4f3979f2aada21353f7a402f353cf881e:ContentSource/ReviewGuildDesk/GuildDesk.glb > "$tmp/counter.glb"
python3 -B "$d/build.py" "$tmp/run"
cmp "$tmp/run/GuildLedger.glb" "$d/GuildLedger.glb"
ref="$tmp/run/Reference.glb"
ledger_check() {
    script="$1"
    shift
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/$script.py" -- "$@"
}
ledger_check verify "$ref" "$d/GuildLedger.glb" "$tmp/counter.glb" "$tmp/checks.json"
cmp "$tmp/checks.json" "$d/proof/checks.json"
ledger_check render "$ref" "$tmp/counter.glb" "$tmp/frames" before all
ledger_check render "$d/GuildLedger.glb" "$tmp/counter.glb" "$tmp/frames" after all
```

Ripetere una singola vista sostituendo `all` con `approach`, `reader`, `folio` o `edge`. Confrontare i campioni RGB decodificati, poiché il PNG può contenere metadati differenti. Con i commit precedenti, la base e #113 già presenti localmente, `python3 -B "$d/imports.py" "$tmp/imports.json"` ripete il controllo sui percorsi. Confrontare il risultato con [l’inventario](proof/imports.json). Lo script non scarica gli oggetti mancanti.

## Verifica futura con Brendon

**Unreal 5.9.0, build e partita NON ESEGUITI** per perimetro dello studio. Prima serve la conferma del proprietario sulla presenza del registro al rapporto. Con Simone responsabile dell’eventuale integrazione e Brendon del collaudo, su copia autorizzata isolata dopo #91, mantenere immutato il riferimento.

1. Verificare scala di 49,8 cm, origine, orientamento, quota del piano effettivo e appoggi con un solo banco e un solo registro. Se cambiano geometria o pivot ripetere il controllo. Nessuna collisione, logica o interazione nuova.
2. Verificare sRGB solo sul colore, normali e verso del verde, occlusione/ruvidità/metallo sui canali RGB lineari, compressione, riflessi e mipmap. Controllare sfarfallio di tratti, frangia e rientri in avvicinamento e allontanamento.
3. Controllare attori, mani, inquadrature e occlusioni allo sportello. Misurare memoria, costo GPU e necessità di un LOD coerente. Sospendere l’adozione se si perde la lettura, cambia il punto d’appoggio o si supera il budget del livello. Nessun esito su trigger, layout o avanzamento del rapporto.
