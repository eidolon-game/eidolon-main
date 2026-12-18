#include "GolaNPC.h"

// ============================================================================
//  I DODICI DI SOGLIA — ognuno diverso. Rete sociale, pregiudizi con una storia, routine su cicli di più giorni.
// ============================================================================
static FNpcPrejudice Pj(EGolaSpecie S, float Bias, float Rig, const TCHAR* Why) { FNpcPrejudice P; P.Specie = S; P.Bias = Bias; P.Rigidity = Rig; P.Reason = Why; return P; }
static FNpcRoutineStep Rs(int32 Mod, int32 Idx, float H0, float H1, const TCHAR* Place, const TCHAR* Doing) { FNpcRoutineStep R; R.DayMod = Mod; R.DayIdx = Idx; R.H0 = H0; R.H1 = H1; R.Place = Place; R.Doing = Doing; return R; }
static FGolaNpcState Npc(const TCHAR* Id, const TCHAR* Name, EGolaSpecie S, const TCHAR* Role, float O, float C, float E, float A, float N, float vOn, float vPi, float vAv, float vCo, float vGo, bool bRom) {
	FGolaNpcState X; X.Id = Id; X.Name = Name; X.Specie = S; X.Role = Role; X.Apertura = O; X.Coscienza = C; X.Estroversione = E; X.Gradevolezza = A; X.Nevroticismo = N;
	X.ValOnore = vOn; X.ValPieta = vPi; X.ValAvidita = vAv; X.ValConcilio = vCo; X.ValGola = vGo; X.bRomanceable = bRom; X.Emo.Init(0.f, (int32)EGolaEmo::N);
	X.Emo[(int32)EGolaEmo::Attesa] = 0.3f; X.Emo[(int32)EGolaEmo::Fiducia] = 0.2f + A * 0.3f; X.Emo[(int32)EGolaEmo::Paura] = N * 0.3f; return X;
}
using S = EGolaSpecie;

TArray<FGolaNpcState> FGolaNpcDB::Create() {
	TArray<FGolaNpcState> L;
	// --- SELA, elfa esule, erborista di strada. Aperta, nervosa, pietosa; ripudia la Gola ma la studia. Romance possibile.
	{ auto X = Npc(TEXT("sela"), TEXT("Sela"), S::Elfo, TEXT("esule elfa, raccoglie sale nero"), .9f, .6f, .4f, .7f, .7f, .3f, .8f, -.3f, -.8f, -.2f, true);
	  X.Prejudice = { Pj(S::Umano, -.4f, .3f, TEXT("concilio")), Pj(S::Orco, .2f, .2f, TEXT("")), Pj(S::ElfoScuro, -.5f, .4f, TEXT("educazione")) }; X.Kin.Add("tam"); X.Social = { {"tam", .9f}, {"ghorza", .7f}, {"maud", .5f}, {"padre_aldo", -.5f}, {"nerys", .3f} };
	  X.Routine = { Rs(1, 0, 6, 11, TEXT("esuli"), TEXT("sistema erbe davanti alla baracca")), Rs(1, 0, 11, 17, TEXT("mura"), TEXT("raccoglie sale nero lungo le mura")), Rs(1, 0, 17, 23, TEXT("esuli"), TEXT("parla con Tam")), Rs(7, 3, 6, 23, TEXT("cimitero"), TEXT("porta fiori alle lapidi elfiche")), Rs(7, 6, 9, 14, TEXT("mercato"), TEXT("vende erbe al mercato")) }; L.Add(X); }
	// --- GHORZA, orca, portatrice d'acqua, ex soldata. Coscienziosa, poco aperta, onore altissimo. Odia i demoni: le hanno ucciso il compagno.
	{ auto X = Npc(TEXT("ghorza"), TEXT("Ghorza"), S::Orco, TEXT("ex soldata, porta acqua e casse"), .3f, .9f, .5f, .5f, .3f, .9f, .4f, -.2f, -.4f, -.6f, true);
	  X.Prejudice = { Pj(S::Demone, -.9f, .95f, TEXT("parente_ucciso")), Pj(S::Umano, -.3f, .4f, TEXT("aggredito")), Pj(S::Orco, .4f, .3f, TEXT("")) }; X.Social = { {"sela", .7f}, {"brannoc", .6f}, {"dorn", -.6f}, {"oste", .3f} };
	  X.Routine = { Rs(1, 0, 5, 12, TEXT("argano"), TEXT("scarica casse all'Argano")), Rs(1, 0, 12, 19, TEXT("piazza"), TEXT("porta acqua alle case")), Rs(1, 0, 19, 24, TEXT("locanda"), TEXT("beve in silenzio")), Rs(10, 9, 5, 24, TEXT("cimitero"), TEXT("il giorno della morte del compagno: non parla con nessuno")) }; L.Add(X); }
	// --- BRANNOC, nano fabbro. Chiuso, coscienzioso, avido il giusto, nessun pregiudizio: giudica dal lavoro.
	{ auto X = Npc(TEXT("brannoc"), TEXT("Brannock"), S::Nano, TEXT("fabbro"), .4f, .95f, .3f, .6f, .2f, .6f, .3f, .5f, .0f, .1f, false);
	  X.Kin.Add("ysolde"); X.Social = { {"ysolde", .9f}, {"ghorza", .6f}, {"orwen", .5f}, {"dorn", .2f} };
	  X.Routine = { Rs(1, 0, 5, 20, TEXT("fucina"), TEXT("batte il ferro")), Rs(1, 0, 20, 24, TEXT("casa"), TEXT("cena con Ysolde")), Rs(5, 4, 5, 24, TEXT("assente"), TEXT("alla cava di ferro fuori città")) }; L.Add(X); }
	// --- YSOLDE, umana, moglie di Brannock, tiene la locanda con l'Oste (suo fratello). Estroversa, pettegola, gradevole, nessun pregiudizio forte.
	{ auto X = Npc(TEXT("ysolde"), TEXT("Ysolde"), S::Umano, TEXT("locandiera, moglie di Brannock"), .7f, .5f, .9f, .8f, .4f, .2f, .6f, .2f, .1f, -.1f, false);
	  X.Kin.Add("brannoc"); X.Kin.Add("oste"); X.Social = { {"brannoc", .95f}, {"oste", .9f}, {"nerys", .6f}, {"vedova_irma", .5f}, {"sela", .2f} };
	  X.Routine = { Rs(1, 0, 7, 23, TEXT("locanda"), TEXT("serve ai tavoli e raccoglie voci")), Rs(3, 2, 7, 11, TEXT("mercato"), TEXT("compra per la locanda")) }; L.Add(X); }
	// --- L'OSTE (Garin), umano, fratello di Ysolde. Avido, pragmatico, mezzo razzista per educazione ma si ricrede con i soldi e col tempo.
	{ auto X = Npc(TEXT("oste"), TEXT("Garin l'Oste"), S::Umano, TEXT("oste della Locanda del Gradino"), .4f, .6f, .7f, .4f, .4f, .1f, .2f, .8f, .4f, .0f, false);
	  X.Prejudice = { Pj(S::Orco, -.5f, .3f, TEXT("educazione")), Pj(S::Elfo, -.3f, .3f, TEXT("educazione")), Pj(S::Fata, -.6f, .4f, TEXT("educazione")) }; X.Kin.Add("ysolde"); X.Social = { {"ysolde", .9f}, {"brannoc", .5f}, {"dorn", .5f}, {"ghorza", .3f} };
	  X.Routine = { Rs(1, 0, 6, 24, TEXT("locanda"), TEXT("dietro il banco")), Rs(7, 0, 6, 12, TEXT("tempio"), TEXT("alla funzione del Concilio")) }; L.Add(X); }
	// --- ORWEN, umana, Maestra della Gilda dei Discensori. Fredda, coscienziosa, onore alto. Abbraccia la Gola per pragmatismo. Romance (difficile).
	{ auto X = Npc(TEXT("orwen"), TEXT("Orwen"), S::Umano, TEXT("Maestra della Gilda"), .6f, .9f, .4f, .3f, .2f, .8f, .2f, .1f, -.2f, .6f, true);
	  X.Social = { {"brannoc", .5f}, {"dorn", .4f}, {"padre_aldo", -.7f}, {"nerys", .6f} };
	  X.Routine = { Rs(1, 0, 6, 21, TEXT("gilda"), TEXT("alla scrivania della Gilda")), Rs(1, 0, 21, 24, TEXT("mura"), TEXT("guarda la Gola dalle mura")), Rs(14, 13, 6, 24, TEXT("assente"), TEXT("scende da sola fino al piano 10")) }; L.Add(X); }
	// --- MAUD, umana, erborista. Dolce, ansiosa, pietosa, ripudia la Gola (religiosa). Romance possibile.
	{ auto X = Npc(TEXT("maud"), TEXT("Maud"), S::Umano, TEXT("erborista"), .5f, .7f, .5f, .9f, .8f, .4f, .9f, -.4f, .6f, -.9f, true);
	  X.Prejudice = { Pj(S::Demone, -.7f, .5f, TEXT("concilio")) }; X.Kin.Add("vedova_irma"); X.Social = { {"vedova_irma", .9f}, {"padre_aldo", .7f}, {"sela", .5f}, {"orwen", -.2f} };
	  X.Routine = { Rs(1, 0, 7, 19, TEXT("bottega"), TEXT("prepara erbe amare")), Rs(1, 0, 19, 22, TEXT("casa"), TEXT("accudisce la madre")), Rs(7, 0, 6, 12, TEXT("tempio"), TEXT("alla funzione")), Rs(7, 4, 7, 12, TEXT("mercato"), TEXT("compra radici")) }; L.Add(X); }
	// --- VEDOVA IRMA, umana, madre di Maud. Chiusa, nevrotica, in lutto perenne: il marito è sceso e non è tornato. Odia la Gola e chi la abbraccia; odia gli Erranti.
	{ auto X = Npc(TEXT("vedova_irma"), TEXT("Vedova Irma"), S::Umano, TEXT("madre di Maud"), .2f, .5f, .2f, .4f, .9f, .3f, .5f, .0f, .8f, -1.f, false);
	  X.Lutto = .6f; X.Prejudice = { Pj(S::Demone, -.9f, .9f, TEXT("peggio")), Pj(S::Elfo, -.4f, .6f, TEXT("concilio")) }; X.Kin.Add("maud"); X.Social = { {"maud", .95f}, {"padre_aldo", .8f}, {"ysolde", .5f} };
	  X.Routine = { Rs(1, 0, 6, 24, TEXT("casa"), TEXT("alla finestra")), Rs(7, 0, 6, 12, TEXT("tempio"), TEXT("prega per il marito")), Rs(30, 20, 6, 24, TEXT("argano"), TEXT("aspetta all'Argano, come ogni mese")) }; L.Add(X); }
	// --- PADRE ALDO, umano, sacerdote del Concilio. Coscienzioso, poco aperto, ripudia la Gola per fede; pregiudizio "dottrinale" contro elfi e fate (rigido ma non cieco).
	{ auto X = Npc(TEXT("padre_aldo"), TEXT("Padre Aldo"), S::Umano, TEXT("sacerdote del Concilio"), .2f, .9f, .6f, .5f, .3f, .7f, .6f, -.2f, 1.f, -1.f, false);
	  X.Prejudice = { Pj(S::Elfo, -.6f, .8f, TEXT("concilio")), Pj(S::Fata, -.8f, .9f, TEXT("concilio")), Pj(S::Demone, -1.f, 1.f, TEXT("concilio")), Pj(S::ElfoScuro, -.8f, .9f, TEXT("concilio")) }; X.Social = { {"vedova_irma", .8f}, {"maud", .7f}, {"oste", .4f}, {"orwen", -.7f}, {"sela", -.5f} };
	  X.Routine = { Rs(1, 0, 5, 12, TEXT("tempio"), TEXT("ufficia")), Rs(1, 0, 12, 18, TEXT("piazza"), TEXT("visita le case")), Rs(1, 0, 18, 24, TEXT("tempio"), TEXT("veglia")) }; L.Add(X); }
	// --- TAM, elfo, fratello minore di Sela, ragazzo. Aperto, impulsivo, curioso della Gola (la abbraccia, con incoscienza). Nessun pregiudizio.
	{ auto X = Npc(TEXT("tam"), TEXT("Tam"), S::Elfo, TEXT("fratello di Sela"), .95f, .2f, .8f, .7f, .5f, .2f, .5f, .1f, -.6f, .7f, false);
	  X.Kin.Add("sela"); X.Social = { {"sela", .9f}, {"ghorza", .5f}, {"nerys", .6f}, {"dorn", -.3f} };
	  X.Routine = { Rs(1, 0, 7, 13, TEXT("argano"), TEXT("guarda scendere i Discensori")), Rs(1, 0, 13, 20, TEXT("esuli"), TEXT("tira sassi alle ombre")), Rs(4, 3, 7, 24, TEXT("mura"), TEXT("prova a calarsi di nascosto")) }; L.Add(X); }
	// --- DORN, umano, capitano della Vigilanza. Coscienzioso, duro, onore medio, avido (prende mazzette). Razzista contro gli orchi (aggredito da una banda orca da giovane); si ricrede lentamente.
	{ auto X = Npc(TEXT("dorn"), TEXT("Capitano Dorn"), S::Umano, TEXT("capitano della Vigilanza"), .3f, .8f, .6f, .3f, .4f, .5f, .1f, .6f, .6f, -.3f, false);
	  X.Prejudice = { Pj(S::Orco, -.7f, .7f, TEXT("aggredito")), Pj(S::Demone, -.6f, .6f, TEXT("concilio")) }; X.Social = { {"oste", .5f}, {"orwen", .4f}, {"ghorza", -.6f}, {"nerys", .3f} };
	  X.Routine = { Rs(1, 0, 6, 14, TEXT("piazza"), TEXT("ronda")), Rs(1, 0, 14, 22, TEXT("mura"), TEXT("ronda sulle mura")), Rs(1, 0, 22, 24, TEXT("locanda"), TEXT("beve con Garin")), Rs(6, 5, 6, 24, TEXT("gilda"), TEXT("riscuote le tasse della Gilda")) }; L.Add(X); }
	// --- NERYS, fata di passaggio, cartografa. Apertissima, instabile, abbraccia la Gola per curiosità; pregiudizio contro i nani (una rocca nanica le ha bruciato il bosco: "parente_ucciso"), ma si ricrede.
	{ auto X = Npc(TEXT("nerys"), TEXT("Nerys"), S::Fata, TEXT("cartografa fata"), 1.f, .3f, .8f, .6f, .7f, .3f, .6f, .0f, -.9f, .8f, true);
	  X.Prejudice = { Pj(S::Nano, -.6f, .5f, TEXT("parente_ucciso")), Pj(S::Umano, -.2f, .3f, TEXT("concilio")), Pj(S::ElfoScuro, .5f, .3f, TEXT("")) }; X.Social = { {"orwen", .6f}, {"tam", .6f}, {"ysolde", .6f}, {"sela", .3f}, {"brannoc", -.4f} };
	  X.Routine = { Rs(1, 0, 8, 16, TEXT("gilda"), TEXT("disegna mappe dei piani")), Rs(1, 0, 16, 24, TEXT("locanda"), TEXT("racconta storie")), Rs(9, 8, 6, 24, TEXT("assente"), TEXT("vola oltre le mura: nessuno sa dove")) }; L.Add(X); }
	// --- HILDE, nana, cugina di Brannock, apprendista alla fucina. Schietta, coscienziosa, allegra. Romance: solo con nani (maschi o femmine).
	{ auto X = Npc(TEXT("hilde"), TEXT("Hilde"), S::Nano, TEXT("apprendista fabbra, cugina di Brannock"), .5f, .8f, .7f, .7f, .3f, .7f, .4f, .3f, .0f, .0f, true);
	  X.Kin.Add("brannoc"); X.Social = { {"brannoc", .9f}, {"ysolde", .7f}, {"ghorza", .5f}, {"nerys", -.2f} };
	  X.Routine = { Rs(1, 0, 6, 19, TEXT("fucina"), TEXT("affila lame")), Rs(1, 0, 19, 24, TEXT("locanda"), TEXT("canta canzoni naniche")), Rs(5, 4, 5, 24, TEXT("assente"), TEXT("alla cava con Brannock")) }; L.Add(X); }
	return L;
}
FString FGolaNpcDB::SpecieName(EGolaSpecie Sp, bool bP) { switch (Sp) { case S::Umano: return bP ? TEXT("umani") : TEXT("umano"); case S::Elfo: return bP ? TEXT("elfi") : TEXT("elfo"); case S::Orco: return bP ? TEXT("orchi") : TEXT("orco"); case S::Nano: return bP ? TEXT("nani") : TEXT("nano"); case S::Fata: return bP ? TEXT("fate") : TEXT("fata"); case S::ElfoScuro: return bP ? TEXT("elfi scuri") : TEXT("elfo scuro"); default: return bP ? TEXT("demoni") : TEXT("demone"); } }
FString FGolaNpcDB::RepKey(EGolaSpecie Sp) { switch (Sp) { case S::Umano: return TEXT("Umani"); case S::Elfo: return TEXT("Elfi"); case S::Orco: return TEXT("Orchi"); case S::Nano: return TEXT("Nani"); case S::Fata: return TEXT("Fate"); case S::ElfoScuro: return TEXT("Elfi scuri"); default: return TEXT("Demoni"); } }

// ============================================================================
//  CERVELLO
// ============================================================================
static float& EM(FGolaNpcState& N, EGolaEmo K) { return N.Emo[(int32)K]; }

void FGolaNpcBrain::SlowTick(FGolaNpcState& N, const FGolaWorldView& W, float DtMin) {
	if (!N.bAlive) return;
	// baseline dalla personalità: i nevrotici restano più impauriti/tristi, gli estroversi più gioiosi, i gradevoli più fiduciosi
	const float Base[(int32)EGolaEmo::N] = { .15f + N.Estroversione * .25f - N.Nevroticismo * .1f, .1f + N.Gradevolezza * .3f, N.Nevroticismo * .3f + W.CityGrigiore * .3f, .05f, N.Nevroticismo * .2f + N.Lutto * .5f, .05f, N.Nevroticismo * .1f, .2f + N.Apertura * .2f };
	for (int32 i = 0; i < (int32)EGolaEmo::N; i++) N.Emo[i] = FMath::Lerp(N.Emo[i], FMath::Clamp(Base[i], 0.f, 1.f), FMath::Clamp(DtMin / 90.f, 0.f, 1.f));   // ritorna alla base in ~1.5 h di gioco
	N.Lutto = FMath::Max(0.f, N.Lutto - DtMin / (60.f * 24.f * 20.f));   // il lutto scende in ~20 giorni
	N.Umore = FMath::Clamp((N.E(EGolaEmo::Gioia) + N.E(EGolaEmo::Fiducia) - N.E(EGolaEmo::Paura) - N.E(EGolaEmo::Tristezza) - N.E(EGolaEmo::Rabbia) * .5f - N.E(EGolaEmo::Disgusto) * .5f), -1.f, 1.f);
	// il mondo pesa: Grigiore alto spaventa chi ripudia la Gola ed eccita chi la abbraccia
	if (W.CityGrigiore > 0.4f) { if (N.ValGola < 0) EM(N, EGolaEmo::Paura) = FMath::Min(1.f, EM(N, EGolaEmo::Paura) + 0.002f * DtMin); else if (N.ValGola > 0.3f) EM(N, EGolaEmo::Attesa) = FMath::Min(1.f, EM(N, EGolaEmo::Attesa) + 0.002f * DtMin); }
	UpdateRoutine(N, W);
}

void FGolaNpcBrain::UpdateRoutine(FGolaNpcState& N, const FGolaWorldView& W) {
	// la regola più specifica (ciclo più lungo) vince
	const FNpcRoutineStep* Best = nullptr;
	for (const FNpcRoutineStep& R : N.Routine) if ((W.Day % R.DayMod) == R.DayIdx && W.Hour >= R.H0 && W.Hour < R.H1) if (!Best || R.DayMod > Best->DayMod) Best = &R;
	if (Best) { N.Place = Best->Place; N.Doing = Best->Doing; }
	else { N.Place = TEXT("casa"); N.Doing = (W.Hour < 6 || W.Hour >= 23) ? TEXT("dorme") : TEXT("in casa"); }
	if (N.Lutto > 0.5f && W.Hour > 20) { N.Place = TEXT("casa"); N.Doing = TEXT("non vuole vedere nessuno"); }
	if (W.Wanted >= 3 && N.Id == "dorn") { N.Place = TEXT("piazza"); N.Doing = TEXT("ti cerca con le guardie"); }
}

float FGolaNpcBrain::PrejudiceNow(const FNpcPrejudice& P, const FGolaNpcState& N) {
	// la conoscenza del giocatore erode il pregiudizio: ogni buon ricordo diretto riduce |bias| in proporzione a (1 - rigidità)
	float Good = 0; for (const FNpcMemory& M : N.Memory) if (M.Valence > 0 && (M.Kind == "aiuto" || M.Kind == "quest_finita" || M.Kind == "aiuto_parente" || M.Kind == "aiuto_amico" || M.Kind == "regalo")) Good += M.Valence;
	const float Erosion = FMath::Clamp(Good * 0.15f * (1.f - P.Rigidity), 0.f, 1.f - P.Rigidity * 0.9f);
	return P.Bias < 0 ? P.Bias * (1.f - Erosion) : P.Bias;   // la simpatia non si erode
}

float FGolaNpcBrain::Opinion(const FGolaNpcState& N, const FGolaWorldView& W) {
	float O = 0.f;
	for (const FNpcPrejudice& P : N.Prejudice) if (P.Specie == W.PlayerSpecie) O += PrejudiceNow(P, N) * 0.8f;
	if (const int32* R = W.RepSpecie.Find(FGolaNpcDB::RepKey(N.Specie))) O += *R / 100.f * 0.4f;              // come hai trattato la sua gente
	for (const FNpcMemory& M : N.Memory) { float w = 1.f; if (M.Kind.Contains("parente")) w = 0.9f; else if (M.Kind.Contains("amico")) w = 0.6f; else if (M.Kind == "parlato") w = 0.15f; O += M.Valence * w * 0.25f * FMath::Max(0.3f, 1.f - (W.Day - M.Day) / 60.f); }
	O += (N.Affinita + N.Fiducia * 0.5f + N.Rispetto * 0.3f - N.Paura * 0.3f) / 100.f * 0.5f;
	O += W.Onore / 100.f * (0.2f + N.ValOnore * 0.4f);                                                        // chi ha onore alto guarda al tuo onore
	O += W.AsseGola / 100.f * N.ValGola * 0.6f;                                                               // Gola: conta solo per chi ha una posizione (ValGola != 0), in positivo o negativo
	if (W.PlayerLacer > 50 && N.ValGola < 0) O -= (W.PlayerLacer - 50) / 100.f * 0.5f;                       // il Grigiore spaventa chi la ripudia
	if (W.Wanted > 0) O -= W.Wanted * (0.1f + N.ValConcilio * 0.1f) * (N.ValAvidita > 0.5f ? 0.3f : 1.f);   // i ricercati piacciono solo agli avidi
	if (W.Rank >= EGuildRank::B) O += 0.1f + N.ValOnore * 0.1f;
	for (const FString& R : N.Rumors) { if (R.StartsWith("bene_")) O += 0.05f; if (R.StartsWith("male_")) O -= 0.08f; }
	O += N.Umore * 0.15f;                                                                                     // il suo umore di oggi
	return FMath::Clamp(O, -1.f, 1.f);
}

void FGolaNpcBrain::Event(FGolaNpcState& N, const FString& Kind, float Val, const FString& Detail, const FGolaWorldView& W, const FString& About) {
	FNpcMemory M; M.Kind = Kind; M.Valence = Val; M.Day = W.Day + W.Hour / 24.f; M.Detail = Detail; M.About = About; N.Memory.Add(M); if (N.Memory.Num() > 60) N.Memory.RemoveAt(0);
	const float A = 1.f + N.Nevroticismo;   // i nevrotici reagiscono di più
	if (Kind == "parlato") { N.bMet = true; N.Talks++; N.Affinita += Val * 2; EM(N, EGolaEmo::Attesa) = FMath::Min(1.f, EM(N, EGolaEmo::Attesa) + 0.05f); }
	else if (Kind == "quest_accettata") { N.Fiducia += 3; EM(N, EGolaEmo::Attesa) += 0.3f * A; }
	else if (Kind == "quest_finita") { N.Affinita += 12; N.Fiducia += 10; N.Rispetto += 6; EM(N, EGolaEmo::Gioia) += 0.5f; EM(N, EGolaEmo::Fiducia) += 0.4f; }
	else if (Kind == "quest_abbandonata") { N.Fiducia -= 15; EM(N, EGolaEmo::Tristezza) += 0.3f * A; EM(N, EGolaEmo::Rabbia) += 0.2f * N.Nevroticismo; }
	else if (Kind == "aiuto") { N.Affinita += 8 * Val; N.Fiducia += 5 * Val; EM(N, EGolaEmo::Gioia) += 0.3f; EM(N, EGolaEmo::Fiducia) += 0.3f; }
	else if (Kind == "aiuto_parente") { N.Affinita += 10 * Val; N.Fiducia += 8 * Val; EM(N, EGolaEmo::Gioia) += 0.4f; EM(N, EGolaEmo::Fiducia) += 0.5f; }
	else if (Kind == "aiuto_amico") { N.Affinita += 5 * Val; N.Fiducia += 4 * Val; EM(N, EGolaEmo::Fiducia) += 0.2f; }
	else if (Kind == "danno") { N.Affinita -= 20; N.Fiducia -= 25; N.Paura += 15 * A; EM(N, EGolaEmo::Rabbia) += 0.6f; EM(N, EGolaEmo::Paura) += 0.5f * A; N.bOffended = true; }
	else if (Kind == "danno_parente") { N.Affinita -= 40; N.Fiducia -= 40; EM(N, EGolaEmo::Rabbia) = 1.f; EM(N, EGolaEmo::Tristezza) += 0.6f; N.Lutto = FMath::Max(N.Lutto, 0.4f); N.bOffended = true; }
	else if (Kind == "danno_amico") { N.Affinita -= 15; N.Fiducia -= 15; EM(N, EGolaEmo::Rabbia) += 0.4f; EM(N, EGolaEmo::Disgusto) += 0.3f; }
	else if (Kind == "crimine_visto") { N.Fiducia -= 10 * (0.5f + N.ValOnore); N.Paura += 8; EM(N, EGolaEmo::Paura) += 0.3f * A; EM(N, EGolaEmo::Disgusto) += 0.3f * FMath::Max(0.f, N.ValOnore); if (N.ValAvidita > 0.5f) N.Rispetto += 3; }
	else if (Kind == "regalo") { N.Affinita += 6 * (0.5f + N.ValAvidita * 0.8f); EM(N, EGolaEmo::Gioia) += 0.3f; EM(N, EGolaEmo::Sorpresa) += 0.3f; }
	else if (Kind == "flirt") { if (RomanceAllowed(N, W) && N.Affinita > 20 && N.Fiducia > 10) { N.Romance += 4 + N.Estroversione * 4; EM(N, EGolaEmo::Gioia) += 0.3f; EM(N, EGolaEmo::Sorpresa) += 0.2f; } else { N.Affinita -= 4; EM(N, EGolaEmo::Disgusto) += 0.2f; N.bOffended = N.Gradevolezza < 0.4f; } }
	else if (Kind == "boss_ucciso") { N.Rispetto += 6; EM(N, EGolaEmo::Sorpresa) += 0.3f; if (N.ValGola < -0.5f) EM(N, EGolaEmo::Paura) += 0.2f; else EM(N, EGolaEmo::Gioia) += 0.2f; }
	else if (Kind == "abbracciato_gola") { if (N.ValGola > 0.3f) { N.Rispetto += 8; EM(N, EGolaEmo::Attesa) += 0.3f; } else if (N.ValGola < -0.3f) { N.Fiducia -= 10; N.Paura += 10; EM(N, EGolaEmo::Paura) += 0.4f; EM(N, EGolaEmo::Disgusto) += 0.3f; } }
	else if (Kind == "ripudiato_gola") { if (N.ValGola < -0.3f) { N.Rispetto += 8; N.Fiducia += 6; EM(N, EGolaEmo::Fiducia) += 0.3f; } else if (N.ValGola > 0.3f) { N.Rispetto -= 6; EM(N, EGolaEmo::Disgusto) += 0.2f; } }
	else if (Kind == "lutto") { N.Lutto = 1.f; EM(N, EGolaEmo::Tristezza) = 1.f; EM(N, EGolaEmo::Gioia) = 0; }
	for (int32 i = 0; i < (int32)EGolaEmo::N; i++) N.Emo[i] = FMath::Clamp(N.Emo[i], 0.f, 1.f);
	N.Affinita = FMath::Clamp(N.Affinita, -100.f, 100.f); N.Fiducia = FMath::Clamp(N.Fiducia, -100.f, 100.f); N.Paura = FMath::Clamp(N.Paura, 0.f, 100.f); N.Rispetto = FMath::Clamp(N.Rispetto, -100.f, 100.f); N.Romance = FMath::Clamp(N.Romance, 0.f, 100.f);
}

FString FGolaNpcBrain::Mood(const FGolaNpcState& N) {
	if (N.Lutto > 0.5f) return TEXT("in lutto");
	int32 Top = 0; for (int32 i = 1; i < (int32)EGolaEmo::N; i++) if (N.Emo[i] > N.Emo[Top]) Top = i;
	if (N.Emo[Top] < 0.3f) return TEXT("tranquillo");
	static const TCHAR* L[] = { TEXT("allegro"), TEXT("fiducioso"), TEXT("spaventato"), TEXT("sorpreso"), TEXT("triste"), TEXT("disgustato"), TEXT("arrabbiato"), TEXT("in attesa di qualcosa") };
	return L[Top];
}

bool FGolaNpcBrain::WillTalk(const FGolaNpcState& N, const FGolaWorldView& W, FString& Why) {
	if (!N.bAlive) { Why = TEXT("..."); return false; }
	if (N.bLeftTown || N.Place == "assente") { Why = FString::Printf(TEXT("%s non è in città: %s."), *N.Name, *N.Doing); return false; }
	if (N.Doing == "dorme") { Why = FString::Printf(TEXT("%s dorme."), *N.Name); return false; }
	const float O = Opinion(N, W);
	if (W.Wanted >= 3 && N.ValConcilio > 0.3f) { Why = FString::Printf(TEXT("%s ti chiude la porta in faccia: «Sei ricercato. Via.»"), *N.Name); return false; }
	if (O < -0.7f) { Why = FString::Printf(TEXT("%s ti volta le spalle. %s"), *N.Name, N.bOffended ? TEXT("Non ha dimenticato.") : TEXT("Non vuole parlare con uno come te.")); return false; }
	if (N.Lutto > 0.7f && N.Affinita < 30) { Why = FString::Printf(TEXT("%s non parla con nessuno, oggi."), *N.Name); return false; }
	return true;
}

FString FGolaNpcBrain::Greeting(const FGolaNpcState& N, const FGolaWorldView& W) {
	const float O = Opinion(N, W); const FString Mo = Mood(N);
	FString G;
	// 1) pregiudizio di specie, se pesa
	for (const FNpcPrejudice& P : N.Prejudice) if (P.Specie == W.PlayerSpecie) {
		const float B = PrejudiceNow(P, N);
		if (B < -0.5f) {
			if (P.Reason == "parente_ucciso") G = FString::Printf(TEXT("«Un %s. Uno di voi mi ha portato via chi amavo. Non aspettarti sorrisi.» "), *FGolaNpcDB::SpecieName(W.PlayerSpecie));
			else if (P.Reason == "peggio") G = TEXT("«Non guardarmi. So cosa fa la tua gente.» ");
			else if (P.Reason == "aggredito") G = FString::Printf(TEXT("«%s. Ho ancora la cicatrice di uno come te.» "), *FGolaNpcDB::SpecieName(W.PlayerSpecie, true).ToUpper());
			else if (P.Reason == "concilio") G = TEXT("«Il Concilio dice che la tua specie ha rotto il Patto. Io ci credo.» ");
			else G = TEXT("«Da queste parti i tuoi non sono i benvenuti.» ");
		} else if (B < -0.15f) G = TEXT("«Mh. Un altro dei vostri.» ");
		else if (P.Bias < -0.5f && B > -0.15f) G = TEXT("«Avevo torto sulla tua gente. O almeno su di te.» ");   // si è ricreduto
		else if (B > 0.3f) G = FString::Printf(TEXT("«Un %s! Finalmente una faccia amica.» "), *FGolaNpcDB::SpecieName(W.PlayerSpecie));
	}
	// 2) rapporto personale
	if (!N.bMet) G += N.Estroversione > 0.6f ? TEXT("«Non ti ho mai visto. Nuovo Discensore?» ") : TEXT("«...Chi sei?» ");
	else if (N.Romance >= 60) G += TEXT("«Sei tornato. Ogni volta che scendi conto i giorni.» ");
	else if (N.Romance >= 30) G += TEXT("«Ciao... pensavo a te, prima.» ");
	else if (O > 0.5f) G += FString::Printf(TEXT("«%s! Entra, entra.» "), N.Talks > 5 ? TEXT("Amico mio") : TEXT("Ehi"));
	else if (O > 0.15f) G += TEXT("«Salve.» ");
	else if (O > -0.3f) G += TEXT("«Dimmi.» ");
	else G += N.bOffended ? TEXT("«Tu. Non ho dimenticato.» ") : TEXT("«Fai in fretta.» ");
	// 3) umore e lutto
	if (N.Lutto > 0.5f) G += TEXT("Ha gli occhi rossi. ");
	else if (Mo == "spaventato") G += TEXT("Guarda continuamente verso l'Argano. ");
	else if (Mo == "arrabbiato") G += TEXT("Stringe i pugni mentre parla. ");
	else if (Mo == "allegro") G += TEXT("Sorride. ");
	else if (Mo == "triste") G += TEXT("Parla piano, senza guardarti. ");
	G += FString::Printf(TEXT("(%s — %s)"), *N.Doing, *Mo);
	return G;
}

FString FGolaNpcBrain::WorldComment(const FGolaNpcState& N, const FGolaWorldView& W) {
	TArray<FString> C;
	if (W.DeepestFloor >= 30 && N.ValGola < -0.3f) C.Add(TEXT("«Trenta piani. Nessuno torna uguale da laggiù. Lo vedo nei tuoi occhi.»"));
	if (W.DeepestFloor >= 30 && N.ValGola > 0.3f) C.Add(TEXT("«Il Lago, eh? Dicono che sotto il Lago la Gola cominci a parlare. Che dice?»"));
	if (W.DeepestFloor >= 10 && W.DeepestFloor < 30) C.Add(FString::Printf(TEXT("«Piano %d. Mio nonno non passò mai il quinto.»"), W.DeepestFloor));
	if (W.BossesDead > 0) C.Add(N.ValOnore > 0.5f ? FString::Printf(TEXT("«%d padroni della Gola caduti. La Gilda parla di te.»"), W.BossesDead) : TEXT("«Hai ucciso un padrone del fondo. E se fosse quello che tiene chiusa la porta?»"));
	if (W.CityGrigiore > 0.5f) C.Add(N.Nevroticismo > 0.6f ? TEXT("«Hai visto gli Erranti in piazza? Ogni settimana uno in più. Sarò io, il prossimo.»") : TEXT("«Il Grigiore si mangia la città. Qualcuno dovrebbe chiudere l'Argano.»"));
	if (W.Erranti > 0 && N.Id == "vedova_irma") C.Add(TEXT("«Uno di quelli che vagano... aveva la sua voce. Non era lui. Non era lui.»"));
	if (W.Wanted > 0) C.Add(N.ValAvidita > 0.5f ? TEXT("«Dorn ti cerca. Per il giusto prezzo non ti ho visto.»") : TEXT("«Hai la Vigilanza addosso. Non trascinarmi dentro.»"));
	if (W.AsseGola > 40 && N.ValGola < -0.5f) C.Add(TEXT("«Porti l'odore della Gola. Ti prego, vai al tempio. Fatti lavare.»"));
	if (W.AsseGola > 40 && N.ValGola > 0.5f) C.Add(TEXT("«Hai scelto la Gola. Bene. Chi la ripudia morirà di sete fra le mura.»"));
	if (W.AsseGola < -40 && N.ValGola > 0.5f) C.Add(TEXT("«Acqua benedetta e preghiere. Pensi davvero che il fondo si lasci negare?»"));
	if (W.AsseGola < -40 && N.ValGola < -0.5f) C.Add(TEXT("«Il Concilio ha ragione su di te: sei uno dei buoni. Resta così.»"));
	if (W.Flags.Contains("quest_sale_done") && N.Social.Contains("sela") && N.Social["sela"] > 0.5f) C.Add(TEXT("«Sela mi ha detto del sale nero. Le hai ridato i nomi dei suoi morti. Non lo dimentica, e nemmeno io.»"));
	if (W.Flags.Contains("exam_done_once") && N.Id == "orwen") C.Add(TEXT("«Hai passato l'esame. Ora sei un numero sul mio registro. Non farmi scrivere la data accanto.»"));
	if (W.Hour >= 22) C.Add(TEXT("«È tardi. Di notte la Gola respira più forte.»"));
	if (W.Day % 7 == 0) C.Add(N.ValConcilio > 0.3f ? TEXT("«Oggi è il giorno del Concilio. Vieni al tempio.»") : TEXT("«Giorno del Concilio. Campane tutto il giorno, che noia.»"));
	// PADRONI ABBATTUTI: chi li conosceva ne parla (flag "ucciso_<prima parola del nome>")
	if (W.Flags.Contains("ucciso_Annis") && (N.Id == "maud" || N.Id == "vedova_irma")) C.Add(TEXT("«Annis non canta più. Stanotte i bambini del vicolo hanno dormito. Tutti.»"));
	if (W.Flags.Contains("ucciso_Gashadokuro") && N.Id == "brannoc") C.Add(TEXT("«Le ossa del gigante... portamene una. Fanno il miglior manico che esista, e non marciscono mai.»"));
	if (W.Flags.Contains("ucciso_Gashadokuro") && N.Id == "padre_aldo") C.Add(TEXT("«Ho detto una messa per le ossa del gigante. Erano di gente morta di fame. Meritavano un nome, non un mostro.»"));
	if (W.Flags.Contains("ucciso_Chimera") && N.Id == "orwen") C.Add(TEXT("«La Chimera. Tre teste, tre taglie, e la Gilda ne paga una sola. Non guardarmi così, non le faccio io le regole.»"));
	if (W.Flags.Contains("ucciso_Nuckelavee") && N.Id == "dorn") C.Add(TEXT("«Il cavaliere scorticato... I miei uomini lo vedevano nei sogni. Da quando è morto dormono. Ti devo un favore, e lo odio.»"));
	if (W.Flags.Contains("ucciso_Surtr") && N.Id == "brannoc") C.Add(TEXT("«Il fuoco che cade in su. Se mi porti la sua brace, ti forgio una lama che non si raffredda.»"));
	if (W.Flags.Contains("ucciso_Cronomante") && N.Id == "nerys") C.Add(TEXT("«Il Cronomante è morto? Allora domani non è più scritto. Fa paura. Fa bene.»"));
	if (W.Flags.Contains("ucciso_Patto") && N.Id == "padre_aldo") C.Add(TEXT("«Il Patto è spezzato. Ho riletto il registro del tempio: le firme sono sbiadite. Tutte.»"));
	if (W.Flags.Contains("preda_errante") && N.Id == "orwen") C.Add(TEXT("«Hai preso un padrone fuori dalla tana. In registro scrivo 'caccia', non 'esame'. La paga è doppia, il rischio era triplo.»"));
	// VOCI PERSONALI: ogni abitante reagisce a modo suo a quanto sei sceso, al rango, alla taglia, al Grigiore che ti porti addosso
	{ const int32 Df = W.DeepestFloor; const int32 Rk = (int32)W.Rank; const bool bGrey = W.PlayerLacer > 40.f;
	  auto Add2 = [&C](bool b, const TCHAR* L) { if (b) { C.Add(L); C.Add(L); } };   // le personali pesano doppio: è la voce del personaggio
	  if (N.Id == "brannoc") { Add2(Df >= 5 && Df < 20, TEXT("«La tua lama ha i denti di chi è sceso. Portamela, prima che si spezzi in un momento brutto.»"));
		Add2(Df >= 20, TEXT("«Sotto il ventesimo il ferro suda. Te ne sei accorto? No? Allora non hai guardato la lama.»"));
		Add2(bGrey, TEXT("«Hai le mani grigie. Le mani grigie non sentono il manico. Stai attento a cosa stringi.»")); }
	  if (N.Id == "maud") { Add2(Df >= 10, TEXT("«Dieci piani... Ti preparo l'erba amara doppia. Non dirlo a mia madre.»"));
		Add2(bGrey, TEXT("«Hai lo sguardo di chi ha visto il Vuoto. Siediti. No, davvero: siediti un momento.»"));
		Add2(W.Wanted > 0, TEXT("«Le guardie sono passate a chiedere di te. Ho detto che compri solo camomilla.»")); }
	  if (N.Id == "orwen") { Add2(Rk == 0, TEXT("«Rango F. Il registro ha una colonna per i nomi e una per le date. Per ora sei solo nella prima.»"));
		Add2(Rk >= 3, TEXT("«Rango C. A questo punto la Gilda smette di proteggerti e comincia a contare su di te. È peggio.»"));
		Add2(Df > 0 && Df >= 5 * (Rk + 1), TEXT("«Sei sceso più in basso di quanto il tuo rango permetta. Non te lo vieto. Te lo annoto.»")); }
	  if (N.Id == "dorn") { Add2(W.Wanted > 0, TEXT("«Ti tengo d'occhio. Non perché sei pericoloso: perché sei stupido, e gli stupidi sono pericolosi.»"));
		Add2(W.Prigionie > 0, TEXT("«Le celle ti ricordano? A me sì. Hai lasciato i graffi sul muro.»"));
		Add2(Df >= 15 && W.Wanted == 0, TEXT("«Quindici piani e nessuna rissa in città. Sei il Discensore più noioso che abbia mai avuto. Continua così.»")); }
	  if (N.Id == "ghorza") { Add2(Df >= 10, TEXT("«Al decimo piano l'acqua ha un altro sapore. Ferro e paura. Bevi lo stesso.»"));
		Add2(W.BossesDead > 0, TEXT("«Hai abbattuto un padrone. Mio compagno ne voleva abbattere uno. Bevi alla sua salute, la prossima volta.»")); }
	  if (N.Id == "sela") { Add2(Df >= 5, TEXT("«Le radici rovesciate hanno ripreso a crescere verso il basso. Da quando scendi tu. Coincidenza, spero.»"));
		Add2(bGrey, TEXT("«Gli elfi dicono che il Grigiore è un ricordo che ti scordi di avere. Cosa ti stai scordando?»")); }
	  if (N.Id == "tam") { Add2(Df >= 3, TEXT("«Com'è giù? Racconta! Sela dice che non devo chiedere, ma Sela non è qui.»"));
		Add2(Df >= 20, TEXT("«Venti piani! Un giorno scendo con te. Non adesso. Un giorno. Quando Sela dorme.»")); }
	  if (N.Id == "padre_aldo") { Add2(W.AsseGola > 20, TEXT("«Ti confesso una cosa, Discensore: prego per te. Non per la tua anima. Per chi ti sta vicino.»"));
		Add2(W.AsseGola < -20, TEXT("«Il Concilio parla bene di te. Io parlo meno. Ma accendo una candela, quando scendi.»")); }
	  if (N.Id == "vedova_irma") { Add2(Df >= 8, TEXT("«Mio marito arrivò all'ottavo. Me lo scrisse su un sasso. Il sasso è tornato. Lui no.»")); }
	  if (N.Id == "oste" || N.Id == "ysolde") { Add2(W.BossesDead > 0, TEXT("«Si parla di te ai tavoli. Bene o male non importa: importa che bevono mentre ne parlano.»"));
		Add2(Df == 0, TEXT("«Non sei ancora sceso? Prendi da bere. Tutti i Discensori cominciano da qui, e tanti finiscono qui.»")); }
	  if (N.Id == "nerys") { Add2(Df >= 5, TEXT("«Mi dai la tua mappa? No? Dimmi solo una cosa: le scale al quinto girano a destra o a sinistra? Cambiano, sai.»")); }
	  if (N.Id == "hilde") { Add2(Df >= 5, TEXT("«Il cugino dice che la tua lama è 'accettabile'. Da lui è un complimento enorme. Non dirgli che te l'ho detto.»")); }
	}
	if (C.Num() == 0) C.Add(N.Estroversione > 0.5f ? TEXT("«Niente di nuovo. Il che, a Soglia, è già una notizia.»") : TEXT("«...»"));
	return C[FMath::RandRange(0, C.Num() - 1)];
}

bool FGolaNpcBrain::RomanceAllowed(const FGolaNpcState& N, const FGolaWorldView& W) {
	if (!N.bRomanceable) return false;
	// I nani si legano solo fra nani (maschi o femmine, indifferente): un nano NPC accetta solo un giocatore nano, un giocatore nano trova romance solo fra i nani.
	if (N.Specie == EGolaSpecie::Nano && W.PlayerSpecie != EGolaSpecie::Nano) return false;
	if (W.PlayerSpecie == EGolaSpecie::Nano && N.Specie != EGolaSpecie::Nano) return false;
	return true;
}

FGolaDialogue FGolaNpcBrain::BuildMenu(const FGolaNpcState& N, const FGolaWorldView& W) {
	FGolaDialogue D; D.Id = TEXT("npc_") + N.Id;
	const float O = Opinion(N, W);
	FGolaNode Root; Root.Speaker = N.Name; Root.Line = Greeting(N, W);
	auto Ch = [&](const TCHAR* T, const TCHAR* Flag) { FGolaChoice C; C.Text = T; C.Next = -1; C.Flag = Flag; Root.Choices.Add(C); };
	Ch(TEXT("Parliamo un po'."), TEXT("npc_talk"));
	Ch(TEXT("Che si dice in giro?"), TEXT("npc_world"));
	if (W.Flags.Contains("abel_visto") && !W.Flags.Contains(TEXT("abel_chiesto_") + N.Id)) Ch(TEXT("Ti ricordi di mio fratello? Di Abel?"), TEXT("npc_abel"));   /* (30 nov, spunto di Brendon) */
	if (N.Id == "sela" && !W.Flags.Contains("quest_sale") && O > -0.3f) Ch(TEXT("Hai bisogno di qualcosa?"), TEXT("npc_quest"));
	if (N.Id == "ghorza" && O > 0.2f && !W.Flags.Contains("ghorza_quest")) Ch(TEXT("Chi era il tuo compagno?"), TEXT("npc_quest"));
	if (N.Id == "vedova_irma" && !W.Flags.Contains("irma_quest") && W.DeepestFloor >= 5) Ch(TEXT("Posso cercare tuo marito, laggiù."), TEXT("npc_quest"));
	if (N.Id == "tam" && !W.Flags.Contains("tam_quest")) Ch(TEXT("Vuoi vedere il primo piano? Con me, al sicuro."), TEXT("npc_quest"));
	if (N.Id == "dorn" && W.Wanted > 0) Ch(TEXT("Quanto per far sparire la mia taglia?"), TEXT("npc_bribe"));
	Ch(TEXT("Ti ho portato qualcosa (1 materiale)."), TEXT("npc_gift"));
	if (RomanceAllowed(N, W) && N.bMet && O > 0.1f) Ch(N.Romance < 30 ? TEXT("Hai degli occhi che restano addosso.") : N.Romance < 60 ? TEXT("Stasera, alle mura. Solo noi.") : TEXT("Quando torno dal fondo, resto. Con te."), TEXT("npc_flirt"));
	Ch(TEXT("Devo andare."), TEXT("npc_bye"));
	D.Nodes.Add(Root); return D;
}
