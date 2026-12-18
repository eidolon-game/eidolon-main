# La Gola — La trama completa (da Soglia al piano 101)

*Scritto da Claude Code l'8 novembre 2026, aggiornato la sera stessa con le decisioni di Brendon. Fonti lette: `Eredità\` (storia della famiglia, finale, notte del 6 nov, stati e Velluto, design), `Docs\LA_GOLA_descrizione_completa.txt`, `Docs\MOSTRI_FOLKLORE_E_CAPI.md` e i testi già nel codice (`GolaFamily`, `GolaCult`, `GolaFinale`, `GolaCity`, `GolaBassifondi`, `GolaDialogue`, il diario in `GolaGameMode`, le frasi dei padroni in `GolaAI`). Tecniche in `STUDIO_NARRATIVO.md`; indizi piano per piano in `INDIZI_PER_PIANO.md`.*

---

## Revisione di coerenza (8 nov)

Riletti tutti e tre i file di `Docs\Lore\`, `Eredità\` e i testi nel codice (diario `GLore`, `GolaFinale`, `GolaFamily`, `GolaCult`, `GolaAI`, `GolaWorld`, `GolaNPC`). Corretto:

1. **Elia è un Portatore anch'egli** (nel diario muore e si risveglia, e al 40 incontra "un altro Portatore"): al 70 "si ferma", come tutti i Portatori prima di te (cap. 1.10).
2. Il patto dice "il primo figlio **che nascerà** nella casa": Isaia era già figlio di quella casa (cap. 1.10, pagina strappata).
3. Il sale nero in casa di Isaia compare **settimane dopo** la notte di Elia, non la mattina dopo: il patto è al 65 (T2, blocco 2).
4. Prima Gola: *"Il fagotto era il mio fratellino"*; prima la frase faceva credere che lo scudiero bruciato fosse il fratellino, che invece andò ad Ahaltocob (Atto IV, cap. 6, blocco 10).
5. Il Portatore non ha il ricordo falso della nascita, ma un **vuoto** che non ha mai notato: spiega perché non si è accorto prima di Abel (cap. 1.12).
6. Spiegato perché la setta "lascia cantare la sorella": finché Abel è un neonato nessuno lo tocca, e non deve svegliarsi prima che la chiave abbia finito (cap. 1.15).
7. Spiegato perché ogni padrone ucciso schiarisce il blocco: porta in sé un po' del buio di Erebo (cap. 1.15).
8. Ogni Portatore ha il frammento del cuore; tu sei l'unico che **non si ferma** (prima: "l'unico che può uccidere", in contrasto col diario) (cap. 1.11).
9. Epilogo 8.1: la zuppa col genitore rimasto c'è solo se dubitava Isaia; se dubitava Eva, al villaggio muore anche Isaia e la fai da solo.
10. Ninna nanna (8.3): Mira muore al 101 solo col karma positivo; col negativo è già morta al 55. All'alba la scodella la lascia "il genitore rimasto", non per forza Eva.
11. Tredicesimo Signore (8.4): "Se Mira era al 101" era impossibile ("Bevi" esiste solo col karma negativo, e allora Mira muore al 55); ora a colori resta la sua tomba.
12. 8.4 senza offerta: Abel non può "arrivare dal fuoco" se il cuore non lo bruci; arriva risalendo le vene.
13. "Mira muore in ogni finale tranne il finale zero": col karma negativo muore comunque al 55 (decisione 27); dopo le risposte di Brendon muore anche nel finale zero col positivo, quindi ora **muore in ogni finale** (cap. 0, cap. 8).
14. Il genitore sparito col karma negativo "è scappato" oppure, nella variante A, "Abel l'ha portato via" (riassunto, false piste).
15. La nonna data al Tempio "quando eri ragazzo", non "piccolo": Mira deve ricordarne gli occhi verdi. "Mira si faceva **di gente come** sua nonna": la nonna è bruciata anni fa (T3, cap. 7).
16. Maud: tolto "il cranio di suo padre Edric al piano 3": nel codice Edric arrivò all'ottavo e la sua missione è al 7 (cap. 7).
17. I Discensori del 70: l'acqua benedetta restituisce la luce che Bakunawa ha succhiato e ferma il Grigiore prima che cominci; prima sembrava guarirlo, ma nel gioco il Grigiore non scende mai (Atto III, blocco 7).
18. Domande brevi in ordine di soluzione: la cenere (dopo il 60) prima del Lanternaio (70) (cap. 2).
19. Cap. 9: chiarito che Lenzo è una scelta libera, non bloccata dal karma (prima la regola "bloccate solo dal 50" contraddiceva la prima riga della tabella).
20. "È stato il piccolo" nelle fogne vale solo per la variante B; nella variante A ci sono lo scialle e il segno della campana (T7, tabella degli indizi).
21. Abel al 101: *"Mi pare che tu l'abbia trovato"* (prima la frase era sgrammaticata e ambigua).
22. Annotato che Brannock e Ghorza conobbero Elia ventotto anni fa (le pagine 3 e 4 del diario li nominano) (cap. 7).
23. Cap. 12: il villaggio del finale va adattato al genitore che dubita (oggi il codice fa sempre morire Isaia ▲ e mette entrambi i genitori nella folla ▼).
24. Cap. 11: numerazione sistemata.
25. INDIZI: il secondo verso alla visita del 10 con **qualsiasi karma** (prima solo ▲, ma serve anche a chi finisce col karma negativo e vuole la ninna nanna).
26. INDIZI: l'accampamento al 65 è vecchio di **ventotto** anni, come la discesa di Elia.
27. INDIZI: Isaia "il Discensore del nodo" dopo il 70 solo se è ancora vivo e a casa.
28. INDIZI: la seconda lettera di Mira non "spiega perché Abel ha potuto colpire" (colpisce quando indaghi, che lei canti o no): dice da quando nessuno lo teneva più piccolo.
29. STUDIO: il frammento nel sangue non è "rubato dal padre": è il cuore di Varn, e la casa l'ha venduta il Lanternaio.
30. STUDIO: le frecce di Mira compaiono dopo il 50, non "dopo il 33".
31. STUDIO: nella ninna nanna non è sempre Nyx a smettere di combattere: dipende dal sesso del personaggio (decisione 7).
32. STUDIO: tolti gli "aiuti nel finale" per chi risparmia Lenzo, il principe e le Regine (Lenzo muore comunque, gli aiuti non esistono); ora rimanda a Morrigan, ai Discensori e a Nerys (cap. 9).

### Domande della revisione: chiuse (risposte di Brendon, 8 nov)
1. ~~Tam e il Cronomante~~: **è sempre Tam.** Se l'avevi salvato scende di nascosto più tardi (Sela te lo dice tra il 50 e il 70); al 75 ti riconosce, ti ringrazia per averlo liberato dalla vita senza fine del Tempo Rotto e lascia un oggetto in più, la **Clessidra di Tam** (cap. 6, cap. 7, blocchi 6 e 8).
2. ~~Ninna nanna, Abel al 101~~: **una seconda fase nuova**, e lo uccidi (cap. 8.3).
3. ~~Finale zero col karma positivo~~: **Mira torna dopo anni**, piena di rancore, cresciuta da un sopravvissuto della setta; scontro, poi risparmiarla (ti accoltella; lei finisce sul rogo) o ucciderla (il funerale, il genitore che non ti perdona) (cap. 8.5).
4. ~~Finale zero col karma negativo~~: **nessuno te lo chiede.** La casa vuota, il dialogo con te stesso, "Smetto", la solitudine, il suicidio solo suggerito in dissolvenza; nota per il codice con la schermata di supporto prima dei titoli (cap. 8.5).
5. ~~Folla col karma negativo~~: **il genitore rialzato da Abel resta** (cap. 8.2).
6. ~~Ysolde~~: **sposata con Brannock**, l'unico nano che ha rotto la regola; a Vorrmund è uno scandalo (cap. 7, blocco 4).
7. Corretta la data della "Quarta tornata": 8 nov, notte (anche in INDIZI_PER_PIANO.md).

Ricontrollo dopo le risposte: Mira ora muore in ogni finale (aggiornati il cap. 0 e l'inizio del cap. 8); nel finale zero ▼ la frase "sono morti tutti" diventa "o è come se lo fossero", perché nella variante B il genitore che dubitava è vivo nelle fogne; nel finale zero ▲ il genitore che piange o ti urla contro è "il genitore rimasto" (l'altro l'ha ucciso Abel); "Mira torna" ha ancora la mano sull'orlo dopo i titoli, perché Abel è ancora laggiù; il finale ▼ invece finisce nel silenzio.

---

## Decisioni di Brendon (8 nov sera)

| # | Decisione | Dove l'ho applicata |
|---|---|---|
| 1 | **Erebo e Nyx sono cattivi e vittime**: il buio è il sonno del gigante, e Abel li manovra | cap. 1, 3, 6 |
| 2 | Il gigante si chiama **Varn** (da cui Varnhal) | ovunque |
| 3 | Karma negativo: **Abel pugnala il genitore sopravvissuto** al 101 | cap. 8.2 |
| 4 | **Il diario non è di Isaia.** È di una leggenda dei Discensori, **Elia Mezzacorda, il Lanternaio**. Le sue ossa si ritrovano nella tana di **Bakunawa (piano 70)**, il primo piano obbligato dopo il Velluto. **Bakunawa non vaga** | cap. 1, 4 (T2), 6, 7 |
| 5 | Fiamma Vigile e cenere del Tempio sì, **più macabre e dolorose** | cap. 1, 4 (T3), 7 |
| 6 | Finale "Cenere": il genitore **non confessa**, perché non era sicuro e non voleva passare per pazzo. Ogni tanto ti chiede se anche tu non ricordi la nascita di Abel. **Se rispondi di no, Abel sparisce, trucida la famiglia, rapisce Mira e la pugnala al 101** | cap. 3, 8.2 |
| 7 | Finale "La ninna nanna" sì: **se sei donna uccidi Nyx e resti con Erebo; se sei uomo uccidi Erebo e resti con Nyx.** Poi conta l'allineamento: Vuoto + Vuoto porta la città nel caos, Sacro + Sacro la fa prosperare; gestiti anche i casi misti | cap. 8.3 |
| 8 | Finale "Restituzione": **tolto** | — |
| 9 | Finale "Il Tredicesimo Signore" sì: **appena Abel si distrae lo squarti, mangi il suo cuore e diventi il Dio del Vuoto** | cap. 8.4 |
| 10 | "Finale zero": sì | cap. 8.5 |
| 11 | Il bordello di Soglia si chiama sempre **Casa del Peccato** | ovunque |
| 12 | Pagine del diario e versi della ninna nanna **a caso nel blocco di 10 piani** | INDIZI_PER_PIANO.md |
| 13 | Ultime parole dei padroni come **piccola scena**: rallentamento, camera sul padrone, la frase | cap. 6 |
| 14 | **Ogni padrone ucciso schiarisce un po' il suo blocco** | cap. 4 (T5) |
| 15 | **Il Cuore del Patto è il cuore di Varn.** Dentro il gigante scegli: bruciarlo (finale già scritto) o berlo (Tredicesimo Signore) | cap. 8 |

### Seconda tornata (8 nov, più tardi)

| # | Decisione | Dove l'ho applicata |
|---|---|---|
| 16 | Il nome **Elia Mezzacorda** va bene. Lo trovi in una **scena dopo aver battuto il padrone del 70**. La **scena d'ingresso** del padrone lo mostra mentre tortura alcuni Discensori, ancora vivi; cosa farne lo decide il giocatore | cap. 3 (Atto III), 6 |
| 17 | Il genitore fa le domande sulla nascita di Abel **con qualsiasi karma**. La strage resta solo col karma negativo; col karma positivo la conseguenza è un'altra | cap. 3, 7, 8.1 |
| 18 | Nella ninna nanna ogni divinità ha **il suo orientamento fisso**: **Erebo è Vuoto, Nyx è Sacra**. Conta se combacia col tuo karma | cap. 8.3 |
| 19 | **"Bevi il cuore" compare solo col karma negativo** | cap. 8.4 |
| 20 | Le **frecce e i fogli di Mira** compaiono **a caso nel blocco** | INDIZI_PER_PIANO.md |

### Terza tornata (8 nov, notte)

| # | Decisione | Dove l'ho applicata |
|---|---|---|
| 21 | **Erebo non beve la luce: la cancella.** Il suo buio la consuma come una fiamma che brucia finché non resta niente, nemmeno il fumo. Abel lo spinge a cancellarne sempre di più. **Nyx veglia il gigante e canta la ninna nanna che lo tiene addormentato.** Erebo è Vuoto, Nyx è Sacra | cap. 1, 3, 6, 8.3 |
| 22 | Al piano 70 **le scelte sui quattro Discensori dipendono dal karma**. In ogni caso puoi salvarli con l'acqua benedetta: col karma positivo gratis (ricompensa più piccola), col karma negativo in cambio di denaro e di tutto quello che hanno. **Principio generale**: a volte conviene il karma negativo, a volte il positivo, in modo bilanciato | cap. 3, nuovo cap. 9 |
| 23 | **Il genitore che dubita** è il primo ad avere sospetti su Abel, ed è un po' inquieto: cerca in te una conferma. **Se scegli di agire** (indagare su Abel), Abel fa la sua mossa con qualsiasi karma: col positivo colpisce **un solo genitore**, col negativo è **la strage**. **Se non agisci**, il genitore ogni tanto ti prende in disparte, ti racconta qualcosa di più e comincia a sospettare che le sfortune e le cose strane siano colpa di Abel. Prima o poi indagherai, scoprirai che Abel ha qualcosa di strano, e lui sparirà e farà la sua mossa secondo il karma. *(Sostituisce la regola del "No" delle tornate precedenti.)* | cap. 3, 7, 8.1, 8.2 |
| 24 | **I contatori di pagine e versi sono nascosti.** Che i versi siano sette lo dice il mondo stesso (un'iscrizione, un libro, una canzone), non una schermata | cap. 8.3, INDIZI_PER_PIANO.md |

---

## Riassunto per Brendon (una pagina)

**La storia in breve.** Sei un Discensore di Soglia, figlio di Isaia ed Eva, fratello di Mira e del piccolo Abel. Scendi nella Gola per il Concilio e per la Gilda, mentre a casa Mira aspetta di finire la zuppa con te. Resta tutto quello che avevi deciso: la zuppa e la promessa, la famiglia che marcisce o scompare secondo il karma, la setta della terza campana, Rahu al 75, Erebo e Nyx al 100, Abel Signore dello Xilabà al 101, Varn, il villaggio con gli occhi neri, Mira che muore in braccio (▲; col karma negativo muore prima, alla Casa del Peccato).

**I colpi di scena:**
1. **La setta non vuole rapire Abel: lo adora.** Nel covo l'altare è una culla.
2. **Il Lanternaio ha venduto casa tua.** Elia Mezzacorda, la leggenda della Gilda e autore del diario, fece un patto con lo Xilabà per creare un Portatore "che non si ferma". In cambio diede un angolo della casa dove dormì l'ultima notte: la tua. Le sue ossa sono nella tana di Bakunawa, al 70, con la pagina strappata.
3. **La Fiamma Vigile è una fornace di persone.** Il Tempio prende in "custodia" i grigi di Soglia, che dentro la pietra sentono ancora, e li brucia vivi, lentamente. La cenere bianca è macinata dalle loro ossa. Ti sei scaldato a quel fuoco per tutto il gioco, e tra i nomi del registro c'è tua nonna.
4. **La Prima Gola (95) è Re Ardovan I**: il Patto fu un baratto, un fratellino in cambio della vita degli altri popoli. La storia si ripete ogni mille anni.
5. **Il buio era la ninna nanna e la chiave sei tu.** Erebo e Nyx sono il sonno di Varn: Erebo cancella la luce prima che gli arrivi agli occhi, Nyx lo veglia e gli canta la ninna nanna. Abel, voce dall'ombra, ha spinto Erebo a far inghiottire alla Gola sempre più cieli da cancellare. Quando Erebo muore, tutta la luce che stava ancora bruciando si libera; quando muore Nyx, la ninna nanna si interrompe. Varn si sveglia. Ogni padrone che uccidi schiarisce la Gola e ti fa sentire un eroe: stai aprendo serrature per lui.
6. **Abel non è mai nato.** È comparso nella culla nove lune fa, e tutti ricordano un parto che non c'è stato. Solo un genitore ha dei dubbi, e tu, il Portatore, quel ricordo non ce l'hai.
7. *(karma negativo)* **Il genitore pugnalato l'ha ucciso Abel.** Chi è sparito è scappato da lui, o se l'è portato via lui.

**Cinque finali:**
- "La prossima volta": quello già scritto;
- "Cenere": karma negativo, in due versioni;
- "La ninna nanna": segreto, quattro esiti secondo il Sacro e il Vuoto;
- "Il Tredicesimo Signore": diventi il Dio del Vuoto;
- "Finale zero".

### Quarta tornata (8 nov, notte)

| # | Decisione | Dove l'ho applicata |
|---|---|---|
| 25 | La prova che Abel "non è nato" è doppia: **l'ombelico che manca e una seconda prova**, scoperta in un altro momento dell'indagine. Ho scelto **il riflesso**: nell'acqua del bagnetto Abel non si riflette come un neonato, ma come un uomo adulto rannicchiato nella culla che ti guarda e sorride | cap. 3, 7 |
| 26 | **Su Abel si può indagare solo dopo il quinto padrone**, cioè dopo Hafgufa al 50 (i padroni minori del 5, 15, 25… non contano). Prima la scelta "Indaghiamo" non compare. Se non agisci, l'indagine parte da sola **al più tardi al traguardo del 60** | cap. 3, 8.1, 8.2 |
| 27 | **Col karma negativo Mira non si salva mai**: muore di overdose alla Casa del Peccato, dove lavora. Ho riscritto le due varianti della strage, e in nessuna delle due Mira si salva. *(Sostituisce il "rapisce Mira e la pugnala al 101" della decisione 6: col karma negativo al 101 Abel pugnala il genitore che dubitava.)* | cap. 3, 8.2, 9 |

### Domande aperte per Brendon
1. ~~Il quinto padrone~~: **confermato da Brendon**, è il padrone del 50 (Hafgufa).
2. **Col karma positivo Abel colpisce il genitore che dubita** (resta così per ora, cap. 8.1).
3. **Il cap. 9** ("Il karma conviene a turno") resta così per ora.

---

## 0. Cosa rispetto e cosa aggiungo

| Già deciso (resta uguale) | Come lo leggo nella trama |
|---|---|
| Varnhal, sei popoli, il Grigiore, il furto di mille anni fa, il Portatore che "non si ferma" | Il furto ebbe un complice: lo Xilabà. Il Portatore non si ferma per il patto del Lanternaio. |
| Il Cuore del Patto cercato dal Concilio | È il cuore di Varn. Ci arrivi nella fase 3 del finale: lo bruci, oppure, solo col karma negativo, lo bevi. |
| Erebo e Nyx, amanti, il buio della Gola, i cieli rubati, la luce che torna, "in fondo ride un bambino" | Sono il sonno di Varn: Erebo cancella la luce, Nyx canta. Abel ha spinto Erebo a cancellarne sempre di più. Alla loro morte la luce rimasta e il silenzio della ninna nanna svegliano Varn. |
| Abel, Ahaltocob, il Signore delle Pugnalate, la casa che marcisce, gli angoli non spazzati | Uguale. In più: non è mai nato, ed è la sua seconda venuta. |
| Rahu al 75, il sacrificio di massa, la setta, il Campanaro, la Badessa Velata | Rahu è il piano B della setta. La Badessa è la Vedova Irma. |
| La zuppa, "la prossima volta", Mira che muore in ogni finale: in braccio col karma positivo (nel finale zero, anni dopo, per mano tua o sul rogo), di overdose al 55 col negativo (decisione 27) | "La prossima volta" è l'ultimo verso della ninna nanna di Varn. |
| Karma negativo: crepe, litigi, il fatto, Mira e la cenere, la furia, la rivolta, Calen | Uguale. Il genitore l'ha pugnalato Abel; la cenere viene dal Tempio. |
| Il finale in tre fasi | Uguale; al cuore scegli bruciare o bere. |
| Il diario di un Discensore (19 pagine nel codice) | È di Elia Mezzacorda, il Lanternaio. |

---

## 1. La storia vera (in ordine di tempo: il giocatore la scopre al contrario)

1. **Prima di tutto c'è Varn.** Un gigante grande come un continente, addormentato. Varnhal è il suo corpo. **La Gola è la sua gola**: respira e batte. Nelle sue viscere vivono i **dodici Signori dello Xilabà**, a coppie, ognuno un modo di morire. Se Varn si sveglia, si alza: il mondo che gli sta addosso cade, e i Signori escono a mietere.
2. **Mille anni fa Varn comincia a svegliarsi.** Ai mortali sembra "la guerra degli dei". Surtr, il dio del fuoco dei nani, vuole bruciarlo nel sonno. Due amanti, **Erebo** (l'Oscurità) e **Nyx** (la Notte), scendono nella sua gola e **diventano il suo sonno**. Cento dei scendono, due restano.
   - **Erebo è il buio che non lo sveglia**: ogni luce che scende verso gli occhi di Varn, lui la cancella. Non la beve e non la tiene: la consuma come una fiamma consuma la carta, finché non resta niente, nemmeno il fumo. È Vuoto.
   - **Nyx è la notte che lo veglia**: siede accanto alla sua testa e gli canta la ninna nanna che lo tiene addormentato. Finché canta, Varn dorme. È Sacra: la sua canzone è una preghiera, e la luna e le stelle della Gola erano le sue lanterne per vegliarlo.
3. **Il Patto.** Il sonno va nutrito: una parte degli anni di ogni popolo scende nella Gola e diventa buio. Gli umani restano fuori: non hanno un posto e vivono pochissimo.
4. **Il baratto di Ardovan.** Ardovan, un capo umano, scende col fratellino in fasce. Alla porta dello Xilabà (piano 65), **Ahaltocob** gli offre tre cose:
   - vita deviata dagli altri popoli verso gli umani (il "furto");
   - un fuoco che tiene lontano il buio, la futura **Fiamma Vigile**, che però mangia persone;
   - una città sull'orlo, **Soglia**, la soglia di casa dei Signori.

   Il prezzo: il fratellino. E quando suonerà la **terza campana**, un Signore nascerà in una casa di Soglia e nessuno dovrà toccarlo. Ahaltocob indossa la faccia del bambino.
5. **Ardovan risale**, accende la Fiamma **sul primo rogo** (il suo scudiero, che aveva visto tutto) e diventa Re Ardovan I. La regina **Morrigan** scende a riprendersi il bambino che cullava e non torna più: oggi è la Regina del Velluto, e il suo volto è stato scalpellato via dalla statua di Piazza Reale. Da vecchio Ardovan scende per pagare con sé stesso; la fame lo fa diventare la **Prima Gola** (piano 95).
6. **I nani di Vorrmund** scavano le prime scale a pagamento e fondono la **Campana d'Ossidiana**, la terza campana, muta. Poi smettono di scendere per vergogna.
7. **Il sonno si fa leggero.** La vita deviata manca alla ninna nanna: Nyx canta più debole, e Varn dorme sempre più leggero. Ogni luce che gli arriva vicino lo fa rigirare. Erebo comincia allora a **cancellare la luce** sempre più lontano. La Gola si allunga e inghiotte città, boschi e mari con i loro cieli. Erebo li consuma lentamente, come il fuoco consuma la legna verde, finché la luce non si dissolve nell'aria e non ne resta niente. **I cieli rubati sono la luce che non ha ancora finito di cancellare.**
8. **La Fiamma.** Per mille anni il Tempio la nutre di "sporchi", come dice la settima Veglia. Quando trent'anni fa arriva il Grigiore e la gente comincia a fermarsi come statue, il Tempio trova il combustibile perfetto: **i grigi**. Le famiglie li affidano in "custodia" al Tempio, che promette di vegliarli. I grigi non si muovono e non parlano, ma **dentro la pietra sentono ancora**. Il Tempio li cala nel braciere uno alla volta: bruciano per giorni, lentamente. Le ossa vengono macinate in una polvere bianca e fine, la **cenere bianca**, che il Tempio fa vendere nei bassifondi da Capitano Dorn. Fumata o sniffata restituisce i colori per un'ora: è la luce che quelle persone avevano dentro. Il grasso diventa le candele della Notte dei Ceri.
9. **Trent'anni fa, il Grigiore.** Il Patto comincia a riprendersi la vita deviata: gli umani si spengono. È un debito che viene riscosso.
10. **Ventotto anni fa: Elia Mezzacorda, il Lanternaio.** È il più grande Discensore della storia della Gilda, con una lanterna che "non si spegneva mai"; sua madre è tra i primi grigi. **Anche lui è un Portatore**, uno di quelli che il Concilio manda giù (nel diario muore e si risveglia, e al 40 incontra "un altro Portatore"): come tutti i Portatori prima di te, prima o poi si fermerà. Scende per sua madre e scrive il diario. Al 40 vede morire l'altro Portatore. Al 65, alla porta dello Xilabà, Ahaltocob gli offre "il quarto modo": **"Darò al mondo un Portatore che non si ferma. Il primo figlio che nascerà nella casa in cui hai dormito l'ultima notte."** Elia aveva dormito a casa dei genitori di Isaia, ospite di famiglia la notte prima di scendere. In cambio Ahaltocob vuole **un angolo di quella casa, quando suonerà la terza campana**. Elia accetta, convinto di dare all'umanità qualcuno capace di arrivare in fondo e riscrivere il Patto. Poi capisce cosa ha venduto, strappa la pagina e scende ancora per rimediare. Al 70, nella tana di Bakunawa, si ferma per sempre: il drago gli ingoia la lanterna come ha ingoiato la luna. Le sue pagine si disperdono: la Madre di Pietra partorisce pareti nuove e il diario finisce sparso per la Gola.
11. **Tu nasci Portatore**, il primo figlio nato in quella casa dopo il patto: il primo di Isaia. Il Grigiore ti consuma come tutti, ma non ti fermi. Come ogni Portatore hai nel sangue un pezzo del cuore di Varn; a differenza degli altri non ti fermi, e per questo **sei l'unico che può arrivare fino ai custodi del sonno e ucciderli**. I Signori non possono alzare la mano su Erebo e Nyx; tu sì.
12. **Nove lune fa suona la terza campana.** La sentono i cani, i pazzi e chi ha sale nero in casa. **Camazotz** risale e spegne le torce di Soglia. Al mattino nella culla c'è **Abel**, e tutti ricordano di averlo visto nascere. **Tu no**: il sangue del Portatore non prende i ricordi finti. Al loro posto hai un vuoto liscio, come un sogno che al mattino non torna, e non ci hai mai fatto caso finché qualcuno non ti chiede di ricordare. E uno dei genitori ha un dubbio che non osa dire.
13. **Nasce la setta della terza campana.** La guida la **Badessa Velata**, cioè la Vedova Irma, a cui hanno promesso che "quando Lui si sveglierà i morti della Gola torneranno su".
14. **Abel parla a Erebo e Nyx dall'ombra.** È una voce negli angoli bui, e finge di essere il gigante stesso che parla nel sonno.
    - A **Erebo** dice: *"C'è troppa luce lassù. Cancellane di più."* Erebo obbedisce. La Gola inghiotte un cielo dopo l'altro, ed Erebo li brucia piano, perché sono troppi per dissolverli in fretta. Così la Gola si riempie di luce **che sta bruciando ma non è ancora spenta**, e solo il suo buio la tiene ferma. **Abel lo sta caricando come una bomba**: quando Erebo muore, tutta quella luce si libera insieme.
    - A **Nyx** dice: *"Canta più piano. Lo stai stancando."* Nyx abbassa la voce. Il sonno si fa più fragile.

    Sono cattivi, perché Erebo ha cancellato città intere con la loro gente e i loro cieli, e Nyx lo ha lasciato fare. Sono vittime, perché credevano di proteggere il mondo.
15. **Comincia il gioco.** Il Concilio ti manda a "riscrivere il Patto". La setta lascia briciole. Erebo e Nyx mandano i **padroni** a dare la caccia alla chiave, cioè a te. Ogni padrone porta in sé un po' del buio di Erebo: quando muore, la luce che tratteneva si libera e il sonno di Varn si fa più leggero. Mira canta ogni notte ad Abel la ninna nanna di Soglia, la stessa che Nyx canta a Varn, e finché canta lui resta piccolo. La setta la lascia fare ("lasciate cantare la sorella"): finché è un neonato nessuno lo tocca e nessuno lo vede per quello che è, e Lui non deve svegliarsi prima che la chiave abbia aperto tutte le serrature.

---

## 2. La domanda lunga e le false piste

**La domanda lunga:** *cosa c'è in fondo alla Gola?* Ognuno ha la sua risposta: il Cuore del Patto (Concilio), una scelta (Sela), la vergogna (i nani), "Lui" (la setta), "è buio davvero?" (Mira). La risposta vera è una culla, e sotto la culla Varn. Arriva per ultima.

**Domande brevi**, che si chiudono in ordine inverso:

| Domanda | Posta | Risolta |
|---|---|---|
| Cosa vogliono gli incappucciati dal neonato? | Prologo | Covo (dopo il 50) |
| Da dove viene la cenere bianca? | Lenzo | Sotto il Tempio (dopo il 60) |
| Chi era il Lanternaio, e dov'è finito? | La lanterna appesa nella Gilda | Piano 70, le ossa |
| Perché la statua di Ardovan è sola? | Piazza Reale | Piano 95 |
| Chi cancella la luce, e chi canta laggiù? | Primi piani | Piano 100 |
| Chi è Abel? | La culla | Piano 101 |

**False piste oneste:**
- **Il re è un Erode**: fa perquisire le case con neonati di nove lune. Ha ragione.
- **La setta vuole sacrificare Abel**: è adorazione.
- **L'Alto Lettore è "qualcuno nell'ombra"**: è colpevole di cose orribili, ma non sa niente di Abel.
- **Il genitore sparito ha ucciso l'altro** (karma negativo): è scappato da Abel, o Abel l'ha portato via.
- **Il Lanternaio è l'eroe del diario**: ha venduto casa tua.

---

## 3. Gli atti

> ▲ karma positivo (la scomparsa), ▼ karma negativo (la discesa). Le visite obbligatorie a casa ogni 5 piani sono gli orologi della storia.

### Prologo — "La zuppa" (Soglia)
- Soglia grigia, il protagonista a colori. Non puoi scendere senza passare da casa.
- La zuppa di sale dolce (già nel codice): "manca qualcosa… forse sei tu che manchi". La promessa.
- Abel ti afferra il dito e non lo molla. La culla è rivolta verso l'angolo buio.
- **Il genitore che dubita.** All'inizio il gioco decide quale dei due (vedi cap. 7). Ti guarda a lungo mentre tieni Abel, poi dice soltanto: "Ti somiglia, vero?"
- La Gilda: Orwen, il rango F, la corda col tuo nome, e **la lanterna spenta del Lanternaio** appesa sopra la bacheca: i Discensori la toccano prima di scendere.
- Il Tempio: l'Alto Lettore, la Fiamma, "riscrivi il Patto". Il fuoco della piazza è acceso dalla Fiamma, e riposarci abbassa il Vuoto.
- Gancio: l'incappucciato sotto la tua finestra (la Campana d'Ossidiana, già nel codice).

### Atto I — "Il sale" (piani 1–20)
- **Cripte di Sale (1–10).** Lapidi elfiche, le tre lapidi di sale nero di Sela, il Soldato di Aurenne. Le prime pagine del diario, ancora senza nome.
- **Annis Faccia Blu (5)**; **Gashadokuro (10)** con la corona di Ardovan II "il Digiuno".
- **Soglia.** Lenzo e la cenere; Tobia, vecchio compagno di cordata del Lanternaio, ti insegna il primo verso e racconta la sua leggenda: "Non è mai tornato. Qualcuno dice che è ancora laggiù, con la lanterna accesa."
- **Il genitore che dubita** (con qualsiasi karma). È il primo ad avere un sospetto su Abel, ed è appena inquieto, niente di più. Cerca una conferma in te, a una visita su tre, sempre di sbieco: "Te lo ricordi quando è nato Abel? Che tempo faceva?" Il gioco ti suggerisce "Pioveva, mi pare", ma la scritta trema: tu quel ricordo non ce l'hai (T6).
- **Fino al piano 50 non si può indagare** (decisione 26). Puoi solo ascoltare. Alle visite il genitore ti prende in disparte e ti racconta qualcosa di più: il latte che caglia nella stanza di Abel, il cane dei vicini trovato morto sotto la finestra, le cose che vanno storte da nove lune (il lavoro perso, i litigi, il degrado della casa), la culla tiepida quando è vuota. Comincia a pensare che le sfortune siano colpa di Abel.
- **Dopo il quinto padrone (Hafgufa, 50)**, alla prima visita compare la scelta:
  - **"Indaghiamo."** (agire): l'indagine, in una sola notte e in due momenti (cap. 7):
    1. **la sera, il bagnetto**: nell'acqua del catino il riflesso di Abel non è un neonato, ma un uomo adulto rannicchiato nella culla, con le ginocchia al petto, che ti guarda e sorride. Nell'acqua c'è anche la culla, ma vuota. Alzi gli occhi: è solo un neonato bagnato;
    2. **la notte, la fascia**: togliendogliela vedete che **non ha l'ombelico**.

    Poi **Abel fa la sua mossa** (sotto);
  - **"Lascia stare, sei solo stanco."** (non agire): le confidenze continuano. L'indagine parte comunque **al traguardo del 60**: il genitore ti aspetta sulla porta con il catino già pieno.
- **La mossa di Abel**, appena si indaga: sparisce dalla culla la notte stessa e colpisce.
  - ▲ **Colpisce un solo genitore**, quello che dubitava, perché lo ha visto. Lo trovi pugnalato al mattino, la porta chiusa da dentro (cap. 8.1).
  - ▼ **La strage** (cap. 8.2).
- **Bosco Rovesciato (11–20).** Il primo cielo rubato; la fata morta; **Leshy Antico (15)** che ti allontana dalle scale; **Chimera (20)**.
- **Avamposto 20,5.** Gli avventurieri giurano sul nome del Lanternaio. Uno ha una sua pagina e te la vende.

### Atto II — "Le campane" (piani 21–50)
- **Lago degli Annegati (21–30).** Le campane suonano la ninna nanna. **Nuckelavee (30)**: sulla sua pelle è scritto il Patto, che oggi rilega il libro sacro del Tempio.
- **▲ La casa resta intera**, ma il re perquisisce le case con neonati di nove lune (falsa pista). Il genitore che dubita continua le sue confidenze.
- **▼ Crepe, litigi, mani alzate.** Mira comincia a uscire di notte e a comprare la cenere; verso il 40 lavora alla Casa del Peccato (cap. 8.2).
- **Caldera Bianca (31–40).** **Surtr (40)**: "Brucialo dal cuore." Al Rifugio dei Fonditori (40,5) un nano parla della campana senza batacchio.
- **Mare Sepolto (41–50).** **Piano 50**: la base della setta (già nel codice); **Hafgufa (50)**.
- **Primo colpo di scena (T1), il covo** nel cimitero: dietro il velo dell'altare c'è una culla vuota, con centinaia di disegni della stessa culla. *"Lui dorme dove nessuno spazza. Lasciate cantare la sorella."*

### Atto III — "Il sole nero" (piani 51–80)
- **L'indagine su Abel** (tra il 50 e il 60; parte da sola al traguardo del 60 se non l'hai scelta prima): il bagnetto e il riflesso, la fascia e l'ombelico (cap. 3, Atto I).
  - **▲** Abel sparisce la notte stessa e pugnala il genitore che dubitava (cap. 8.1). **Tre piani dopo scompare Mira**, con l'arco: da qui le sue frecce e i suoi fogli, a caso nel blocco.
  - **▼** **La strage** (cap. 8.2). Mira, in ogni caso, muore di overdose alla Casa del Peccato.
- **Pietra che Respira (51–60).** Statue di grigi in abiti da casa, con le mani giunte. **Il Pastore Pietrificato (55)**: *"Il Tempio non le cala tutte. Le migliori se le tiene."* (primo indizio forte di T3). **Madre di Pietra (60)**: la Gola si allarga.
- **Secondo colpo di scena, T3 (a Soglia, dopo il 60): la fornace.** Padre Aldo ti porta nella sacrestia e poi più giù, sotto il Tempio:
  - la **Sala della Custodia**, dove i grigi "in custodia" aspettano in piedi, in fila, con un numero al collo;
  - il **braciere**, dove uno di loro brucia da giorni e ancora piega le dita;
  - le **macine** e i sacchetti di polvere bianca pronti per il vicolo;
  - le **candele della Notte dei Ceri** che si raffreddano negli stampi;
  - il **Registro della Fiamma**, dove trovi il nome di tua nonna, affidata al Tempio quando eri piccolo, e quello della figlia di Capitano Dorn, che lui crede ancora viva e "custodita".

  Per tutto il gioco ti sei scaldato al fuoco della piazza per abbassare il Vuoto. ▼ Mira si faceva di gente come sua nonna. Non c'è un combattimento: c'è solo la porta per uscire.
- **Sole Nero (61–70).** **Camazotz (65)**, la porta dello Xilabà: *"Io l'ho portato su. Nove lune fa."*
- **Il Velluto (69).** Morrigan risparmiata: *"Quello nella tua culla non è tuo fratello."*
- **Terzo colpo di scena, T2 (piano 70): il Lanternaio.** Bakunawa non vaga: lo trovi sempre nella sua tana.
  - **Scena d'ingresso.** Bakunawa è attorcigliato sulla luna. Fra le sue spire tiene quattro Discensori della Gilda, ancora vivi. Non li mangia: stringe piano e **gli succhia la luce dagli occhi**, un filo alla volta, per tenersela come tiene la luna (Bakunawa la luce la accumula, non la cancella: è l'opposto di Erebo). Quando uno sviene, allenta e aspetta che si riprenda. Si vede che è così da giorni. Uno ti vede e muove le labbra senza voce: "La lanterna…". Poi Bakunawa si accorge di te.
  - **Lo scontro.** I quattro restano a terra ai bordi dell'arena, agonizzanti. Se il combattimento si avvicina, possono essere colpiti.
  - **Piccola scena di morte** del padrone (cap. 6). Poi la luna si libera e la tana si illumina.
  - **Scena del Lanternaio.** La luce scopre un angolo che prima era buio. Seduto contro la parete c'è uno scheletro con l'equipaggiamento di rango S e la placca della Gilda: **Elia Mezzacorda**. Tiene in mano la pagina strappata: il patto, e il nome della via di casa tua. Graffiato nella roccia: *"Perdonate la casa. Io non posso."* Accanto c'è il manico della sua lanterna: Bakunawa gliel'aveva inghiottita come la luna. Tu sei il Portatore che Elia ha comprato. A schermo: *"Da qualche parte, in basso, qualcosa si gira nel sonno."*
  - **I quattro Discensori.** Sono vivi, ma hanno gli occhi spenti: Bakunawa ha succhiato loro la luce, e senza aiuto in pochi giorni diventeranno grigi. L'acqua benedetta restituisce agli occhi la luce rubata (non guarisce il Grigiore: impedisce che cominci). Al 70 il karma è già definito, quindi **le scelte dipendono da chi sei diventato** (decisione 22). In entrambi i casi **puoi salvarli con l'acqua benedetta** (una fiasca a testa); il resto cambia.
    - **Karma positivo** (le scelte "dure" non compaiono):
      1. **Li salvi e non chiedi niente.** Ti chiedono di non riportarli su ("ci metterebbero in custodia") e scendono all'Ultima Lanterna, dove li ritrovi. Ricompensa piccola: una benedizione del Discensore (un po' di resistenza al Vuoto per il blocco) e, all'80,5, qualche informazione sul Ventre.
      2. **Il colpo di grazia, se te lo chiedono.** Succede solo se ti mancano le fiasche: uno ti dà la placca per sua madre.
    - **Karma negativo** (la scelta "gratis" non compare):
      1. **Li salvi a pagamento.** Prima di dare l'acqua chiedi tutto: monete, armi di rango B, gemme, la mappa del Ventre. Te lo danno, perché non hanno scelta. Ricompensa grande e subito, ma all'80,5 non ti parlano e alla Gilda gira la voce ("Quello che si fa pagare l'acqua").
      2. **Li riporti su con la Pietra del Ritorno**, e il Tempio te li paga come "lumi": un sacchetto d'oro dal medico della peste. Alla visita successiva i loro nomi sono già nel Registro della Fiamma.
      3. **Li lasci lì e prendi le loro cose.** Al ritorno sul piano ci sono quattro statue grigie in più.
- **Rovescio del Tempo (71–80).** **Piano 75**: il sacrificio, Rahu, la Badessa che è Irma. **Il Cronomante (75)** è Tam. **Ouroboros (80)**: "Un re, un patto, un fratello. Ogni mille anni."
- **L'Ultima Lanterna (80,5).** Chiamano così il campo in onore del Lanternaio. Sono i sei della squadra di Orwen; qui si smaschera Nerys.

### Atto IV — "La Bocca" (piani 81–100)
- **Il Ventre (81–90).** Il Feto di Pietra: "non sono mai nato… tu sì". **La Lingua (85)**: "Sale, miele, fungo lucente… e qualcuno che manca." **Falag (90)**: "Se li uccidi, mangerà lui."
- **La Bocca (91–100).** **Quarto colpo di scena, T4 (95)**: la Prima Gola, con la corona della statua, è Ardovan I. *"Ho acceso la Fiamma sul mio scudiero. Il fagotto era il mio fratellino. Ora è il tuo."*
- **Piano 100: Erebo e Nyx.** Il lutto e la ninna nanna di Nyx: è la melodia di Mira.
- **Quinto colpo di scena, T5:** la luce riempie la Gola, poi trema; il fondo respira in un altro modo; ride un bambino. Nyx, morendo: *"Non era il gigante a parlarci. Era il tuo…"*

### Atto V — "La sveglia" (101, Soglia, Varn)
- **Il 101** (già nel codice): la culla di sale, Abel alto come un uomo. ▲ Mira, con l'arco vuoto, pugnalata: *"Lei voleva la zuppa. Io volevo il mondo."*
- **Sesto colpo di scena, T6**, a un terzo della vita:
  - *"Grazie, fratello. Loro non potevo toccarli. Tu sì."*
  - *"Non sono mai nato. Sono arrivato. Tu lo sapevi, vero? Sei l'unico che non se lo ricordava."*
  - *"Il Lanternaio mi ha venduto la tua casa. Mi pare che tu l'abbia trovato."*
  - poi la Gola che è una bocca, Varn, il villaggio.
- **Il villaggio**, **Varn** (QTE), **dentro Varn**: le vene, il cuore. **Bruciarlo o berlo** (cap. 8).

---

## 4. I grandi colpi di scena e i loro indizi

Regola: almeno tre indizi (visto / sentito / giocato), di cui uno nelle prime due ore. Il dettaglio piano per piano è in INDIZI_PER_PIANO.md.

### T1 — La setta adora Abel (covo, dopo il 50)
- L'incappucciato alla finestra scappa quando ti avvicini **alla culla**, non quando lo vedi.
- ▲ Piano 20: in casa un incappucciato spazza via le impronte di sale dall'angolo buio.
- I disegni della culla e "Lui dorme dove nessuno spazza" (già nel codice).
- "La sorella veglia senza sapere cosa veglia. Lasciatela fare" (già nel codice).
- La Badessa: "seguendo le briciole che abbiamo lasciato cadere" (già nel codice).

### T2 — Il Lanternaio ha venduto casa tua (piano 70)
- La lanterna spenta nella Gilda; Tobia: "dormì da qualche famiglia di Soglia la notte prima di scendere, non ricordo quale".
- Isaia, a una visita: "Quando ero ragazzo dormì da noi un Discensore famoso. Mi insegnò un nodo. Qualche settimana dopo che era sceso, mia madre trovò il sale nero negli angoli e diede la colpa a lui." (Il sale arriva dopo, non la mattina dopo: il patto Elia lo fa al 65, settimane dopo quella notte.)
- Il diario parla di "un quarto modo" (pagina 18, già nel codice), e nel quaderno, tra la 18 e la 19, si vede il moncone di una pagina strappata (nessun contatore a schermo: lo nota chi sfoglia).
- Pagina 19, "non fidarti di chi ti manda giù" (già nel codice), e la firma **E.M.**
- Ysolde, la locandiera, ex fidanzata di Elia, riconosce la calligrafia: "È lui. Ha sempre scritto come se avesse fretta di finire."
- Piano 70: le ossa, la placca, la pagina strappata con il nome della tua via.

### T3 — La Fiamma è una fornace di grigi, la cenere sono le loro ossa (dopo il 60)
- Lenzo sparisce e lascia sul muro un **sole bianco**, lo stemma del Tempio; i medici della peste portano il corpo verso il Tempio.
- La settima Veglia, "chi è sporco, il fuoco lo purifica"; l'Alto Lettore, "il rogo è una cura" (già nel codice).
- Dove si fuma la cenere i colori tornano per un'ora: il colore che resta nei posti loschi (già deciso).
- **I grigi spariscono da Soglia**: all'inizio ce ne sono negli angoli delle case, poi a ogni visita uno di meno. "L'hanno portato in custodia."
- Le candele della Notte dei Ceri "fanno un odore dolce" e non colano mai.
- Gashadokuro (10): "Il Tempio ha sempre il grano." Il Pastore (55): "Le migliori se le tiene."
- Dorn: "Pago perché mia figlia stia al caldo."

### T4 — Il baratto di Ardovan (piano 95)
- La statua sola, con una mano di pietra senza braccio sulla spalla.
- Un'incisione nanica: un re che scende con un fagotto e risale a mani vuote.
- Annis (5): "Il re è sceso con un fagotto."
- Morrigan (69); Ouroboros (80); la corona della Prima Gola (95).

### T5 — Il buio era il sonno, la chiave sei tu (piano 100)
- **Ogni padrone ucciso schiarisce un po' il suo blocco** (deciso): il giocatore si sente un eroe che porta la luce.
- I padroni ti cercano verso "il piano con più sangue" (già nel codice): sono sentinelle.
- Tutti vogliono che tu scenda: Concilio, Gilda, setta.
- Il muto del 60,5: "Non uccidere chi canta."
- Bakunawa (70): torna la luna e "qualcosa si gira nel sonno".
- Falag (90): "Se li uccidi, mangerà lui."
- Nyx canta la melodia di Mira; il nome del mondo, **Varn**hal.

### T6 — Abel non è mai nato (piano 101)
- Abel non piange mai e non molla il dito (già nel codice).
- Una vicina: "Tua madre non l'avevo mai vista col pancione."
- Le domande del genitore che dubita; **tu non trovi il ricordo**: quando il gioco ti propone la risposta "Pioveva, mi pare", la scritta trema.
- Garin: la notte dei cani e delle torce spente. Camazotz (65), Morrigan (69), il Feto di Pietra (83–92).

### T7 (▼) — Il genitore l'ha ucciso Abel (fogne)
- Ferite basse, porta chiusa da dentro, impronte piccolissime di sale, la culla pulita.
- Variante B (indagine tardi), il genitore nelle fogne: "È stato il piccolo." Non ti dice altro, perché ha paura di sembrare pazzo, anche a te.

### Colpi di scena minori
- La Badessa Velata è la Vedova Irma (piano 75).
- Il Cronomante è Tam (piano 75).
- Morrigan era la regina di Ardovan I (piano 69).
- Nerys guidò nella trappola la squadra di Orwen (80,5).

---

## 5. I biomi e il loro contrappasso

| Piani | Bioma | Cosa fu inghiottito | Contrappasso |
|---|---|---|---|
| 1–10 | Cripte di Sale | Le tombe dei re e i morti della carestia | Chi ha dimenticato diventa sale |
| 11–20 | Bosco Rovesciato | Una foresta di Sylvareth | Chi ha preso dagli alberi cresce al contrario |
| 21–30 | Lago degli Annegati | Un villaggio e il suo campanile | Chi ha taciuto suona per sempre |
| 31–40 | Caldera Bianca | Un vulcano dei nani e Surtr | Chi ha voluto bruciare tutto gela |
| 41–50 | Mare Sepolto | Il mare delle fate | Chi ha nuotato verso casa cade verso l'alto |
| 51–60 | Pietra che Respira | La campagna dei grigi calati di nascosto | Chi si è fermato resta pietra, ma respira |
| 61–70 | Sole Nero | La luna della Gola | Chi ha avuto paura del buio perde l'ombra |
| 71–80 | Tempo Rotto | Il giorno del baratto di Ardovan | Chi ha promesso "domani" vive all'indietro |
| 81–90 | Ventre | Lo stomaco di Varn | Chi ha avuto fame viene digerito |
| 91–100 | Bocca | La gola vera, con i volti di chi non è tornato | Chi ha mangiato viene mangiato |

---

## 6. I padroni: passato, motivo, ultima verità

Ogni padrone è una sentinella di Erebo e Nyx che dà la caccia alla chiave. **Morendo dice una verità in una piccola scena** (deciso): il tempo rallenta, la camera inquadra il padrone, la frase compare con la sua voce, poi il corpo cade. Tra parentesi quadre il nome proposto per la terza evoluzione.

| Piano | Padrone | Chi era | Cosa vuole | Ultima verità |
|---|---|---|---|---|
| 5 | **Annis Faccia Blu** → dalle Mille Dita [→ che Culla] | Una levatrice gettata nella Gola perché aveva visto Ardovan risalire senza il fratellino | Cullare i bambini che cadono | *"Il re è sceso con un fagotto. È risalito con le mani vuote."* |
| 10 | **Gashadokuro** → Re delle Ossa Cave [→ Sazio] | Le ossa dei morti della Grande Fame di Ardovan II "il Digiuno", che ne portano la corona | Mangiare chi ha mangiato | *"Il Tempio aveva il grano. Il Tempio ha sempre il grano."* |
| 15 | **Leshy Antico** → dalle Radici Nere [→ che Dimentica] | Lo spirito della foresta elfica inghiottita | Allontanarti dalle scale | *"Il bosco si ricorda la strada. Tu no. Torna su."* |
| 20 | **Chimera** → dai Tre Cuori [→ Concorde] | Tre Discensori che si sono mangiati a vicenda | Smettere di litigare | La preghiera letta dritta: *"Non nominare gli dei scesi, perché ascoltano."* |
| 25 | **Bukavac Urlante** → delle Sei Corna [→ Muto] | Il guardiano del lago, che urla sopra le campane | Che nessuno senta la melodia | Tace: si sentono le campane |
| 30 | **Nuckelavee** → Scorticato [→ Rivestito] | Ser Gaudo, campione di Ardovan, scuoiato dai Signori; sulla sua pelle c'è il Patto | Riavere la pelle | *"La mia pelle è nel vostro Tempio. Leggetela."* |
| 35 | **Cuore di Ghiaccio** → Rovente [→ che Batte] | Il cuore di un dio minore mangiato da Varn | Battere ancora | *"Siamo scesi in cento. Siamo rimasti in due."* |
| 40 | **Surtr Capovolto** → dalla Fiamma Nera [→ Spento] | Il dio del fuoco dei nani, congelato da Nyx | Bruciare tutto | *"Brucialo, Portatore. Quando si sveglia, brucialo dal cuore."* |
| 45 | **Kraken Giovane** → dalle Cento Braccia [→ Madre] | Un cucciolo del mare delle fate | Tornare nel suo mare | Una perla con il riflesso di Nyx che canta |
| 50 | **Hafgufa** → l'Arcipelago [→ che Chiama] | Il mare delle fate fatto bestia | Che qualcuno torni a casa | *"Profumo di zuppa. Chi ti aspetta, Portatore?"* |
| 55 | **Il Pastore Pietrificato** → che Cammina [→ del Gregge Grigio] | Il primo grigio di Soglia, che si calò da solo per non farsi vedere dai figli | Compagnia | *"Il Tempio non le cala tutte. Le migliori se le tiene."* |
| 60 | **Madre di Pietra** → dai Mille Figli [→ Sterile] | La matrice della Gola: partorisce pareti, per questo i piani cambiano e le pagine si disperdono | Tenere stretta la gola | *"Ora la gola è più larga. Potrà passare."* |
| 65 | **Camazotz** → di Xibalba [→ Porta] | Il messaggero dei Signori | Chiudere la porta | *"Io l'ho portato su. Nove lune fa."* |
| 69 | **Le Regine e Morrigan** | Morrigan, la regina di Ardovan I | Vivere | *"Quello nella tua culla non è tuo fratello."* |
| 70 | **Bakunawa** → Mangialune [→ Senza Luna] — **non vaga** | Il drago-serpente che ha ingoiato per amore la luna e la lanterna del Lanternaio. Non lascia mai la tana: dorme sulla luna e succhia la luce dagli occhi dei Discensori che cattura, piano, per farla durare (scena d'ingresso). Accumula la luce: è il contrario di Erebo, che la cancella | Tenersi la luce | *"Riprenditela. E prenditi anche lui: pesa troppo."* (le ossa di Elia) |
| 75 | **Cronomante Cieco** → che Vede [→ che Ricorda] | Tam, perso nel Tempo Rotto, dove non si muore mai | Fermarti | *"Diglielo a Sela… che l'ho trovata, la strada."* Se all'inizio l'avevi salvato, prima di cadere ti riconosce: *"Sei tu. Mi hai tenuto fuori una volta. Adesso mi hai fatto uscire. Grazie: qui non finisce mai, e fa male."* Ti lascia la **Clessidra di Tam** (oggetto in più nel bottino: una volta per piano rallenta per 5 secondi i nemici intorno a te) e il ciondolo da riportare a Sela |
| 75 | **Rahu** (evocato) | Demone delle eclissi | Mangiare la Notte | *"Ci rivedremo alla prossima eclissi."* (già nel codice) |
| 80 | **Ouroboros di Cenere** → Spezzato [→ Nuovo] | Il giorno del baratto che si ripete | Ricominciare | *"Un re, un patto, un fratello. Ogni mille anni."* |
| 85 | **La Lingua** → che Assaggia [→ Sazia] | La lingua di Varn | Assaggiare | *"Sale, miele, fungo lucente… e qualcuno che manca."* |
| 90 | **Falag** → che Inghiotte [→ Libero] | Le viscere di Varn, che temono il padrone | Che Varn dorma | *"Allora mangerà lui."* |
| 95 | **La Prima Gola** → Sazia [→ che Ricorda] | Re Ardovan I | Compagnia nella fame | *"Il fagotto era il mio fratellino. Ora è il tuo."* |
| 100 | **Erebo e Nyx** | Il sonno di Varn, manovrati da Abel | Fermarti; amarsi | Nyx: *"Non era il gigante a parlarci. Era il tuo…"* |
| 101 | **Abel** | Ahaltocob alla seconda venuta | Svegliare Varn e mietere | *"Era mio. Era MIO."* (già nel codice) |

Altri capi:
- **Principe Calen** (▼): se lo risparmi ti indica l'archivio della terza campana.
- **Le Nemesi**: Nyx dà un nome a chi ti uccide.
- **Pesta**, la Peste Nera: spazza, ed è l'unica cosa che Abel teme.

---

## 7. I personaggi di Soglia e i loro segreti

### La famiglia
- **Il genitore che dubita** (Isaia o Eva, scelto a inizio partita). È il primo a sospettare di Abel. È appena inquieto, non terrorizzato: non ricorda la gravidanza, o la ricorda sbagliata, e cerca in te una conferma. Non ne parla con nessun altro, per paura di passare per pazzo e di sbagliarsi. **Con qualsiasi karma** ti fa domande di sbieco. Se non agisci, ti prende in disparte e ti racconta le cose strane: il latte cagliato, il cane morto, le sfortune di casa da nove lune, la culla tiepida quando è vuota. Pian piano si convince che è tutta colpa di Abel. Si può indagare solo dopo il quinto padrone (50); se non agisci, l'indagine parte da sola al traguardo del 60. L'indagine ha **due prove**, in due momenti della stessa notte: **la sera**, nel catino del bagnetto, il riflesso di Abel è un uomo adulto rannicchiato nella culla che ti sorride; **la notte**, togliendo la fascia, vedete che **non ha l'ombelico** (non è mai nato). Quella notte Abel sparisce e colpisce (cap. 3, 8.1, 8.2). Il genitore non confessa mai tutto, nemmeno morendo.
- **Isaia.** Da ragazzo ospitò il Lanternaio in casa, senza saperne niente. ▲ Se è vivo al villaggio, muore sulla soglia, "con sollievo" (già nel codice).
- **Eva.** Racconta il parto in modi diversi ogni volta. Non mette mai sale nella zuppa ("quello della Gola sa di lacrime").
- **Mira.** Canta ad Abel ogni notte, e finché canta lui resta un neonato. ▲ Scende da sola a cercarlo. ▼ La cenere: per un'ora le restituisce i colori.
- **Abel.** Non piange mai. Ha le mani tiepide e sa di sale.
- **La nonna.** Una grigia affidata al Tempio in "custodia" quando eri ragazzo (Mira era abbastanza grande da ricordarle gli occhi verdi). Il suo nome è nel Registro della Fiamma.

### Gilda, Tempio e corona
- **Orwen.** Ogni 14 giorni porta provviste ai sei sopravvissuti dell'Ultima Lanterna (80,5), la sua vecchia squadra. Nel registro li ha dati per morti. Se la denunci, i sei vengono riportati su e "affidati in custodia".
- **L'Alto Lettore.** Sa tutto della fornace. Chiama i grigi "lumi", il braciere "la veglia" e la cenere "il pane dei poveri". Ha mandato giù quaranta Portatori; tu sei il quarantunesimo. Il suo argomento: *"Sono già morti. Dentro sentono ancora, sì. Ma la loro luce tiene il buio fuori da diecimila vivi. Tu cosa faresti di un grigio, Portatore? Lo terresti in salotto?"* Non sa niente di Abel.
- **Padre Aldo.** Conta di nascosto i grigi che entrano e quelli registrati. Ti porta sotto il Tempio. ▼ Se ti ha aiutato, finisce sul rogo successivo, da vivo e non grigio, come esempio.
- **Re Ardovan III.** Conosce la leggenda della terza campana e cerca i neonati di nove lune. Ha ragione, e nessuno lo capisce. ▼ Ucciso nella rivolta.
- **Regina Ysmera.** Discende da Morrigan e conosce la ninna nanna intera.
- **Principe Calen** e **Principessa Aelis**, grigia: il re non l'ha mai affidata al Tempio, perché sa.
- **Capitano Dorn.** Vende la cenere per pagare la "custodia" di sua figlia grigia. **Sua figlia è stata bruciata il primo inverno**, e il Tempio continua a incassare. Se glielo dici, ti chiede di mostrargli il registro; poi va al Tempio da solo, armato. ▼ Ha venduto lui la cenere a Mira.

### Esuli e artigiani
- **Sela.** Cerca suo fratello Tam, fingendo che non le importi.
- **Tam.** Disegna la ninna nanna sui muri; finisce nel Tempo Rotto (il Cronomante) in ogni caso. Se si è perso al piano 2 (decisione all'inizio, già nel codice), ha continuato a scendere da solo. Se l'hai salvato (legato alla stalla o riportato su vivo), la Gola non gli esce dalla testa: **scende di nascosto più tardi**, una notte, senza dirlo a nessuno, e a una visita tra il 50 e il 70 Sela ti dice che il suo letto è vuoto. Nel Tempo Rotto le settimane diventano secoli: Tam non può morire e invecchia all'indietro, e questa vita senza fine lo sta lacerando.
- **Ghorza.** Ruk non è morto: è diventato un demone del Principato. Il lasciapassare funziona per questo.
- **Brannock.** Custodisce il contratto in nanico della Campana. La salamandra è una scintilla di Surtr.
- **Hilde.** Forgia pugnali d'ossidiana per un incappucciato; il pugnale di Abel porta il suo marchio.
- **Ysolde.** Era la fidanzata del Lanternaio; riconosce la sua calligrafia. Anni dopo la sua scomparsa ha sposato **Brannock**: un nano che si lega a un'umana rompe la regola più vecchia di Vorrmund ("i nani si legano solo fra nani"). È stato uno scandalo: a Vorrmund il nome di Brannock non si pronuncia più, e al Rifugio dei Fonditori (40,5) ne parlano ancora a bassa voce. Quando le porti la placca dal 70, la appende sopra il bancone e chiude la locanda per un giorno.
- **Garin.** Nella bisca sul retro si fuma la cenere. Racconta la notte dei cani.
- **Maud.** La sua Lucciola Amara viene da un cranio al piano 3. Non è di suo padre Edric: lui arrivò all'ottavo e la sua missione è al 7 (già nel codice).
- **Brannock e Ghorza** conobbero Elia ventotto anni fa: il diario li nomina (pagine 3 e 4, già nel codice). Chi li scrive deve ricordarsene.
- **Vedova Irma.** La Badessa Velata.
- **Nerys.** Le fate muoiono giovani per il furto; spera che il Patto si spezzi. Disegna le mappe della setta e ha guidato la squadra di Orwen nella trappola dell'80. All'Ultima Lanterna scegli se ucciderla, denunciarla o lasciarla andare. Se la lasci andare, nel finale ti aspetta sull'orlo della Gola con una mappa dell'interno di Varn: la fase 3 è più breve.
- **Tobia.** Compagno di cordata del Lanternaio; ti insegna il primo verso.
- **Lenzo.** Il sole bianco; il carro dei medici.
- **I medici della peste.** Lavorano per l'Ospedale del Tempio e portano alla Fiamma i morti di cenere e i grigi "da custodire". Uno di loro sa tutto e ti lascia un biglietto: *"Non comprate la cenere. È gente."*
- **Le cortigiane della Casa del Peccato.** Vera conosceva Mira. Cinzia vende il segreto della Badessa.

---

## 8. I finali

**Mira muore in ogni finale.** Col karma negativo muore sempre al 55, alla Casa del Peccato (decisione 27); col positivo muore al 101, oppure, nel finale zero, torna dopo anni e muore per mano tua o sul rogo (8.5). **Dentro Varn, davanti al cuore** (fase 3, già nel codice), la scelta è tra **bruciarlo** (8.1, 8.2) e **berlo** (8.4, solo col karma negativo).

### 8.1 «La prossima volta» — karma ≥ 0, bruci il cuore
Come nel codice: Abel si sbriciola, Mira muore in braccio dopo la promessa. **Epilogo proposto:** Soglia torna a colori. Il Tempio è freddo: senza la Fiamma, nessuno sa più cosa farne. Se è rimasta Eva (era Isaia a dubitare), fai la zuppa con lei e viene perfetta. Lei assaggia, piange: *"Manca qualcosa."* Se a dubitare era Eva, al villaggio è morto anche Isaia e non è rimasto nessuno: la fai da solo, con due scodelle in più sul tavolo, e la assaggi tu. Manca qualcosa.

**Col karma positivo Abel colpisce un solo genitore** la notte in cui indagate (cap. 3): **quello che dubitava**, perché lo ha visto. Il finale usa le due scene già nel codice:
- **muore Eva** (era lei a dubitare): al villaggio Isaia è solo. Tiene la porta di casa contro la folla con l'attizzatoio e muore sulla soglia "con sollievo" (già nel codice): *"Lei l'aveva capito per prima. Io non le ho creduto in tempo."* Alla fine nessuno ti aspetta; sul tavolo, due scodelle fredde (già nel codice);
- **muore Isaia** (era lui a dubitare): al villaggio Eva scappa da sola verso il Tempio e tu devi raggiungerla. Ti aspetta sui gradini (già nel codice): *"Tuo padre lo diceva da mesi. Io gli ridevo dietro."*

**Più agisci presto, prima Abel se ne va** (mai prima del 50, al più tardi al 60), e prima Mira lo segue, tre piani dopo. Chi indaga subito perde la famiglia prima, ma raccoglie più frecce e fogli di Mira e ha più tempo per seguirla. Chi aspetta raccoglie le confidenze del genitore (più indizi su T6).

### 8.2 «Cenere» — karma < 0, bruci il cuore
**Col karma negativo Mira muore sempre di overdose alla Casa del Peccato, dove lavora** (decisione 27). Muore al traguardo del 55, e la tenutaria te lo dice sulla porta (già nel codice). Seguono la furia, il massacro, la rivolta e Calen (già nel codice). Quando indaghi su Abel, lui fa **la strage**: di notte attacca la casa. Le due varianti dipendono da **quando** indaghi rispetto alla morte di Mira, ma **in nessuna Mira si salva**.

**Variante A — hai indagato presto** (tra il 50 e il 55, con Mira ancora viva ma già persa nella cenere):
- Abel pugnala il genitore che non dubitava e **porta via vivo** quello che dubitava. Nessuna scena: la porta aperta, il sangue fino alla culla, un letto vuoto.
- Mira, che dorme alla Casa del Peccato, non è in casa. Alla visita successiva (al 55) muore di overdose: la tenutaria ti dice che "aveva saputo di casa sua" e che quella notte ha preso il doppio. Sul cuscino, la polvere bianca ha dei granelli neri: sale nero. Nessuno saprà mai se è stato Abel.
- La furia e il massacro alla Casa del Peccato arrivano subito dopo la strage: è il momento più nero del gioco.
- Cerchi il genitore rapito: nelle fogne trovi solo il suo scialle (o il cappello) e il segno della terza campana. La setta l'ha portato giù.

**Variante B — hai indagato tardi** (dopo la morte di Mira; al più tardi l'indagine parte da sola al 60):
- Mira è già morta, e la furia c'è già stata.
- Abel pugnala il genitore che non dubitava. Quello che dubitava viene ferito, ma scappa nelle fogne. È "il fatto" del codice, ora con la causa vera.
- Missione nelle fogne: il genitore, impazzito di paura, dice solo *"È stato il piccolo"*. Non dice di più: non è sicuro e non vuole passare per pazzo, nemmeno con te. Verso l'85 sparisce di nuovo: la setta l'ha portato giù.

**In entrambe le varianti:**
- **Al 101 Abel pugnala il genitore che dubitava** (decisione 3): *"Hai voluto guardare nella culla, fratello. Adesso guarda questo."*
- Dopo Varn lo porti in braccio. **Non confessa**: dice solo *"Tu… te lo ricordavi? Quando è nato?"*, e muore prima che tu risponda.
- Nella folla con gli occhi di sale c'è il genitore morto per primo, rialzato da Abel. Mira no: è morta nella Casa del Peccato, e lì resta.

Il conto del karma negativo: chi indaga presto accumula tutto il dolore in pochi piani (strage, overdose, furia) ma ha più tempo per cercare il genitore rapito, ed entra nella Casa del Peccato con un indizio in più (il sale nero sul cuscino). Chi aspetta vive i lutti uno alla volta e ritrova il genitore vivo nelle fogne, per un'ultima volta.

**Epilogo comune:** Soglia resta grigia, e anche tu. La casa è vuota, le scodelle fredde (già nel codice). Il sole bianco sul muro dei bassifondi.

### 8.3 «La ninna nanna» — finale segreto
- **Condizione:** hai trovato i **sette versi** (a caso nei blocchi, vedi INDIZI_PER_PIANO.md). Nessun contatore a schermo: che siano sette lo dice il mondo stesso, con l'iscrizione nella Cappella dei Sette Ceri e la frase di Tobia (INDIZI).
- **Al piano 100**, con i sette versi, compare il comando **"Canta"**:
  - **se il tuo personaggio è donna**, uccidi **Nyx**, poi canti tu la ninna nanna davanti a Erebo in lutto e prendi il posto della Notte: sarai tu a cantare a Varn, e lui a cancellare la luce;
  - **se è uomo**, uccidi **Erebo**, canti con Nyx e prendi il posto dell'Oscurità: sarai tu a cancellare la luce, e lei a cantare.
- La divinità che resta finisce la canzone con te: *"Dormi, gigante, dormi: domani è la prossima volta."* Varn non si sveglia: niente villaggio e niente QTE. Al 101 combatti Abel nel buio. A un terzo della vita non può salire a svegliare il gigante, che dorme di nuovo: resta, e comincia una **seconda fase nuova**, solo per questo finale (Abel disperato, nel buio della divinità che è rimasta con te). Finisce semplicemente così: lo uccidi, e si sbriciola in sale nero nella sua culla. Col karma positivo Mira muore lo stesso, e la porti tu sul bordo dell'Argano; col negativo è già morta al 55. Poi torni giù: tu e la divinità siete il nuovo sonno.
- **Ogni divinità ha il suo orientamento fisso** (deciso):
  - **Erebo è Vuoto.** È l'Oscurità che cancella: ha consumato fino al nulla città, boschi e mari, e i colpi di Vuoto gli appartengono. Nel lutto stringe il cuore a chi gli sta vicino (già nel codice).
  - **Nyx è Sacra.** È la Notte che veglia e canta, con la luna e le stelle: la ninna nanna è una preghiera. Ti ringrazia per Rahu e, morendo, cerca di avvertirti. La Luccicanza, che danno solo i mostri Sacri, è la sua luce.
- Quindi una **giocatrice** uccide Nyx e resta con **Erebo (Vuoto)**; un **giocatore** uccide Erebo e resta con **Nyx (Sacra)**.
- **I quattro esiti** si decidono confrontando la divinità col tuo karma (Sacro se ≥ +20, Vuoto se ≤ −20, neutro in mezzo):

| Tu | La divinità | Esito |
|---|---|---|
| **Sacro** | **Nyx, Sacra** (giocatore) | **L'alba.** Purificate la Gola: il sonno di Varn diventa un sonno benedetto, che non ha più bisogno di cancellare la luce: basta la canzone. Il Grigiore si ferma. Soglia torna a colori e diventa prospera: mercati pieni, bambini per strada, la gente che ride sotto le finestre. La Fiamma si spegne da sola, e nessuno viene più bruciato. Il genitore che ti è rimasto lascia ogni sera una scodella sull'orlo dell'Argano; al mattino è vuota, e accanto c'è un fiore che a Soglia non cresce. |
| **Vuoto** | **Erebo, Vuoto** (giocatrice) | **La notte senza fine.** Il sonno diventa un buio affamato che risale. Soglia sprofonda nel caos più nero: la rivolta non finisce mai, i banditi comandano, i ratti del sale escono anche di giorno, i grigi si moltiplicano. Voi due cancellate la luce di Soglia una casa alla volta: le lanterne non si spengono, si dissolvono. Ultima immagine: l'ultima lanterna della città che si spegne. |
| **Sacro** | **Erebo, Vuoto** (giocatrice) | **Giorno e notte.** Tu porti la luce, lui il buio: per la prima volta da mille anni, a Soglia c'è un'alba vera e una notte vera. Varn dorme, il Grigiore rallenta ma non si ferma. Soglia è salva e grigia, ma la sera, per un'ora, i colori tornano. |
| **Vuoto** | **Nyx, Sacra** (giocatore) | **La Gola in guerra.** Nella Gola tu e lei vi contendete il sonno. Soglia oscilla: giorni prosperi e notti di sangue. La Casa del Peccato non chiude mai. Ogni tanto la terra trema, quando litigate. |

  Con karma **neutro** vale l'orientamento della divinità, in forma attenuata: con Nyx, prosperità modesta (i mercati riaprono, la Fiamma brucia meno); con Erebo, una città dura ma in piedi (meno luce, meno roghi, più banditi).

  Il karma resta tuo, quindi l'esito non dipende solo dal sesso: un giocatore con karma negativo resta con Nyx e ottiene "La Gola in guerra"; una giocatrice con karma positivo resta con Erebo e ottiene "Giorno e notte". Per ottenere l'esito puro, l'alba o la notte senza fine, ognuno deve diventare come la divinità che si tiene accanto.

### 8.4 «Il Tredicesimo Signore» — bevi il cuore: il Dio del Vuoto
Ci sono due strade.
- **L'offerta** (karma ≤ −60 e asse Gola ≥ +60):
  - a un terzo della vita Abel ti tende il pugnale: *"Due fratelli, un mondo."*;
  - se accetti, giochi la fase del villaggio dalla parte della folla e sali su Varn con lui;
  - davanti al cuore Abel si china per bere per primo: *"Prima io. Sono il più piccolo."*;
  - **appena si distrae, lo squarti.** Gli strappi il cuore, nero e grande come un pugno di neonato, e **lo mangi**;
  - poi bevi il cuore di Varn.
- **Il cuore senza offerta** (karma negativo: **"Bevi" compare solo se il karma è sotto zero**; col karma positivo c'è solo "Brucia"):
  - dentro Varn scegli **"Bevi"** invece di "Brucia";
  - Abel arriva risalendo le vene, urlando *"Era MIO!"* (non c'è fuoco: il cuore non l'hai bruciato);
  - lo combatti (lo scontro finale già scritto); quando cade, al posto del colpo di grazia gli strappi il cuore e lo mangi.

**Il risultato è lo stesso.** Il tuo potere esplode e diventi il **Dio del Vuoto**:
- il corpo di Varn si ferma, e risponde a te;
- i dodici Signori si inginocchiano nelle sue viscere;
- la Gola è tua.

**Epilogo:**
- Soglia è sotto un cielo senza luce. La gente vive, ma sottovoce.
- Ogni sera il Tempio ti accende un rogo, e tu lo accetti.
- Mira è morta al 55 (questo finale c'è solo col karma negativo): la sua tomba, al cimitero di Soglia, resta l'unica cosa a colori in tutta la città.
- Ultima immagine: nella culla di sale, al 101, adesso dormi tu.

### 8.5 «Finale zero» — smetti di scendere

**▲ Karma positivo — "Mira torna".**
- Dopo la scomparsa di Mira, il genitore rimasto ti chiede: *"Non scendere più. Ti prego."* Rispondi **"Va bene."** e confermi.
- Passano gli anni. Soglia è grigia, la zuppa non è mai stata finita.
- **Mira torna.** È scappata da chi l'aveva portata giù, ma non ricorda chi fosse: la voce, i cappucci, tutto è nebbia. L'ha trovata un sopravvissuto della setta, che l'ha tenuta con sé e le ha ripetuto ogni giorno la stessa cosa: tuo fratello non è mai sceso a cercarti. La rabbia e il rancore l'hanno resa malvagia. Ha ancora l'arco.
- **Ti attacca: scontro col padrone** (Mira, con l'arco e le frecce col segno di gesso).
- Quando cade, scegli:
  - **Risparmiarla.** Le chiedi scusa e la abbracci. Lei ti accoltella e muori. Mira viene arrestata e bruciata sul rogo in piazza: la folla guarda, il genitore rimasto piange. Tutto in dissolvenza.
  - **Ucciderla.** La porti a casa. Al funerale il genitore rimasto ti odia e ti urla contro. Provi a spiegare che ti stavi solo difendendo, ma non riesce a perdonarti.
- Dopo i titoli di coda, una mano grande come una casa si appoggia sull'orlo della Gola: Abel è ancora laggiù.

**▼ Karma negativo — "La casa vuota".**
- Nessuno ti chiede niente: dopo la strage e la morte di Mira non è rimasto nessuno a chiedertelo.
- Se torni a casa, è vuota. Sangue secco sul pavimento, la culla pulita, le scodelle impolverate.
- **Dialogo con te stesso:** eri diventato Discensore per la curiosità della Gola e per i soldi per la famiglia. Ora sono morti tutti, o è come se lo fossero. Che senso ha? Compare la scelta **"Smetto."**
- **Cutscene:** giorni tutti uguali. Sempre solo, sempre più triste, consumato dalla solitudine e dal senso di colpa. La casa non cambia più; tu sì.
- **La fine** è un suicidio, trattato con rispetto e mai mostrato: una corda sul tavolo, la stanza vuota con la porta chiusa, poi il nero. Nessun dettaglio, nessun suono del gesto, solo una dissolvenza.
- **Nota per il codice:** prima dei titoli di coda, una schermata fissa su fondo nero: *"Se stai attraversando un momento difficile, parlane con qualcuno. Telefono Amico: 02 2327 2327. In caso di pericolo immediato chiama il 112."* La schermata resta qualche secondo prima di poterla saltare. Niente mano sull'orlo dopo i titoli: questo finale finisce nel silenzio.

---

## 9. Il karma conviene a turno (decisione 22)

Principio: **nessun karma è "quello giusto" per giocare.** In alcuni momenti conviene il positivo, in altri il negativo, e i conti si pareggiano. Il positivo paga poco e spesso, in fiducia, informazioni e alleati; il negativo paga molto e subito, in denaro, oggetti e potere, ma chiude porte. Nei primi piani le due strade sono scelte libere che spostano il karma (come con Lenzo); le scelte **bloccate** dal karma compaiono solo quando il karma è già definito (dal piano 50 in giù), come al 70.

| Momento | Col karma positivo | Col karma negativo | Chi ci guadagna |
|---|---|---|---|
| **Lenzo** (Soglia, atto I) | Gli dai le monete e chiami il medico: muore lo stesso, ma il medico ti lascia il biglietto "Non comprate la cenere. È gente." (primo indizio di T3) | Gli prendi quello che ha: una scorta di cenere da rivendere (soldi subito) | Il negativo in soldi, il positivo in indizi |
| **La strage di Abel** (cap. 8.1, 8.2) | Abel colpisce un solo genitore | Strage (un genitore morto, l'altro rapito o in fuga) e Mira morta di overdose | Il positivo |
| **Capitano Dorn** (dopo il 60) | Gli mostri il registro: va al Tempio e muore, ma le guardie smettono di cercarti per sempre | Lo ricatti: una parte dei soldi della cenere ogni settimana, e le guardie chiudono un occhio sui tuoi crimini | Il negativo nel lungo periodo |
| **La fornace** (sotto il Tempio) | Puoi spegnere un grigio che brucia (karma +, nessuna ricompensa, la scena più dura del gioco) | Puoi rubare i sacchi di cenere: tanti soldi alla bisca di Garin | Il negativo in soldi |
| **Il Velluto** (69) | Risparmi Morrigan: indizio T6 e sesto verso | Le regine si arrendono comunque, ma tu prendi le corone (gemme di élite, molto forti); il sesto verso lo trovi dalla regina Ysmera dopo la rivolta | Pari: verso contro gemme |
| **I quattro Discensori** (70) | Li salvi gratis: benedizione e informazioni | Li salvi a pagamento: armi, gemme, mappa | Il negativo subito, il positivo all'80,5 |
| **Orwen** (decisione "denunciare o coprire") | La copri: all'80,5 i sei ti riforniscono a ogni passaggio (acqua, cure) | La denunci: la Gilda ti promuove di un rango sul posto, con un grosso premio | Pari |
| **Nerys** (80,5) | La lasci andare: nel finale ti aspetta con la mappa di Varn e la fase 3 è più breve | La consegni al Concilio: taglia pagata, ma la bruciano | Pari |
| **Il principe Calen** (solo ▼) | — | La Spada Reale di Ardovan, l'arma più forte del gioco | Il negativo |
| **I finali** | Solo col positivo si può avere l'alba della ninna nanna (con Nyx) | Solo col negativo compare "Bevi il cuore" e si diventa Dio del Vuoto | Pari |

## 10. Misteri che restano aperti (apposta)
1. Rahu tornerà "alla prossima eclissi": chi lo chiamerà?
2. Gli altri undici Signori dello Xilabà, e Ahalmez, il compagno di Abel: dove sono?
3. Chi ha scritto la ninna nanna, che a Soglia si cantava già prima di Ardovan?
4. Cosa farà il Principato Cinereo ora che il Patto è cambiato?
5. La lanterna del Lanternaio: Bakunawa l'aveva ingoiata. Nella tana c'è solo il manico.

---

## 11. Proposte ancora da approvare
1. **Quale genitore colpisce Abel** col karma positivo (cap. 8.1).
2. **Il riflesso nel catino** come seconda prova (cap. 3).
3. ~~Mira con gli occhi di sale nella folla~~: **respinta da Brendon** ("muore nel bordello, come fa a essere nella folla?"); tolta.
4. **La tabella del karma** (cap. 9).
5. **Nomi delle terze evoluzioni** dei padroni (cap. 6, tra parentesi quadre).
6. **Pesta e la scopa** (facoltativa): se sopravvivi a Pesta ti lascia un filo della sua scopa; a casa, spazzare l'angolo buio con quel filo ferma il degrado per 5 piani.
7. **Oggetti di scena**: la statua di Ardovan con la mano senza braccio; la lanterna spenta nella Gilda; i grigi negli angoli delle case di Soglia, che spariscono "in custodia".

---

## 12. Cosa servirebbe nel codice (solo l'elenco: non ho toccato niente)
- Riaccendere il diario (`bLoreOn`), con le pagine **a caso nel blocco**; firma "E.M." alla 19.
- Piano 70: **Bakunawa non vaga**. Scena d'ingresso con i quattro Discensori torturati, che restano a terra durante lo scontro. Dopo la vittoria, la scena del Lanternaio (ossa, pagina strappata) e le quattro scelte sui Discensori.
- Frecce e fogli di Mira a caso nel blocco (▲).
- "Bevi" solo col karma negativo; nella ninna nanna, Erebo Vuoto e Nyx Sacra.
- Al 70, le scelte sui Discensori bloccate dal karma; le altre scelte del cap. 9.
- Nessun contatore di pagine e versi a schermo; l'iscrizione dei sette versi nella Cappella dei Sette Ceri.
- La piccola scena di morte dei padroni (rallentamento, camera, frase) con le frasi del cap. 6.
- Ogni padrone ucciso schiarisce un po' il suo blocco.
- Il genitore che dubita: scelto a inizio partita, domande e confidenze alle visite, la scelta "Indaghiamo / Lascia stare", l'indagine possibile solo dopo il padrone del 50 e forzata al 60, con due prove (il riflesso nel catino, l'ombelico), la mossa di Abel (▲ un genitore, ▼ la strage in due varianti), l'overdose di Mira fissata al traguardo del 55.
- La Sala della Custodia e la fornace sotto il Tempio; i grigi che spariscono dalle case.
- I sette versi (a caso nel blocco), il comando "Canta" e i quattro esiti della ninna nanna.
- Dentro Varn: "Brucia" / "Bevi"; l'offerta di Abel; il cuore di Abel; l'epilogo del Dio del Vuoto.
- Il finale zero in due versioni: ▲ Mira che torna (scontro, risparmiarla o ucciderla); ▼ la casa vuota e la fine in dissolvenza, con la **schermata di supporto prima dei titoli** (Telefono Amico 02 2327 2327; 112 per il pericolo immediato).
- Ninna nanna: la seconda fase nuova di Abel al 101.
- Tam: se salvato, sparisce di notte tra il 50 e il 70; al 75 la scena del riconoscimento e la Clessidra di Tam nel bottino.
- Il villaggio del finale va adattato al genitore che dubita: oggi il codice fa sempre morire Isaia per salvare Eva (▲) e mette Isaia ed Eva insieme tra i servi (▼, `fam_servi`). Con la trama nuova: ▲ resta vivo solo il genitore che non dubitava; ▼ il genitore che dubitava è al 101, pugnalato da Abel, e non può essere nella folla.
- Usare ovunque "Casa del Peccato" per il bordello di Soglia: nei documenti di `Eredità` compare ancora "Casa del Velluto".
