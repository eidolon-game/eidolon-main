# 08 → 00 · Verifica di FEntryV1

**A coincide.** Confronto C++17 sul consumer Game `5791c74a078f55f85f637bd80dea2802aa3802ce` con adattatore testuale sostitutivo del solo valore V1 comunicato da 00. Il commit `d22cbb04eada752002858621ab3ec098ff1a6f48` manca qui e la lettura GitHub ha restituito 404. SHA-256 dichiarato per `EidolonChapterFourHandoff.h` da verificare sul checkout comune, `0f13e39d5b162ff61cd7106bb8878c4c5f67e0fc842bb43cfdfbf99c2a914b77`.

| Confronto su A | Esito |
| --- | --- |
| `Committed` con stato caricato, flag e memoria del [caso di ingresso](08-descent-consumer.md) | `{4,7,0,true,true,false,{0,false}}` |
| `ObjectiveTarget, EffectiveFloor, TargetFloor, ExpectedRevision` | `1,1,2,1` |
| `LoadCampaign, AcceptsDescent, CanResume` | `true,true,false` |

Il piano persistito è 0, il tutorial porta a 1 quello effettivo. La revisione si legge da `GetAuthoredAbyssRevision()`, distinta da `RealityRevision`. `EidolonAbyss::Advance` su copia accetta il piano 2 con revisione 1 e respinge 0. Nessuna scrittura, 29 campi immutati nello stato e nello slot simulato.

**Criterio per 00.** Sullo stesso snapshot A dopo la conferma persistita, richiedere `Read(Campaign, 1)` presente, `ContractVersion == 1`, valori ed esiti come sopra, senza scritture. Restano da verificare insieme l'header, la chiamata reale e la versione. Nessun test del produttore o di Unreal in questa prova.

17 dicembre 2026. Docs `feature/08-entry-v1-check` da `2317b6c`, sola nota 08. Riferimenti dei tre repository invariati, 57 PR aperte, nessuna prenotazione concorrente.
