# Sistema di combattimento — piano e stato (dal 18 nov, turno notturno)

Brendon: "migliora il combat system tutta la notte e se finisci prima pensa alla grafica". Principi presi (non copiati) da Dark Souls (impegno, stamina),
Sekiro (postura, deflect), Metal Gear Rising (parry spingendo verso il nemico, peso dei colpi). Ogni pezzo nuovo ha una prova nel collaudo.

## Cosa c'era già (prima del 18 nov)
- Parry stile MGR (solo Spadaccino): spingi verso il nemico (75°) e attacca entro 0,30 s dall'impatto; perfetto entro 0,10 s -> contraccolpo (Riposte: rallentatore, barcollo, danno x2,5).
- Scudiero: guardia (stamina), guardia perfetta se alzi lo scudo all'ultimo; Arciere senza difesa attiva.
- Schivata con invulnerabilità; schivata perfetta (ultimi 0,3 s) -> rallentatore e critico.
- Nemici: anello di preavviso (arancio = parabile, rosso = imparabile / carica / onda, bianco = sfinito), finte (Erranti, Demoni), combo, colpi concatenati,
  cambio di repertorio se li pari spesso (ParriedCount), sfinimento (ExhaustT), gettoni d'attacco nei gruppi.

## Piano
1. **Postura dei nemici** (FATTO, da provare): `GolaPostura.cpp`. Sale con parry perfetto (38), parry normale (16), guardia perfetta (30), guardia (8),
   colpo che interrompe un attacco in carica (+10), ogni colpo (danno x 0,08). Cala se lo lasci respirare (più piano se ferito). Piena = POSTURA ROTTA
   (barcolla 2,6-3,2 s) -> il prossimo colpo è un'ESECUZIONE (uccide i normali, -20% vita ai padroni, -30% ai minori), rallentatore. Barre nel HUD
   sotto la vita dei mostri e sotto la barra del padrone. Prova n. 100 nel collaudo.
2. **Parry per tutte le classi in mischia** (lo Scudiero ha la guardia; dare il parry MGR anche a chi usa armi a due mani; l'Arciere schiva).
3. **Preavviso più leggibile**: lampo sull'arma all'inizio della carica, suono diverso per parabile / imparabile, anello che si stringe fino all'impatto
   (così si legge il tempo del parry).
4. **Peso dei colpi**: hit-stop sui colpi del giocatore proporzionale al danno, piccolo arretramento del nemico nella direzione del colpo, scossa leggera.
5. **Stamina e impegno**: costo degli attacchi pesanti, annullare un attacco con la schivata solo dopo l'impatto.
6. **Mostri**: schemi d'attacco per famiglia + una mossa propria per i più comuni.
7. **Padroni**: meccaniche firma, a partire dai primi (Annis, Gashadokuro, Leshy, Chimera che vola).

## Direzione (Brendon, 18 nov 23:00): "molto simile a Metal Gear Rising, dinamico, servono skill, non l'ennesimo souls-like copia e incolla"
Cosa prendiamo e da dove:
- **Metal Gear Rising**: ritmo alto, parry offensivo (spingi verso il nemico + attacco, nessun tasto di parata da tenere), esecuzioni che ricompensano.
- **Monster Hunter**: mostri grossi con parti da rompere (punti deboli, coda, corna) che cambiano le loro mosse; preavvisi leggibili; posizionamento.
- **Souls**: solo l'impegno nell'attacco (non si annulla un colpo a metà) e i preavvisi onesti. **Niente** pozioni da bere in mezzo allo scontro come difesa principale,
  niente stamina che ti fa stare fermo in guardia, niente "rotolo infinito".
Cosa lo rende **nostro** (La Gola):
1. **FAME** (risorsa unica): si riempie solo combattendo all'attacco (parry, colpi a segno, esecuzioni, schivate perfette), si svuota se scappi o resti in guardia.
   La spendi per le mosse speciali e il rampino da combattimento. **L'esecuzione "divora"**: ridà vita e Fame. Chi gioca bene si cura attaccando, chi si chiude muore.
2. **Leggero / Pesante su due tasti** (clic sinistro / clic destro; pad X / Y) con combo che dipendono dalla sequenza (L-L-P, L-P-P, P-P…), attacco in corsa,
   **affondo dopo la rotolata**, attacco in aria dopo il rampino, colpo caricato.
3. **Rampino da combattimento** (Brendon: "come Just Cause ma non da dio"):
   - mostro piccolo: lo **strappi** verso di te, arriva sbilanciato (finestra per la combo);
   - mostro grosso / élite / padrone: **ti tiri tu** su di lui con un calcio volante (postura, poco danno);
   - mostro che carica un colpo a distanza (lanciatori, sputi): lo strappo lo **interrompe**;
   - limiti: 2 cariche di corda che si ricaricano in 5 s, costa Fame se le cariche sono finite, sui padroni non interrompe gli attacchi e dà postura ridotta;
     mai tirare un padrone nel vuoto. I piccoli invece sì (se c'è il baratro dietro di te... ma è difficile mirarci).
4. **Padroni senza scorciatoie**: postura 520 (minori 340), i colpi caricano il 60%, l'esecuzione toglie il 6-10% della vita (minori 10-15%) e poi per 40 s (25)
   non si sbilanciano più. Le trappole non si sommano alle esecuzioni.

## Comandi (19 nov)
| Gesto | Tastiera / mouse | Pad |
|---|---|---|
| Leggero | clic sinistro | RT |
| Pesante | **R** (senza oggetto in mano), oppure clic destro se non lo usi per scudo, arco o magia | **Y** |
| Strappo / lancio col rampino | Y o rotella | — |
| Mossa speciale | X (barra piena, oppure 60 di Fame) | |

## Combo (sequenza entro 1,1 s tra un colpo e l'altro)
- **L-L-L-L**: quarta botta pesante (come prima).
- **L-L-P — Squarcio**: lancia in aria i mostri piccoli (inseguili col rampino o aspettali giù), x2.
- **L-P-P — Rintocco**: colpo a terra tutto attorno, x1,8, barcollo.
- **P-P — Spezzaguardia**: poco danno, tanta postura (36): è il modo per aprire i grossi.
- **L-L-L-P — Mietitura**: giro completo con le lame, x1,5.
- **Pesante dopo la capriola — Affondo pesante** (x2,4, scatto lungo); **in corsa — Spallata** (butta via i piccoli);
  **in aria (dopo un salto o il rampino) — Picchiata**: piombi giù e colpisci tutto attorno all'atterraggio.
- Il pesante costa 12 di stamina e non si ripete tenendo premuto; il leggero resta veloce e para (parry MGR) se dato a tempo.

## FAME (`GolaFame.cpp`)
- +1,5 a ogni colpo a segno (+6 col parry perfetto, +8 schivata perfetta, +1,5 in più per i pesanti), +25 all'esecuzione.
- Cala di 4/s dopo 6 s senza colpire e di 3/s mentre tieni la guardia. Si azzera cambiando piano.
- Danno x(1 + Fame/400) (fino a +25%); sopra 75 ogni colpo ridà il 3% del danno come vita.
- **Divorare**: l'esecuzione ridà il 12% della vita (6% sui padroni).
- Spesa: 60 per la mossa speciale se la barra non è piena; 25 per un rampino quando le cariche sono finite.
- Barra nel HUD sotto il Vuoto (rossa e "FAME — divora" sopra 75).

## Mosse firma dei mostri (`GolaFoe.cpp`, prova 103)
Una per famiglia, al massimo ogni 8 s, solo mostri normali ed élite. Anello rosso = non si para (schiva); arancio = si para.
La prima volta che vedi una famiglia farla compare una riga che spiega come evitarla.
- Bestia — **Balzo** (da 3 a 7,5 m, solo se la linea non porta nel vuoto). NonMorto — **Presa** (imparabile, ti tiene 0,9 s, +4 Vuoto).
- Spirito — **Sparizione** (riappare alle tue spalle, poi colpo parabile). Demone — **Cerchio di fiamme** (attorno a sé, brucia).
- Drago — **Colpo di coda** (anche dietro, ti butta via). Errante — **Doppio colpo** (il secondo arriva dopo 0,35 s, si parano entrambi).

## Gesti dei padroni (`GolaBossFirme.cpp`)
- **Annis**: sotto l'80% il Velo, invisibile 3 s (fuochi fatui sui passi); colpita riappare.
- **Gashadokuro**: Mano della fossa (cerchio sotto i piedi, 1,3 s, imparabile); dopo 10 s senza essere colpito si ricompone (vita che torna).
- **Leshy Antico**: due Spiritelli al 66% e al 33%.
- **Chimera**: tre teste a turno ogni 12 s (fuoco o veleno davanti a sé dopo 1 s di preavviso, la capra carica).
- **Bukavac Urlante**: l'Urlo ogni 15 s stordisce entro 9 m (rotola all'ultimo). **Nuckelavee**: sotto metà vita scia di Grigiore (veleno e Vuoto).
- **Cuore di Ghiaccio**: fermo vicino a lui ti congeli; spuntoni ogni 16 s. **Surtr Capovolto**: pioggia di braci, 5 cerchi e colonne di fuoco.
- **Kraken Giovane**: 4 tentacoli che escono dal suolo inseguendoti. **Hafgufa**: risucchio di 2,5 s poi ondata. **Pastore Pietrificato**: sveglia due statue al 66% e al 33%.
- **Madre di Pietra**: lo sguardo — dopo 1,5 s chi la guarda resta pietrificato: girati.

## Stato
- 18 nov 22:50 — postura, esecuzione, barre nel HUD e prova n. 100 scritte; da compilare e collaudare.
- 19 nov notte — cariche che si schiantano sui muri, padroni che non vanno mai nel vuoto, rampino da combattimento (prova 101),
  leggero/pesante con combo e FAME (prova 102).
- 19 nov 04:00 — collaudo 135/137 (i KO cambiano da un giro all'altro: cavalcatura, Passo Grigio, regole dei padroni sono prove a tempo
  che saltano con pochi fotogrammi). Preavvisi: anello che si stringe fino all'impatto, rintocco acuto per i colpi imparabili, lampo d'inizio carica.
  Animazioni Mixamo riadattate (Blender) per i colpi pesanti, accelerate per stare nel colpo. Strappo che sveglia i mostri "addormentati".
  Da fare: guardare in gioco le animazioni nuove (direzione dei fendenti, piedi), gesti dei padroni dal piano 21 in poi.
