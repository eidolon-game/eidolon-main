# Passaggi delle Cripte di Sale

Il primo ambiente usa i mattoni e gli inserti dorati del kit Cenere già presenti nel lotto locale. Le volte `B01_05_A` collegano le pareti dei passaggi larghi due caselle. Gli archi `B01_07_A` ne segnano l'ingresso e, nei tratti lunghi, l'uscita. Le sale a cielo aperto conservano la vista verso l'alto.

Le concrezioni piccole seguono i muri delle sale. Le stele e le vene di sale rispettano le corsie di passaggio. Sulle caselle da 2,60 m il limite degli arredi sparsi scende da uno ogni due caselle a uno ogni dodici, con un tetto di 200. I mucchi sparsi in mezzo agli spazi aperti rimangono solo dove è indicato un filone. Gli elementi architettonici sono istanze prive di collisione e non modificano la navigazione.

## Prove ripetibili

- Compilare `tests/cripte_cenere.cpp` come C++17 ed eseguire il binario dalla radice del progetto. Legge le 114 piante dei tre file delle Cripte, nelle otto combinazioni di rotazione e specchio. Controlla appoggi, passaggi stretti, sovrapposizioni e ingombro rispetto ai centri delle caselle. Le prove sintetiche coprono anche i due orientamenti di corridoi lunghi da una a quattordici campate, un'apertura sul vuoto e una scala.
- Eseguire `python -B tests/verifica_volte_cenere.py --kit <cartella-Modelli-di-KitBiomi>` con i due glTF locali. Interseca i triangoli con una fascia larga 5,20 m e con la corsia interna larga 3,80 m. La luce verticale minima misurata sotto l'arco è rispettivamente 2,686 e 3,155 m. Sotto le volte rimangono almeno 2,81 m.
- Le piante isolate non includono i corridoi scavati dal generatore, la posizione finale delle scale o la scelta casuale degli arredi. I conteggi della prova C++ riguardano le posizioni candidate in tutte le piante. Nel gioco le protezioni di altari e lumi usano anche i punti di sezione introdotti con la cappella.

## Controllo in partita

Verificare il registro `[VOLTE]` con quantità posate e previste per tipo, insieme a `[ARREDO]` per le concrezioni. Una sezione senza strettoie può legittimamente non avere volte. In caso di assi o proporzioni inattese il sistema evita il modulo e avverte nel registro.

Percorrere un corridoio in entrambi i sensi. Verificare ingresso, camera alle spalle, combattimento a ridosso degli stipiti, passaggio dalla luce esterna al chiuso e ritorno. Controllare l'assenza di scintillii sui bordi, vuoti nel soffitto, shader di riserva e cambi improvvisi di modello. Misurare i tempi dei fotogrammi senza registrazione e conservare scatti separati.
