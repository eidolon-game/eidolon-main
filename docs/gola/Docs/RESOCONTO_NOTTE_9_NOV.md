# La Gola — notte tra l'8 e il 9 novembre

## Da provare (in breve)
- **Il piano è tutta la Gola**: un grande cerchio con le pareti del pozzo tutt'attorno. Qua e là ci sono affacci sul baratro, con il fondo buio e le luci dei piani di sotto.
- **Si scende in modo diverso a seconda del bioma**: nel Bosco, nella Caldera, nel Mare e nel Tempo con la corda da un affaccio; negli altri biomi dalla porta scavata nella parete, con la scala.
- **La corda di risalita** cala dopo 10 minuti di gioco (la pausa ferma il tempo), in un punto da cercare. Cade anche davanti a te quando apri l'uscita, e scegli tu se scendere o tornare su.
- **Mostri provvisori animati**: 84 modelli liberi (Quaternius, CC0) con camminata, corsa, due o tre attacchi, colpito e morte. Servono per provare il combattimento finché non arrivano i modelli veri. I goblin sono piccoli (circa 1,1 m), l'Hobgoblin circa 2 m e il Re dei Goblin ha corona e mantello.
- **Comportamento dei nemici**:
  - goblin senza capo scoordinati, con l'Hobgoblin a turni, col Re a ondate su un suo segnale;
  - erbivori neutri (se li colpisci rispondono), creature timide che scappano;
  - l'ultimo rimasto scappa e torna coi rinforzi una volta sola per piano;
  - le liti tra mostri capitano solo ogni tanto.
- **Padroni**: le ultime parole in una piccola scena al rallentatore; ogni padrone ucciso schiarisce il suo blocco di piani.
- **Pareti vere**: texture di pietra e roccia (Poly Haven, CC0), diverse per ogni bioma.
- **Mappa**: pittogrammi nuovi (porta con la freccia in giù, corda con la freccia in su), minimappa dipinta, cartina con il cerchio della Gola.
- **Catalogo armi collegato**: il gioco carica le 23.760 armi benedette e maledette, e le armi base hanno i loro 8 rami, uno per elemento. Ogni bottega espone ogni giorno 8 armi del catalogo: linee 1-3 a Soglia, 4-5, 6-7, 8 e 9 negli avamposti; la linea 10 solo da forzieri e padroni. Nei menu c'è l'etichetta ("arma benedetta", "reliquia maledetta"…).
- **Il rito**: l'altare del Lume accanto al Tempio **benedice**, il pentacolo del Mercato Nero (di notte, con la bocca e le manine) **maledice**. L'arma diventa la sua versione specchiata. Costa metà del prezzo e metà della vita per un piano che scegli tra quelli del tuo bioma.

## Scoperte
- **Il tuo PC ha una NVIDIA GTX 1660 Ti da 6 GB**, oltre alla Vega integrata, e il gioco usa già la NVIDIA. Si possono usare asset più pesanti di quanto pensassi.
- Le prove automatiche ora girano a **qualità media**, come mi avevi chiesto.

## Arte
- **Bozzetti 2D** (in locale con ComfyUI, modello DreamShaper XL SFW, gratuito): 42 immagini in `Content_Raw\Arte2D\`. Ci sono padroni, i 10 biomi, la famiglia, Sela, Brannock, Ysolde e alcuni oggetti. Le migliori sono la Pietra che Respira, la Madre di Pietra ed Eva.
- **Lore** (`Docs\Lore\`): trama completa con tutte le tue risposte, rivista da capo a fondo per eliminare i buchi (32 correzioni).

## Collaudo
- Ultimo giro completo: **128 prove su 128**. Nella partita automatica nessun morto e nessun blocco. Prove nuove: indole, rinforzi, piano rotondo e corde; il rito.
- Corretto il padrone che saltava accanto a te al sesto piano: era l'anti-incastro che scattava anche da 300 m.
- Corretti i padroni che a volte "non comparivano": cadevano in un affaccio che finiva sopra la loro arena.

## Aggiunto dopo le 6:30
- Le **casse grandi** a volte contengono un'arma del catalogo: di solito di livello 1, raramente di livello 2 o 3. I **padroni** lasciano un'arma della linea 10, che non è in vendita da nessuna parte.
- Problema aperto: la prova del **borseggio** fallisce da quando le prove girano a qualità media (il ladro non ti scippa). Nel gioco vero forse funziona, va controllato. Anche "Surtr non compare" nella prova del boss si ripresenta ogni tanto.

## Serve un tuo clic
- **Epic Launcher**: è fermo sulla finestra "File di progetto non associati" e i miei clic non la chiudono. Clicca "No, grazie" (oppure "Correggi ora", se vuoi che i .uproject si aprano col Launcher). Poi scarico gli asset di Fab.

## Da fare
- Scaricare gli asset di Fab e sostituire i pezzi provvisori.
- Forzieri col catalogo delle armi (livelli 2-3 rari); pagina dell'albero con gli 8 rami dell'arma base.
- Usare i bozzetti 2D per i modelli 3D veri.
