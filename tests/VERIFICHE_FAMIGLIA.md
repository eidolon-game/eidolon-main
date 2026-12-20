# Famiglia di Abel — tabella di accettazione

Base letta con `git show 866c243:percorso`. Fonti in `docs/gola/Docs/Lore/` alla stessa revisione.
Eseguire `python -B tests/oracolo_famiglia.py -v` dalla radice. I test simulano i requisiti.
La colonna sul codice riporta una lettura statica di `Source/LaGola/`. Nessuna partita o lettura di slot.

Isaia è `papa`, Eva è `mamma`. Ripetere ogni percorso con entrambi come genitore che dubita.
Alla ripresa controllare identità, visitatori, battute e stato di Mira prima e dopo l'evento indicato.
Il modello usa traguardi narrativi già raggiunti. Il solo ingresso al piano 50 non certifica la vittoria.

| Prova e riferimento in TRAMA.md | Ingresso e punto di ripresa | Risultato atteso e caso da respingere | Riscontro in 866c243 |
|---|---|---|---|
| Identità e visite, 206, 221–223, 596 | Inizio, poi visite ogni 5 piani, karma −1, 0, +1. Riprendere dopo la seconda visita e prima di Hafgufa | Sempre lo stesso genitore. Domanda ogni tre visite, confidenze ancora disponibili dopo il rinvio. La stessa visita non conta due volte. Nessuna indagine prima della vittoria | Nessuna chiave `fam_dubbio_*` nei sorgenti. GolaGameMode.cpp 617–619 esclude il ramo FamPath 2 dalle visite periodiche, 2101 ricalcola la prossima dal massimo raggiunto. A 2233 le prove automatiche possono aggirare il vincolo |
| Notte, 123, 223–231 | Prima visita dopo Hafgufa, accettare o rinviare. Riprendere prima del catino, fra le prove e prima della mossa | Riflesso, ombelico, poi Abel nella stessa notte. Al 60 parte anche dopo due rinvii. Vietati salto del 55, secondo attacco o rinvio oltre il 60 | GolaFamily.cpp 27–36 usa degrado e soglie di onore e profondità. Può far partire la scomparsa dal 30. Non prova la vittoria su Hafgufa |
| Mira con karma ≥ 0, 449–456 | Indagare al 50, 55 o 60. Riprendere a +2 e +3 | Muore solo chi dubitava. Mira segue Abel esattamente a +3, anche con karma zero. Nessuna richiesta del finale zero prima della scomparsa | GolaFamily.cpp 34–36 richiede onore ≥ 20 e usa FamPosDay. GolaGameMode.cpp 1478 chiama FamilyDay prima di avanzare. Verificare in gioco il piano effettivo |
| Variante A, 459–465 | Karma negativo, indagare al 50 o al 54. Riprendere subito e al 55 | Muore l'altro genitore, chi dubitava è rapito vivo. Nelle fogne solo indumento e segno della campana. Mira viva prima del 55, poi morta alla Casa del Peccato. Sale nero solo in A | GolaFamily.cpp 27–31 sceglie la vittima a caso a degrado 80 e lega la morte di Mira a 95. Possibili eventi prima o dopo la scadenza |
| Variante B, 467–470 | Arrivare al 55 dopo il rinvio. Riprendere dopo la morte di Mira, indagare ora o attendere il 60 | Prima la morte di Mira, poi la strage. Chi dubitava è ferito ma vivo nelle fogne, sparisce verso l'85. Evitare sia il rapimento immediato sia un secondo incontro dopo la sparizione | La coppia di chiavi a GolaFamily.cpp 28 non data la strage e non identifica la variante |
| Cenere, 472–479, 603 | A e B al 101. Riprendere prima e dopo la ferita, nella folla e al ritorno | Ferito chi dubitava, ancora vivo fino a dopo Varn. Nella folla solo il primo morto. Mai Mira, mai entrambi, nessuna confessione. Alla fine casa vuota | GolaFinale.cpp 315–325 mette in scena Mira per karma ≥ 0 senza una scena equivalente per il genitore. A 430–432 compaiono insieme Isaia ed Eva e viene marcato morto il padre |
| La prossima volta, 450–454, 603 | Karma ≥ 0, riprendere prima e dopo il villaggio | Dubita Isaia → Eva al Tempio. Dubita Eva → Isaia solo alla porta, poi nessun superstite. Vietato far riapparire Eva | GolaFinale.cpp 418–426 imposta insieme `isaia_sacrificio`, `eva_salva`, `fam_morto_papa`. A 686 Eva è ancora al Tempio |
| Ninna nanna e Tredicesimo, 486, 495, 506–525 | Confrontare lo stesso ingresso al 101 con e senza villaggio. Prove negative per offerta e Bevi | Ninna senza villaggio o folla. Nel positivo nessun sacrificio alla porta. Nel negativo Mira è già morta al 55 in tutti i rami. Il Tredicesimo conserva la tomba di Mira | A 430 il controllo della folla esclude l'alleanza. Verificare separatamente chi si vede in quel ramo. La tomba richiede riscontro visivo |
| Accesso al finale zero, 528–541 | Riprendere prima e dopo la scomparsa positiva, oppure tra i due eventi negativi e dopo entrambi | Nel positivo lo chiede il superstite. Nel negativo casa vuota solo dopo strage e morte di Mira. Un genitore nelle fogne non è un interlocutore in casa | GolaFinaleZero.inl 17–22 dipende ancora da FamPath, FamPositive e coppie morte/sparizione. A 198–199 filtra i genitori con le vecchie chiavi |

## Compatibilità con i vecchi dati

GolaGameMode.cpp 2898 e 2975 conserva Flags, FamPath, FamPositive, FamPosDay, VisitaGiorno,
FamDegrado e DeepestFloor. I casi seguenti usano insiemi sintetici. Nessuna conversione automatica.

| Dati al rientro | Cosa si può concludere | Rischio da evitare |
|---|---|---|
| Esattamente una fra `fam_dubbio_papa` e `fam_dubbio_mamma` | Identità esplicita, da mantenere | Riassegnarla alla visita o alla ripresa |
| Nessuna, oppure entrambe | Identità ignota oppure contraddizione | Scegliere casualmente o riscrivere lo slot durante il controllo |
| `fam_fatto` con `fam_morta_mamma` e `fam_sparito_papa`, o coppia inversa | Il genitore sparito è un candidato per il ramo negativo. L'estrazione precedente era casuale | Scambiarlo per identità storica certa. Anche con `mira_morta` non si ricava l'ordine A/B |
| `fam_morto_mamma` nella nuova logica | Il vecchio nome è **`fam_morta_mamma`**. Preservare la lettura o normalizzare entrambi come un unico fatto | GolaGameMode.cpp 2048 e GolaFinaleZero.inl 19, 198 ignorano la nuova grafia se usata da sola |
| Solo FamPath 2 e FamPosDay, oppure solo VisitaGiorno | Si può conoscere una vecchia progressione, senza identità certa, numero di confidenze o garanzia di Hafgufa vinto | Usare la data del vecchio evento come notte canonica o forzare una seconda notte |
| `fam_servi`, `isaia_sacrificio`, `eva_salva`, morti doppie o morte e sparizione della stessa persona | Fatti finali precedenti o dati ambigui. Nessuna deduzione automatica del genitore | Far rivivere un morto o dedurre chi è morto per primo dal solo stato finale |

## Limiti del confronto

- `test_riprese_equivalenti` confronta 24 itinerari con una copia JSON in memoria prima di ogni passo e con esecuzione continua. Non verifica la serializzazione Unreal, i dialoghi reali o la stabilità del gioco.
- `verifica_epilogo` confronta una lista di familiari nella folla, il superstite e la sorte di Mira con lo stato all'ingresso del 101. I casi negativi riproducono gli esiti errati letti nel sorgente. Per i finali alternativi si assume l'accesso già ottenuto. Il dettaglio dopo Varn è verificato solo per Cenere. Il finale zero è controllato all'accesso.
- La visita iniziale resta fuori dal conteggio sintetico. La cadenza parte dalle visite periodiche. Il 54 rappresenta una visita facoltativa. Il 55 viene elaborato prima di una scelta nello stesso traguardo. Il passaggio della setta a 85 è un esempio. Il karma resta costante nei percorsi.
- Si seguono §§8 e 12 e INDIZI_PER_PIANO.md 30–32, 129, 163–170, 234–241. TRAMA.md 577–578 elenca ancora due punti aperti. Il superstite alla partenza per il villaggio è distinto da quello dopo la porta. Nessuna dipendenza aggiunta per Bakunawa e Tam alle righe 589 e 602.
