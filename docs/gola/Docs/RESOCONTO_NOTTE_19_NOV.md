# Resoconto della notte 18→19 novembre (turno combattimento)

## Cosa trovi in gioco
**Leggero e pesante su due tasti.** Leggero: clic sinistro / RT. Pesante: **R** (senza un oggetto in mano) / **Y** del pad, oppure il clic destro se non lo usi per scudo, arco o magia.
Le combo dipendono dalla sequenza (entro un secondo tra un colpo e l'altro):
- L-L-P **Squarcio**: lancia in aria i mostri piccoli;
- L-P-P **Rintocco**: colpo a terra tutto attorno;
- P-P **Spezzaguardia**: tanta postura, apre i grossi;
- L-L-L-P **Mietitura**: giro completo.

Il pesante cambia anche secondo la situazione:
- dopo la capriola è un **affondo pesante**;
- in corsa una **spallata**;
- in aria (dopo un salto o il rampino) una **picchiata** che colpisce tutto attorno all'atterraggio.

I colpi pesanti usano animazioni vere prese da Mixamo e riadattate al tuo corpo.

**La FAME**, risorsa tutta nostra: la barra sotto il Vuoto.
- Si riempie solo attaccando: colpi, parry, schivate perfette.
- Si spegne se smetti di colpire o resti in guardia.
- Più è piena, più colpisci forte; sopra 75 ogni colpo ti ridà un filo di vita.
- L'**esecuzione divora**: ti ridà vita.
- Con la Fame paghi la mossa speciale (60) e il rampino quando le cariche sono finite (25).

**Postura e padroni senza scorciatoie.** Ogni mostro ha una barra di postura: quando si rompe, il colpo successivo è un'esecuzione.
- I padroni reggono molto di più e i colpi caricano la loro postura solo al 60%.
- L'esecuzione toglie a un padrone il 6-10% della vita, poi per 40 s non si sbilancia più: niente "padrone battuto in due secondi".

**Rampino in combattimento** (Y o rotella, mirando un mostro): strappa verso di te i piccoli (arrivano sbilanciati) e porta te sui grossi con un calcio volante. Ha 2 cariche che si ricaricano in 5 s: forte, non da dio.

**Cariche e dirupi.**
- Chi carica si schianta contro muri e colonne: barcolla e si ferisce.
- Padroni e minori non finiscono mai nel vuoto.
- Nessun mostro carica o schiva verso un dirupo.

**Mosse firma dei mostri**, una per famiglia (la prima volta compare una riga che spiega come evitarla):
- Bestie: balzo;
- non morti: presa;
- spiriti: spariscono e riappaiono alle tue spalle;
- demoni: cerchio di fiamme;
- draghi: colpo di coda;
- erranti: doppio colpo.

**Gesti dei padroni:**
- **Annis**: il velo, diventa invisibile;
- **Gashadokuro**: la mano della fossa, e si ricompone se lo lasci stare;
- **Leshy**: chiama gli spiritelli;
- **Chimera**: tre teste a turno;
- **Bukavac**: urlo che stordisce;
- **Nuckelavee**: scia di Grigiore;
- **Cuore di Ghiaccio**: ti congela se stai fermo;
- **Surtr**: pioggia di braci.

**Preavvisi più leggibili.**
- L'anello si stringe fino al momento del colpo: quando è piccolo, para.
- Un rintocco acuto avvisa dei colpi che non si parano.
- Un lampo segna l'inizio di ogni carica.

Dettagli in `Docs/COMBATTIMENTO.md`.

## Prove
Collaudo: ultimo giro 137 OK e 1 KO (borseggio, prova capricciosa); in un giro 137 su 137. Le prove nuove passano: postura, rampino, leggero/pesante, mosse firma, gesti dei padroni.
I pochi KO cambiano da un giro all'altro (cavalcatura, Passo Grigio, capriola in coda): sono prove legate ai tempi, che saltano quando i fotogrammi calano.

## Piazza di Soglia: il soffitto nero (risolto il 19 nov, mattina)
Dal falò si vedeva un "soffitto" nero bucato. Le cause erano tre, tutte trovate con una diagnosi nel gioco (`-diagpiazza`):
- **la chiesa**: la mesh ha l'origine sul lato del portale e si allunga per 20 m. Era orientata con il corpo sopra la piazza e, con il terreno a conca, il suo pavimento galleggiava a 7 m sopra il falò. Ora è girata: sta a sud della piazza con il portale verso la piazza;
- **la collisione della chiesa** era specchiata rispetto alla parte visibile: muri invisibili. Ora c'è un blocco che ricalca la chiesa;
- **il punto di partenza** era a quota fissa, sotto il terreno.
Piazza e chiesa stanno su un ripiano piatto. Foto 03-09: piazza all'aperto, chiesa sullo sfondo. Restano da curare in grafica le terrazze lontane "a gradini" e le ombre dure.

## Strumenti nuovi
- `Tools\compila.ps1`: compila in 2-3 minuti. Il blocco dei compilatori "fermi" era il file precompilato di 2,4 GB letto a pezzi dal disco meccanico.
- Le foto di prova scrivono nel log cosa c'è davanti alla camera.
- Animazioni Mixamo: `Tools\Blender\mixamo_retarget.py` le riadatta al tuo corpo in pochi secondi (procedura in CLAUDE.md).

## Da provare tu
Una partita da `GIOCA.bat`: prova il pesante (R), le combo, il rampino sui mostri (Y) e la barra della Fame. Dimmi come ti sembrano il ritmo e le animazioni dei colpi pesanti.
