# Il letto della recluta nella Gilda

[Studio 13 · ticket #136](https://github.com/eidolon-game/eidolon-main/issues/136) · [GLB](GuildBunk.glb) · [Misure](proof/checks.json) · [Indice e dipendenze](checkpoint.md) · [Provenienza](manifest.json) · [Prove in sospeso](acceptance.md)

Nella [proposta di regia #111](https://github.com/eidolon-game/eidolon-main/blob/ecc81672d209046dd999cc84a1860a8d53000ad2/docs/game/prima-discesa-regia-cinque-minuti.md#storyboard), tra 02:30 e 03:25, il giocatore entra nel dormitorio e cerca la sua cuccetta. Questo studio verifica se, dalla corsia, si distingue l’arredo su entrambi i lati. Le due istanze sono identiche. **Quale posto sia assegnato resta da comunicare in gioco** con la luce e gli elementi di regia previsti.

## La decisione da rivedere

Il [generatore originale](../../Studio/Tools/environment/build_first_descent_props.py#L852-L920) produce `SM_Guild_RecruitBed`, un letto singolo alto 95 cm. Il [kit](../../Content/Eidolon/Environment/FirstDescent/kit-manifest.json#L115) descrive `env_asset_dorm_bunk` come modulo di 200 × 90 × 190 cm con pivot al centro della base, stato `specified`. **Adattare quel letto su due livelli è una proposta di studio.** Le fonti non stabiliscono l’equivalenza fra i due ID. Se la stanza deve avere solo posti singoli, sospendere l’adozione di B. Sopra il cuscino inferiore ho misurato 69,69 cm liberi sulla mezzeria. Posa e camera richiedono una prova con l’attore.

## Confronto dai GLB reimportati

| A · Ricetta originale | B · Adattamento proposto |
| --- | --- |
| ![Notte, letti singoli](proof/room_before.png) | ![Notte, letti a castello](proof/room_after.png) |
| ![A a 3,30 m](proof/side_before.png) | ![B a 3,30 m](proof/side_after.png) |
| ![A, bordo e cuscino](proof/detail_before.png) | ![B, bordo e cuscino](proof/detail_after.png) |
| ![Alba, letti singoli](proof/dawn_before.png) | ![Alba, letti a castello](proof/dawn_after.png) |

Le distanze camera–punto di mira sono **5,17 m** per l’insieme di notte e all’alba, **3,30 m** per il lato, **1,28 m** per il dettaglio. A e B mantengono gli stessi metri, trasformazioni, camere, luci ed esposizione in ogni coppia. Blender 4.3.2, Cycles CPU, 64 campioni, 1280 × 720, AgX Medium High Contrast. Nessun ritocco, filtro, compositing o denoising.

[Due posizioni dalla specifica](../../Content/Eidolon/Environment/FirstDescent/assembly-studies.json#L413-L437) a x ±270, y 190 e z 0 cm, rotazione di 90°. Pareti, travi, pavimento e luci sono solo un [set temporaneo](render.py) identico per A e B. Le casse e gli attori sono esclusi. Le viste giorno e notte sono due prove statiche. Nessuna transizione di gioco.

## Tre differenze da controllare

1. **Sagoma dalla corsia.** Il singolo termina sotto la fascia di luce. Con i montanti continui e il piano superiore il profilo sinistro passa da 202 a 337 pixel in altezza e quello destro da 208 a 347. Sono ingombri proiettati prima delle occlusioni. L’apertura fra i piani lascia leggibile il cuscino inferiore.
2. **Orientamento a media distanza.** Nel singolo entrambe le estremità hanno una tavola. In B la scaletta aperta distingue il piede dalla testata piena. Le fasce di ferro fissano visivamente i traversi. La quercia conserva il verso della venatura per pezzo. Il bordo intessuto aiuta a seguire la caduta della lana fra legno e tela.
3. **Contatti da vicino.** Il risvolto cilindrico e i bordi con UV schiacciate lasciano il posto a un guscio continuo con due drappeggi differenti. Ho riadattato cuscini e pagliericci della ricetta, ricavato il profilo superiore dalla superficie e regolato l’appoggio dei tessuti prima di triangolare. [Sorgente dell’adattamento](bunk.py).

## Costo e compromessi

| Per istanza | A | B | Massimo dello studio |
| --- | ---: | ---: | ---: |
| Ingombro in cm | 200,17 × 100 × 95 | 199,8 × 89,4 × 190 | 200 × 90 × 190 per B |
| Triangoli | 12.688 | 20.760 | 25.000 |
| Vertici dopo separazioni per UV e normali | 8.656 | 15.810 | |
| Materiali opachi e primitive | 4 | 5 | 5 |
| JPEG incorporati | 12 | 15 | 15 da 512² |
| GLB in byte | 1.126.884 | 1.710.344 | 4.194.304 |

A parità di istanze il costo geometrico cresce del **63,6%** e il file del **51,8%**. I due moduli in vista sommano 41.520 triangoli a pieno dettaglio. Un solo nodo mesh, senza LOD, collisioni esportate o clip. I materiali ereditano il doppio lato. I cinque gruppi di immagini colore, normale e ORM occuperebbero complessivamente 11,25 MiB decodificati RGB8 senza mipmap. È una stima aritmetica. Formati, memoria GPU e tempi effettivi dipendono dall’importazione.

## Ripetere la prova

Dalla radice del checkout della bozza con Bash, Blender 4.3.2 su Linux, Python di Blender 3.13.5, NumPy 2.2.4 e Pillow 11.1.0. Il generatore viene letto alla [base fissata](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/environment/build_first_descent_props.py). [build.py](build.py) controlla la sua impronta ed esegue solo la ricetta del letto. L’esportazione usa un thread per ridurre le variazioni di arrotondamento sulle tangenti. Tutti gli output della riproduzione vanno in una nuova cartella temporanea.

```bash
set -eu
d=ContentSource/ReviewGuildBunk
out=$(mktemp -d)
(cd "$d" && sha256sum -c SHA256SUMS)
study() {
    local threads=$1 script=$2
    shift 2
    blender -b --factory-startup --disable-autoexec -t "$threads" \
        --python-exit-code 1 -P "$d/$script.py" -- "$@"
}
study 1 build "$out"
cmp "$out/GuildBunk.glb" "$d/GuildBunk.glb"
study 4 verify "$out/Reference.glb" "$d/GuildBunk.glb" "$out/checks.json"
cmp "$out/checks.json" "$d/proof/checks.json"
study 4 render "$out/Reference.glb" "$out" before all
study 4 render "$d/GuildBunk.glb" "$out" after all
```

Per una sola coppia usare `side`, `room`, `detail` o `dawn` al posto di `all` in entrambe le righe. Per confrontare i PNG controllare i pixel RGB, dato che i metadati possono includere l’ora di rendering. Su versioni diverse confrontare le misure prima di trarre conclusioni dalle sole impronte. [Dettagli dei test, limiti e controllo delle dodici bozze](acceptance.md).

**SHA-256 di B** · `a3d243859621383736f8fd009e80f9614aaf2383071b4592d25d929c60701bb0` · [Tutte le impronte](SHA256SUMS)

**Import in Unreal Engine 5.9.0 e partita NON ESEGUITI.** La proposta resta in bozza per la revisione di Simba.
