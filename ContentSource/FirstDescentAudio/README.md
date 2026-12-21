# Prima Discesa · Effetti della prima sala

[Ticket S3 #102](https://github.com/eidolon-game/eidolon-main/issues/102) · [Accordo #91](https://github.com/eidolon-game/eidolon-main/issues/91) · [Manifesto e SHA-256](manifest.json)

**Preparati e verificati fuori motore.** Undici WAV PCM16 mono a 48 kHz, senza loop, per sorgenti posizionali. Restano da importare, collegare agli eventi e ascoltare in UE 5.9.0. Il sottofondo di 12 s [dell’Abisso](../FirstDescent/manifest.json) rimane separato.

## Origine e riproduzione

Sintesi procedurale originale del progetto. Valgono i [diritti riservati di Eidolon](../../COPYRIGHT.md). Nessun campione esterno, registrazione, libreria audio o risorsa privata. Il campo `source` di ogni effetto identifica la [ricetta di questa sala](../../Studio/Tools/scripts/audio/render_first_descent_minute.py) e, dove presente, lo strato filtrato del [generatore M2](../../Studio/Tools/audio/m2/render_m2.py). Il manifesto riporta anche l’impronta di M2.

Dalla radice del repository, con Python 3 e sola libreria standard, questi comandi confrontano i file con la sintesi in memoria ed eseguono le [prove](../../tests/test_first_descent_audio.py).

```sh
python -B -I -S Studio/Tools/scripts/audio/render_first_descent_minute.py
python -B -I -S tests/test_first_descent_audio.py -v
```

Per ottenere una copia aggiungere `--output PERCORSO_NUOVO` al primo comando. Usare una directory inesistente. Il generatore rifiuta di sovrascrivere una consegna.

## Eventi da collegare

La chiave di ogni riga è l’evento audio proposto. Il nome del WAV è l’ID con estensione `.wav`. Riprodurre il suono nel punto indicato dall’azione confermata. Il combattimento determina gli esiti e il tempo. La durata del WAV non comanda il gioco.

| Evento | ID | Durata | Quando emettere |
|---|---|---:|---|
| `step` | `sfx_footstep_stone` | 320 ms | Appoggio del piede sulla pietra durante il moto di Kael. Escludere riposo, volo e l’appoggio già coperto da `land`. |
| `jump` | `sfx_kael_jump` | 420 ms | Stacco effettivo di un salto accettato. |
| `land` | `sfx_kael_land` | 560 ms | Primo ritorno a terra dopo quel salto. Il contatto col soffitto e il piccolo impulso verticale della schivata non attivano questo effetto. |
| `dodge` | `sfx_kael_dodge` | 490 ms | Alla schivata accettata, anche se il giocatore non viene attaccato. |
| `windup` | `sfx_combat_telegraph` | 550 ms | Inizio della preparazione dello Strisciante, alla testa della creatura. Interrompere con breve dissolvenza se l’attacco è annullato. |
| `bite` | `sfx_crawler_bite` | 310 ms | Chiusura delle mandibole alla risoluzione dell’attacco, anche a vuoto. Escludere attacchi interrotti. |
| `sword` | `sfx_weapon_sword` | 450 ms | Attacco di Kael accettato, anche senza bersaglio. |
| `damage` | `sfx_combat_hit` | 350 ms | Sul bersaglio solo se la salute cala davvero, una volta per applicazione positiva. |
| `parry` | `sfx_combat_parry` | 480 ms | Alla guardia di Kael solo quando assorbe il colpo. Escludere guardia a vuoto, stamina insufficiente e schivata. |
| `gate_open` | `sfx_gate_open` | 1320 ms | Al varco quando passa da chiuso ad aperto dopo la sconfitta confermata. |
| `exit` | `sfx_room_exit` | 900 ms | Una volta sulla soglia al primo attraversamento valido in uscita. |

**Sincronismo.** Il preavviso di 26.400 campioni copre i 550 ms previsti fino al [morso](../FirstDescentRig/rig.json). Usare il passaggio di stato del combattimento per emettere `bite`. La [guardia](../../Source/Eidolon/EidolonCharacter.cpp#L535-L542) può ridurre il danno al 25%. In quel caso si sentono sia `parry` sia `damage`, con il secondo attenuato in base alla perdita effettiva. Un morso evitato conserva solo la chiusura delle mandibole dopo il preavviso.

**Duplicati.** Per ciascun evento scegliere un solo produttore ed escludere notifiche parallele da input, animazione e log. Identificare ogni emissione con sessione, soggetto, azione, evento e progressivo del contatto. Scartare la stessa chiave ripetuta. Distinguere i due piedi e gli attacchi successivi. Non riemettere al ripristino della pausa. All’uscita chiudere gli emettitori della sala e al rientro ignorare le notifiche della sessione precedente.

## Verifiche

- I test offline ripetono due sintesi, confrontano WAV e manifesto, controllano formato, durata, unicità di eventi e impronte, picco, livello RMS, componente continua e fronti. Sommano a guadagno unitario, con partenza simultanea, morso e danno, gli stessi con parata, e spada con danno e varco. Queste somme coprono solo le combinazioni indicate.
- [Collaudo Windows #94](https://github.com/eidolon-game/eidolon-main/issues/94) ancora da eseguire. Verificare suono attivo e import dai medesimi SHA-256. A 30, 60 e 120 fps confrontare la traccia del gioco con la registrazione audio e video. Annotare tempi, scarti e numero di emissioni per appoggio, salto, schivata rifiutata e accettata, morso a vuoto, guardia, danno, apertura e uscita. Interrompere un preavviso, provare pausa e rientro. Controllare che il respiro della creatura si distingua dall’ambiente, che i passi seguano i piedi e che la somma in gioco non saturi.
