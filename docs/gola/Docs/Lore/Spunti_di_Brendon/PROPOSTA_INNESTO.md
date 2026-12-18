# Come innestare gli spunti della chat ChatGPT nella trama de La Gola (proposta, 30 nov)

Testo di partenza: `STORIA_CHATGPT_29_NOV.md`. Trama attuale: `Docs/Lore/TRAMA.md`.
**Brendon (30 nov): la lore di questa chat si svolgerà in gran parte in un GIOCO SUCCESSIVO** (giganti, titani, seconda cinta, altre città, dei). In La Gola restano solo i pezzi che combaciano con la trama attuale (Abel comparso, avventurieri che sviano).

## 1. Il fratello che "non c'era" la mattina (combacia quasi del tutto)
- **Nella trama attuale** Abel è il fratellino comparso col patto. Il Portatore non ha un falso ricordo della nascita, ma un **vuoto** che non ha mai notato (TRAMA, revisione punto 5).
- **Nella chat** te ne accorgi subito: torni dalla prima discesa e c'è un bambino di 3 anni che nessuno trova strano.
- **Proposta**: tenere lo spunto della chat, che è più forte e mette il mistero all'inizio.
  - La sera della prima discesa, a casa, c'è Abel: la famiglia lo tratta come se ci fosse sempre stato.
  - Il secondo giorno un amico ti dice che sei solo stressato.
  - Si tiene così anche il "vuoto": gli altri hanno il ricordo, tu no, perché il Portatore non viene toccato dal patto.
- **Da decidere**: cambia la revisione punto 5. Il Portatore si accorge subito ma non capisce, invece di "non l'ha mai notato".

## 2. Gli avventurieri di alto livello che si incupiscono (si aggiunge senza toccare niente)
- Brannock, Ghorza e chi conobbe Elia ventotto anni fa sono i candidati naturali: quando nomini tuo fratello cambiano discorso.
- Si può fare con una battuta in più nei dialoghi della Gilda, che compare solo dopo aver parlato di Abel (flag già esistente sulla storia del fratello).

## 3. I compagni: 3 amici di sempre + 3 conosciuti nella Gola (nuovo)
- Oggi si scende da soli, con al massimo il famiglio.
- **Proposta leggera**: i compagni come personaggi ricorrenti negli accampamenti e negli avamposti (20,5 / 40,5 ...): parlano, raccontano, qualcuno sale di rango e ti rivela pezzi di verità, come nella chat.
- Compagni che combattono al tuo fianco sarebbero un sistema grosso: dopo il combattimento, se Brendon lo vuole.

## 4. Il dungeon "finto" della Gilda, la seconda cinta, i giganti e i titani (in contrasto con la trama attuale)
- **Nella trama attuale** la Gola è vera: Erebo, lo Xilabà, Abel Signore al 101.
- **Nella chat** il dungeon è un addestramento costruito dalla Gilda e il vero pericolo è fuori: giganti, titani, dei.
- **Proposta**: non sostituire, ma usarlo come **dopo il 101**.
  - Superata la Gola, il capo della Gilda ti dà il pass e ti rivela che la Gola non è l'unica e che fuori ci sono le altre città.
  - Il seguito (o un post-game) è "uccidi 100 giganti, raggiungi la seconda cinta", fino alla rivelazione dei titani mandati dagli dei.
  - Così non si contraddice il finale di Abel.
- **Decisione di Brendon (30 nov): i giganti, i titani e la seconda cinta sono il PROSSIMO GIOCO**, il seguito de La Gola. Qui non si fanno: al massimo un aggancio nel finale.

## 5. Le città diverse (montagna, vulcano, scogliera)
- Combaciano con i blocchi di biomi; restano naturali per il seguito o il post-game del punto 4.

## Fatto (30 nov, dopo il "vai" di Brendon)
- Punto 1: la culla è vuota prima della prima discesa; al primo ritorno c'è Abel e tutti in casa lo trattano come se ci fosse sempre stato (GolaFamily.cpp, flag `abel_visto`).
- Punto 2: nei dialoghi compare "Ti ricordi di mio fratello? Di Abel?". Brannock, Ghorza, Orwen, Dorn e Ysolde sviano il discorso, gli altri si stupiscono (GolaNPC.cpp, GolaGameMode.cpp).

## Cosa farei per primo (se Brendon approva)
1. La scena della sera della prima discesa con Abel già in casa (punto 1): è breve e dà subito il mistero.
2. Le battute degli avventurieri che sviano il discorso (punto 2).
