# La Gola — sistemi di gioco (aggiornamento 5 novembre 2026)

Completa `la-gola-design.md` con i sistemi aggiunti dopo la v0.1. Sono regole e "binari", non grafica: restano validi quando arriveranno modelli, texture e voci definitivi.

## 1. Combattimento

### Tempismo
- **Il colpo arriva alla fine del preavviso.** L'animazione del nemico si adatta, così il colpo cade quando il cerchio si chiude.
- **Schivata perfetta.** Se ti colpiscono nei primi 0,3 s della capriola, il mondo rallenta per un attimo, recuperi 15 di stamina e il colpo successivo è critico (×2,2).
- **Affondo.** Un attacco entro 0,35 s dalla fine della capriola fa danno ×1,8 e ha più portata.
- **Uccisione.** Quando un nemico muore il mondo si ferma per un istante (micro-fermo).

### Stili di lotta per famiglia
Ogni famiglia ha un trucco da imparare a riconoscere:

| Famiglia | Trucco | Come leggerlo |
|---|---|---|
| Non morti | **Colpo ritardato**: 40% dei colpi, +0,25–0,5 s di preavviso | Il cerchio resta acceso più a lungo: aspetta, poi para. |
| Erranti e demoni | **Finta**: 22% dei colpi | Il cerchio si spegne a metà e si riaccende con un colpo rapido (0,3 s). |
| Bestie | **Doppio morso**: anche le comuni legano un secondo colpo (28%) | Dopo il primo morso resta pronto. |
| Spiriti | **Balzo**: 30% scivolano di lato prima di colpire | Il colpo arriva da un'altra direzione. |
| Draghi | **Onda dopo il pesante**: 75% | Allontanati, non parare. |

Élite, capi e boss usano il trucco il 30% più spesso. La prima volta che compare, un suggerimento a schermo lo spiega.

### Boss
- **Esausto.** Dopo un colpo imparabile, un'onda o una carica il boss resta fermo per 1,6 s (il miniboss per 1,2 s). Il cerchio diventa bianco e i colpi fanno **+50%**. È la regola che insegna a non attaccare a caso: schiva il colpo grande, poi punisci.
- **Cerchi a terra.** Dalla seconda fase (2/3 della vita) compaiono cerchi sotto i piedi del giocatore che esplodono dopo 1,3 s. In fase 2 sono 2 ogni 8–11 s; in fase 3 (1/3 della vita) sono 4 ogni 5–7 s. Uno compare sempre dove sei. Il danno è il 55% del colpo più forte del boss e non si può parare.
- **Fasi.** Restano quelle di prima: battute per ogni padrone, rinforzi in fase 2, rabbia in fase 3.

### Gruppi
- Se un compagno sta già addosso al giocatore (entro 3 m), chi arriva dopo **gira alle spalle**.
- Chi ha attacchi a distanza **resta tra 6 e 13 m** e tira mentre gli altri ti tengono occupato.

## 2. Missioni con storia (Gilda)
Ogni missione ha chi la chiede e perché. Ci sono 16 storie su 8 committenti: famiglia Varro, Tempio del Concilio, la vedova Irma, i mercanti di sale, la Vigilanza, Brannock, gli esuli elfi e un Discensore ferito.
- In bacheca si legge la **premessa**. Alla consegna arriva l'**epilogo**.
- L'NPC legato alla missione registra l'aiuto nella sua memoria (Aldo, Irma, Garin, Dorn, Brannock, Sela).
- La storia è salvata con la missione: `QuestsSer` ha ora un 11° campo, l'indice della storia.

## 3. Città e menu
- **Bottega di Maud**: schede Compra/Vendi, icone, scheda di dettaglio, ritratto e battute.
- **Fucina di Brannock** (menu 4, dopo la prima chiacchierata): schede Ripara (10 monete), Incastona (1 materiale diventa una gemma d'affinità) ed Evolvi (5 materiali, mostra le soglie mancanti).
- **Bestiario** (tasto L, poi sinistra/destra): ogni specie uccisa entra con famiglia, numero di uccisi, trucco, debolezza e una frase sentita. Viene salvato.
- **NPC**: battute personali per ognuno, in base a piano raggiunto, rango, taglia, prigione e Grigiore.
- **Diario**: 19 pagine, 5 nuove intercalate nella storia.

## 4. Binari per i file definitivi
- **Texture**: il materiale `M_GolaSkin3` è triplanare nello spazio del modello. Ogni parte del modello sceglie la sua trama in base al nome dello slot del materiale (stoffa, cuoio, pelo, osso, ferro, legno, carne, scaglie, ghiaccio, cristallo). Per sostituire le trame basta rimpiazzare `Content_Raw/Textures/T_<nome>_D.png`.
- **Voci**: ogni battuta tra «», o l'intera riga di un dialogo, ha un file `V_<fnv32 del testo>_F|M`. Il tono cambia per personaggio. Per rifare il doppiaggio basta rigenerare i WAV (oggi Piper; più avanti Qwen3-TTS su GPU) e lanciare `gola_voice_import.py`.
- **Salvataggi**: i test automatici (`-collaudo`, `-partita`, `-foto`) usano lo slot `LaGola_collaudo` e non toccano mai `LaGola_0`.

## 5. Collaudo automatico
Le prove sono 72 al ciclo del 5 novembre alle 17:40, più quelle nuove ancora da compilare:
- 49: boss esausto e cerchi a terra;
- 50: storie delle missioni e salvataggio;
- 51: fucina;
- 52: salvataggio e caricamento su slot di prova;
- 53: bestiario.
