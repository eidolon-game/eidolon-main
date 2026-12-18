# La Gola — pomeriggio del 4 novembre: prova, correggi, riprova

Dalle 13 alle 18 ho giocato e collaudato il gioco a ciclo continuo. Ogni giro comprende:
- compilazione;
- collaudo automatico di tutti i comandi;
- giro di foto automatiche (inquadrature fisse di menù, città, dungeon, personaggio e mostri) che controllo a occhio;
- correzioni.

## Come si gioca adesso
- **`D:\LaGola\GIOCA.bat`** avvia il gioco in finestra 1280×720 con DirectX 11 (più stabile sulla Vega 10). Si apre il menù del titolo.
- **`GIOCA_SALTA_MENU.bat`** va direttamente in città, per le prove.
- **`Tools\ciclo.bat`** fa un giro completo:
  - compila;
  - aggiorna i comandi;
  - sistema i materiali;
  - lancia il collaudo (risultato in `Saved\collaudo.txt` e `Saved\ciclo_stato.txt`);
  - scatta le foto in `Saved\Foto`.

## Cosa c'è di nuovo
**Menù e presentazione**
- Titolo con Nuova partita / Continua (se c'è un salvataggio) / Comandi / Esci, sopra una veduta della città.
- Introduzione in 5 pagine con il testo che si scrive da solo; Invio per andare avanti, Esc per saltare.
- Creatore in 4 schede (Identità, Corpo, Volto, Stile) su una pedana illuminata a parte, con nomi leggibili. I comandi sono:
  - frecce su/giù per la riga, sinistra/destra per il valore;
  - Q/E per cambiare scheda;
  - R per un aspetto casuale;
  - Z/C per ruotare il personaggio;
  - mouse e rotella;
  - Invio per iniziare.
- Pausa con Esc o Start: Riprendi, Comandi, Torna al titolo, Esci. Funziona anche a gioco fermo.
- Schermata Comandi (F1) con tastiera e controller affiancati.

**Comandi umani e controller**
- Si cammina con WASD o con le frecce. Nessuna sigla tecnica (LMB, RMB): si legge "clic sinistro", "Spazio" e così via.
- Controller completo:
  - levette per muoversi e girare la camera;
  - RT per attaccare, LT per parare, B per schivare, A per usare;
  - X/Y per afferrare e lanciare, LB/RB/L3 per i Doni;
  - croce per erba, acqua e bussola;
  - View per le abilità, Start per la pausa.
- Le scritte cambiano da sole tra tastiera e controller.
- Dialoghi: si sceglie la risposta con le frecce o la croce, si conferma con E/A/Invio. Anche 1–4 funzionano ancora.

**Capire cosa fare**
- Obiettivo sempre visibile in alto a sinistra, con un segnalino dorato nel mondo e la distanza in metri. Se il punto è fuori schermo compare una freccia sul bordo. La sequenza è:
  1. Gilda;
  2. Argano;
  3. Chiave del Piano (cassa o mostro con l'aura dorata);
  4. scale.
- Suggerimenti brevi nei primi minuti (muoversi, parlare, combattere, parare, bere, curarsi).
- Titolo del luogo all'ingresso (SOGLIA, PIANO 1 — Le Cripte di Sale…).
- Il prompt [E] non sfarfalla più tra due NPC: resta su quello che hai davanti e preferisce le persone alle porte.
- I messaggi spariscono da soli e il registro non ripete le frasi.

**Combattimento**
- Numeri del danno, barre della vita sopra i mostri feriti o in allerta, hit-stop sul colpo.
- Lo Spadaccino schiva con un passo indietro.
- Arco e pistola mostrano la scia del colpo.
- I mostri grandi si colpiscono dal bordo, non dal centro.
- Alla morte compare la schermata "SEI CADUTO" e poi il risveglio.

**Bug gravi trovati e corretti**
- **La "lastra" gigante in piazza** erano i capelli: l'osso della testa del corpo di Blender ha scala ~97, quindi capelli, barba, corna, spada e scudo diventavano enormi. Ora prendono la scala del corpo.
- **Il personaggio che volava in cielo**: l'anello della cura era solido e seguiva il giocatore, che ci stava sopra e veniva sollevato all'infinito. Ora gli effetti visivi non sono più solidi.
- **Camera dentro i muri e primi piani enormi**: oggetti piccoli, mostri e guardie non bloccano più la camera. L'inclinazione è limitata e il corpo si nasconde se la camera gli finisce addosso.
- **Modelli fuori scala**: se un modello importato è 100 volte troppo grande viene riportato a misura.
- **Vestiti e pelle**:
  - i set di classe erano quasi neri, ora hanno il colore della classe (rosso Spadaccino, blu Scudiero, verde Arciere, ocra Pistolero);
  - pelle e capelli seguono il creatore, e gli NPC grigi (es. Capitano Dorn) sono stati colorati;
  - il materiale base ora è abilitato ai modelli animati (prima usciva a scacchi).
- I piedi restano a terra anche per nani e personaggi alti; lo scudo ha la misura giusta; la spada è tenuta dritta.
- **Dungeon**:
  - la nebbia non è più bianca e l'esposizione è sistemata;
  - una lanterna calda attorno al giocatore illumina il dungeon;
  - non ci sono più righe bianche tra le mattonelle;
  - all'arrivo si guarda verso il piano e non contro la porta.
- **Città**:
  - terreno e mura con texture;
  - specchio e casse vere;
  - lampioni senza pali doppi;
  - luce meno slavata.

## Collaudo automatico (55 prove, tutte superate all'ultimo giro)
- **Comandi e mappature:** tastiera, frecce e controller.
- **Corpo, vestiti e misure:** misure di tutti i pezzi del personaggio e animazioni.
- **Movimento e camera:** 4 direzioni, camera, prima persona.
- **Combattimento base:** attacco, parata, schivata.
- **Consumabili e Doni:** erba, acqua, i 3 Doni.
- **Menù e cavalcatura:** abilità, cavalcatura.
- **Mondo:** dialogo con un NPC, piano generato, obiettivo con segnalino, cassa aperta, mostro colpito.
- **Combo e classi:**
  - combo da 3 colpi con 3 animazioni;
  - parata alla Metal Gear e attacco rosso non parabile;
  - guardia dello Scudiero, arco, pistola con ricarica.
- **Progressi:** abilità comprata, sete, morte e risveglio.
- **Percorso completo:**
  1. Gilda;
  2. Argano verso il piano 1;
  3. chiave e scale verso il piano 2;
  4. Pietra del Ritorno verso Soglia.

## Da sapere
- La GPU integrata è andata in crash una volta con DirectX 12 (errore di dispositivo D3D). Ora si usa DirectX 11. Se succede, basta premere OK: il gioco si chiude e si riavvia.
- I vestiti sono "seconda pelle" estratta dal corpo: da vicino si vedono ancora delle chiazze dove pelle e vestito si sovrappongono. Il rimedio vero è ritagliare il corpo sotto i vestiti in Blender.
- Le texture del terreno sono procedurali e da vicino risultano "rumorose".
