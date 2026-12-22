# Scheda di accettazione · asset 3D

Usare una copia per una sola revisione. Registrare per ogni riga **verificato**, **da correggere**, **bloccato**, **non applicabile** o **NON ESEGUITO**, con valore osservato, metodo e riferimento alla prova. Un campo vuoto resta aperto. Tenere separati studio, import e movimento nel gioco. Se l’asset raggiunge già lo standard richiesto, allegare le prove e concludere senza modificarlo.

| Identità | Da compilare |
| --- | --- |
| ID, ruolo, scena, distanza e frequenza | … |
| Titolare della riserva, ticket, altri lavori e dipendenze | … |
| Registro e file effettivo, repo, commit, percorso e SHA-256 prima | … |
| Provenienza, diritti, eccezioni e materiali esclusi | … |
| Branch, PR, commit e SHA-256 dopo | … |
| Tre difetti osservati e loro cause, oppure motivo per non intervenire | … |
| Vincoli di scala, pivot, collisione, rig, comportamento e tempi | … |

| Controllo | Evidenza richiesta | Esito e prova |
| --- | --- | --- |
| Profilo e funzione | Prima/dopo alla stessa posa, focale, scala su schermo, luce e risoluzione. Includere dettaglio e distanza d’uso. | … |
| Superfici | Raccordi, ombre d’innesto, normali e UV, colore, rugosità, metallicità e colori vertice se necessari. | … |
| Movimento | Clip a velocità reale, intervallo visivo distinto da eventuali eventi di gioco, risposta su più angoli e frequenze. | … |
| Peso e deformazione | Punti d’appoggio, riferimento, deriva, scivolamento, estremi e ritorno. Distinguere compenetrazioni ereditate e nuove. | … |
| Interoperabilità | Riapertura separata del GLB in scena vuota. Dimensioni, ossa, curve, materiali, dipendenze, conteggi, validatore, errori e soglie motivate. | … |
| Import UE | Host autorizzato, versione esatta, revisione, importatore, impostazioni, scala, scheletro, clip, materiali, avvisi e pacchetti di prova. | … |
| Prova in gioco | Camera e illuminazione effettive, materiale finale, movimento continuo, confronto sincronizzato, prestazioni e difetti ripetibili. | … |
| Decisione | Difetti rimossi e residui, limite dei campioni, esito di studio ed esito in gioco distinti. Titolare dell’azione seguente e prossimo candidato motivato. | … |

## Prova breve per Brendon · MortarLeech

**Stato attuale** — Import UE 5.9.0 **NON ESEGUITO**. Movimento in gioco **NON ESEGUITO**. Non è stato utilizzato un host di Brendon. Non occorre interrompere #91. Ripetere solo su host e scena di prova autorizzati, fuori dalla demo.

1. Annotare commit candidato e SHA-256 del [GLB](MortarLeech.glb) e di [R28 D](README.md#origine). In una copia temporanea Win64 UE **5.9.0** usare due cartelle di import distinte e le stesse impostazioni. Niente rig condiviso con la demo, generazione di collisioni o sostituzione di pacchetti. Annotare importatore, conversione di assi e unità, log, avvisi e nomi dei file.
2. Verificare 237,72 cm di altezza a riposo, pivot alla radice, 12 giunti e clip da 6 s a 24 Hz, senza moto della radice. Controllare sei materiali, colore base sRGB moltiplicato per fattori e colori dei vertici, normali tangenti +Y convertite una volta, rugosità G e metallicità B lineari. Se mancano canali o clip, registrare il difetto d’import prima di valutare la resa.
3. Nello stesso punto autorizzato visualizzare una variante per volta. Per il confronto con lo studio, il riferimento degli otto nodi è 0,1 cm sopra il pivot e il cuscinetto arriva 1,7 cm sotto il pivot. Nessuna correzione di scala. Riprodurre il ciclo di studio senza associarlo agli eventi di danno. Con camera, materiali, ombre ed esposizione effettivi passare dalla fronte a ±30° intorno a 2,97 m. Ripetere il percorso per ciascuna variante e catturare almeno due cicli continui per lato del confronto, più un dettaglio dell’innesto. Annotare FoV, distanza, risoluzione, fps, LOD e profilo grafico. Se manca un contesto autorizzato in movimento lasciare questa voce **NON ESEGUITO**.
4. Rivedere 2,50–2,917 s (pose 60–70), arretramento e ritorno. Annotare primo e ultimo fotogramma leggibile, eventuale sparizione o bagliore, deriva degli appoggi, tagli delle punte, contatti con pavimento, parete e camera. Misurare il costo relativo di mesh e texture. Scartare in caso di nuovi incroci, segnale illeggibile o variazioni involontarie del contratto. Le soglie in pixel di studio sono riferite alla sola camera R28.
5. Riportare nel [ticket #110](https://github.com/eidolon-game/eidolon-main/issues/110) conferma della revisione e successivo esito separato, con ambiente, misure, limiti e prove autorizzate. Nessuna conclusione di prontezza basata sul solo import. La decisione sulla sequenza resta a Simba.
