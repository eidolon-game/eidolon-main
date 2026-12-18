// STANZE DEI PADRONI (28 nov) — Brendon: "le stanze del boss siano sempre uguali esteticamente".
// Ogni padrone combatte nella SUA stanza, costruita sempre con la stessa ricetta (nessun numero a caso: le variazioni vengono dal nome
// del padrone, quindi sono identiche ogni volta), in un posto fisso fuori dalla mappa generata del piano:
//   - pavimento tondo di 44 m con un anello interno (il "cerchio del duello") e una pedana al centro;
//   - parete ad anello di 36 blocchi alti 11-15 m, con un varco a sud da cui entri;
//   - 8 colonne a 15 m (due spezzate), un braciere/luce a ogni colonna del colore del bioma, una luce fioca dall'alto;
//   - colori e materiali dal bioma del piano (10 tavolozze).
// Ha un suo volume di navigazione (i mostri devono poterti inseguire). Usata dall'arena di prova (GolaArena.cpp).
// Quando arriveranno modelli veri (kit di stanza per bioma) si cambia solo questa ricetta: posizioni, misure e luci restano.
#include "CoreMinimal.h"
#include "GolaGameMode.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "Components/BrushComponent.h"
#include "PhysicsEngine/BodySetup.h"
#include "NavigationSystem.h"
#include "NavMesh/NavMeshBoundsVolume.h"
#include "Engine/StaticMeshActor.h"

namespace {
struct FGsbTavolozza { FLinearColor Pavimento, Parete, Colonna, Luce; };
const FGsbTavolozza GsbBiomi[10] = {
	{ FLinearColor(0.20f, 0.19f, 0.17f), FLinearColor(0.16f, 0.15f, 0.14f), FLinearColor(0.24f, 0.22f, 0.20f), FLinearColor(1.00f, 0.62f, 0.32f) },   // Cripte: pietra e torce
	{ FLinearColor(0.11f, 0.13f, 0.08f), FLinearColor(0.11f, 0.09f, 0.07f), FLinearColor(0.15f, 0.12f, 0.08f), FLinearColor(0.60f, 0.95f, 0.50f) },   // Bosco: muschio a terra, pareti di corteccia scura, luce verde
	{ FLinearColor(0.10f, 0.14f, 0.18f), FLinearColor(0.08f, 0.11f, 0.15f), FLinearColor(0.14f, 0.17f, 0.20f), FLinearColor(0.40f, 0.70f, 1.00f) },   // Lago: blu freddo
	{ FLinearColor(0.16f, 0.09f, 0.06f), FLinearColor(0.12f, 0.07f, 0.05f), FLinearColor(0.18f, 0.10f, 0.07f), FLinearColor(1.00f, 0.38f, 0.12f) },   // Caldera: basalto e lava
	{ FLinearColor(0.09f, 0.15f, 0.16f), FLinearColor(0.07f, 0.12f, 0.13f), FLinearColor(0.12f, 0.16f, 0.15f), FLinearColor(0.30f, 0.90f, 0.85f) },   // Mare: corallo scuro
	{ FLinearColor(0.21f, 0.20f, 0.18f), FLinearColor(0.18f, 0.17f, 0.16f), FLinearColor(0.26f, 0.25f, 0.23f), FLinearColor(0.95f, 0.90f, 0.80f) },   // Pietra: grigio, luce bianca
	{ FLinearColor(0.22f, 0.17f, 0.08f), FLinearColor(0.18f, 0.13f, 0.06f), FLinearColor(0.26f, 0.20f, 0.09f), FLinearColor(1.00f, 0.80f, 0.35f) },   // Sole: oro
	{ FLinearColor(0.15f, 0.12f, 0.18f), FLinearColor(0.12f, 0.10f, 0.15f), FLinearColor(0.18f, 0.15f, 0.21f), FLinearColor(0.75f, 0.55f, 1.00f) },   // Tempo: viola
	{ FLinearColor(0.20f, 0.08f, 0.08f), FLinearColor(0.16f, 0.06f, 0.06f), FLinearColor(0.22f, 0.10f, 0.09f), FLinearColor(1.00f, 0.30f, 0.30f) },   // Ventre: carne
	{ FLinearColor(0.07f, 0.06f, 0.07f), FLinearColor(0.05f, 0.05f, 0.06f), FLinearColor(0.09f, 0.08f, 0.09f), FLinearColor(0.80f, 0.20f, 0.30f) },   // Bocca: buio e rosso
};
float GsbVar(uint32 Seme, int32 i) { uint32 H = Seme ^ (uint32)(i * 2654435761u); H ^= H >> 13; H *= 0x5bd1e995; H ^= H >> 15; return (H & 0xFFFF) / 65535.f; }   // 0..1 sempre uguale
int32 GsbPianoFatto = -1; FVector GsbCentro = FVector::ZeroVector;
}

// Costruisce (una volta per piano) la stanza del padrone e restituisce il centro del pavimento. Il giocatore entra dal varco a sud.
FVector GolaStanzaBoss(AGolaGameMode* GM, const FString& NomePadrone, int32 PianoTana) {
	if (!GM) return FVector::ZeroVector;
	if (GsbPianoFatto == GM->CurrentFloor && !GsbCentro.IsZero()) return GsbCentro;
	const float Z0 = GM->TileToWorld(GM->StairsUp, 0.f).Z;
	const FVector C(0.f, -(GM->MapN * GM->Tile * 0.5f + 25000.f), Z0);   // fuori dalla mappa del piano, sempre nello stesso punto (29 nov: 250 m; a 90 m nella Caldera entrava la roccia del piano)
	const FGsbTavolozza& Tv = GsbBiomi[FMath::Clamp((PianoTana - 1) / 10, 0, 9)];
	const uint32 Seme = GetTypeHash(NomePadrone);
	const float R = 2200.f;
	// pavimento, anello del duello, pedana
	GM->Prop(GM->CylMesh, C + FVector(0, 0, -25.f), FVector(R * 2.f / 100.f, R * 2.f / 100.f, 0.5f), Tv.Pavimento, true, false, TEXT("StanzaBoss"));
	GM->Prop(GM->CylMesh, C + FVector(0, 0, 1.f), FVector(13.f, 13.f, 0.02f), Tv.Colonna * 0.8f, false, false, TEXT("StanzaBoss"));
	GM->Prop(GM->CylMesh, C + FVector(0, 0, 2.f), FVector(12.f, 12.f, 0.03f), Tv.Pavimento * 1.08f, false, false, TEXT("StanzaBoss"));
	for (int32 i = 0; i < 16; i++) { const float A = i * 22.5f; GM->Prop(GM->CubeMesh, C + FRotator(0, A, 0).Vector() * 640.f + FVector(0, 0, 10.f), FVector(0.9f, 0.5f, 0.2f), Tv.Colonna, false, false, TEXT("StanzaBoss")); }
	// parete ad anello con varco a sud (-Y)
	for (int32 i = 0; i < 36; i++) {
		const float A = i * 10.f; const FVector Dd = FRotator(0, A, 0).Vector();
		if (FVector::DotProduct(Dd, FVector(0, -1, 0)) > 0.985f) continue;   // varco d'ingresso
		const float H = 1100.f + 400.f * GsbVar(Seme, i), Sp = 300.f + 120.f * GsbVar(Seme, i + 100);
		if (AActor* W = GM->Prop(GM->CubeMesh, C + Dd * (R + Sp * 0.5f) + FVector(0, 0, H * 0.5f - 30.f), FVector(4.3f, Sp / 100.f, H / 100.f), Tv.Parete, true, false, TEXT("StanzaBoss"))) W->SetActorRotation(FRotator(0, A + 90.f, 0)); }
	// colonne, due spezzate, e le luci del bioma
	for (int32 i = 0; i < 8; i++) {
		const float A = 22.5f + i * 45.f; const FVector Pc = C + FRotator(0, A, 0).Vector() * 1500.f;
		const bool bRotta = (i == (int32)(Seme % 8) || i == (int32)((Seme / 8) % 8));
		const float H = bRotta ? 300.f + 200.f * GsbVar(Seme, i + 200) : 900.f;
		GM->Prop(GM->CylMesh, Pc + FVector(0, 0, H * 0.5f), FVector(1.8f, 1.8f, H / 100.f), Tv.Colonna, true, false, TEXT("StanzaBoss"));
		GM->Prop(GM->CubeMesh, Pc + FVector(0, 0, 15.f), FVector(2.4f, 2.4f, 0.3f), Tv.Colonna * 0.85f, true, false, TEXT("StanzaBoss"));
		if (APointLight* L = GM->GetWorld()->SpawnActor<APointLight>(Pc + FVector(0, 0, FMath::Min(H, 650.f) + 40.f), FRotator::ZeroRotator)) {
			L->PointLightComponent->SetMobility(EComponentMobility::Movable); L->PointLightComponent->SetIntensity(7000.f); L->PointLightComponent->SetAttenuationRadius(1900.f);
			L->PointLightComponent->SetCastShadows(i % 4 == 0); L->PointLightComponent->SetLightColor(Tv.Luce); GM->FloorActors.Add(L); GM->FloorLights.Add(L); } }
	if (APointLight* Lc = GM->GetWorld()->SpawnActor<APointLight>(C + FVector(0, 0, 1600.f), FRotator::ZeroRotator)) {   // luce fioca dall'alto: si leggono le forme
		Lc->PointLightComponent->SetMobility(EComponentMobility::Movable); Lc->PointLightComponent->SetIntensity(22000.f); Lc->PointLightComponent->SetAttenuationRadius(4200.f);   /* (29 nov) piu forte: nella Pietra (55) non si vedeva il giocatore */
		Lc->PointLightComponent->SetCastShadows(false); Lc->PointLightComponent->SetLightColor(FMath::Lerp(Tv.Luce, FLinearColor::White, 0.6f)); GM->FloorActors.Add(Lc); GM->FloorLights.Add(Lc); }
	// navigazione della stanza
	if (ANavMeshBoundsVolume* NB = GM->GetWorld()->SpawnActor<ANavMeshBoundsVolume>(C, FRotator::ZeroRotator)) {
		NB->GetRootComponent()->SetMobility(EComponentMobility::Movable); GM->FloorActors.Add(NB);
		if (UBrushComponent* BC = NB->GetBrushComponent()) { if (!BC->BrushBodySetup) { BC->BrushBodySetup = NewObject<UBodySetup>(BC); BC->BrushBodySetup->AggGeom.BoxElems.Add(FKBoxElem(R * 2.f + 1200.f, R * 2.f + 1200.f, 3000.f)); } BC->UpdateBounds(); }
		if (UNavigationSystemV1* NS = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GM->GetWorld())) NS->OnNavigationBoundsUpdated(NB); }
	GsbPianoFatto = GM->CurrentFloor; GsbCentro = C;
	UE_LOG(LogTemp, Warning, TEXT("[STANZA] stanza di %s (bioma %d) a %s"), *NomePadrone, FMath::Clamp((PianoTana - 1) / 10, 0, 9), *C.ToCompactString());
	return C;
}
void GolaStanzaBossDimentica() { GsbPianoFatto = -1; GsbCentro = FVector::ZeroVector; }
bool GolaStanzaBossDentro(const FVector& L) { return !GsbCentro.IsZero() && FVector::Dist2D(L, GsbCentro) < 3200.f; }   /* la sentinella non deve riportarti indietro: la stanza sta fuori dalle caselle */
