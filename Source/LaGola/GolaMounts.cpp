#include "GolaMounts.h"

const TCHAR* GolaTratto::Nome(int32 B) { static const TCHAR* N[] = { TEXT("Zoccolo d'acciaio"), TEXT("Nuotatore"), TEXT("Notturno"), TEXT("Testardo"), TEXT("Fedele"), TEXT("Pauroso"), TEXT("Instancabile"), TEXT("Mordace") }; return B >= 0 && B < Count ? N[B] : TEXT(""); }
const TCHAR* GolaTratto::Desc(int32 B) { static const TCHAR* D[] = { TEXT("non si ferisce sulle rocce e sulla lava spenta"), TEXT("attraversa l'acqua profonda"), TEXT("più veloce di notte"), TEXT("a volte non parte al primo comando"),
	TEXT("arriva subito al fischio, anche lontano"), TEXT("scappa vicino ai mostri grossi"), TEXT("la resistenza cala la metà"), TEXT("morde i nemici vicini") }; return B >= 0 && B < Count ? D[B] : TEXT(""); }

float FGolaCavalcatura::VelocitaSella() const { return (0.75f + Velocita / 200.f) * (1.f + Ferri * 0.04f) * (Fame > 80.f ? 0.8f : 1.f) * (Salute < 30.f ? 0.7f : 1.f); }
int32 FGolaCavalcatura::BorseExtra() const { return (Bardatura >= 2 ? 4 : 0) + FMath::FloorToInt(Carico / 25.f); }

const TArray<FGolaRazza>& FGolaScuderia::Razze() {
	// Famiglia: 0 equini, 1 cervidi, 2 suini/orsi, 3 predatori, 4 rettili. Modello: 0 cavallo, 1 cervo, 2 cinghiale (finché non ci sono i modelli veri)
	static const TArray<FGolaRazza> R = {
		{ TEXT("Cavallo da tiro"), 0, 0, 40, 75, 55, 70, 120, TEXT("Lento e forte: porta tanto e non si stanca.") },
		{ TEXT("Destriero di Soglia"), 0, 0, 70, 55, 65, 45, 300, TEXT("Il cavallo delle guardie reali. Veloce, coraggioso.") },
		{ TEXT("Pony delle cave"), 0, 0, 45, 60, 40, 40, 60, TEXT("Piccolo, testardo, costa poco. Passa dove gli altri non passano.") },
		{ TEXT("Cervo bianco"), 1, 1, 80, 45, 35, 30, 380, TEXT("Il più veloce. Si spaventa facilmente.") },
		{ TEXT("Alce di brina"), 1, 1, 55, 70, 60, 55, 420, TEXT("Corna enormi, cammina nella neve come sull'erba.") },
		{ TEXT("Cinghiale da guerra"), 2, 2, 55, 65, 80, 45, 220, TEXT("Non scappa da niente. Carica i nemici.") },
		{ TEXT("Orso da soma"), 2, 2, 35, 80, 85, 90, 650, TEXT("Lentissimo, ma porta mezzo negozio e i mostri lo evitano.") },
		{ TEXT("Lupo grigio"), 3, 1, 75, 55, 70, 25, 520, TEXT("Mangia carne. Fedele fino alla morte, morde chi ti attacca.") },
		{ TEXT("Lucertolone delle caldere"), 4, 2, 60, 75, 75, 50, 900, TEXT("Non teme il fuoco, cammina sulla lava spenta. Mangia carne.") },
	};
	return R;
}

FGolaCavalcatura FGolaScuderia::Nasce(int32 Razza, FRandomStream& R) {
	FGolaCavalcatura C; const auto& Rz = Razze(); C.Razza = FMath::Clamp(Razza, 0, Rz.Num() - 1); const FGolaRazza& B = Rz[C.Razza];
	auto V = [&](float X) { return FMath::Clamp(X + R.FRandRange(-12.f, 12.f), 5.f, 100.f); };
	C.Velocita = V(B.V); C.Resistenza = V(B.R); C.Coraggio = V(B.C); C.Carico = V(B.K); C.Eta = R.RandRange(6, 40);
	const int32 NT = R.FRand() < 0.35f ? 2 : 1; for (int32 k = 0; k < NT; k++) C.Tratti |= 1u << R.RandRange(0, GolaTratto::Count - 1);
	if (B.Famiglia == 3) C.Tratti |= GolaTratto::Fedele | GolaTratto::Mordace;
	if (B.Famiglia == 4) C.Tratti |= GolaTratto::ZoccoloAcciaio;
	static const TCHAR* Nomi[] = { TEXT("Tizzone"), TEXT("Nebbia"), TEXT("Sale"), TEXT("Ruggine"), TEXT("Lampo"), TEXT("Brina"), TEXT("Cenere"), TEXT("Fango"), TEXT("Stella"), TEXT("Tuono"), TEXT("Ossa"), TEXT("Miele") };
	C.Nome = Nomi[R.RandRange(0, 11)]; return C;
}
int32 FGolaScuderia::PrezzoVendita(const FGolaCavalcatura& C) { const float Q = (C.Velocita + C.Resistenza + C.Coraggio + C.Carico) / 220.f; return FMath::RoundToInt(Razze()[C.Razza].Prezzo * 0.5f * Q * (1.f + C.Vittorie * 0.1f)); }
int32 FGolaScuderia::PrezzoCibo(int32 Cibo) { return Cibo == 0 ? 2 : Cibo == 1 ? 6 : Cibo == 2 ? 10 : 12; }
bool FGolaScuderia::Nutri(FGolaCavalcatura& C, int32 Cibo) {
	const int32 Fam = Razze()[C.Razza].Famiglia; const bool bCarn = Fam == 3 || Fam == 4;
	if (bCarn != (Cibo == 3)) return false;   // i carnivori vogliono carne, gli altri la rifiutano
	C.Fame = FMath::Max(0.f, C.Fame - (Cibo == 0 ? 25.f : 45.f)); C.Legame = FMath::Min(100.f, C.Legame + (Cibo == 2 ? 6.f : Cibo == 1 ? 3.f : Cibo == 3 ? 5.f : 1.f));
	if (Cibo == 1) C.Resistenza = FMath::Min(100.f, C.Resistenza + 0.3f); return true;
}
int32 FGolaScuderia::PrezzoAddestra(const FGolaCavalcatura& C, int32 S) { const float X = S == 0 ? C.Velocita : S == 1 ? C.Resistenza : S == 2 ? C.Coraggio : C.Carico; return 20 + FMath::RoundToInt(X * X / 40.f); }
bool FGolaScuderia::Addestra(FGolaCavalcatura& C, int32 S) { if (C.AddestraGiorni > 0 || S < 0 || S > 3) return false; C.AddestraStat = S; C.AddestraGiorni = 2; return true; }
void FGolaScuderia::Giorno(FGolaCavalcatura& C, bool bInScuderia) {
	C.Eta++; C.Fame = FMath::Min(100.f, C.Fame + (bInScuderia ? 10.f : 25.f));   // in scuderia lo stalliere gli dà il fieno
	if (C.Fame > 90.f) { C.Salute = FMath::Max(10.f, C.Salute - 10.f); C.Legame = FMath::Max(0.f, C.Legame - 5.f); } else if (bInScuderia) C.Salute = FMath::Min(100.f, C.Salute + 20.f);
	if (C.AddestraGiorni > 0 && --C.AddestraGiorni == 0) { float& X = C.AddestraStat == 0 ? C.Velocita : C.AddestraStat == 1 ? C.Resistenza : C.AddestraStat == 2 ? C.Coraggio : C.Carico; X = FMath::Min(100.f, X + 6.f); C.AddestraStat = -1; }
}
bool FGolaScuderia::PuoAllevare(const FGolaCavalcatura& A, const FGolaCavalcatura& B) { return &A != &B && Razze()[A.Razza].Famiglia == Razze()[B.Razza].Famiglia && A.Eta >= 5 && B.Eta >= 5; }
FGolaCavalcatura FGolaScuderia::Figlio(const FGolaCavalcatura& A, const FGolaCavalcatura& B, FRandomStream& R) {
	FGolaCavalcatura C; C.Razza = R.FRand() < 0.5f ? A.Razza : B.Razza; C.Eta = 0; C.Legame = 40.f;   // chi nasce in casa tua ti conosce già
	auto Mix = [&](float X, float Y) { return FMath::Clamp((X + Y) * 0.5f + R.FRandRange(-6.f, 9.f), 5.f, 100.f); };
	C.Velocita = Mix(A.Velocita, B.Velocita); C.Resistenza = Mix(A.Resistenza, B.Resistenza); C.Coraggio = Mix(A.Coraggio, B.Coraggio); C.Carico = Mix(A.Carico, B.Carico);
	for (int32 b = 0; b < GolaTratto::Count; b++) { const uint32 Bit = 1u << b; const int32 N = ((A.Tratti & Bit) ? 1 : 0) + ((B.Tratti & Bit) ? 1 : 0); if (R.FRand() < (N == 2 ? 0.85f : N == 1 ? 0.4f : 0.03f)) C.Tratti |= Bit; }
	C.Nome = FString::Printf(TEXT("Figlio di %s"), *A.Nome); return C;
}
int32 FGolaScuderia::Corsa(const FGolaCavalcatura& C, FRandomStream& R, FString& Log) {
	static const TCHAR* Riv[] = { TEXT("Fulmine del Barone"), TEXT("Zoppa"), TEXT("Gigante Rosso"), TEXT("Freccia di Calen"), TEXT("Vecchio Ossobuco"), TEXT("Brezza") };
	auto Run = [&](float V, float Re, float Co) { return V * 1.f + Re * 0.45f + Co * 0.2f + R.FRandRange(-18.f, 18.f); };
	float Me = Run(C.Velocita * (1.f + C.Ferri * 0.04f), C.Resistenza * ((C.Tratti & GolaTratto::Instancabile) ? 1.3f : 1.f), C.Coraggio);
	if ((C.Tratti & GolaTratto::Testardo) && R.FRand() < 0.2f) { Me -= 25.f; Log += FString::Printf(TEXT("%s non vuole partire! "), *C.Nome); }
	int32 Pos = 1; for (int32 i = 0; i < 5; i++) { const float O = Run(R.FRandRange(40.f, 85.f), R.FRandRange(40.f, 80.f), 50.f); if (O > Me) Pos++; }
	Log += Pos == 1 ? FString::Printf(TEXT("%s taglia il traguardo per primo davanti a %s!"), *C.Nome, Riv[R.RandRange(0, 5)]) : FString::Printf(TEXT("%s arriva %d°. Vince %s."), *C.Nome, Pos, Riv[R.RandRange(0, 5)]);
	return Pos;
}
FString FGolaScuderia::Scheda(const FGolaCavalcatura& C) {
	FString T; for (int32 b = 0; b < GolaTratto::Count; b++) if (C.Tratti & (1u << b)) { if (!T.IsEmpty()) T += TEXT(", "); T += GolaTratto::Nome(b); }
	return FString::Printf(TEXT("%s (%s, %d giorni) — Velocità %.0f · Resistenza %.0f · Coraggio %.0f · Carico %.0f · Legame %.0f · Fame %.0f · Salute %.0f%s%s"), *C.Nome, Razze()[C.Razza].Nome, C.Eta,
		C.Velocita, C.Resistenza, C.Coraggio, C.Carico, C.Legame, C.Fame, C.Salute, T.IsEmpty() ? TEXT("") : TEXT(" · Tratti: "), *T);
}
