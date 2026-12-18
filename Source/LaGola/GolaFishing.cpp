// PESCA stile Dark Cloud: Stagno del Sale, con i pescatori.
// Cartello del pescatore: PESCA / SCAMBIA PUNTI PESCA / REGISTRO.  L'esca decide cosa abbocca; ogni pesce dà Punti Pesca (PP)
// in base alla specie e alla misura; i PP si scambiano col pescatore (accessori 50, gemme 100, pezzi unici di più).
// Il Re dello Stagno (raro, come il Mardan Garayan) fa crescere la Lama dello Stagno: ogni Re pescato la rende più forte.
// Minigioco: LANCIO (scegli esca) -> ATTESA (il galleggiante trema: finte e abboccata vera, premi Conferma entro mezzo secondo)
// -> RECUPERO (tieni Conferma per tirare: la tensione sale; il pesce strattona; a tensione piena la lenza si spezza, a zero scappa).
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "Kismet/GameplayStatics.h"

namespace {
	struct FEsca { const TCHAR* Nome; int32 Prezzo; };
	const FEsca GEsche[] = { { TEXT("Verme di sale"), 5 }, { TEXT("Pane raffermo"), 5 }, { TEXT("Grillo di cava"), 12 }, { TEXT("Lumaca nera"), 20 }, { TEXT("Larva lucente"), 40 }, { TEXT("Carne di ratto"), 30 } };
	// Esche = bit (1 << indice esca) gradite; Forza = quanto strattona (0..1); PP base; misure in cm
	struct FPesce { const TCHAR* Nome; uint32 Esche; float Peso; float Forza; int32 PP; float CmMin, CmMax; bool bNotte; int32 Luogo = 0; const TCHAR* Gemma = nullptr; };   // Luogo: 0 Stagno di Soglia, 1..4 lago dell'avamposto
	const FPesce GPesci[] = {
		{ TEXT("Alborella salata"),   1 | 2,      40.f, 0.20f,  3,  8, 16, false },
		{ TEXT("Carpa grigia"),       2 | 8,      25.f, 0.40f,  8, 25, 60, false },
		{ TEXT("Pesce gatto cieco"),  1 | 32,     20.f, 0.55f, 12, 30, 80, true  },
		{ TEXT("Anguilla di fogna"),  32 | 8,     14.f, 0.65f, 15, 40, 110, true },
		{ TEXT("Trota di cava"),      4 | 1,      16.f, 0.50f, 14, 20, 55, false },
		{ TEXT("Luccio del Sale"),    4 | 16,      8.f, 0.75f, 25, 50, 120, false },
		{ TEXT("Pesce lanterna"),     16,          6.f, 0.45f, 30, 10, 25, true  },
		{ TEXT("Gambero di sale"),    2 | 1,      18.f, 0.15f,  5,  5, 12, false },
		{ TEXT("Storione nero"),      8 | 32,      3.f, 0.85f, 45, 90, 200, false },
		// I PESCI RARI DEI LAGHI DEGLI AVAMPOSTI: solo lì, più forti, più punti; alcuni hanno una gemma in pancia
		{ TEXT("Trota fantasma"),       4 | 16,    10.f, 0.60f, 40, 30, 70, true,  1, TEXT("Perla") },
		{ TEXT("Pesce specchio"),       1 | 4,      6.f, 0.70f, 55, 20, 45, false, 1, TEXT("Opale") },
		{ TEXT("Carpa di rame"),        2 | 8,      9.f, 0.75f, 60, 50, 110, false, 2, TEXT("Granato") },
		{ TEXT("Pesce di brace"),       16 | 32,    5.f, 0.85f, 80, 30, 80, true,  2, TEXT("Rubino") },
		{ TEXT("Cieco del Mercato"),    32 | 1,     9.f, 0.70f, 70, 40, 90, true,  3, TEXT("Topazio") },
		{ TEXT("Medusa d'abisso"),      16,         4.f, 0.80f, 95, 20, 60, true,  3, TEXT("Zaffiro") },
		{ TEXT("Pesce che ricorda"),    8 | 16,     5.f, 0.90f, 120, 60, 140, false, 4, TEXT("Smeraldo") },
		{ TEXT("Leviatano bambino"),    32,         1.f, 0.98f, 250, 200, 420, true, 4, TEXT("Diamante") },
		{ TEXT("Re dello Stagno"),    16 | 32,     1.f, 0.95f, 80, 120, 260, true },
	};
	constexpr int32 NPesci = UE_ARRAY_COUNT(GPesci);
	constexpr int32 NEsche = UE_ARRAY_COUNT(GEsche);
	struct FPremio { const TCHAR* Nome; int32 Costo; int32 Tipo; };   // Tipo 0 accessorio, 1 pozione, 2 arma
	const FPremio GPremi[] = {
		{ TEXT("Attacco +1"), 50, 0 }, { TEXT("Resistenza +1"), 50, 0 }, { TEXT("Velocità +1"), 50, 0 }, { TEXT("Magia +1"), 50, 0 },
		{ TEXT("Pietra di Fuoco"), 50, 0 }, { TEXT("Pietra di Gelo"), 50, 0 }, { TEXT("Pietra di Tuono"), 50, 0 }, { TEXT("Pietra di Vento"), 50, 0 }, { TEXT("Pietra Sacra"), 50, 0 }, { TEXT("Pietra del Vuoto"), 50, 0 }, { TEXT("Pietra d'Acqua"), 50, 0 }, { TEXT("Pietra d'Erba"), 50, 0 },
		{ TEXT("Granato"), 100, 0 }, { TEXT("Perla"), 100, 0 }, { TEXT("Rubino"), 100, 0 }, { TEXT("Zaffiro"), 100, 0 }, { TEXT("Ametista"), 100, 0 }, { TEXT("Opale"), 100, 0 },
		{ TEXT("Topazio"), 100, 0 }, { TEXT("Peridoto"), 100, 0 }, { TEXT("Smeraldo"), 100, 0 }, { TEXT("Diamante"), 200, 0 },
		{ TEXT("Pozione"), 30, 1 }, { TEXT("Polvere riparatrice"), 20, 3 }, { TEXT("Polvere d'ABS"), 60, 3 }, { TEXT("Olio d'arma"), 40, 3 },
		{ TEXT("Polvere di potenziamento"), 180, 3 }, { TEXT("Candela benedetta"), 40, 3 }, { TEXT("Lacrima d'ombra"), 40, 3 },
		{ TEXT("Lama dello Stagno"), 1500, 2 },
	};
	constexpr int32 NPremi = UE_ARRAY_COUNT(GPremi);
}

int32 AGolaGameMode::PescaNumEsche() { return NEsche; }
FString AGolaGameMode::PescaEscaNome(int32 i) { return i >= 0 && i < NEsche ? GEsche[i].Nome : TEXT(""); }
int32 AGolaGameMode::PescaEscaPrezzo(int32 i) { return i >= 0 && i < NEsche ? GEsche[i].Prezzo : 0; }
int32 AGolaGameMode::PescaNumPesci() { return NPesci; }
FString AGolaGameMode::PescaPesceNome(int32 i) { return i >= 0 && i < NPesci ? GPesci[i].Nome : TEXT(""); }
int32 AGolaGameMode::PescaNumPremi() { return NPremi; }
FString AGolaGameMode::PescaPremioNome(int32 i) { return i >= 0 && i < NPremi ? GPremi[i].Nome : TEXT(""); }
int32 AGolaGameMode::PescaPremioCosto(int32 i) { return i >= 0 && i < NPremi ? GPremi[i].Costo : 0; }
float AGolaGameMode::PescaForza() const { return (PescaPesce >= 0 && PescaPesce < NPesci ? GPesci[PescaPesce].Forza : 0.3f) * (1.f - 0.12f * FMath::Max(0, CannaLv() - 1)); }   // una canna migliore regge meglio i pesci forti

int32 AGolaGameMode::CannaLv() const { return Flags.Contains(TEXT("canna_3")) ? 3 : Flags.Contains(TEXT("canna_2")) ? 2 : Flags.Contains(TEXT("canna_1")) ? 1 : 0; }
void AGolaGameMode::PescaApri() {
	if (!InInterior() || InteriorKind != TEXT("avamposto")) PescaLuogo = 0;
	if (CannaLv() <= 0) { Msg(PescaLuogo > 0 ? TEXT("Senza canna non si pesca. La Bottega delle Canne è a Soglia, accanto allo Stagno del Sale.") : TEXT("Il pescatore ti guarda le mani vuote: «Senza canna? Qui non si pesca con le dita. La Bottega delle Canne è qui accanto, allo stagno.»")); return; }
	PescaFase = -1; PescaSel = 0; OpenMenu(8);
	if (!Flags.Contains(TEXT("pesca_regalo"))) { Flags.Add(TEXT("pesca_regalo")); Esche.FindOrAdd(GEsche[0].Nome) += 10; Msg(TEXT("Il pescatore ti lancia un barattolo: «Dieci vermi. Il primo giro lo offre lo stagno.»")); }
	Msg(TEXT("Pescatore: «Qui il sale tiene lontani i pesci stupidi. Quelli che restano li devi meritare. L'esca giusta, la mano ferma.»")); }

void AGolaGameMode::PescaCompraEsca(int32 i, AGolaCharacter* P) {
	if (!P || i < 0 || i >= NEsche) return; const int32 Pr = GEsche[i].Prezzo * 5;   // a mazzetti da 5
	if (P->Monete < Pr) { Msg(TEXT("Pescatore: «Senza soldi niente esca. Puoi sempre provare col dito.»")); return; }
	P->Monete -= Pr; Esche.FindOrAdd(GEsche[i].Nome) += 5; Msg(FString::Printf(TEXT("+5 %s (%d monete)"), GEsche[i].Nome, Pr));
}

bool AGolaGameMode::PescaLancia(int32 Esca) {
	if (Esca < 0 || Esca >= NEsche) return false; int32& N = Esche.FindOrAdd(GEsche[Esca].Nome); if (N <= 0) { Msg(TEXT("Non hai più quell'esca.")); return false; }
	N--; bPescaRilasciabile = false; PescaEsca = Esca; PescaFase = 1; PescaT = 0.f; PescaFinte = FMath::RandRange(0, 3); PescaProssimo = FMath::FRandRange(2.f, 6.f); PescaMorso = false;
	// sceglie il pesce: peso della specie, x4 se l'esca è gradita, niente notturni di giorno (il Re solo di notte e solo con la luna... cioè dopo le 22)
	const bool bNotte = World.Hour >= 20.f || World.Hour < 5.f; float Tot = 0.f; float W[NPesci];
	for (int32 i = 0; i < NPesci; i++) { float w = GPesci[i].Peso * ((GPesci[i].Esche >> Esca) & 1 ? 4.f : 0.25f); if (GPesci[i].bNotte && !bNotte) w *= 0.1f; if (i == NPesci - 1 && !(World.Hour >= 22.f || World.Hour < 4.f)) w = 0.f;
		if (GPesci[i].Luogo > 0 && GPesci[i].Luogo != PescaLuogo) w = 0.f; if (PescaLuogo > 0 && GPesci[i].Luogo == 0) w *= (i == NPesci - 1 ? 0.f : 0.5f);   // ogni lago ha i suoi pesci rari; il Re vive solo nello Stagno
		W[i] = w; Tot += w; }
	float R = FMath::FRand() * Tot; PescaPesce = 0; for (int32 i = 0; i < NPesci; i++) { R -= W[i]; if (R <= 0.f) { PescaPesce = i; break; } }
	PescaCm = FMath::FRandRange(GPesci[PescaPesce].CmMin, GPesci[PescaPesce].CmMax);
	return true;
}

/** Fase ATTESA: true quando il galleggiante va giù davvero (finestra per ferrare). bFinta = tremolio senza pesce. */
void AGolaGameMode::PescaTick(float Dt, bool bPremuto, bool bTieni, int32 Sterzo) {
	PescaT += Dt;
	if (PescaFase == 1) {
		if (!PescaMorso && PescaT >= PescaProssimo) { PescaT = 0.f;
			if (PescaFinte > 0) { PescaFinte--; PescaFinta = 0.35f; PescaProssimo = FMath::FRandRange(1.f, 3.f); }
			else { PescaMorso = true; PescaFinestra = FMath::Lerp(0.75f, 0.4f, PescaForza()); } }
		if (PescaFinta > 0.f) PescaFinta -= Dt;
		if (bPremuto) {
			if (PescaMorso && PescaT <= PescaFinestra) { PescaFase = 2; PescaT = 0.f; PescaTensione = 0.4f; PescaDist = 1.f; PescaStrappo = 0.f; PescaZero = 0.f; PescaDir = FMath::RandBool() ? 1 : -1; PescaDirT = 1.f; PescaX = 0.f; PescaSaltoT = 0.f; PescaAvvisoT = 0.f; PescaProssimoSalto = FMath::FRandRange(3.f, 6.f); PescaVerdeT = 0.f; PescaLottaT = 0.f; PescaSchivati = 0;
				const float Cm = PescaCm; Msg(Cm > 100.f ? TEXT("Ferrato! L'ombra è ENORME.") : Cm > 40.f ? TEXT("Ferrato! Un'ombra grossa.") : TEXT("Ferrato!")); }
			else { PescaFase = 3; PescaEsito = 0; Msg(PescaFinta > 0.f ? TEXT("Era solo la corrente. Il pesce si è spaventato.") : TEXT("Troppo presto: l'esca è andata.")); } }
		else if (PescaMorso && PescaT > PescaFinestra) { PescaFase = 3; PescaEsito = 0; Msg(TEXT("Il galleggiante torna su. Se l'è mangiata ed è andato.")); }
	} else if (PescaFase == 2) {
		const float F = PescaForza();
		PescaStrappo -= Dt; if (PescaStrappo <= 0.f) { PescaStrappo = FMath::FRandRange(0.6f, 2.2f) * (1.2f - F); PescaColpo = FMath::FRandRange(0.15f, 0.35f) * (0.5f + F); }
		float dT = bTieni ? 0.55f : -0.45f; if (PescaColpo > 0.f) { dT += 1.6f * F; PescaColpo -= Dt; }
		PescaLottaT += Dt;
		// IL PESCE SI STANCA (come Red Dead): tienilo in zona verde tirando dalla parte giusta e cede per qualche secondo
		if (PescaStancoT > 0.f) { PescaStancoT -= Dt; PescaColpo = 0.f; }
		// IL PESCE TIRA DI LATO (come Final Fantasy XV e Red Dead): tira la canna dalla parte opposta e la lenza regge e recuperi in fretta; dalla stessa parte la tensione schizza
		PescaDirT -= Dt; if (PescaDirT <= 0.f) { PescaDir = -PescaDir; PescaDirT = FMath::FRandRange(0.9f, 2.6f) * (1.25f - F * 0.6f); }
		PescaX = FMath::Clamp(PescaX + PescaDir * Dt * (0.4f + 0.5f * F), -1.f, 1.f);
		float Recupero = PescaStancoT > 0.f ? 2.2f : 1.f; if (PescaStancoT <= 0.f && Sterzo != 0 && bTieni) { if (Sterzo == -PescaDir) { dT -= 0.3f; Recupero = 1.45f; } else { dT += 0.45f; Recupero = 0.6f; } }
		// IL SALTO (come Zelda): un avviso, poi il pesce salta fuori dall'acqua; se in quel momento tiri, la lenza si spezza quasi sempre. Molla!
		PescaProssimoSalto -= Dt; if (PescaProssimoSalto <= 0.f && PescaAvvisoT <= 0.f && PescaSaltoT <= 0.f && F > 0.35f) PescaAvvisoT = 0.55f;
		if (PescaAvvisoT > 0.f) { PescaAvvisoT -= Dt; if (PescaAvvisoT <= 0.f) PescaSaltoT = 0.6f; }
		if (PescaSaltoT > 0.f) { PescaSaltoT -= Dt; if (bTieni) dT += 2.2f; Recupero = 0.f; if (PescaSaltoT <= 0.f) { if (!bTieni) { PescaSchivati++; Msg(TEXT("Hai mollato al momento giusto!")); } PescaProssimoSalto = FMath::FRandRange(4.f, 8.f) * (1.3f - F * 0.5f); } }
		PescaTensione = FMath::Clamp(PescaTensione + dT * Dt, 0.f, 1.f);
		if (bTieni && PescaTensione < 0.92f) PescaDist -= Dt * (0.16f - 0.08f * F) * (1.f + 0.15f * FMath::Max(0, CannaLv() - 1)) * (PescaColpo > 0.f ? 0.2f : 1.f) * Recupero;
		if (PescaTensione >= 0.45f && PescaTensione <= 0.8f) { PescaVerdeT += Dt; if (bTieni && Sterzo == -PescaDir) { PescaStanco += Dt * (0.22f - 0.12f * F); if (PescaStanco >= 1.f) { PescaStanco = 0.f; PescaStancoT = 2.5f; Msg(TEXT("Il pesce è stanco: tira, tira!")); } } }   // la zona verde (come Stardew Valley): tenerla lì fa il recupero perfetto
		if (PescaTensione <= 0.02f) PescaZero += Dt; else PescaZero = 0.f;
		if (PescaTensione >= 1.f) { PescaFase = 3; PescaEsito = 0; Msg(TEXT("SNAP. La lenza si è spezzata.")); }
		else if (PescaZero > 1.5f) { PescaFase = 3; PescaEsito = 0; Msg(TEXT("La lenza è troppo molle: il pesce si è liberato.")); }
		else if (PescaDist <= 0.f) PescaPreso();
	}
}

void AGolaGameMode::PescaPreso() {
	PescaFase = 3; PescaEsito = 1; const FPesce& Q = GPesci[PescaPesce];
	const float Rel = (PescaCm - Q.CmMin) / FMath::Max(1.f, Q.CmMax - Q.CmMin);
	bPescaRilasciabile = true; PescaStanco = 0.f; PescaStancoT = 0.f;
	const bool bPerfetto = PescaLottaT > 1.f && PescaVerdeT / PescaLottaT >= 0.6f;
	const bool bNuovo = !RegistroPesca.Contains(Q.Nome);
	const int32 PP = FMath::RoundToInt(Q.PP * (0.7f + 0.8f * Rel) * (bPerfetto ? 1.5f : 1.f) * (1.f + 0.25f * PescaSchivati) * (bNuovo ? 2.f : 1.f)); PuntiPesca += PP;
	FString& Rec = RegistroPesca.FindOrAdd(Q.Nome); int32 Num = 0; float Max = 0.f; { FString A, B; if (Rec.Split(TEXT("|"), &A, &B)) { Num = FCString::Atoi(*A); Max = FCString::Atof(*B); } }
	const bool bRecord = PescaCm > Max; Num++; Max = FMath::Max(Max, PescaCm); Rec = FString::Printf(TEXT("%d|%.1f"), Num, Max);
	Materials.FindOrAdd(FString(TEXT("Pesce: ")) + Q.Nome)++;   // la taverna lo cucina
	FString Extra;
	if (bPerfetto) Extra += TEXT("  RECUPERO PERFETTO (PP x1,5).");
	if (PescaSchivati > 0) Extra += FString::Printf(TEXT("  Salti schivati: %d."), PescaSchivati);
	if (bNuovo) Extra += TEXT("  SPECIE NUOVA nel registro (PP x2).");
	if (AGolaCharacter* Pg = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) {
		if (Q.Gemma && FMath::FRand() < (bNuovo ? 1.f : 0.25f) + Rel * 0.2f) if (const FGolaAccessorio* G = FGolaGear::Accessorio(Q.Gemma)) { Pg->Borsa.Add(*G); Extra += FString::Printf(TEXT("  Nella pancia c'era una gemma: %s!"), Q.Gemma); }   // come in Dark Cloud: le gemme si pescano
		int32 Specie = 0; for (int32 i = 0; i < NPesci; i++) if (RegistroPesca.Contains(GPesci[i].Nome)) Specie++;
		if (Specie >= NPesci && !Flags.Contains(TEXT("pesca_collezione"))) { Flags.Add(TEXT("pesca_collezione")); Materials.FindOrAdd(TEXT("Polvere di potenziamento")) += 3; Pg->Monete += 3000;
			Extra += TEXT("  REGISTRO COMPLETO: i pescatori di Soglia ti regalano tre Polveri di potenziamento e 3000 monete."); } }
	if (PescaPesce == NPesci - 1) { ReStagno++;   // come il Mardan Garayan: ogni Re fa crescere la Lama dello Stagno
		if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) for (FGolaArma& A : P->Armi) if (A.Def == TEXT("Lama dello Stagno")) { A.V.Attacco += 6.f; A.V.Elem[6] += 4.f; A.V.Anti[4] += 3.f; A.V.Limita(); Extra = TEXT("  La Lama dello Stagno vibra: è diventata più forte."); }
		if (Extra.IsEmpty()) Extra = TEXT("  I pescatori smettono di parlare e ti guardano."); }
	PescaUltimo = FString::Printf(TEXT("%s — %.1f cm — +%d PP%s"), Q.Nome, PescaCm, PP, bRecord ? TEXT(" — NUOVO RECORD") : TEXT(""));
	Msg(PescaUltimo + Extra);
}

bool AGolaGameMode::PescaScambia(int32 i, AGolaCharacter* P) {
	if (!P || i < 0 || i >= NPremi) return false; const FPremio& R = GPremi[i];
	if (PuntiPesca < R.Costo) { Msg(TEXT("Pescatore: «Pochi punti. Torna con qualcosa di più grosso.»")); return false; }
	if (R.Tipo == 0) { const FGolaAccessorio* X = FGolaGear::Accessorio(R.Nome); if (!X) return false; P->Borsa.Add(*X); }
	else if (R.Tipo == 1) P->Potions++;
	else if (R.Tipo == 3) Materials.FindOrAdd(R.Nome)++;
	else { for (const FGolaArma& A : P->Armi) if (A.Def == R.Nome) { Msg(TEXT("Pescatore: «Ce l'hai già. Una basta, fidati.»")); return false; }
		FGolaArma A = FGolaGear::Nuova(R.Nome); A.V.Attacco += 6.f * ReStagno; A.V.Elem[6] += 4.f * ReStagno; A.V.Limita(); P->Armi.Add(A); }
	PuntiPesca -= R.Costo; Msg(FString::Printf(TEXT("Scambiato: %s (-%d PP)"), R.Nome, R.Costo)); return true;
}

FString AGolaGameMode::PescaRegistroRiga(int32 i) const {
	if (i < 0 || i >= NPesci) return TEXT(""); const FString* Rec = RegistroPesca.Find(GPesci[i].Nome);
	if (!Rec) return TEXT("???");
	FString A, B; Rec->Split(TEXT("|"), &A, &B); return FString::Printf(TEXT("%s   x%s   record %s cm"), GPesci[i].Nome, *A, *B);
}

// rilasciare il pesce appena preso (come Red Dead): niente pesce da cucinare, ma la Gola lo ricorda (onore)
void AGolaGameMode::PescaRilascia() {
	if (!bPescaRilasciabile || PescaPesce < 0 || PescaPesce >= NPesci) return; bPescaRilasciabile = false;
	const FString K = FString(TEXT("Pesce: ")) + GPesci[PescaPesce].Nome; if (int32* N = Materials.Find(K)) { (*N)--; if (*N <= 0) Materials.Remove(K); }
	AddOnore(GPesci[PescaPesce].Luogo > 0 || PescaPesce == NPesci - 1 ? 2.f : 0.5f, TEXT("hai ridato un pesce all'acqua")); PuntiPesca += 3;
	Msg(FString::Printf(TEXT("Rimetti %s in acqua. Ti guarda un attimo e sparisce. (+onore, +3 PP)"), GPesci[PescaPesce].Nome));
}
