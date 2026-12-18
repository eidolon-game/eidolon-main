# La Gola — resoconto del pomeriggio dell'8 novembre

## Cosa c'è di nuovo da provare
- **Porte nella parete.** L'ingresso del piano è addossato a un muro. L'uscita è un buco scavato nella roccia, con la scala che scende al buio e una luce fioca dal fondo; si passa solo con la chiave. Attorno al buco ci sono massi e un dettaglio diverso per bioma: cristalli di sale, radici che pendono, pozze, schegge di ghiaccio, coralli, denti di pietra, ossidiana, ingranaggi di cenere, costole, denti. Negli ultimi dieci piani resta la bocca del mostro con l'argano, in cui ti cali dentro.
- **Dungeon ad anello.** Al centro di ogni piano c'è il baratro della Gola (tranne al 69): ponti che lo attraversano, la staccionata sull'orlo, sotto il buio con le luci dei piani di sotto. Le zone isolate dal vuoto vengono collegate scavando nella roccia.
- **Cartina del piano.** È una pergamena: il terreno ha il colore del bioma, i bordi sono a inchiostro, la roccia è tratteggiata, il baratro ha i cerchi che scendono, i bordi della carta sono bruciacchiati e c'è la rosa dei venti. I simboli sono tondi e disegnati bene: uscita con gli scalini, ingresso, forzieri, segreti a stella, bivacchi.
  - Padroni: teschio rosso con la corona e il nome. Capi viola, élite e Nemesi arancioni.
  - Tana del padrone: contorno dell'arena e spade incrociate.
  - **L / L3** apre e chiude la legenda.
- **Manina alla Dark Cloud.** È un guanto bianco liscio, reso in Blender, e quando prendi un oggetto si chiude a pugno.
- **Gemme e sfere.** Le gemme sono sfaccettate a taglio brillante. Le sfere sono **bianca perla** per le armi benedette e **nera ossidiana** per le maledette, tutte e due lucide.
- **Voci.** Piper ha generato le 463 battute mancanti e le sto importando nel gioco.

## Decisioni prese con te oggi
- Armi a 4 livelli (10 → 20 → 20 → 40), ognuna in versione benedetta e maledetta.
- L'arma base ha una **linea sua**, con 8 rami (uno per elemento) e il suo nome. Le armi hanno 1, 2 o più elementi: la somma media dei punti è simile, e se gli elementi sono tanti la forza si divide. Le gemme decidono il ramo.
- Reliquia maledetta (arma Sacra maledetta) e reliquia benedetta (arma del Vuoto benedetta): la parola "reliquia" compare solo nell'etichetta.
- Benedire o maledire costa il 50% del prezzo dell'arma e il 50% della vita per un piano. Il piano lo scegli tu, ma dev'essere del bioma in cui sei.
- Fab: solo asset gratuiti (un ordine a 0 € va bene). Gli FBX li scarico e li importo io.

## Fab
26 asset gratuiti sono nella tua libreria: rovine, miniera, caverne, tunnel di lava, villaggio medievale, tempio, rocce, lava, pini morti, statue, torce, fuoco, mostri, una spada e le animazioni di Epic. Underground Tunnel l'ho preso a 0 €, perché era gratis solo fino al 17 novembre. Elenco in `Docs\ASSET_FAB.md`. I download vanno su `D:\Fab_Download`.

## Collaudo
- Ultimo giro: **124 prove su 124 ok**. Nella partita automatica di 3 minuti nessun morto e nessun blocco.
- Corretto un difetto del collaudo: la prova dei padroni, con un fotogramma lento, cancellava la lista dei padroni e bloccava le prove successive.
- Ora i padroni vaganti compaiono tra 250 e 370 m da te.

## Da fare
- Scaricare gli FBX di Fab e sostituire gli asset provvisori più brutti (pareti, rocce, torce, barili).
- Icone vere anche per armature e vestiti (ora sono sagome piatte).
- Collegare al gioco il catalogo delle armi (benedette e maledette, prete e Mercato Nero).
- Il padrone del Lago (Nuckelavee) a volte non compare nella prova del boss: da indagare.

## Sera dell'8 novembre
- **Piano rotondo**: tutto il piano è la Gola, un grande cerchio. Niente buco nero al centro: ci sono 6-10 affacci sul baratro, con la staccionata e le luci dei piani di sotto.
- **Discesa per bioma**: nel Bosco, nella Caldera, nel Mare e nel Tempo ti cali con la corda da un affaccio. Negli altri biomi c'è la porta con la scala nella parete. Nella Bocca resta la bocca del mostro.
- **Corda di risalita**: cala dopo 10 minuti di gioco (la pausa ferma il tempo) in un punto da cercare. Cade anche davanti a te quando apri l'uscita: scegli se scendere o tornare su. La Pietra del Ritorno resta nei piani 1 e multipli di 5.
- **Icone**: pittogrammi in rilievo resi in Blender per la cartina e la minimappa (forzieri, teschi, padrone con le corna, bivacco, segreto, erba, nemico, tana, cursore). La porta con la freccia in giù segna la discesa, la corda con la freccia in su la risalita. La minimappa ha il terreno dipinto coi colori del bioma.
- **Padroni**: le ultime parole in una piccola scena al rallentatore (`Content_Raw\Dati\ultime_parole.txt`). Ogni padrone ucciso schiarisce il suo blocco.
- **Armi**: l'arma base ha una linea sua con 8 rami (23.760 armi tra benedette e maledette). "Reliquia" compare solo nell'etichetta.
- **Lore** (`Docs\Lore\`): trama completa con tutte le risposte di stasera. Il gigante Varn; Erebo (Vuoto) cancella la luce, Nyx (Sacra) canta la ninna nanna. Il Lanternaio al 70. Il genitore che dubita di Abel. Le prove su Abel (il riflesso adulto e l'ombelico). L'indagine solo dopo il padrone del 50. Mira col karma negativo muore di overdose nella Casa del Peccato. Finali: La prossima volta, Cenere, Ninna nanna, Dio del Vuoto, Finale zero. Un revisore la sta rileggendo per eliminare i buchi di trama.
- **Voci**: 1051 battute di Piper sono nel gioco.
