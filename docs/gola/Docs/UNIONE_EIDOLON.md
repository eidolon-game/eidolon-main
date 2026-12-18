# EIDOLON — La Gola: l'unione dei due giochi

Deciso da Brendon il 17 dicembre 2026: **la base è La Gola, il lavoro di Simone (Eidolon) ci si aggiunge sopra.**
Il nome è scelto da Claude su delega di Brendon e si può cambiare.
Differisce da D011 §1 (che teneva Eidolon come base): Simone deve esserne informato.

## Chi porta cosa

| Parte | Da | Stato |
|---|---|---|
| Città Soglia, combattimento, armi, mostri, padroni, menu, storie, piani 22-100 | La Gola | com'era |
| Piante e nomi dei piani 1-21 | Simone | collegati al gioco, provati senza Unreal |
| Regole dei piani e attacchi delle creature (24 file C++ senza Unreal) | Simone | copiate e provate, **non ancora usate dal gioco** |
| Creature, missioni, salvataggio, modalità di gioco che usano Unreal | Simone | da portare |
| 26 modelli di Simone, 8 oggetti nuovi della Prima Discesa | Simone, Claude | in `eidolon-tools`, nessuno ancora montato in Unreal |

## Come funzionano i piani 1-21

Accampamento della Gola → pianta di Simone ingrandita → uscita della Gola. Ai piani 10 e 20 resta la tana del padrone.
Mostri, chiave del piano e combattimento sono quelli della Gola.

- Ogni cella di Simone (2 m) diventa 4×4 caselle della Gola; al piano 17 diventa 3×3, se no non ci sta.
- Al piano 17 il ponte girevole è una passerella sempre aperta: il meccanismo è da portare.
- Cancelli, argani e trappole di Simone non ci sono ancora.
- `gola.PianiAutore 0` rimette i piani della sola Gola.

File: `Eidolon/piani_autore.txt` (dati), `Source/LaGola/GolaPianiAutore.h` (calcolo), `GolaPianiAutore.inl` (collegamento), chiamato da `GolaSezioni.cpp`.

## Prove

```powershell
powershell -ExecutionPolicy Bypass -File Eidolon\Strumenti\prova.ps1
```

17 dicembre: 23 su 23. 21 sono di Simone, 2 nuove (i piani: tutto raggiungibile, nessuna scorciatoia, dentro la Gola, almeno 5 aree).

**18 dic: compila con Unreal 5.9** (`D:\UE_5.9`, commit `e6b867a`). In 5.9 Cascade è un plugin: aggiunti il modulo `CascadeRuntime` e il plugin `Cascade`.
`Content` della Gola resta vuota per scelta di Brendon: il gioco parte senza materiali, input né modelli della Gola, quindi una partita vera non si può ancora fare.

**Modelli del GPT di Simone** (Brendon: "tieni solo quelli buoni generati da GPT"):
- 34 modelli buoni in `D:\EidolonBuild\modelli_gpt\buoni`: le versioni migliorate (art-fidelity), gli 8 oggetti della Prima Discesa in FBX con collisione e i 4 della miniera.
- Le versioni vecchie e i doppioni sono in `D:\EidolonBuild\_to_delete`.
- Importati in `/Game/Eidolon/Modelli/<nome>` con `Eidolon/Strumenti/importa_modelli_gpt.py` (commandlet, 34/34, 707 MB, non in git).
- Regola: quando un modello GPT sostituisce un provvisorio, il vecchio si toglie.
Il gioco unito quindi non può ancora girare: servono Unreal 5.8, modelli e animazioni nuovi.
Da sistemare prima di un pacchetto: la cartella `Eidolon` (come `Content_Raw/Dati`) va copiata nel gioco finito.

## Aggiornare dal lavoro di Simone

```powershell
python Eidolon\Strumenti\importa_eidolon.py D:\EidolonBuild\eidolon-game
```

## Per riprendere

- Cartella `D:\EidolonBuild\unione`, ramo `feature/unione-eidolon`, partito da `904d760`.
- Sorgente di Simone: `eidolon-game` `863c0e14770bf5b4361c750bc9a2bda28c209f97`. Resta suo; qui è una copia con la provenienza in `Eidolon/ORIGINE.txt`.
- Ultimo comando riuscito: `prova.ps1`. Prossimo, con Unreal 5.8: compilare `LaGolaEditor Win64 Development`, poi guardare i piani 1, 10, 17 e 21.

## 18 dic, notte
- Mappa minima: `Eidolon/Strumenti/crea_mappa_minima.py` crea `/Game/LaGola/Maps/Gola` vuota (il Content della Gola è vuoto, senza mappa il gioco esce con MapNotFound). Il borgo e i piani li costruisce il codice.
- Modelli GPT: i GLB arrivano in decine di pezzi; l'importatore ora li unisce in UNA mesh (`/Game/Eidolon/Modelli/<nome>/SM_<nome>`). I materiali restano dove li crea l'import (spostarli rompeva i riferimenti).
- `GolaEnvMesh` (GolaAssetReali.cpp): se il pezzo della Gola manca usa il modello GPT come riserva (falò/braciere → CheckpointBrazier, cancello del padrone → CombatGate, ossario → urna di Valdris, tavolo grande → banco della Gilda). La Gola ha sempre la precedenza.
- Le creature GPT sono mesh statiche, senza ossa né animazioni: per usarle come mostri serve il rig (chiesto a Simone).
- Prove: compilazione 5.9 ok, foto piano 1 e 17 senza crash, nome del piano dell'autore mostrato.
- Piani 11-20 (Bosco Rovesciato): 4 pezzi del bosco di Simone (radici, arco, tronco cavo, vasca di felci) in punti a caso, senza collisione (tag `eidolon`). Foto piano 17: caricati, nessun errore.
- Prova `-foto -fotoeidolon[=Nome1,Nome2]`: ogni modello di Simone nel camerino (eidolon_<nome>_1/2, misure nel registro [EIDOLON]). Gli FBX dei props arrivavano bianchi: l'importatore ora preferisce i GLB (texture incluse). Da guardare: MortarLeech fuori inquadratura, braciere scuro.
- Gilda: il bancone di Orwen è il banco di registrazione di Simone (due moduli) col registro sopra; il cubo resta invisibile per collisione e interazione. Foto 09c ok. La scala dei rami esce dall'inquadratura in -fotoeidolon (confini), il braciere si vede nello scatto _2.
- Pietra del Ritorno (piani 1 e x5): se è ancora il cubo, al suo posto il segnale d'uscita verso la superficie di Simone (il cubo resta invisibile per l'interazione). Caricato senza errori; la foto d'arrivo non lo inquadra: da verificare con una foto mirata.
- Segnale d'uscita visto in foto mirata (zona_3): freccia in su sul piedistallo, al posto della Pietra del Ritorno. Copiata Content_Raw/UI (icone resi in Blender, fuori da git) dalla Gola.
- Cancello della tana (piano 10): il fallback usa SM_Abyss001_CombatGate (registro: posato a 0,16120). La foto di zona finisce dentro la roccia (la tana non ha la quota di GolaRilievoQuota): da vedere giocando o con una foto dalla tana.
- -fotozona ora accetta X,Y,H,Zsuolo,Yaw (quota a mano e direzione dello scatto ad altezza d'occhi). Dal dentro della tana del piano 10 lo scatto resta nero: la tana è al buio finché non ci si entra (il raggio colpisce un cubo a 10 m). Il cancello si verificherà giocando.
- Casa tua: senza il letto Poly Haven c'è la branda della recluta di Simone; il cubo del letto è rimpicciolito (gli interni rimettono visibile ciò che si nasconde) e resta per dormire e salvare. Prova: -foto -fotosolo=09d -fotointerno=casa_mia (salta la cucina di Mira), verificata con -fotodiag.
- Cripte di Sale (piani 1-10): impalcature e binari di miniera di Simone (QuarryTimberSet, QuarryRailSection) sparsi sulle caselle calpestabili, come i pezzi del bosco agli 11-20; MineBorer è una creatura, non un attrezzo. Foto: l'impalcatura si vede (zona_3). -fotozona=EID,0,H inquadra il primo modello di Simone del piano (le posizioni cambiano a ogni partita).
- Piano 15: il raggio della foto colpisce SM_riftroot_tangle a 7 m, ma l'immagine è nera: lontano dal giocatore il Bosco non ha luce (le luci seguono il giocatore). Presente e caricato; da guardare giocando.
- Porte degli edifici: senza large_castle_door l'anta di Veyr di Simone (scalata a 1,4 x 2,4 m). Nell'unione oggi non si vede: senza i modelli delle case (Content della Gola vuoto) il ramo della porta vera non parte. Entra in gioco quando tornano le case.
