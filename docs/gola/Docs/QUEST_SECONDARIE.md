# Quest secondarie e "cose che succedono" (progetto, 21 nov)

Richiesta di Brendon: un mondo vivo con quest varie, come Skyrim o Red Dead Redemption, cioè sotto-quest e cose che succedono. Divertenti, mai ripetitive: niente "porta dieci X".

## Le regole che ci diamo
1. **Ogni storia ha un'idea sua.** Una meccanica o una situazione che non si ripete altrove: un'indagine, un inseguimento di notte, una scelta morale, un tradimento, un oggetto che cambia mano, un luogo che si trasforma.
2. **Le scelte cambiano il mondo in modo visibile.** Un personaggio che se ne va, una bottega che chiude, un prezzo che cambia, una voce che gira, una tomba nuova al cimitero, una persona che ti saluta o ti evita.
3. **Le storie si intrecciano con la trama.** Usano i segreti di Soglia (TRAMA.md, cap. 7) senza svelarli prima del tempo: preparano i colpi di scena, non li anticipano.
4. **Il mondo non aspetta.** Alcune storie hanno una scadenza in giorni: se non vai, va a finire da sola, e di solito male. Lo saprai dalle voci, non da un messaggio rosso.
5. **Le ricompense sono storie, non solo monete.** Un favore, uno sconto, un'informazione sul dungeon, un oggetto unico con un nome, una porta che si apre.
6. **Nessuna storia si ripete.** Le missioni ripetibili restano solo alla bacheca della Gilda (taglie, raccolta), e anche lì con una premessa scritta.

## Due tipi di contenuto
### Storie (quest secondarie)
Scritte a mano, con fasi, dialoghi a scelte e finali diversi. Partono da:
- un personaggio che ti ferma;
- una voce all'osteria;
- una lettera;
- qualcosa che trovi nel dungeon;
- un evento a cui assisti.

Possono passare per Soglia e per i piani (*"al piano 3, nella stanza con le lapidi"*).

### Cose che succedono (eventi del mondo)
Scene brevi che accadono per strada, in un'ora e in un luogo: una rissa al mercato, un funerale, un incendio di notte, il carro dei medici che porta via un grigio.
- Si può intervenire, guardare o tirare dritto.
- Ogni evento ha 2-3 esiti, e a volte apre una storia.
- Ogni evento accade una volta sola, oppure ha varianti che lo rendono diverso ogni volta.

## Dove stanno
`Content_Raw\Dati\storie.txt`: si scrivono e si correggono senza ricompilare. Il motore (`GolaStorie.cpp`, da fare) le legge all'avvio e le collega a:
- il dialogo dei personaggi;
- la folla;
- l'orologio del mondo;
- l'arrivo nei piani;
- le uccisioni.

## Formato del file
```
@storia <id> | <titolo>
avvio <condizioni>                       es.  piano>=2 giorno>=2 !flag varro_fatto
comparsa <id> | <nome> | <corpo> | <luogo> | <ore>     (una persona in più in città, finché la storia la usa)
@fase <n> | <obiettivo scritto nel diario>
dialogo <chi>                            (personaggio con nome o comparsa: in questa fase ha queste battute)
1. <Chi parla>: <battuta>
  - <scelta> -> <nodo | fine> {azioni}
quando <evento> {azioni}                 eventi: piano N, luogo X, ore A-B, uccidi <nome>, giorni N
@evento <id> | <luogo> | <ore> | <probabilità al giorno> | <condizioni>
```
- **Condizioni**: `piano>=N`, `giorno>=N`, `flag X`, `!flag X`, `karma>N`, `karma<N`, `rango>=E`, `spirito>=N`, `forza>=N`, `monete>=N`.
- **Azioni**: `fase N`, `flag X`, `togli X`, `monete +-N`, `materiale <nome> +-N`, `affinita <npc> +-N`, `rep <razza> +-N`, `onore +-N`, `gola +-N`, `voce "<testo>"`, `messaggio "<testo>"`, `luogo <npc> <posto>`, `parte <npc>` (lascia Soglia), `muore <npc>`, `oggetto "<nome>"`, `prezzi <bottega> +-N%`, `dopo <giorni> <evento>`, `fine <esito>`, `segno <id> <N>` (N segni a gesso sui muri del piano che portano da qualche parte; `quando segno <id> finito` scatta all'ultimo), `crimine <tipo> <gravità>` (come i reati di oggi: guardie e taglia), `comparsa <id> <luogo>` (sposta una comparsa).
- Condizioni sugli oggetti: `materiale "<nome>">=N`.
- **Meccaniche** (ognuna va scritta una volta nel motore e poi la usano tutte le storie):
  - `timer <id> <secondi>` / `quando timer <id> finito`: corsa contro il tempo, senza segnalino;
  - `orme <comparsa> <luogo>`: impronte a terra da seguire fino a dove sta la comparsa; `quando vicino <comparsa> <metri>`;
  - `pedina <comparsa> <luogo> <cm>`: la comparsa scappa verso un luogo e devi restarle entro una distanza; `quando perso <comparsa>`;
  - `furtivo <luogo> <guardie>`: entrare senza farsi vedere; `quando furtivo riuscito/scoperto`;
  - `folla <luogo> <comparsa> <N>`: N cittadini si radunano attorno a qualcuno e ascoltano;
  - `scena <id>`: piccola regia (camera, luci, comparse in posa) definita nel motore per quella storia;
  - `nascondi <oggetto> vicino <cosa>`: un oggetto da trovare in un piano, vicino a una fonte, all'acqua o a una lapide; `quando trovato <oggetto>`;
  - `duello <comparsa> <id>`: combattimento uno contro uno, non mortale; `quando duello vinto/perso <id>`.
- Gli eventi senza `ore` valgono a qualunque ora. `quando inizio` scatta quando la storia parte.
- Le scelte con condizione si scrivono `[spirito>=9]`: chi non le soddisfa non le vede. Niente scelte giuste sempre visibili.

## Prima serie scritta (in storie.txt)
| Storia | Idea | Dove | Esiti |
|---|---|---|---|
| La lanterna dei Varro | un figlio dato per morto è vivo e si nasconde dai debiti; indagine tra Soglia e i piani 2-3 | mercato, piani 2-3, fogne | riportarlo a casa, pagare il debito, mantenere il segreto |
| La notte dei cani | i cani ululano verso la Gola; una bambina cammina nel sonno verso l'orlo | orlo della Gola, di notte | la salvi in tempo o no; la madre ti insegna un verso della ninna nanna |
| Il ladro gentile | il borsaiolo restituisce ai poveri ciò che ruba ai mercanti del sale | mercato, Bassifondi | consegnarlo a Dorn, aiutarlo nel colpo, convincerlo a smettere |
| Il predicatore del pozzo | un uomo predica l'abbraccio della Gola in piazza | piazza, Tempio | dibattito, denuncia (lo bruciano), ascolto (Vuoto); ritorna da grigio |
| L'anniversario | i nani di Vorrmund vengono a riprendersi Brannock | fucina, locanda | duello, patto, inganno; se parte la fucina passa a Hilde |
| Lettere del trentanovesimo | lettere firmate da un Portatore precedente compaiono a casa tua | casa, piani 4-9 | ne trovi il corpo, la verità sul Concilio, una scelta sul suo nome |

Più otto cose che succedono: rissa al mercato, funerale con la bara vuota, incendio di notte, bambino perso, carro dei medici, venditore dal piano 80, il ritorno di un Discensore ferito, le tre campane.

## Seconda serie (in storie.txt)
| Storia | Idea | Esiti |
|---|---|---|
| Il cane di nessuno | un randagio ti porta a una cantina dove una famiglia nasconde un figlio grigio | lo porti dagli esuli (il cane resta con te), lo denunci (il cane dorme davanti al Tempio) |
| Il cartografo cieco | racconti i piani a un cartografo che li disegna; le sue carte esistono nel gioco; non è cieco | la carta del piano 12, oppure scende con te a guardare "le luci che camminano" |
| Il torneo del sale | tre giorni all'arena con regole diverse; Garin ti paga per perdere la finale | vinci, perdi davvero, perdi apposta (cambia come ti trattano guardie e oste) |
| La campana d'argento | una campana ordinata in segreto a Brannock; si seguono le monete | consegnarla, incrinarla (il rito della setta fallisce a metà), fonderla |
| Le nozze che non si possono fare | un umano e un'elfa degli esuli vogliono sposarsi | nozze di notte al cimitero, fuga ad Aurenne, rifiuto |

**Battute**: ogni personaggio con un nome commenta gli esiti delle storie quando gli chiedi "che si dice in giro" (`@battute <npc>` in storie.txt). Il mondo si ricorda.

**Motore**: `Source\LaGola\GolaStorie.cpp`.
- Funziona già: avvio, comparse MakeHuman, dialoghi, azioni, eventi della fase, timer, voci all'oste, battute.
- Ancora con un ripiego, in attesa del loro codice vero: orme, pedinamento, furtività, duello, segni di gesso, oggetti nascosti nei piani, folla, regia, prezzi delle botteghe.
- Serve ancora: un cane vero (modello), i corpi di nani ed elfi per le comparse, gli avversari del torneo.

**Controllo**: dopo ogni nuova serie lancia `Tools\controlla_storie.ps1`. Trova dialoghi con personaggi inesistenti, scelte verso nodi mancanti, fasi inesistenti, comparse non dichiarate. Deve dare 0 errori.

**Prova automatica** (22 nov): `-storia=<id> -storiaprova=<id>:<n>` avvia la storia e la gioca da sola scegliendo sempre la risposta n. Nel registro le righe `[PROVASTORIA]`. Esempio: `Tools\prova_leggera.ps1 -Modo "-camminata" -Extra "-storia=nozze -storiaprova=nozze:0" -Timeout 480`.
