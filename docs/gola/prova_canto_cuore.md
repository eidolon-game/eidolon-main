# Il canto e il cuore

## Prova in gioco da eseguire su uno slot di collaudo

Usare una copia di prova senza sovrascrivere la partita personale. Annotare sempre se il salvataggio è preparato o contiene aiuti. Le prove del verificatore usano dati sintetici.

1. Entrare in locanda e andare a casa, prima e dopo la prima discesa. Raccogliere una pagina e un verso. Verificare che il diario mostri solo i testi conosciuti, che la lettura prosegua su schermo piccolo e che tastiera e pad possano tornare alla bacheca. Ricaricare e cercare il foglio successivo nello stesso blocco.
2. Al piano 100 confermare che con sei versi non appare Canta. Con sette versi e una divinità caduta in tana, attendere il comando. Tenere O oppure B del pad per un secondo. Provare anche rilascio anticipato, pressione precedente al comando, menu aperto, seconda divinità assente e combattimento fuori tana. Nessuno di questi casi deve concedere il patto. Per un personaggio neutro vale la divinità rimasta.
3. Proseguire dal gancio, poi ricaricare. Dopo il canto, Abel rimane al 101 anche dopo un colpo che supererebbe la soglia del terzo di vita. Verificare onda, recupero, assenza del risveglio e morte effettiva nella seconda fase. Con Nyx, a +20 e −20 verificare rispettivamente L’alba e La Gola in guerra. Con Erebo verificare Giorno e notte e La notte senza fine. Ripetere a ±19 per i due esiti intermedi.
4. Senza canto sconfiggere entrambi. Accettare e rifiutare l’offerta a onore −60 e asse Gola +60. Ripetere a −59 e +59 per escludere l’offerta. Verificare abitanti o difensori della Gilda, gesti del gigante, tre vene e cuore. Bevi richiede onore negativo. Dopo Brucia o Bevi senza alleanza deve ancora esserci un duello. Con alleanza il tradimento chiude lo scontro. Ricaricare a ogni cambio di fase e verificare che una decisione salvata non si ripeta.
5. Provare il finale anticipato a casa con entrambe le condizioni familiari. Annullare la seconda conferma. Poi confermare e ricaricare durante il duello con Mira e prima del giudizio. Nell’altro ramo verificare dissolvenza, testo di sostegno leggibile e chiusura esplicita. Questi esiti non attestano una discesa completa.

## Prove da conservare

Allegare la traccia prodotta in Saved/Tracce, i dati del salvataggio di prova e gli scatti dei passaggi, solo localmente. Controllare con Tools/verifica_percorso.py. Una ripresa, un aiuto o una partita guidata devono restare riconoscibili. Il collaudo assistito del ramo ordinario non vale come partita completa.

I controlli in tests/test_epiloghi_pm.py e tests/test_trama02_fasi_ripresa.py leggono il codice. Il modello in tests/oracolo_finali.py controlla le combinazioni ammesse. Per la verifica geometrica fornire a tests/lg_trama_01_ui.py il percorso di Roboto-Regular.ttf del motore. Gli scontri e le inquadrature richiedono una verifica con Unreal.
