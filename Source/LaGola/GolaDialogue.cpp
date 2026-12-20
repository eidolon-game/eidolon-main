#include "GolaDialogue.h"
#include "GolaContratto.h"

static FGolaChoice C(const TCHAR* T, int32 Next, const TCHAR* Race = TEXT(""), int32 Rep = 0, const TCHAR* Flag = TEXT(""), const TCHAR* Req = TEXT("")) { FGolaChoice c; c.Text = T; c.Next = Next; c.RepRace = Race; c.RepDelta = Rep; c.Flag = Flag; c.RequireFlag = Req; return c; }
static FGolaNode N(const TCHAR* S, const TCHAR* L, TArray<FGolaChoice> Ch = {}) { FGolaNode n; n.Speaker = S; n.Line = L; n.Choices = Ch; return n; }

FGolaDialogue FGolaDialogueDB::Get(const FString& Id, const TSet<FString>& F, int32 Floor) {
	FGolaDialogue D; D.Id = Id;
	if (Id == "sela") {
		if (F.Contains("sela_truth")) {
			D.Nodes = {
				N(TEXT("Sela"), TEXT("Sei tornato. Sei più grigio dell'ultima volta. Quanto ti resta, Portatore?"), { C(TEXT("Abbastanza per arrivare in fondo."), 1), C(TEXT("Non è affar tuo."), 2, TEXT("Elfi"), -3), C(TEXT("Il corvo che tieni sulla spalla... verrebbe con me?"), 3, TEXT("Elfi"), 0, TEXT("fam_corvo"), TEXT("quest_sale_done")) }),
				N(TEXT("Sela"), TEXT("In fondo c'è il Cuore. E c'è una scelta che nessuno dei tuoi ha mai avuto il coraggio di fare. Ricordati di noi, quando sarà il momento."), { C(TEXT("Lo farò."), -1, TEXT("Elfi"), 2), C(TEXT("Deciderò da solo."), -1, TEXT("Elfi"), -1) }),
				N(TEXT("Sela"), TEXT("No. Non lo è mai stato. È questo il problema di voi umani."), {}),
				N(TEXT("Sela"), TEXT("Si chiama Kaer. Vede nel buio ciò che tu non vedi. Se lo lasci morire là sotto, non tornare."), {}),
			};
		} else {
			D.Nodes = {
				N(TEXT("Sela"), TEXT("Un umano. Un umano che scende nella Gola per salvare gli umani. Dovrei ridere o aiutarti?"), { C(TEXT("Aiutami. Il Grigiore ci sta uccidendo."), 1), C(TEXT("Ridi pure. Non ho bisogno di elfi."), 3, TEXT("Elfi"), -5) }),
				N(TEXT("Sela"), TEXT("Il Grigiore non vi sta uccidendo. Vi sta restituendo. Mille anni fa i vostri re scesero là sotto e presero qualcosa che era nostro: anni. Secoli. Il mio popolo dovrebbe vivere ottocento anni. Ne viviamo duecento."), { C(TEXT("Non lo sapevo."), 2, TEXT("Elfi"), 3, TEXT("sela_truth")), C(TEXT("È una leggenda elfica."), 4, TEXT("Elfi"), -2, TEXT("sela_truth")) }),
				N(TEXT("Sela"), TEXT("Nessuno di voi lo sa. È per questo che ti aiuto: voglio che almeno uno di voi scenda sapendo cosa trova. Nelle Cripte, cerca le lapidi con il sale nero. Portamene tre."), { C(TEXT("Lo farò."), -1, TEXT(""), 0, TEXT("quest_sale")) }),
				N(TEXT("Sela"), TEXT("Allora scendi da solo, Portatore. E quando il sale ti entrerà negli occhi, ricorda chi te l'aveva detto."), {}),
				N(TEXT("Sela"), TEXT("Chiedilo alle ossa del piano dieci. Loro se lo ricordano. Vai."), {}),
			};
		}
	} else if (Id == "ghorza") {
		D.Nodes = {
			N(TEXT("Ghorza"), TEXT("I tuoi fratelli tengono i miei in catene nelle miniere di Aurenne. Dammi una ragione per non spaccarti la testa."), { C(TEXT("Non sono io a tenerli in catene."), 1), C(TEXT("Perché ti servo vivo quanto io servo te."), 2, TEXT("Orchi"), 2), C(TEXT("Provaci."), 3, TEXT("Orchi"), -5) }),
			N(TEXT("Ghorza"), TEXT("No. Ma ne mangi il pane. Sai cosa ci fanno scavare laggiù? Polvere di fata. Per le vostre pistole."), { C(TEXT("Non userò mai le pistole."), 4, TEXT("Orchi"), 3, TEXT("no_guns")), C(TEXT("Le userò se mi tengono vivo."), 4, TEXT("Orchi"), -2) }),
			N(TEXT("Ghorza"), TEXT("Finalmente uno che parla chiaro. Va bene. I demoni degli strati alti hanno un patto con il Ghar. Se scendi oltre il venti, di' che ti manda Ghorza del Clan della Zanna. Forse non ti mangiano."), { C(TEXT("Grazie."), -1, TEXT("Demoni"), 3, TEXT("ghorza_pass")) }),
			N(TEXT("Ghorza"), TEXT("...Hai fegato. Stupido, ma fegato. Torna quando sei meno stupido."), {}),
			N(TEXT("Ghorza"), TEXT("Vedremo. La Gola cambia le persone. C'è una scorciatoia: il piano otto ha un pozzo nascosto a est. Salta."), { C(TEXT("Lo cercherò."), -1, TEXT(""), 0, TEXT("shortcut_8")) }),
		};
	} else if (Id == "brannoc") {
		D.Nodes = {
			N(TEXT("Brannock"), TEXT("Forgia, riparazione, evoluzione. Pago in materiali, non in chiacchiere. Cosa vuoi?"), { C(TEXT("Ripara l'arma."), -1, TEXT(""), 0, TEXT("act_repair")), C(TEXT("Evolvi l'arma."), -1, TEXT(""), 0, TEXT("act_evolve")), C(TEXT("Perché vendi armi a tutti?"), 1) }),
			N(TEXT("Brannock"), TEXT("Perché quando la guerra finisce, uno dei due ha ancora bisogno di un fabbro. E io sarò lì. Non è cinismo, ragazzo. È sopravvivenza. I nani vivono poco, come voi. Per colpa vostra, dicono gli elfi."), { C(TEXT("Ci credi?"), 2), C(TEXT("Lasciamo perdere."), -1) }),
			N(TEXT("Brannock"), TEXT("Credo nell'acciaio. Ma ho visto il Re delle Ossa, una volta, al piano dieci. Aveva una corona umana. Fai tu."), { C(TEXT("Grazie, Brannock."), -1, TEXT("Nani"), 2), C(TEXT("Quella salamandra nella forgia... la vendi?"), 3, TEXT("Nani"), 0, TEXT("fam_salamandra"), TEXT("exam_done_once")) }),
			N(TEXT("Brannock"), TEXT("Non si vende. Ma hai passato l'esame della Gilda, quindi non sei del tutto inutile. Prendila. Morde. Ogni tanto si mette davanti ai colpi: non chiedermi perché."), {}),
		};
	} else if (Id == TEXT("brannoc_banco") && GolaContrattoRitorno(F, Floor)) {
		D.Nodes = {
			N(TEXT("Brannock"), TEXT("Dimmi. Ferro o carta?"), {
				C(TEXT("Usa la fucina."), -1, TEXT(""), 0, TEXT("t4_banco")),
				C(TEXT("Torno più tardi."), -1)
			})
		};
	} else if (Id == TEXT("brannoc_contratto") && GolaContrattoRitorno(F, Floor)) {
		const bool bGiaVisto = F.Contains(TEXT("contratto_campana")) || F.Contains(TEXT("patto_contratto"));
		FString Riga = bGiaVisto ? TEXT("Brannock riapre il contratto in nanico.") : TEXT("Brannock srotola il contratto in nanico.");
		if (F.Contains(TEXT("patto_incisione"))) Riga += TEXT(" Riconosci i segni dell’incisione col re.");
		else if (F.Contains(TEXT("patto_statua"))) Riga += TEXT(" Pensi alla mano sulla spalla di Ardovan.");
		D.Nodes = {
			N(TEXT("Brannock"), *Riga, { C(TEXT("Leggimelo."), -1, TEXT(""), 0, TEXT("t4_leggi")), C(TEXT("Non ora."), -1) }),
			N(TEXT("Brannock traduce"), TEXT("«Per il re degli uomini, una campana d’ossidiana senza batacchio.» Più sotto, due parole. «Un fagotto.»"),
				{ C(TEXT("Restituisci il contratto."), -1, TEXT(""), 0, TEXT("t4_letto")) }),
		};
	} else if (Id == "gilda") {
		D.Nodes = {
			N(TEXT("Maestra di Gilda Orwen"), TEXT("Discensore. Il tuo rango decide fin dove puoi scendere con la nostra protezione. Oltre, sei solo."), { C(TEXT("Voglio l'esame di promozione."), 1), C(TEXT("Cosa offre la Gilda?"), 2), C(TEXT("Niente, grazie."), -1) }),
			N(TEXT("Orwen"), TEXT("Scendi fino al piano più basso del tuo rango, uccidi il guardiano di quel blocco e torna vivo con la sua zanna. Se torni senza, non sei pronto. Se non torni, eri già morto."), { C(TEXT("Accetto."), -1, TEXT(""), 0, TEXT("exam_active")) }),
			N(TEXT("Orwen"), TEXT("Missioni in bacheca, sconti dai mercanti, compagni di discesa dal rango C in su. E un posto dove qualcuno scrive il tuo nome quando non torni."), { C(TEXT("Ho capito."), -1) }),
		};
	} else if (Id == "erborista") {
		D.Nodes = {
			N(TEXT("Erborista Maud"), TEXT("Erbe amare, bussole, e... questa. Una lucciola che non muore. L'ho trovata al piano tre, dentro un cranio."), { C(TEXT("La prendo."), 1, TEXT(""), 0, TEXT("fam_lucciola")), C(TEXT("No, grazie."), -1) }),
			N(TEXT("Maud"), TEXT("Fa luce e cura un po'. E quando ti siedi al fuoco, il Vuoto se ne va più in fretta. Non chiedermi cosa mangia."), {}),
		};
	} else if (Id == "spettro") {
		D.Nodes = {
			N(TEXT("???"), TEXT("...sei grigio a metà, Portatore. Metà di te è già qui sotto. Lasciala venire con te: sarà il tuo famiglio. I tuoi Doni raddoppieranno..."), { C(TEXT("...e il prezzo?"), 1), C(TEXT("Vattene."), 2, TEXT(""), 0, TEXT("spettro_refused")) }),
			N(TEXT("???"), TEXT("Il prezzo sei tu. Un pezzo al secondo. Ma che pezzi, Portatore, che pezzi."), { C(TEXT("Accetto."), -1, TEXT(""), 0, TEXT("fam_spettro")), C(TEXT("No."), -1) }),
			N(TEXT("???"), TEXT("...torno. Torno sempre."), {}),
		};
	} else if (Id == "oste") {
		static const TCHAR* Rumors[] = {
			TEXT("Dicono che il Re delle Ossa si muova di notte, tra il piano sei e il dieci. Se senti un ruggito salire, sali tu."),
			TEXT("Un Discensore di rango B è tornato ieri senza faccia. Non ferite: senza faccia. Diceva di aver visto un pellegrino."),
			TEXT("Le casse grandi nei piani bassi: se le colpisci prima di aprirle, i mimic si svegliano storditi. Un consiglio gratis."),
			TEXT("L'elfa degli esuli parla con qualcuno di notte. Qualcuno che non entra dalla porta."),
			TEXT("Sei più grigio di ieri. Lo sai, vero?"),
		};
		extern FString GolaStorieVoce(); const FString MzVs = GolaStorieVoce();   /* (21 nov) prima le voci nate dalle storie */
		D.Nodes = { N(TEXT("Oste"), MzVs.IsEmpty() ? Rumors[FMath::Clamp(Floor / 3, 0, 4)] : *MzVs, { C(TEXT("Grazie."), -1), C(TEXT("Un'altra voce."), 1) }), N(TEXT("Oste"), Rumors[FMath::RandRange(0, 4)], { C(TEXT("Basta così."), -1) }) };
	} else if (Id == "concilio") {
		D.Nodes = {
			N(TEXT("Alto Lettore del Concilio"), TEXT("Portatore. Il Patto è in fondo alla Gola. Riscrivilo per noi. Salva l'Impero, salva gli umani. Tutto il resto è rumore."), { C(TEXT("E le altre razze?"), 1), C(TEXT("Parlami della Fiamma."), 2), C(TEXT("Lo farò."), -1, TEXT("Umani"), 3, TEXT("concilio_loyal")) }),
			N(TEXT("Alto Lettore"), TEXT("Le altre razze hanno avuto mille anni. Noi ne abbiamo uno. Non confondere la pietà con la giustizia."), { C(TEXT("Forse sono la stessa cosa."), -1, TEXT("Umani"), -2, TEXT("concilio_doubt")), C(TEXT("Avete ragione."), -1, TEXT("Umani"), 2) }),
			N(TEXT("Alto Lettore"), TEXT("Quando gli dei scesero nella Gola si portarono via la luce. Ne restò una scintilla, e Re Ardovan I la accese sull'orlo del pozzo: la Fiamma Vigile. Arde lì dietro, da mille anni. Finché arde, Soglia esiste. Il grigio che vedi per le strade è la Gola che beve. Noi teniamo acceso."), { C(TEXT("E i Sette Ceri?"), 3), C(TEXT("Cosa chiede il Concilio ai fedeli?"), 4), C(TEXT("Basta così."), -1) }),
			N(TEXT("Alto Lettore"), TEXT("Sette santi che scesero con una candela in mano e non tornarono: Ilaria del Sale, Corrado dalle Mani Bruciate, Veglia, Baldo il Muto, Orsola delle Funi, Teodoro il Contatore, Noemi della Cenere. Le loro candele ardono nella Cappella. Ogni Discensore ne sceglie uno prima di scendere."), { C(TEXT("Cosa chiede il Concilio ai fedeli?"), 4), C(TEXT("Basta così."), -1) }),
			N(TEXT("Alto Lettore"), TEXT("Le Sette Veglie. Non lasciar morire un fuoco. Non ascoltare le voci che salgono dal pozzo. Non nominare gli dei scesi. La decima del sale alla Chiesa. Le Lodi all'alba, il Vespro al tramonto, il settimo giorno alla Fiamma. Nessuno scende senza il permesso del Concilio. E chi è sporco, il fuoco lo purifica."), { C(TEXT("Il fuoco... anche i roghi in piazza?"), 5), C(TEXT("Basta così."), -1) }),
			N(TEXT("Alto Lettore"), TEXT("Il rogo non è una punizione, Portatore. È una cura. Quello che la Gola ha sporcato non si lava con l'acqua. Non guardarmi così: anche tu, un giorno, chiederai di essere purificato."), { C(TEXT("Non credo."), -1, TEXT("Umani"), -1), C(TEXT("Capisco."), -1, TEXT("Umani"), 1) }),
		};
	}
	// filter choices by required flags
	for (auto& Nd : D.Nodes) Nd.Choices.RemoveAll([&](const FGolaChoice& Ch){ return !Ch.RequireFlag.IsEmpty() && !F.Contains(Ch.RequireFlag); });
	return D;
}
