# Riscontro Cloud per #244

Linux x86_64, Python 3, GCC 14.2, C++17. Prove sul ramo dedicato da #103. Per ripetere da root usare un clone con le revisioni Git indicate nella [preparazione](README.md) e un percorso temporaneo nuovo.

~~~sh
set -eu
d=$(mktemp -d)
for source in tests/first_descent_scene/rules.cpp tests/first_descent_minute.cpp tests/crawler_review.cpp
do
  g++ -std=c++17 -Wall -Wextra -Werror -pedantic -ISource/Eidolon "$source" -o "$d/prova"
  "$d/prova"
done
python3 -B tests/first_descent_scene/test_events.py
python3 -B -m unittest discover -s tests -p 'test_first_descent*.py'
python3 -B tests/canone.py
python3 -B tests/riscontro_innesti.py
python3 -B scripts/create_first_descent_floor.py --validate
python3 -B scripts/first_descent_art.py
python3 -B Tools/FirstDescentScene/sources.py --out "$d/fonti"
sha256sum -c docs/game/first-descent-scene/SHA256SUMS
~~~

| Prova | Risultato osservato e limite |
|---|---|
| Regole della variante | A 30/60/120/240 Hz passano anticipo, contatto, colpo a vuoto, interruzione, frame lungo, salto corto e lungo, recupero, reazione e ingombro del battente. Due traiettorie centrali a 400/650 cm/s, interruzione nell’approccio da 100 cm e rischio al perno. Test matematico senza collisioni UE. |
| Camera | In pianta, bersaglio a 105 cm, visuale libera sull’asse e braccio nominale. Distanza minima del raggio dal centro di Kael da 10,33 a 44,71 cm, solo 2,71 cm oltre il raggio della capsula. Nessuna prova del primo frame a parete, della sagoma animata o della spada. |
| Base e audio | Minuto #103 a 30/60/120 Hz e 654 campioni del tempo dello Strisciante. Anche il test C++ di #154 sulla sua copia a 8d7800e ha superato i contatti, il combattimento e l’uscita a 30/60/120 Hz. Identità del suo header verificata. |
| Python | 10 test di registri sintetici, 9 preesistenti di Prima Discesa, 3 di canone e 6 di integrazione superati. Il lettore rifiuta, fra gli altri, danno senza contatto, clip mancanti, uscita doppia e salute finale incoerente. |
| Risorse | 52 celle, un varco, 8 GLB e 2 suoni della base. Verificati GLB #115 e #151 e gli 11 WAV #105. Estrazione in directory temporanea riuscita, secondo uso della stessa directory rifiutato. |

Le prove C++ compilano le regole portabili. Il componente UE, il lanciatore PowerShell e i pacchetti locali richiedono Windows. Import, compilazione del modulo, montaggio, gioco umano, contatto a schermo, luci, ascolto, prestazioni e confronto con Rattoppo restano da accertare. Nessun risultato sintetico chiude la scena.

## Lettore offline per la prova manuale di #246

Versione separata per [#244](https://github.com/eidolon-game/eidolon-main/issues/244). Tenere il checkout di gioco a `85f59d4f70c459d58480673b0439415c10b3e83c`. Eseguire il [lettore](../../../Tools/FirstDescentScene/events.py) da questa bozza con Python 3.10 o successivo, su un solo registro locale integrale. Nessun import, ricompilazione, invio di log o intervento sul candidato. Una nuova esecuzione per giocatore.

~~~powershell
python -B Tools/FirstDescentScene/events.py "<percorso locale di Scene.log>"
~~~

| Codice | Interpretazione |
|---|---|
| 0 | Coerenza degli eventi richiesti dal [percorso manuale](README.md). Verificare la ripresa. |
| 1 | Prova incompleta o scarto da riesaminare. Il messaggio audio riporta il tempo di scena, in secondi. |
| 2 | Errore di lettura, campi mancanti o non validi, tempi invertiti o tentativi mescolati. Conservare il registro originale in locale. |

**Due orologi.** Il tempo di `EIDOLON_MINUTE` avanza sui tick validi del giocatore. Fra ingresso e uscita occorrono almeno 60 s e fra l'ultimo avvio del movimento e `ready` almeno 15 s. Il checkpoint può arrivare durante la schivata. Il lettore verifica attori, posizione d'ingresso, punto di arresto, comparsa e uscita a X ≥ 2055, Y tra 467 e 533 cm. Il contatore di scena `EIDOLON_SCENE` usa il tempo del mondo. Si confrontano i due flussi per ordine di emissione, senza sottrarre tempi di orologi diversi.

**Azioni.** Servono le quattro clip associate e la spada Valdris 02. Il controllo distingue input, accettazione, richiesta, avanzamento della clip e recupero della schivata. Il colpo a vuoto deve iniziare dopo `ready` e risolversi prima della comparsa. Per i quattro colpi efficaci verifica lo stesso gesto e il contatto ammesso a 0,20–0,32 s, poi i danni 20, 20, 20 e 0,4. Al colpo letale la notifica di sconfitta e il rilascio del varco precedono il ritorno di `ApplyDamage`. La grata può assestarsi dopo un'uscita rapida. Tenere la registrazione attiva fino al ripasso. L'assestamento anticipato o la scomparsa di sicurezza richiedono revisione.

**Morso e audio.** Occorre una reazione avviata sul morso non parato da 12 punti, dopo il preavviso. I 3 punti di un morso parato richiedono anche il suono della parata. La parata può essere provata separatamente. Per gli effetti si confrontano richieste riuscite e conteggi attesi sullo stesso istante di scena. Per i passi si richiede almeno un'emissione. Le righe di camera e campionamento di `-Measure` restano diagnostiche.

**Riproduzione del difetto.** Nei [test sintetici](../../../tests/first_descent_scene/test_events.py) la visita base contiene 83 eventi. Eliminandone uno per volta, il lettore di #246 ne accettava 28 varianti. Qui restano ammesse solo le due omissioni della fine naturale di salto o reazione, che possono essere interrotti. Il nuovo lettore segnala anche una visita di 40 s, il raddoppio del suono di uscita, il bersaglio cambiato alla sconfitta e il colpo a vuoto anticipato.

**Limiti.** Il tempo attivo non prova la continuità del video o l'origine umana dei comandi. L'uscita logica non prova il secondo attraversamento. Restano da verificare a parte andatura e svolta, visibilità, posa della mano, contatto apparente, movimenti della grata, secondo passaggio, ascolto e sincronismo, prestazioni e integrità del profilo. Nessuna prova UE eseguita da questo lettore.
