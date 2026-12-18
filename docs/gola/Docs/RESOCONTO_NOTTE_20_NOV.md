# Resoconto della notte 19→20 novembre

## Cosa trovi in gioco

### Menu
- **C = Personaggio** (alla Cyberpunk): il tuo corpo vero al centro con luci da studio, gli slot ai lati con icone e rarità, il confronto con i pezzi della borsa (verde/rosso) e le otto resistenze in basso. Z/C o tasto destro del mouse per ruotare.
- **I = Inventario**. Tab o LB/RB passano tra Personaggio, Armi, Inventario e Mappa.
- Tutti i menu hanno lo stesso stile (fondo scuro, filo sottile, angoli color brace), non hanno più l'interfaccia di gioco sotto e stanno sempre dentro lo schermo.
- **Talenti (K)** sotto un cielo stellato alla Skyrim: nebulose, stelle che brillano, costellazioni luminose.
- **Abilità**: niente più scritte sovrapposte.
- **Creazione del personaggio**: grafica nuova (schede numerate, valori a scatti con le tacche, campioni di colore), la camera si avvicina al volto quando lo modifichi, pedana scura invece del disco rosa.

### Armi e combattimento
- **L'elemento si vede sempre sulla lama**: fiamme e braci (Fuoco), brina (Gelo), fulmini che corrono sulla lama e saltano fuori (Tuono), fumo viola (Vuoto), spore (Erba), gocce (Acqua). Ogni elemento ha la sua luce.
- Dietro la punta resta una **scia** a ogni fendente.
- **Animazioni fuse**: tra fermo, passo, corsa, colpi e capriola il corpo passa in dissolvenza, non più a scatti, e si piega in curva.

### Soglia
- **Case vere al posto dei cubi**, generate pezzo per pezzo:
  - piano terra in pietra, piani alti a graticcio che sporgono sulla strada;
  - tetti ripidi di coppi col timpano, comignoli;
  - finestre con gli scuri, porte con l'architrave.
- File di 2-3 case attaccate, tutte diverse.
- **Bassifondi più cupi**: pietra scura, tetti di paglia, fango, panni stesi, erbacce.
- **Botteghe** con tettoia, banco e insegna appesa.
- Gilda, locanda, botteghe e case private sono fatte allo stesso modo.
- Davanti alle case: selciato, barili, casse, secchi, lanterne.
- I campi non galleggiano più sui pendii.

### Dungeon
- **Cripte di Sale (piani 1-10) arredate**:
  - sarcofagi e bare con le candele consumate;
  - statue incappucciate e gargoyle, pilastri spezzati;
  - terra smossa, vasi, ossa.
- Luce meno slavata.

### Salvataggi
- Ora la partita si salva anche dopo la creazione del personaggio, quando scendi nella Gola e quando esci dal gioco. Prima solo falò, letto e Pietra del Ritorno.

### Prestazioni
- **GIOCA.bat** è la versione fluida:
  - non scatta più una foto ogni 2 secondi (erano quelli i piccoli scatti);
  - limite di 90 fps (il codice lo riportava sempre a 60);
  - niente illuminazione globale, risoluzione interna al 70%.
- **GIOCA_BELLO.bat** tiene la qualità piena di prima.

## Cosa serve da te
1. **Login Epic per MetaHuman**: è il corpo umano nuovo per il giocatore, al posto di quello deforme. Pelle, rig e texture li genera il servizio di Epic e chiede il tuo accesso una volta sola. Dimmi "sono al PC": apro l'editor, nel creatore MetaHuman premi "Crea rig completo" e confermi l'accesso nella pagina di Epic che si apre (in Edge). Poi faccio io: costruzione, animazioni, abiti.
2. **Launcher Epic**: aggiungi "Medieval Village Megascans Sample" (case fotografiche vere) e, se ti va, i personaggi Paragon (mostri realistici con animazioni). I clic automatici nel launcher non funzionano. La lista completa degli strumenti gratuiti è in `Docs\STRUMENTI_QUALITA.md`; tra l'altro Megascans è tornato gratuito su Fab.

## Cosa resta
- Il corpo del giocatore resta brutto finché non arriva il MetaHuman. Le chiazze sul corpo sono buchi veri nei vestiti "strappati", non un errore di disegno.
- **Corpo MetaHuman in prova: `GIOCA_PROVA_METAHUMAN.bat`**. È il corpo e il volto modello di MetaHuman, con anatomia vera e mani vere, e funziona anche senza login. Le animazioni vengono dai file Mixamo originali (pacchetto Spada e Scudo) e le ha riadattate lo strumento di Unreal: guardia, passo, corsa e attacchi ora sono naturali. Ha la pelle vera di MetaHuman (con la luce che passa sotto la pelle), occhi, denti e ciglia, e **è vestito**: tunica a maglia di ferro con maniche di cuoio, gonna di cuoio, pantaloni e stivali, presi dai personaggi medievali MakeHuman e adattati al corpo MetaHuman. Ha anche i capelli a treccia. Abiti e capelli seguono tutte le animazioni. Il volto è quello standard: quello personalizzato arriverà con il login MetaHuman.

### Soglia, mattina del 20
- Le file di case non si compenetrano più agli angoli: le case che toccherebbero un altro edificio vengono saltate e lasciano un vicolo.
- Il confine tra il fango della città e la campagna era a gradini, con fessure chiare: ora è una curva pulita.
- La campagna è un prato con sassi (texture fotografica Poly Haven) invece della sabbia beige. `GIOCA.bat` usa ancora il corpo vecchio.
- Mostri ancora stilizzati, "di plastica": servono modelli migliori (Paragon).
- Prestazioni: nelle prove automatiche Soglia resta sempre a circa 48-50 fps, anche spegnendo a turno oggetti, istanze e personaggi. Il limite non è la scena: con ogni probabilità è il rallentamento di Unreal per le finestre in secondo piano (le prove girano a priorità bassa e senza il fuoco della finestra). Con GIOCA.bat a schermo intero dovrebbe andare meglio: dimmi quanti fps vedi.
