// GILDA DEI DISCENSORI: bacheca delle missioni divise per rango, esami di promozione, negozio dell'erborista.
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "Kismet/GameplayStatics.h"
#include "EngineUtils.h"

int32 AGolaGameMode::ShopPrice(int32 Base, AGolaCharacter* P) const { return FMath::Max(1, FMath::RoundToInt(Base * (1.f - 0.05f * (P ? (int32)P->Rank : 0)) * (P ? FGolaPerks::MulPrezzo(P->Pg) : 1.f) * (P && P->HasPerk("occhio_del_mercante") ? 0.9f : 1.f))); }

void AGolaGameMode::OpenMenu(int32 Kind) {
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (Kind == 1) RefreshBoard(P);
	MenuKind = Kind; MenuSel = 0;
}

static int32 FloorForRank(int32 R) { static const int32 F[] = { 5, 8, 10, 15, 20, 30, 60 }; return F[FMath::Clamp(R, 0, 6)]; }


// ---------------- STORIE DELLE MISSIONI ----------------
// Ogni missione ha chi la chiede e perché: la bacheca mostra la premessa, la consegna l'epilogo (e chi l'ha chiesta se lo ricorda).
// Segnaposto: {N} quantità, {T} bersaglio, {F} piano. Mask = tipi compatibili (1 taglia, 2 caccia, 4 recupero, 8 discesa).
struct FGolaStory { const TCHAR* Giver; int32 Mask; const TCHAR* Npc; const TCHAR* Premise; const TCHAR* Outro; };
static const FGolaStory GStories[] = {
	{ TEXT("La famiglia Varro"), 1|2, TEXT(""), TEXT("Il figlio dei Varro è sceso al piano {F} con una lanterna e una promessa. È tornata solo la lanterna. Il padre non chiede vendetta: chiede che quei piani facciano meno paura."), TEXT("Il vecchio Varro ti stringe la mano troppo a lungo. «Allora qualcosa laggiù muore, ogni tanto.» Appende la lanterna sopra la porta, spenta.") },
	{ TEXT("La famiglia Varro"), 4|8, TEXT(""), TEXT("La madre dei Varro vuole sapere com'è il piano {F}. Non per scendere: per smettere di immaginarlo ogni notte."), TEXT("Le racconti del piano. Lei ascolta senza piangere, poi ti chiede di raccontarlo di nuovo, più piano.") },
	{ TEXT("La Chiesa della Fiamma Vigile"), 1|4, TEXT("padre_aldo"), TEXT("Padre Aldo dice che la Gola «si nutre di ciò che lasciamo vivere». Vuole {N} prove che il Concilio non è solo parole. Paga in monete benedette, che pesano uguali alle altre."), TEXT("Padre Aldo conta le prove con le labbra strette. «Il Concilio ringrazia.» Poi, più piano: «Io no. Io ho paura di quanto sei bravo.»") },
	{ TEXT("La Chiesa della Fiamma Vigile"), 2|8, TEXT("padre_aldo"), TEXT("La chiesa ha bisogno di sapere se {T} sente dolore. Una domanda di teologia, dicono. Servono {N} risposte."), TEXT("Il sacerdote annota qualcosa nel libro nero e lo chiude prima che tu possa leggere. «Sentono. Ora lo sappiamo.»") },
	{ TEXT("Una vedova del quartiere basso"), 1|2, TEXT("vedova_irma"), TEXT("La vedova Irma non dice il nome di suo marito. Dice solo «piano {F}» e «{N}», e ti guarda come si guarda un attrezzo."), TEXT("Irma prende le monete dalla tasca del grembiule, una alla volta. «Non basta. Non basterà mai. Ma stanotte dormo.»") },
	{ TEXT("Una vedova del quartiere basso"), 4, TEXT("vedova_irma"), TEXT("Irma vuole {N} pezzi della Gola. Non dice cosa ne farà. In casa sua c'è odore di cera e di aceto."), TEXT("Irma mette i materiali in una scatola e la inchioda. «Così non tornano giù.» Non sai se sta parlando dei materiali.") },
	{ TEXT("I mercanti di sale"), 4|1, TEXT("oste"), TEXT("Il sale nero vale più dell'argento, a Soglia, e i mercanti hanno fretta. Garin l'Oste fa da garante: «Se torni, il primo giro è mio.»"), TEXT("I mercanti pesano la merce due volte e pagano una sola, a malincuore. Garin mantiene la parola: il boccale è caldo e la birra no.") },
	{ TEXT("I mercanti di sale"), 8|2, TEXT("oste"), TEXT("Una carovana vuole aprire una via fino al piano {F}. Serve qualcuno che ci arrivi e torni per dire che è possibile."), TEXT("«Possibile» non è la parola che usi con loro. Usi «vivo». Pagano lo stesso, e aggiungono il tuo nome alla mappa.") },
	{ TEXT("La Vigilanza"), 1|2, TEXT("dorn"), TEXT("Il capitano Dorn vuole i numeri, non le storie: {N}, entro il piano {F}. «Meno mostri sotto, meno disertori sopra.»"), TEXT("Dorn firma il foglio senza alzare gli occhi. «Buon lavoro.» È la prima volta che lo dice a qualcuno che non indossa la divisa.") },
	{ TEXT("La Vigilanza"), 8, TEXT("dorn"), TEXT("Una pattuglia è scesa al piano {F} e non ha mandato segnali. Dorn non manda altri uomini: manda te."), TEXT("Trovi solo i loro elmi, in fila, puliti. Dorn li fa appendere in caserma. Ti paga il doppio e non chiede altro.") },
	{ TEXT("Brannock il fabbro"), 4|2, TEXT("brannoc"), TEXT("Brannock ha un'idea per una lama che non si spezza. Gli servono {N} pezzi della Gola e nessuna domanda. «Le domande arrugginiscono.»"), TEXT("Brannock rigira un pezzo tra le dita e grugnisce. È il grugnito buono. «Torna tra qualche giorno. Forse ti faccio vedere.»") },
	{ TEXT("Brannock il fabbro"), 1, TEXT("brannoc"), TEXT("La forgia trema ogni notte: qualcosa scava verso l'alto dal piano {F}. Brannock vuole lavorare in pace."), TEXT("Quella notte la forgia è silenziosa. Brannock ti lascia sul bancone un chiodo d'acciaio nanico, senza dire niente. Vale più delle monete.") },
	{ TEXT("Gli esuli elfi"), 2|1, TEXT("sela"), TEXT("Sela dice che {T} un tempo cantava. Gli esuli non vogliono che muoia: vogliono che smetta di soffrire. Per loro è la stessa cosa, per te forse no."), TEXT("Sela non conta le monete. Ti chiede come sono morti. Le rispondi «in fretta» e lei ti crede, o finge di crederti.") },
	{ TEXT("Gli esuli elfi"), 8|4, TEXT("sela"), TEXT("Gli esuli cercano una radice che cresce solo al piano {F}. Con quella, dicono, i bambini smettono di sognare la Gola."), TEXT("Sela pianta la radice in un vaso crepato. «Vedremo stanotte.» La mattina dopo un bambino elfo ti saluta dalla finestra. Ha dormito.") },
	{ TEXT("Un Discensore ferito"), 2|1, TEXT(""), TEXT("Un Discensore di rango alto ha una gamba sola e una lista lunga. In cima c'è {T}. «Non posso più scendere. Tu sì.»"), TEXT("Il Discensore cancella una riga con il carbone. Poi ti offre di cancellarne un'altra, la prossima volta. La lista è ancora lunga.") },
	{ TEXT("Un Discensore ferito"), 8|4, TEXT(""), TEXT("«Al piano {F} ho lasciato una cosa. Non andare a prenderla. Vai solo a vedere se c'è ancora.» Non vuole dire cosa."), TEXT("Gli dici che c'era. Lui sorride come chi ha perso una scommessa che sperava di perdere, e ti paga senza contare.") },
	// --- seconda serie (5 nov): aggiunte in coda, gli indici salvati restano validi ---
	{ TEXT("La famiglia Varro"), 2|1, TEXT(""), TEXT("La figlia minore dei Varro ha visto {T} in sogno, con la faccia di suo fratello. Il padre ti paga perché il sogno abbia una fine: {N} volte."), TEXT("La ragazza ti guarda dalla finestra e chiude la tenda. Il padre dice che stanotte non ha urlato. È già qualcosa.") },
	{ TEXT("La Chiesa della Fiamma Vigile"), 8, TEXT("padre_aldo"), TEXT("Al piano {F} c'era una cappella dei primi Discensori. Padre Aldo vuole sapere se l'altare è ancora in piedi. «Non toccarlo. Guardalo e basta.»"), TEXT("Gli dici che l'altare è in piedi, ma girato verso il basso. Padre Aldo resta zitto a lungo, poi spegne una candela.") },
	{ TEXT("Una vedova del quartiere basso"), 8|2, TEXT("vedova_irma"), TEXT("Irma ha trovato una lettera del marito, scritta dal piano {F}. Dice che laggiù «si sente il mare». Vuole sapere se è vero."), TEXT("Le dici del rumore. Irma annuisce. «Allora non mentiva. Era l'unica cosa su cui non mentiva mai.»") },
	{ TEXT("I mercanti di sale"), 2, TEXT("oste"), TEXT("Qualcosa mangia i muli delle carovane prima ancora che scendano. I mercanti dicono che è {T}. Garin dice che è colpa dei mercanti. Pagano tutti e due: {N}."), TEXT("Garin versa due boccali, uno per te e uno per il mulo che non c'è più. «Ai soci che scalciano.»") },
	{ TEXT("La Vigilanza"), 4, TEXT("dorn"), TEXT("Dorn ha perso un registro: i nomi dei disertori della Gola. «È caduto. Laggiù.» Ti servono {N} pezzi del piano per provare dove sei stato."), TEXT("Dorn controlla i pezzi uno per uno. «Il registro?» Scuoti la testa. Lui sembra sollevato, e non capisci perché.") },
	{ TEXT("Brannock il fabbro"), 8, TEXT("brannoc"), TEXT("Brannock giura che al piano {F} c'è una vena di ferro che canta. «Non portarmela. Ascoltala. Dimmi che nota fa.»"), TEXT("Gli fischi la nota. Brannock la ripete col martello sull'incudine, piano, fino a notte. Non ti paga subito: dice che sta ancora ascoltando.") },
	{ TEXT("Gli esuli elfi"), 1, TEXT("sela"), TEXT("Un cacciatore di Soglia vende pelli di {T} come «pelli d'elfo». Sela vuole che le bestie finiscano prima delle pelli: {N}."), TEXT("Sela brucia l'ultima pelle davanti al banco del cacciatore. Lui non dice niente. Gli esuli, per una sera, cantano.") },
	{ TEXT("Un Discensore ferito"), 1|4, TEXT(""), TEXT("Il vecchio Discensore ha una scommessa aperta con la Gola: {N} prima dell'inverno. «Non posso perderla. Ho scommesso l'altra gamba.»"), TEXT("Ride così forte che deve sedersi. «Vinta! Glielo dico io, alla Gola. Stasera, quando mi ascolta.»") },
};
FString AGolaGameMode::QuestStory(const FGolaQuest& Q, bool bOutro) const {
	if (Q.Type == 4) return bOutro ? FString(TEXT("Orwen ti guarda come si guarda una lama nuova: per capire quanto durerà.")) : FString(TEXT("Orwen non spiega gli esami. «La Gola non avvisa. Nemmeno io.»"));
	if (Q.Story < 0 || Q.Story >= (int32)UE_ARRAY_COUNT(GStories)) return FString();
	FString S = bOutro ? GStories[Q.Story].Outro : GStories[Q.Story].Premise;
	return S.Replace(TEXT("{N}"), *FString::FromInt(Q.Need)).Replace(TEXT("{T}"), *Q.Target).Replace(TEXT("{F}"), *FString::FromInt(Q.Floor));
}
static int32 PickStory(const FString& Giver, int32 Type) {
	const int32 Bit = 1 << FMath::Clamp(Type, 0, 3); TArray<int32> Ok, Any;
	for (int32 i = 0; i < (int32)UE_ARRAY_COUNT(GStories); i++) { if (Giver == GStories[i].Giver) { Any.Add(i); if (GStories[i].Mask & Bit) Ok.Add(i); } }
	if (Ok.Num()) return Ok[FMath::RandRange(0, Ok.Num() - 1)]; if (Any.Num()) return Any[FMath::RandRange(0, Any.Num() - 1)]; return -1;
}

FGolaQuest AGolaGameMode::MakeQuest(int32 R, AGolaCharacter* P) {
	FGolaQuest Q; Q.Rank = R;
	static const TCHAR* Givers[] = { TEXT("La famiglia Varro"), TEXT("La Chiesa della Fiamma Vigile"), TEXT("Una vedova del quartiere basso"), TEXT("I mercanti di sale"), TEXT("La Vigilanza"), TEXT("Brannock il fabbro"), TEXT("Gli esuli elfi"), TEXT("Un Discensore ferito") };
	Q.Giver = Givers[FMath::RandRange(0, UE_ARRAY_COUNT(Givers) - 1)];
	const int32 Top = FloorForRank(R); Q.Floor = FMath::Clamp(Top - FMath::RandRange(0, 3), 1, 100);
	Q.Type = FMath::RandRange(0, 3);
	if (Q.Type == 1) {   // caccia: una specie che vive davvero a quel piano
		TArray<FString> Names; for (const FGolaMobDef& M : Mobs) if (M.Weight(Q.Floor) > 0.f && !Names.Contains(M.Name)) Names.Add(M.Name);
		if (Names.Num() == 0) Q.Type = 0; else { Q.Target = Names[FMath::RandRange(0, Names.Num() - 1)]; Q.Need = 2 + R / 2 + FMath::RandRange(0, 2); Q.Title = FString::Printf(TEXT("Caccia: %d × %s (intorno al piano %d)"), Q.Need, *Q.Target, Q.Floor); }
	}
	if (Q.Type == 0) { Q.Need = 5 + R * 2 + FMath::RandRange(0, 3); Q.Title = FString::Printf(TEXT("Taglia: %d mostri dal piano %d in giù"), Q.Need, Q.Floor); }
	if (Q.Type == 2) { Q.Need = 4 + R * 2 + FMath::RandRange(0, 2); Q.Title = FString::Printf(TEXT("Recupero: %d materiali della Gola"), Q.Need); }
	if (Q.Type == 3) { Q.Floor = FMath::Min(100, Top); Q.Need = 1; Q.Title = FString::Printf(TEXT("Discesa: raggiungi il piano %d e torna vivo"), Q.Floor); }
	Q.Story = PickStory(Q.Giver, Q.Type);
	const float Mul = 1.f + R * 0.7f;
	Q.Pay = FMath::RoundToInt((30 + Q.Need * 8 + Q.Floor * 3) * Mul); Q.Pts = FMath::RoundToInt((40 + Q.Need * 6 + Q.Floor * 2) * (1.f + R * 0.5f));
	return Q;
}
FGolaQuest AGolaGameMode::MakeExam(AGolaCharacter* P) {
	FGolaQuest Q; Q.Type = 4; Q.Rank = (int32)P->Rank; Q.Floor = FMath::Min(100, FloorForRank(Q.Rank)); Q.Need = 6 + Q.Rank; Q.Giver = TEXT("Orwen, maestra della Gilda");
	Q.Target = RankName(Q.Rank + 1);
	Q.Title = FString::Printf(TEXT("ESAME per il rango %s: uccidi %d mostri al piano %d o più in basso"), *Q.Target, Q.Need, Q.Floor);
	Q.Pay = 50 + 40 * Q.Rank; Q.Pts = 0; return Q;
}
int32 AGolaGameMode::PianoMissione(int32 Dopo) const {
	TArray<int32> F; for (const FGolaQuest& Q : Quests) if (!Q.Done() && Q.Type != 2) F.AddUnique(FMath::Clamp(Q.Floor, 1, 100)); F.Sort();
	for (int32 x : F) if (x > Dopo) return x; return F.Num() ? F[0] : 0;
}
void AGolaGameMode::RefreshBoard(AGolaCharacter* P) {
	if (!P) return;
	const int32 Where = InteriorKind == TEXT("avamposto") ? FMath::Clamp(AvampostoN, 1, 4) : 0;
	const bool bNewDay = BoardDay != World.Day || BoardWhere != Where;
	if (bNewDay || Board.Num() == 0) { BoardDay = World.Day; BoardWhere = Where; Board.Empty(); static const int32 Off[] = { -1, 0, 0, 0, 1, 1, 2 };
		for (int32 i = 0; i < (int32)UE_ARRAY_COUNT(Off); i++) { FGolaQuest Q = MakeQuest(FMath::Clamp((int32)P->Rank + Off[i], 0, 6), P);
			if (Where > 0) {   // SEDE DELLA GILDA DELL'AVAMPOSTO: lavori nei piani sotto di te, pagati molto meglio di quelli di Soglia
				static const TCHAR* Sedi[] = { TEXT("La sede della Gilda all'Avamposto"), TEXT("La sede della Gilda al Rifugio dei Fonditori"), TEXT("La sede della Gilda al Mercato dei Muti"), TEXT("La sede della Gilda all'Ultima Lanterna") };
				Q.Giver = Sedi[Where - 1]; Q.Floor = FMath::Clamp(Where * 20 + FMath::RandRange(1, 18), 1, 100);
				if (Q.Type == 1) { TArray<FString> Names; for (const FGolaMobDef& M : Mobs) if (M.Weight(Q.Floor) > 0.f && !Names.Contains(M.Name)) Names.Add(M.Name); if (Names.Num()) Q.Target = Names[FMath::RandRange(0, Names.Num() - 1)]; else Q.Type = 0; }
				Q.Need += Where; const float K = 1.5f + 0.75f * Where;
				Q.Pay = FMath::RoundToInt(Q.Pay * K + Q.Floor * 6); Q.Pts = FMath::RoundToInt(Q.Pts * (1.2f + 0.4f * Where));
				Q.Title = Q.Type == 1 ? FString::Printf(TEXT("Caccia: %d × %s (intorno al piano %d)"), Q.Need, *Q.Target, Q.Floor) : Q.Type == 2 ? FString::Printf(TEXT("Recupero: %d materiali della Gola"), Q.Need)
					: Q.Type == 3 ? FString::Printf(TEXT("Discesa: raggiungi il piano %d e torna vivo"), FMath::Min(100, Q.Floor + 2)) : FString::Printf(TEXT("Taglia: %d mostri dal piano %d in giù"), Q.Need, Q.Floor);
				if (Q.Type == 3) Q.Floor = FMath::Min(100, Q.Floor + 2);
				Q.Title = TEXT("[Avamposto] ") + Q.Title; }
			Board.Add(Q); }
		// TAGLIA SU UN PADRONE: i padroni uccisi non tornano, a meno che la Gilda non metta una taglia (allora tornano nella loro tana)
		{ TArray<int32> Morti; for (int32 b = 0; b < Brains.Num() && b < Bosses.Num(); b++) if (!Brains[b].bAlive && Bosses[b].LairFloor <= FMath::Max(1, DeepestFloor) && (Where == 0 || (Bosses[b].LairFloor > (Where - 1) * 20 && Bosses[b].LairFloor <= Where * 20 + 20))) Morti.Add(b);
		  bool bGia = false; for (const FGolaQuest& Q0 : Quests) if (Q0.Type == 5) bGia = true;
		  if (Morti.Num() && !bGia && FMath::FRand() < (Where > 0 ? 0.6f : 0.35f)) { const int32 b = Morti[FMath::RandRange(0, Morti.Num() - 1)]; FGolaQuest Q; Q.Type = 5; Q.Rank = FMath::Clamp((int32)P->Rank, 0, 6);
			Q.Target = Bosses[b].Name; Q.Floor = Bosses[b].LairFloor; Q.Need = 1; Q.Giver = Where > 0 ? TEXT("La sede della Gilda dell'avamposto") : TEXT("Orwen, maestra della Gilda");
			Q.Pay = 400 + Q.Floor * 40 * (Where > 0 ? 2 : 1); Q.Pts = 300 + Q.Floor * 10; Q.Title = FString::Printf(TEXT("TAGLIA: %s è tornato nella sua tana (piano %d)"), *Q.Target, Q.Floor); Q.Story = -1; Board.Insert(Q, 0); } }
		Board.Sort([](const FGolaQuest& A, const FGolaQuest& B) { return A.Rank < B.Rank; }); }
	// esame: appare quando hai i punti del rango successivo (e non lo stai già facendo)
	const bool bReady = (int32)P->Rank < 6 && P->GuildPoints >= RankPoints((int32)P->Rank + 1);
	bool bHasExam = false; for (const FGolaQuest& Q : Quests) if (Q.Type == 4) bHasExam = true; for (const FGolaQuest& Q : Board) if (Q.Type == 4) bHasExam = true;
	if (bReady && !bHasExam) Board.Insert(MakeExam(P), 0);
}
bool AGolaGameMode::AcceptQuest(int32 Bi, FString& Why) {
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P || !Board.IsValidIndex(Bi)) return false;
	const FGolaQuest& Q = Board[Bi];
	if (Q.Rank > (int32)P->Rank) { Why = FString::Printf(TEXT("Serve il rango %s. Tu sei %s: sali di rango con le missioni e l'esame."), *RankName(Q.Rank), *RankName((int32)P->Rank)); return false; }
	if (Quests.Num() >= MaxQuests) { Why = TEXT("Hai già 3 missioni: consegnane una prima di prenderne altre."); return false; }
	if (Q.Type == 5) for (int32 b = 0; b < Brains.Num() && b < Bosses.Num(); b++) if (Bosses[b].Name == Q.Target) {   // la taglia lo riporta in vita: torna nella sua tana, più forte
		FBossBrain& Br = Brains[b]; Br.bAlive = true; Br.Floor = Bosses[b].LairFloor; Br.bTraveling = false; Br.bRoaming = false; Br.bEvolved = true;
		Msg(FString::Printf(TEXT("La Gilda conferma: %s è tornato nella sua tana al piano %d. Più grosso di prima."), *Q.Target, Q.Floor)); }
	Quests.Add(Q); if (Q.Type == 3 && DeepestFloor >= Q.Floor && Quests.Last().Have == 0) {}   // la discesa conta solo da ora
	Board.RemoveAt(Bi); Why = TEXT("Missione accettata: ") + Q.Title; return true;
}
bool AGolaGameMode::TurnIn(int32 Qi, FString& Why) {
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P || !Quests.IsValidIndex(Qi)) return false;
	FGolaQuest& Q = Quests[Qi];
	if (Q.Type == 2) { int32 Tot = 0; for (auto& Kv : Materials) Tot += Kv.Value; Q.Have = FMath::Min(Tot, Q.Need); }
	if (!Q.Done()) { Why = FString::Printf(TEXT("Non è finita: %d/%d."), Q.Have, Q.Need); return false; }
	if (Q.Type == 2) { int32 Left = Q.Need; for (auto& Kv : Materials) { const int32 T = FMath::Min(Kv.Value, Left); Kv.Value -= T; Left -= T; } }
	if (Flags.Contains(TEXT("succubi_stanco")) && Q.bValeSuccubi) SuccubiLibera(TEXT("La missione portata a termine ti rimette in sesto"));
	P->Monete += Q.Pay; P->GuildPoints += Q.Pts; P->AddXP(Q.Pts + Q.Pay / 2);
	if (Q.Type == 4) { P->Rank = (EGuildRank)FMath::Min(6, (int32)P->Rank + 1); P->PerkPoints++;
		Why = FString::Printf(TEXT("PROMOSSO al rango %s! Ora puoi scendere fino al piano %d con la copertura della Gilda e accettare missioni più difficili. (+%d monete, +1 punto perk)"), *RankName((int32)P->Rank), RankMaxFloor(P->Rank), Q.Pay); }
	else Why = FString::Printf(TEXT("%s ti paga: +%d monete, +%d punti Gilda."), *Q.Giver, Q.Pay, Q.Pts);
	{ const FString O = QuestStory(Q, true); if (!O.IsEmpty()) Why = O + TEXT("\n\n") + Why;
	  if (Q.Story >= 0 && Q.Story < (int32)UE_ARRAY_COUNT(GStories) && *GStories[Q.Story].Npc) NpcEvent(GStories[Q.Story].Npc, TEXT("aiuto"), 0.5f, Q.Title); }
	Quests.RemoveAt(Qi); return true;
}
void AGolaGameMode::QuestKill(AGolaFoe* F) {
	if (!F) return;
	for (FGolaQuest& Q : Quests) { if (Q.Done()) continue; bool bC = false;
		if ((Q.Type == 0 || Q.Type == 4) && CurrentFloor >= Q.Floor) bC = true;
		if (Q.Type == 1 && F->Def.Name == Q.Target) bC = true;
		if (Q.Type == 5 && (F->bBoss || F->bMini)) for (const FGolaBossDef& Bd : Bosses) if (Bd.Name == Q.Target && (F->BossName == Bd.Name || F->BossName == Bd.EvolvedName)) bC = true;   // il padrone della taglia (anche nella forma evoluta)
		if (bC) { Q.Have++; if (Q.Done()) Msg(FString::Printf(TEXT("Missione completata: %s. Torna alla bacheca della Gilda."), *Q.Title)); } }
}
void AGolaGameMode::QuestFloor(int32 F) {
	for (FGolaQuest& Q : Quests) if (Q.Type == 3 && !Q.Done() && F >= Q.Floor) { Q.Have = 1; Msg(FString::Printf(TEXT("Missione completata: %s. Torna alla Gilda."), *Q.Title)); }
}
FString AGolaGameMode::SerializeQuests() const {
	FString S; for (const FGolaQuest& Q : Quests) S += FString::Printf(TEXT("%d|%d|%d|%d|%d|%d|%d|%s|%s|%s|%d\n"), Q.Type, Q.Rank, Q.Floor, Q.Need, Q.Have, Q.Pay, Q.Pts, *Q.Target.Replace(TEXT("|"), TEXT("/")), *Q.Title.Replace(TEXT("|"), TEXT("/")), *Q.Giver.Replace(TEXT("|"), TEXT("/")), Q.Story);
	return S;
}
void AGolaGameMode::LoadQuests(const FString& S) {
	Quests.Empty(); TArray<FString> Lines; S.ParseIntoArrayLines(Lines);
	for (const FString& L : Lines) { TArray<FString> F; L.ParseIntoArray(F, TEXT("|"), false); if (F.Num() < 10) continue;
		FGolaQuest Q; Q.Type = FCString::Atoi(*F[0]); Q.Rank = FCString::Atoi(*F[1]); Q.Floor = FCString::Atoi(*F[2]); Q.Need = FCString::Atoi(*F[3]); Q.Have = FCString::Atoi(*F[4]); Q.Pay = FCString::Atoi(*F[5]); Q.Pts = FCString::Atoi(*F[6]); Q.Target = F[7]; Q.Title = F[8]; Q.Giver = F[9]; if (F.Num() >= 11) Q.Story = FCString::Atoi(*F[10]); Quests.Add(Q); }
}
