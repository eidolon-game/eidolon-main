# Bosco Rovesciato (piani 11-20) — il bioma dei funghi (15 nov, richieste di Brendon)

Riferimenti: le sue immagini del 15 nov (funghi-torre con ponti di corda e locanda; funghi capovolti azzurri e viola neon sopra le nuvole; foresta rovesciata).

## Piani 11-15: FUNGHI ERETTI
- Funghi-torre giganti (gambo 3-6 m di diametro, cappello 15-30 m) con **cappelli bioluminescenti** ciano/rosa/viola (lamelle che brillano sotto).
- **Piattaforme** attorno ai gambi, **scale a spirale** che salgono, **ponti di corda** tra un fungo e l'altro: un secondo livello percorribile sopra il pavimento.
- La **locanda-fungo** (un rifugio: si dorme e si salva, un oste esule), cascate e ruscelli tra le radici.
- Funghetti luminosi a terra come lampade naturali.

## Piani 16-20: FUNGHI CAPOVOLTI
- Masse di roccia sospese in alto; da lì pendono gambi lunghissimi che finiscono in **cappelli capovolti**: la faccia piatta guarda in alto ed è coperta di **lamelle neon azzurre e viola** (pedane).
- **Passerelle di legno a zig-zag** e corde tra i cappelli; sotto, nuvole e vuoto (gli affacci).
- Si gioca su due livelli: il suolo dell'anello e la rete dei cappelli.
- La discesa al piano dopo è di cappello in cappello (già fatta: `GolaFunghi.cpp`), con le **correnti ascensionali** per passare i vuoti e il **rampino** per le aree segrete.

## Nemici che hanno senso lì (senza bug)
Regola: nessun nemico deve dipendere dal navmesh sopra il vuoto. Chi vola vola in uno spazio libero e controllato; chi cammina resta sulle zone calpestabili.
| Nemico | Cosa fa | Perché non dà problemi |
|---|---|---|
| **Sporifero** (medusa di spore) | galleggia a 3-6 m, scende a mezz'aria e soffia una nube velenosa; colpito dal fuoco esplode | vola sempre sopra il terreno (quota del suolo + margine, controllata con raggi), resta entro 15 m dal suo posto; se si incastra torna al suo posto |
| **Appeso** (ragno-pipistrello) | dorme appeso sotto i cappelli; quando passi sotto ti cade addosso, poi combatte a terra | si attiva solo sopra caselle calpestabili: cade dove può camminare |
| **Micelide** (fungo vivo) | finto fungo luminoso; si sveglia vicino a te, lancia spore che fanno nascere funghetti nemici | non si muove: niente percorsi |
| **Tessitrice** (Jorogumo, già c'è) | tira ragnatele che rallentano; sulle passerelle ti può far scivolare verso il bordo (mai oltre) | resta sul calpestabile |
| Nei piani 16-20 gli **Spiritelli di Leshy** volano tra i cappelli invece di camminare | | stesse regole dello Sporifero |

## Il padrone del piano 20 vola: la CHIMERA DAI TRE CUORI
- La sua parte di drago ha le ali: **prima fase a terra**; a metà vita **si alza in volo** e gira sopra l'arena a 6-10 m, sputa fuoco e spore, poi **picchiata** annunciata (ombra a terra + ruggito 1 s prima).
- **Atterra** ogni tanto stremata: lì è vulnerabile.
- Il **rampino si aggancia alla Chimera in volo**: la tiri giù, cade e barcolla (così il rampino conta anche in combattimento).
- Le **correnti ascensionali** dell'arena ti portano alla sua quota per colpirla in aria.
- Volo sicuro: resta sempre dentro il cilindro dell'arena, quota tra suolo + 500 e + 1100, mai dentro i muri (raggi di controllo); se qualcosa va storto atterra al centro.

## Ordine di lavoro
1. Rampino e trappole (fatti, da provare) + discesa dei funghi.
2. Funghi capovolti neon nei piani 16-20 (materiale lamelle neon, rocce sospese, passerelle).
3. Chimera che vola (piano 20) + rampino che la tira giù.
4. Nemici dei funghi (Sporifero, Appeso, Micelide).
5. Funghi eretti con ponti e la locanda nei piani 11-15.
