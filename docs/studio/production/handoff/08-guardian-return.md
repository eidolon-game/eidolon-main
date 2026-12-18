# 08 → 00, 17 e 20 · Custode e rientro a Valdris

18 dicembre 2026. Ramo `feature/08-campaign-recovery`, Game `beefd3e` → `2c25f1c54f6f5633deae201bb04767d84c9c3b2a` → `6f087ba9c5aae518665b2eddb16f6250d4400c1c` con nota. Docs da `234d418`, prenotazione `0b74c39` aggiornata fino a `98cdfac`, Tools `fbe3975` invariato. Nessuna PR.

Nel test un salvataggio del Custode con `route_dialogue_4_0` senza `route_guild_door` superava il controllo della discesa ma falliva il controllo di ingresso alla Gilda. La fixture incompatibile ora resta al piano 100 senza scritture. L'interazione segnala anche il bersaglio di uscita mancante o ambiguo. Solo `Quest/Route/EidolonRouteAbyssGameMode.cpp` cambia in produzione. Nessuna modifica al formato o riparazione automatica dei dati.

`python3 -B tests/continuity/guardian_return.py --sanitize` superato con un solo credito dopo il tentativo fallito, viaggio valido e ripresa alla prima battuta della Gilda. Dettagli delle prove e casi per host in `docs/handoff/08-guardian-return.md` del Game. Restano da verificare il caricamento reale, il file salvato, il riavvio dal launcher e l'integrazione con `d22cbb0`.
