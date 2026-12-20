// ============================================================================
//  LA FAMIGLIA (vedi doc di progetto "la-gola-storia-famiglia"): mentre sei nella Gola, a casa il tempo passa.
//  Karma (World.Onore) negativo -> la casa marcisce (crepe, litigi, mani alzate, il fatto: un genitore morto e l'altro sparito; Mira e la cenere bianca).
//  Karma positivo e discesa profonda -> Abel sparisce dalla culla, poi sparisce Mira.
//  Tutti adulti tranne Abel. Niente di esplicito: si racconta con le battute, la casa che cambia e poche immagini forti (il sangue nel "fatto").
// ============================================================================
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "Kismet/GameplayStatics.h"

int32 AGolaGameMode::FamStage() const {
	if (FamPath == 2) return FamPositive;   // 1 Abel sparito, 2 anche Mira sparita
	return FamDegrado >= 80.f ? 4 : FamDegrado >= 60.f ? 3 : FamDegrado >= 40.f ? 2 : FamDegrado >= 20.f ? 1 : 0;
}

// un passo avanti nella Gola (un piano nuovo raggiunto): mentre scendi la casa resta a se stessa. Non conta i giorni.
void AGolaGameMode::FamilyDay() {
	if (Flags.Contains(TEXT("fam_niente")) || Flags.Contains(TEXT("finale_fatto")) || Flags.Contains(TEXT("zero_mira"))) return;
	const bool bAway = true; DaysAwayToday = false;
	const float On = World.Onore;
	if (FamPath != 2) {
		float D = bAway ? (On < -20.f ? 7.f : On < -5.f ? 4.f : On < 5.f ? 1.f : 0.f) : (On > 5.f ? -3.f : 0.f);
		{ const float Lg = (FamLegame.FindRef(TEXT("mamma")) + FamLegame.FindRef(TEXT("papa")) + MiraLegame) / 3.f; if (D > 0.f) D *= FMath::Clamp(1.f - Lg / 150.f, 0.35f, 1.2f); }   // il legame frena il degrado (non lo ferma)
		FamDegrado = FMath::Clamp(FamDegrado + D, 0.f, 100.f);
		if (FamDegrado >= 20.f) FamPath = 1;
		// il fatto: una volta sola
		if (FamDegrado >= 80.f && !Flags.Contains(TEXT("fam_fatto"))) { Flags.Add(TEXT("fam_fatto")); const bool bMammaMorta = FMath::RandBool();
			Flags.Add(bMammaMorta ? TEXT("fam_morta_mamma") : TEXT("fam_morto_papa")); Flags.Add(bMammaMorta ? TEXT("fam_sparito_papa") : TEXT("fam_sparita_mamma")); }
		// Mira: cenere bianca, poi la strada
		if (FamDegrado >= 50.f) Flags.Add(TEXT("mira_cenere")); if (FamDegrado >= 75.f) Flags.Add(TEXT("mira_strada"));
		if (FamDegrado >= 95.f && !Flags.Contains(TEXT("mira_morta"))) Flags.Add(TEXT("mira_morta"));   // karma negativo: Mira muore di overdose di cenere bianca, alla Casa del Velluto
	}
	// strada del karma positivo: chi scende in fondo con il cuore pulito perde i fratelli più piccoli
	if (FamPath != 1 && On >= 20.f && DeepestFloor >= 30) {
		if (FamPositive == 0) { FamPath = 2; FamPositive = 1; FamPosDay = DeepestFloor; }
		else if (FamPositive == 1 && DeepestFloor >= FamPosDay + 3) FamPositive = 2;   // tre piani dopo, sparisce anche Mira
	}
}

FString AGolaGameMode::FamilyLine(const FString& Who) const {
	if (Who == TEXT("fam_neonato") && Flags.Contains(TEXT("finale_fatto")))
		return TEXT("La culla è vuota. Sul legno è rimasto un segno di gesso.");
	const int32 St = FamStage(); const bool bNight = World.Hour > 21.f || World.Hour < 6.f;
	/* (30 nov, spunto di Brendon) IL FRATELLO CHE STAMATTINA NON C'ERA: prima della prima discesa la culla e vuota da anni;
	   al primo ritorno dalla Gola dentro c'e Abel e in casa tutti lo trattano come se ci fosse sempre stato. Tu non lo ricordi. */
	if (FamPath != 2 && DeepestFloor < 1 && Who == TEXT("fam_neonato")) return TEXT("La vecchia culla dove dormivate tu e Mira. È vuota da anni: la mamma la tiene lì «per ricordo».");
	if (FamPath != 2 && DeepestFloor >= 1 && St == 0 && !Flags.Contains(TEXT("fam_fatto")) && !Flags.Contains(TEXT("abel_visto"))) {   /* solo a famiglia ancora intatta: dopo il degrado contano le battute di quello stato */
		if (Who == TEXT("fam_neonato")) return TEXT("Nella culla c'è un neonato. Ti stringe il dito. La mamma sorride: «Su, saluta Abel.» Abel. Stamattina, quando sei uscito, quella culla era vuota. Ne sei sicuro.");
		if (Who == TEXT("fam_mamma")) return TEXT("Mamma: «Che faccia. Non hai mai visto tuo fratello? Prendilo in braccio, Abel non morde.»");
		if (Who == TEXT("fam_papa")) return TEXT("Papà: «Abel ha pianto tutta la notte, come ogni notte da quando è nato. Tu dormivi come un sasso.»");
		if (Who == TEXT("fam_sorella")) return TEXT("Mira: «Ma che ti prende? Abel c'è sempre stato. La Gola ti ha già fritto il cervello?»"); }
	if (FamPath == 2) {
		if (Who == TEXT("fam_neonato")) return TEXT("La culla è vuota. La coperta è ancora tiepida, e sa di sale.");
		if (Who == TEXT("fam_sorella")) return TEXT("Mira non c'è.");
		if (Who == TEXT("fam_mamma")) return St >= 2 ? TEXT("Mamma: «Prima Abel, ora Mira. Dimmi che la trovi. Dimmelo e basta, anche se non è vero.»") : TEXT("Mamma: «Abel... era nella culla. Ho chiuso gli occhi un momento. Un momento solo.»");
		return St >= 2 ? TEXT("Papà: «Ho girato tutta la città. Nessuno ha visto Mira. Nessuno. Come se non fosse mai esistita.»") : TEXT("Papà: «La porta era chiusa da dentro. Chi entra in una casa senza aprire la porta?»");
	}
	const bool bMortaM = Flags.Contains(TEXT("fam_morta_mamma")), bMortoP = Flags.Contains(TEXT("fam_morto_papa"));
	if (Who == TEXT("fam_mamma")) {
		if (bMortaM) return TEXT("Mamma è a terra. Non respira. C'è sangue sul pavimento, fino alla porta.");
		if (Flags.Contains(TEXT("fam_sparita_mamma"))) return TEXT("Mamma non c'è. Il suo scialle è rimasto sulla sedia.");
		switch (St) { case 0: return bNight ? TEXT("Mamma: «Sei tornato. Ti ho lasciato la zuppa sul fuoco.»") : TEXT("Mamma: «Mangia qualcosa prima di andare. E non scendere da solo.»");
			case 1: return TEXT("Mamma: «Non c'è più niente in dispensa. Tuo padre dice che ci pensa lui. Lo dice da una settimana.»");
			case 2: return TEXT("Mamma: «Non guardarmi così. Abbiamo litigato, succede. Tu non ci sei mai, cosa ne sai.»");
			default: return TEXT("Mamma tiene la manica abbassata sul polso. «Sono caduta. Sono caduta, va bene?»"); } }
	if (Who == TEXT("fam_papa")) {
		if (bMortoP) return TEXT("Papà è a terra, contro il tavolo. Non si muove. Il sangue è già scuro.");
		if (Flags.Contains(TEXT("fam_sparito_papa"))) return TEXT("Papà non c'è. La sua giacca manca dal chiodo.");
		switch (St) { case 0: return TEXT("Papà: «La lama tienila affilata e la testa fredda. La Gola punisce chi ha fretta.»");
			case 1: return TEXT("Papà ha l'alito che sa di grappa. «Il lavoro? Il lavoro è finito. Come tutto, qui.»");
			case 2: return TEXT("Papà: «Tua madre mi guarda come se fossi un estraneo. Forse lo sono.»");
			default: return TEXT("Papà non ti guarda. Ha le nocche spaccate. «Fuori da casa mia, se sei venuto a fare la predica.»"); } }
	if (Who == TEXT("fam_sorella")) {
		if (Flags.Contains(TEXT("mira_morta"))) return TEXT("Il letto di Mira è fatto. Nessuno ci dorme più. Sul cuscino, un po' di polvere bianca che nessuno ha avuto il coraggio di spazzare via.");
		if (Flags.Contains(TEXT("mira_strada"))) return TEXT("Mira non dorme più qui. Una vicina dice di averla vista nei bassifondi, di notte, davanti alla Casa del Velluto.");
		if (Flags.Contains(TEXT("mira_cenere"))) return TEXT("Mira ha le pupille enormi e le dita sporche di polvere bianca. «Sto bene. Sto benissimo. Hai qualche moneta?»");
		return St >= 1 ? TEXT("Mira: «Qui non si respira. Esco. Non aspettarmi.»") : TEXT("Mira: «Quando mi porti con te? So tirare con l'arco meglio di te, e lo sai.»");
	}
	return bNight ? TEXT("Abel dorme con il pugno chiuso. Respira piano. Per un attimo ti sembra che apra gli occhi e ti guardi.") : TEXT("Abel ti guarda con gli occhi enormi e afferra il tuo dito. Non lo molla.");
}

// chi c'è in casa adesso (per mettere o togliere le figure)
bool AGolaGameMode::FamilyPresent(const FString& Who) const {
	if (Who == TEXT("fam_sorella") && (Flags.Contains(TEXT("mira_morta")) ||
		Flags.Contains(TEXT("mira_pugnalata")) || Flags.Contains(TEXT("zero_mira")))) return false;
	if (FamPath == 2) { if (Who == TEXT("fam_neonato")) return true; /* la culla resta: è vuota */ if (Who == TEXT("fam_sorella")) return FamPositive < 2; return true; }
	if (Who == TEXT("fam_sorella")) return !Flags.Contains(TEXT("mira_strada"));
	if (Who == TEXT("fam_mamma")) return !Flags.Contains(TEXT("fam_sparita_mamma"));
	if (Who == TEXT("fam_papa")) return !Flags.Contains(TEXT("fam_sparito_papa"));
	return true;
}

// ============================================================================
//  TEMPO CON MIRA: cose da fare insieme quando la casa sta bene. Ogni attività lega di più e cambia le sue ultime parole nel finale.
//  1) Cucinare la sua ricetta segreta (scegli 3 ingredienti: lei ti dice se sei vicino)  2) Gara di tiro con l'arco al campo d'addestramento
//  3) "Sale e Ossa", il gioco di carte di casa (più alta o più bassa, 5 mani)  4) Passeggiata al tramonto sull'orlo della Gola (promesse)
// ============================================================================
#include "GolaDialogue.h"
namespace {
	static const TCHAR* GIngr[] = { TEXT("sale nero"), TEXT("miele della chiesa"), TEXT("radice amara"), TEXT("pepe di caldera"), TEXT("latte di capra"), TEXT("fungo lucente") };
	FGolaChoice Ch(const FString& T, const FString& F) { FGolaChoice C; C.Text = T; C.Flag = F; C.Next = -1; return C; }
}
void AGolaGameMode::MiraNode(const FString& Line, const TArray<FGolaChoice>& C) {
	FGolaNode N; N.Speaker = TEXT("Mira"); N.Line = Line; N.Choices = C; if (N.Choices.Num() == 0) N.Choices.Add(Ch(TEXT("..."), TEXT("")));
	CurDlg = FGolaDialogue(); CurDlg.Id = TEXT("mira"); CurDlg.Nodes.Add(N); DlgNode = 0;
}
void AGolaGameMode::MiraOpen() {
	const int32 St = FamStage();
	if (St >= 1 || Flags.Contains(TEXT("mira_cenere")) || FamPath == 2) { Msg(FamilyLine(TEXT("fam_sorella"))); return; }
	if (!Flags.Contains(TEXT("mira_cucina_fatta"))) { CuocaInizia(); return; }   // la prima volta si cucina insieme (obbligatorio)
	// poi ti chiede sempre la stessa cosa. E tu hai sempre da fare.
	static const TCHAR* Ask[] = { TEXT("«Allora, la zuppa? Oggi la finiamo insieme? Me l'avevi promesso.»"), TEXT("«Ho comprato il miele della chiesa. Il fungo lucente ce l'ho. Manchi solo tu. Oggi?»"),
		TEXT("«Ho tenuto il fuoco acceso tutta la sera, sai. Per la zuppa. Per te.»"), TEXT("«Dai, solo un'ora. Un'ora e poi torni giù. La zuppa non si fa da sola.»") };
	TArray<FGolaChoice> C; C.Add(Ch(TEXT("Non posso, devo tornare nella Gola"), TEXT("mira_scusa"))); C.Add(Ch(TEXT("Domani, te lo giuro"), TEXT("mira_scusa"))); C.Add(Ch(TEXT("Sono stanco... la prossima volta"), TEXT("mira_scusa")));
	MiraNode(Ask[MiraChieste % 4], C);
}
void AGolaGameMode::CuocaInizia() { CuocaFase = 0; CuocaPunti = 0; CuocaPassi = 0; CuocaT = 0.f; CuocaAgo = 0.f; CuocaFuoco = 0.f; CuocaInZona = 0.f; OpenMenu(7);
	Msg(TEXT("Mira: «Sei qui! Oggi mi aiuti con la zuppa di sale dolce, non scappi. Tu tagli, io guardo.»")); }
void AGolaGameMode::CuocaFine() {
	CloseMenu(); Flags.Add(TEXT("mira_cucina_fatta")); MiraFatte.FindOrAdd(TEXT("cucina"))++; MiraLegame = FMath::Min(100.f, MiraLegame + 10.f);
	const int32 Stelle = CuocaPunti >= 18 ? 3 : CuocaPunti >= 11 ? 2 : 1;
	static const TCHAR* Esito[] = { TEXT(""), TEXT("Mira assaggia e fa una smorfia, poi ride fino alle lacrime. «È terribile. È la cosa più terribile che abbia mai mangiato. Ma l'abbiamo fatta insieme.»"),
		TEXT("Mira assaggia, chiude gli occhi. «Quasi. Ci siamo quasi. Manca qualcosa... la prossima volta la finiamo, e la assaggi per bene.»"),
		TEXT("Mira assaggia e resta zitta. «...Non è ancora lei. Ma è vicina. La prossima volta la finiamo, e sarai il primo ad assaggiarla.»") };
	TArray<FGolaChoice> C; C.Add(Ch(TEXT("Te lo prometto: la prossima volta la finiamo e la assaggio"), TEXT("mira_prom_ricetta"))); C.Add(Ch(TEXT("Promesso, sorellina"), TEXT("mira_prom_ricetta")));
	MiraNode(FString::Printf(TEXT("%s  (%s)"), Esito[Stelle], Stelle == 3 ? TEXT("★★★") : Stelle == 2 ? TEXT("★★☆") : TEXT("★☆☆")), C);
}
FString AGolaGameMode::MiraUltimeParole() const {
	// la promessa fatta a inizio gioco, che non hai mai mantenuto
	return MiraChieste > 0 ? TEXT("«Quindi... quando torniamo a casa... la finiamo, la zuppa? Me l'avevi promesso. Tutte le volte dicevi la prossima volta...»")
		: TEXT("«Quando torniamo a casa... la finiamo la zuppa, vero? Me l'avevi promesso.»");
}
void AGolaGameMode::MiraChoose(const FString& F) {
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); DlgNode = -1;
	auto Fatta = [this](const TCHAR* K, float L) { MiraFatte.FindOrAdd(K)++; MiraLegame = FMath::Min(100.f, MiraLegame + L); World.Hour = FMath::Fmod(World.Hour + 1.5f, 24.f); };   // il tempo con lei passa davvero
	// --- cucina: tre ingredienti, il quarto è il segreto ---
	if (F == TEXT("mira_cucina")) { MiraPick.Empty(); TArray<FGolaChoice> C; for (int32 i = 0; i < 6; i++) C.Add(Ch(GIngr[i], FString::Printf(TEXT("mira_ingr_%d"), i)));
		MiraNode(TEXT("«La zuppa di sale dolce! Tre ingredienti, nell'ordine giusto. Io dico che manca sempre qualcosa. Cosa ci metto per primo?»"), C); return; }
	if (F.StartsWith(TEXT("mira_ingr_"))) { MiraPick.Add(FCString::Atoi(*F.Mid(10)));
		if (MiraPick.Num() < 3) { TArray<FGolaChoice> C; for (int32 i = 0; i < 6; i++) if (!MiraPick.Contains(i)) C.Add(Ch(GIngr[i], FString::Printf(TEXT("mira_ingr_%d"), i)));
			MiraNode(MiraPick.Num() == 1 ? FString::Printf(TEXT("«%s... interessante. E poi?»"), GIngr[MiraPick[0]]) : TEXT("«Ultimo. Pensaci bene.»"), C); return; }
		static const int32 Ricetta[3] = { 0, 1, 5 };   // sale nero, miele, fungo lucente
		int32 Ok = 0, Quasi = 0; for (int32 k = 0; k < 3; k++) { if (MiraPick[k] == Ricetta[k]) Ok++; else for (int32 j = 0; j < 3; j++) if (MiraPick[k] == Ricetta[j]) Quasi++; }
		Fatta(TEXT("cucina"), 4.f + Ok * 2.f);
		TArray<FGolaChoice> C; C.Add(Ch(TEXT("Promettimi che me la fai assaggiare quando torno dalla Gola"), TEXT("mira_prom_ricetta"))); C.Add(Ch(TEXT("Buona così"), TEXT("")));
		if (Ok == 3) { Flags.Add(TEXT("mira_ricetta_perfetta")); MiraNode(TEXT("«...È LEI. È la zuppa! Ci sei riuscito tu, non io. Ma non dirlo a nessuno, la ricetta resta mia.»"), C); if (P) { P->HP = P->MaxHP; } }
		else MiraNode(FString::Printf(TEXT("«Mh. %d al posto giusto, %d ci sono ma nel posto sbagliato. Manca qualcosa. Forse sei tu che manchi.»"), Ok, Quasi), C);
		return; }
	if (F == TEXT("mira_prom_ricetta")) { Flags.Add(TEXT("promessa_mira_ricetta")); MiraNode(TEXT("«Promesso. Promesso promesso. La prossima volta la finiamo insieme.»"), {}); return; }
	if (F == TEXT("mira_scusa")) { MiraChieste++; static const TCHAR* Ok[] = { TEXT("«Va bene. Allora la prossima volta.»"), TEXT("«...Va bene. Allora la prossima volta.»"), TEXT("«Sì, sì. Va bene. Allora la prossima volta.»"), TEXT("Mira sorride senza guardarti. «Va bene. Allora la prossima volta.»") };
		MiraNode(Ok[(MiraChieste - 1) % 4], {}); return; }
	// --- arco: lei migliora ogni volta, tu dipendi dalla mira ---
	if (F == TEXT("mira_arco")) { const int32 Volte = MiraFatte.FindRef(TEXT("arco")); const int32 Lei = FMath::RandRange(4, 7) + FMath::Min(3, Volte / 2); const int32 Tu = FMath::RandRange(3, 9);
		Fatta(TEXT("arco"), 5.f); TArray<FGolaChoice> C; C.Add(Ch(TEXT("Ti prometto la rivincita"), TEXT("mira_prom_arco"))); C.Add(Ch(TEXT("Brava"), TEXT("")));
		MiraNode(Tu > Lei ? FString::Printf(TEXT("Dieci frecce a testa. Tu %d al centro, lei %d. «Hai barato. Non so come, ma hai barato.»"), Tu, Lei) : Tu == Lei ? FString::Printf(TEXT("%d a %d. «Pari! Non vale, ancora una!»"), Tu, Lei) : FString::Printf(TEXT("Lei %d al centro, tu %d. Mira alza le braccia al cielo: «Te l'avevo detto! Meglio di te!»"), Lei, Tu), C); return; }
	if (F == TEXT("mira_prom_arco")) { Flags.Add(TEXT("promessa_mira_arco")); MiraNode(TEXT("«Rivincita, allora. Segnatelo. Io me lo segno qui.» Si tocca il cuore e ride."), {}); return; }
	// --- carte: Sale e Ossa, più alta o più bassa ---
	if (F == TEXT("mira_carte")) { MiraCarte = FMath::RandRange(1, 13); MiraPunti = 0; MiraMano = 0;
		MiraNode(FString::Printf(TEXT("«Sale e Ossa! La carta è un %d. La prossima è più alta o più bassa? Cinque mani, chi sbaglia lava i piatti.»"), MiraCarte), { Ch(TEXT("Più alta"), TEXT("mira_su")), Ch(TEXT("Più bassa"), TEXT("mira_giu")) }); return; }
	if (F == TEXT("mira_su") || F == TEXT("mira_giu")) { const int32 N = FMath::RandRange(1, 13); const bool bOk = (F == TEXT("mira_su")) ? N >= MiraCarte : N <= MiraCarte; if (bOk) MiraPunti++; MiraMano++; MiraCarte = N;
		if (MiraMano < 5) { MiraNode(FString::Printf(TEXT("%s È uscito un %d. (%d su %d) E adesso?"), bOk ? TEXT("Giusto!") : TEXT("Sbagliato!"), N, MiraPunti, MiraMano), { Ch(TEXT("Più alta"), TEXT("mira_su")), Ch(TEXT("Più bassa"), TEXT("mira_giu")) }); return; }
		Fatta(TEXT("carte"), 4.f); MiraNode(MiraPunti >= 3 ? FString::Printf(TEXT("%d su 5. «Va bene, va bene, lavo io i piatti. Ma la prossima volta mescolo io.»"), MiraPunti) : FString::Printf(TEXT("%d su 5. «Piatti! Tutti! Anche la pentola della zuppa!»"), MiraPunti), {}); return; }
	// --- passeggiata: si parla, e ci si promettono le cose ---
	if (F == TEXT("mira_passeggio")) { Fatta(TEXT("passeggio"), 6.f);
		MiraNode(TEXT("Camminate fino alla staccionata. Sotto, la Gola respira. Mira ti appoggia la testa sulla spalla. «Laggiù è buio davvero come dicono? Promettimi che torni sempre. E che un giorno torniamo qui a vedere il tramonto, noi due.»"),
			{ Ch(TEXT("Te lo prometto: torneremo a vederlo insieme"), TEXT("mira_prom_tramonto")), Ch(TEXT("Torno sempre, lo sai"), TEXT("")) }); return; }
	if (F == TEXT("mira_prom_tramonto")) { Flags.Add(TEXT("promessa_mira_tramonto")); MiraNode(TEXT("«Promesso. Non ti sto chiedendo tanto, vero? Solo un tramonto.»"), {}); return; }
}

// ============================================================================
//  VISITE A MAMMA E PAPÀ: tutte le opzioni di dialogo. Il rapporto si costruisce (o si rovina) con quello che dici e fai,
//  e il legame frena il degrado della casa. Col karma negativo le stesse opzioni rispondono sempre peggio.
// ============================================================================
void AGolaGameMode::FamTalk(const FString& Who) {
	if (!FamilyPresent(Who) || (Who == TEXT("fam_mamma") && Flags.Contains(TEXT("fam_morta_mamma"))) || (Who == TEXT("fam_papa") && Flags.Contains(TEXT("fam_morto_papa")))) { Msg(FamilyLine(Who)); return; }
	const FString Nm = Who == TEXT("fam_mamma") ? TEXT("Mamma") : TEXT("Papà"); const FString K = Who.Mid(4);
	TArray<FGolaChoice> C;
	C.Add(Ch(TEXT("Come state?"), TEXT("famd_") + K + TEXT("_come")));
	C.Add(Ch(TEXT("Ti racconto della Gola"), TEXT("famd_") + K + TEXT("_racconta")));
	C.Add(Ch(TEXT("Ti do una mano in casa (passa un'ora)"), TEXT("famd_") + K + TEXT("_aiuta")));
	C.Add(Ch(TEXT("Ti ho portato qualcosa (30 monete)"), TEXT("famd_") + K + TEXT("_regalo")));
	C.Add(Ch(TEXT("Non ho tempo, devo andare"), TEXT("famd_") + K + TEXT("_via")));
	FGolaNode N; N.Speaker = Nm; N.Line = FamilyLine(Who); N.Choices = C; CurDlg = FGolaDialogue(); CurDlg.Id = TEXT("famiglia"); CurDlg.Nodes.Add(N); DlgNode = 0;
}
void AGolaGameMode::FamChoose(const FString& F) {
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); FString K, Act; F.Mid(5).Split(TEXT("_"), &K, &Act);
	const bool bM = K == TEXT("mamma"); const FString Nm = bM ? TEXT("Mamma") : TEXT("Papà"); float& L = FamLegame.FindOrAdd(K); const int32 St = FamStage(); const bool bBad = World.Onore < -5.f;
	auto Say = [&](const TCHAR* Line) { FGolaNode N; N.Speaker = Nm; N.Line = Line; N.Choices.Add(Ch(TEXT("..."), TEXT(""))); CurDlg = FGolaDialogue(); CurDlg.Id = TEXT("famiglia"); CurDlg.Nodes.Add(N); DlgNode = 0; };
	if (Act == TEXT("come")) { L += 1.f;
		if (St == 0) Say(bM ? TEXT("«Bene, ora che sei qui. Tuo padre ha riparato la porta. Mira canta mentre cucina, non dirle che la senti.»") : TEXT("«Si tira avanti. Il lavoro c'è, il pane anche. Tu piuttosto: dormi? Hai gli occhi di chi non dorme.»"));
		else if (St == 1) Say(bM ? TEXT("«Come vuoi che stiamo. I soldi non bastano, tuo padre beve. Ma tu non preoccuparti, pensa alla Gola.»") : TEXT("«Male. Ma che te ne importa, tanto torni giù domani.»"));
		else Say(bM ? TEXT("Mamma non risponde. Si sistema i capelli davanti al livido, come se così non si vedesse.") : TEXT("«Chiedilo a tua madre come stiamo. Lei ha sempre una risposta per tutto.»")); }
	else if (Act == TEXT("racconta")) { L += bBad ? 0.5f : 3.f;
		Say(bBad ? (bM ? TEXT("«In città dicono cose brutte su di te. Che rubi. Che hai fatto male a qualcuno. Dimmi che non è vero.»") : TEXT("«La gente mi guarda per strada, per colpa tua. Racconta pure, tanto non ti credo più.»"))
			: (bM ? TEXT("Le racconti dei piani, dei mostri, della luce strana laggiù. Mamma ti ascolta con le mani in grembo, come quando eri piccolo.") : TEXT("«Il piano dieci... alla tua età io tremavo già al terzo. Sono fiero di te. Non dirlo in giro.»"))); }
	else if (Act == TEXT("aiuta")) { L += 5.f; FamDegrado = FMath::Max(0.f, FamDegrado - 4.f); World.Hour = FMath::Fmod(World.Hour + 1.f, 24.f);
		Say(St >= 2 ? TEXT("Sistemi la sedia rotta e raccogli i cocci. Nessuno dice niente, ma la stanza sembra respirare un po' meglio.") : (bM ? TEXT("Lavate i piatti insieme. Mamma canticchia. «Come quando eri piccolo. Mi mancava.»") : TEXT("Spaccate la legna insieme. Papà ride per la prima volta da giorni. «Hai le braccia di un Discensore, ormai.»"))); }
	else if (Act == TEXT("regalo")) { if (!P || P->Monete < 30) { Say(TEXT("«Non serve, non serve. Tienili tu, laggiù ti servono di più.»")); return; } P->Monete -= 30; L += 6.f; FamDegrado = FMath::Max(0.f, FamDegrado - 6.f);
		Say(bM ? TEXT("«Non dovevi... Ci compro la farina, e un po' di miele per la zuppa di Mira. Grazie, tesoro.»") : TEXT("«Trenta monete. Le metto da parte. No, niente grappa, te lo prometto.»")); }
	else { L -= 4.f; FamDegrado = FMath::Min(100.f, FamDegrado + 2.f);
		Say(St == 0 ? (bM ? TEXT("«Vai, vai. Torna presto però.»") : TEXT("«Già. Come sempre.»")) : (bM ? TEXT("«Certo. Vai pure. Noi siamo sempre qui. Più o meno.»") : TEXT("«Vattene, allora. La porta la conosci.»"))); }
	L = FMath::Clamp(L, -50.f, 100.f);
}
