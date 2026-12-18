# Notte 29 nov — combattimento

## Da provare
- **Pad come Revengeance** (DS4 con DualSenseX):
  - Quadrato: colpo leggero. Triangolo: colpo forte (tienilo per caricare).
  - X: schivata. Cerchio: parla / usa.
  - R1 tenuto: corsa. L1: mossa speciale.
  - L1 + Quadrato / Triangolo: doni. L1 + Cerchio: rampino.
  - R2: aggancia il nemico. L2: magia / scudo.
  - Frecce: oggetti e bevande. Options: pausa. Share: abilità.
  - La tabella completa è in gioco con F1.
- **Parata**: Quadrato verso il nemico quando ti colpisce.
- **Capriola**: ora è sempre lunga uguale (prima con pochi fps faceva pochi centimetri: era la "capriola di un millisecondo").

## Cosa ho visto giocando
- Arena di Annis e Gashadokuro: si combatte nelle stanze fisse.
- Gashadokuro ora si vede intero (camera da duello più lontana coi padroni grandi).
- Annis compariva di spalle nella cinematica: corretto.
- Capriola cortissima con pochi fps: corretto.
- Leshy e Chimera: la camera della presentazione era troppo vicina ai padroni grandi: ora si allontana in base all altezza.
- Segnali rossi di pericolo a terra troppo accesi: attenuati.
- Le scritte del rampino dicevano ancora "Y": ora "L1+Cerchio".
- Bukavac: partiva con una carica gia durante la cinematica, poi aspettava 3-5 s tra una mossa e l altra. Ora niente mosse durante la presentazione e i padroni incalzano: una mossa ogni 2-3,5 s.
- Nuckelavee: si combatte bene; il modello e ancora provvisorio (cavallo rosa senza texture).
- Arene registrate stanotte: 1-8 (Annis, Gashadokuro, Leshy, Chimera, Bukavac, Nuckelavee, Cuore di Ghiaccio, Surtr).

## Collaudo
- 132 prove ok su 135 (a inizio notte 129 su 135).
- La parata ora passa: conta il momento in cui premi Quadrato, anche se lo premi mentre finisce il colpo precedente (prima andava in coda e non parava).
- Non passano: prima persona e cavalcatura (tasti premuti dalla prova a pochi decimi, ieri passavano) e il borseggio (vecchio, da guardare).

## Scatti: cosa ho trovato
- Gli scatti lunghi in città (1-4,6 s) venivano dalla preparazione in sottofondo dei pezzi del piano successivo: quando toccava a un modello di personaggio, il gioco (partito dall editor) lo leggeva tutto in una volta e si fermava.
- Rimedio: in sottofondo ora si preparano solo gli altri pezzi; i modelli dei personaggi si caricano con la schermata del piano.
- Ho anche scritto `Tools/scalda_ddc.sh`, che prepara in anticipo texture e modelli (6011 pezzi, 15 minuti). Da solo non ha cambiato molto, ma non fa danni.
- Misura in città, 7 minuti di camminata: scatti oltre 1 s da 9-12 a 2, il peggiore da 4,7 a 1,5 s. Circa 38 fps.
- Il "blocco di 30 secondi" era l'avvio del gioco (primo fotogramma), non il passaggio tra città e piano.

## Ancora aperto
- Cuore di Ghiaccio (35) e Surtr (40): la camera finiva dentro la roccia, perché la stanza del padrone era troppo vicina al piano e nella Caldera la roccia ci entrava. Ho spostato la stanza più lontano: Surtr ora si vede intero (provato). Il Cuore di Ghiaccio va ancora riprovato.
- Su quel piano Yuki-onna fa una mossa prima che compaia il padrone dell arena: nell arena non dovrebbero esserci altri padroni.
- Restano 2 scatti di 1-1,5 s in 7 minuti (cittadini nuovi caricati sul momento).
