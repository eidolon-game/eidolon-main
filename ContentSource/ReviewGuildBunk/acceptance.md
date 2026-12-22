# Verifica del letto · studio 13

[Confronto A/B e riproduzione](README.md) · [Ticket #136](https://github.com/eidolon-game/eidolon-main/issues/136) · [Risultati di verifica](proof/checks.json) · [Indice](checkpoint.md)

## Prova ripetibile fuori dal motore

Il controllo A viene prodotto in una cartella temporanea dalla ricetta di Eidolon disponibile in `main`. Conserva la semina per nome, le quattro famiglie di materiali usate, il profilo della coperta e l’esportazione visiva della ricetta. [Migrazione](../../docs/migration/file.tsv) con blob `66b1644aec6617741c3c6f5d55e1218b8a8b953e`. Nessun confronto di identità con pacchetti storici. [S06](../../docs/studio/production/recupero-s06/HANDOFF.md) documenta uno studio della sola lana. Nessun suo modello o materiale è incluso.

B adatta gli oggetti prodotti da `build_recruit_bed` nella stessa esecuzione di Blender. Riutilizza pali, cappelli, sponde, doghe e testate, rimodella materassi e cuscini, sostituisce il tessuto e aggiunge scala e ferramenta solidali al telaio. Anche le nuove finiture partono dalle funzioni procedurali del progetto. Tutte le modifiche alla ricetta avvengono in memoria. Non si esportano FBX o volumi di collisione.

1. Ripetere i comandi del [README](README.md#ripetere-la-prova). Controllare le impronte di `Reference.glb` e `GuildBunk.glb` rispettivamente `ced1a3a7d2d3d7cda8e1ce522aea80d5e7f7d31eecb81f508f601da55669a9d3` e `a3d243859621383736f8fd009e80f9614aaf2383071b4592d25d929c60701bb0`. Nei tentativi iniziali multithread, due export di A differivano su una componente di tangente di circa 0,0001. I controlli definitivi usano un solo thread all’export.
2. [verify.py](verify.py) legge gli accessor e i JPEG direttamente dal GLB. Controlla indici, attributi finiti, normali e tangenti unitarie, aree geometriche, dimensioni e associazioni delle mappe. Importa in una scena vuota. Confronta le posizioni uniche convertendo gli assi, il numero di vertici, le facce e i nomi dei materiali. Ripete l’import per il test con l’allestimento.
3. Per ogni materiale raggruppa le facce del reimport, costruisce un albero BVH e conta le coppie di triangoli che si intersecano. Sullo stesso tessuto esclude i vicini con almeno una posizione comune. Per i bordi aperti ricongiunge i vertici coincidenti nella stessa primitiva. Questi controlli descrivono superfici statiche e non simulano compressione o dinamica.
4. Ripetere la coppia `side`, poi le altre viste. Verificare leggibilità dell’apertura, scaletta, caduta del bordo, rapporto col cuscino e ombre nelle due condizioni. L’asse della camera è uguale in ogni coppia. Il rapporto misura i limiti proiettati senza occlusioni. `null` indica vertici sul piano della camera o dietro, possibile nelle viste di dettaglio e per l’istanza fuori campo.

| Test geometrico | A | B |
| --- | ---: | ---: |
| Lana contro quercia | 35 | 0 |
| Lana contro pagliericcio | 717 | 0 |
| Lana contro se stessa, triangoli non adiacenti | 106 | 0 |
| Lino contro pagliericcio | 86 | 0 |
| Quercia contro pagliericcio | 682 | 0 |
| Ferro contro quercia, innesti di rivetti e fasce | assente | 1.426 |
| Triangoli con area UV nulla | 548 | 0 |
| Bordi aperti o condivisi da più di due triangoli dopo ricongiungimento per materiale | 0 | 0 |

Per B il campione più vicino al materasso, fra i vertici con `|y| < 27 cm`, dista 0,656 e 2,506 mm per la lana, 0,774 e 0,666 mm per il lino, rispettivamente sotto e sopra. Sono minimi campionati, senza garanzia di aderenza continua. Gli innesti rigidi sono intenzionali. La prova contro i 113 elementi sopra il pavimento del set rileva due elementi intersecati per istanza in A e zero in B. Il set segue gli ingombri del kit e il singolo originale è più largo. Questo dato riguarda solo il laboratorio.

**Spazio utile per la posa.** Tre raggi verticali sulla mezzeria y = 0 misurano lo spazio fra la superficie del giaciglio inferiore e la prima superficie sopra. A x = −60, 0 e +70 cm risultano **82,98, 80,22 e 69,69 cm**. Il terzo passa sopra il cuscino. Sono campioni puntuali della mesh visiva. Verificare con Brendon se la postura dell’attore e la camera sono compatibili prima di qualsiasi adozione. L’ingombro del kit da solo non basta a stabilirlo.

## Materiali e controllo del formato

Khronos glTF Validator `2.0.0-dev.3.10` ha restituito zero errori e zero avvisi su entrambi i GLB. Per ripetere con il pacchetto `gltf-validator` disponibile nel proprio ambiente Node, dopo i comandi del README, usare

```bash
node - "$out/Reference.glb" "$d/GuildBunk.glb" <<'JS'
const validator = require("gltf-validator")
const fs = require("node:fs")
for (const file of process.argv.slice(2)) {
  validator.validateBytes(fs.readFileSync(file)).then(({issues}) => {
    console.log(file, validator.version(), issues.numErrors, issues.numWarnings)
    if (issues.numErrors || issues.numWarnings) process.exitCode = 1
  })
}
JS
```

Blender segnala la libreria facoltativa Draco assente e più ingressi per una texture. L’export è senza compressione Draco. Ogni materiale esportato associa l’occlusione e metallico/rugosità allo stesso indice ORM, con un campionatore lineare e mipmap trilineari. Il rapporto registra l’impronta di ciascuna immagine. Controllare dopo l’import la normale, l’orientamento del verde, il colore sRGB e i canali lineari R occlusione, G rugosità, B metallico.

## Confronto con le altre bozze

[imports.py](imports.py) lavora in sola lettura sui commit di [questo inventario](proof/imports.json). Richiede i relativi oggetti Git già disponibili, inclusi `main` alla base indicata e il contesto #113. Non scarica risorse. Da un checkout completo con questi riferimenti

```bash
python3 -B "$d/imports.py" "$out/imports.json"
cmp "$out/imports.json" "$d/proof/imports.json"
```

Il confronto sulle 66 coppie precedenti trova dodici candidati diversi, undici sorgenti distinti e zero percorsi di consegna in comune. Il sorgente di #133 e #135 è condiviso in lettura. La cartella e il generatore dello studio 13 restano separati. Le sovrapposizioni da verificare in integrazione sono nel [checkpoint](checkpoint.md).

## Passaggio a Brendon dopo la revisione

**Import Unreal 5.9.0 NON ESEGUITO. Partita NON ESEGUITA.** Solo Cloud e Blender. Nessuna build, pacchettizzazione, esecuzione del runtime, misura GPU o modifica della scena condivisa.

- **Simba e Simone** valutano prima se il modulo su due livelli è adatto. Se cambiano quantità di posti, misure o pivot, riesaminare il rapporto tra i due ID e le coordinate. Simone resta l’unico responsabile dell’eventuale integrazione.
- **Brendon**, solo dopo autorizzazione e senza interferire con #91 e il playtest, registra **PRESO IN CARICO** nello stesso ticket con percorso, commit e SHA-256 uguali alla consegna. In un ambiente di prova separato verificare unità, pivot, appoggio, altezza utile, compatibilità con camera e attori, bordi e rapporto con i volumi esistenti. La scala è sagoma statica, senza funzione assegnata. Non riutilizzare automaticamente le collisioni del singolo.
- **Visibilità e costo.** Confrontare una e due istanze, notte e mattino, a media distanza e di scorcio. Controllare cuciture e aliasing delle righe, mipmap, riflessi, neri sotto la cuccetta e ripetizione dei drappeggi tra istanze. Misurare memoria, chiamate di disegno, costo GPU e necessità di LOD. Verificare separatamente se il posto assegnato è riconoscibile, se l’invito resta libero e se l’interazione è raggiungibile. Nessun esito su riposo, trigger o salvataggi.
- Registrare **ESITO** separando import e partita con ambiente, valori, difetti e prove. Simone collega il riscontro in **RICEVUTO**. [Protocollo](../../docs/coordinamento/guida.md). Fino alla revisione la bozza resta aperta.
