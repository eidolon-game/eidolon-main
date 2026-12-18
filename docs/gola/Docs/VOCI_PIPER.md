# Doppiaggio provvisorio con Piper (8 novembre 2026)

## Cosa è stato fatto
- **Piper installato su D:** come pacchetto Python (`piper-tts` 1.8) in un ambiente a parte: `D:\Programmi\Piper\venv` (creato con il Python di Unreal; GitHub dava 503 sullo zip `piper_windows_amd64`, quindi niente `piper.exe`).
- Voci (già scaricate): `D:\Programmi\Piper\voci\it_IT-paola-medium` (**F**, 22 050 Hz) e `it_IT-riccardo-x_low` (**M**, 16 000 Hz). Mono, 16 bit: lo stesso formato dei 588 file del primo doppiaggio.
- **463 file nuovi** in `Content_Raw\Audio\Voci\` (623 battute riconosciute nel codice, 982 file attesi; 588 c'erano già).
- L'hash è verificato: il nome calcolato coincide con file già esistenti (`V_b685b182_F` «Entra, entra. Pulisciti i piedi…», `V_e533645c_M` «Tocchi il ferro…») e con i nomi delle righe "voce mancante" nei log del collaudo (`V_16ab6316`, `V_c1cc668f`, `V_c4496935`).

## Quali battute
Lo script legge `Source\LaGola\*.cpp` e prende ciò che il gioco doppia davvero (`VoiceLine`):
- il testo fra « » di ogni stringa (messaggi con `Msg`, Maud, Brannock, righe di dialogo con le virgolette);
- le righe di dialogo intere senza « »: `N(...)` in `GolaDialogue.cpp`, `FamilyLine`, `Say`/`MiraNode` della famiglia, `Nd2.Line`/`N.Line` in `GolaGameMode.cpp`, pagine del diario (`GLore`) e indizi della setta (`GIndizi`);
- le battute con un nome dentro, espanse con gli elenchi del codice: puledri dell'Allevatore (12×12 nomi), «È nato! Figlio di …» (12), famigli di Baba (8), pesci del Cuoco (18);
- come rete di sicurezza, le righe "voce mancante" dei log (solo se il testo non è troncato e l'hash torna).

Voce: se chi parla si legge nel testo (`Nome: «…»`) si usa la stessa regola di `VoiceLine` (F per sela, maud, mira, mamma…); altrimenti si generano **entrambe** le voci, come nel primo doppiaggio.

**Non doppiati** (non li suona neanche il gioco): le grida dei mostri (`Shout`) e i messaggi del giocatore (`Say`).
**Non coperti**: le battute con numeri o nomi variabili non elencabili (es. «Sono %s. %s. Da quanto sei a Soglia?», «Piano %d…», «%s costa %d monete…», nipoti dei cavalli «Figlio di Figlio di…»): restano mute, come prima.

## Come rilanciarlo (per le battute future)
```
D:\Programmi\Piper\venv\Scripts\python.exe -I D:\LaGola\Tools\voci_piper.py --verifica
D:\Programmi\Piper\venv\Scripts\python.exe -I D:\LaGola\Tools\voci_piper.py            (conta le mancanti)
D:\Programmi\Piper\venv\Scripts\python.exe -I D:\LaGola\Tools\voci_piper.py --genera   (genera solo quelle che mancano)
```
Poi in Unreal `Content\Python\gola_voice_import.py` importa i wav nuovi. Se cambia l'elenco delle parole femminili in `VoiceLine`, aggiornare `FEMMINILI` nello script. Per una nuova battuta con un nome dentro, aggiungerla a `espansioni` nello script.
Tempo: ~1 s a battuta sulla CPU (più ~8 s per caricare le voci).
