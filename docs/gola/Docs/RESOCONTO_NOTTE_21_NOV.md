# Resoconto della notte 20→21 novembre

Ho cambiato il modo di provare il gioco, come mi hai chiesto: adesso lo gioco a piedi, alla stessa qualità di `GIOCA.bat`, mi guardo intorno e misuro quello che vedresti tu: gli scatti e i personaggi che spariscono o ricompaiono davanti alla camera. Partendo da lì ho corretto le cose che avevi visto.

## Cosa trovi in gioco

### La gente in città
- **Persone vere al posto degli omini grigi**: i cittadini sono personaggi MakeHuman con pelle, occhi e pupille, capelli veri e abiti medievali (tuniche di maglia, tonache col cordone, stivali).
- Si muovono con animazioni Mixamo: quattro modi diversi di stare fermi, camminata e corsa.
- **Niente più gente che sparisce e ricompare**: prima i 52 corpi passavano da un abitante all'altro anche davanti ai tuoi occhi, decine di volte al minuto. Ora chi vedi resta com'è; i corpi nuovi nascono solo alle tue spalle o lontano. Nell'ultima prova: da decine di casi al minuto a 0-5 in tutta la partita.

### La Gola
- **Niente più muro di sassi**: il parapetto di massi alti 2-3 m è sparito; sull'orlo c'è una staccionata bassa di legno, aperta davanti alle piattaforme. Arrivando si vedono l'orlo e il vuoto.
- **Piazza aperta**: le vecchie mura interne attorno alla piazza chiudevano la piazza in mezzo alla città e nascondevano la Gola (era anche il tuo "non riesco a uscire dal villaggio"). Tolte, restano le torri d'angolo. A piedi dalla piazza all'orlo ora ci vogliono 14 secondi; prima non ci si arrivava.

### Il paesaggio
- **Via gli alberi a cartone animato**: abeti a cono, chiome tonde, cespugli e rocce stilizzati sostituiti da modelli fotografici (Poly Haven).
- **Un bosco vero** di 2500 abeti fotogrammetrici, a macchie, oltre le mura e sulle pendici dei monti.
- **Niente più "piramidi"**: in lontananza le case perdevano i muri prima del tetto, e restavano tetti appoggiati a terra. Ora spariscono tutte intere e molto più lontano.
- La campagna è un prato con sassi invece della sabbia beige; il confine tra città e campagna non è più a gradini.

### Lag
- Molti scatti venivano da suoni e voci che non esistono: il gioco li cercava a ogni uso e ogni tentativo lo bloccava per un attimo (nella tua partita di ieri: 313 volte in mezz'ora). Ora un file mancante si cerca una volta sola.
- Vedi sotto, "Prestazioni".

### Il corpo del giocatore (MetaHuman, in prova)
- Vestito con tunica a maglia, pantaloni, stivali e capelli a treccia, adattati al corpo MetaHuman. Si prova con `GIOCA_PROVA_METAHUMAN.bat`.

### Seconda parte della notte
- **Bosco**: oltre le mura ci sono abeti fotogrammetrici veri; quelli lontani, sulle pendici dei monti, sono "impostori", cioè la foto dell'albero su tre piani incrociati. Da lontano non si distinguono e costano pochissimo: il bosco vero intero portava il gioco a 10 fps.
- **La Gola dall'orlo**: le pareti del pozzo sono di roccia vera, chiara nei primi metri e sempre più scura fino al nero. Prima era un colore piatto quasi nero.
- **Piattaforme sulla Gola**: hanno le ringhiere anche ai lati (senza il vecchio muro di massi si poteva cadere di sotto).
- **Mura della Corte**: seguono il pendio invece di salire a gradoni bianchi, e si fermano dove comincia la montagna.
- **Cespugli e rocce** non più grigi (mancava un'impostazione ai materiali dei modelli importati).

### Prestazioni, con sincerità
- In piazza e per le strade: 45-65 fps. Guardando la Gola con il bosco sullo sfondo: 37-45. Prima delle correzioni di stanotte la tua partita aveva scatti continui (caricamenti a vuoto) e la gente che lampeggiava; quelli sono risolti.
- I 90 fps non ci sono ancora: il prossimo lavoro è il costo delle luci e del primo passaggio di profondità.

## Cosa resta
- Il pozzo della Gola, visto dall'orlo, sembra ancora un disco scuro piatto: devo far vedere le pareti che scendono.
- La varietà della gente: per ora i tipi di cittadino sono 5, ripetuti.
- Il primo avvio dopo questo aggiornamento potrebbe essere un po più lento del solito (texture e modelli nuovi da preparare).

## Dove va il tempo (per arrivare a 90 fps)
Misurato camminando in città:
- **CPU, circa 20 ms a fotogramma.** Circa 8 ms sono dell'interfaccia di Unreal (Slate) e del ridisegno della finestra: è il costo di far girare il gioco dentro l'editor (`UnrealEditor.exe -game`). Una versione "cotta" del gioco, quella che si distribuisce, non li avrebbe. Il nostro codice pesa meno di 3 ms.
- **Scheda video**: 20 ms in piazza, fino a 37 ms guardando la Gola con il bosco.
- **Prossimo passo**: rifare la build cotta (il 13 novembre l'avevamo messa da parte), oppure alleggerire ancora luci e vegetazione. Te lo chiedo quando sei sveglio.

## Collaudo
134 prove superate su 137, nessun crash. Le tre che falliscono:
- il primo passo in avanti mentre il gioco sta ancora caricando;
- la Pietra del Ritorno: il controllo scatta troppo presto, ora che la città ha più cose da costruire;
- il borseggio, corretto dopo il collaudo.
