# Il pesante di Kael contro lo Strisciante

[Camera di combattimento](proof/game.mp4) · [Dettaglio](proof/close.mp4) · [Sorgente](studio.blend) · [Misure](proof/checks.json) · [Impronte](SHA256SUMS)

**Verificato in Blender** per il movimento e le coppie indicate. Resta aperto il rapporto fra il danno e il taglio. In [preview](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/EidolonCharacter.cpp#L544-L570) il comando sceglie subito un bersaglio e applica 40 danni. Il gesto arriva alla superficie dopo 416–462 ms. Un nemico sconfitto viene rimosso subito. Nessuna attesa introdotta, nessun colpo aggiuntivo, nessuna esportazione per la sala #244.

![Carico, passaggio sopra il dorso, rincorsa e presa](proof/contact.jpg)

## Movimento

A distribuisce il leggero di [Armed](../Armed/README.md) su 57 fotogrammi a 60 Hz. Le dita sono a riposo come sul corpo a 17 giunti. È un confronto costruito. B porta il carico prima sull'anca sinistra, solleva il braccio destro, apre il torace e accompagna il taglio con il peso del busto. La mano senza arma fa da contrappeso. La spalla frena mentre la punta prosegue. La presa di [Grip](../Grip/README.md) a F54 rimane chiusa fino al ritorno. Il corpo di studio R02 a 47 ossa mantiene il montaggio di Valdris #115 su Hand.R. La compatibilità delle dita con il destinatario UE rimane da decidere.

In B gli ultimi 30 mm di estensione iniziano a rallentare prima che il bersaglio del polso superi il limite di 544 mm dalla spalla. Una curva continua anche nell'accelerazione raccorda la traiettoria libera al limite. A 240 Hz la variazione massima fra due incrementi angolari dell'avambraccio scende da 1,74° in A a 0,58° in B. L'arma viaggia più veloce durante il taglio. Il bacino e i polsi tornano alla posa di partenza a F57. Il tempo di riarmo effettivo dipende dal tick.

| Confronto | Distanza al comando | Angolo | Minimo in B a F | Scarto in mm | Correzione del filo in gradi |
|---|---:|---:|---:|---:|---:|
| Centro | 140 cm | 0° | 25,987 | 0,296 | +0,144 |
| Stretto | 126 cm | −6° | 25,061 | 0,367 | −2,526 |
| Lato | 137 cm | +7° | 27,729 | 0,390 | −0,835 |
| Incontro | 227,58 cm | 0° | 26,032 | 0,369 | −3,708 |
| Diagonale | 233,58 cm | −5° | 24,978 | 0,312 | −6,833 |
| Vuoto | 270 cm | 0° | fuori portata | almeno 612 | 0 |

I primi tre casi usano lo Strisciante in attesa. I successivi riprendono [la rincorsa di #240](https://github.com/eidolon-game/eidolon-main/tree/c946220d285e737f58b69fdbd2c2be9ba55c0e0f/ContentSource/CrawlerPursuit) da F51 e F49, dopo l'uscita di Kael. Il percorso esterno viene ruotato tutto insieme. Entrambe le distanze continuano a diminuire al contatto e la corsa si ferma a 140 cm. Vuoto tiene il bersaglio fermo oltre la portata del giocatore come controllo geometrico. La scena non esegue il comportamento del nemico. Le cinque inclinazioni sono preparate sui cinque percorsi e richiedono un criterio di selezione prima di qualsiasi uso dinamico. La risposta del mostro durante il preavviso va provata a parte.

### Cosa controllare

- **Lama e dorso.** Su entrambe le mesh deformate o trasformate, BVH dei triangoli, vertici contro superfici nei due versi entro 11 mm. F0–57 a 240 Hz, F23,5–32,5 a 6.000 Hz nei cinque ingressi, poi ±0,022 fotogrammi a 60.000 Hz intorno al minimo individuato. Il riferimento centrale attraversa il dorso in 49 campioni. In B zero incroci nelle cinque finestre e sul mancato. Le distanze campionate sono stime superiori del minimo fra superfici. Il margine di 0,15–0,70 mm evita di affidarsi allo zero numerico e resta inferiore a un pixel nella vista d'insieme. Nessuna garanzia fra campioni o dopo compressione.
- **Corpo e arma.** A 120 Hz tutte le 12 parti contro il corpo e 103 coppie interne selezionate fra pelle, mani, abiti e viso. Nel riferimento il nucleo attraversa la mano in 115 campioni su 115, con il mignolo fino a 13,45 mm dal nucleo. In B nessun incrocio campionato e nessun dito oltre 0,58 mm nei 19 controlli di presa per traiettoria. Limiti di 1 mm sulle dita, 2 mm sul palmo per tenere conto del rilievo della fasciatura. La mano e l'arma condividono la stessa trasformazione entro 0,1 mm. Non si verifica ogni piega del vestito.
- **Appoggi e continuità.** 194 vertici delle suole, 24 per ogni zampa. Campioni a 240 Hz. Limite di 0,1 mm sul piede fermo e 0,5 mm di deriva durante ogni appoggio del mostro entro 0,5 mm dal piano come in #240. Almeno tre zampe in appoggio. Massimi osservati sotto 0,002 mm. Soglie di regressione per questa scala e questo taglio, arrotondate per eccesso sui picchi misurati, di 36 mm per il polso, 100 mm per la punta, 5° di rotazione e 0,85° di variazione a campione. Quest'ultima richiede di dimezzare il picco di A sull'avambraccio. Scarto matriciale massimo consentito di 0,000005 alla riapertura, alla radice e al rientro.
- **Comandi.** Prova isolata C++17 sui metodi Attack, LightAttack, HeavyAttack, TakeDamage del nemico, sul timer e su IsWithinReach. Mondo, visibilità, attori e segnale di sconfitta simulati. 23 verifiche iniziali comprendono i sei ingressi, limiti XY e Z, cono, scelta del più vicino, guardia, copertura, stamina, sconfitta, recupero e preavviso. 28 stamina e 0,95 s anche sul mancato ammesso. Ripetendo il comando dopo ogni aggiornamento il secondo colpo riesce ai tick 29, 58 e 115 a 30, 60 e 120 Hz. Non anticipare il comando al marker F57.
- **Video.** Confronto a 1× e ⅓× a 30 fps. Camera di regime di #246 simulata, braccio di −235 cm in avanti e +160 cm a destra, altezza 156 cm, inclinazione −10°, 90° orizzontali e 16:9. Dettaglio sul taglio e infine sulla presa. Pavimento e luce di studio. Nessuna collisione della camera.

**Decisione richiesta a Sviluppo e Brendon** sulla coesistenza della risposta immediata con un taglio visibile successivo e sull'eventuale uso delle dita. Prima di esportare, confermare scheletro, formato, assi, moto sul posto, marker solo visivi, campionamento e compressione. In una copia UE 5.9.0 a 30 e 60 fps registrare comando, stamina, danno, primo contatto visibile, sconfitta prima del contatto, blocco e schivata durante il taglio, recupero e primo comando riaccettato.

### Riapertura e riproduzione

Aprire studio.blend con le armature, la spada e il mostro. Per cambiare caso assegnare a Kael A o B, a CrawlerRig Zampe e a Bersaglio Linea con lo stesso suffisso. Pesante_R02.blend ricostruisce anche la pelle del pilota nella cartella W. Usare una copia della bozza #208, Blender 4.3.2 Linux con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, Pillow e ModernGL, EGL, Open Sans e FFmpeg. W è una cartella assoluta esterna esistente. Collocare il [pilota autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore. La serializzazione Blender può cambiare l'impronta.

~~~bash
set -eu
sha256sum -c SHA256SUMS
base=e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon
git show "$base/EidolonCharacter.cpp" > "$W/Character.cpp"
git show "$base/EidolonMeleeReach.h" > "$W/Reach.h"
git show "$base/EidolonArenaEnemy.cpp" > "$W/Enemy.cpp"
path=c946220d285e737f58b69fdbd2c2be9ba55c0e0f:ContentSource/CrawlerPursuit
git show "$path/Pursuit.blend" > "$W/Pursuit.blend"
git show "$path/proof/checks.json" > "$W/pursuit.json"
git show 85f59d4f70c459d58480673b0439415c10b3e83c:ContentSource/FirstDescentRig/SK_CrawlerStrike.glb > "$W/Crawler.glb"
git show c29429362a13ff53b868429ceea04cbe0a30da2d:ContentSource/ReviewRecruitSword/ValdrisRecruitSword.glb > "$W/ValdrisRecruitSword.glb"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
cp ../review.py "$W/stage.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in "--cache" "--gait" "--contact Centro Stretto Lato Incontro Diagonale Vuoto AB" "--skin ACentro BCentro BStretto BLato BIncontro BDiagonale BVuoto" "--assemble"
do
    blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- $run "$W"
done
python -B review.py "$W"
~~~
