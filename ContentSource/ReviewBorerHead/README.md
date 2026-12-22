# Perforatore · la testa prima della carica

**Studio 07, in attesa della revisione di Simba.** Alla [Soglia di cava, piano 21](../../Source/Eidolon/Dungeons/EidolonQuarryThresholdGameMode.cpp#L29-L39), il giocatore deve riconoscere il momento in cui il Perforatore abbassa la testa. È un incontro facoltativo della campagna. Qui si rivede solo la testa mobile esistente, con corpo e piastre posteriori originali. [Riserva #124](https://github.com/eidolon-game/eidolon-main/issues/124) · [diagnosi sul master](https://github.com/eidolon-game/eidolon-main/issues/124#issuecomment-7936051110) · [GLB](Head.glb) · [rapporto](proof/checks.json) · [checkpoint](checkpoint.md).

## Guardare la preparazione della carica

**[Apri la clip affiancata · H.264, 3,1 secondi, camera fissa](proof/charge.mp4)**. A sinistra il master e a destra lo studio. Osservare la punta al passaggio fra i fotogrammi 9 e 10, a 0,50 s. La cresta chiara resta leggibile quando il capo si inclina, anche senza suono o segnale sul pavimento.

| Master reimportato | Studio 07 reimportato |
| --- | --- |
| ![Avvicinamento, master](proof/approach_before.png) | ![Avvicinamento, cresta minerale e bordi orbitali](proof/approach_after.png) |
| Avvicinamento · 0° | Stessa camera da 36 mm a circa 7,6 m dal punto di mira |
| ![Preparazione del master](proof/windup_before.png) | ![Preparazione dello studio](proof/windup_after.png) |
| Preparazione · 16° | Distinzione fra cuneo, cresta e mandibola |
| ![Profilo originale](proof/profile_before.png) | ![Profilo rivisto](proof/profile_after.png) |
| Profilo · 16° | Strati di scisto e margine di scavo consumato |
| ![Orbita originale](proof/detail_before.png) | ![Raccordo e ambra](proof/detail_after.png) |
| Orbita · 0° | Due bordi protettivi per lato, pigmento ambrato senza emissione |

## Cosa cambia

1. **Segnale della carica.** La cresta di siderite e il cuneo avevano luminosità simile. [relief.py](relief.py) segue la direzione del muso con graffi, abrasione crescente verso la punta e rotture irregolari. La differenza fra le mediane di luma della cresta e del cuneo passa da 16,88 a 60,03 livelli su 255 durante l’avvicinamento e da 8,03 a 44,35 a testa abbassata.
2. **Superficie.** Le celle estese del minerale lasciano posto a pochi strati obliqui interrotti e venature con riflessi diversi. Le sei mappe di chitina e cheratina del master restano identiche. Resta visibile la tessitura a celle del corpo, fuori dal perimetro di questo studio.
3. **Orbita.** L’occhio toccava già la sede, ma da vicino appariva appoggiato sulla fascia liscia. [build.py](build.py) inserisce un bordo minerale superiore e una piega di chitina inferiore per lato, ricavando la forma in sezione intorno agli occhi esistenti. La pupilla stretta è una scelta visiva di studio. Colore e rugosità sostituiscono la tinta uniforme. Gli occhi conservano forma e posizione.

[verify.py](verify.py) usa raggi dalla camera sulle quattro parti reimportate per selezionare i pixel della cresta e del cuneo. Campiona ogni quattro pixel solo dove entrambe le versioni mostrano lo stesso materiale. Sui PNG sRGB calcola Y′ con pesi 0,2126 / 0,7152 / 0,0722. A 16° confronta 1 279 campioni della cresta e 3 691 del cuneo. Il risultato descrive solo queste inquadrature e luci.

## Movimento e limiti

La [testa originale](../MineBorer/SM_MineBorer_Head.glb) è una mesh rigida con pivot locale. Non contiene una clip scheletrica. [render.py](render.py) ricostruisce in Blender gli stati già definiti da [UpdatePose e Tick](../../Source/Eidolon/Dungeons/EidolonMineBorer.cpp#L165-L224), [rotazioni](../../Source/Eidolon/Dungeons/EidolonMineBorer.cpp#L276-L291), [tempi](../../Source/Eidolon/Dungeons/EidolonMineBorerRules.h#L6-L22), [tracciato](../../Content/Eidolon/Data/Dungeons/abyss_021_authored.json) e [pivot](../MineBorer/manifest.json). Il set neutro con giunti a 2 m serve da riferimento di scala. Nessuna mappa, partita o simulazione delle collisioni. Stessa posa, scala, cinque luci ed esposizione per ciascuna coppia, Blender 4.3.2 Cycles CPU, AgX Medium High Contrast, seme 721. PNG 1440 × 810 a 40 campioni massimi. Video a 20 fps, 736 × 414 per lato, 10 campioni massimi, con grana visibile.

| Fotogrammi da zero | Azione nel set |
| --- | --- |
| 0–9 | Avvicinamento a 1,55 m/s per 0,50 s |
| 10–27 | Preparazione di 0,90 s a 16° |
| 28–46 | Carica a 7,70 m / 1,05 s, limitata ai 6,925 m residui della corsia |
| 47–51 | Arresto al limite dei 7,70 m e ritorno a 0° |
| 52–61 | Inizio del recupero, primi 0,50 s con le piastre posteriori aperte |

La clip mantiene il salto di posa già previsto e riusa i fotogrammi nelle soste identiche. Le zampe rigide scorrono sul pavimento. L’estremità di una zampa esce dall’inquadratura alla fine della corsa. La ripresa termina prima del rientro. La verifica sui 62 fotogrammi confronta le trasformazioni con un calcolo indipendente. Scarto massimo 0,000421 mm. La punta scende da 122,451 a 72,806 cm dal suolo in entrambe le versioni. Alle due inclinazioni, gli stessi tre elementi della testa intersecano il torace. I nuovi bordi si innestano su cuneo e orbite senza nuovi contatti con il corpo. Gli incastri fra parti distinte sono intenzionali e leggermente asimmetrici. Nessuna autointersezione rilevata tra triangoli non adiacenti della stessa parte.

## Budget e provenienza

| Dato | Master | Studio 07 |
| --- | ---: | ---: |
| Triangoli della testa | 17 576 | 18 616 (+5,92%) |
| Triangoli del Perforatore completo | 97 916 | 98 956 (+1,06%) |
| Vertici glTF della testa | 11 145 | 11 813 |
| Primitive / materiali / materiali con normale | 6 / 6 / 4 | 6 / 6 / 4 |
| Immagini incorporate | 12 | 13 |
| Texel prima delle mipmap | 7 077 888 | 7 479 296 (+5,67%) |
| Byte del GLB della testa | 9 927 676 | 9 423 528 (−5,08%) |

Le mappe del cuneo passano da 768² a 1024², quelle della cresta da 768² a 512². Le due basi minerali usano JPEG, le normali e le mappe di rugosità PNG. Gli occhi condividono una PNG 128 × 64. La riduzione del file lascia aperta la misura della memoria residente. Il validatore Khronos 2.0.0-dev.3.10 rileva zero errori e zero avvisi su entrambi. Restano nove note informative su dimensioni 768² e attributi non utilizzati, contro sedici del master.

[Modello e materiali originali](../../Studio/Tools/scripts/creatures/make_mine_borer.py#L239-L263) · [esportazione per pivot](../../Studio/Tools/scripts/creatures/export_mine_borer_parts.py) · [provenienza e impronte](manifest.json) · [SHA256SUMS](SHA256SUMS). Tutti i 17 576 triangoli iniziali conservano indici e posizioni. Il nodo, il pivot e i limiti complessivi sono invariati. **Import Unreal e prova in gioco NON ESEGUITI.** [Procedura per Brendon](acceptance.md).

## Riproduzione isolata

Dalla radice della revisione con Bash, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, Blender 4.3.2, FFmpeg e ffprobe 7.1.5, DejaVu Sans Bold. Per confrontare i byte usare le stesse versioni e librerie di compressione.

```bash
set -e
d=ContentSource/ReviewBorerHead
src=ContentSource/MineBorer/SM_MineBorer_Head.glb
tmp=$(mktemp -d)
(cd "$d" && sha256sum -c SHA256SUMS)
python -B "$d/build.py" "$tmp/Head.glb"
cmp "$tmp/Head.glb" "$d/Head.glb"
python -B "$d/verify.py" "$tmp/Head.glb" "$tmp/checks.json" "$d/proof"
cmp "$tmp/checks.json" "$d/proof/checks.json"
```

Nella stessa sessione per rigenerare immagini e movimento in una cartella temporanea, senza modificare il checkout, usare i comandi seguenti.

```bash
render_borer_study() {
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/render.py" -- "$@"
}
render_borer_study "$src" "$tmp/stills" before still
render_borer_study "$tmp/Head.glb" "$tmp/stills" after still
render_borer_study "$src" "$tmp/frames" before film
render_borer_study "$tmp/Head.glb" "$tmp/frames" after film
render_borer_study encode "$tmp/frames" "$tmp/stills"
python -B "$d/verify.py" "$tmp/Head.glb" "$tmp/replay.json" "$tmp/stills"
```
