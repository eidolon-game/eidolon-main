# Registro di verifica

Le prove della Gola precedenti alla fusione si riferiscono a un progetto diverso dal candidato di Prima Discesa. I dati della colonna Windows si riferiscono alla macchina locale con UE 5.9.0, changelist 61469031, e compilatore MSVC 14.50.35717 selezionato dal motore.

| Prova | Revisione | Stato | Evidenza |
|---|---|---|---|
| Prima Discesa Win64, UE 5.6 | Game 72562e30e4a5988d648845e62b5eb7df94e9ae98 | NON ESEGUITO | PR 30 in origine, nessuna prova di un eseguibile consegnato |
| Integrità Git | [ref](ref.tsv) | PASS | Sei controlli completi e confronto delle 57 teste delle PR |
| Layout della campagna | c10b7f1129f0c09ff8cb2fef2e0396092f2b39ec | PASS | Python, create_authored_campaign_maps.py --validate. Prologo, 21 piani, 79 provvisori, 23 capitoli e 100 sale della Scala |
| Trial08 | c10b7f1129f0c09ff8cb2fef2e0396092f2b39ec | PASS | create_trial_08.py --validate, solo layout |
| Perforatore | c10b7f1129f0c09ff8cb2fef2e0396092f2b39ec | PASS | import_mine_borer.py --validate, quattro parti, 97.916 triangoli e tre suoni |
| Compilazione Windows | 256b96b80917c65b12c947e16045e23339555d63 | IN CORSO | Copia pulita su D, esito da aggiornare |
| Avvio Editor | da verificare | NON ESEGUITO | Richiede esito di avvio e log |
| Packaging | da verificare | NON ESEGUITO | Serve un archivio Windows verificabile |
| Avvio senza Editor | da verificare | NON ESEGUITO | Richiede LaGola.exe e processo di gioco |
| Partita | da verificare | NON ESEGUITO | Occorrono riscontri di gioco dopo il caricamento |
| Ripresa | da verificare | NON ESEGUITO | Richiede la chiusura del primo processo e il riscontro nel secondo |
