# Eidolon · Studi audio della campagna

[Coordinamento #91](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7956976943) · [Riserva Audio](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7957183593) · [Regia #111](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/game/prima-discesa-regia-cinque-minuti.md)

**M1 resta indipendente da questa consegna.** Brendon prova il [candidato invariato di #92](https://github.com/eidolon-game/eidolon-main/issues/92#issuecomment-7947802254) in Unreal 5.9.0. Il riferimento è il minuto giocato dalla camera di Kael dopo la prova assistita. Solo sull’audio effettivo della sessione si potranno confrontare preavviso del morso, contatto e singola uscita. Import, partita, sincronismo e ripresa in Unreal **NON ESEGUITI** qui.

## Scegliere un ascolto

- La [mappa](mappa.md) descrive regia, silenzi e inventario iniziale. Contiene anticipazioni dei dieci atti e dei quattro finali.
- L’[indice](indice.json) collega 84 scene ai copioni e agli ID dei montaggi e delle tracce ora disponibili. Nel [manifest](manifest.json) ogni blocco indica cartella, materiali, note, file, proposta di ingresso, mix e misure. Gli ID locali non aggiungono eventi al gioco. I riferimenti di catalogo sono separati.
- [Partiture](partiture.py) e [sintesi](sintesi.py) producono i WAV. [Dopo il varco](dopo_il_varco.py) conserva la ricetta di riferimento. [Render](render.py) ricava i materiali dalle sole sorgenti del progetto e confronta le impronte. I risultati restano fuori dal checkout.

| Passaggio | Blocco | Punto da ascoltare |
|---|---|---|
| Valdris, iscrizione e anomalia | 19 | Ellissi sul minuto riservato. L’appoggio di Kael lascia spazio alla didascalia. |
| Piazza, rapporto, pioggia e casa | DV | Usare il montaggio di riferimento. Il piano entra a 54 s. |
| Rientro e reperti | 20 | Confrontare prima visione e ripresa a C6 a pari volume. |
| Casa Veyr e Riven | 01–02 | In 01 tensione a 21 s, ghiaia di prova a 24,45 s e ripresa del dialogo a 33 s. |
| Abisso e Custode | 03, 21, 04 | Ambienti e partiture sono separati. Ascoltare il preavviso nelle Miniere. |
| Dalla cinta alla scelta | 05–14 | Seguire i marcatori di ciascun montaggio. Le miniature regionali illustrano ingressi brevi. |
| Epiloghi | 15–18 | Quattro alternative isolate. In partita è ammesso il solo esito confermato. |

Il primo ascolto della rivelazione avviene sulla prima immagine effettiva di Noah in I, dopo H riuscita. Il riferimento locale è il fotogramma 120 a 30 fps. In 20 ascoltare `00_Ascolto.wav` da 18 s, poi `00B_Ripresa.wav` dall’inizio. Il confronto B riparte a C6 dopo I, a zero reperti. Si sente la stanza senza tema o abbraccio. Da 19 s i campioni coincidono con A da 37 s. Se I viene ripresa incompleta, scartare gli avvii accodati. Nel dubbio tenere spenta la musica. Nessun riattacco sui reperti o su `noah_reveal` in M. Nessuna nuova informazione persistente.

## Verifiche ripetibili

Dalla radice del repository, con Python 3.12. I primi due comandi richiedono solo la libreria standard e i copioni versionati. Il terzo ricostruisce l’esempio 01 e la dipendenza DV in una cartella nuova. Scegliere un percorso esterno al checkout.

```sh
python3 -B Studio/Tools/audio/campagna/verifica.py
python3 -B -m unittest discover -s Studio/Tools/audio/campagna -p test_verifica.py -v
python3 -B Studio/Tools/audio/campagna/render.py ../ascolto-riven --blocco 01
python3 -B Studio/Tools/audio/campagna/verifica.py ../ascolto-riven
```

Per l’intera consegna servono circa 600 MiB di spazio libero per i WAV. La macchina di riferimento usa Linux, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 e FFmpeg 7.1.5 nel PATH. Il calcolo è in virgola mobile. Versioni e piattaforme diverse possono cambiare le impronte. Per ridurre la memoria usare un solo processo, l’impostazione predefinita.

```sh
python3 -B Studio/Tools/audio/campagna/render.py ../ascolto-campagna --processi 3
python3 -B Studio/Tools/audio/campagna/verifica.py ../ascolto-campagna --tutti
```

La verifica senza argomenti controlla le dichiarazioni dei due JSON. Con una cartella confronta anche SHA-256, formato, frame, marcatori di ciclo RIFF, misure dei segnali in `mix.json`, coda della ripresa e silenzio del secondo finale. L’opzione `--tutti` richiede i 243 WAV. Per la sola scena di casa usare `--blocco 20`. La ricetta ricava anche DV e il blocco 15 per riutilizzare lo stesso battente. La dipendenza di produzione non abilita un epilogo.

## Riscontro fuori motore

**PROTOTIPO** artistico. I 21 montaggi durano complessivamente 17 min 48 s. Si aggiungono il confronto B e i quattro WAV di DV. Le 217 tracce separate comprendono due segnali riservati alle prove, la ghiaia di 01 e la copia del preavviso di 21. **PRONTO PER IMPORT** vale per i 215 WAV con `importabile: true` e indica solo idoneità tecnica. **VERIFICATO IN GIOCO** vale per zero file.

| Misura sui 21 blocchi | Risultato e limite |
|---|---|
| 239 WAV PCM16 a 48 kHz | Due render di riferimento identici. Zero campioni saturi. Picco vero massimo −3,1 dBTP. |
| 79 cicli | Frame finale escluso. Controllo su tre passaggi, salto entro il 99º percentile delle differenze interne più un’unità PCM. |
| 104 attacchi, stereo e mono | Margine minimo +5,85 dB sul fondo in banda 350–4.600 Hz nei 120 ms più energici del segnale. |
| 97 finestre di dialogo | Fondo almeno 6,2 LU sotto il riferimento di −18 LUFS. Intelligibilità da verificare su voci autorizzate. |

Qualità indica il blocco, il secondo e il primo segnale coperto. Brendon controlla il sincronismo sulla versione giocabile. Sviluppo integra dopo il riscontro. Il test di sintesi non carica Unreal, non legge salvataggi e non richiede modifiche al gioco.

## Provenienza e limiti

[Diritti del progetto](../../../../COPYRIGHT.md). Sintesi originale, ricette [M2](../m2/render_m2.py), [foresta](../../scripts/audio/render_buried_forest_ambience.py), [ambiente del primo piano](../../../../ContentSource/FirstDescent/sfx_amb_abyss_floor_01.wav) e [MineBorer](../../../../ContentSource/MineBorer/Audio/manifest.json) già versionati. Nessun campione esterno o doppiaggio. Nessun archivio o binario in questa cartella. Restano separati gli undici effetti #102/#105, le regole #153/#154 e i percorsi Windows #92/#94.
