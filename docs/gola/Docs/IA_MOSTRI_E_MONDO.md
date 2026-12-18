# IA v5: percezione, vita propria, caccia, regista della Gola

*Notte 3-4 novembre. Codice: `Source/LaGola/GolaAI.cpp`, con agganci in `GolaFoe.cpp`, `GolaGameMode.cpp`, `GolaHUD.cpp` e `GolaChest.cpp`.*

## 1. I mostri non sanno più dove sei

Prima di stanotte ogni mostro entro 16 m ti puntava, anche attraverso i muri. Adesso ognuno ha uno stato di consapevolezza:

| Stato | Cosa fa | Icona sopra la testa |
|---|---|---|
| **Ignaro** | Vive la sua vita (vedi §2) | `z` se dorme, altrimenti niente |
| **Sospetto** | Ha sentito un rumore o ti ha intravisto: si gira verso di te e fa due passi per capire | `?` giallo |
| **Allerta** | Ti vede e combatte (bande, gettoni d'attacco ed ecologia funzionano come prima) | `!` rosso |
| **Caccia** | Ti ha perso: va all'ultima posizione in cui ti ha visto e perlustra la zona, poi si arrende | `?` giallo |

### Sensi per famiglia

| Famiglia | Vista | Altro |
|---|---|---|
| Bestie | 11 m | **Fiuto** entro 4,8 m, anche dietro i muri |
| Non morti | 9,5 m | Non si stancano: cercano 10 s in più |
| Spiriti | 9 m, cono stretto | **Vedono attraverso la pietra** |
| Demoni | 16 m | Immuni al fuoco |
| Draghi | 21 m | Immuni al fuoco |
| Erranti | 5,5 m | Quasi ciechi, ma **udito doppio** |

Le élite e i capi vedono più lontano.

### Riconoscimento

- È graduale: vicino ti riconoscono in un attimo, lontano ci mettono di più.
- Se stai fermo ci mettono di più. Se stai nella luce della Selva di Brace ci mettono molto meno.
- Se ti allontani dalla vista, dopo 1,6 s (di più per i mostri furbi, `Wits`) passano a **Caccia**.

### Rumori (`NoiseTick`)

| Azione | Raggio |
|---|---|
| Passo | 3 m |
| Corsa | 7,5 m |
| Schivata | 5 m |
| Colpo di spada | 10,5 m |
| **Sparo** | **26 m**: sveglia mezzo piano |
| A cavallo | ×1,6 |

Un rumore forte e vicino manda il mostro a cercarti. Uno flebile lo rende solo sospettoso.

### Allarme

Chi ti vede per primo grida, con una frase diversa per famiglia: le bestie ringhiano, i non morti battono le ossa, gli altri gridano «Eccolo!».

L'allarme si propaga entro 15 m a chi è:
- dello stesso clan;
- della stessa specie;
- sotto lo stesso capo.

Un capo in allerta sveglia tutta la sua banda. In caccia, se il capo è furbo, i gregari **perlustrano a ventaglio** attorno all'ultima posizione nota invece di ammassarsi.

### Colpo nel sonno

Chi dorme (stato `z`) vede a un terzo della distanza e sente poco. Se lo colpisci mentre dorme, il colpo fa **danno doppio**: è il premio per chi si muove piano.

## 2. Vita propria (Ignaro)

| Routine | Chi la fa | Cosa fa |
|---|---|---|
| Vaga | Bestie ed Erranti | Gira attorno alla sua tana; le bestie annusano il terreno (animazione Eat) |
| Sentinella | 60% dei non morti | Fermo, ogni tanto si volta a scrutare |
| Dorme / siede | 30% dei mostri comuni | Animazione Sit; vede e sente meno |
| Pattuglia | Capi | Attraversano le stanze del piano a passo lento, dando ordini |
| Segue il capo | Gregari | Formazione larga dietro al capo |
| Fluttua | Spiriti | Cerchi lenti attorno al punto in cui sono morti |

Quando non combattono, i mostri camminano al 35-50% della velocità. Dopo una caccia fallita, metà di loro si stabilisce nella zona dove ti ha cercato: la mappa dei pericoli cambia mentre giochi.

## 3. Pericoli dell'ambiente: la Selva di Brace

Sui piani 11-60, con probabilità del 35%, una stanza diventa la **Selva di Brace**:
- alberi di fuoco, felci ed erba di brace, rocce di lava;
- tre luci arancioni;
- pavimento di cenere con crepe di lava.

Effetti:
- I mostri non immuni (immuni: salamandre, creature di fuoco, Surtr, demoni, draghi, boss) **bruciano** al 4% della vita al secondo e scappano verso il bordo. Puoi **attirarli dentro**.
- Il giocatore brucia piano (1,2% al secondo, non può morire così).
- Dentro la Selva i mostri ti riconoscono quasi il doppio più in fretta.

## 4. Il regista: la Gola respira (`DirectorTick`)

La **tensione** (0-1) si calcola ogni secondo da quattro fattori:
- danno ricevuto di recente;
- mostri che ti cacciano;
- vita persa;
- Vuoto.

| Fase | Cosa succede |
|---|---|
| **Quiete** | Dopo 45-75 s di calma, la Gola manda fino a 3 mostri ignari a cercarti (o ne genera uno), con un presagio: «Senti grattare, dietro la pietra.» |
| **Crescita** | La tensione sale |
| **Picco** | Niente rinforzi. Se sei sotto il 25% di vita, i codardi possono fuggire. |
| **Respiro** | 25 s senza nuovi arrivi, per curarti |

L'HUD mostra la barra "La Gola: quiete / crescita / picco / respiro".

### Eventi del bioma

Ogni 70-140 s, mai durante il picco:

| Bioma | Evento |
|---|---|
| Sale | Le lapidi sussurrano il tuo nome: rumore che sveglia il piano |
| Bosco Rovesciato | Spore: −40 stamina |
| Lago | L'acqua sale: alcuni mostri ignari si svegliano |
| Caldera | Eruzione di ghiaccio: +2 Vuoto |
| Mare Pensile | Cadi verso l'alto per un attimo |
| Pietra Viva | Le statue si sono mosse: alcuni mostri si teletrasportano attorno a te |
| Sole Nero | Eclissi: per 20 s i mostri vedono a metà distanza |
| Rovescio del Tempo | Le ferite di tutti i mostri si invertono |
| Ventre | Contrazione che ti scaraventa |
| Bocca | Deglutisce: +3 Vuoto |

## 5. Altri agganci

| Cosa | Comportamento |
|---|---|
| Mimic (scrigno) | Nasce già in allerta |
| Mostri generati "vicino al giocatore" | Partono in caccia verso di te |
| Boss, mini-boss, guardie e allucinazioni | Sempre in allerta |
| Capi | Danno ordini di battaglia solo quando sono in allerta (non più attraverso i muri) |

## 6. Mondo: Soglia e dungeon col kit di Blender

### NPC

I 13 NPC di Soglia (`SK_NPC_*`) sono corpi riggati. La figura cilindrica resta invisibile e serve per collisione e interazione.

L'animazione segue quello che fanno nella loro routine:

| Attività | Animazione |
|---|---|
| Lavora, forgia, ripara, raccoglie | Work |
| Siede, beve, prega | Sit |
| Ordina, sorveglia | Command |
| Mangia | Eat |
| Parla con te o con altri | Talk |
| Altro | Idle |

Ti seguono con lo sguardo quando sei entro 6 m.

Ho corretto anche un bug: `NpcActors` veniva svuotato **dopo** la costruzione delle figure, quindi gli NPC non si spostavano mai secondo la routine.

### Soglia

- Case, tempio e torri sono i modelli `SM_Soglia_*` scalati alle dimensioni di prima.
- Arredo della piazza: pozzo, 4 bancarelle, 8 lampioni, carro, staccionata attorno alla Gola (con il varco dell'argano libero).
- `Prop()` con colore ad alpha 0 tiene i materiali importati da Blender.

### Dungeon

- Pavimenti e muri del bioma sono **istanziati** (HISM): pochi actor, molte istanze.
- I cubi restano come collisione invisibile, quindi la navigazione e i colpi funzionano come prima.
- In ogni stanza ci sono 1-3 decorazioni del bioma, più torce a muro.

**Se i muri guardano dalla parte sbagliata dopo l'import:** console → `gola.KitYaw 180`.



### La folla di Soglia (`BuildCitizens` / `CitizensTick`)

**Quanti sono.** 6 cittadini generici riggati (`SK_Cittadino_1..6`). Di giorno ne girano circa 12 e di notte 4. Più Erranti ci sono in città, meno gente esce.

**Dove vanno.** Di giorno passeggiano tra bancarelle, pozzo e piazza; di sera si radunano attorno al fuoco del bivacco. Due cittadini fermi vicini **chiacchierano** (animazione Talk).

**Come reagiscono a te.**
- Ogni tanto, se passi vicino, uno ti saluta («Discensore. Torna vivo, stavolta.»).
- Se il tuo Grigiore è alto (sopra 60), si fanno il segno del sole e ti girano alla larga.
- Se sei ricercato o colpisci qualcuno, **scappano urlando** e qualcuno corre a chiamare la Vigilanza.

### Fauna del dungeon (`BuildFauna` / `FaunaTick`)

| Creatura | Dove | Comportamento |
|---|---|---|
| **Pipistrelli** | Colonie appese al soffitto, tranne nel Sole Nero e nella Bocca | Se passi vicino o fai rumore, tutto lo stormo si alza in volo erratico ed evita la tua testa. Poi torna al posatoio. Il primo volo di ogni colonia è un **rumore da 15 m che sveglia i mostri**: avvicinati piano. |
| **Lucciole** | Bosco Rovesciato e Lago | Fluttuano, pulsano e si scostano da te. |
| **Braci volanti** | Selva di Brace | Salgono, si spengono in alto e rinascono a terra. |

## 6b. Comportamenti unici (`UniqueTick`)

| Mostro | Comportamento |
|---|---|
| Statua che Respira | Si muove **solo quando non la guardi**: se è nella tua visuale diventa pietra, animazione compresa. Quando ti giri corre al 170%. |
| Granchio di Soffitto, Medusa Pendula | Aspettano **appesi al soffitto**. Quando passi sotto ti cadono addosso, con un colpo pesante. |
| Ombra Staccata | Invisibile oltre 6,5 m. Quando ti caccia, ogni 9 s **riappare nella tua ombra**, dietro di te. |
| Falena Nera | Attratta dalla luce: ronza attorno alla Selva di Brace. Se ci entri, ti attacca. |
| Vecchio Bambino | Non combatte. Scappa e **piange**: il pianto è un rumore da 24 m che richiama tutto il piano. |
| Clessidra Vivente | La prima volta che scende sotto metà vita **riavvolge il tempo**: vita piena, torna alla sua tana. |
| Eco Solido | Ti restituisce il 30% di ogni colpo che riceve, un attimo dopo, ed è imparabile. |
| Il Tuo Riflesso | Se pari, para anche lui: recupera metà del danno. |
| Cieco Luminoso | Non vede niente, ma sente al triplo. Muoviti piano. |


## 6c. Fasi dei boss (`BossPhaseTick`)

Ogni boss e mini-boss cambia fase due volte. Ogni padrone della Gola ha una frase propria per ogni fase («Ho visto questo momento mille volte. Muori sempre qui.» → «...Non in questa. Perché non in questa?»).

| Soglia di vita | Fase | Effetti | Effetto visivo |
|---|---|---|---|
| 2/3 | Ferito | Chiama rinforzi dal suo piano (3, oppure 1 se è un mini-boss), che arrivano già sapendo dove sei. +15% velocità. | Onda d'urto |
| 1/3 | Disperazione | Danni +20%, ricarica −30%, preparazione −15%, non fugge più. Aura rossa larga. | Colonna di fuoco |

## 6d. Tattiche dei furbi (`TacticsTick`, GolaAI.cpp)

Solo i cacciatori solitari con **Wits 3** (Jorogumo, Strzyga, Annis, Yuki-onna, Pellegrino Senza Volto, Il Tuo Riflesso, Ombra Staccata,
Mantide di Quarzo, Discensori, Kelpie, Each-uisge, Qalupalik, Soldato di Domani, Sirena Rovescia, Berretto Rosso, Esploratore Smarrito).
Mai i boss, mai chi ha un capo (lì comanda il capo con i suoi ordini, Imboscata inclusa).

- **Imboscata solitaria**: in Caccia non ti viene incontro. Cerca un punto a 3-7 m da dove ti ha sentito, *senza* linea di vista
  su quel punto (dietro un angolo o una colonna), si acquatta e aspetta 10-18 s. Se sbuchi entro 6,5 m: "X esce dall'ombra" e il primo
  colpo ha il preavviso ridotto a un terzo. Se non arrivi, si stanca e torna a cercarti.
- **Esca sulle punte**: in combattimento, se c'è una piastra a punte carica entro 9 m, si piazza **dall'altra parte della piastra**
  rispetto a te e ti fa cenno di avvicinarti. Se la attraversi per inseguirlo, le punte salgono sotto di te. Si riposiziona mentre ti
  muovi; molla dopo 9 s, se la piastra scatta o se è sotto il 30% di vita.
- Le trappole (corridoi, `BuildTraps`) feriscono i mostri con Wits < 2: gli stupidi ci cadono, i furbi le usano contro di te.

## 6e. Forme evolute dei boss

Quando un boss evolve (`Evolve`) ora cambia **corpo**: ogni forma evoluta ha un suo SK_ (vedi `Docs/Anteprime/forme_evolute*.jpg`),
con le stesse ossa e animazioni della forma base. Alla trasformazione: cerchio runico a terra, colonna di fuoco freddo, onda d'urto,
un rumore che sveglia mezzo piano e l'urlo (`Command`). Se l'asset evoluto manca, `Build` ricade sul corpo base.

## 6f. Nemesi (`NemesisOnPlayerDied` / `SpawnNemeses` / `NemesisTick`, GolaAI.cpp)

Il mostro che ti uccide non torna nel mucchio.
- Se muori colpito da un mostro negli ultimi 8 secondi (non un boss), quel mostro prende un nome: "Ghoul Spezzalame",
  "Lupo di Basalto che Ride"... Il titolo dipende a volte dalla tua classe (Mangiafrecce, Rompiscudi, che Non Teme il Tuono).
  Viene salvato con il mondo (`World.Nemeses`).
- Quando torni sul suo piano è lì, lontano dalle scale: élite, aura viola, +35% vita e +20% danno per ogni volta che ti ha ucciso,
  furbo (imboscate, esche) e non scappa. Sui piani accanto c'è il 50% di probabilità: ti sta cercando.
- Appena ti vede ti deride. Quando è vicino compare la sua barra in basso ("Nemesi — ...").
- Se ti uccide ancora diventa più forte; alla terza volta diventa "Flagello di Soglia".
- Se lo uccidi: 4 volte l'esperienza, +3 onore, e Soglia lo saprà.
- Al massimo 6 nemesi vive: la più vecchia viene dimenticata.

## 6g. Colpi di stato nelle bande (`LeadWarband` / `HurtBy`, GolaFoe.cpp)

Un capo (rango 1) che segue un re (rango 2) può tradirlo. Succede se il re è sotto il 40% di vita, il capo è sopra il 60%,
con una probabilità che cresce con la sua astuzia.
- Il capo urla "La corona è mia!" e metà dei gregari del re passa con lui. Le due fazioni si attaccano (rancore reciproco,
  che scavalca la regola "stesso clan non si attacca").
- Se l'usurpatore uccide il re ne prende il rango, il carisma e l'aura, +30% vita massima, e tutta la banda lo segue.
- Il giocatore può approfittare del caos, o aspettare e affrontare il vincitore indebolito.

## 6h. Fughe e ritorni (`RallyAfterFlight`, GolaFoe.cpp)

Un mostro che scappa (codardo ferito, o rotta dopo la morte del capo) si cura mentre fugge. Quando si ferma (oltre metà vita o a 25 m)
raduna fino a tre simili nei dintorni (stessa specie, stesso clan, a volte stessa famiglia). Li porta in Caccia verso il punto in cui ti ha visto
l'ultima volta: "Il Goblin che era scappato torna, e non è solo."

## 6i. Sentire l'IA (`GolaAudio.h`, hook in GolaAI.cpp / GolaFoe.cpp)

Ogni stato di percezione ha un suono, così capisci cosa pensa il mostro anche senza guardare il `?`/`!`:
- **Ignaro, nel buio**: ogni 9-20 s un verso lontano e basso dai mostri che non hai ancora visto (entro 19 m): il piano è abitato, e dalla direzione capisci dove.
- **Ignaro → Sospetto**: un verso basso e piano (si gira verso dove crede tu sia).
- **Sospetto → Allerta** (la prima volta): il verso d'allarme vero. I goblin urlano (e l'urlo corre: la banda passa in Caccia), bestie e draghi ruggiscono, il resto ringhia più grave. I grossi (scala > 1,4) sono più forti.
- **Passi pesanti**: i mostri grossi (scala > 1,5) e i boss si sentono arrivare: tonfi al ritmo del passo, più gravi quanto più sono grandi.
- **Attacco pesante in caricamento**: boss, mini-boss e mostri grossi ruggiscono prima di colpire → hai una finestra sonora per la parata o il roll.
- **Boss che ti vede**: corno di guerra (2D, lo senti ovunque sul piano).
- **Colpito**: carne o pietra/osso (statue, golem, scheletri, Re delle Ossa); **morto**: un rantolo che scende, più grave e lento per i boss.
- **Ambiente**: ogni bioma ha il suo loop; la Selva di Brace crepita in 3D, quindi la senti prima di vederla (e i mostri ti vedono prima dentro la luce: vale la pena ricordarlo).

## 7. Da provare per primo

1. Compila. GolaAI.cpp è nuovo: Unreal lo prende da solo.
2. Esegui `Content/Python/gola_import3.py`. Reimporta solo gli FBX cambiati.
3. Entra al piano 1 camminando piano: dovresti vedere i ratti annusare il terreno e i goblin dormire (`z`).
4. Spara un colpo: tutto il piano dovrebbe venire a cercarti (`?`).
5. Nemesi: fatti uccidere da un mostro qualsiasi (non un boss), rientra a Soglia e riscendi allo stesso piano. Dovrebbe esserci la sua risata nel messaggio, poi la barra "Nemesi — ..." quando ti trova.
6. Tattiche: ai piani della Jorogumo o della Strzyga, fatti sentire senza farti vedere. Il mostro dovrebbe aspettarti dietro un angolo invece di venirti incontro. Vicino a una piastra a punte, prova a inseguire un furbo.
7. Colpo di stato: nei piani dei goblin porta il Re sotto il 40% di vita senza ucciderlo, e lascia vivo un Hobgoblin. Prima o poi uno lo tradisce.
8. Fughe: ferisci un goblin finché scappa, poi aspetta: dovrebbe tornare con dei compagni.
9. Trappole: i ratti e i goblin stupidi ci finiscono dentro; boss e furbi no.
