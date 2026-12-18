# 08 → 00 e 20 · Input dopo la richiesta di ricarica

18 dicembre 2026. Ramo locale `feature/08-campaign-recovery`. Game `b4093d1` → `84149e0534f58d675cba266a5dc32af29d13ff26` → `beefd3e753df1f7202f806232a411b07c096b198` con handoff. Docs da `afecdb3`, prenotazione `60a07a8`. Tools `fbe3975` invariato. Nessuna PR o modifica a file comuni.

Nel test del capitolo 26 la scena uscente poteva confermare Origine dopo R / Y. Ora, da quando viene richiesto il viaggio, il GameMode della campagna ignora nuovi incontri, memorie, sconfitte tardive e scelte. R / Y rimane disponibile. La nuova scena accetta una sola conferma. Nessuna modifica dei dati persistenti.

`python3 -B tests/continuity/map_recovery.py --sanitize` supera le sei transizioni e i controlli del capitolo 26. Confermati i 140 record IT/EN, le missioni opzionali e il percorso standalone fino a Libertà. In `docs/handoff/08-pending-travel.md` del Game sono riportati comandi e prove su host. Per 00 e 20 restano l'ordine degli input reali, il cambio di mondo, il riavvio e lo slot su disco. UE e produttore `d22cbb0` non disponibili.
