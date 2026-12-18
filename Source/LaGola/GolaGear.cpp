#include "GolaGear.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

// ============================================================================
//  EQUIPAGGIAMENTO — regole e catalogo provvisorio (numeri a sentimento: si bilanciano giocando)
// ============================================================================

const TCHAR* GolaAbil::Nome(int32 Bit) {
	static const TCHAR* N[] = { TEXT("Assorbi vita"), TEXT("Critico"), TEXT("ABS su"), TEXT("Furto"), TEXT("Veleno"), TEXT("Non si spezza"), TEXT("Riflessi"), TEXT("Ruba anima"),
		TEXT("Rigenerazione"), TEXT("Spine"), TEXT("Assorbi magia"), TEXT("Passo silenzioso"), TEXT("Ultimo respiro") };
	return Bit >= 0 && Bit < GolaAbil::Count ? N[Bit] : TEXT("?");
}

FGolaArmaValori& FGolaArmaValori::operator+=(const FGolaArmaValori& O) {
	Attacco += O.Attacco; Resistenza += O.Resistenza; Velocita += O.Velocita; Magia += O.Magia;
	for (int32 i = 0; i < GOLA_NELEM; i++) Elem[i] += O.Elem[i]; for (int32 i = 0; i < 6; i++) Anti[i] += O.Anti[i];
	Abil |= O.Abil; return *this;
}
FGolaArmaValori FGolaArmaValori::Scala(float K) const {
	FGolaArmaValori R; R.Attacco = Attacco * K; R.Resistenza = Resistenza * K; R.Velocita = Velocita * K; R.Magia = Magia * K;
	for (int32 i = 0; i < GOLA_NELEM; i++) R.Elem[i] = FMath::FloorToFloat(Elem[i] * K); for (int32 i = 0; i < 6; i++) R.Anti[i] = FMath::FloorToFloat(Anti[i] * K);
	R.Abil = Abil; return R;
}
void FGolaArmaValori::Limita() {
	Attacco = FMath::Max(0.f, Attacco); Resistenza = FMath::Max(0.f, Resistenza); Velocita = FMath::Max(0.f, Velocita); Magia = FMath::Max(0.f, Magia);
	// SACRO e VUOTO si annullano: ciò che è vuoto non è sacro. Una pietra del Vuoto toglie al Sacro quanto aggiunge, e viceversa
	{ const float Sa = Elem[4], Vu = Elem[5]; Elem[4] = FMath::Max(0.f, Sa - Vu); Elem[5] = FMath::Max(0.f, Vu - Sa); }
	for (int32 i = 0; i < GOLA_NELEM; i++) Elem[i] = FMath::Clamp(Elem[i], 0.f, 99.f); for (int32 i = 0; i < 6; i++) Anti[i] = FMath::Clamp(Anti[i], 0.f, 99.f);
}

FGolaArmaValori FGolaArma::Totale() const {
	FGolaArmaValori T = V;
	for (int32 i = 0; i < Slot.Num(); i++) if (!Slot[i].Nome.IsEmpty()) { T += Slot[i].V; if (SlotX2(i)) { FGolaArmaValori D = Slot[i].V; D.Abil = 0; T += D; } }
	if (!Sfera.Nome.IsEmpty()) T += Sfera.V;
	T.Limita(); return T;
}

float FGolaArmatura::DifesaTot() const { float D = Difesa * (1.f + 0.15f * Miglioria); for (const FGolaAccessorio& X : Slot) D += X.Difesa; return D; }

// ---------------------------------------------------------------- CATALOGO
namespace {
	struct KV { int32 K; float V; };
	FGolaArmaValori Val(float A, float R, float S, float M, std::initializer_list<KV> E = {}, std::initializer_list<KV> An = {}, uint32 Ab = 0) {
		FGolaArmaValori V; V.Attacco = A; V.Resistenza = R; V.Velocita = S; V.Magia = M; for (const KV& P : E) V.Elem[P.K] = P.V; for (const KV& P : An) V.Anti[P.K] = P.V; V.Abil = Ab; return V;
	}
	enum { FU = 0, GE, TU, VE, SA, VU };
	enum { BE = 0, NM, SP, DE, DR, ER };
	FGolaRamo Ramo(const TCHAR* Verso, FGolaArmaValori S) { FGolaRamo R; R.Verso = Verso; R.Soglie = S; return R; }
}

const TArray<FGolaArmaDef>& FGolaGear::Armi() {
	static TArray<FGolaArmaDef> A;
	if (A.Num()) return A;
	auto Add = [&](const TCHAR* N, EGolaArmaTipo T, FGolaArmaValori B, float W, int32 Sl, int32 Pr, TArray<FGolaRamo> Ra, const TCHAR* D) {
		FGolaArmaDef X; X.Nome = N; X.Tipo = T; X.Base = B; X.WHPMax = W; X.Slot = Sl; X.Prezzo = Pr; X.Rami = MoveTemp(Ra); X.Desc = D; A.Add(X); };
	using T = EGolaArmaTipo;
	// --- spade: la linea del Discensore (iniziale) ---
	Add(TEXT("Lama del Discensore"), T::Spada, Val(14, 20, 50, 10), 40, 2, 0, { Ramo(TEXT("Lama di Brace"), Val(28, 0, 0, 0, { { FU, 12 } })), Ramo(TEXT("Lama Sacrata"), Val(26, 0, 0, 0, { { SA, 12 } }, { { NM, 8 } })) }, TEXT("La spada con cui scendono tutti. Non si perde mai."));
	Add(TEXT("Lama di Brace"), T::Spada, Val(30, 22, 52, 14, { { FU, 10 } }), 45, 3, 900, { Ramo(TEXT("Fiamma Nera"), Val(48, 0, 0, 20, { { FU, 35 }, { VU, 10 } })) }, TEXT("Il filo resta caldo anche nell'acqua."));
	Add(TEXT("Lama Sacrata"), T::Spada, Val(28, 26, 50, 18, { { SA, 10 } }, { { NM, 8 } }), 50, 3, 900, { Ramo(TEXT("Ultima Campana"), Val(46, 30, 0, 0, { { SA, 35 } }, { { NM, 25 } })) }, TEXT("Benedetta al tempio. I morti la sentono arrivare."));
	Add(TEXT("Fiamma Nera"), T::Spada, Val(52, 24, 55, 26, { { FU, 30 }, { VU, 12 } }, {}, GolaAbil::Critico), 55, 4, 0, {}, TEXT("Brucia anche chi la impugna, se non sta attento."));
	Add(TEXT("Ultima Campana"), T::Spada, Val(50, 34, 50, 28, { { SA, 30 } }, { { NM, 25 }, { SP, 10 } }, GolaAbil::Rigenerazione), 65, 4, 0, {}, TEXT("Suona una volta sola per ogni anima che libera."));
	// --- altre linee base ---
	Add(TEXT("Spadone di Cava"), T::Spadone, Val(26, 34, 25, 4), 60, 2, 600, { Ramo(TEXT("Spaccaroccia"), Val(42, 40, 0, 0, {}, { { DR, 10 } })) }, TEXT("Lento, pesante, onesto."));
	Add(TEXT("Spaccaroccia"), T::Spadone, Val(46, 44, 26, 6, {}, { { DR, 12 }, { BE, 8 } }), 75, 3, 0, {}, TEXT("I draghi giovani lo temono per istinto."));
	Add(TEXT("Accetta del Boscaiolo"), T::Ascia, Val(22, 26, 35, 6, {}, { { BE, 6 } }), 45, 2, 450, { Ramo(TEXT("Ascia Sanguinaria"), Val(36, 0, 30, 0, {}, { { BE, 20 } })) }, TEXT("Fatta per gli alberi. Funziona anche con il resto."));
	Add(TEXT("Ascia Sanguinaria"), T::Ascia, Val(40, 28, 36, 8, { { VU, 6 } }, { { BE, 22 } }, GolaAbil::AssorbiVita), 50, 3, 0, {}, TEXT("Beve dal taglio. Ti restituisce un sorso."));
	Add(TEXT("Mazza dell'Ossario"), T::Mazza, Val(20, 38, 30, 8, {}, { { NM, 10 } }), 55, 2, 500, { Ramo(TEXT("Martello del Concilio"), Val(36, 45, 0, 0, { { SA, 15 } }, { { NM, 20 } })) }, TEXT("Le ossa si rompono meglio con il ferro tondo."));
	Add(TEXT("Martello del Concilio"), T::Mazza, Val(40, 50, 30, 14, { { SA, 16 } }, { { NM, 24 } }), 70, 3, 0, {}, TEXT("Ogni colpo è una preghiera breve."));
	Add(TEXT("Lancia del Guado"), T::Lancia, Val(20, 24, 45, 8, { { GE, 6 } }), 40, 2, 550, { Ramo(TEXT("Zanna di Ghiaccio"), Val(34, 0, 50, 0, { { GE, 20 } })) }, TEXT("Tiene lontano quello che morde."));
	Add(TEXT("Zanna di Ghiaccio"), T::Lancia, Val(38, 26, 52, 16, { { GE, 22 } }, { { DR, 8 } }), 45, 3, 0, {}, TEXT("Lascia una scia di brina dove passa."));
	Add(TEXT("Pugnali del Vicolo"), T::Pugnali, Val(12, 16, 70, 6, {}, {}, GolaAbil::Furto), 30, 2, 400, { Ramo(TEXT("Pugnali Velenosi"), Val(22, 0, 75, 0, { { VU, 8 } })) }, TEXT("Rapidi. Ogni tanto ti mettono qualcosa in tasca."));
	Add(TEXT("Pugnali Velenosi"), T::Pugnali, Val(24, 16, 78, 10, { { VU, 10 } }, {}, GolaAbil::Furto | GolaAbil::Veleno), 30, 3, 0, {}, TEXT("Il taglio è piccolo. Il resto lo fa il veleno."));
	Add(TEXT("Arco di Frassino"), T::Arco, Val(16, 20, 50, 10, { { VE, 6 } }), 35, 2, 450, { Ramo(TEXT("Arco del Vento"), Val(28, 0, 55, 0, { { VE, 20 } })) }, TEXT("Leggero. Le frecce volano dritte."));
	Add(TEXT("Arco del Vento"), T::Arco, Val(30, 22, 58, 18, { { VE, 22 } }, { { SP, 8 } }), 40, 3, 0, {}, TEXT("La freccia arriva prima del suono."));
	Add(TEXT("Balestra della Vigilanza"), T::Balestra, Val(24, 30, 25, 6, { { TU, 4 } }), 50, 2, 650, {}, TEXT("Lenta da ricaricare. Non sbaglia."));
	Add(TEXT("Bastone dell'Erborista"), T::Bastone, Val(8, 20, 40, 24, { { SA, 6 }, { GE, 6 } }), 35, 3, 500, { Ramo(TEXT("Bastone dei Tre Fuochi"), Val(14, 0, 0, 45, { { FU, 15 }, { GE, 15 }, { TU, 15 } })) }, TEXT("Più utile per le magie che per le teste."));
	Add(TEXT("Bastone dei Tre Fuochi"), T::Bastone, Val(16, 22, 42, 50, { { FU, 16 }, { GE, 16 }, { TU, 16 } }, {}, GolaAbil::AbsSu), 40, 4, 0, {}, TEXT("Tre elementi che non litigano mai. Quasi."));
	// --- armi da fuoco: stile a colpi e ricarica (pistola a una mano; pistola pesante e doppie pistole a due mani) ---
	Add(TEXT("Pistola del Ponte"), T::Pistola, Val(18, 14, 60, 8, { { TU, 4 } }), 40, 2, 700, { Ramo(TEXT("Pistola Runica"), Val(30, 0, 62, 0, { { TU, 15 } })) }, TEXT("Sei colpi, poi ricarichi. Nell'altra mano ci sta una magia."));
	Add(TEXT("Pistola Runica"), T::Pistola, Val(32, 16, 64, 16, { { TU, 16 }, { FU, 6 } }), 45, 3, 0, {}, TEXT("Le rune sulla canna si accendono a ogni colpo."));
	Add(TEXT("Archibugio del Bastione"), T::PistolaPesante, Val(36, 22, 20, 6, { { FU, 6 } }, { { DR, 6 } }), 55, 2, 1100, { Ramo(TEXT("Bocca di Drago"), Val(55, 0, 0, 0, { { FU, 20 } }, { { DR, 15 } })) }, TEXT("Due colpi e una ricarica lunga. Quello che colpisce non si rialza in fretta."));
	Add(TEXT("Bocca di Drago"), T::PistolaPesante, Val(58, 26, 22, 10, { { FU, 22 } }, { { DR, 18 } }, GolaAbil::Critico), 60, 3, 0, {}, TEXT("Il rinculo è un calcio di mulo."));
	Add(TEXT("Gemelle del Vicolo"), T::DoppiePistole, Val(12, 12, 78, 6), 35, 2, 1000, { Ramo(TEXT("Gemelle del Tuono"), Val(22, 0, 80, 0, { { TU, 14 } })) }, TEXT("Una per mano: dodici colpi rapidi prima di ricaricare."));
	Add(TEXT("Gemelle del Tuono"), T::DoppiePistole, Val(24, 14, 82, 10, { { TU, 15 } }), 40, 3, 0, {}, TEXT("Sparano a turno, come un temporale che non smette."));
	// --- lame nuove ---
	Add(TEXT("Lama Lunga del Pellegrino"), T::LamaLunga, Val(22, 22, 42, 10), 45, 2, 650, { Ramo(TEXT("Lama Lunga del Vespro"), Val(36, 0, 45, 0, { { SA, 12 } })) }, TEXT("Più lunga di una spada, più leggera di uno spadone. Si porta con una mano sola."));
	Add(TEXT("Lama Lunga del Vespro"), T::LamaLunga, Val(40, 24, 46, 16, { { SA, 14 } }, { { NM, 10 } }), 50, 3, 0, {}, TEXT("Al tramonto il filo diventa rosso."));
	Add(TEXT("Spada Corta del Guardiano"), T::SpadaCorta, Val(13, 20, 66, 8), 35, 2, 380, { Ramo(TEXT("Spada Corta del Bastione"), Val(24, 30, 0, 0)) }, TEXT("Corta e veloce: con lo scudo è la difesa delle guardie di Soglia."));
	Add(TEXT("Spada Corta del Bastione"), T::SpadaCorta, Val(26, 32, 68, 10, {}, {}, GolaAbil::NonSiSpezza), 45, 3, 0, {}, TEXT("Non si spezza. Le guardie la tramandano."));
	Add(TEXT("Lame Gemelle"), T::DoppieLame, Val(15, 14, 74, 8), 35, 2, 700, { Ramo(TEXT("Lame della Danza"), Val(26, 0, 78, 0, { { VE, 12 } })) }, TEXT("Due lame, una per mano. Colpi rapidi, niente scudo."));
	Add(TEXT("Lame della Danza"), T::DoppieLame, Val(28, 16, 80, 12, { { VE, 14 } }, {}, GolaAbil::Critico), 40, 3, 0, {}, TEXT("Chi le usa sembra ballare."));
	// unica: si ottiene solo coi Punti Pesca; ogni Re dello Stagno pescato la rafforza (come la Mardan Eins)
	Add(TEXT("Lama dello Stagno"), T::Spada, Val(18, 30, 55, 12, { { GE, 8 } }, { { DR, 6 } }), 55, 3, 0, {}, TEXT("Una lama di pescatore. Cresce ogni volta che il Re dello Stagno esce dall'acqua."));
	// unica: la spada del principe Calen (si ottiene solo uccidendolo nella Gola, dopo la rivolta)
	Add(TEXT("Spada Reale di Ardovan"), T::Spada, Val(95, 60, 65, 40, { { SA, 40 }, { TU, 25 } }, { { DE, 30 }, { NM, 30 }, { ER, 30 } }, GolaAbil::Critico | GolaAbil::AssorbiVita | GolaAbil::NonSiSpezza), 99, 5, 0, {}, TEXT("La spada dei re di Soglia. Non si spezza, non si sporca, non perdona."));
	CaricaCatalogo(A);
	return A;
}
// IL CATALOGO DELLE ARMI (8 nov): 23.760 armi benedette e maledette generate da Tools\genera_armi.py. Le armi fatte a mano qui sopra restano
// (sono le "uniche"); le armi base ricevono gli 8 rami del catalogo, uno per elemento. Si legge una volta sola (json ~16 MB).
void FGolaGear::CaricaCatalogo(TArray<FGolaArmaDef>& A) {
	FString Testo; const FString P1 = FPaths::ProjectContentDir() / TEXT("Dati/armi.json"), P2 = FPaths::ProjectDir() / TEXT("Content_Raw/Dati/armi.json");
	if (!FFileHelper::LoadFileToString(Testo, *P1) && !FFileHelper::LoadFileToString(Testo, *P2)) { UE_LOG(LogTemp, Warning, TEXT("[ARMI] catalogo non trovato")); return; }
	TSharedPtr<FJsonObject> Root; const TSharedRef<TJsonReader<>> Rd = TJsonReaderFactory<>::Create(Testo);
	if (!FJsonSerializer::Deserialize(Rd, Root) || !Root.IsValid()) { UE_LOG(LogTemp, Warning, TEXT("[ARMI] catalogo illeggibile")); return; }
	static const TCHAR* ElN[8] = { TEXT("Fuoco"), TEXT("Gelo"), TEXT("Tuono"), TEXT("Vento"), TEXT("Sacro"), TEXT("Vuoto"), TEXT("Acqua"), TEXT("Erba") };
	static const TCHAR* AnN[6] = { TEXT("Bestia"), TEXT("NonMorto"), TEXT("Spirito"), TEXT("Demone"), TEXT("Drago"), TEXT("Errante") };
	auto Valori = [&](const TSharedPtr<FJsonObject>& O) { FGolaArmaValori V; if (!O.IsValid()) return V;
		double D = 0; if (O->TryGetNumberField(TEXT("att"), D)) V.Attacco = (float)D; if (O->TryGetNumberField(TEXT("res"), D)) V.Resistenza = (float)D; if (O->TryGetNumberField(TEXT("vel"), D)) V.Velocita = (float)D; if (O->TryGetNumberField(TEXT("mag"), D)) V.Magia = (float)D;
		const TSharedPtr<FJsonObject>* E = nullptr; if (O->TryGetObjectField(TEXT("el"), E)) for (int32 i = 0; i < 8; i++) if ((*E)->TryGetNumberField(ElN[i], D)) V.Elem[i] = (float)D;
		if (O->TryGetObjectField(TEXT("anti"), E)) for (int32 i = 0; i < 6; i++) if ((*E)->TryGetNumberField(AnN[i], D)) V.Anti[i] = (float)D;
		return V; };
	auto Tipo = [](const FString& S, EGolaArmaTipo& Out) { const UEnum* En = StaticEnum<EGolaArmaTipo>(); const int64 v = En ? En->GetValueByNameString(S) : INDEX_NONE; if (v == INDEX_NONE) return false; Out = (EGolaArmaTipo)v; return true; };
	TMap<FString, FString> IdNome;   // per tradurre i rami (che puntano agli id) nei nomi usati dal gioco
	TArray<TPair<int32, TArray<TSharedPtr<FJsonValue>>>> RamiDaFare;
	int32 Aggiunte = 0;
	const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
	if (Root->TryGetArrayField(TEXT("armi"), Arr)) for (const TSharedPtr<FJsonValue>& Jv : *Arr) {
		const TSharedPtr<FJsonObject> F = Jv->AsObject(); if (!F.IsValid()) continue; EGolaArmaTipo Tp; if (!Tipo(F->GetStringField(TEXT("tipo")), Tp)) continue;
		const FGolaArmaValori Vb = Valori(F->GetObjectField(TEXT("v"))); const float Natv = (float)F->GetNumberField(TEXT("natv"));
		for (const TCHAR* Ver : { TEXT("B"), TEXT("M") }) { const TSharedPtr<FJsonObject>* Vo = nullptr; if (!F->TryGetObjectField(Ver, Vo)) continue;
			FGolaArmaDef X; X.Nome = (*Vo)->GetStringField(TEXT("nome")); X.Id = (*Vo)->GetStringField(TEXT("id")); X.Etichetta = (*Vo)->GetStringField(TEXT("etichetta")); X.Desc = (*Vo)->GetStringField(TEXT("desc"));
			X.Tipo = Tp; X.Base = Vb; X.Natura = Ver[0] == TEXT('B') ? 1 : -1; X.Base.Elem[X.Natura > 0 ? 4 : 5] += Natv;
			X.WHPMax = (float)F->GetNumberField(TEXT("whp")); X.Slot = F->GetIntegerField(TEXT("slot")); X.Prezzo = F->GetIntegerField(TEXT("prezzo")); X.Livello = F->GetIntegerField(TEXT("liv")); X.Linea = F->GetIntegerField(TEXT("linea"));
			X.PianoMin = F->GetIntegerField(TEXT("piano")); X.Dove = F->GetStringField(TEXT("dove")); X.ElemDom = F->GetStringField(TEXT("dom")); bool bV = true; F->TryGetBoolField(TEXT("vendibile"), bV); X.bVendibile = bV; X.bCatalogo = true;
			IdNome.Add(X.Id, X.Nome); const TArray<TSharedPtr<FJsonValue>>* Ra = nullptr; const int32 Ix = A.Add(X); Aggiunte++;
			if ((*Vo)->TryGetArrayField(TEXT("rami"), Ra)) RamiDaFare.Add({ Ix, *Ra }); } }
	// le armi base: stessi nomi delle iniziali di oggi -> ricevono i rami del catalogo (uno per elemento, benedetto e maledetto)
	if (Root->TryGetArrayField(TEXT("armi_base"), Arr)) for (const TSharedPtr<FJsonValue>& Jv : *Arr) {
		const TSharedPtr<FJsonObject> F = Jv->AsObject(); if (!F.IsValid()) continue; const FString Nm = F->GetStringField(TEXT("nome")); int32 Ix = INDEX_NONE;
		for (int32 i = 0; i < A.Num(); i++) if (A[i].Nome == Nm && !A[i].bCatalogo) { Ix = i; break; }
		if (Ix == INDEX_NONE) { EGolaArmaTipo Tp; if (!Tipo(F->GetStringField(TEXT("tipo")), Tp)) continue; FGolaArmaDef X; X.Nome = Nm; X.Tipo = Tp; X.Base = Valori(F->GetObjectField(TEXT("v"))); X.WHPMax = (float)F->GetNumberField(TEXT("whp")); X.Slot = F->GetIntegerField(TEXT("slot")); X.Prezzo = 0; X.Desc = F->GetStringField(TEXT("desc")); Ix = A.Add(X); }
		A[Ix].Etichetta = TEXT("arma base"); A[Ix].bVendibile = false;
		const TArray<TSharedPtr<FJsonValue>>* Ra = nullptr; if (F->TryGetArrayField(TEXT("rami"), Ra)) RamiDaFare.Add({ Ix, *Ra }); }
	for (const TPair<int32, TArray<TSharedPtr<FJsonValue>>>& Rp : RamiDaFare) for (const TSharedPtr<FJsonValue>& Rv : Rp.Value) {
		const TSharedPtr<FJsonObject> R = Rv->AsObject(); if (!R.IsValid()) continue; const FString* Nm = IdNome.Find(R->GetStringField(TEXT("verso"))); if (!Nm) continue;
		FGolaRamo Rr; Rr.Verso = *Nm; Rr.Soglie = Valori(R->GetObjectField(TEXT("soglie"))); A[Rp.Key].Rami.Add(Rr); }
	UE_LOG(LogTemp, Warning, TEXT("[ARMI] catalogo: %d armi aggiunte (in tutto %d)"), Aggiunte, A.Num());
}
bool FGolaGear::DueMani(EGolaArmaTipo T) { using X = EGolaArmaTipo; return T == X::Spadone || T == X::Ascia || T == X::Lancia || T == X::Arco || T == X::Balestra || T == X::Bastone || T == X::PistolaPesante || T == X::DoppiePistole || T == X::DoppieLame; }
bool FGolaGear::DaFuoco(EGolaArmaTipo T) { using X = EGolaArmaTipo; return T == X::Pistola || T == X::PistolaPesante || T == X::DoppiePistole; }
bool FGolaGear::ConScudo(EGolaArmaTipo T) { using X = EGolaArmaTipo; return T == X::Spada || T == X::SpadaCorta || T == X::Mazza || T == X::LamaLunga; }
const TCHAR* FGolaGear::NomeTipo(EGolaArmaTipo T) { static const TCHAR* N[] = { TEXT("spada"), TEXT("spadone"), TEXT("ascia"), TEXT("mazza"), TEXT("lancia"), TEXT("pugnali"), TEXT("arco"), TEXT("balestra"), TEXT("bastone"), TEXT("pistola"), TEXT("pistola pesante"), TEXT("doppie pistole"), TEXT("lama lunga"), TEXT("spada corta"), TEXT("doppie lame") }; const int32 i = (int32)T; return i >= 0 && i < UE_ARRAY_COUNT(N) ? N[i] : TEXT("arma"); }
const FGolaArmaDef* FGolaGear::Arma(const FString& N) {   // con 23.000 armi serve un indice: nome (o id) -> posizione
	static TMap<FString, int32> Ix; const TArray<FGolaArmaDef>& A = Armi();
	if (Ix.Num() == 0) for (int32 i = 0; i < A.Num(); i++) { if (!Ix.Contains(A[i].Nome)) Ix.Add(A[i].Nome, i); if (!A[i].Id.IsEmpty()) Ix.Add(A[i].Id, i); }
	const int32* P = Ix.Find(N); return P && A.IsValidIndex(*P) ? &A[*P] : nullptr; }

const TArray<FGolaAccessorio>& FGolaGear::Accessori() {
	static TArray<FGolaAccessorio> X;
	if (X.Num()) return X;
	auto Add = [&](const TCHAR* N, FGolaArmaValori V, int32 Pr) { FGolaAccessorio A; A.Nome = N; A.V = V; A.Prezzo = Pr; X.Add(A); };
	static const TCHAR* EN[] = { TEXT("Pietra di Fuoco"), TEXT("Pietra di Gelo"), TEXT("Pietra di Tuono"), TEXT("Pietra di Vento"), TEXT("Pietra Sacra"), TEXT("Pietra del Vuoto"), TEXT("Pietra d'Acqua"), TEXT("Pietra d'Erba") };
	for (int32 i = 0; i < GOLA_NELEM; i++) Add(EN[i], Val(0, 0, 0, 0, { { i, 3 } }), 300);
	static const TCHAR* AN[] = { TEXT("Sigillo Ammazzabestie"), TEXT("Sigillo Spezzaossa"), TEXT("Sigillo Scacciaspiriti"), TEXT("Sigillo Bandiscidemoni"), TEXT("Sigillo Ammazzadraghi"), TEXT("Sigillo dell'Errante") };
	for (int32 i = 0; i < 6; i++) Add(AN[i], Val(0, 0, 0, 0, {}, { { i, 3 } }), 300);
	for (int32 k = 1; k <= 3; k++) { Add(*FString::Printf(TEXT("Attacco +%d"), k), Val(k, 0, 0, 0), 150 * k); Add(*FString::Printf(TEXT("Resistenza +%d"), k), Val(0, k, 0, 0), 130 * k); Add(*FString::Printf(TEXT("Velocità +%d"), k), Val(0, 0, k, 0), 130 * k); Add(*FString::Printf(TEXT("Magia +%d"), k), Val(0, 0, 0, k), 130 * k); }
	// gemme: più valori in un solo slot
	Add(TEXT("Granato"), Val(5, 0, 0, 0, { { FU, 10 } }, { { BE, 10 } }), 2000);
	Add(TEXT("Perla"), Val(0, 10, 0, 0, { { TU, 10 } }, { { NM, 10 } }), 2000);
	Add(TEXT("Rubino"), Val(0, 0, 10, 0, { { FU, 10 } }, { { DE, 10 } }), 2000);
	Add(TEXT("Zaffiro"), Val(0, 0, 0, 10, { { VE, 10 } }, { { DR, 10 } }), 2000);
	Add(TEXT("Ametista"), Val(0, 0, 0, 10, { { GE, 10 } }, { { SP, 10 } }), 2000);
	Add(TEXT("Opale"), Val(0, 10, 0, 0, { { SA, 10 } }, { { ER, 10 } }), 2000);
	Add(TEXT("Topazio"), Val(5, 0, 10, 0, { { TU, 10 } }), 2000);
	Add(TEXT("Ossidiana"), Val(5, 0, 0, 0, { { VU, 10 } }, { { SP, 10 } }), 2000);
	Add(TEXT("Peridoto"), Val(5, 0, 0, 0, { { SA, 10 } }, { { BE, 10 } }), 2000);
	Add(TEXT("Smeraldo"), Val(0, 0, 0, 10, { { 7, 10 } }, { { DR, 10 }, { ER, 10 } }), 2000);   // lo smeraldo porta l'Erba
	Add(TEXT("Acquamarina"), Val(0, 0, 0, 0, { { 6, 10 } }, { { ER, 10 }, { SP, 10 } }), 2000);   // l'acquamarina ora è d'Acqua
	Add(TEXT("Turchese"), Val(0, 0, 0, 0, { { VE, 10 } }, { { DE, 10 }, { BE, 10 } }), 2000);
	Add(TEXT("Pietra del Sole"), Val(10, 10, 10, 10, { { FU, 10 }, { SA, 10 } }), 8000);
	Add(TEXT("Pietra della Luna"), Val(0, 10, 10, 10, { { GE, 10 }, { VU, 10 } }), 8000);
	Add(TEXT("Diamante"), Val(0, 0, 0, 0, {}, { { BE, 5 }, { NM, 5 }, { SP, 5 }, { DE, 10 }, { DR, 5 }, { ER, 5 } }), 4000);
	// gemme da armatura
	auto AddA = [&](const TCHAR* N, int32 E, float R, float D) { FGolaAccessorio A; A.Nome = N; A.bDaArmatura = true; if (E >= 0) A.Res[E] = R; A.Difesa = D; A.Prezzo = 600; X.Add(A); };
	AddA(TEXT("Scaglia di Salamandra"), FU, 0.15f, 0); AddA(TEXT("Brina Cristallizzata"), GE, 0.15f, 0); AddA(TEXT("Ambra del Temporale"), TU, 0.15f, 0);
	AddA(TEXT("Piuma di Tempesta"), VE, 0.15f, 0); AddA(TEXT("Cera Benedetta"), SA, 0.15f, 0); AddA(TEXT("Lacrima Nera"), VU, 0.15f, 0); AddA(TEXT("Perla di Fonte"), 6, 0.15f, 0); AddA(TEXT("Linfa di Quercia"), 7, 0.15f, 0); AddA(TEXT("Piastra di Ferro"), -1, 0.f, 4);
	return X;
}
const FGolaAccessorio* FGolaGear::Accessorio(const FString& N) { for (const FGolaAccessorio& A : Accessori()) if (A.Nome == N) return &A; return nullptr; }

const TArray<FGolaArmatura>& FGolaGear::Armature() {
	static TArray<FGolaArmatura> X;
	if (X.Num()) return X;
	auto Add = [&](const TCHAR* N, EGolaPosto P, bool bPes, float D, int32 Sl, uint32 Ab, int32 Pr, std::initializer_list<KV> R = {}) {
		FGolaArmatura A; A.Nome = N; A.Posto = P; A.bPesante = bPes; A.Difesa = D; A.SlotN = Sl; A.Abil = Ab; A.Prezzo = Pr; for (const KV& Q : R) A.Res[Q.K] = Q.V; X.Add(A); };
	using P = EGolaPosto;
	// ogni armatura ha il suo profilo elementale secondo il materiale: positivo = resiste, negativo = debolezza (il metallo chiama il fulmine, il cuoio brucia...)
	// Il protagonista non ha resistenze sue: lo proteggono solo armature e gemme. Indici: 0 Fuoco, 1 Gelo, 2 Tuono, 3 Vento, 4 Sacro, 5 Vuoto, 6 Acqua, 7 Erba
	Add(TEXT("Cappuccio di cuoio"), P::Elmo, false, 3, 1, 0, 120, { { FU, -0.1f }, { VE, 0.1f } });
	Add(TEXT("Elmo di ferro"), P::Elmo, true, 6, 1, 0, 300, { { FU, 0.1f }, { TU, -0.15f } });
	Add(TEXT("Giubba imbottita"), P::Corpo, false, 6, 1, 0, 200, { { GE, 0.15f }, { FU, -0.1f }, { 6, -0.05f } });
	Add(TEXT("Cotta di maglia"), P::Corpo, true, 12, 2, 0, 600, { { VE, 0.1f }, { 7, 0.1f }, { TU, -0.2f } });
	Add(TEXT("Mantello del Discensore"), P::Corpo, false, 8, 2, GolaAbil::PassoSilenzioso, 800, { { GE, 0.15f }, { VU, 0.1f } });
	Add(TEXT("Guanti da lavoro"), P::Guanti, false, 2, 1, 0, 90, { { 7, 0.1f }, { FU, 0.05f } });
	Add(TEXT("Manopole d'acciaio"), P::Guanti, true, 5, 1, GolaAbil::Spine, 450, { { FU, 0.1f }, { TU, -0.15f } });
	Add(TEXT("Stivali da guado"), P::Stivali, false, 2, 1, 0, 100, { { TU, 0.1f }, { 6, 0.15f } });
	Add(TEXT("Schinieri"), P::Stivali, true, 5, 1, 0, 350, { { 7, 0.1f }, { TU, -0.1f } });
	// armature elementali: forti nel loro elemento, deboli a quelli che lo battono (vedi DeboleA)
	Add(TEXT("Corazza di Brace"), P::Corpo, true, 14, 2, 0, 1400, { { FU, 0.4f }, { GE, 0.1f }, { 6, -0.25f }, { VE, -0.15f } });
	Add(TEXT("Pelliccia del Ghiacciaio"), P::Corpo, false, 9, 2, 0, 1100, { { GE, 0.4f }, { VE, 0.1f }, { FU, -0.25f }, { TU, -0.15f } });
	Add(TEXT("Usbergo d'Ambra"), P::Corpo, true, 13, 2, 0, 1500, { { TU, 0.4f }, { 6, 0.1f }, { 7, -0.25f }, { VE, -0.15f } });
	Add(TEXT("Veste delle Correnti"), P::Corpo, false, 7, 2, GolaAbil::PassoSilenzioso, 1000, { { VE, 0.4f }, { TU, 0.1f }, { GE, -0.25f }, { 6, -0.15f } });
	Add(TEXT("Scaglie dell'Annegato"), P::Corpo, false, 10, 2, 0, 1300, { { 6, 0.4f }, { FU, 0.15f }, { 7, -0.25f }, { TU, -0.2f } });
	Add(TEXT("Corteccia Viva"), P::Corpo, true, 13, 2, GolaAbil::Rigenerazione, 1800, { { 7, 0.4f }, { 6, 0.15f }, { FU, -0.3f }, { GE, -0.15f } });
	Add(TEXT("Armatura del Giuramento"), P::Corpo, true, 16, 3, 0, 2600, { { SA, 0.45f }, { VU, -0.3f } });
	Add(TEXT("Manto della Lacrima Nera"), P::Corpo, false, 10, 3, 0, 2400, { { VU, 0.45f }, { SA, -0.3f } });
	Add(TEXT("Anello di brace"), P::Anello1, false, 0, 1, 0, 700, { { FU, 0.25f } }); Add(TEXT("Anello della sanguisuga"), P::Anello1, false, 0, 0, GolaAbil::AssorbiVita, 1500);
	Add(TEXT("Amuleto dell'ultimo respiro"), P::Amuleto, false, 0, 0, GolaAbil::UltimoRespiro, 2500); Add(TEXT("Amuleto del pellegrino"), P::Amuleto, false, 1, 1, GolaAbil::Rigenerazione, 1200, { { SA, 0.2f } });
	return X;
}

// ---------------------------------------------------------------- REGOLE
FGolaArma FGolaGear::Nuova(const FString& Def, bool bIniziale) {
	FGolaArma A; A.Def = Def; A.bIniziale = bIniziale;
	if (const FGolaArmaDef* D = Arma(Def)) { A.V = D->Base; A.WHP = A.WHPMax = D->WHPMax; A.SlotN = FMath::Clamp(D->Slot, 1, FGolaArma::MaxSlotNormali); A.Slot.SetNum(A.SlotN); }
	return A;
}
bool FGolaGear::Incastona(FGolaArma& A, const FGolaAccessorio& X, int32 Pos) {
	if (X.bDaArmatura || X.Nome.IsEmpty()) return false;
	if (A.Slot.Num() != A.SlotN) A.Slot.SetNum(A.SlotN);
	if (X.bSfera) { if (!A.Sfera.Nome.IsEmpty()) return false; A.Sfera = X; return true; }   // una sola sfera, solo nello slot blu
	if (Pos < 0) {   // primo libero, ma se c'è un x2 libero ci va lì
		for (int32 i = 0; i < A.SlotN; i++) if (A.SlotLibero(i) && A.SlotX2(i)) { Pos = i; break; }
		if (Pos < 0) for (int32 i = 0; i < A.SlotN; i++) if (A.SlotLibero(i)) { Pos = i; break; }
	}
	if (Pos < 0 || Pos >= A.SlotN || !A.SlotLibero(Pos)) return false;
	A.Slot[Pos] = X; return true;
}
void FGolaGear::TiraX2(FGolaArma& A, FRandomStream* R) {
	const float Roll = R ? R->FRand() : FMath::FRand(); if (Roll >= ProbX2 || A.SlotN <= 0) return;
	const int32 i = R ? R->RandRange(0, A.SlotN - 1) : FMath::RandRange(0, A.SlotN - 1);
	A.X2Mask |= (1 << i);
}

int32 FGolaGear::DaiABS(FGolaArma& A, float Punti) {
	if (A.V.Abil & GolaAbil::AbsSu) Punti *= 1.5f;
	A.ABS += Punti; int32 Su = 0;
	if (A.ABS >= A.AbsPerLivello()) {   // un livello per volta: l'eccesso si perde (come Dark Cloud)
		A.ABS = 0.f; A.Livello++; Su = 1;
		A.V.Attacco += 1.f; A.V.Resistenza += 1.f; A.V.Velocita += 0.5f; A.V.Magia += 0.5f;
		A.V = A.Totale();                                     // assorbe accessori (x2 compresi) e sfera: i bonus diventano permanenti
		A.Slot.Empty(); A.Slot.SetNum(A.SlotN); A.Sfera = FGolaAccessorio(); A.X2Mask = 0; A.V.Limita();
		TiraX2(A);
		A.WHPMax += 2.f; A.WHP = A.WHPMax;
	}
	return Su;
}
bool FGolaGear::Usura(FGolaArma& A, float Quanto) {
	if (A.V.Abil & GolaAbil::NonSiSpezza) return false;
	const float Wear = Quanto * 100.f / (100.f + A.Totale().Resistenza * 2.f);   // più Resistenza = si consuma più piano
	const bool bEra = A.WHP > 0.f; A.WHP = FMath::Max(0.f, A.WHP - Wear);
	if (bEra && A.WHP <= 0.f) { A.ABS *= 0.5f; return true; }   // a 0 perde metà ABS; chi chiama la toglie dall'inventario se non è l'iniziale
	return false;
}
void FGolaGear::Ripara(FGolaArma& A, float Frazione) { A.WHP = FMath::Min(A.WHPMax, A.WHP + A.WHPMax * Frazione); }

float FGolaGear::ProgressoRamo(const FGolaArma& A, const FGolaRamo& R) {
	const FGolaArmaValori T = A.Totale(); float Sum = 0.f; int32 N = 0;
	auto One = [&](float Have, float Need) { if (Need <= 0.f) return; Sum += FMath::Clamp(Have / Need, 0.f, 1.f); N++; };
	One(T.Attacco, R.Soglie.Attacco); One(T.Resistenza, R.Soglie.Resistenza); One(T.Velocita, R.Soglie.Velocita); One(T.Magia, R.Soglie.Magia);
	for (int32 i = 0; i < GOLA_NELEM; i++) One(T.Elem[i], R.Soglie.Elem[i]); for (int32 i = 0; i < 6; i++) One(T.Anti[i], R.Soglie.Anti[i]);
	return N ? Sum / N : 1.f;
}
TArray<FString> FGolaGear::EvoluzioniPronte(const FGolaArma& A) {
	TArray<FString> Out; if (const FGolaArmaDef* D = Arma(A.Def)) for (const FGolaRamo& R : D->Rami) if (ProgressoRamo(A, R) >= 0.999f) Out.Add(R.Verso);
	return Out;
}
bool FGolaGear::Evolvi(FGolaArma& A, const FString& Verso) {
	if (!EvoluzioniPronte(A).Contains(Verso)) return false; const FGolaArmaDef* N = Arma(Verso); if (!N) return false;
	const FGolaArmaValori Old = A.Totale();
	FGolaArma B = Nuova(Verso, A.bIniziale);
	FGolaArmaValori Keep = Old.Scala(0.5f); Keep.Abil = 0;            // l'arma nuova ricorda metà di quello che eri riuscito a darle
	B.V.Attacco = FMath::Max(B.V.Attacco, Keep.Attacco); B.V.Resistenza = FMath::Max(B.V.Resistenza, Keep.Resistenza); B.V.Velocita = FMath::Max(B.V.Velocita, Keep.Velocita); B.V.Magia = FMath::Max(B.V.Magia, Keep.Magia);
	for (int32 i = 0; i < GOLA_NELEM; i++) B.V.Elem[i] = FMath::Max(B.V.Elem[i], Keep.Elem[i]); for (int32 i = 0; i < 6; i++) B.V.Anti[i] = FMath::Max(B.V.Anti[i], Keep.Anti[i]);
	B.V.Abil |= Old.Abil; B.V.Limita(); A = B; TiraX2(A); return true;
}
bool FGolaGear::Sciogli(const FGolaArma& A, FGolaAccessorio& Out) {
	if (A.Livello < 5 || A.bIniziale) return false;
	Out = FGolaAccessorio(); Out.Nome = FString::Printf(TEXT("Sfera di %s"), *A.Def); Out.bSfera = true; Out.V = A.Totale().Scala(0.6f); Out.Prezzo = 0; return true;
}

FGolaColpo FGolaGear::Danno(const FGolaArmaValori& V, float MulFisico, float MulElem, float CritBonus, float CritMul, float AssorbiFraz, const FGolaBersaglio& B, FRandomStream* R) {
	FGolaColpo C;
	const float Fis = V.Attacco * MulFisico;
	float El = 0.f, Best = 0.f;
	for (int32 i = 0; i < GOLA_NELEM; i++) { if (V.Elem[i] <= 0.f) continue; const float Mv = B.Debol[i] > 0.05f ? 2.f : B.Debol[i] < -0.05f ? 0.25f : 1.f; const float E = V.Elem[i] * Mv * MulElem;   /* attacco + attributo: x2 se vulnerabile, x0.25 se resistente, x1 se neutro (attacco 10 e Fuoco +4: 18 / 14 / 11) */ El += E; if (E > Best) { Best = E; C.ElemPrincipale = i; } }
	const float Anti = 1.f + V.Anti[(int32)B.Fam] / 100.f;
	C.Fisico = Fis * Anti * 100.f / (100.f + B.Difesa);
	C.Elementale = El * Anti * 100.f / (100.f + B.DifesaMagica);
	const float Chance = 0.05f + V.Velocita / 1000.f + CritBonus + ((V.Abil & GolaAbil::Critico) ? 0.10f : 0.f);
	const float Roll = R ? R->FRand() : FMath::FRand();
	C.bCritico = Roll < Chance;
	C.Totale = (C.Fisico + C.Elementale) * (C.bCritico ? FMath::Max(1.f, CritMul) : 1.f);
	const float Abs = AssorbiFraz + ((V.Abil & GolaAbil::AssorbiVita) ? 0.05f : 0.f);
	C.Cura = C.Totale * Abs;
	C.Barcollamento = C.Totale * 0.1f + (V.Elem[2] > 0.f ? V.Elem[2] * 0.2f : 0.f);   // il Tuono stordisce
	return C;
}
FGolaBersaglio FGolaGear::BersaglioFamiglia(EGolaFam F, float Difesa) {
	FGolaBersaglio B; B.Fam = F; B.Difesa = Difesa; B.DifesaMagica = Difesa * 0.5f;
	//                         Fuoco  Gelo  Tuono  Vento  Sacro  Vuoto  Acqua  Erba
	static const float D[6][8] = { {  0.5f, 0.f,  0.f,   0.f,   0.f,   0.f,   0.f,  -0.3f },   // Bestia: teme il fuoco, l'erba è casa sua
	                              {  0.3f, -0.5f, 0.f,  0.f,   1.0f,  -0.8f,  0.f,   0.3f },   // Non morto: sacro doppio, il gelo non lo sente, il Vuoto lo nutre, l'erba lo sgretola
	                              {  0.f,  0.f,  0.3f,  0.5f,  0.5f,  -0.5f,  0.f,   0.f },    // Spirito: vento e sacro
	                              { -0.5f, 0.5f, 0.f,   0.f,   0.8f,  -0.3f,  0.5f,  0.f },    // Demone: resiste al fuoco, teme gelo, acqua e sacro
	                              { -0.3f, 0.8f, 0.3f,  0.f,   0.f,   0.f,  -0.3f,  0.f },    // Drago: il gelo lo spezza
	                              {  0.f,  0.f,  0.f,   0.f,   0.5f,  0.8f,   0.f,   0.f } };  // Errante: il Vuoto lo riporta giù
	const int32 Fi = FMath::Clamp((int32)F, 0, 5); for (int32 e = 0; e < GOLA_NELEM; e++) B.Debol[e] = D[Fi][e];
	return B;
}
const TCHAR* FGolaGear::ElemNome(int32 E) { static const TCHAR* N[] = { TEXT("Fuoco"), TEXT("Gelo"), TEXT("Tuono"), TEXT("Vento"), TEXT("Sacro"), TEXT("Vuoto"), TEXT("Acqua"), TEXT("Erba") }; return E >= 0 && E < GOLA_NELEM ? N[E] : TEXT(""); }
// LA TABELLA DELLE DEBOLEZZE (decisa da Claude, a sentimento): ogni elemento ne batte due ed è battuto da due; Sacro e Vuoto si battono a vicenda.
//   Fuoco batte Erba e Gelo · Erba batte Acqua e Tuono · Acqua batte Fuoco e Vento · Gelo batte Vento ed Erba · Tuono batte Gelo e Acqua · Vento batte Tuono e Fuoco
uint32 FGolaGear::DeboleA(int32 E) { enum { FU = 1, GE = 2, TU = 4, VE = 8, SA = 16, VU = 32, AC = 64, ER = 128 };
	static const uint32 D[8] = { AC | VE,   // Fuoco: l'acqua lo spegne, il vento lo soffoca
	                             FU | TU,   // Gelo: il fuoco lo scioglie, il fulmine lo spacca
	                             ER | VE,   // Tuono: le radici scaricano il fulmine, il vento disperde le nubi
	                             GE | AC,   // Vento: il gelo lo ferma, la pioggia lo abbatte
	                             VU,        // Sacro: ciò che è vuoto non è sacro
	                             SA,        // Vuoto: la luce riempie il vuoto
	                             ER | TU,   // Acqua: l'erba la beve, il fulmine la attraversa
	                             FU | GE }; // Erba: il fuoco la brucia, il gelo la secca
	return E >= 0 && E < 8 ? D[E] : 0u; }
FLinearColor FGolaGear::ElemColore(int32 E) {
	static const FLinearColor C[] = { FLinearColor(1.f, 0.35f, 0.08f), FLinearColor(0.7f, 0.92f, 1.f), FLinearColor(1.f, 0.92f, 0.25f), FLinearColor(0.8f, 0.85f, 0.9f), FLinearColor(1.f, 0.95f, 0.75f), FLinearColor(0.6f, 0.25f, 0.85f), FLinearColor(0.15f, 0.45f, 1.f), FLinearColor(0.35f, 0.85f, 0.25f) };
	return E >= 0 && E < GOLA_NELEM ? C[E] : FLinearColor::White;
}
