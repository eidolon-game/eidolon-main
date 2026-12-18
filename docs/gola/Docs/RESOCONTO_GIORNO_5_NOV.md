# La Gola — resoconto della giornata (5 novembre)

## Animazioni vere (Universal Animation Library, Quaternius, CC0)
Ho scritto uno script (`Tools/Blender/retarget_ual.py`) che porta le animazioni della libreria, fatte per lo scheletro di Unreal, sul nostro scheletro MakeHuman. Prima di importarle controllo i fotogrammi renderizzati.
- **Protagonista**: idle, camminata, corsa, fendente con la spada, colpo dritto, capriola, colpo subito, morte, sparo, ricarica, incantesimo, parlare, lavorare. Restano quelle di prima: terzo colpo della combo, parata, cavallo, seduto.
- **Soglia**: 6 cittadini e 13 NPC con idle, camminata, parlata e lavoro in ginocchio veri. Il "seduto" della libreria l'ho scartato: si siede su una sedia che non c'è.
- **Nemici guerrieri** (soldati, guardia, scheletri, il tuo riflesso, Discensore di rango S): guardia con la spada, camminata, attacco, colpo subito, morte, capriola.
- **Esploratore Smarrito**: idle con la lanterna, attacco, morte.
- **Goblin, Hobgoblin, Re dei Goblin, Berretto Rosso, Ghoul**: colpo subito, morte e capriola nuovi. Postura e camminata restano le loro, curve.
- Il ciclo di prova ora importa da solo le animazioni dei personaggi elencati in `Content_Raw/anim_da_importare.txt`.

## Combattimento
- **Il colpo del nemico arriva alla fine del preavviso**: la velocità dell'animazione si adatta, così puoi schivare guardando il corpo e non solo il cerchio.
- **Schivata perfetta**: se schivi proprio mentre arriva il colpo, il mondo rallenta per un attimo, recuperi stamina e il colpo successivo è **critico** (×2,2).
- **Affondo**: se attacchi appena finita la capriola, scatti in avanti con un colpo più forte (×1,8) e più lungo.
- **Uccisioni con un micro-fermo del mondo**: si sente che il nemico è finito.
- Suggerimenti a schermo e lista comandi (F1) aggiornati. Nuove prove nel collaudo: schivata perfetta e affondo.

## Bug trovati e corretti
- I corpi reimportati "bucavano" la mappa dei percorsi: i nemici restavano fermi e il robot non trovava strade. Il problema è risolto.
- Ho aggiunto `D:\LaGola\GIOCA.bat`: con un doppio clic avvia il gioco in finestra.

## Stato alle 15:30
Collaudo **67/67 OK** e partita automatica fino al **piano 4** (21 nemici uccisi, 0 blocchi). Si avvia con `D:\LaGola\GIOCA.bat`.
Pronta per il prossimo giro: **iride vera** del protagonista (disco colorato e pupilla nera sull'occhio, colorata dal creatore).

## Problema del PC: Smart App Control (risolto)
Alle 12:30 Windows ha bloccato la DLL del gioco appena compilata ("Failed to load UnrealEditor-LaGola.dll", errore 4551: un criterio di controllo delle applicazioni ha bloccato il file). Il gioco è rimasto appeso per più di un'ora con un messaggio di errore. Lo fa Smart App Control di Windows 11 con i programmi non firmati, a intermittenza. L'abbiamo disattivato con `D:\LaGola\DISATTIVA_SMART_APP_CONTROL.bat` e da allora la DLL si carica. Il ciclo ora chiude da solo Unreal se resta appeso oltre 15 minuti (`Tools\esegui.ps1`). Da rifare anche sul PC nuovo.

## Hardware
Il PC ha 4 core e 16 GB di RAM: ogni compilazione che tocca file comuni dura 15 minuti. Con un desktop usato con 6–8 core e 32 GB di RAM (circa 600–800 € con una RTX 3060) le prove andrebbero circa il doppio più veloci.

## Pomeriggio (16:00–18:00)

### I tuoi tre problemi dopo la prova
- **Morte "a caso"**: era la **sete**. Il log diceva "La sete ti sta uccidendo": la barra era a zero e la vita calava piano. Ora la sete scende quasi il doppio più lenta (420 s invece di 240). A 8 compare un avviso e a 0 un messaggio grande con scossa dello schermo ("premi J per bere!"). Si parte con 3 fiasche e alla morte la sete torna piena.
- **Risvegli sdraiato**: dopo la morte restava bloccata l'animazione di morte. Ora si azzera e ti rialzi normale. Nuovo collaudo 44 (morte e risveglio).
- **Video quando giochi**: `GIOCA.bat` ora registra un fotogramma ogni 2 secondi in `Saved\Registrazioni`, così posso rivedere i difetti delle tue partite.

### Texture vere su personaggi e mostri
- Nuovo materiale **M_GolaSkin3**: la trama resta "incollata" al modello anche quando si muove.
- Ogni parte del modello prende la trama in base al nome: stoffa, cuoio, pelo, osso, ferro, legno, carne, scaglie, ghiaccio, cristallo. Il colore resta quello del gioco.
- Nuove texture: **stoffa tessuta, cuoio, pelle umana con pori**.
- Corretto un difetto visto nella partita automatica: la pelle veniva nera a chiazze (la normale "pre-skinning" dava NaN). Poi petto e spalle riflettevano il cielo: ora il riflesso è più basso.
- È la parte che resterà: quando avremo texture fatte bene basterà sostituire i file in `Content_Raw/Textures`.

### Bottega di Maud in stile Dark Cloud
- Insegna di legno con cornice d'oro e borsa delle monete che pulsa quando spendi.
- Schede **COMPRA / VENDI**: ora vendi anche un materiale alla volta.
- Lista con icone disegnate e freccia che ondeggia sulla voce scelta. A destra la scheda di dettaglio con l'icona grande e la descrizione.
- Ritratto di Maud che sbatte le palpebre, con battute diverse quando compri, quando non hai soldi e quando vendi.

### Doppiaggio provvisorio
- **134 battute** doppiate (voci Piper, femminile e maschile). Ogni personaggio ha il suo tono: Brannock grave, Nerys acuta, la Gola profondissima…
- La voce parte da sola nei dialoghi, nelle battute tra «» dei messaggi e in bottega. Con `-muto` si disattiva.
- Il sistema è definitivo: il nome di ogni file viene dal testo della battuta. Quando avremo voci migliori basta rigenerare i WAV.
- **Confronto dei sintetizzatori gratuiti**: il migliore è **Qwen3-TTS 1.7B** (Apache 2.0). Crea voci da una descrizione, ha emozioni e ritmo, parla italiano. In cloud senza scheda grafica non ci sta (ha finito la memoria): lo useremo sul PC nuovo con una GPU.

### Stili di lotta dei nemici
Ogni famiglia di nemici ha un trucco da imparare a leggere. Sono regole di gioco, quindi restano valide con qualsiasi modello futuro.
- **Non-morti**: colpo **ritardato** (il cerchio resta acceso di più: chi para d'istinto para a vuoto).
- **Erranti e demoni**: **finta** (il cerchio si spegne a metà e si riaccende con un colpo rapido).
- **Bestie**: **doppio morso** anche per le comuni.
- **Spiriti**: **balzo** di lato prima di colpire.
- **Draghi**: dopo il colpo pesante, quasi sempre l'**onda**.
- La prima volta che vedi un trucco compare un suggerimento. Nuovo collaudo 48.

### Nuovo criterio di lavoro (tua indicazione)
Quando lavoro da solo do la precedenza a ciò che non andrà rifatto con una scheda grafica buona: sistemi di gioco, combattimento, comportamento dei nemici, missioni, dialoghi, storia, bilanciamento, test e "binari" per importare i file definitivi. Grafica e audio provvisori solo quanto basta per provare il gioco.

### Prove
Ultimo ciclo (17:40): collaudo **72/72 OK**. Nuove prove: texture, bottega, voce di Maud, stili di lotta (finte 23 su 100, colpi ritardati 21 su 30). Il ciclo prima la partita automatica era arrivata al **piano 4** con 25 nemici uccisi, 0 morti e 0 blocchi. Un ciclo completo ora dura solo 16 minuti.

**Per domani**: altri contenuti duraturi (schemi dei boss, missioni, dialoghi) e controllo della pelle del protagonista nelle tue registrazioni.
