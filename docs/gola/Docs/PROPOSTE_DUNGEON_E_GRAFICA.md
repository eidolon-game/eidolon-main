# La Gola — proposte per la struttura del dungeon e per la grafica iperrealistica
*(notte dell'8 novembre 2026, da decidere con Brendon: per ora nessuna di queste cose è nel codice)*

## 1. Come sono fatti i piani oggi
- Ogni piano è una pianta **piatta** su una griglia (caselle da 2,6 m): 10-14 grandi **aree naturali** stile Monster Hunter (area 1 = accampamento), collegate da passaggi, più 26-40 stanze laterali di forme diverse (rettangoli, tonde, saloni con colonne, croci, a L, caverne).
- Il bioma cambia ogni 10 piani (Cripte di Sale, Bosco, Lago, Caldera, Mare, Pietra, Sole Nero, Tempo, Ventre, Bocca), ma **la forma del piano è la stessa per tutti i biomi**: cambiano solo muri, pavimenti e mostri.
- Il piano 1 è molto grande: circa 11.000 caselle calpestabili e 150-190 mostri. La partita automatica, in 3 minuti, arriva al piano 2.

## 2. Proposte per la struttura (scegli tu, si possono combinare)
**A. La Gola si vede.** Ogni piano è un **anello attorno al vuoto centrale** (stile Made in Abyss): balconate, ponti sospesi, cenge sul baratro. Dal bordo si vede il buio sotto e le luci dei piani di sopra. È l'idea più forte per l'identità del gioco e non andrà rifatta con la GPU nuova: cambierà solo l'aspetto, non la pianta.

**B. Una forma diversa per ogni bioma.** Il generatore usa regole diverse ogni 10 piani:
- Cripte di Sale: labirinto di cripte e corridoi stretti, porte, nicchie con le casse;
- Bosco: grandi caverne aperte, radici come muri, sentieri che si biforcano;
- Lago: isole collegate da ponti e passerelle, acqua che blocca o rallenta;
- Caldera: fiumi di lava da attraversare in punti precisi, piattaforme;
- Mare: zone allagate che salgono e scendono, relitti come stanze;
- Pietra, Sole, Tempo, Ventre, Bocca: ognuno con la sua regola (statue, specchi, ingranaggi, pareti vive, la Bocca a spirale).

**C. Pezzi fatti a mano + generazione.** Stanze speciali disegnate a mano (tana del boss, santuari, enigmi, trappole, tesori) incastrate nel piano procedurale: ogni piano resta diverso, ma con dei momenti memorabili.

**D. Più verticalità.** Piani su 2-3 livelli: scale, buche in cui calarsi, passerelle sopra le sale, scorciatoie che si aprono dall'altra parte (stile Dark Souls).

**E. Ritmo.** Piani più piccoli e più densi (obiettivo: 8-12 minuti per piano) invece che enormi: meno camminate a vuoto, più incontri, più chiavi e casse da cercare.

Il mio consiglio: **A + B + E** come prima tappa (danno identità e non vanno rifatti), poi C e D.

## 3. Grafica iperrealistica: cosa si può fare
Il PC di adesso (Vega 10 integrata, 16 GB di RAM) non regge Lumen, Nanite pesante, MetaHuman e asset in 4K: l'iperrealismo vero serve **una scheda video dedicata** (almeno RTX 3060 12 GB, meglio 4070) o un PC remoto.

Strade possibili, dalla più economica:
1. **Prepararsi adesso (gratis):** tenere tutti i modelli provvisori con nomi e dimensioni fissi, così quando arrivano quelli veri si sostituiscono senza toccare il codice. È già il criterio che usiamo.
2. **Asset gratuiti di qualità:** su Fab (il negozio di Epic) ci sono asset gratuiti ogni mese e una parte delle Megascans. Rocce, pavimenti, muri e rovine fotografati dal vero: con quelli i piani diventano fotorealistici. Da scaricare solo con il tuo ok.
3. **MetaHuman** (gratuito con Unreal): personaggi e PNG fotorealistici, compresi i volti nel creatore del personaggio. Serve la GPU per lavorarci e per farli girare.
4. **Dalle tue immagini ai modelli 3D con l'AI:** i riferimenti che mi hai mandato (spade, creature) si possono trasformare in modelli 3D con generatori immagine→3D. Alcuni girano in locale ma vogliono una GPU; altri sono servizi online, spesso a pagamento.
5. **PC remoto con GPU** (circa 30-50 € al mese, nel budget che avevi indicato): Unreal gira lì, io ci lavoro sopra e tu giochi in streaming. Prima di attivare qualsiasi cosa ti chiedo conferma.
6. **PC nuovo:** un desktop usato con 6-8 core, 32 GB di RAM e RTX 3060 (600-800 €) dimezza i tempi di compilazione e rende possibile l'iperrealismo.

## 4. Cosa serve da te
- Quale struttura preferisci (A, B, C, D, E)?
- Per la grafica: aspettiamo il PC nuovo o proviamo un PC remoto per un mese?
