# 08 → 00 · Tag del primo incontro e della Gilda

18 dicembre 2026 · Solo verifica. **I generatori e il codice che legge i tag coincidono su Game locale `f8cee0995e6b4fecc70d8d8a8e1d4fdfe7d06f03`.** Un livello vecchio con soli punti numerati può ancora bloccare il dialogo. Nessuna mappa reale disponibile per accertarlo.

Il ramo contiene già i bersagli di `0916de9` e l'audit di `49ef565`. La tabella e il generatore dei capitoli sono invariati dal primo commit. Nessuna patch Game. Unico file Docs `production/handoff/08-npc-tag-audit.md`, ramo `feature/08-npc-tag-audit` da `59202d309a2bfca671753bf99de771c31d554a55`. Verificati handoff 08, 57 PR aperte dei tre repository e Docs #22. La visita alla famiglia tra Gilda e argano è in carico a 19, distinta dall'udienza del capitolo 4. Integrazione e punti d'ingresso restano a 00.

## Due checkpoint indipendenti

| Ingresso | Dati reali usati | Esito standalone |
| --- | --- | --- |
| A dell'handoff V1, Docs `0a20a44` | `abyss_002_encounter` alla cella [8,4], spawn `abyss_002_ossuary_tick_01`, cancello `abyss_002_ossuary_gate` | Una conferma dopo la sconfitta simulata, richiesta di viaggio a `AbyssFloor003`. Sostituire il tag con l'ID narrativo `abyss_002_ossuary_encounter` impedisce lo spawn, mostra «Questo piano dell'Abisso è incompleto» e non scrive. |
| Dopo il Custode, fixture di `EidolonCampaignRouteTests.cpp` | Porta al punto 2 (`route_1` + `route_target_guild_gate`), Kael e Aldren al 4 (`route_3` + `route_target_aldren`), uscita al 6 (`route_5` + `route_target_exit`) | A ogni ricarica si ottiene il passo successivo. Spostare il ruolo di Aldren sulla porta impedisce la battuta, mostra «Bersaglio assente [4]» e lascia invariati i 29 campi dello slot e dello stato attivo. |

Sequenza confermata dopo il Custode, con una richiesta di viaggio a `CampaignChapter05` all'uscita.

```text
route_guild_door → route_dialogue_4_0 → route_dialogue_4_1 → route_depart → route_first_giant
```

## Riproduzione

Dalla radice Game indicata sopra, GCC 14.2 e Python 3.12.14. Per l'ultima riga usare il controllo allegato fuori dal repository, SHA-256 `30a3e63a6f80f3660c19b1a9c7931407901fb6c60c1a2c2261645991688002b4`.

```bash
python3 -B scripts/validate_source.py
python3 -B scripts/create_ossuary_floor.py --validate
python3 -B tests/route_packages.py -v
python3 -B tests/route_authoring_checks.py -v
python3 -B ../Eidolon-08-verifica-tag.py
```

Due validatori e 6 + 8 test superati. Il controllo separato registra le chiamate di `create_ossuary_floor.py` in modalità interattiva e `create_route_chapters.py` con editor simulato. Compila in C++17 i GameMode dell'Ossario, dell'Abisso e dei capitoli con il consumer 08 e il callback del personaggio. Attori, classe del nemico, segnale di sconfitta, slot e viaggio sono sostitutivi. Il valore V1 è quello comunicato da 00, manca il produttore `d22cbb0`. Nessuna prova continua tra i due checkpoint.

**Passo di integrazione.** Sulla copia UE con le mappe già generate, eseguire in sola lettura `scripts/audit_route_chapters_ue.py` come da `docs/handoff/08-route-authoring.md`. Richiedere uscita 0 e `EIDOLON_ROUTE_ACTORS_VERIFIED=23`. Quel controllo riguarda i capitoli 4–26. Verificare separatamente il piano 2 interattivo con i tag della tabella, poi provare in gioco porta, dialogo, ricarica e uscita. Nessun avvio UE, test Win64, ispezione di .umap o verifica del candidato di 19 in questo lotto.
