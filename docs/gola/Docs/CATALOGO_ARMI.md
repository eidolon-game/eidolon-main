# La Gola — Catalogo delle armi

Dati generati da `Tools\genera_armi.py` (deterministico, seed 20261108) in `Content_Raw\Dati\armi.json` (versione 2, ~16,2 MB, compatto) e `Content_Raw\Dati\armi_campione.csv` (216 righe leggibili: le 16 armi base, due alberi completi in entrambe le nature e un campione per categoria e livello; si apre con Excel, separatore `;`).
**Il gioco non usa ancora questi dati**: il collegamento al codice è descritto in fondo (lo farà la sessione principale).

Rigenerare:
```bash
"D:\Epic Games\UE_5.8\Engine\Binaries\ThirdParty\Python3\Win64\python.exe" -I D:\LaGola\Tools\genera_armi.py --livelli 4
```
Opzioni: `--livelli N` (numero di livelli dell'albero), `--seed`, `--senza-scudi`, `--campione 200`, `--albero SPA FU 1 B` (stampa in markdown l'albero di una linea: codice categoria, elemento, linea 0–10, natura B/M; la linea 0 è quella dell'arma base), `--base SPA` (stampa l'arma base di una categoria con i suoi 8 rami).

**Conteggi attuali (4 livelli)**: 16 armi base (15 + lo scudo), ognuna con **8 rami** (uno per elemento) × 2 nature = 16 passaggi verso la sua **linea 0**; forme di armi **11.880 = 23.760 armi** (benedette + maledette), di cui 10.800 delle linee 1–10 e **1.080 della linea 0** (15 categorie × 8 elementi × 9 forme); scudi 792 forme = 1.584 (di cui 72 della linea 0). Totale 25.360 voci. Profili elementali delle armi: **1 elemento 49%** (5.876), **2 elementi 33%** (3.969), **3 elementi 12%** (1.389), **4 elementi 5%** (646). Nomi doppi: 0. Rigenerazione deterministica (stesso file byte per byte).

---

## Risposte di Brendon (8 nov, pomeriggio)

1. **4 livelli** (10 → 20 → 20 → 40): resta il catalogo generato (21.600 armi).
2. **Sacro/Vuoto invertite**: si chiamano **"reliquia maledetta"** (arma Sacra maledetta) e **"reliquia benedetta"** (arma del Vuoto benedetta).
3. **Armi base**: l'arma base di ogni categoria ha un **ramo di evoluzione in più, uno per elemento** (otto rami). In tutte le armi **un elemento conta più degli altri**, deciso dall'elemento più forte della base e dal ramo preso; alcune armi ne hanno 2, ma la somma media dei punti è simile per tutte: ci sono armi concentrate su 1 elemento, armi su 2, armi su più elementi (in quel caso la forza si divide tra gli elementi). **Come metti le gemme**, cioè quale elemento porti avanti, decide in quale ramo può evolvere l'arma.
4. **Costo del rito** (prete o Mercato Nero): **il 50% del prezzo dell'arma e il 50% della vita per un piano**. Il piano lo scegli tu, ma dev'essere **un piano del bioma in cui sei adesso** (se sei al 39 non puoi scegliere il 5, che è più facile).

Restano aperte le domande 3, 5, 6, 8 e 9 qui sotto (la 1, la 2, la 4 e la 7 hanno risposta).

**Applicato nel generatore (8 nov, sera)**: punti 2 e 3 sopra. Vedi "Arma base: la linea 0 e gli otto rami" e "Profilo elementale" nelle regole.
- ~~Arma base: linea 1 o linea sua?~~ **Risolta (Brendon, 8 nov sera): l'arma base ha una LINEA SUA, la "linea 0"**, che tiene il nome dell'arma base ("Lama del Discensore…") e si evolve per conto suo in 8 rami, uno per elemento, con le stesse regole delle altre linee (4 livelli, profili 1/2/3+ elementi, benedetta/maledetta, gemme che decidono il ramo). +1.080 forme (+72 di scudi). Le linee 1–10 si trovano (negozi, avamposti, forzieri).
- ~~"Reliquia" nel nome?~~ **Risolta (Brendon, 8 nov sera): "reliquia" resta solo nell'etichetta**, non nel nome (es. "Spada della Campana Spergiura", etichetta "reliquia maledetta"), più una frase apposta nella descrizione.
- Da confermare: il valore Sacro/Vuoto della **natura** è un asse a parte: non conta nella somma dei punti elementali e può superare il dominante (es. Brando Tenace: Fuoco 7, Gelo 4, Sacro 10). Il dominante è sempre il più alto tra gli **altri** elementi.
- Da confermare: le forme della linea 0 **non si vendono** (`vendibile: false`), come l'arma base da cui nascono; hanno comunque un prezzo (per il riparo / i riti al 50%).

## Domande aperte per Brendon

1. ~~**4 o 5 livelli?**~~ **Risolta: 4 livelli + le varianti benedetta e maledetta** (Brendon, 8 nov: il "quinto livello" era la coppia benedetta/maledetta, non un'altra evoluzione). È esattamente il catalogo generato: 10.800 forme × 2 = 21.600 armi. Per memoria, i conti delle alternative:
   - **4 livelli** (10 → 20 → 20 → 40): 90 forme per categoria ed elemento → **10.800 forme**, × 2 nature = **21.600 armi** (+ 720 forme di scudi). **È quello generato ora.**
   - **5 livelli** (10 → 20 → 20 → 40 → 40): 130 forme → **15.600 forme**, × 2 = **31.200 armi** (+ 1.040 scudi). Il quinto livello è una evoluzione singola (ogni ramo finale diventa più forte, senza nuove diramazioni).
   - 6 livelli (… → 80): 25.200 forme, × 2 = 50.400. Possibile, ma il json passa i 30 MB.
2. **Armi di categoria Sacro e Vuoto**: la natura di queste armi coincide con il loro elemento. Proposta: la spada Sacro maledetta diventa una reliquia **profanata** (tutto il suo Sacro diventa Vuoto; nome tipo "Spada dell'Altare Profanato"), la spada Vuoto benedetta diventa **redenta** ("… dell'Abisso Redento"). Restano diverse dalle armi dell'altro elemento perché tengono abilità e bersagli propri (la reliquia profanata spezza ancora i non morti). Va bene?
3. **Livello 1, natura non ancora fissata**: le armi trovate hanno Sacro 3 (benedetta) o Vuoto 3 (maledetta). Finché non evolvono, una pietra può ribaltare la natura e l'arma cambia nome (da "…Votiva" a "…Empia"). Alla prima evoluzione la natura si fissa. Va bene così?
4. ~~**Armi base**~~ **Risolta (8 nov sera): linea 0 propria dell'arma base, 8 rami per elemento** (vedi le regole). Proposta originale: l'arma base di ogni categoria (statistiche più basse del gioco, non vendibile) può evolvere nella **prima arma di qualunque elemento** della sua categoria, mettendo una pietra di quell'elemento e una pietra Sacra o del Vuoto. Le linee 2–10 invece si trovano (negozi, avamposti, forzieri). Va bene?
5. **Scudi**: generati come le armi (8 elementi × 10 linee × albero = 720 forme × 2). Lo scudo base è lo "Scudo di Tavole". Lo scudo si sblocca dall'albero delle abilità: lo diamo dall'inizio nell'inventario o solo allo sblocco?
6. **Nomi**: sono di 4–5 parole (testa che cambia a ogni livello + aggettivo del ramo + "del/della" + cuore della linea + aggettivo della natura), es. "Gladio Tremendo della Brace Votiva". Ti piacciono o li vuoi più corti nelle forme alte?
7. **Benedire / maledire**: quanto costa dal prete e dal tizio del Mercato Nero? Proposta: il 10% del prezzo dell'arma (minimo 200 monete), e il rituale del pentacolo chiede anche qualcosa di vivo (vita massima −5 per un piano?).
8. **Valori assoluti**: con questa curva la spada più forte arriva ad Attacco ~190 (spadone ~280, pistola pesante ~330). La Spada Reale di Ardovan oggi ha 95: va alzata (o riscalata la curva) quando colleghiamo i dati.
9. **Dove si trovano le forme evolute**: proposta: livello 2–3 a volte nei forzieri rari (dal piano indicato), livello 4 solo evolvendo.

---

## Regole (riassunto delle decisioni di Brendon)

- **15 categorie** (l'ordine di `EGolaArmaTipo`): spada, spadone, ascia, mazza, lancia, pugnali, arco, balestra, bastone, pistola, pistola pesante, doppie pistole, lama lunga, spada corta, doppie lame. Più gli **scudi**, che evolvono come le armi (le armature no: solo incastonature).
- **8 elementi**: Fuoco, Gelo, Tuono, Vento, Sacro, Vuoto, Acqua, Erba.
- Per ogni categoria ed elemento: **10 armi di partenza** ("linee" 1–10), ognuna con il suo albero, più la **linea 0** che nasce dall'arma base.
- **Albero**: si alternano 2 diramazioni e 1 evoluzione: livello 1 (1 forma) → livello 2 (si divide in 2) → livello 3 (ognuna evolve in 1) → livello 4 (si divide in 2) → livello 5 (1) → …
- **Benedetta / maledetta**: ogni forma esiste in due versioni. Il valore di natura (`natv`) è Sacro nella benedetta e Vuoto nella maledetta.
  - **Senza Sacro o Vuoto un'arma non evolve**: ogni ramo chiede una soglia di Sacro (benedetta) o di Vuoto (maledetta).
  - Alla prima evoluzione la natura **si fissa**: le pietre non possono più ribaltarla (una pietra che farebbe passare il Sacro sotto zero non si può incastonare).
  - Solo il **prete** (benedice) e il **tizio losco del Mercato Nero** (maledice, rituale del pentacolo) la invertono: **Sacro +20 ↔ Vuoto +20**; l'arma diventa la sua versione specchiata (stessa forma, id `…-B` ↔ `…-M`).
  - Menu armi, inventario e negozi mostrano l'**etichetta** (campo `etichetta` di ogni versione): "**arma benedetta**" o "**arma maledetta**"; le armi di Sacro maledette sono "**reliquia maledetta**", le armi del Vuoto benedette "**reliquia benedetta**" (gli scudi: "scudo benedetto/maledetto", stesse reliquie).
- **1 arma base per categoria** a inizio gioco, con le statistiche più basse del gioco; **non si vende** (neanche al medico del dungeon). Nemmeno i vestiti base.
- **Arma base: la linea 0 e gli otto rami.** Ha un ramo per elemento (8), ognuno in due nature (16 passaggi nel json: `rami[]` con `ramo` = elemento, `natura` = B/M, `etichetta`). Ogni ramo porta alla **prima forma della linea 0** di quell'elemento (`SPA-FU-00-1-B`, …): la linea dell'arma base, che **ne tiene il nome** ("Lama del Discensore Rovente Vigile", poi "Brando Ardente del Discensore Rovente Vigile", "Gladio Crudele del Discensore…") e poi evolve come tutte le altre (9 forme per elemento, 4 livelli, profili, nature, gemme). Potenza: parte dal piano 0 (pe = 6 × (livello − 1)), quindi un po' sotto la linea 1; `dove` = "evoluzione dell'arma base"; **non si vende**; dote della linea col nome della coda ("Memoria del Discensore"); leggenda "L'arma con cui hai cominciato: …" per elemento. Nel ramo "elemento potenziato" l'aggettivo è Ardente/Algido/Fragoroso/Sibilante/Fulgido/Tenebroso/Fluente/Rigoglioso (Rovente ecc. è già nel nome). L'arma base non ha elementi: **quello che porti avanti con le gemme decide il ramo**. Soglie: Attacco base + 4; l'elemento dominante della forma di arrivo a 4, i suoi secondari a 2–3 (in proporzione); Sacro 3 (benedetta) o Vuoto 3 (maledetta). Rami Sacro e Vuoto: benedetta di Sacro = Sacro 6; **reliquia maledetta** = Vuoto 6 + Sacro 3; maledetta del Vuoto = Vuoto 6; **reliquia benedetta** = Sacro 6 + Vuoto 3 (il segno di Sacro−Vuoto dà la natura, il resto la stirpe).
- **Profilo elementale.** In ogni arma **domina l'elemento della linea** (campo `dom`): è il più alto tra gli elementi (Sacro/Vuoto della natura a parte). Ogni forma ha un budget di punti elementali `pel` (= il vecchio valore dell'elemento: 4 + 0,55·pe + 3 per livello, × categoria, × ramo "elemento potenziato" o "arcano") diviso secondo il profilo `prof`:
  - **1 elemento** (100%) ~50% delle armi; **2 elementi** (60/40, "due forti") ~33%; **3 elementi** (45/30/25) e **4** (40/22/20/18, forza divisa) ~17%.
  - Gli elementi secondari sono tra Fuoco, Gelo, Tuono, Vento, Acqua, Erba (Sacro e Vuoto sono la natura). Ogni linea ha un secondario "preferito" che torna spesso.
  - **Il ramo preso cambia il profilo**: "elemento potenziato" → tutto su 1 elemento; "arcano" → 3–4 elementi; "velenoso" → entra l'Erba; il ramo A tende a tenere il profilo del genitore, il ramo B la metà delle volte **cambia il secondo elemento**. L'evoluzione singola non lo cambia.
  - Bilanciamento: a parità di livello la somma media dei punti è la stessa, salvo il bonus dei rami "elemento potenziato" (che finiscono quasi tutti a 1 elemento): liv. 1 = 22,6 / 22,3 / 23,9 (1 / 2 / 3+ elementi), liv. 2 = 31,6 / 28,7 / 29,6, liv. 3 = 38,5 / 35,3 / 36,1, liv. 4 = 45,8 / 42,2 / 44,0 (linee 0–10 insieme). Il generatore stampa queste medie a ogni giro e controlla che il dominante sia sempre davanti.
  - Linee Sacro e Vuoto: la quota del dominante sta dentro `natv` (come prima); i secondari stanno in `el`.
- **Rami diversi = armi diverse**: il ramo **A** dà più danno (Furia, Crudeltà/critici, Barcollamento, Sanguinamento, elemento potenziato); il ramo **B** dà altro: velocità, **vampirismo** (vita, mana, vigore), **danni maggiorati contro una categoria** (bestie, non morti, **solo scheletri**, spiriti, demoni, draghi, erranti, **padroni/boss**), difesa e spine, magia, furto, ABS, veleno, rigenerazione.
- **Ogni arma ha abilità proprie**: un'innata dell'elemento (che cresce di nome e forza a ogni livello), una **dote della linea** (con il nome della linea, es. "Presagio della Brace"), un'abilità per ogni ramo attraversato, e quelle della natura (benedetta: Grazia, poi Voto; maledetta: Fame, poi Patto di Sangue).
- **Arco**: niente parry, ma +15% rotolate e +10% corsa. **Pistole**: magiche, a pietra fissa; proiettili limitati, infiniti solo con le **rune di mana** dell'albero delle abilità. **Frecce**: limitate, infinite solo con la **faretra magica** dell'albero delle abilità. Questi dati stanno nel blocco `categorie` del json.

## Struttura dell'albero e degli id

| Livello | Forme per linea | Tipo di passaggio | Nome |
|---|---|---|---|
| 1 | 1 | — (si trova) | testa 1 + cuore + natura: "Spada della Brace Votiva" |
| 2 | 2 | diramazione A / B | testa 2 + aggettivo del ramo: "Brando Rovente…", "Brando Tenace…" |
| 3 | 2 | evoluzione singola | testa 3, stesso ramo: "Ferro Rovente…" |
| 4 | 4 | diramazione AA AB BA BB | testa 4 + aggettivo nuovo: "Gladio Tremendo…", "Gladio Instancabile…" |
| 5 | 4 | evoluzione singola (solo con `--livelli 5`) | testa 5: "Acciaro Tremendo…" |

- **Id della forma**: `CAT-EL-LL-NR` (es. `SPA-FU-01-4AB`: spada, Fuoco, linea 1, livello 4, ramo A poi B; `SPA-FU-00-…` = linea 0 dell'arma base). **Id della versione**: `…-B` o `…-M`. Arma base: `SPA-BASE`.
- **Nomi della linea 0**: testa (al livello 1 quella dell'arma base, poi quelle della tabella) + aggettivo del ramo + coda del nome base ("del Discensore", "di Cava", …) + aggettivo dell'elemento + aggettivo della natura, tutti accordati alla testa: "Lama del Discensore Rovente Vigile", "Brando Velenoso del Discensore Rovente Vigile".
- **Nomi tutti diversi** (il generatore lo controlla: 0 doppi): la testa cambia per categoria e livello (spada → brando → ferro → gladio → acciaro → fiamberga; pugnali → coltelli → stiletti → misericordie…), il cuore cambia per elemento e linea (Brace, Rogo, Vampa… Abisso, Baratro, Eclissi…), l'aggettivo del ramo per ramo, l'aggettivo della natura per natura (Votiva/Empia, Santo/Nero…; per il Vuoto benedetto Redento/Placato…, per il Sacro maledetto Profanato/Spergiuro…).
- **Descrizione**: una riga di leggenda della linea + una del ramo + (dal livello 2) una della natura.

### Requisiti di evoluzione (come `FGolaRamo::Soglie`)
Dal genitore al figlio servono (valori dell'arma con gli accessori incastonati):
- **Attacco**: genitore + max(6, 22% + 3) per il ramo A e per le evoluzioni singole; genitore + max(3, 10%) per il ramo B.
- **Elementi del profilo del figlio** (tutti, in proporzione): per ognuno, valore del genitore + (6 + 2×livello, +10 se il ramo è "elemento potenziato") × quota dell'elemento / quota del dominante. Esempio: ramo B di una spada di Fuoco che diventa Fuoco 60% + Gelo 40% chiede Fuoco 11 e Gelo 7; il ramo A (solo Fuoco) chiede Fuoco 15. **Chi porta avanti il Gelo con le gemme apre il ramo B, chi porta solo il Fuoco il ramo A.**
- **Sacro (benedetta) / Vuoto (maledetta)**: genitore + 3 al primo passaggio (basta una pietra), poi + 4 + 2×livello (+4 per il vampirismo di vita).
- **La statistica del ramo B**: Velocità +5 (lesto, ladro, critici), Resistenza +22% (ferreo, tenace, vigore), Magia +25% (arcano, mana, sapiente), anti-categoria +6+4×livello (sigilli), Erba (veleno).

Così si sceglie il ramo con le pietre: chi mette Attacco va verso il ramo A, chi mette sigilli, Velocità o Magia verso il ramo B, e l'elemento delle gemme decide tra rami con profili elementali diversi.

## Bilanciamento

**Potenza** = `pe` (piano equivalente) = piano della linea + 6 × (livello − 1). Linee: compaiono ai piani 1, 5, 10, 18, 27, 37, 48, 60, 73, 86.
**Curva** = 10 + 1,1·pe + 0,002·pe² (10 al piano 0, ~70 al 50, ~140 al 100), moltiplicata per il profilo della categoria e del ramo; ogni linea ha un piccolo carattere suo (±8% attacco, ±10% resistenza, ±15% magia, e una linea su tre un elemento secondario).
- Attacco = curva × categoria; Resistenza = curva × 0,9 × categoria; Magia = curva × 0,7 × categoria; Velocità = base della categoria + 0,12·pe (max 99).
- Punti elementali (budget `pel`) = 4 + 0,55·pe + 3 per livello (max 99), divisi secondo il profilo. Natura: 3 al livello 1, poi 4 + 0,22·pe + 4 per livello.
- Rami: il modificatore del ramo più recente vale pieno, quelli precedenti attenuati (radice quadrata), es. Furia ×1,22 attacco e ×0,92 velocità; Lesto ×1,22 velocità; Ferreo ×1,35 resistenza e ×1,3 WHP; Arcano ×1,35 magia.
- WHP = base categoria × (1 + 1,2%·pe) + 2 per livello. Slot: 2 (linee 6–10: 3) + 1 ogni due livelli, max 5 (più lo slot blu della sfera).
- **Prezzo** = (150 + 55·pe^1,45) × (1 + 15% per livello); gli scudi −20%. Vendita al 50% (al medico del dungeon la metà di quello).
- **Armi base**: curva a pe 0 × 0,85 = le più deboli di ogni categoria (es. Lama del Discensore Attacco 8, Velocità 48).

### Differenze tra categorie (profilo e valori generati)
Due mani = più danno e portata ma scoperti; doppie pistole = le più veloci; una mano + altra mano libera = più lente delle doppie pistole, simili allo scudo, ma possono lanciare magia; il bastone conta sulla Magia.

| Categoria | Mani | Altra mano | Portata | Base Att/Vel | Linea 1 liv.1 Att | Linea 5 liv.4 Att | Linea 10 liv.4 Att max | Vel (min–max) | Magia max | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| spada | 1 | scudo o magia | 1 m | 8 / 48 | 11 | 81 | 194 | 43–80 | 92 | Equilibrata. Con lo scudo o con la magia nell'altra mano. |
| spadone | 2 | — | 1.5 m | 12 / 27 | 16 | 122 | 283 | 25–49 | 37 | Due mani: molti piu' danni e portata, ma scoperto e lento. |
| ascia | 2 | — | 1.3 m | 12 / 32 | 16 | 120 | 266 | 31–55 | 43 | Due mani: colpi pesanti, sanguinamento facile. |
| mazza | 1 | scudo o magia | 1 m | 9 / 30 | 12 | 85 | 211 | 29–49 | 70 | Una mano: fa barcollare, spezza le ossa (non morti e scheletri). |
| lancia | 2 | — | 1.8 m | 10 / 43 | 13 | 101 | 225 | 40–72 | 56 | Due mani: la portata piu' lunga del corpo a corpo. |
| pugnali | 1 | magia | 0.6 m | 6 / 68 | 8 | 58 | 137 | 64–99 | 78 | Rapidissimi, critici e furti; l'altra mano resta libera per la magia. |
| arco | 2 | — | 25 m | 8 / 49 | 12 | 81 | 196 | 45–75 | 66 | Niente parry: in cambio +15% rotolate (schivata) e +10% corsa. Frecce limitate; faretra magica infinita solo dall'albero delle abilita'. |
| balestra | 2 | — | 30 m | 11 / 25 | 15 | 108 | 260 | 24–48 | 45 | Lenta da ricaricare, colpo pesante. Dardi limitati; faretra magica dall'albero delle abilita'. |
| bastone | 2 | — | 1.4 m | 5 / 40 | 6 | 46 | 106 | 37–69 | 236 | Due mani ma e' esso stesso la magia: la statistica Magia conta piu' dell'Attacco. |
| pistola | 1 | magia | 20 m | 8 / 57 | 11 | 79 | 172 | 54–93 | 122 | Pistola magica a pietra (fonte fissa). 6 colpi. Proiettili limitati; infiniti solo con le rune di mana dell'albero delle abilita'. Mano libera: magia. |
| pistola pesante | 2 | — | 15 m | 14 / 19 | 18 | 148 | 335 | 18–39 | 67 | Due mani, 2 colpi e ricarica lunga: il colpo singolo piu' forte del gioco. |
| doppie pistole | 2 | — | 18 m | 7 / 74 | 9 | 66 | 159 | 68–99 | 89 | Una per mano, 12 colpi: lo stile piu' veloce del gioco. |
| lama lunga | 1 | scudo o magia | 1.3 m | 10 / 42 | 12 | 91 | 222 | 39–71 | 109 | Piu' lunga di una spada, a una mano. |
| spada corta | 1 | scudo o magia | 0.8 m | 7 / 63 | 9 | 69 | 146 | 57–93 | 73 | Corta e veloce: con lo scudo e' la difesa delle guardie. |
| doppie lame | 2 | — | 0.9 m | 7 / 70 | 10 | 66 | 168 | 64–99 | 76 | Una lama per mano: colpi rapidi, niente scudo. |
| scudo | 1 | (è l'altra mano) | 0.8 m | 3 / 28 | 4 | 29 | 68 | 26–53 | 45 | Evolve come le armi. Piu' forte dello scudo magico a parita' di investimento (regola di Brendon). |

## Arma base con gli otto rami (dal generatore: `--base SPA`)

Dall'arma base si va nella prima forma della **linea 0** dell'elemento che hai portato avanti con le gemme (ogni ramo in due nature; la natura la decide il segno di Sacro − Vuoto).

- **Lama del Discensore** (`SPA-BASE`, arma base) — Att 8 · Res 8 · Vel 48 · Mag 4 · nessun elemento · WHP 36 · slot 2 · non si vende
  - _La spada con cui scendono tutti. Non si perde mai._
  - **Ramo Fuoco**
    - ⟶ **Lama del Discensore Rovente Vigile** (`SPA-FU-00-1-B`, arma benedetta) se: Attacco 12, Fuoco 4, Gelo 3, Acqua 2, Sacro 3 — Att 10 · Fuoco 2, Gelo 1, Acqua 1 · Sacro 3 · domina Fuoco, 3 elementi (forza divisa)
    - ⟶ **Lama del Discensore Rovente Infame** (`SPA-FU-00-1-M`, arma maledetta) se: Attacco 12, Fuoco 4, Gelo 3, Acqua 2, Vuoto 3 — Att 10 · Fuoco 2, Gelo 1, Acqua 1 · Vuoto 3 · domina Fuoco, 3 elementi (forza divisa)
  - **Ramo Gelo**
    - ⟶ **Lama del Discensore Gelida Votiva** (`SPA-GE-00-1-B`, arma benedetta) se: Attacco 12, Gelo 4, Sacro 3 — Att 10 · Gelo 4 · Sacro 3 · domina Gelo, 1 elemento
    - ⟶ **Lama del Discensore Gelida Empia** (`SPA-GE-00-1-M`, arma maledetta) se: Attacco 12, Gelo 4, Vuoto 3 — Att 10 · Gelo 4 · Vuoto 3 · domina Gelo, 1 elemento
  - **Ramo Tuono**
    - ⟶ **Lama del Discensore Tonante Benedetta** (`SPA-TU-00-1-B`, arma benedetta) se: Attacco 12, Tuono 4, Acqua 3, Sacro 3 — Att 10 · Tuono 3, Acqua 2 · Sacro 3 · domina Tuono, 2 elementi
    - ⟶ **Lama del Discensore Tonante Maledetta** (`SPA-TU-00-1-M`, arma maledetta) se: Attacco 12, Tuono 4, Acqua 3, Vuoto 3 — Att 10 · Tuono 3, Acqua 2 · Vuoto 3 · domina Tuono, 2 elementi
  - **Ramo Vento**
    - ⟶ **Lama del Discensore Ululante Pura** (`SPA-VE-00-1-B`, arma benedetta) se: Attacco 12, Vento 4, Sacro 3 — Att 9 · Vento 4 · Sacro 3 · domina Vento, 1 elemento
    - ⟶ **Lama del Discensore Ululante Torva** (`SPA-VE-00-1-M`, arma maledetta) se: Attacco 12, Vento 4, Vuoto 3 — Att 9 · Vento 4 · Vuoto 3 · domina Vento, 1 elemento
  - **Ramo Sacro**
    - ⟶ **Lama del Discensore Radiosa Monda** (`SPA-SA-00-1-B`, arma benedetta) se: Attacco 12, Gelo 2, Vento 2, Fuoco 2, Sacro 6 — Att 11 · Gelo 1, Vento 1, Fuoco 1 · Sacro 3 · domina Sacro, 4 elementi (forza divisa)
    - ⟶ **Lama del Discensore Radiosa Maledetta** (`SPA-SA-00-1-M`, reliquia maledetta) se: Attacco 12, Gelo 2, Vento 2, Fuoco 2, Vuoto 6, Sacro 3 — Att 11 · Gelo 1, Vento 1, Fuoco 1 · Vuoto 3 · domina Sacro, 4 elementi (forza divisa)
  - **Ramo Vuoto**
    - ⟶ **Lama del Discensore Abissale Sigillata** (`SPA-VU-00-1-B`, reliquia benedetta) se: Attacco 12, Acqua 3, Sacro 6, Vuoto 3 — Att 9 · Acqua 2 · Sacro 4 · domina Vuoto, 2 elementi
    - ⟶ **Lama del Discensore Abissale Marcia** (`SPA-VU-00-1-M`, arma maledetta) se: Attacco 12, Acqua 3, Vuoto 6 — Att 9 · Acqua 2 · Vuoto 4 · domina Vuoto, 2 elementi
  - **Ramo Acqua**
    - ⟶ **Lama del Discensore Profonda Consacrata** (`SPA-AC-00-1-B`, arma benedetta) se: Attacco 12, Acqua 4, Gelo 3, Fuoco 2, Sacro 3 — Att 10 · Acqua 2, Gelo 1, Fuoco 1 · Sacro 3 · domina Acqua, 3 elementi (forza divisa)
    - ⟶ **Lama del Discensore Profonda Profanata** (`SPA-AC-00-1-M`, arma maledetta) se: Attacco 12, Acqua 4, Gelo 3, Fuoco 2, Vuoto 3 — Att 10 · Acqua 2, Gelo 1, Fuoco 1 · Vuoto 3 · domina Acqua, 3 elementi (forza divisa)
  - **Ramo Erba**
    - ⟶ **Lama del Discensore Selvaggia Pietosa** (`SPA-ER-00-1-B`, arma benedetta) se: Attacco 12, Erba 4, Vento 3, Sacro 3 — Att 9 · Erba 3, Vento 2 · Sacro 3 · domina Erba, 2 elementi
    - ⟶ **Lama del Discensore Selvaggia Dannata** (`SPA-ER-00-1-M`, arma maledetta) se: Attacco 12, Erba 4, Vento 3, Vuoto 3 — Att 9 · Erba 3, Vento 2 · Vuoto 3 · domina Erba, 2 elementi

### Linea 0 di Fuoco della spada, benedetta (`--albero SPA FU 0 B`)

- **Lama del Discensore Rovente Vigile** (`SPA-FU-00-1-B`, arma benedetta, liv. 1) — Att 10 · Res 9 · Vel 51 · Mag 4 · Fuoco 2, Gelo 1, Acqua 1 · Sacro 3 · anti-Bestia 2 · WHP 40 · slot 2 · 150 monete · piano 1 (evoluzione dell'arma base)
  - _L'arma con cui hai cominciato: ora, dove la stringi, il ferro e' caldo._
  - Scintilla: 6% di incendiare: 1 danni di Fuoco al secondo per 3 s
  - Eco del Discensore: 4% che il colpo si ripeta a meta' forza un attimo dopo
  - ⟶ evolve in Brando Ardente del Discensore Rovente Vigile se: Attacco 16, Fuoco 14, Sacro 6
  - ⟶ evolve in Brando Velenoso del Discensore Rovente Vigile se: Attacco 13, Fuoco 10, Erba 6, Gelo 5, Sacro 6
  - **Brando Ardente del Discensore Rovente Vigile** (`SPA-FU-00-2A-B`, arma benedetta, liv. 2, ramo A) — Att 17 · Res 16 · Vel 51 · Mag 7 · Fuoco 14 · Sacro 9 · anti-Bestia 3 · WHP 45 · slot 3 · 1020 monete · piano 8 (evoluzione dell'arma base)
    - _L'arma con cui hai cominciato: ora, dove la stringi, il ferro e' caldo. Il suo elemento e' piu' forte che in qualunque altra. Porta il segno della Fiamma Vigile._
    - Scottatura: 9% di incendiare: 2 danni di Fuoco al secondo per 4 s
    - Eco del Discensore: 6% che il colpo si ripeta a meta' forza un attimo dopo
    - Cuore di Fuoco: +10% danni di Fuoco
    - Grazia: (benedetta) ogni uccisione ti cura di 5 vita
    - ⟶ evolve in Ferro Ardente del Discensore Rovente Vigile se: Attacco 24, Fuoco 24, Sacro 17
    - **Ferro Ardente del Discensore Rovente Vigile** (`SPA-FU-00-3A-B`, arma benedetta, liv. 3, ramo A) — Att 24 · Res 22 · Vel 52 · Mag 10 · Fuoco 22 · Sacro 15 · anti-Bestia 3 · WHP 50 · slot 3 · 2820 monete · piano 16 (evoluzione dell'arma base)
      - _L'arma con cui hai cominciato: ora, dove la stringi, il ferro e' caldo. Il suo elemento e' piu' forte che in qualunque altra. Benedetta dal prete di Soglia._
      - Ustione: 11% di incendiare: 4 danni di Fuoco al secondo per 4 s
      - Eco del Discensore: 9% che il colpo si ripeta a meta' forza un attimo dopo
      - Cuore di Fuoco: +13% danni di Fuoco
      - Grazia: (benedetta) ogni uccisione ti cura di 7 vita
      - ⟶ evolve in Gladio Crudele del Discensore Rovente Vigile se: Attacco 32, Velocita' 57, Fuoco 34, Sacro 25
      - ⟶ evolve in Gladio Ferreo del Discensore Rovente Vigile se: Attacco 27, Resistenza 28, Fuoco 34, Sacro 25
      - **Gladio Crudele del Discensore Rovente Vigile** (`SPA-FU-00-4AA-B`, arma benedetta, liv. 4, ramo AA) — Att 33 · Res 29 · Vel 55 · Mag 13 · Fuoco 27 · Sacro 20 · anti-Bestia 4 · WHP 55 · slot 4 · 5490 monete · piano 24 (evoluzione dell'arma base)
        - _L'arma con cui hai cominciato: ora, dove la stringi, il ferro e' caldo. Cerca il punto debole da sola. Benedetta dal prete di Soglia._
        - Vampata: 14% di incendiare: 6 danni di Fuoco al secondo per 5 s
        - Eco del Discensore: 11% che il colpo si ripeta a meta' forza un attimo dopo
        - Cuore di Fuoco: +16% danni di Fuoco
        - Punto Debole: +6% probabilita' di critico; i critici fanno x1.6
        - Grazia: (benedetta) ogni uccisione ti cura di 9 vita
        - Voto: (benedetta) -10% danni di Vuoto subiti; +10% danni a chi porta il Vuoto
      - **Gladio Ferreo del Discensore Rovente Vigile** (`SPA-FU-00-4AB-B`, arma benedetta, liv. 4, ramo AB) — Att 30 · Res 39 · Vel 53 · Mag 13 · Fuoco 27 · Sacro 20 · anti-Bestia 4 · WHP 69 · slot 4 · 5490 monete · piano 24 (evoluzione dell'arma base)
        - _L'arma con cui hai cominciato: ora, dove la stringi, il ferro e' caldo. Non si piega e non si spezza. Porta il segno della Fiamma Vigile._
        - Vampata: 14% di incendiare: 6 danni di Fuoco al secondo per 5 s
        - Eco del Discensore: 11% che il colpo si ripeta a meta' forza un attimo dopo
        - Cuore di Fuoco: +16% danni di Fuoco
        - Spine di Ferro: si consuma il 17% piu' piano; chi ti colpisce in mischia prende il 6% dei danni (spine)
        - Grazia: (benedetta) ogni uccisione ti cura di 9 vita
        - Voto: (benedetta) -10% danni di Vuoto subiti; +10% danni a chi porta il Vuoto
  - **Brando Velenoso del Discensore Rovente Vigile** (`SPA-FU-00-2B-B`, arma benedetta, liv. 2, ramo B) — Att 17 · Res 16 · Vel 51 · Mag 7 · Fuoco 5, Erba 3, Gelo 3 · Sacro 9 · anti-Bestia 3 · WHP 45 · slot 3 · 1020 monete · piano 8 (evoluzione dell'arma base)
    - _L'arma con cui hai cominciato: ora, dove la stringi, il ferro e' caldo. Il taglio e' piccolo. Il resto lo fa il veleno. Calda come una candela accesa._
    - Scottatura: 9% di incendiare: 2 danni di Fuoco al secondo per 4 s
    - Eco del Discensore: 6% che il colpo si ripeta a meta' forza un attimo dopo
    - Veleno: 12% di avvelenare: 2 danni al secondo per 5 s
    - Grazia: (benedetta) ogni uccisione ti cura di 5 vita
    - ⟶ evolve in Ferro Velenoso del Discensore Rovente Vigile se: Attacco 24, Fuoco 15, Erba 10, Gelo 9, Sacro 17
    - **Ferro Velenoso del Discensore Rovente Vigile** (`SPA-FU-00-3B-B`, arma benedetta, liv. 3, ramo B) — Att 23 · Res 22 · Vel 52 · Mag 10 · Fuoco 7, Erba 5, Gelo 4 · Sacro 15 · anti-Bestia 3 · WHP 50 · slot 3 · 2820 monete · piano 16 (evoluzione dell'arma base)
      - _L'arma con cui hai cominciato: ora, dove la stringi, il ferro e' caldo. Il taglio e' piccolo. Il resto lo fa il veleno. Al suo passaggio i cani smettono di abbaiare._
      - Ustione: 11% di incendiare: 4 danni di Fuoco al secondo per 4 s
      - Eco del Discensore: 9% che il colpo si ripeta a meta' forza un attimo dopo
      - Veleno: 16% di avvelenare: 3 danni al secondo per 5 s
      - Grazia: (benedetta) ogni uccisione ti cura di 7 vita
      - ⟶ evolve in Gladio Ardente del Discensore Rovente Vigile se: Attacco 31, Fuoco 23, Sacro 25
      - ⟶ evolve in Gladio Sapiente del Discensore Rovente Vigile se: Attacco 26, Magia 16, Fuoco 19, Erba 13, Gelo 11, Sacro 25
      - **Gladio Ardente del Discensore Rovente Vigile** (`SPA-FU-00-4BA-B`, arma benedetta, liv. 4, ramo BA) — Att 31 · Res 29 · Vel 53 · Mag 13 · Fuoco 31 · Sacro 20 · anti-Bestia 4 · WHP 55 · slot 4 · 5490 monete · piano 24 (evoluzione dell'arma base)
        - _L'arma con cui hai cominciato: ora, dove la stringi, il ferro e' caldo. Il suo elemento e' piu' forte che in qualunque altra. Benedetta dal prete di Soglia._
        - Vampata: 14% di incendiare: 6 danni di Fuoco al secondo per 5 s
        - Eco del Discensore: 11% che il colpo si ripeta a meta' forza un attimo dopo
        - Veleno: 19% di avvelenare: 5 danni al secondo per 5 s
        - Anima di Fuoco: +11% danni di Fuoco
        - Grazia: (benedetta) ogni uccisione ti cura di 9 vita
        - Voto: (benedetta) -10% danni di Vuoto subiti; +10% danni a chi porta il Vuoto
      - **Gladio Sapiente del Discensore Rovente Vigile** (`SPA-FU-00-4BB-B`, arma benedetta, liv. 4, ramo BB) — Att 30 · Res 29 · Vel 53 · Mag 15 · Fuoco 10, Erba 7, Gelo 6 · Sacro 20 · anti-Bestia 4 · WHP 55 · slot 4 · 5490 monete · piano 24 (evoluzione dell'arma base)
        - _L'arma con cui hai cominciato: ora, dove la stringi, il ferro e' caldo. Impara da ogni nemico che uccide. Benedetta dal prete di Soglia._
        - Vampata: 14% di incendiare: 6 danni di Fuoco al secondo per 5 s
        - Eco del Discensore: 11% che il colpo si ripeta a meta' forza un attimo dopo
        - Veleno: 19% di avvelenare: 5 danni al secondo per 5 s
        - Apprendistato: +17% ABS dalle uccisioni
        - Grazia: (benedetta) ogni uccisione ti cura di 9 vita
        - Voto: (benedetta) -10% danni di Vuoto subiti; +10% danni a chi porta il Vuoto

## Tre alberi completi (dal generatore)

### 1. Spada di Fuoco, linea 1, benedetta (profilo: Fuoco + Gelo; il ramo A torna a solo Fuoco, il ramo B tiene il Gelo)
- **Spada della Brace Votiva** (`SPA-FU-01-1-B`, arma benedetta, liv. 1) — Att 11 · Res 9 · Vel 52 · Mag 5 · Fuoco 3, Gelo 2 · Sacro 3 · anti-Bestia 2 · WHP 40 · slot 2 · 200 monete · piano 1 (negozio di Soglia)
  - _Resta calda anche nell'acqua._
  - Scintilla: 6% di incendiare: 1 danni di Fuoco al secondo per 3 s
  - Memoria della Brace: si consuma il 10% piu' piano (WHP)
  - ⟶ evolve in Brando Rovente della Brace Votiva se: Attacco 17, Fuoco 15, Sacro 6
  - ⟶ evolve in Brando Tenace della Brace Votiva se: Attacco 14, Resistenza 15, Fuoco 11, Gelo 7, Sacro 6
  - **Brando Rovente della Brace Votiva** (`SPA-FU-01-2A-B`, arma benedetta, liv. 2, ramo A) — Att 19 · Res 14 · Vel 53 · Mag 7 · Fuoco 15 · Sacro 10 · anti-Bestia 3 · WHP 45 · slot 3 · 1240 monete · piano 9 (forzieri rari)
    - _Resta calda anche nell'acqua. Il suo elemento e' piu' forte che in qualunque altra. Al suo passaggio i cani smettono di abbaiare._
    - Scottatura: 9% di incendiare: 3 danni di Fuoco al secondo per 4 s
    - Memoria della Brace: si consuma il 17% piu' piano (WHP)
    - Cuore di Fuoco: +10% danni di Fuoco
    - Grazia: (benedetta) ogni uccisione ti cura di 5 vita
    - ⟶ evolve in Ferro Rovente della Brace Votiva se: Attacco 26, Fuoco 25, Sacro 18
    - **Ferro Rovente della Brace Votiva** (`SPA-FU-01-3A-B`, arma benedetta, liv. 3, ramo A) — Att 26 · Res 20 · Vel 54 · Mag 10 · Fuoco 23 · Sacro 15 · anti-Bestia 3 · WHP 50 · slot 3 · 3140 monete · piano 17 (forzieri rari)
      - _Resta calda anche nell'acqua. Il suo elemento e' piu' forte che in qualunque altra. Calda come una candela accesa._
      - Ustione: 12% di incendiare: 4 danni di Fuoco al secondo per 4 s
      - Memoria della Brace: si consuma il 25% piu' piano (WHP)
      - Cuore di Fuoco: +13% danni di Fuoco
      - Grazia: (benedetta) ogni uccisione ti cura di 7 vita
      - ⟶ evolve in Gladio Tremendo della Brace Votiva se: Attacco 35, Resistenza 26, Fuoco 35, Sacro 25
      - ⟶ evolve in Gladio Instancabile della Brace Votiva se: Attacco 29, Resistenza 26, Fuoco 35, Sacro 25
      - **Gladio Tremendo della Brace Votiva** (`SPA-FU-01-4AA-B`, arma benedetta, liv. 4, ramo AA) — Att 37 · Res 27 · Vel 49 · Mag 13 · Fuoco 27 · Sacro 20 · anti-Bestia 4 · WHP 55 · slot 4 · 5920 monete · piano 25 (solo evoluzione)
        - _Resta calda anche nell'acqua. Chi la prende in pieno non si rialza in fretta. Benedetta dal prete di Soglia._
        - Vampata: 14% di incendiare: 6 danni di Fuoco al secondo per 5 s
        - Memoria della Brace: si consuma il 32% piu' piano (WHP)
        - Cuore di Fuoco: +16% danni di Fuoco
        - Frana: +13% barcollamento: i nemici si fermano piu' spesso
        - Grazia: (benedetta) ogni uccisione ti cura di 9 vita
        - Voto: (benedetta) -10% danni di Vuoto subiti; +10% danni a chi porta il Vuoto
      - **Gladio Instancabile della Brace Votiva** (`SPA-FU-01-4AB-B`, arma benedetta, liv. 4, ramo AB) — Att 32 · Res 28 · Vel 55 · Mag 13 · Fuoco 27 · Sacro 20 · anti-Bestia 4 · WHP 55 · slot 4 · 5920 monete · piano 25 (solo evoluzione)
        - _Resta calda anche nell'acqua. Ti ridà il fiato che toglie agli altri. Calda come una candela accesa._
        - Vampata: 14% di incendiare: 6 danni di Fuoco al secondo per 5 s
        - Memoria della Brace: si consuma il 32% piu' piano (WHP)
        - Cuore di Fuoco: +16% danni di Fuoco
        - Secondo Respiro: assorbe il 2.7% dei danni inflitti come vigore (stamina)
        - Grazia: (benedetta) ogni uccisione ti cura di 9 vita
        - Voto: (benedetta) -10% danni di Vuoto subiti; +10% danni a chi porta il Vuoto
  - **Brando Tenace della Brace Votiva** (`SPA-FU-01-2B-B`, arma benedetta, liv. 2, ramo B) — Att 18 · Res 17 · Vel 53 · Mag 7 · Fuoco 7, Gelo 4 · Sacro 10 · anti-Bestia 3 · WHP 52 · slot 3 · 1240 monete · piano 9 (forzieri rari)
    - _Resta calda anche nell'acqua. Ti tiene in piedi quando dovresti cadere. Benedetta dal prete di Soglia._
    - Scottatura: 9% di incendiare: 3 danni di Fuoco al secondo per 4 s
    - Memoria della Brace: si consuma il 17% piu' piano (WHP)
    - Tenacia: rigenera 1 vita ogni 5 s
    - Grazia: (benedetta) ogni uccisione ti cura di 5 vita
    - ⟶ evolve in Ferro Tenace della Brace Votiva se: Attacco 25, Fuoco 17, Gelo 11, Sacro 18
    - **Ferro Tenace della Brace Votiva** (`SPA-FU-01-3B-B`, arma benedetta, liv. 3, ramo B) — Att 24 · Res 23 · Vel 54 · Mag 10 · Fuoco 10, Gelo 7 · Sacro 15 · anti-Bestia 3 · WHP 57 · slot 3 · 3140 monete · piano 17 (forzieri rari)
      - _Resta calda anche nell'acqua. Ti tiene in piedi quando dovresti cadere. Calda come una candela accesa._
      - Ustione: 12% di incendiare: 4 danni di Fuoco al secondo per 4 s
      - Memoria della Brace: si consuma il 25% piu' piano (WHP)
      - Tenacia: rigenera 3 vita ogni 5 s
      - Grazia: (benedetta) ogni uccisione ti cura di 7 vita
      - ⟶ evolve in Gladio Rovente della Brace Votiva se: Attacco 32, Fuoco 26, Sacro 25
      - ⟶ evolve in Gladio Cacciatore della Brace Votiva se: Attacco 27, Fuoco 22, Sacro 25, anti-Bestia 21
      - **Gladio Rovente della Brace Votiva** (`SPA-FU-01-4BA-B`, arma benedetta, liv. 4, ramo BA) — Att 33 · Res 28 · Vel 55 · Mag 13 · Fuoco 32 · Sacro 20 · anti-Bestia 4 · WHP 59 · slot 4 · 5920 monete · piano 25 (solo evoluzione)
        - _Resta calda anche nell'acqua. Il suo elemento e' piu' forte che in qualunque altra. Calda come una candela accesa._
        - Vampata: 14% di incendiare: 6 danni di Fuoco al secondo per 5 s
        - Memoria della Brace: si consuma il 32% piu' piano (WHP)
        - Tenacia: rigenera 4 vita ogni 5 s
        - Anima di Fuoco: +11% danni di Fuoco
        - Grazia: (benedetta) ogni uccisione ti cura di 9 vita
        - Voto: (benedetta) -10% danni di Vuoto subiti; +10% danni a chi porta il Vuoto
      - **Gladio Cacciatore della Brace Votiva** (`SPA-FU-01-4BB-B`, arma benedetta, liv. 4, ramo BB) — Att 31 · Res 28 · Vel 55 · Mag 13 · Fuoco 23 · Sacro 20 · anti-Bestia 36 · WHP 59 · slot 4 · 5920 monete · piano 25 (solo evoluzione)
        - _Resta calda anche nell'acqua. Le bestie la fiutano e scappano. Calda come una candela accesa._
        - Vampata: 14% di incendiare: 6 danni di Fuoco al secondo per 5 s
        - Memoria della Brace: si consuma il 32% piu' piano (WHP)
        - Tenacia: rigenera 4 vita ogni 5 s
        - Battuta delle Bestie: +17% danni contro le bestie
        - Grazia: (benedetta) ogni uccisione ti cura di 9 vita
        - Voto: (benedetta) -10% danni di Vuoto subiti; +10% danni a chi porta il Vuoto

### 2. Arco di Vento, linea 4, maledetta (arco: niente parry, +15% rotolate, +10% corsa)
- **Arco del Libeccio Marcio** (`ARC-VE-04-1-M`, arma maledetta, liv. 1) — Att 29 · Res 21 · Vel 55 · Mag 10 · Vento 15 · Vuoto 3 · anti-Spirito 4 · WHP 46 · slot 2 · 3790 monete · piano 18 (avamposto 20,5)
  - _Sa di sale e di naufragi. Il pentacolo l'ha inghiottita e risputata nera._
  - Spinta: 8% di respingere il nemico di 2.5 m e sbilanciarlo per 1 s
  - Sete del Libeccio: ogni uccisione ti toglie 3 di sete
  - ⟶ evolve in Corno Crudele del Libeccio Marcio se: Attacco 38, Velocita' 60, Vento 23, Vuoto 6
  - ⟶ evolve in Corno Scacciaspiriti del Libeccio Marcio se: Attacco 32, Vento 23, Acqua 5, Vuoto 6, anti-Spirito 14
  - **Corno Crudele del Libeccio Marcio** (`ARC-VE-04-2A-M`, arma maledetta, liv. 2, ramo A) — Att 38 · Res 26 · Vel 58 · Mag 13 · Vento 21 · Vuoto 13 · anti-Spirito 4 · WHP 51 · slot 3 · 6520 monete · piano 26 (forzieri rari)
    - _Sa di sale e di naufragi. Cerca il punto debole da sola. Sull'impugnatura c'e' l'impronta di una mano piccola._
    - Folata: 11% di respingere il nemico di 2.7 m e sbilanciarlo per 1 s
    - Sete del Libeccio: ogni uccisione ti toglie 4 di sete
    - Occhio Crudele: +6% probabilita' di critico; i critici fanno x1.5
    - Fame: (maledetta) +8% danni, ma ogni uccisione fa salire la disperazione di 2
    - ⟶ evolve in Falco Crudele del Libeccio Marcio se: Attacco 49, Vento 31, Vuoto 21
    - **Falco Crudele del Libeccio Marcio** (`ARC-VE-04-3A-M`, arma maledetta, liv. 3, ramo A) — Att 46 · Res 31 · Vel 59 · Mag 15 · Vento 28 · Vuoto 19 · anti-Spirito 5 · WHP 56 · slot 3 · 10110 monete · piano 34 (forzieri rari)
      - _Sa di sale e di naufragi. Cerca il punto debole da sola. Sull'impugnatura c'e' l'impronta di una mano piccola._
      - Raffica: 14% di respingere il nemico di 2.9 m e sbilanciarlo per 2 s
      - Sete del Libeccio: ogni uccisione ti toglie 6 di sete
      - Occhio Crudele: +7% probabilita' di critico; i critici fanno x1.6
      - Fame: (maledetta) +10% danni, ma ogni uccisione fa salire la disperazione di 2
      - ⟶ evolve in Arpa Lacerante del Libeccio Marcio se: Attacco 59, Vento 40, Vuoto 29
      - ⟶ evolve in Arpa Cacciatrice del Libeccio Marcio se: Attacco 51, Vento 40, Vuoto 29, anti-Bestia 18
      - **Arpa Lacerante del Libeccio Marcio** (`ARC-VE-04-4AA-M`, arma maledetta, liv. 4, ramo AA) — Att 56 · Res 36 · Vel 58 · Mag 17 · Vento 34 · Vuoto 24 · anti-Spirito 6 · WHP 60 · slot 4 · 14620 monete · piano 42 (solo evoluzione)
        - _Sa di sale e di naufragi. Le ferite che apre non si chiudono. Di notte sussurra._
        - Turbine: 16% di respingere il nemico di 3.1 m e sbilanciarlo per 2 s
        - Sete del Libeccio: ogni uccisione ti toglie 7 di sete
        - Occhio Crudele: +9% probabilita' di critico; i critici fanno x1.7
        - Emorragia: 12% di far sanguinare: 8 danni al secondo per 4 s
        - Fame: (maledetta) +11% danni, ma ogni uccisione fa salire la disperazione di 2
        - Patto di Sangue: (maledetta) sotto meta' vita +14% danni di Vuoto e il 14% delle uccisioni ti ridà mana
      - **Arpa Cacciatrice del Libeccio Marcio** (`ARC-VE-04-4AB-M`, arma maledetta, liv. 4, ramo AB) — Att 51 · Res 36 · Vel 58 · Mag 17 · Vento 34 · Vuoto 24 · anti-Spirito 6, anti-Bestia 38 · WHP 60 · slot 4 · 14620 monete · piano 42 (solo evoluzione)
        - _Sa di sale e di naufragi. Le bestie la fiutano e scappano. Pesa di piu' quando hai paura._
        - Turbine: 16% di respingere il nemico di 3.1 m e sbilanciarlo per 2 s
        - Sete del Libeccio: ogni uccisione ti toglie 7 di sete
        - Occhio Crudele: +9% probabilita' di critico; i critici fanno x1.7
        - Battuta delle Bestie: +18% danni contro le bestie
        - Fame: (maledetta) +11% danni, ma ogni uccisione fa salire la disperazione di 2
        - Patto di Sangue: (maledetta) sotto meta' vita +14% danni di Vuoto e il 14% delle uccisioni ti ridà mana
  - **Corno Scacciaspiriti del Libeccio Marcio** (`ARC-VE-04-2B-M`, arma maledetta, liv. 2, ramo B) — Att 35 · Res 26 · Vel 56 · Mag 13 · Vento 13, Acqua 8 · Vuoto 13 · anti-Spirito 27 · WHP 51 · slot 3 · 6520 monete · piano 26 (forzieri rari)
    - _Sa di sale e di naufragi. Taglia anche quello che non ha corpo. Il pentacolo l'ha inghiottita e risputata nera._
    - Folata: 11% di respingere il nemico di 2.7 m e sbilanciarlo per 1 s
    - Sete del Libeccio: ogni uccisione ti toglie 4 di sete
    - Scongiuro degli Spiriti: +17% danni contro gli spiriti
    - Fame: (maledetta) +8% danni, ma ogni uccisione fa salire la disperazione di 2
    - ⟶ evolve in Falco Scacciaspiriti del Libeccio Marcio se: Attacco 46, Vento 23, Acqua 15, Vuoto 21
    - **Falco Scacciaspiriti del Libeccio Marcio** (`ARC-VE-04-3B-M`, arma maledetta, liv. 3, ramo B) — Att 42 · Res 31 · Vel 56 · Mag 15 · Vento 17, Acqua 11 · Vuoto 19 · anti-Spirito 35 · WHP 56 · slot 3 · 10110 monete · piano 34 (forzieri rari)
      - _Sa di sale e di naufragi. Taglia anche quello che non ha corpo. Pesa di piu' quando hai paura._
      - Raffica: 14% di respingere il nemico di 2.9 m e sbilanciarlo per 2 s
      - Sete del Libeccio: ogni uccisione ti toglie 6 di sete
      - Scongiuro degli Spiriti: +21% danni contro gli spiriti
      - Fame: (maledetta) +10% danni, ma ogni uccisione fa salire la disperazione di 2
      - ⟶ evolve in Arpa Crudele del Libeccio Marcio se: Attacco 54, Velocita' 61, Vento 29, Acqua 19, Vuoto 29
      - ⟶ evolve in Arpa Tenace del Libeccio Marcio se: Attacco 46, Resistenza 38, Vento 29, Acqua 19, Vuoto 29
      - **Arpa Crudele del Libeccio Marcio** (`ARC-VE-04-4BA-M`, arma maledetta, liv. 4, ramo BA) — Att 53 · Res 36 · Vel 59 · Mag 17 · Vento 21, Acqua 14 · Vuoto 24 · anti-Spirito 25 · WHP 60 · slot 4 · 14620 monete · piano 42 (solo evoluzione)
        - _Sa di sale e di naufragi. Cerca il punto debole da sola. Sull'impugnatura c'e' l'impronta di una mano piccola._
        - Turbine: 16% di respingere il nemico di 3.1 m e sbilanciarlo per 2 s
        - Sete del Libeccio: ogni uccisione ti toglie 7 di sete
        - Scongiuro degli Spiriti: +26% danni contro gli spiriti
        - Punto Debole: +6% probabilita' di critico; i critici fanno x1.6
        - Fame: (maledetta) +11% danni, ma ogni uccisione fa salire la disperazione di 2
        - Patto di Sangue: (maledetta) sotto meta' vita +14% danni di Vuoto e il 14% delle uccisioni ti ridà mana
      - **Arpa Tenace del Libeccio Marcio** (`ARC-VE-04-4BB-M`, arma maledetta, liv. 4, ramo BB) — Att 49 · Res 41 · Vel 57 · Mag 17 · Vento 21, Acqua 14 · Vuoto 24 · anti-Spirito 25 · WHP 69 · slot 4 · 14620 monete · piano 42 (solo evoluzione)
        - _Sa di sale e di naufragi. Ti tiene in piedi quando dovresti cadere. Il pentacolo l'ha inghiottita e risputata nera._
        - Turbine: 16% di respingere il nemico di 3.1 m e sbilanciarlo per 2 s
        - Sete del Libeccio: ogni uccisione ti toglie 7 di sete
        - Scongiuro degli Spiriti: +26% danni contro gli spiriti
        - Radici Profonde: rigenera 2 vita ogni 5 s
        - Ultimo Respiro: una volta per piano, un colpo mortale ti lascia a 17 vita
        - Fame: (maledetta) +11% danni, ma ogni uccisione fa salire la disperazione di 2
        - Patto di Sangue: (maledetta) sotto meta' vita +14% danni di Vuoto e il 14% delle uccisioni ti ridà mana

### 3. Scudo Sacro, linea 2, benedetto
- **Scudo del Cero Benedetto** (`SCU-SA-02-1-B`, scudo benedetto, liv. 1) — Att 5 · Res 25 · Vel 31 · Mag 5 · Sacro 6 · anti-NonMorto 2 · WHP 74 · slot 2 · 570 monete · piano 5 (negozio di Soglia)
  - parata 47%
  - _Porta il segno della Fiamma Vigile._
  - Scudo di Sacro: -14% danni di Sacro subiti; chi colpisce lo scudo prende 3 danni di Sacro
  - Lume del Cero: fa luce attorno a te nel buio (raggio 3 m)
  - ⟶ evolve in Brocchiero Radioso del Cero Benedetto se: Attacco 11, Sacro 19
  - ⟶ evolve in Brocchiero Ferreo del Cero Benedetto se: Attacco 8, Resistenza 31, Sacro 11
  - **Brocchiero Radioso del Cero Benedetto** (`SCU-SA-02-2A-B`, scudo benedetto, liv. 2, ramo A) — Att 8 · Res 36 · Vel 32 · Mag 7 · Sacro 17 · anti-NonMorto 3 · WHP 81 · slot 3 · 1780 monete · piano 13 (forzieri rari)
    - parata 50%
    - _Porta il segno della Fiamma Vigile. Il suo elemento e' piu' forte che in qualunque altra. Al suo passaggio i cani smettono di abbaiare._
    - Scudo di Sacro: -19% danni di Sacro subiti; chi colpisce lo scudo prende 4 danni di Sacro
    - Lume del Cero: fa luce attorno a te nel buio (raggio 4 m)
    - Cuore di Sacro: +11% resistenza a Sacro
    - Grazia: (benedetta) ogni uccisione ti cura di 6 vita
    - ⟶ evolve in Rotella Radiosa del Cero Benedetto se: Attacco 14, Sacro 29
    - **Rotella Radiosa del Cero Benedetto** (`SCU-SA-02-3A-B`, scudo benedetto, liv. 3, ramo A) — Att 10 · Res 47 · Vel 32 · Mag 9 · Sacro 25 · anti-NonMorto 4 · WHP 88 · slot 3 · 3640 monete · piano 21 (forzieri rari)
      - parata 54%
      - _Porta il segno della Fiamma Vigile. Il suo elemento e' piu' forte che in qualunque altra. Benedetta dal prete di Soglia._
      - Scudo di Sacro: -24% danni di Sacro subiti; chi colpisce lo scudo prende 5 danni di Sacro
      - Lume del Cero: fa luce attorno a te nel buio (raggio 6 m)
      - Cuore di Sacro: +14% resistenza a Sacro
      - Grazia: (benedetta) ogni uccisione ti cura di 8 vita
      - ⟶ evolve in Targa Tremenda del Cero Benedetto se: Attacco 16, Resistenza 57, Tuono 8, Gelo 7, Sacro 41
      - ⟶ evolve in Targa Ammazzadraghi del Cero Benedetto se: Attacco 13, Sacro 41, anti-Drago 18
      - **Targa Tremenda del Cero Benedetto** (`SCU-SA-02-4AA-B`, scudo benedetto, liv. 4, ramo AA) — Att 14 · Res 62 · Vel 30 · Mag 11 · Tuono 7, Gelo 6 · Sacro 21 · anti-NonMorto 4 · WHP 95 · slot 4 · 6190 monete · piano 29 (solo evoluzione)
        - parata 56%
        - _Porta il segno della Fiamma Vigile. Chi la prende in pieno non si rialza in fretta. Al suo passaggio i cani smettono di abbaiare._
        - Scudo di Sacro: -29% danni di Sacro subiti; chi colpisce lo scudo prende 7 danni di Sacro
        - Lume del Cero: fa luce attorno a te nel buio (raggio 7 m)
        - Cuore di Sacro: +16% resistenza a Sacro
        - Frana: la parata fa barcollare chi colpisce (+14%)
        - Grazia: (benedetta) ogni uccisione ti cura di 9 vita
        - Voto: (benedetta) -10% danni di Vuoto subiti; +10% danni a chi porta il Vuoto
      - **Targa Ammazzadraghi del Cero Benedetto** (`SCU-SA-02-4AB-B`, scudo benedetto, liv. 4, ramo AB) — Att 12 · Res 59 · Vel 33 · Mag 11 · Sacro 31 · anti-NonMorto 4, anti-Drago 33 · WHP 95 · slot 4 · 6190 monete · piano 29 (solo evoluzione)
        - parata 56%
        - _Porta il segno della Fiamma Vigile. I draghi giovani la temono per istinto. Benedetta dal prete di Soglia._
        - Scudo di Sacro: -29% danni di Sacro subiti; chi colpisce lo scudo prende 7 danni di Sacro
        - Lume del Cero: fa luce attorno a te nel buio (raggio 7 m)
        - Cuore di Sacro: +16% resistenza a Sacro
        - Caduta del Drago: -17% danni subiti da i draghi
        - Grazia: (benedetta) ogni uccisione ti cura di 9 vita
        - Voto: (benedetta) -10% danni di Vuoto subiti; +10% danni a chi porta il Vuoto
  - **Brocchiero Ferreo del Cero Benedetto** (`SCU-SA-02-2B-B`, scudo benedetto, liv. 2, ramo B) — Att 7 · Res 49 · Vel 32 · Mag 7 · Sacro 14 · anti-NonMorto 3 · WHP 105 · slot 3 · 1780 monete · piano 13 (forzieri rari)
    - parata 57%
    - _Porta il segno della Fiamma Vigile. Non si piega e non si spezza. Calda come una candela accesa._
    - Scudo di Sacro: -19% danni di Sacro subiti; chi colpisce lo scudo prende 4 danni di Sacro
    - Lume del Cero: fa luce attorno a te nel buio (raggio 4 m)
    - Tempra: +16% parata; spine 5%
    - Grazia: (benedetta) ogni uccisione ti cura di 6 vita
    - ⟶ evolve in Rotella Ferrea del Cero Benedetto se: Attacco 13, Sacro 26
    - **Rotella Ferrea del Cero Benedetto** (`SCU-SA-02-3B-B`, scudo benedetto, liv. 3, ramo B) — Att 10 · Res 64 · Vel 32 · Mag 9 · Sacro 21 · anti-NonMorto 4 · WHP 114 · slot 3 · 3640 monete · piano 21 (forzieri rari)
      - parata 62%
      - _Porta il segno della Fiamma Vigile. Non si piega e non si spezza. Calda come una candela accesa._
      - Scudo di Sacro: -24% danni di Sacro subiti; chi colpisce lo scudo prende 5 danni di Sacro
      - Lume del Cero: fa luce attorno a te nel buio (raggio 6 m)
      - Tempra: +20% parata; spine 7%
      - Grazia: (benedetta) ogni uccisione ti cura di 8 vita
      - ⟶ evolve in Targa Affamata del Cero Benedetto se: Attacco 16, Sacro 37
      - ⟶ evolve in Targa Esorcista del Cero Benedetto se: Attacco 13, Sacro 37, anti-Demone 18
      - **Targa Affamata del Cero Benedetto** (`SCU-SA-02-4BA-B`, scudo benedetto, liv. 4, ramo BA) — Att 15 · Res 68 · Vel 30 · Mag 11 · Sacro 28 · anti-NonMorto 4 · WHP 108 · slot 4 · 6190 monete · piano 29 (solo evoluzione)
        - parata 65%
        - _Porta il segno della Fiamma Vigile. Ha fame, e non di pane. Calda come una candela accesa._
        - Scudo di Sacro: -29% danni di Sacro subiti; chi colpisce lo scudo prende 7 danni di Sacro
        - Lume del Cero: fa luce attorno a te nel buio (raggio 7 m)
        - Tempra: +25% parata; spine 8%
        - Furia: +9% danni della carica di scudo
        - Grazia: (benedetta) ogni uccisione ti cura di 9 vita
        - Voto: (benedetta) -10% danni di Vuoto subiti; +10% danni a chi porta il Vuoto
      - **Targa Esorcista del Cero Benedetto** (`SCU-SA-02-4BB-B`, scudo benedetto, liv. 4, ramo BB) — Att 12 · Res 68 · Vel 33 · Mag 11 · Sacro 28 · anti-NonMorto 4, anti-Demone 33 · WHP 108 · slot 4 · 6190 monete · piano 29 (solo evoluzione)
        - parata 65%
        - _Porta il segno della Fiamma Vigile. I demoni ne pronunciano il nome a bassa voce. Porta il segno della Fiamma Vigile._
        - Scudo di Sacro: -29% danni di Sacro subiti; chi colpisce lo scudo prende 7 danni di Sacro
        - Lume del Cero: fa luce attorno a te nel buio (raggio 7 m)
        - Tempra: +25% parata; spine 8%
        - Bando dei Demoni: -17% danni subiti da i demoni
        - Grazia: (benedetta) ogni uccisione ti cura di 9 vita
        - Voto: (benedetta) -10% danni di Vuoto subiti; +10% danni a chi porta il Vuoto

---

## Come collegarlo al codice (per la sessione principale)

Niente di questo è fatto: `Source\` non è stato toccato.

### Dati
- Copiare `armi.json` in `Content\Dati\armi.json` e aggiungere in `Config\DefaultGame.ini` `+DirectoriesToAlwaysStageAsUFS=(Path="Dati")` (Content_Raw non viene impacchettato).
- Caricarlo **una volta** (FFileHelper::LoadFileToString + FJsonSerializer, ~13 MB: 1–2 s, meglio su un thread o alla prima apertura del menu) e costruire `TMap<FString,int32>` per **id** e per **nome**. Oggi `FGolaGear::Arma(Nome)` scorre l'array: con 22.000 voci serve la mappa.
- Struttura del json: `armi_base[]`, `armi[]`, `scudi[]`; ogni forma ha `id, tipo, el, linea, liv, ramo, padre, arch[], pe, piano, dove, whp, slot, prezzo, v{att,res,vel,mag,el{},anti{}}, natv, dom, prof{elemento: quota}, pel, ab[], B{id,etichetta,nome,desc,ab[],rami[]}, M{…}`; gli scudi hanno anche `parata`. Le armi base hanno `etichetta: "arma base"` e `rami[]` con anche `ramo` (elemento), `natura`, `etichetta`. Un ramo è `{verso: id versione, soglie: {att,res,vel,mag,el{},anti{}}}`. I testi delle abilità sono modelli in `abilita` (`{p}` probabilità, `{v}` valore, `{d}` durata, `{b}` bersaglio, `{e}` elemento).
- Le 15 armi base hanno **gli stessi nomi** delle armi iniziali di oggi (Lama del Discensore, Spadone di Cava, …): i salvataggi le ritrovano. Le evolute di oggi (Lama di Brace, Fiamma Nera, …), la Lama dello Stagno e la Spada Reale di Ardovan conviene tenerle nel codice come **armi uniche** fuori dal catalogo.

### `GolaGear.h / .cpp`
- `FGolaArmaValori::Anti[6]` → `Anti[8]` (aggiungere **Padrone** = 6 e **Scheletro** = 7) e i cicli `for (i < 6)` → costante `GOLA_NANTI`. Verificare che i salvataggi vecchi (array fisso di 6) si carichino (la serializzazione per tag dovrebbe lasciare a 0 i due nuovi).
- `FGolaArmaDef`: aggiungere `Id`, `Natura` (int8: +1 benedetta, −1 maledetta, 0 base), `Elem`, `Linea`, `Livello`, `Ramo`, `PianoMin`, `Dove`, `bVendibile`, `bScudo`, `Parata`, `TArray<FGolaArmaAbil> Abilita` (nuova struct: `FName Tipo; FString Nome; float P, V, D; FString Bers; int8 Elem`). Riempire `Base.Elem[Sacro o Vuoto] = natv` secondo la versione; `Base.Abil` con i bit esistenti quando l'abilità ha un equivalente (`gola` nel json: Critico, AssorbiVita, AssorbiMagia, Furto, Veleno, Spine, AbsSu, Rigenerazione, UltimoRespiro).
- `FGolaArma`: aggiungere `int8 Natura` (0 = incerta fino alla prima evoluzione). `Evolvi()` la fissa. `Incastona()` rifiuta un accessorio che farebbe cambiare segno a Sacro−Vuoto quando la natura è fissata. Finché è incerta, se una pietra ribalta il segno, `Def` passa all'altra versione della stessa forma (`…-B` ↔ `…-M`).
- `FGolaGear::Inverti(FGolaArma&)` (prete / Mercato Nero): scambia `Elem[4]` e `Elem[5]` (Sacro +20 → Vuoto +20), `Natura *= -1`, `Def` = id specchiato.
- `EvoluzioniPronte` / `ProgressoRamo` / `Evolvi` vanno bene così (le soglie hanno la stessa forma di `FGolaRamo`), purché leggano i rami **della versione** corrente.
- `Danno()`: usare `Anti[Padrone]` se il bersaglio è un padrone, `Anti[Scheletro]` se è uno scheletro (serve un flag su `AGolaFoe`, es. `bScheletro`, oltre alla famiglia NonMorto). Le abilità nuove (ustione, congelamento, catena, raffica, purificazione, disperazione, annegamento, radici, sanguinamento, barcollamento, vampirismo di vigore, eco, presagio, collera, ultimo taglio, passo, guardia, fortuna, memoria, carica, sete, fiato, lume, grazia, voto, fame, patto) vanno agganciate dove si applica il colpo (`GolaCharacter`) — controllare prima cosa esiste già nelle modalità (`GolaModi`).

### Negozi (`GolaShops`) e bottino
- Livello 1 nei negozi secondo `dove`: linee 1–3 a Soglia, 4–5 all'avamposto 20,5, 6–7 al 40,5, 8 al 60,5, 9 all'80,5; linea 10 solo forzieri e padroni. Mostrare solo le linee con `piano` ≤ piano più profondo raggiunto.
- Forzieri: livello 1 dal `piano`; livello 2–3 rari dal loro `piano`; livello 4 mai (solo evoluzione).
- Mai in vendita le armi base (`vendibile: false`), né comprate né vendute; prezzo di vendita 50%; medico del dungeon ×5 / ×0,5.

### Menu armi (`GolaHUD`)
- Etichetta della versione (campo `etichetta`: "**arma benedetta**" / "**arma maledetta**" / "**reliquia maledetta**" / "**reliquia benedetta**"; e "natura incerta" al livello 1) accanto al nome, anche in inventario e negozi. Nella pagina dell'arma mostrare anche l'elemento dominante (`dom`) e il profilo (`prof`).
- Arma base: la pagina dell'albero mostra gli **8 rami** (uno per elemento) con le barre delle soglie: si illumina quello dell'elemento che il giocatore sta caricando con le gemme.
- Pagina dell'albero: il ramo o i due rami possibili con le barre di `ProgressoRamo` per ogni soglia, e il nome della forma successiva; elenco abilità con i testi dei modelli. Riferimento grafico: `Docs\RIFERIMENTO_MENU_NEGOZIO.md`.

### Salvataggio (`GolaSave`)
- `FGolaArma.Def` dovrebbe salvare l'**id** della versione invece del nome (il nome può cambiare se si rigenera il catalogo). Aggiungere `Natura`. Migrazione: un `Def` che non è un id si cerca per nome.
