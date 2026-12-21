// (22 nov) LE STRADE DI SOGLIA COME NASTRI CONTINUI. Prima erano lastre da 10 m appoggiate al terreno: sul suolo a imbuto o bucavano il pendio
// (triangoli chiari) o, inclinate una per una, non combaciavano (selciato a pezzi, da PS2). Ora ogni strada è una striscia di triangoli che segue
// il terreno vertice per vertice (ogni 1,5 m, bordo sinistro e destro alle loro quote), con il selciato fotografico; si interrompe dove c'è una casa,
// lo stagno o la Gola. Le strade: 4 bracci di spirale (dall'orlo ai campi), 4 vicoli a spirale tra un braccio e l'altro, la Via dell'Orlo e il
// Cerchio dei mercati, e i vicoli ad anello tra le file di case (fango nei bassifondi, selciato più su). gola.StradeNastro 0 = vecchie lastre.
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "HAL/IConsoleManager.h"

UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);   // GolaCittaMateriali.cpp
float GolaTerrenoAltezza(float X, float Y);   // GolaTerreno.cpp
FLinearColor GolaSuoloCenerePesi(float X, float Y);
bool GolaCasaLibera(const FVector& P, float Yaw, float Larg, float Prof, float Margine);   // GolaCasaProc.cpp
bool GolaStagnoDentro(float X, float Y, float Margine);   // GolaStagno.cpp

bool GolaStradeNastro() { static IConsoleVariable* GsnCv = IConsoleManager::Get().RegisterConsoleVariable(TEXT("gola.StradeNastro"), 1, TEXT("Strade di Soglia come nastri continui sul terreno (1) o vecchie lastre (0)"), ECVF_Default); return GsnCv && GsnCv->GetInt() != 0; }

namespace {
const FVector2D GsnC(0.f, 10500.f); const float GsnRG = 6000.f, GsnRMura = 19500.f, GsnTw = 55.f;
struct FGsnSez {
	TArray<FVector> V; TArray<int32> T; TArray<FVector> N; TArray<FVector2D> UV; TArray<FLinearColor> C; TArray<FProcMeshTangent> Tg;
	bool bCenere = false;
	bool bFango = false;
};
FVector GsnNormale(float X, float Y) { const float E = 60.f; return FVector(-(GolaTerrenoAltezza(X + E, Y) - GolaTerrenoAltezza(X - E, Y)), -(GolaTerrenoAltezza(X, Y + E) - GolaTerrenoAltezza(X, Y - E)), 2.f * E).GetSafeNormal(); }

// Gli anelli ripetono il primo campione in fondo al nastro.
constexpr bool GsnCentroContinuo(const int32* Righe, int32 Np, bool bChiusa, int32 I)
{
	if (Np < 2 || I < 0 || I > Np || (!bChiusa && (I == 0 || I >= Np - 1))) return false;
	return Righe[I] >= 0 && Righe[I == 0 ? Np - 1 : I - 1] >= 0 && Righe[I == Np ? 1 : I + 1] >= 0;
}
#if DO_CHECK
constexpr int32 GsnAperta[] = { 0, 4, 8 };
constexpr int32 GsnAnello[] = { 0, 4, 8, 12, 16, 20, 24 };
constexpr int32 GsnCase[] = { 0, 4, -1, 8, 12, -1, 16 };
static_assert(!GsnCentroContinuo(GsnAperta, 3, false, 0) && GsnCentroContinuo(GsnAperta, 3, false, 1)
	&& !GsnCentroContinuo(GsnAperta, 3, false, 2));
static_assert(GsnCentroContinuo(GsnAnello, 6, true, 0) && GsnCentroContinuo(GsnAnello, 6, true, 6));
static_assert(!GsnCentroContinuo(GsnCase, 6, true, 0) && !GsnCentroContinuo(GsnCase, 6, true, 6)
	&& !GsnCentroContinuo(GsnCase, 6, true, 1) && !GsnCentroContinuo(GsnCase, 6, true, 3));
#endif
// una strada lungo una linea: Punti in pianta, larghezza; si spezza nei tratti non validi
void GsnNastro(FGsnSez& S, const TArray<FVector2D>& Punti, float Larg, bool bChiusa)
{
	const int32 Np = Punti.Num(); if (Np < 2) return;
	int32 Prec = -1; float Dist = 0.f;
	TArray<int32> MzRighe;
	if (S.bCenere) MzRighe.Init(INDEX_NONE, Np + (bChiusa ? 1 : 0));
	for (int32 i = 0; i < Np + (bChiusa ? 1 : 0); i++) {
		const FVector2D P = Punti[i % Np];
		const FVector2D Pa = Punti[bChiusa ? (i - 1 + Np) % Np : FMath::Max(i - 1, 0)], Pb = Punti[bChiusa ? (i + 1) % Np : FMath::Min(i + 1, Np - 1)];
		const FVector2D Tn = (Pb - Pa).GetSafeNormal(); const FVector2D Lt(-Tn.Y, Tn.X);
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(Tn.Y, Tn.X));
		bool bOk = FVector2D::Distance(P, GsnC) > GsnRG + 120.f && !GolaStagnoDentro(P.X, P.Y, 250.f) && GolaCasaLibera(FVector(P.X, P.Y, 0.f), Yaw, 160.f, Larg, -40.f);
		if (!bOk) { Prec = -1; continue; }
		if (i > 0) Dist += FVector2D::Distance(P, Punti[(i - 1 + Np) % Np]);
		const int32 Base = S.V.Num();
		if (S.bCenere) MzRighe[i] = Base;
		for (int32 s = 0; s < 4; s++) {   // 4 vertici di traverso: i due bordi un filo più bassi, così il nastro "affonda" nel prato invece di finire a gradino
			const float t = s / 3.f - 0.5f; const FVector2D Q = P + Lt * (t * Larg);
			const float Z = GolaTerrenoAltezza(Q.X, Q.Y) + ((s == 0 || s == 3) ? 1.f : 5.f);
			S.V.Add(FVector(Q.X, Q.Y, Z)); S.N.Add(GsnNormale(Q.X, Q.Y));
			if (S.bCenere)
			{
				// Proiezione comune, anche agli incroci e sulla chiusura degli anelli.
				S.UV.Add(Q / 400.f);
				S.C.Add(GolaSuoloCenerePesi(Q.X, Q.Y));
				S.Tg.Add(FProcMeshTangent(1.f, 0.f, 0.f));
			}
			else
			{
				S.UV.Add(FVector2D((t + 0.5f) * Larg / 220.f, Dist / 220.f));
				S.C.Add(FLinearColor::White);
				S.Tg.Add(FProcMeshTangent(Tn.X, Tn.Y, 0.f));
			}
		}
		if (Prec >= 0) for (int32 s = 0; s < 3; s++) { const int32 a = Prec + s, b = Prec + s + 1, c = Base + s, d = Base + s + 1; S.T.Append({ a, b, c, b, d, c });   /* stesso verso del terreno (GtGriglia): faccia verso l alto */ }
		Prec = Base;
	}
	// I due lati e i due capi di ciascun troncone tornano alla terra sottostante.
	// Un anello completo non ha capi. Se è interrotto da una casa, sfuma anche lì.
	for (int32 MzI = 0; MzI < MzRighe.Num(); ++MzI)
	{
		if (!GsnCentroContinuo(MzRighe.GetData(), Np, bChiusa, MzI)) continue;
		const int32 MzBase = MzRighe[MzI];
		for (int32 MzJ = 1; MzJ <= 2; ++MzJ)
		{
			FLinearColor& MzPeso = S.C[MzBase + MzJ];
			if (S.bFango) { MzPeso.G *= 0.20f; MzPeso.B *= 0.65f; }
			else MzPeso.R = 1.f;
		}
	}
}
void GsnSpirale(TArray<FVector2D>& Out, float A0, float R0, float R1) { const float Alfa = FMath::Atan(FMath::DegreesToRadians(GsnTw)); for (float R = R0; R < R1; R += 150.f * FMath::Cos(Alfa)) { const float A = FMath::DegreesToRadians(A0 + GsnTw * FMath::Loge(R / GsnRG)); Out.Add(GsnC + FVector2D(FMath::Cos(A), FMath::Sin(A)) * R); } }
void GsnCerchio(TArray<FVector2D>& Out, float R) { const int32 N = FMath::CeilToInt(2.f * PI * R / 150.f); for (int32 k = 0; k < N; k++) { const float A = 2.f * PI * k / N; Out.Add(GsnC + FVector2D(FMath::Cos(A), FMath::Sin(A)) * R); } }
}

void GolaStradeCostruisci(UWorld* W, TArray<AActor*>& FA, UMaterialInterface* VieCenere)
{
	if (!W || !GolaStradeNastro()) return;
	AActor* Host = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!Host) return;
	UProceduralMeshComponent* PM = NewObject<UProceduralMeshComponent>(Host, TEXT("Strade")); Host->SetRootComponent(PM);
	PM->SetCollisionEnabled(ECollisionEnabled::NoCollision); PM->SetCastShadow(false); PM->bUseAsyncCooking = true; Host->Tags.Add(TEXT("GolaNoTerreno")); FA.Add(Host);
	FGsnSez Sel, Fan;   // selciato, fango
	Sel.bCenere = Fan.bCenere = VieCenere != nullptr;
	Fan.bFango = true;
	for (float A : { 0.f, 90.f, 180.f, 270.f }) { TArray<FVector2D> P; GsnSpirale(P, A, GsnRG + 150.f, GsnRMura + 9000.f); GsnNastro(Sel, P, 420.f, false); }
	for (float A : { 45.f, 135.f, 225.f, 315.f }) { TArray<FVector2D> P; GsnSpirale(P, A, GsnRG + 150.f, GsnRMura - 600.f); GsnNastro(Sel, P, 290.f, false); }
	{ TArray<FVector2D> P; GsnCerchio(P, 9850.f); GsnNastro(Sel, P, 520.f, true); }    // la Via dell'Orlo
	{ TArray<FVector2D> P; GsnCerchio(P, 14350.f); GsnNastro(Sel, P, 520.f, true); }   // il Cerchio dei mercati
	for (float r = GsnRG + 1500.f; r < GsnRMura - 1100.f; r += 1450.f) { TArray<FVector2D> P; GsnCerchio(P, r - 725.f); GsnNastro(r < 9850.f ? Fan : Sel, P, r < 9850.f ? 380.f : 330.f, true); }   // i vicoli tra le file
	UMaterialInterface* MSel = VieCenere ? VieCenere : GcmPBR(Host, TEXT("cobblestone_floor_08"), 260.f, FLinearColor(0.78f, 0.74f, 0.68f));
	UMaterialInterface* MFan = VieCenere ? VieCenere : GcmPBR(Host, TEXT("muddy_tracks"), 300.f, FLinearColor(0.62f, 0.56f, 0.48f));
	// I pacchetti locali della Gola usano le UV del nastro quando il kit Poly Haven non è installato.
	auto MaterialeStrada = [Host](const TCHAR* Percorso, const FLinearColor& Colore) -> UMaterialInterface* {
		if (UMaterialInterface* Locale = LoadObject<UMaterialInterface>(nullptr, Percorso, nullptr, LOAD_NoWarn | LOAD_Quiet)) return Locale;
		UMaterialInterface* Fondo = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/M_Gola.M_Gola"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!Fondo) return nullptr;
		UMaterialInstanceDynamic* Tinta = UMaterialInstanceDynamic::Create(Fondo, Host);
		if (Tinta) Tinta->SetVectorParameterValue(TEXT("Color"), Colore);
		return Tinta;
	};
	if (!MSel) MSel = MaterialeStrada(TEXT("/Game/LaGola/Strade/M_Selciato.M_Selciato"), FLinearColor(0.27f, 0.235f, 0.19f));
	if (!MFan) MFan = MaterialeStrada(TEXT("/Game/LaGola/Strade/M_Terra.M_Terra"), FLinearColor(0.145f, 0.092f, 0.051f));
	UE_LOG(LogTemp, Display, TEXT("[STRADE] selciato=%s terra=%s"), *GetNameSafe(MSel), *GetNameSafe(MFan));
	PM->CreateMeshSection_LinearColor(0, Sel.V, Sel.T, Sel.N, Sel.UV, Sel.C, Sel.Tg, false); if (MSel) PM->SetMaterial(0, MSel);
	PM->CreateMeshSection_LinearColor(1, Fan.V, Fan.T, Fan.N, Fan.UV, Fan.C, Fan.Tg, false); if (MFan) PM->SetMaterial(1, MFan);
	PM->RegisterComponent();
	UE_LOG(LogTemp, Log, TEXT("[Gola] strade a nastro: %d triangoli di selciato, %d di fango"), Sel.T.Num() / 3, Fan.T.Num() / 3);
}
