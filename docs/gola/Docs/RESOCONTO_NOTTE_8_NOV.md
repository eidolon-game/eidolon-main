# La Gola — resoconto della notte dell'8 novembre (prima notte con Claude Code)

## Cosa è cambiato nel gioco
**Modalità (L3+R3)**
- **Tempesta**: ogni colpo prende da solo l'elemento a cui il nemico è più debole, anche con la magia.
- **Eco**: ogni colpo ha un'eco che colpisce di nuovo a metà forza un attimo dopo (con il suo numero e un cerchio runico).
- **Patto e Tradimento**: ora il colpo è davvero del tuo elemento (o di quello tradito). Prima davano solo il moltiplicatore di danno.
- **Danza delle Lame**: gli elementi ruotano sull'arma, come diceva la descrizione.
- Santa e Sangue Rubato c'erano già; per tutte e quattro le rare c'è una prova nel collaudo.

**Città**
- **Gilda e Locanda sono due sale diverse.** La Gilda è un salone di pietra alto, con stendardi, rastrelliere, scudi, torce, il tavolo con la pianta della Gola e le panche. La Locanda è una sala di legno bassa e calda, con camino acceso, tavoli e sgabelli, botti e bottiglie dietro il bancone, e una scala per le stanze.
- **La bottega di Maud usa la manina** come gli altri negozi.
- **I luoghi aperti adesso servono a qualcosa:**
  - mercato alimentare: cibo come alla taverna, di giorno;
  - Mercato Nero: un negozio, solo di notte;
  - arena: la fossa dei ratti con le scommesse;
  - campo d'addestramento: un'ora con le reclute di Dorn per 15 monete fa salire l'abilità dell'arma;
  - cimitero e Giardini della Regina: una volta al giorno il Vuoto scende un poco.
- I materiali delle case, degli alberi e dell'erba del borgo non finiscono più col materiale grigio di riserva.
- Nella mappa della città le etichette non vengono più coperte dai punti.

**Gola**
- **Minimappa**: ora è una finestra attorno a te, non tutto il piano schiacciato in un quadratino. Appena arrivato vedi bene la zona attorno, più una freccia rossa verso l'uscita se l'hai già vista.
- **All'arrivo nel piano** compari un paio di passi avanti: la Pietra del Ritorno non copre più mezzo schermo.

**Bug risolti**
- **Crash del gioco** (chiusure improvvise che potevano capitare anche a te giocando): un mostro che diventava élite mangiando gli altri, e soprattutto le animazioni dei mostri, che a volte venivano liberate dalla memoria mentre erano ancora in uso. Ho aggiunto alla partita automatica una modalità lunga (20 minuti) per stanarli: prima della correzione crashava dopo 3 minuti, ora fa 20 minuti senza problemi.
- **Morte all'arrivo**: il padrone del piano 10 (Gashadokuro), quando vaga per i piani 1-10, poteva comparire proprio davanti all'arrivo e uccidere un personaggio appena risvegliato, anche tre volte di fila. Ora i padroni in giro compaiono ad almeno 30 metri da te e dall'arrivo.
- **Padroni che sparivano**: una volta su sette il padrone del piano 30 non compariva nella prova. La causa più probabile: compariva mentre il pavimento caricava ancora, cadeva sotto il mondo e spariva, e in partita la sua tana non si sarebbe più chiusa. Ora un padrone, un sotto-padrone o una Nemesi che cade fuori dal mondo viene rimesso nel piano.
- **L'avviso "arma a pezzi"** usciva a ogni colpo quando l'arma iniziale era rotta: ora una volta ogni 30 secondi.
- Un albero della campagna spuntava dentro la Casa del Peccato: gli interni sono stati spostati lontano da tutto.
- I denti del personaggio usavano il materiale grigio di riserva.

**Prove automatiche**
- **Giro dei biomi**: un robot invulnerabile ha attraversato i piani dall'11 al 94, scendendo di uno ogni 75 secondi. Nessun crash, comprese le tane dei padroni (30, 40, 50, 60, 70, 80, 90), la Setta al 50 e il Velluto al 69. Così ho trovato e corretto anche due morti che passavano l'invulnerabilità del menu di prova (sete e danni nel tempo).
- **Collaudo**: prima si incastrava e veniva chiuso a forza dopo 30 minuti, senza resoconto. Ora c'è una guardia, e il giro completo dura circa 11 minuti. La prova dei padroni a volte "non trovava" Surtr: ora lo cerca per nome, anche nella forma evoluta.
- Il robot della partita automatica ora beve l'acqua benedetta quando ha sete, come farebbe un giocatore.
- **Partita lunga finale** (20 minuti, normale, senza invulnerabilità): nessun crash, 60 nemici uccisi, 4 morti contro le 12 di prima, e nessuna morte appena arrivati nel piano.

**Collaudo finale**: 123 prove su 123, compresi tutti e 20 i padroni.

## Da decidere con te
- **Difficoltà dopo la morte**: nella partita lunga il robot è morto 12 volte, quasi sempre al piano 1 subito dopo il risveglio. Il padrone del blocco 1-10 vaga e caccia, e ogni tua morte lo rende più forte ("evoluzione"). Per un personaggio di livello basso diventa una spirale. Vuoi che i padroni non salgano sopra un certo piano, o che dopo una morte ci sia un po' di tregua?
- **Struttura del dungeon e grafica iperrealistica**: le proposte sono in `Docs\PROPOSTE_DUNGEON_E_GRAFICA.md`.
- **Doppiaggio**: alcune battute nuove non hanno la voce, perché le voci provvisorie erano state generate nel cloud della chat. Per farle qui serve installare Piper (gratuito, gira anche senza scheda video) su D:. Lo scarico solo con il tuo ok.
