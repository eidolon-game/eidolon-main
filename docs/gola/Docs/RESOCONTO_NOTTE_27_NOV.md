# Resoconto della notte 26→27 nov (Claude Code)

## In breve
La RAM è rimasta piena per tutta la notte: tra 0,4 e 2,6 GB liberi, con la memoria impegnata a 28-30 GB su 33. Chrome è rimasto aperto, con 63 processi.
Il sistema di permessi mi ha impedito di chiuderlo. Ho provato a compilare con un solo processo, ma la memoria impegnata era a 29,9 GB su 31,8 e ho fermato tutto per non bloccare il PC.
**Quindi stanotte non ho compilato e non ho fatto prove.** Il gioco che trovi è lo stesso di ieri.

## Cosa ho fatto (tutto lavoro su testo, già in git)
- **Stanze del dungeon controllate**: `Tools/valida_stanze.pl` controlla tutte le stanze. Errori veri corretti:
  - Mare (piani 41-50): l'uscita "la bocca del leviatano" era chiusa dentro il cranio, ora è raggiungibile;
  - Cripte: il ponte sul crepaccio non attraversava il crepaccio (metà sala irraggiungibile);
  - Mare: le stive delle navi del porto erano buchi chiusi (ora sono piene);
  - Cripte: nell'ossario a nicchie due sarcofagi tappavano un corridoio;
  - catalogo delle Cripte: 15 stanze con angoli chiusi o alberi di sale che sbarravano il passaggio.
  Gli errori che restano nel validatore riguardano la larghezza dei varchi, cosa che nel gioco non conta.
- **Riparatore** `Tools/ripara_stanze.pl`, solo per i cataloghi generati: sulle stanze fatte a mano mura anche i grossi arredi voluti.
- **30 stanze nuove disegnate a mano**, in tutti i biomi (`Content_Raw/Dati/mano_<bioma>.txt`):
  - Bosco: la cattedrale delle radici, il cervo pietrificato, la tana dei tronchi cavi e altre;
  - Lago: il mercato sommerso, il campanile caduto, la casa con la luce accesa;
  - Caldera: il ponte di crosta sulla lava, la fucina dello Jotun, il cimitero dei giganti;
  - Mare: il relitto spaccato in due, la cassa toracica del leviatano;
  - Pietra: la sala del cuore;
  - Sole: la galleria degli specchi d'oro;
  - Tempo: il pranzo interrotto, le eco dei Discensori ancora a tavola;
  - Ventre: il palato dei denti;
  - Bocca: i pellegrini fermi, i giocattoli di Abel.
- **Codice scritto, da compilare** (`GolaSezioni.cpp`): il gioco legge i file `mano_*`, comprese le 12 stanze delle Cripte del 25 nov, che finora ignorava, e le preferisce a quelle generate.

## Ancora da compilare e provare (primo giro col PC libero)
1. Salvataggi (`GolaGameMode.cpp`, scritto il 25 nov):
   - copia di sicurezza della partita prima di riscriverla (`Saved/SaveGames/Copie`, ultime 12);
   - tutte le prove automatiche nel posto di prova, così non toccano più la tua partita.
2. Stanze a mano nel gioco: nel registro deve comparire `[SEZIONI] blocco N: X sezioni (Y a mano)`. Poi foto dei piani 1, 11, 21, 31.

## Domanda per te
- **Puoi chiudere Chrome prima di andare a dormire?** In alternativa, aggiungi nelle impostazioni di Claude Code una regola che mi permetta di chiuderlo di notte. Con Chrome aperto il turno di notte non può né compilare né provare.

Non ci sono foto prima/dopo: stanotte il gioco non è mai stato avviato.
