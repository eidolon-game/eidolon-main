#include "GolaGameMode.h"
#include "GolaCustodia.h"
#include "GolaBakunawa.h"
#include "GolaTraccia.h"
#include "GolaDubbio.h"
#include "GolaTam.h"
#include "GolaNinna.h"
#include "GolaPatto.h"
#include "GolaTendaCampo20.h"
#include "GolaFuocoCampo20.h"
#include "GolaContratto.h"
#include "GolaMemoria.h"
#include "GolaEsterniCenere.h"
float GolaTerrenoAltezza(float X, float Y);   /* GolaTerreno.cpp */
UStaticMesh* GolaMeshPH(const FString& Id);
FVector GEidolonPrimo = FVector::ZeroVector;   /* (18 dic) primo modello di Simone posato nel piano: -fotozona=EID lo inquadra */   // GolaAssetReali.cpp: modello Poly Haven per nome (nullptr se non importato)
UStaticMesh* GolaEnvMesh(const FString& Nome);   // GolaAssetReali.cpp: modello fotografico Poly Haven se c'è, altrimenti il vecchio kit
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "GolaProjectile.h"
#include "GolaHUD.h"
#include "GolaChest.h"
#include "Engine/Texture.h"
#include "Components/MeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GolaFamiliar.h"
#include "GolaAudio.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Kismet/GameplayStatics.h"
#include "Particles/ParticleSystem.h"
#include "Particles/ParticleSystemComponent.h"
#include "Particles/ParticleEmitter.h"
#include "GolaSave.h"
#include "NavigationSystem.h"
#include "NavigationData.h"
#include "Components/BrushComponent.h"
#include "PhysicsEngine/BodySetup.h"
#include "NavMesh/NavMeshBoundsVolume.h"
#include "Components/BrushComponent.h"
#include "EngineUtils.h"
#include "Engine/DirectionalLight.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Engine/SkyLight.h"
#include "Components/SkyLightComponent.h"
#include "Engine/ExponentialHeightFog.h"
#include "GolaAnimInstance.h"
#include "Misc/PackageName.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "Engine/SpotLight.h"
#include "Components/SpotLightComponent.h"
#include "Components/LightComponent.h"
#include "UObject/ConstructorHelpers.h"
#include "Animation/SkeletalMeshActor.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "HAL/IConsoleManager.h"
#include "Components/SkeletalMeshComponent.h"
#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"
#include "Misc/CommandLine.h"
#include "GolaVellutoColori.h"
#include "Misc/Parse.h"

// ---------------- Atmosfera: la mappa ha un sole e un cielo veri; in città restano accesi, nel dungeon si spengono
// (altrimenti i piani sotterranei erano illuminati dal cielo blu). Luce e nebbia prendono il colore del bioma.
// porta i piedi di un corpo riggato all'altezza del terreno, qualunque sia l'origine del modello esportato da Blender
void GolaGroundRig(ASkeletalMeshActor* SA, float GroundZ) {
	if (SA && SA->GetSkeletalMeshComponent()) SA->GetSkeletalMeshComponent()->SetCanEverAffectNavigation(false);
	if (!SA || !SA->GetSkeletalMeshComponent()) return; USkeletalMesh* SK = Cast<USkeletalMesh>(SA->GetSkeletalMeshComponent()->GetSkinnedAsset()); if (!SK) return;
	const FBoxSphereBounds B = SK->GetImportedBounds(); const float MinZ = (B.Origin.Z - B.BoxExtent.Z) * SA->GetActorScale3D().Z;
	FVector L = SA->GetActorLocation(); L.Z = GroundZ - MinZ; SA->SetActorLocation(L);
}
// CIELI RUBATI: la Gola non segue le regole. Ha inghiottito città, boschi e mari, e con loro i loro cieli: certi piani si aprono su un cielo che non è il nostro.
// Il Mare Sepolto ha il mare sopra la testa, il Sole Nero ha il suo sole; gli altri piani a volte (1 su 3, fisso per piano).
bool GolaCieloAperto(int32 F) { if (F <= 0 || F == 69) return false; return (GetTypeHash(F * 7919) % 10u) >= 2u; }   /* (14 nov, Brendon) cielo aperto quasi ovunque: solo 1 piano su 5 è una grotta chiusa (e il Velluto) */
// IL BUIO DELLA GOLA è Erebo (l'Oscurità) e Nyx (la Notte), amanti, padroni del piano 100: più scendi verso di loro, più la luce si spegne.
// I cieli rubati sono la luce che non hanno ancora finito di bere. Quando muoiono entrambi, la Gola torna a vedere (bLuceTornata).
static void GolaMood(UWorld* W, int32 F, bool bLuceTornata = false) {
	if (!W) return;
	// La mappa minima può essere completamente vuota. I gestori del ciclo giorno/notte
	// e dei biomi aggiornano questi attori e riutilizzano quelli delle mappe allestite.
	if (!TActorIterator<ADirectionalLight>(W)) {
		if (ADirectionalLight* SoleGola = W->SpawnActor<ADirectionalLight>(FVector(0, 0, 7500), FRotator(-45, 28, 0))) {
			SoleGola->GetRootComponent()->SetMobility(EComponentMobility::Movable);
			if (auto* ComponenteSole = Cast<UDirectionalLightComponent>(SoleGola->GetLightComponent()))
				ComponenteSole->SetAtmosphereSunLight(true);
		}
	}
	if (!TActorIterator<ASkyAtmosphere>(W)) W->SpawnActor<ASkyAtmosphere>();
	if (!TActorIterator<ASkyLight>(W)) {
		if (ASkyLight* CieloGola = W->SpawnActor<ASkyLight>()) {
			CieloGola->GetLightComponent()->SetMobility(EComponentMobility::Movable);
			CieloGola->GetLightComponent()->SetCastShadows(false);
		}
	}
	if (!TActorIterator<AExponentialHeightFog>(W)) W->SpawnActor<AExponentialHeightFog>();
	if (!TActorIterator<APostProcessVolume>(W)) W->SpawnActor<APostProcessVolume>();
	const bool bCity = F <= 0; const float Buio = (bCity || bLuceTornata) ? 0.f : FMath::Clamp((F - 1) / 99.f, 0.f, 1.f);
	FLinearColor FogC(0.45f, 0.5f, 0.6f);
	if (!bCity) {
		FogC = F <= 10 ? FLinearColor(0.35f,0.33f,0.3f) : F <= 20 ? FLinearColor(0.22f,0.24f,0.2f) : F <= 30 ? FLinearColor(0.08f,0.14f,0.2f) : F <= 40 ? FLinearColor(0.5f,0.6f,0.7f)
		     : F <= 50 ? FLinearColor(0.06f,0.15f,0.25f) : F <= 60 ? FLinearColor(0.15f,0.18f,0.12f) : F <= 70 ? FLinearColor(0.02f,0.02f,0.03f) : F <= 80 ? FLinearColor(0.3f,0.27f,0.24f)
		     : F <= 90 ? FLinearColor(0.3f,0.08f,0.1f) : FLinearColor(0.12f,0.05f,0.1f);
	}
	const bool bCielo = GolaCieloAperto(F); const int32 Bm = F > 0 ? (F - 1) / 10 : 0;
	{ extern void GolaCieloStrato(UWorld* W, int32 F, bool bAperto); GolaCieloStrato(W, F, bCielo && !bCity); extern void GolaMeteoImposta(UWorld* W, int32 F); GolaMeteoImposta(W, F); }   /* (15 nov) e il meteo dello strato (GolaMeteo.cpp) */   /* (15 nov) il cielo rubato dello strato (GolaCieli.cpp) */
	static const FLinearColor Sole[10] = { FLinearColor(1.f, 0.95f, 0.85f), FLinearColor(1.f, 0.88f, 0.68f) /* (14 nov) Bosco: sole dorato, non verde */, FLinearColor(0.7f, 0.85f, 1.f), FLinearColor(0.85f, 0.95f, 1.f), FLinearColor(0.45f, 0.7f, 1.f),
		FLinearColor(1.f, 0.9f, 0.75f), FLinearColor(0.55f, 0.35f, 0.8f), FLinearColor(1.f, 0.85f, 0.55f), FLinearColor(1.f, 0.5f, 0.45f), FLinearColor(0.9f, 0.6f, 0.9f) };
	for (TActorIterator<ADirectionalLight> It(W); It; ++It) if (ULightComponent* C = It->GetLightComponent()) { C->ContactShadowLength = 0.03f; C->bEnableLightShaftBloom = true; C->BloomScale = 0.12f; C->BloomThreshold = 4.f; C->SetIntensity(bCity ? 6.f : bCielo ? (Bm == 6 ? 2.f : 5.f) * (1.f - 0.5f * Buio) : 0.f); C->SetLightColor(bCity ? FLinearColor::White : FMath::Lerp(Sole[FMath::Clamp(Bm, 0, 9)], FLinearColor(1.f, 0.96f, 0.9f), 0.5f));   /* (14 nov) soli rubati meno saturi: il Mare era tutto blu */ }
	for (TActorIterator<ASkyLight> It(W); It; ++It) if (USkyLightComponent* C = It->GetLightComponent()) { C->SetIntensity(bCity ? 1.f : (bCielo ? 2.1f : 3.f) * (1.f - 0.5f * Buio) + (bLuceTornata ? 0.3f : 0.f));   /* nelle foto i mostri del piano 1 erano invisibili nel nero */ C->SetLightColor(bCity ? FLinearColor::White : FMath::Lerp(FogC * 2.f, FLinearColor::White, 0.82f) /* (14 nov) tinta del bioma piu leggera: era tutto verde/blu */); /* Luce ambientale */
        // Nelle cripte il soffitto chiude la cattura. Simula il rimbalzo della pietra senza luci aggiuntive.
        const bool MzCripta = F >= 1 && F <= 10 && !bCielo;
        C->bLowerHemisphereIsBlack = MzCripta;
        if (MzCripta) C->SetLowerHemisphereColor(FLinearColor(0.115f, 0.086f, 0.064f));
        C->RecaptureSky(); }   // dungeon ILLUMINATO: si vede bene anche sottoterra
	for (TActorIterator<AExponentialHeightFog> It(W); It; ++It) if (UExponentialHeightFogComponent* C = It->GetComponent()) { C->SetFogDensity(bCity ? 0.006f : 0.009f * (1.f + 1.2f * Buio)); C->SetFogInscatteringColor(bCity ? FLinearColor(0.32f, 0.36f, 0.44f) : FMath::Lerp(FogC, FLinearColor(0.2f, 0.2f, 0.21f), 0.5f) * 0.7f); C->SetFogHeightFalloff(bCity ? 0.35f : 0.2f); }
	// grading: un po' di contrasto, colori caldi e smorzati, vignetta, esposizione meno "slavata"
	for (TActorIterator<APostProcessVolume> It(W); It; ++It) { FPostProcessSettings& S = It->Settings; It->bUnbound = true;
		S.bOverride_ColorContrast = true; S.ColorContrast = FVector4(1.12f, 1.12f, 1.12f, 1.f);
		S.bOverride_ColorSaturation = true; S.ColorSaturation = bCity ? FVector4(1.05f, 1.03f, 1.f, 1.f) : FVector4(0.9f, 0.9f, 0.9f, 1.f);   /* (14 nov) nei piani meno saturazione: la luce colorata del bioma copriva i materiali */   // più colore: prima tutto sembrava seppia
		S.bOverride_ColorGamma = true; S.ColorGamma = FVector4(0.96f, 0.96f, 0.98f, 1.f);
		S.bOverride_VignetteIntensity = true; S.VignetteIntensity = bCity ? 0.45f : 0.4f;
		S.bOverride_AutoExposureBias = true; { static IConsoleVariable* MzGi = IConsoleManager::Get().FindConsoleVariable(TEXT("r.DynamicGlobalIlluminationMethod")); const float MzLumen = (MzGi && MzGi->GetInt() == 1 && F <= 10) ? 0.9f : 0.f;   /* (14 nov) con Lumen il cielo non entra nei piani chiusi: lontano dalle torce era nero */
		  S.AutoExposureBias = bCity ? -0.6f : bCielo ? -0.75f : (F <= 10 ? 1.4f : 1.65f) + MzLumen; }   /* (14 nov) cielo aperto: era +0,2 (tarato sui sotterranei) = suolo bruciato giallo-verde */   /* (12 nov) le Cripte col kit fotografico (pietra scura) erano troppo buie */   /* chiuso: più luce (foto ancora nere); cielo aperto: meno (pavimento del Velluto bruciato bianco) */ S.bOverride_AutoExposureMinBrightness = true; S.AutoExposureMinBrightness = bCity ? 0.03f : 0.6f * (1.f - 0.5f * Buio);   // l'occhio non si adatta al buio: niente nero pesto
		if (!bCity) { S.bOverride_AutoExposureSpeedUp = true; S.AutoExposureSpeedUp = 0.6f; S.bOverride_AutoExposureSpeedDown = true; S.AutoExposureSpeedDown = 0.6f; }   /* (13 nov) nel video delle Cripte la luce saltava da marrone a bianco accecante: adattamento lento, niente flash */
		S.bOverride_BloomIntensity = true; S.BloomIntensity = 0.5f;
		S.bOverride_FilmGrainIntensity = true; S.FilmGrainIntensity = 0.15f;
		S.bOverride_FilmToe = true; S.FilmToe = 0.56f; S.bOverride_FilmShoulder = true; S.FilmShoulder = 0.26f; S.bOverride_FilmSlope = true; S.FilmSlope = 0.88f;   /* (13 nov) curva ACES cinematografica */
		S.bOverride_ColorGammaShadows = true; S.ColorGammaShadows = FVector4(0.98f, 1.f, 1.03f, 1.f); S.bOverride_ColorGainHighlights = true; S.ColorGainHighlights = FVector4(1.03f, 1.f, 0.96f, 1.f); }   /* ombre fredde, luci calde */
}


static FGolaAttackDef Atk(EGolaAtk K, float D, float W, float R, float C) { FGolaAttackDef A; A.Kind = K; A.Damage = D; A.Windup = W; A.Range = R; A.Cooldown = C; return A; }
static FGolaMobDef Mob(const TCHAR* N, EGolaFam F, int32 Lo, int32 Hi, float W, float G, float HP, float Spd, float Sc, FLinearColor T, int32 Shape, int32 XP, TArray<FGolaAttackDef> A, TArray<FString> V = {}) {
	FGolaMobDef M; M.Name = N; M.Fam = F; M.MinFloor = Lo; M.MaxFloor = Hi; M.BaseWeight = W; M.Growth = G; M.HP = HP; M.Speed = Spd; M.Scale = Sc; M.Tint = T; M.Shape = Shape; M.XP = XP; M.Attacks = A; M.Voice = V; return M; }

static FGolaMobDef Clan(FGolaMobDef M, const TCHAR* C, int32 Rank, float Lead, FLinearColor Aura, int32 Wits, int32 Tier = -1) { M.Clan = C; M.Rank = Rank; M.Leadership = Lead; M.Aura = Aura; M.Wits = Wits; if (Tier >= 0) M.Tier = Tier; return M; }
static float GKitYaw = 0.f;
UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);   /* GolaCittaMateriali.cpp */
static void GolaFiammeFalo(AActor* Fire);   /* definita piu sotto */
static float GKitFabYaw = 180.f;   // (13 nov) le pareti del kit Crypt mostravano il retro piatto: girate di 180
static FAutoConsoleVariableRef CVarKitFabYaw(TEXT("gola.KitFabYaw"), GKitFabYaw, TEXT("Rotazione extra (gradi) delle pareti dei kit Fab nel dungeon."));
static FAutoConsoleVariableRef CVarKitYaw(TEXT("gola.KitYaw"), GKitYaw, TEXT("Correzione di rotazione (gradi) dei muri modulari di Blender se all'import guardano dalla parte sbagliata (prova 180)."));
bool GolaStanzaIncolla(TArray<uint8>& Map, int32 MapN, int32 Blocco, FIntPoint Centro, FIntRect& OutR); void GolaStanzeAzzera(); void GolaStanzeArreda(class AGolaGameMode* GM, int32 F, FLinearColor Muro);   /* GolaStanze.cpp */

AGolaGameMode::AGolaGameMode() {
	PrimaryActorTick.bCanEverTick = true;
	DefaultPawnClass = AGolaCharacter::StaticClass();
	HUDClass = AGolaHUD::StaticClass();
	static ConstructorHelpers::FObjectFinder<UStaticMesh> C(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cy(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> S(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> P(TEXT("/Engine/BasicShapes/Plane.Plane"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> M(TEXT("/Game/LaGola/M_Gola.M_Gola"));
	CubeMesh = C.Object; CylMesh = Cy.Object; SphereMesh = S.Object; PlaneMesh = P.Object; BaseMat = M.Succeeded() ? M.Object : nullptr;
}

// ---------------- DB ----------------
void AGolaGameMode::BuildDB() {
	const FLinearColor Salt(0.85f,0.85f,0.8f), Bone(0.9f,0.88f,0.75f), Red(0.7f,0.1f,0.1f), Grey(0.4f,0.4f,0.42f), Green(0.2f,0.45f,0.15f), Blue(0.15f,0.25f,0.6f), Violet(0.4f,0.15f,0.5f), Black(0.08f,0.08f,0.1f);
	// Blocco 1: Cripte del Sale
	Mobs.Add(Clan(Mob(TEXT("Ratto di sale"), EGolaFam::Bestia, 1, 10, 30, 0.02f, 22, 420, 0.6f, Salt, 1, 6, {Atk(EGolaAtk::Normale, 7, 0.45f, 120, 1.1f)}), TEXT("Ratti"), 0, 0, FLinearColor::Black, 1));
	Mobs.Add(Mob(TEXT("Berretto Rosso"), EGolaFam::Spirito, 1, 10, 16, 0.08f, 45, 380, 0.8f, Red, 0, 12, {Atk(EGolaAtk::Normale, 11, 0.6f, 150, 1.4f), Atk(EGolaAtk::Pesante, 18, 1.0f, 170, 2.5f)}));
	Mobs.Add(Clan(Mob(TEXT("Ghoul"), EGolaFam::NonMorto, 2, 12, 14, 0.1f, 60, 330, 1.0f, Grey, 0, 14, {Atk(EGolaAtk::Normale, 13, 0.6f, 150, 1.3f), Atk(EGolaAtk::Imparabile, 22, 1.2f, 160, 3.5f)}), TEXT("Ghoul"), 0, 0, FLinearColor::Black, 1));
	Mobs.Add(Clan(Mob(TEXT("Scheletro di sale"), EGolaFam::NonMorto, 3, 14, 10, 0.12f, 55, 350, 1.0f, Bone, 2, 15, {Atk(EGolaAtk::Normale, 12, 0.5f, 160, 1.2f), Atk(EGolaAtk::Proiettile, 10, 0.9f, 900, 2.6f)}), TEXT("Ossa"), 0, 0, FLinearColor::Black, 1));
	Mobs.Add(Clan(Mob(TEXT("Barghest"), EGolaFam::Bestia, 5, 16, 5, 0.2f, 110, 520, 1.2f, Black, 1, 26, {Atk(EGolaAtk::Carica, 24, 0.9f, 220, 3.0f), Atk(EGolaAtk::Normale, 14, 0.4f, 160, 1.0f)}), TEXT("Branco"), 0, 0, FLinearColor::Black, 1));
	Mobs.Add(Mob(TEXT("Esploratore Smarrito"), EGolaFam::Errante, 1, 10, 8, 0.05f, 50, 300, 1.0f, FLinearColor(0.55f,0.55f,0.5f), 0, 10, {Atk(EGolaAtk::Normale, 10, 0.7f, 150, 1.6f)}, {TEXT("Mia figlia mi aspetta su. Come si chiamava?"), TEXT("La luce... era di qua?"), TEXT("Non sono sceso io. Mi hanno portato.")}));
	Mobs.Add(Mob(TEXT("Soldato di Aurenne"), EGolaFam::Errante, 4, 12, 6, 0.1f, 85, 320, 1.05f, FLinearColor(0.5f,0.45f,0.3f), 0, 18, {Atk(EGolaAtk::Normale, 14, 0.55f, 160, 1.2f), Atk(EGolaAtk::Pesante, 22, 1.0f, 170, 2.8f)}, {TEXT("Per l'Impero. Per... per chi?"), TEXT("Ho ancora gli ordini. Non ricordo cosa dicono."), TEXT("Tu sei grigio. Anche tu.")}));
	// ---- CLAN E CAPI: goblin -> hobgoblin -> re dei goblin; ossa; branchi; ghoul; ratti ----
	const FLinearColor GobG(0.25f,0.45f,0.12f);
	Mobs.Add(Clan(Mob(TEXT("Goblin"), EGolaFam::Bestia, 1, 15, 26, 0.03f, 30, 430, 0.62f /* piccolo e realistico: ~1,1 m (Brendon, 8 nov) */, GobG, 0, 8, {Atk(EGolaAtk::Normale, 8, 0.4f, 130, 1.0f), Atk(EGolaAtk::Proiettile, 6, 0.7f, 800, 2.4f)}, {TEXT("Ihihih! Carne fresca!"), TEXT("Il capo ti vuole vivo. O quasi."), TEXT("Tocca a me! No, a me!")}), TEXT("Goblin"), 0, 0, FLinearColor::Black, 1, 1));
	Mobs.Add(Clan(Mob(TEXT("Hobgoblin"), EGolaFam::Bestia, 3, 18, 7, 0.08f, 140, 360, 1.15f, FLinearColor(0.15f,0.3f,0.1f), 0, 34, {Atk(EGolaAtk::Normale, 18, 0.6f, 230, 1.4f), Atk(EGolaAtk::Pesante, 30, 1.0f, 260, 2.8f), Atk(EGolaAtk::Carica, 26, 0.9f, 240, 3.5f)}, {TEXT("In riga, vermi!"), TEXT("Tu. Combatti bene. Morirai lo stesso.")}), TEXT("Goblin"), 1, 2200.f, FLinearColor(1.f,0.15f,0.05f), 2, 3));
	Mobs.Add(Clan(Mob(TEXT("Re dei Goblin"), EGolaFam::Bestia, 6, 20, 1.2f, 0.12f, 420, 300, 1.4f, FLinearColor(0.2f,0.35f,0.12f), 0, 120, {Atk(EGolaAtk::Pesante, 40, 1.1f, 280, 2.6f), Atk(EGolaAtk::Onda, 32, 1.4f, 320, 4.5f), Atk(EGolaAtk::Imparabile, 55, 1.5f, 260, 6.f)}, {TEXT("Inginocchiati, e forse ti mangio per ultimo."), TEXT("Il mio popolo ha fame. Tu sei il pasto."), TEXT("Guardatelo. GUARDATELO. E poi uccidetelo.")}), TEXT("Goblin"), 2, 4000.f, FLinearColor(0.75f,1.f,0.2f), 3, 4));
	Mobs.Add(Clan(Mob(TEXT("Capitano d'Ossa"), EGolaFam::NonMorto, 5, 16, 3, 0.1f, 160, 320, 1.1f, Bone, 2, 40, {Atk(EGolaAtk::Normale, 20, 0.6f, 180, 1.3f), Atk(EGolaAtk::Pesante, 32, 1.1f, 200, 3.0f)}, {TEXT("Ranghi serrati. Anche da morti."), TEXT("Il sale ricorda il giuramento.")}), TEXT("Ossa"), 1, 2400.f, FLinearColor(0.2f,0.5f,1.f), 2, 3));
	Mobs.Add(Clan(Mob(TEXT("Capobranco"), EGolaFam::Bestia, 7, 18, 2, 0.15f, 220, 560, 1.35f, Black, 1, 48, {Atk(EGolaAtk::Carica, 34, 0.9f, 240, 3.0f), Atk(EGolaAtk::Normale, 20, 0.4f, 170, 1.0f)}), TEXT("Branco"), 1, 2600.f, FLinearColor(1.f,0.25f,0.0f), 2, 3));
	Mobs.Add(Clan(Mob(TEXT("Ghoul Anziano"), EGolaFam::NonMorto, 6, 14, 2, 0.12f, 200, 300, 1.2f, Grey, 0, 44, {Atk(EGolaAtk::Normale, 20, 0.6f, 180, 1.3f), Atk(EGolaAtk::Imparabile, 34, 1.2f, 200, 3.5f)}), TEXT("Ghoul"), 1, 2000.f, FLinearColor(0.4f,0.9f,0.2f), 1, 3));
	Mobs.Add(Clan(Mob(TEXT("Ratto Madre"), EGolaFam::Bestia, 3, 10, 2, 0.1f, 120, 300, 1.4f, Salt, 1, 24, {Atk(EGolaAtk::Normale, 14, 0.5f, 170, 1.2f), Atk(EGolaAtk::Onda, 12, 1.2f, 220, 5.f)}), TEXT("Ratti"), 1, 1800.f, FLinearColor(0.9f,0.8f,0.6f), 0, 2));
	// ---- MOSTRI DEL FOLKLORE (aggiunti 4 nov) ----
	Mobs.Add(Mob(TEXT("Grootslang"), EGolaFam::Drago, 22, 38, 0.8f, 0.1f, 900, 380, 1.8f, FLinearColor(0.36f,0.37f,0.38f), 1, 260, {Atk(EGolaAtk::Pesante, 70, 1.1f, 320, 2.6f), Atk(EGolaAtk::Carica, 85, 1.0f, 300, 4.f), Atk(EGolaAtk::Imparabile, 120, 1.6f, 280, 7.f)}, {TEXT("(il pavimento trema: diamanti ovunque, e qualcosa che li custodisce)")}));
	Mobs.Add(Mob(TEXT("Qalupalik"), EGolaFam::Spirito, 31, 40, 9, 0.06f, 260, 380, 1.05f, FLinearColor(0.25f,0.42f,0.3f), 0, 70, {Atk(EGolaAtk::Normale, 34, 0.6f, 190, 1.3f), Atk(EGolaAtk::Carica, 48, 1.0f, 260, 4.f)}, {TEXT("Vieni più vicino al bordo, piccolo..."), TEXT("Il ghiaccio è sottile. Io sono sotto."), TEXT("Chi non ascolta finisce nel mio sacco.")}));
	Mobs.Add(Mob(TEXT("Pesta"), EGolaFam::Spirito, 41, 90, 0.6f, 0.05f, 700, 220, 1.0f, FLinearColor(0.05f,0.05f,0.045f), 0, 300, {Atk(EGolaAtk::Onda, 40, 1.5f, 500, 6.f)}, {TEXT("Spazzo. Spazzo tutto."), TEXT("Oggi il rastrello. Qualcuno resta."), TEXT("La scopa non lascia nessuno.")}));
	// Blocco 2: Bosco Rovesciato
	Mobs.Add(Mob(TEXT("Spiritello di Leshy"), EGolaFam::Spirito, 11, 20, 28, 0.03f, 50, 450, 0.7f, Green, 2, 16, {Atk(EGolaAtk::Normale, 15, 0.45f, 140, 1.1f)}));
	Mobs.Add(Mob(TEXT("Jorogumo"), EGolaFam::Bestia, 11, 22, 12, 0.1f, 140, 400, 1.3f, Violet, 1, 30, {Atk(EGolaAtk::Proiettile, 16, 0.8f, 1100, 2.2f), Atk(EGolaAtk::Normale, 20, 0.6f, 180, 1.5f)}));
	Mobs.Add(Mob(TEXT("Peluda"), EGolaFam::Drago, 13, 24, 6, 0.15f, 260, 360, 1.6f, FLinearColor(0.3f,0.5f,0.2f), 4, 45, {Atk(EGolaAtk::Onda, 22, 1.3f, 260, 4.0f), Atk(EGolaAtk::Pesante, 30, 1.0f, 200, 2.5f)}));
	Mobs.Add(Mob(TEXT("Strzyga"), EGolaFam::NonMorto, 12, 22, 10, 0.1f, 120, 480, 1.0f, FLinearColor(0.6f,0.5f,0.6f), 2, 28, {Atk(EGolaAtk::Normale, 18, 0.4f, 150, 0.9f), Atk(EGolaAtk::Imparabile, 34, 1.3f, 170, 4.0f)}));
	Mobs.Add(Mob(TEXT("Nue"), EGolaFam::Spirito, 15, 25, 4, 0.2f, 220, 500, 1.4f, FLinearColor(0.2f,0.2f,0.3f), 4, 50, {Atk(EGolaAtk::Proiettile, 20, 0.7f, 1200, 1.8f), Atk(EGolaAtk::Carica, 36, 1.0f, 240, 3.5f)}));
	Mobs.Add(Mob(TEXT("Pellegrino Senza Volto"), EGolaFam::Errante, 11, 20, 8, 0.1f, 130, 280, 1.2f, FLinearColor(0.45f,0.45f,0.45f), 5, 26, {Atk(EGolaAtk::Pesante, 28, 1.1f, 230, 2.6f)}, {TEXT("...braccia... troppe..."), TEXT("...il volto... l'ho lasciato su..."), TEXT("...ancora... un gradino...")}));
	// Blocco 3: Lago delle Campane
	Mobs.Add(Mob(TEXT("Kelpie"), EGolaFam::Spirito, 21, 30, 22, 0.05f, 180, 560, 1.3f, Blue, 1, 36, {Atk(EGolaAtk::Carica, 40, 0.9f, 260, 3.0f), Atk(EGolaAtk::Normale, 24, 0.5f, 170, 1.2f)}));
	Mobs.Add(Clan(Mob(TEXT("Annegata"), EGolaFam::NonMorto, 21, 30, 20, 0.06f, 150, 360, 1.0f, FLinearColor(0.3f,0.45f,0.5f), 0, 32, {Atk(EGolaAtk::Normale, 22, 0.6f, 150, 1.3f), Atk(EGolaAtk::Onda, 26, 1.4f, 240, 4.5f)}), TEXT("Annegati"), 1, 1800.f, FLinearColor(0.2f,0.7f,0.75f), 1));
	Mobs.Add(Mob(TEXT("Bukavac"), EGolaFam::Bestia, 23, 32, 8, 0.15f, 320, 420, 1.6f, FLinearColor(0.15f,0.3f,0.25f), 4, 60, {Atk(EGolaAtk::Pesante, 44, 1.0f, 220, 2.4f), Atk(EGolaAtk::Imparabile, 60, 1.5f, 260, 5.0f)}));
	Mobs.Add(Mob(TEXT("Each-uisge"), EGolaFam::Demone, 25, 34, 5, 0.2f, 380, 520, 1.5f, FLinearColor(0.1f,0.1f,0.2f), 1, 70, {Atk(EGolaAtk::Carica, 55, 0.8f, 280, 3.0f), Atk(EGolaAtk::Normale, 30, 0.45f, 180, 1.0f)}));
	Mobs.Add(Mob(TEXT("Grootslang giovane"), EGolaFam::Drago, 27, 36, 3, 0.25f, 600, 340, 2.0f, FLinearColor(0.25f,0.2f,0.1f), 4, 110, {Atk(EGolaAtk::Onda, 50, 1.5f, 320, 5.0f), Atk(EGolaAtk::Proiettile, 36, 0.9f, 1300, 2.2f)}));
	Mobs.Add(Clan(Mob(TEXT("Coro degli Annegati"), EGolaFam::Errante, 21, 30, 7, 0.12f, 300, 260, 1.5f, FLinearColor(0.35f,0.4f,0.42f), 6, 55, {Atk(EGolaAtk::Onda, 40, 1.6f, 300, 4.0f)}, {TEXT("...dooong..."), TEXT("...dooong... dooong..."), TEXT("...")}), TEXT("Annegati"), 0, 0.f, FLinearColor::Black, 1));

	// Blocco 4: Caldera Bianca (criovulcano) — la natura al contrario: il fuoco gela
	const FLinearColor Ice(0.7f,0.85f,1.f), Cold(0.35f,0.6f,0.9f);
	Mobs.Add(Clan(Mob(TEXT("Salamandra di Brina"), EGolaFam::Bestia, 31, 40, 24, 0.05f, 260, 440, 1.1f, Cold, 1, 48, {Atk(EGolaAtk::Proiettile, 36, 0.7f, 1100, 1.8f), Atk(EGolaAtk::Normale, 30, 0.5f, 170, 1.2f)}), TEXT("Gelo"), 0, 0.f, FLinearColor::Black, 1));
	Mobs.Add(Mob(TEXT("Fuoco Freddo"), EGolaFam::Spirito, 31, 40, 20, 0.06f, 180, 520, 0.8f, Ice, 2, 40, {Atk(EGolaAtk::Onda, 34, 1.3f, 260, 3.5f)}, {TEXT("...brucia... freddo..."), TEXT("...vieni a scaldarti...")}));
	Mobs.Add(Clan(Mob(TEXT("Jotun della Caldera"), EGolaFam::Demone, 33, 42, 5, 0.2f, 700, 320, 2.2f, FLinearColor(0.5f,0.6f,0.7f), 0, 120, {Atk(EGolaAtk::Pesante, 70, 1.2f, 300, 2.6f), Atk(EGolaAtk::Imparabile, 110, 1.6f, 320, 5.0f)}), TEXT("Gelo"), 1, 2000.f, FLinearColor(0.5f,0.8f,1.f), 2));
	Mobs.Add(Clan(Mob(TEXT("Yuki-onna"), EGolaFam::Spirito, 34, 42, 8, 0.12f, 320, 480, 1.0f, FLinearColor(0.9f,0.95f,1.f), 2, 80, {Atk(EGolaAtk::Proiettile, 44, 0.6f, 1400, 1.6f), Atk(EGolaAtk::Normale, 38, 0.4f, 160, 1.0f)}, {TEXT("...resta..."), TEXT("...dormi nella neve...")}), TEXT("Gelo"), 1, 1600.f, FLinearColor(0.85f,0.95f,1.f), 3));
	Mobs.Add(Clan(Mob(TEXT("Discensore Gelato"), EGolaFam::Errante, 31, 40, 7, 0.1f, 400, 240, 1.1f, FLinearColor(0.6f,0.7f,0.8f), 0, 70, {Atk(EGolaAtk::Pesante, 60, 1.0f, 200, 2.4f)}, {TEXT("...ero di rango A..."), TEXT("...il vulcano... non scalda..."), TEXT("...ho la zanna... per Orwen...")}), TEXT("Gelo"), 0, 0.f, FLinearColor::Black, 1));
	auto Boss = [&](const TCHAR* N, const TCHAR* EN, int32 LairF, bool bMini, FGolaMobDef M, TArray<FGolaAttackDef> EA) { FGolaBossDef B; B.Name = N; B.EvolvedName = EN; B.LairFloor = LairF; B.bMini = bMini; B.Mob = M; B.EvolvedAttacks = EA; Bosses.Add(B); };
	Boss(TEXT("Annis Faccia Blu"), TEXT("Annis dalle Mille Dita"), 5, true, Mob(TEXT("Annis Faccia Blu"), EGolaFam::Spirito, 1, 10, 0, 0, 220, 360, 1.5f, FLinearColor(0.2f,0.3f,0.7f), 3, 120, {Atk(EGolaAtk::Normale, 20, 0.5f, 190, 1.2f), Atk(EGolaAtk::Pesante, 34, 1.0f, 210, 2.6f), Atk(EGolaAtk::Proiettile, 16, 0.8f, 1000, 2.0f)}), {Atk(EGolaAtk::Imparabile, 50, 1.3f, 220, 4.0f)});
	Boss(TEXT("Gashadokuro"), TEXT("Re delle Ossa Cave"), 10, false, Mob(TEXT("Gashadokuro"), EGolaFam::NonMorto, 1, 10, 0, 0, 500, 300, 2.6f, Bone, 2, 400, {Atk(EGolaAtk::Pesante, 40, 1.1f, 320, 2.5f), Atk(EGolaAtk::Onda, 30, 1.5f, 400, 4.5f), Atk(EGolaAtk::Normale, 26, 0.6f, 280, 1.4f)}), {Atk(EGolaAtk::Imparabile, 70, 1.6f, 340, 5.0f), Atk(EGolaAtk::Proiettile, 28, 0.7f, 1400, 1.5f)});
	Boss(TEXT("Leshy Antico"), TEXT("Leshy dalle Radici Nere"), 15, true, Mob(TEXT("Leshy Antico"), EGolaFam::Spirito, 11, 20, 0, 0, 450, 380, 2.2f, Green, 2, 260, {Atk(EGolaAtk::Normale, 30, 0.5f, 250, 1.2f), Atk(EGolaAtk::Onda, 36, 1.4f, 350, 4.0f)}), {Atk(EGolaAtk::Imparabile, 66, 1.4f, 280, 4.5f)});
	Boss(TEXT("Chimera"), TEXT("Chimera dai Tre Cuori"), 20, false, Mob(TEXT("Chimera"), EGolaFam::Bestia, 11, 20, 0, 0, 900, 460, 2.4f, FLinearColor(0.6f,0.4f,0.15f), 4, 800, {Atk(EGolaAtk::Carica, 50, 0.9f, 320, 3.0f), Atk(EGolaAtk::Proiettile, 34, 0.8f, 1300, 2.0f), Atk(EGolaAtk::Pesante, 56, 1.0f, 280, 2.2f)}), {Atk(EGolaAtk::Onda, 60, 1.5f, 420, 4.0f), Atk(EGolaAtk::Imparabile, 90, 1.5f, 300, 5.0f)});
	Boss(TEXT("Bukavac Urlante"), TEXT("Bukavac delle Sei Corna"), 25, true, Mob(TEXT("Bukavac Urlante"), EGolaFam::Bestia, 21, 30, 0, 0, 800, 440, 2.2f, FLinearColor(0.15f,0.3f,0.25f), 4, 500, {Atk(EGolaAtk::Pesante, 60, 1.0f, 260, 2.2f), Atk(EGolaAtk::Onda, 50, 1.6f, 380, 4.0f)}), {Atk(EGolaAtk::Carica, 80, 0.8f, 320, 3.0f)});
	Boss(TEXT("Nuckelavee"), TEXT("Nuckelavee Scorticato"), 30, false, Mob(TEXT("Nuckelavee"), EGolaFam::Demone, 21, 30, 0, 0, 1500, 500, 2.8f, FLinearColor(0.5f,0.1f,0.1f), 1, 1500, {Atk(EGolaAtk::Carica, 80, 0.8f, 360, 2.8f), Atk(EGolaAtk::Onda, 70, 1.5f, 480, 4.0f), Atk(EGolaAtk::Normale, 44, 0.5f, 300, 1.2f)}), {Atk(EGolaAtk::Imparabile, 130, 1.4f, 360, 4.5f), Atk(EGolaAtk::Proiettile, 50, 0.6f, 1600, 1.4f)});
	Boss(TEXT("Cuore di Ghiaccio"), TEXT("Cuore di Ghiaccio Rovente"), 35, true, Mob(TEXT("Cuore di Ghiaccio"), EGolaFam::Spirito, 31, 40, 0, 0, 1200, 400, 2.4f, Ice, 2, 700, {Atk(EGolaAtk::Onda, 70, 1.4f, 420, 3.8f), Atk(EGolaAtk::Proiettile, 50, 0.6f, 1500, 1.4f)}), {Atk(EGolaAtk::Imparabile, 140, 1.4f, 380, 4.5f)});
	Boss(TEXT("Surtr Capovolto"), TEXT("Surtr dalla Fiamma Nera"), 40, false, Mob(TEXT("Surtr Capovolto"), EGolaFam::Demone, 31, 40, 0, 0, 2400, 420, 3.2f, FLinearColor(0.2f,0.4f,0.9f), 0, 2500, {Atk(EGolaAtk::Pesante, 110, 1.1f, 360, 2.4f), Atk(EGolaAtk::Onda, 90, 1.6f, 520, 4.0f), Atk(EGolaAtk::Carica, 120, 0.9f, 400, 3.0f)}), {Atk(EGolaAtk::Imparabile, 180, 1.5f, 400, 5.0f), Atk(EGolaAtk::Proiettile, 70, 0.5f, 1700, 1.2f)});
	// =================== 41-50 MARE PENSILE (oceano sul soffitto, pioggia verso l'alto) ===================
	const FLinearColor Sea(0.1f,0.3f,0.45f), Pearl(0.8f,0.85f,0.9f);
	Mobs.Add(Clan(Mob(TEXT("Medusa Pendula"), EGolaFam::Spirito, 41, 50, 24, 0.05f, 300, 300, 1.0f, FLinearColor(0.6f,0.4f,0.9f), 2, 60, {Atk(EGolaAtk::Onda, 40, 1.2f, 300, 3.0f)}, {TEXT("...sopra... è giù...")}), TEXT("Mare"), 0, 0.f, FLinearColor::Black, 1));
	Mobs.Add(Clan(Mob(TEXT("Granchio di Soffitto"), EGolaFam::Bestia, 41, 50, 22, 0.05f, 420, 380, 1.3f, Sea, 1, 70, {Atk(EGolaAtk::Pesante, 55, 0.9f, 220, 2.2f), Atk(EGolaAtk::Normale, 38, 0.5f, 170, 1.2f)}), TEXT("Mare"), 0, 0.f, FLinearColor::Black, 1));
	Mobs.Add(Clan(Mob(TEXT("Annegato Sospeso"), EGolaFam::NonMorto, 41, 52, 14, 0.1f, 380, 260, 1.1f, Pearl * 0.6f, 2, 65, {Atk(EGolaAtk::Normale, 46, 0.6f, 180, 1.3f)}, {TEXT("...l'acqua sale... no, scende...")}), TEXT("Mare"), 0, 0.f, FLinearColor::Black, 1));
	Mobs.Add(Clan(Mob(TEXT("Sirena Rovescia"), EGolaFam::Demone, 44, 52, 6, 0.15f, 700, 460, 1.2f, FLinearColor(0.2f,0.5f,0.5f), 2, 130, {Atk(EGolaAtk::Proiettile, 60, 0.6f, 1500, 1.5f), Atk(EGolaAtk::Imparabile, 120, 1.5f, 260, 5.0f)}, {TEXT("...canta con me...")}), TEXT("Mare"), 1, 1900.f, FLinearColor(0.1f,0.6f,0.6f), 2));
	Boss(TEXT("Kraken Giovane"), TEXT("Kraken dalle Cento Braccia"), 45, true, Mob(TEXT("Kraken Giovane"), EGolaFam::Bestia, 41, 50, 0, 0, 2200, 360, 2.8f, Sea, 1, 1200, {Atk(EGolaAtk::Pesante, 90, 1.2f, 420, 2.6f), Atk(EGolaAtk::Onda, 70, 1.5f, 500, 4.0f)}), {Atk(EGolaAtk::Imparabile, 160, 1.4f, 450, 5.0f)});
	Boss(TEXT("Hafgufa"), TEXT("Hafgufa l'Arcipelago"), 50, false, Mob(TEXT("Hafgufa"), EGolaFam::Drago, 41, 50, 0, 0, 4200, 400, 3.8f, FLinearColor(0.1f,0.2f,0.35f), 1, 4000, {Atk(EGolaAtk::Carica, 140, 1.0f, 500, 3.0f), Atk(EGolaAtk::Onda, 110, 1.8f, 700, 5.0f), Atk(EGolaAtk::Proiettile, 80, 0.5f, 1800, 1.2f)}), {Atk(EGolaAtk::Imparabile, 240, 1.6f, 520, 6.0f)});
	// =================== 51-60 SELVA DI PIETRA VIVA (roccia viva, viventi pietrificati) ===================
	const FLinearColor Basalt(0.2f,0.2f,0.22f), Moss(0.3f,0.45f,0.25f);
	Mobs.Add(Mob(TEXT("Lupo di Basalto"), EGolaFam::Bestia, 51, 60, 26, 0.05f, 520, 540, 1.2f, Basalt, 1, 90, {Atk(EGolaAtk::Carica, 70, 0.8f, 300, 2.6f), Atk(EGolaAtk::Normale, 50, 0.5f, 180, 1.1f)}));
	Mobs.Add(Clan(Mob(TEXT("Statua che Respira"), EGolaFam::NonMorto, 51, 62, 16, 0.08f, 900, 200, 1.4f, FLinearColor(0.5f,0.5f,0.48f), 0, 110, {Atk(EGolaAtk::Pesante, 95, 1.3f, 240, 3.0f)}, {TEXT("...ero un Discensore... prima della pietra...")}), TEXT("Pietra"), 0, 0.f, FLinearColor::Black, 1));
	Mobs.Add(Mob(TEXT("Mantide di Quarzo"), EGolaFam::Bestia, 53, 62, 14, 0.1f, 480, 600, 1.1f, FLinearColor(0.8f,0.7f,0.9f), 1, 100, {Atk(EGolaAtk::Normale, 62, 0.35f, 200, 0.9f), Atk(EGolaAtk::Normale, 62, 0.35f, 200, 0.9f)}));
	Mobs.Add(Clan(Mob(TEXT("Golem di Muschio"), EGolaFam::Spirito, 51, 60, 10, 0.1f, 1100, 240, 1.8f, Moss, 0, 140, {Atk(EGolaAtk::Onda, 80, 1.5f, 360, 3.8f)}), TEXT("Pietra"), 1, 1700.f, FLinearColor(0.35f,0.7f,0.2f), 1));
	Boss(TEXT("Il Pastore Pietrificato"), TEXT("Il Pastore che Cammina"), 55, true, Mob(TEXT("Il Pastore Pietrificato"), EGolaFam::Errante, 51, 60, 0, 0, 2800, 300, 2.6f, Basalt, 5, 1600, {Atk(EGolaAtk::Pesante, 120, 1.2f, 300, 2.8f), Atk(EGolaAtk::Onda, 90, 1.6f, 500, 4.2f)}), {Atk(EGolaAtk::Imparabile, 200, 1.5f, 400, 5.5f)});
	Boss(TEXT("Madre di Pietra"), TEXT("Madre dai Mille Figli"), 60, false, Mob(TEXT("Madre di Pietra"), EGolaFam::Demone, 51, 60, 0, 0, 5200, 320, 4.0f, FLinearColor(0.35f,0.3f,0.3f), 3, 5000, {Atk(EGolaAtk::Pesante, 150, 1.3f, 400, 2.8f), Atk(EGolaAtk::Onda, 120, 2.0f, 800, 5.0f)}), {Atk(EGolaAtk::Imparabile, 260, 1.8f, 520, 6.0f), Atk(EGolaAtk::Proiettile, 90, 0.5f, 1800, 1.0f)});
	// =================== 61-70 IL SOLE NERO (luce che fa buio, ombre staccate, suono solido) ===================
	const FLinearColor Shadow(0.05f,0.05f,0.08f), Glare(1.f,1.f,0.9f);
	Mobs.Add(Clan(Mob(TEXT("Ombra Staccata"), EGolaFam::Spirito, 61, 70, 26, 0.05f, 480, 620, 1.0f, Shadow, 2, 110, {Atk(EGolaAtk::Normale, 70, 0.3f, 180, 0.8f)}, {TEXT("...sono la tua... no, la sua...")}), TEXT("Sole"), 0, 0.f, FLinearColor::Black, 2));
	Mobs.Add(Clan(Mob(TEXT("Eco Solido"), EGolaFam::Spirito, 61, 70, 18, 0.08f, 600, 0, 1.3f, FLinearColor(0.6f,0.6f,0.7f), 2, 120, {Atk(EGolaAtk::Onda, 95, 1.0f, 420, 2.8f)}), TEXT("Sole"), 0, 0.f, FLinearColor::Black, 1));
	Mobs.Add(Clan(Mob(TEXT("Cieco Luminoso"), EGolaFam::Demone, 63, 72, 10, 0.12f, 1300, 380, 1.6f, Glare, 0, 180, {Atk(EGolaAtk::Proiettile, 85, 0.5f, 1600, 1.3f), Atk(EGolaAtk::Imparabile, 160, 1.4f, 300, 4.5f)}, {TEXT("...non guardare la luce...")}), TEXT("Sole"), 1, 2200.f, FLinearColor(1.f,0.85f,0.5f), 3));
	// PIANO 69 — IL VELLUTO: succubi vestite da padrone, cuoio nero e rosso. Frustini, unghie, morsi e baci che rubano la vita. Sono tante.
	{ const FLinearColor Cuoio(0.06f, 0.02f, 0.035f), Rossetto(0.55f, 0.03f, 0.08f);
	  Mobs.Add(Clan(Mob(TEXT("Succube"), EGolaFam::Demone, 69, 69, 400, 0.f, 620, 560, 1.0f, Cuoio, 0, 120, {Atk(EGolaAtk::Normale, 60, 0.35f, 330, 0.9f), Atk(EGolaAtk::Normale, 75, 0.3f, 150, 1.0f), Atk(EGolaAtk::Pesante, 90, 0.6f, 140, 2.2f), Atk(EGolaAtk::Imparabile, 70, 0.9f, 150, 4.f), Atk(EGolaAtk::Carica, 80, 0.6f, 520, 3.f)},   // frustino, unghie, morso, bacio, e ogni tanto ti salta addosso
		{TEXT("Inginocchiati, Discensore."), TEXT("Il frustino ti piace? Peccato."), TEXT("Vieni qui... un bacio solo."), TEXT("Hai prenotato? No? Allora paghi col sangue."), TEXT("Che occhi stanchi... lascia fare a me.")}), TEXT("Velluto"), 0, 0.f, FLinearColor::Black, 2));
	  Mobs.Add(Clan(Mob(TEXT("Succube Padrona"), EGolaFam::Demone, 69, 69, 90, 0.f, 1100, 520, 1.1f, Rossetto, 0, 220, {Atk(EGolaAtk::Normale, 85, 0.35f, 380, 0.9f), Atk(EGolaAtk::Pesante, 130, 0.7f, 160, 2.4f), Atk(EGolaAtk::Imparabile, 110, 1.0f, 160, 4.f), Atk(EGolaAtk::Carica, 120, 0.6f, 560, 3.f)},
		{TEXT("Le mie ragazze ti hanno ammorbidito. Ora tocca a me."), TEXT("In ginocchio. Ho detto in ginocchio."), TEXT("Al Velluto si entra gratis. È uscire che costa.")}), TEXT("Velluto"), 1, 1400.f, FLinearColor(0.9f, 0.05f, 0.2f), 3));
	  Mobs.Add(Clan(Mob(TEXT("Matrona del Velluto"), EGolaFam::Demone, 69, 69, 12, 0.f, 3200, 480, 1.3f, Cuoio, 0, 700, {Atk(EGolaAtk::Normale, 120, 0.4f, 420, 1.0f), Atk(EGolaAtk::Onda, 150, 1.2f, 520, 3.5f), Atk(EGolaAtk::Imparabile, 170, 1.0f, 180, 4.5f)},
		{TEXT("Benvenuto al Velluto. La reception ti ha dato la chiave?"), TEXT("Ogni stanza ha la sua padrona. Io le ho tutte.")}), TEXT("Velluto"), 2, 2600.f, FLinearColor(0.9f, 0.1f, 0.3f), 3)); }
	Mobs.Add(Mob(TEXT("Falena Nera"), EGolaFam::Bestia, 61, 70, 20, 0.06f, 380, 700, 0.9f, Shadow, 1, 90, {Atk(EGolaAtk::Carica, 75, 0.7f, 320, 2.2f)}));
	Boss(TEXT("Camazotz"), TEXT("Camazotz di Xibalba"), 65, true, Mob(TEXT("Camazotz"), EGolaFam::Errante, 61, 70, 0, 0, 3400, 340, 2.4f, Glare * 0.7f, 5, 2200, {Atk(EGolaAtk::Onda, 120, 1.4f, 520, 3.5f), Atk(EGolaAtk::Pesante, 140, 1.1f, 300, 2.5f)}), {Atk(EGolaAtk::Imparabile, 240, 1.4f, 420, 5.0f)});
	Boss(TEXT("Bakunawa"), TEXT("Bakunawa Mangialune"), 70, false, Mob(TEXT("Bakunawa"), EGolaFam::Demone, 61, 70, 0, 0, 6500, 300, 4.5f, Shadow, 2, 7000, {Atk(EGolaAtk::Onda, 150, 2.0f, 900, 5.0f), Atk(EGolaAtk::Proiettile, 110, 0.4f, 2000, 0.9f)}), {Atk(EGolaAtk::Imparabile, 300, 2.0f, 600, 6.5f)});
	// =================== 71-80 IL ROVESCIO DEL TEMPO (tempo all'indietro: le cure feriscono, i danni curano) ===================
	const FLinearColor Ash(0.55f,0.5f,0.45f);
	Mobs.Add(Mob(TEXT("Vecchio Bambino"), EGolaFam::Errante, 71, 80, 22, 0.05f, 700, 260, 0.8f, Ash, 5, 150, {Atk(EGolaAtk::Normale, 80, 0.6f, 170, 1.3f)}, {TEXT("...domani ero piccolo..."), TEXT("...mamma mi ha sepolto ieri...")}));
	Mobs.Add(Clan(Mob(TEXT("Soldato di Domani"), EGolaFam::NonMorto, 71, 82, 18, 0.08f, 1100, 400, 1.2f, FLinearColor(0.4f,0.4f,0.5f), 0, 190, {Atk(EGolaAtk::Pesante, 120, 1.0f, 240, 2.4f), Atk(EGolaAtk::Normale, 85, 0.5f, 180, 1.1f)}), TEXT("Tempo"), 1, 2000.f, FLinearColor(0.6f,0.5f,1.f), 3));
	Mobs.Add(Clan(Mob(TEXT("Clessidra Vivente"), EGolaFam::Spirito, 71, 80, 12, 0.1f, 900, 200, 1.5f, FLinearColor(0.9f,0.8f,0.5f), 2, 200, {Atk(EGolaAtk::Onda, 110, 1.3f, 450, 3.6f)}), TEXT("Tempo"), 0, 0.f, FLinearColor::Black, 2));
	Mobs.Add(Mob(TEXT("Il Tuo Riflesso"), EGolaFam::Demone, 74, 82, 6, 0.15f, 1600, 520, 1.0f, FLinearColor(0.3f,0.3f,0.35f), 0, 320, {Atk(EGolaAtk::Normale, 100, 0.3f, 180, 0.8f), Atk(EGolaAtk::Pesante, 150, 0.9f, 220, 2.0f)}, {TEXT("...parry... lo so anch'io...")}));
	Boss(TEXT("Cronomante Cieco"), TEXT("Cronomante che Vede"), 75, true, Mob(TEXT("Cronomante Cieco"), EGolaFam::Spirito, 71, 80, 0, 0, 4200, 320, 2.5f, FLinearColor(0.8f,0.75f,0.6f), 2, 3000, {Atk(EGolaAtk::Onda, 140, 1.5f, 600, 4.0f), Atk(EGolaAtk::Proiettile, 100, 0.5f, 1800, 1.0f)}), {Atk(EGolaAtk::Imparabile, 280, 1.6f, 450, 5.5f)});
	Boss(TEXT("Ouroboros di Cenere"), TEXT("Ouroboros Spezzato"), 80, false, Mob(TEXT("Ouroboros di Cenere"), EGolaFam::Drago, 71, 80, 0, 0, 8000, 420, 5.0f, Ash, 1, 9000, {Atk(EGolaAtk::Carica, 180, 1.0f, 600, 3.0f), Atk(EGolaAtk::Onda, 160, 2.0f, 900, 5.0f), Atk(EGolaAtk::Pesante, 200, 1.2f, 450, 2.6f)}), {Atk(EGolaAtk::Imparabile, 340, 1.8f, 600, 6.0f)});
	// =================== 81-90 IL VENTRE (carne, organi, respiro) ===================
	const FLinearColor Flesh(0.55f,0.25f,0.25f);
	Mobs.Add(Clan(Mob(TEXT("Polipo di Carne"), EGolaFam::Bestia, 81, 90, 24, 0.05f, 1300, 300, 1.6f, Flesh, 1, 240, {Atk(EGolaAtk::Pesante, 150, 1.1f, 320, 2.5f), Atk(EGolaAtk::Onda, 110, 1.4f, 420, 3.5f)}), TEXT("Ventre"), 0, 0.f, FLinearColor::Black, 1));
	Mobs.Add(Clan(Mob(TEXT("Denti Erranti"), EGolaFam::Bestia, 81, 90, 28, 0.05f, 600, 700, 0.7f, FLinearColor(0.9f,0.85f,0.7f), 1, 160, {Atk(EGolaAtk::Normale, 110, 0.3f, 150, 0.7f)}), TEXT("Ventre"), 0, 0.f, FLinearColor::Black, 1));
	Mobs.Add(Clan(Mob(TEXT("Feto di Pietra"), EGolaFam::Demone, 83, 92, 8, 0.15f, 2400, 220, 2.0f, FLinearColor(0.4f,0.3f,0.3f), 3, 400, {Atk(EGolaAtk::Imparabile, 260, 1.6f, 320, 5.0f), Atk(EGolaAtk::Onda, 150, 1.5f, 500, 3.8f)}, {TEXT("...non sono mai nato... tu sì...")}), TEXT("Ventre"), 2, 2600.f, FLinearColor(0.8f,0.15f,0.2f), 2));
	Mobs.Add(Clan(Mob(TEXT("Coro di Bocche"), EGolaFam::Spirito, 81, 90, 14, 0.1f, 1500, 200, 1.8f, Flesh * 0.8f, 6, 300, {Atk(EGolaAtk::Onda, 140, 1.2f, 600, 3.5f)}, {TEXT("...mangia... mangia con noi...")}), TEXT("Ventre"), 1, 1900.f, FLinearColor(0.7f,0.2f,0.3f), 2));
	Boss(TEXT("La Lingua"), TEXT("La Lingua che Assaggia"), 85, true, Mob(TEXT("La Lingua"), EGolaFam::Bestia, 81, 90, 0, 0, 5500, 480, 3.5f, Flesh, 1, 4000, {Atk(EGolaAtk::Carica, 200, 0.9f, 600, 2.8f), Atk(EGolaAtk::Pesante, 220, 1.2f, 400, 2.5f)}), {Atk(EGolaAtk::Imparabile, 360, 1.5f, 500, 5.0f)});
	Boss(TEXT("Falag"), TEXT("Falag che Inghiotte"), 90, false, Mob(TEXT("Falag"), EGolaFam::Demone, 81, 90, 0, 0, 10000, 260, 5.5f, FLinearColor(0.6f,0.1f,0.15f), 0, 12000, {Atk(EGolaAtk::Onda, 220, 2.2f, 1100, 5.5f), Atk(EGolaAtk::Proiettile, 140, 0.4f, 2200, 0.8f)}), {Atk(EGolaAtk::Imparabile, 420, 2.0f, 700, 6.5f)});
	// =================== 91-100 LA BOCCA (ci si cala con l'argano; il fondo è il Giardino del Patto) ===================
	const FLinearColor Teeth(0.9f,0.88f,0.8f), Void(0.12f,0.1f,0.14f);
	Mobs.Add(Clan(Mob(TEXT("Ricordo Mangiato"), EGolaFam::Errante, 91, 100, 26, 0.05f, 1800, 320, 1.0f, Void, 5, 400, {Atk(EGolaAtk::Normale, 160, 0.5f, 180, 1.1f), Atk(EGolaAtk::Pesante, 220, 1.0f, 240, 2.3f)}, {TEXT("...tu mi hai dimenticato..."), TEXT("...avevo un nome, a Soglia...")}), TEXT("Patto"), 0, 0.f, FLinearColor::Black, 2));
	Mobs.Add(Clan(Mob(TEXT("Dente del Patto"), EGolaFam::Demone, 91, 100, 18, 0.08f, 2600, 440, 1.5f, Teeth, 0, 500, {Atk(EGolaAtk::Imparabile, 300, 1.4f, 300, 4.5f), Atk(EGolaAtk::Normale, 180, 0.4f, 200, 0.9f)}), TEXT("Patto"), 1, 2400.f, FLinearColor(1.f,0.8f,0.4f), 3));
	Mobs.Add(Mob(TEXT("Fata Spenta"), EGolaFam::Spirito, 91, 100, 16, 0.08f, 2000, 560, 0.9f, FLinearColor(0.5f,0.45f,0.6f), 2, 450, {Atk(EGolaAtk::Proiettile, 170, 0.4f, 2000, 1.0f), Atk(EGolaAtk::Onda, 200, 1.4f, 500, 3.5f)}, {TEXT("...il Patto ci ha rubato la luce... tu l'hai bevuta...")}));
	Mobs.Add(Mob(TEXT("Discensore di Rango S"), EGolaFam::NonMorto, 93, 100, 8, 0.15f, 4000, 500, 1.1f, FLinearColor(0.3f,0.3f,0.35f), 0, 900, {Atk(EGolaAtk::Normale, 200, 0.3f, 190, 0.7f), Atk(EGolaAtk::Pesante, 320, 0.9f, 240, 2.0f), Atk(EGolaAtk::Carica, 260, 0.8f, 400, 2.6f)}, {TEXT("...anch'io ero il migliore...")}));
	Boss(TEXT("La Prima Gola"), TEXT("La Prima Gola Sazia"), 95, true, Mob(TEXT("La Prima Gola"), EGolaFam::Errante, 91, 100, 0, 0, 8000, 380, 3.0f, Void, 5, 7000, {Atk(EGolaAtk::Onda, 260, 1.6f, 700, 4.0f), Atk(EGolaAtk::Pesante, 300, 1.1f, 400, 2.4f)}), {Atk(EGolaAtk::Imparabile, 480, 1.6f, 520, 5.0f)});
	// piano 100: EREBO, l'Oscurità, con NYX, la Notte (amanti, nessun legame di sangue). Sono loro il buio della Gola. Dopo di loro resta solo Abel.
	Boss(TEXT("Erebo, l'Oscurità"), TEXT("Erebo senza Notte"), 100, false, Mob(TEXT("Erebo"), EGolaFam::Spirito, 91, 100, 0, 0, 16000, 400, 4.0f, FLinearColor(0.04f,0.04f,0.06f), 1, 30000, {Atk(EGolaAtk::Onda, 300, 2.5f, 1400, 6.0f), Atk(EGolaAtk::Proiettile, 200, 0.4f, 2600, 0.7f), Atk(EGolaAtk::Carica, 280, 1.0f, 800, 3.0f), Atk(EGolaAtk::Pesante, 340, 1.3f, 500, 2.5f)}), {Atk(EGolaAtk::Imparabile, 600, 2.0f, 800, 7.0f)});
	// ---- ecologia: tier nella catena alimentare, carnivori, branchi, codardi ----
	for (auto& M : Mobs) {
		M.Tier = M.HP < 60 ? 1 : M.HP < 300 ? 2 : M.HP < 1200 ? 3 : 4; M.bCarnivore = (M.Fam == EGolaFam::Bestia || M.Fam == EGolaFam::Demone || M.Fam == EGolaFam::Drago || M.Fam == EGolaFam::NonMorto);
		M.bPack = M.Name.Contains(TEXT("Ratto")) || M.Name.Contains(TEXT("Lupo")) || M.Name.Contains(TEXT("Barghest")) || M.Name.Contains(TEXT("Denti")) || M.Name.Contains(TEXT("Falena")) || M.Name.Contains(TEXT("Scheletro"));
		M.bCraven = (M.Name == TEXT("Goblin")) || M.Name.Contains(TEXT("Ratto")) || M.Name.Contains(TEXT("Spiritello")) || M.Name.Contains(TEXT("Berretto")) || M.Name.Contains(TEXT("Esploratore")) || M.Name.Contains(TEXT("Falena"));
	}
	// ---- astuzia: i cacciatori solitari del folklore pensano (imboscate, esche sulle trappole: TacticsTick) ----
	{
		static const TCHAR* Furbi[] = { TEXT("Jorogumo"), TEXT("Strzyga"), TEXT("Annis Faccia Blu"), TEXT("Yuki-onna"), TEXT("Pellegrino Senza Volto"), TEXT("Il Tuo Riflesso"),
			TEXT("Ombra Staccata"), TEXT("Mantide di Quarzo"), TEXT("Discensore Gelato"), TEXT("Discensore di Rango S"), TEXT("Kelpie"), TEXT("Each-uisge"), TEXT("Qalupalik"),
			TEXT("Soldato di Domani"), TEXT("Sirena Rovescia"), TEXT("Berretto Rosso"), TEXT("Esploratore Smarrito"), TEXT("Granchio di Soffitto") };
		for (auto& M : Mobs) if (M.Clan.IsEmpty()) for (const TCHAR* N : Furbi) if (M.Name == N) { M.Wits = 3; break; }
	}
	for (int32 i = 0; i < Bosses.Num(); i++) { FBossBrain B; B.Index = i; B.Floor = B.LairFloor = Bosses[i].LairFloor; GolaBakunawa::Fissa(B); Brains.Add(B); }
}

// ---------------- Lifecycle ----------------
void GolaSuoniPrepara();   /* GolaSentinella.cpp */
void AGolaGameMode::BeginPlay() {
    GolaMisuraMemoria(TEXT("avvio"), CurrentFloor, FloorActors.Num());
    GolaSuoniPrepara(); Super::BeginPlay();
	if (GEngine && (FParse::Param(FCommandLine::Get(), TEXT("collaudo")) || FParse::Param(FCommandLine::Get(), TEXT("foto")) || FParse::Param(FCommandLine::Get(), TEXT("partita")))) GEngine->Exec(GetWorld(), GolaMemoriaRidotta() ? TEXT("scalability 0") : TEXT("scalability 1"));   // (Brendon) le prove a qualità media, non in "ultra"
	if (GEngine && FParse::Param(FCommandLine::Get(), TEXT("hitches"))) { GEngine->Exec(GetWorld(), TEXT("t.HitchFrameTimeThreshold 100")); GEngine->Exec(GetWorld(), TEXT("stat dumphitches")); UE_LOG(LogTemp, Warning, TEXT("[HITCH] registrazione degli scatti accesa")); }   /* (24 nov) -hitches: cosa gira durante gli scatti > 100 ms */
BuildDB(); Npcs = FGolaNpcDB::Create(); EnterCity(); AreaT = 0.f; Log.Empty(); LogT.Empty(); WorldMsgT = 0.f; }   // il salvataggio si carica da "Continua" nel menù

// TEXTURE VERE sui cubi e cilindri del codice: dal colore (e dalla forma) si capisce cos'è. Verde = erba, marrone = legno o terra,
// grigio = pietra (lastricato se è un pavimento, mattoni se è un muro), sabbia = ghiaia. I colori vivi (sangue, magia, oro) restano lisci.
UMaterialInterface* AGolaGameMode::TexMatFor(UObject* Outer, FLinearColor Col, const FVector& Sc, int32 Forza) {
	// materiale e texture restano in memoria per tutta la partita (AddToRoot): prima il garbage collector le liberava a un cambio di livello
	// mentre i materiali le usavano ancora -> "Texture not valid" e crash al ritorno in città
	static UMaterialInterface* MT = nullptr; static bool bTry = false; static TMap<FString, UTexture*> Tx;
	if (!bTry) { bTry = true; MT = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Tex/M_Gola_Tex.M_Gola_Tex"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (MT) MT->AddToRoot(); }
	if (!MT) return nullptr;
	auto T = [&](const TCHAR* N) -> UTexture* { if (UTexture** F = Tx.Find(N)) return *F; UTexture* X = LoadObject<UTexture>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Tex/T_Gola_%s_C.T_Gola_%s_C"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet); if (X) X->AddToRoot(); Tx.Add(N, X); return X; };
	const float Mx = FMath::Max3(Col.R, Col.G, Col.B), Mn = FMath::Min3(Col.R, Col.G, Col.B); const float Sat = Mx > 0.001f ? (Mx - Mn) / Mx : 0.f;
	const bool bPiatto = Sc.Z < 0.35f && FMath::Max(Sc.X, Sc.Y) > 2.f; const bool bMuro = Sc.Z >= 1.5f && FMath::Max(Sc.X, Sc.Y) >= 2.f;
	const TCHAR* N = nullptr; float Scala = 300.f;
	switch (Forza) {
	case 1: N = TEXT("PavingStones131"); Scala = 260.f; break;   // strada
	case 2: N = TEXT("Ground054"); break;                        // terra
	case 3: N = TEXT("Grass004"); Scala = 350.f; break;          // prato
	case 4: N = TEXT("PavingStones070"); Scala = 220.f; break;   // lastricato
	case 5: N = TEXT("Planks012"); Scala = 180.f; break;         // legno
	case 6: N = TEXT("Bricks075A"); Scala = 240.f; break;        // mattoni
	case 7: N = TEXT("Rock030"); break;                          // roccia
	case 8: N = TEXT("WoodFloor041"); Scala = 200.f; break;      // pavimento di assi (interni)
	case 9: N = TEXT("Ground037"); break;                        // terra battuta
	// (8 nov) pareti della Gola per bioma, texture Poly Haven (CC0): se non ancora importate resta la roccia di prima
	case 20: case 21: case 22: case 23: case 24: case 25: case 26: case 27: case 28: case 29: {
		static const TCHAR* PH[10] = { TEXT("PHmedievalblocks03"), TEXT("PHrockface03"), TEXT("PHcoastsandrocks02"), TEXT("PHrockboulderdry"), TEXT("PHcoastsandrocks02"),
			TEXT("PHaerialrocks02"), TEXT("PHaerialrocks04"), TEXT("PHcrackedconcretewall"), TEXT("PHredbrick03"), TEXT("PHrockyterrain02") };
		N = PH[Forza - 20]; Scala = 320.f; if (!T(N)) { N = TEXT("Rock030"); Scala = 300.f; } break; }
	default:
		if (Mx > 0.75f && Sat > 0.55f) return nullptr;                     // colori vivi
		if (Sat > 0.7f && Col.R > 0.35f && Col.G < 0.15f) return nullptr;   // il rosso del sangue
		if (Mx < 0.03f) return nullptr;                                     // il nero della Gola
		if (Col.G > Col.R * 1.12f && Col.G > Col.B * 1.15f) { N = TEXT("Grass004"); Scala = 350.f; }
		else if (bPiatto) { if (Col.R > Col.B * 1.35f && Sat > 0.3f) N = TEXT("Ground054"); else if (Col.R > Col.B * 1.15f && Mx > 0.5f) N = TEXT("Gravel022"); else N = Mx < 0.2f ? TEXT("Rock030") : TEXT("PavingStones070"); Scala = 240.f; }   // pavimenti
		else if (bMuro) { if (Col.R > Col.B * 1.5f && Sat > 0.45f) { N = TEXT("Planks012"); Scala = 200.f; } else if (Mx < 0.25f) N = TEXT("Rock030"); else { N = TEXT("Bricks075A"); Scala = 260.f; } }   // muri e pareti del dungeon
		else if (Col.R > Col.B * 1.35f && Sat > 0.3f) { N = TEXT("Planks012"); Scala = 180.f; }   // casse, panche, pali
		else N = TEXT("Rock030");
	}
	// (12 nov) MATERIALI PBR VERI (Poly Haven CC0: colore + rilievo + rugosità/occlusione) al posto della sola texture di colore, dove ci sono
	{ static UMaterialInterface* MP = nullptr; static bool bTryP = false; static TMap<FString, TArray<UTexture*>> Px;
	  if (!bTryP) { bTryP = true; MP = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Tex/M_Gola_PBR.M_Gola_PBR"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (MP) MP->AddToRoot(); }
	  static const TMap<FString, FString> Mappa = { { TEXT("PavingStones131"), TEXT("cobblestone_floor_08") }, { TEXT("Ground054"), TEXT("muddy_tracks") }, { TEXT("PavingStones070"), TEXT("cobblestone_square") },
		{ TEXT("Planks012"), TEXT("old_planks_02") }, { TEXT("Bricks075A"), TEXT("medieval_wall_01") }, { TEXT("Rock030"), TEXT("rock_wall_10") }, { TEXT("WoodFloor041"), TEXT("old_wood_floor") },
		{ TEXT("Ground037"), TEXT("dirt_floor") }, { TEXT("Gravel022"), TEXT("stony_dirt_path") },
		{ TEXT("PHmedievalblocks03"), TEXT("castle_wall_slates") }, { TEXT("PHrockface03"), TEXT("mossy_stone_wall") }, { TEXT("PHcoastsandrocks02"), TEXT("rock_wall_13") }, { TEXT("PHrockboulderdry"), TEXT("rocks_ground_05") },
		{ TEXT("PHaerialrocks02"), TEXT("rock_wall_10") }, { TEXT("PHaerialrocks04"), TEXT("dry_ground_rocks") }, { TEXT("PHcrackedconcretewall"), TEXT("old_stone_wall") }, { TEXT("PHredbrick03"), TEXT("medieval_red_brick") },
		{ TEXT("PHrockyterrain02"), TEXT("burned_ground_01") } };
	  if (MP) if (const FString* Id = Mappa.Find(N)) {
		TArray<UTexture*>* Set = Px.Find(*Id);
		if (!Set) { TArray<UTexture*> V; for (const TCHAR* Sf : { TEXT("_C"), TEXT("_N"), TEXT("_ARM") }) { const FString Nm = FString::Printf(TEXT("T_PH2_%s%s"), **Id, Sf);
				UTexture* Tx2 = LoadObject<UTexture>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Tex/PH2/%s.%s"), *Nm, *Nm), nullptr, LOAD_NoWarn | LOAD_Quiet); if (Tx2) Tx2->AddToRoot(); V.Add(Tx2); }
			Set = &Px.Add(*Id, V); }
		if ((*Set)[0] && (*Set)[1] && (*Set)[2]) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(MP, Outer);
			D->SetTextureParameterValue("Tex", (*Set)[0]); D->SetTextureParameterValue("Nor", (*Set)[1]); D->SetTextureParameterValue("Arm", (*Set)[2]); D->SetScalarParameterValue("Scala", Scala * 1.2f);
			D->SetVectorParameterValue("Color", FLinearColor(FMath::Lerp(0.5f, Col.R, 0.35f), FMath::Lerp(0.5f, Col.G, 0.35f), FMath::Lerp(0.5f, Col.B, 0.35f), 1.f)); return D; } } }
	UTexture* X = T(N); if (!X) return nullptr;
	static TMap<FString, TWeakObjectPtr<UMaterialInstanceDynamic>> MzCacheT; const FString MzKt = FString::Printf(TEXT("%s|%.0f|%.2f|%.2f|%.2f"), N, Scala, Col.R, Col.G, Col.B); if (auto* MzGt = MzCacheT.Find(MzKt)) if (MzGt->IsValid()) return MzGt->Get();
    if (MzCacheT.Num() >= 1024) MzCacheT.Reset();
	UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(MT, GetTransientPackage()); MzCacheT.Add(MzKt, D); D->SetTextureParameterValue("Tex", X); D->SetScalarParameterValue("Scala", Scala);
	D->SetVectorParameterValue("Color", FLinearColor(FMath::Lerp(0.5f, Col.R, 0.45f), FMath::Lerp(0.5f, Col.G, 0.45f), FMath::Lerp(0.5f, Col.B, 0.45f), 1.f));   // la tinta del codice resta, ma leggera
	return D;
}

static int32 GolaFpsMax = 90; static FAutoConsoleVariableRef GolaCvFpsMax(TEXT("gola.FpsMax"), GolaFpsMax, TEXT("Limite di fotogrammi in gioco (20 nov: 90, prima 60)"));
static int32 GolaRisoluzione = 85; static FAutoConsoleVariableRef GolaCvRis(TEXT("gola.Risoluzione"), GolaRisoluzione, TEXT("Risoluzione interna in gioco, percento (fluido 70)"));
AActor* AGolaGameMode::Prop(UStaticMesh* M, FVector Loc, FVector Scale, FLinearColor Col, bool bCollide, bool bPhysics, const FString& Tag) {
	UWorld* MzMondoProp = GetWorld();
	if (!MzMondoProp) return nullptr;
	AStaticMeshActor* A = MzMondoProp->SpawnActor<AStaticMeshActor>(Loc, FRotator::ZeroRotator);
	if (!IsValid(A)) return nullptr;
	A->SetMobility(EComponentMobility::Movable);
	// modelli importati 100 volte troppo grandi (es. il falò: centinaia di metri di "lastre" in mezzo alla piazza): si riportano a misura
	if (M && M != CubeMesh && M != CylMesh && M != SphereMesh && M != PlaneMesh && M->GetBounds().BoxExtent.GetMax() * Scale.GetMax() > 8000.f) { UE_LOG(LogTemp, Warning, TEXT("[Gola] %s fuori scala (%.0f cm): ridotto di 100x"), *M->GetName(), M->GetBounds().BoxExtent.GetMax()); Scale /= 100.f; }
	UStaticMeshComponent* C = A->GetStaticMeshComponent(); C->SetStaticMesh(M); A->SetActorScale3D(Scale);
	if (M) { const float Rg = M->GetBounds().SphereRadius * Scale.GetMax();   // (12 nov) distanza di disegno: i pezzi piccoli non si disegnano a centinaia di metri
		if (Rg < 120.f) { C->SetCullDistance(6000.f); C->bCastDynamicShadow = Rg > 40.f; } else if (Rg < 500.f) C->SetCullDistance(15000.f); }
	if (BaseMat && Col.A > 0.f) { /* alpha 0 = tieni i materiali importati da Blender */
		UMaterialInterface* Tm = (M == CubeMesh || M == CylMesh || M == PlaneMesh) ? TexMatFor(A, Col, Scale) : nullptr;
		if (Tm) C->SetMaterial(0, Tm); else {
            static TMap<FString, TWeakObjectPtr<UMaterialInstanceDynamic>> MzCacheC;
            const FString MzKc = FString::Printf(TEXT("%u|%.3f|%.3f|%.3f|%.2f"), BaseMat->GetUniqueID(), Col.R, Col.G, Col.B, Col.A);
            UMaterialInstanceDynamic* MID = MzCacheC.FindRef(MzKc).Get();
            if (!MID)
            {
                MID = UMaterialInstanceDynamic::Create(BaseMat, GetTransientPackage());
                MID->SetVectorParameterValue("Color", Col);
                if (MzCacheC.Num() >= 1024) MzCacheC.Reset();
                MzCacheC.Add(MzKc, MID);
            }
            C->SetMaterial(0, MID);
        }
    }
	if (Col.A <= 0.f && BaseMat && M) for (int32 i = 0; i < C->GetNumMaterials(); i++) { const FString Mn = C->GetMaterial(i) ? C->GetMaterial(i)->GetName().ToLower() : FString();   // le fiamme dei modelli: l'emissivo di Blender in Unreal diventava bianco accecante (i "coni bianchi" del falò)
		if (Mn.Contains(TEXT("fuoco")) || Mn.Contains(TEXT("fiamm")) || Mn.Contains(TEXT("flame"))) { UMaterialInstanceDynamic* F = UMaterialInstanceDynamic::Create(BaseMat, A); F->SetVectorParameterValue("Color", FLinearColor(1.f, 0.36f, 0.05f)); C->SetMaterial(i, F); C->SetRenderCustomDepth(true); C->SetCustomDepthStencilValue(1); } }
	if (Col.A > 0.f && Col.R > 0.35f && Col.G < 0.15f && Col.B < 0.15f) { C->SetRenderCustomDepth(true); C->SetCustomDepthStencilValue(1); }   // il sangue (e il rosso vivo) resta a colori anche nella Soglia grigia
	C->SetCollisionEnabled(bCollide ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
	if (bPhysics) { C->SetSimulatePhysics(true); C->SetMassOverrideInKg(NAME_None, 8.f); C->SetCollisionObjectType(ECC_PhysicsBody); }
	// la camera attraversa solo gli oggetti bassi (casse, sedie): colonne e pilastri invece la spingono avanti, altrimenti coprono il personaggio (visto nei video)
	if (M && M->GetBounds().BoxExtent.Z * Scale.Z < 110.f && M->GetBounds().SphereRadius * Scale.GetMax() < 260.f) C->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	if (!Tag.IsEmpty()) A->Tags.Add(FName(*Tag));
	FloorActors.Add(A); return A;
}

// Solo le luci spente dal controllo di distanza possono essere riaccese da LuciTick.
static TSet<TWeakObjectPtr<UPointLightComponent>>& GolaLuciSpentePerDistanza()
{
    static TSet<TWeakObjectPtr<UPointLightComponent>> SpentePerDistanza;
    return SpentePerDistanza;
}

void AGolaGameMode::ClearFloor() {
	if (FinFase > 0 || FinGigante.Num()) FinaleChiudi();
	GolaRilievoImposta(0.f, 0, 0.f); { extern void GolaFunghiPulisci(); GolaFunghiPulisci(); extern void GolaMossePulisci(); GolaMossePulisci(); extern void GolaStanzaBossDimentica(); GolaStanzaBossDimentica(); extern void GolaRampinoPulisci(); GolaRampinoPulisci(); extern void GolaTrappolePulisci(); GolaTrappolePulisci(); extern void GolaAcquaPulisci(); GolaAcquaPulisci(); extern void GolaPosturaPulisci(); { extern void GolaFamePulisci(); GolaFamePulisci(); extern void GolaBossFirmePulisci(); GolaBossFirmePulisci(); } GolaPosturaPulisci(); }
	for (AActor* A : FloorActors) if (A) A->Destroy();
	FloorActors.Empty(); Interactables.Empty(); Coins.Empty(); KeyDrop = nullptr; ActiveBoss = nullptr; BossBarName.Empty();
	for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) It->Destroy();
	for (TActorIterator<AGolaProjectile> It(GetWorld()); It; ++It) It->Destroy();
    // Ripulisci al cambio piano senza perdere le luci persistenti o quelle di altri mondi.
    for (auto MzIt = GolaLuciSpentePerDistanza().CreateIterator(); MzIt; ++MzIt) {
        const UPointLightComponent* MzLuce = MzIt->Get();
        const AActor* MzAttoreLuce = MzLuce ? MzLuce->GetOwner() : nullptr;
        if (!IsValid(MzAttoreLuce) || MzAttoreLuce->IsActorBeingDestroyed()) MzIt.RemoveCurrent();
    }
if (GEngine) GEngine->ForceGarbageCollection(true);   /* (13 nov) il piano vecchio (~2600 attori, centinaia di luci) restava in memoria fino al GC periodico: cambiando piano spesso la RAM esplodeva (collaudo chiuso a 0,5 GB liberi) */
}

// ---------------- City: Soglia ----------------
void AGolaGameMode::BuildCity() {
    // Il terreno sposta le luci dopo la posa. LuciTick attiva le ombre solo in prossimita.
    auto MzLuceCitta = [this](const FVector& MzPos, float MzIntensita, FLinearColor MzColore, float MzRaggio = 0.f) {
        APointLight* MzLampada = GetWorld()->SpawnActor<APointLight>(MzPos, FRotator::ZeroRotator);
        if (!IsValid(MzLampada)) return;
        UPointLightComponent* MzPunto = MzLampada->PointLightComponent;
        if (!IsValid(MzPunto)) { MzLampada->Destroy(); return; }
        MzPunto->SetMobility(EComponentMobility::Movable);
        MzPunto->SetCastShadows(false);
        MzPunto->SetIntensity(MzIntensita);
        MzPunto->SetLightColor(MzColore);
        if (MzRaggio > 0.f) MzPunto->SetAttenuationRadius(MzRaggio);
        FloorActors.Add(MzLampada);
    };
	const FLinearColor Stone(0.45f,0.42f,0.38f), Wood(0.35f,0.22f,0.12f), Roof(0.3f,0.12f,0.1f), Ground(0.28f,0.26f,0.22f);
	// materiale triplanare con le texture vere (terra battuta, pietra): niente più grigio piatto
	auto Tri = [this](AActor* A, const TCHAR* Tex, float Tiling, FLinearColor Tint) { if (!A) return; UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Materials/M_GolaTriplanar2.M_GolaTriplanar2"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!M) M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Materials/M_GolaTriplanar.M_GolaTriplanar")); if (!M) return;   /* il vecchio non compila: la piazza era il grigio di riserva */
		UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(M, A);
		for (const TCHAR* Suf : { TEXT("_D"), TEXT("_N"), TEXT("_R") }) if (UTexture* T = LoadObject<UTexture>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Textures/T_%s%s.T_%s%s"), Tex, Suf, Tex, Suf))) D->SetTextureParameterValue(FCString::Strcmp(Suf, TEXT("_D")) == 0 ? FName("Albedo") : FCString::Strcmp(Suf, TEXT("_N")) == 0 ? FName("Normal") : FName("Rough"), T);
		D->SetScalarParameterValue("Tiling", Tiling); D->SetVectorParameterValue("Tint", Tint);
		if (UStaticMeshComponent* C = A->FindComponentByClass<UStaticMeshComponent>()) C->SetMaterial(0, D); };
	Tri(Prop(CubeMesh, FVector(0,0,-50), FVector(60, 60, 1), Ground), TEXT("Terra_Piazza"), 0.4f, FLinearColor(1.3f, 1.05f, 0.75f));             // terra battuta della piazza 60x60 m, con texture
	// La Gola: voragine al centro-nord
	Prop(CylMesh, FVector(0, 1800, -300), FVector(14, 14, 5), FLinearColor(0.02f,0.02f,0.03f), false);
	Prop(CylMesh, FVector(0, 1800, -45), FVector(15.5f, 15.5f, 0.2f), FLinearColor(0.2f,0.18f,0.16f));
	// anello di pietra + argano
	// l'Argano della Gola: gru di Blender (SM_Argano_Marcio) + la bocca del pozzo (SM_Pozzo_Gola), il gancio sta a +3.85 m in X nei modelli
	{ UStaticMesh* ArgM = GolaMesh(TEXT("Argano_Marcio")); UStaticMesh* PozM = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/LaGola/Env/SM_Pozzo_Gola.SM_Pozzo_Gola"));
	  if (ArgM && PozM) {
		const FVector O(-1150.f, 3900.f, 0.f);   /* (22 nov) la vecchia gru sta di fianco all'attacco del molo dei Discensori (GolaMolo.cpp): si scende con la gabbia in fondo al pontile */
		Prop(ArgM, O, FVector(1.f), FLinearColor(1, 1, 1, 0));   // (la bocca del pozzo non serve più: la Gola vera è lì davanti)
		extern FVector GolaMoloGabbia(); AActor* Arg = Prop(CubeMesh, GolaMoloGabbia(), FVector(1.2f, 1.2f, 1.2f), Wood, false); Arg->Tags.Add(TEXT("GolaNoTerreno"));   /* segnaposto invisibile per "Scendi": davanti alla gabbia, in fondo al molo */
		if (UStaticMeshComponent* C = Arg->FindComponentByClass<UStaticMeshComponent>()) C->SetVisibility(false);
		Interactables.Add({Arg, TEXT("stairs_down"), TEXT("Gabbia dei Discensori — Scendi nella Gola")});
	  } else {
		AActor* Arg = Prop(CubeMesh, FVector(0, 4100, 60), FVector(2.2f, 2.2f, 2.2f), Wood); Interactables.Add({Arg, TEXT("stairs_down"), TEXT("Argano della Gola — Scendi")});
		Prop(CylMesh, FVector(0, 1000, 330), FVector(0.3f, 0.3f, 3.5f), Wood);
	  } }
	// kit di Soglia modellato in Blender (Content_Raw/Env/SM_Soglia_*): se importato sostituisce i cubi
	auto Env = [](const TCHAR* N) { return GolaEnvMesh(N); };
	UStaticMesh* SCasa = Env(TEXT("Soglia_Casa")); UStaticMesh* STempio = Env(TEXT("Soglia_Chiesa")); const bool bChiesaVera = STempio != nullptr; if (!STempio) STempio = Env(TEXT("Soglia_Tempio"));   /* (15 nov) Brendon: "non voglio un tempio, voglio una chiesa" (ToolsBlenderiesa.py) */ UStaticMesh* STorre = Env(TEXT("Soglia_Torre"));
	auto House = [&](FVector P, FVector S, const TCHAR* Kind, const TCHAR* Label, FLinearColor Wall) {
		const bool bTemple = Kind && FString(Kind) == TEXT("temple"); const bool bTower = Kind && FString(Kind) == TEXT("prigione");
		UStaticMesh* HM = bTemple ? STempio : bTower ? STorre : SCasa;
		{   // edifici speciali di Blender (kit 8), stessa impronta 6x5 della casa
			const FString K = Kind ? FString(Kind) : FString();
			const TCHAR* Sp = K == TEXT("guild") ? TEXT("Soglia_Gilda") : K == TEXT("smith") ? TEXT("Soglia_Fucina") : K == TEXT("inn") ? TEXT("Soglia_Locanda") : K == TEXT("shop") ? TEXT("Soglia_Erborista")
				: K == TEXT("stable") ? TEXT("Soglia_Stalla") : K.StartsWith(TEXT("casa_")) ? TEXT("Soglia_Baracca") : nullptr;
			if (Sp) if (UStaticMesh* SM = Env(Sp)) HM = SM;
		}
		bool bMzProcFatto = false; bool MzVillageSpeciale = false;
		extern UStaticMesh* GolaNuovoModello(const TCHAR*, const TCHAR*);
		if (Kind) for (const FEsternoCenere& MzEd : GolaEsterniCenere) {
			if (!MzEd.Ruolo || FCString::Strcmp(Kind, MzEd.Ruolo) != 0) continue;
			UStaticMesh* MzNuovo = GolaNuovoModello(TEXT("Esterni"), MzEd.Nome);
			if (!MzNuovo) break;
			const FBox MzLimiti = MzNuovo->GetBoundingBox();
			constexpr double MzFondazione = 405.0;
			if (!MzLimiti.IsValid || MzLimiti.GetSize().Z <= MzFondazione || MzLimiti.GetSize().Z > 5000.0) break;

			// Rispetta il lotto senza deformare i modelli esportati in obliquo.
			const double MzK = FMath::Min(S.X * 100.0 / MzEd.Larg, S.Y * 100.0 / MzEd.Prof);
			const bool MzScambia = FMath::Abs(MzEd.Yaw) == 90.f;
			const bool MzInAsse = MzScambia || MzEd.Yaw == 0.f || FMath::Abs(MzEd.Yaw) == 180.f;
			const double MzLarg = MzInAsse ? S.X * 100.0 : MzK * MzEd.Larg;
			const double MzProf = MzInAsse ? S.Y * 100.0 : MzK * MzEd.Prof;
			const double MzKL = MzLarg / MzEd.Larg, MzKP = MzProf / MzEd.Prof;
			const FVector MzScala(MzScambia ? MzKP : MzKL, MzScambia ? MzKL : MzKP, bTemple ? 0.65 : FMath::Max(0.9, MzK));
			const FRotator MzRot(0.f, MzEd.Yaw, 0.f);
			const FVector MzOffset(MzEd.CentroX, MzEd.CentroY, MzLimiti.Min.Z + MzFondazione);
			FVector MzFacciata = P + FVector(0, -S.Y * 50, 0);
			MzFacciata.Z += GolaTerrenoAltezza(MzFacciata.X, MzFacciata.Y) + 4.f;
			const FVector MzCentro = MzFacciata + FVector(0, MzProf * 0.5, 0);
			const FVector MzPivot = MzCentro - MzRot.RotateVector(MzOffset * MzScala);
			AActor* MzCasa = Prop(MzNuovo, MzPivot, MzScala, FLinearColor(1,1,1,0), false);
			if (!MzCasa) break;
			MzCasa->SetActorRotation(MzRot);
			MzCasa->Tags.Add(TEXT("GolaNoTerreno"));
			MzCasa->Tags.Add(TEXT("GolaEsternoCenere"));

			// Una collisione per il corpo delle mura, senza inglobare il passaggio davanti all'anta.
			const double MzAltezza = (MzLimiti.Max.Z - MzOffset.Z) * MzScala.Z;
			const double MzBase = MzFondazione * MzScala.Z;
			const FVector MzDim(MzLarg, MzProf, MzAltezza + MzBase);
			if (AActor* MzBlocco = Prop(CubeMesh, MzCentro + FVector(0, 0, (MzAltezza - MzBase) * 0.5), MzDim / 100.0, FLinearColor(1,1,1,0), true)) {
				MzBlocco->SetActorHiddenInGame(true);
				MzBlocco->Tags.Add(TEXT("GolaNoTerreno"));
			}
			extern bool GolaCasaKit(UWorld*, TArray<AActor*>&, UObject*, UStaticMesh*, UMaterialInterface*);
			extern void GolaCasaOccupa(const FVector&, float, float, float);
			if (GolaCasaKit(GetWorld(), FloorActors, this, CubeMesh, BaseMat)) GolaCasaOccupa(MzCentro, 0.f, MzLarg + 100.f, MzProf + 100.f);
			UE_LOG(LogTemp, Log, TEXT("[ESTERNI] %s = %s, facciata %s"), Kind, MzEd.Nome, *MzFacciata.ToString());
			HM = MzNuovo;
			bMzProcFatto = true;
			MzVillageSpeciale = true;
			break;
		}
		if (!bMzProcFatto)
		{ /* (20 nov) gli edifici speciali con le case generate: Gilda ricca a tre piani, locanda e botteghe con tettoia, case private del popolo */
		  extern bool GolaCasaKit(UWorld* W, TArray<AActor*>& FloorActors, UObject* Outer, UStaticMesh* Cubo, UMaterialInterface* MatBase); extern void GolaCasaProc(const FVector& P, float Yaw, float Larg, float Prof, int32 Piani, int32 Stile, uint32 Seme); extern float GolaTerrenoAltezza(float X, float Y);
		  const FString Kp = Kind ? FString(Kind) : FString(); static IConsoleVariable* MzCvP = IConsoleManager::Get().FindConsoleVariable(TEXT("gola.CaseProc"));
		  const bool bProcSp = !bTemple && !bTower && Kp != TEXT("stable") && Kp != TEXT("castello") && (!MzCvP || MzCvP->GetInt() != 0) && GolaCasaKit(GetWorld(), FloorActors, this, CubeMesh, BaseMat);
		  bool bMzVillage = false;   /* (22 nov) botteghe, Gilda, Locanda e case private: una casa vera del Medieval Village (GolaCaseVillage.cpp), piu grande per Gilda e Locanda */
		  if (bProcSp) { extern bool GolaCaseVillageAttive(); extern bool GolaCaseVillagePosa(UWorld*, TArray<AActor*>&, const FVector&, float, uint32, float); extern void GolaCasaOccupa(const FVector& P, float Yaw, float Larg, float Prof);
			if (GolaCaseVillageAttive() && GolaCaseVillagePosa(GetWorld(), FloorActors, P, 0.f, GetTypeHash(Kp) ^ GetTypeHash(FIntPoint((int32)P.X, (int32)P.Y)), (Kp == TEXT("guild") || Kp == TEXT("inn")) ? 1.3f : 1.1f)) {
				GolaCasaOccupa(P, 0.f, 1500.f, 1500.f); bMzVillage = true; bMzProcFatto = true; MzVillageSpeciale = true; } }
		  if (bProcSp && !bMzVillage) { const int32 MzSt = Kp == TEXT("guild") || Kp == TEXT("castello") ? 3 : (Kp == TEXT("inn") || Kp == TEXT("shop") || Kp == TEXT("smith") || Kp.Contains(TEXT("negozio"))) ? 2 : 0;
			const int32 MzPi = Kp == TEXT("guild") || Kp == TEXT("inn") || Kp == TEXT("castello") ? 3 : 2;
			GolaCasaProc(FVector(P.X, P.Y, GolaTerrenoAltezza(P.X, P.Y) - 8.f), 0.f, FMath::Max(500.f, S.X * 100.f), FMath::Max(500.f, S.Y * 100.f), MzPi, MzSt, GetTypeHash(Kp) ^ GetTypeHash(FIntPoint((int32)P.X, (int32)P.Y))); bMzProcFatto = true; }
		  else if ((!MzCvP || MzCvP->GetInt() != 0) && GolaCasaKit(GetWorld(), FloorActors, this, CubeMesh, BaseMat)) { extern void GolaCasaOccupa(const FVector& P, float Yaw, float Larg, float Prof); GolaCasaOccupa(P, 0.f, S.X * 115.f, S.Y * 115.f); }   /* chiesa, torre, stalla: le file del borgo non ci entrano dentro */ }
		if (HM && !bMzProcFatto) {   // footprint casa 6x5 m, tempio 10x8, torre r 2.2
			const FVector Ref = bTemple ? (bChiesaVera ? FVector(8, 5, 0) : FVector(10, 8, 0)) :   /* la chiesa è modellata a misura vera */ bTower ? FVector(4.4f, 4.4f, 0) : FVector(6, 5, 0);
			const float k = FMath::Max(S.X / Ref.X, S.Y / Ref.Y); if (AActor* MzH = Prop(HM, P, FVector(k), FLinearColor(1,1,1,0))) { FRandomStream MzR(GetTypeHash(FIntPoint((int32)P.X, (int32)P.Y))); MzH->SetActorRotation(FRotator(MzR.FRandRange(-0.6f, 0.6f), MzR.FRandRange(-2.f, 2.f) + ((bTemple && bChiesaVera) ? 180.f : 0.f), MzR.FRandRange(-0.6f, 0.6f)));   /* (19 nov) la chiesa vera ha l'origine sul lato del portale e si allunga per 20 m: girata, il corpo va a sud fuori dalla piazza e il portale guarda la piazza */ MzH->SetActorScale3D(FVector(k) * FVector(1.f, 1.f, MzR.FRandRange(0.94f, 1.08f)));
				if (bTemple && bChiesaVera) if (UStaticMeshComponent* MzCc = MzH->FindComponentByClass<UStaticMeshComponent>()) {   /* (19 nov) la collisione della mesh della chiesa è specchiata rispetto alla parte visibile (muri invisibili in piazza): via, e al suo posto un blocco che ricalca la chiesa */
					MzCc->SetCollisionEnabled(ECollisionEnabled::NoCollision); FVector MzBo, MzBe; MzH->GetActorBounds(false, MzBo, MzBe);
					if (AActor* MzBl = Prop(CubeMesh, MzBo, MzBe * 2.f / 100.f * FVector(0.96f, 0.96f, 1.f), FLinearColor(1, 1, 1, 0), true)) { MzBl->SetActorHiddenInGame(true); MzBl->SetActorRotation(FRotator(0.f, MzH->GetActorRotation().Yaw - 180.f, 0.f)); } } }   /* (14 nov) imperfezioni */
		} else if (!bMzProcFatto) {
			Prop(CubeMesh, P + FVector(0,0,S.Z*50), S, Wall);
			Prop(CubeMesh, P + FVector(0,0,S.Z*100 + 40), FVector(S.X*1.1f, S.Y*1.1f, 0.8f), Roof);
		}
		AActor* Door = Prop(CubeMesh, P + FVector(0, -S.Y*50 - 10, 90), FVector(0.9f, 0.2f, 1.8f), FLinearColor(0.15f,0.1f,0.05f), false);
		if (HM) if (UStaticMeshComponent* C = Door->FindComponentByClass<UStaticMeshComponent>()) C->SetVisibility(false);
		const FString KS = Kind ? FString(Kind) : FString();
		const bool bEnterable = !KS.IsEmpty() && KS != TEXT("stable") && KS != TEXT("prigione");   // città grande: in quasi tutti gli edifici si entra
		if (Kind) Interactables.Add({Door, bEnterable ? TEXT("door:") + KS : KS, bEnterable ? FString(TEXT("Entra — ")) + Label : FString(Label)});
		if (bEnterable && HM && !MzVillageSpeciale) {   // (13 nov) una PORTA VERA dove prima c'era solo il segnaposto invisibile: legno fotografico 1,4 x 2,4 m sulla facciata
			const FVector DoorAt = P + FVector(0, -S.Y * 50 - 6, 0);
			if (UStaticMesh* DM = GolaMeshPH(TEXT("large_castle_door")) ? GolaMeshPH(TEXT("large_castle_door")) : LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Eidolon/Modelli/SM_Veyr_HouseDoor_Leaf/SM_Veyr_HouseDoor_Leaf.SM_Veyr_HouseDoor_Leaf"), nullptr, LOAD_NoWarn | LOAD_Quiet)) {   /* (18 dic) senza la porta Poly Haven, l'anta della casa di Veyr di Simone */
				const FBox Bd = DM->GetBoundingBox(); const FVector Ed = Bd.GetExtent(); const bool bSottileX = Ed.X < Ed.Y;   // la faccia larga della porta deve stare lungo X (facciata a -Y)
				const float Larg = FMath::Max(1.f, (float)(bSottileX ? Ed.Y : Ed.X)), Alt = FMath::Max(1.f, (float)Ed.Z);
				const FVector ScD(140.f / (2.f * Larg), 140.f / (2.f * Larg), 240.f / (2.f * Alt));
				if (AActor* Dv = Prop(DM, DoorAt, ScD, FLinearColor(1, 1, 1, 0), false)) { Dv->SetActorRotation(FRotator(0, bSottileX ? 90.f : 0.f, 0));
					const FVector Off = Dv->GetActorRotation().RotateVector(FVector(Bd.GetCenter().X * ScD.X, Bd.GetCenter().Y * ScD.Y, Bd.Min.Z * ScD.Z)); Dv->SetActorLocation(DoorAt - Off); } }
			else Prop(CubeMesh, DoorAt + FVector(0, 0, 120), FVector(1.4f, 0.12f, 2.4f), FLinearColor(0.2f, 0.12f, 0.06f), false); }
		if (bEnterable) {   // lanterna calda sopra ogni porta in cui si può entrare: si riconoscono da lontano
			MzLuceCitta(P + FVector(0, -S.Y*50 - 70, 260), 2600.f, FLinearColor(1.f, 0.72f, 0.38f), 520.f);
			Prop(CubeMesh, P + FVector(0, -S.Y*50 - 40, 255), FVector(0.12f, 0.12f, 0.18f), FLinearColor(1.f, 0.75f, 0.35f), false);
		}
	};
	// arredo della piazza: pozzo, bancarelle del mercato, lampioni, carro, staccionate
	if (UStaticMesh* M = Env(TEXT("Soglia_Pozzo"))) Prop(M, FVector(-500, -500, 0), FVector(1), FLinearColor(1,1,1,0));
	if (UStaticMesh* M = Env(TEXT("Soglia_Bancarella"))) for (int i = 0; i < 4; i++) Prop(M, FVector(-300 + i * 340, -1150, 0), FVector(1), FLinearColor(1,1,1,0))->SetActorRotation(FRotator(0, i % 2 ? 180 : 0, 0));
	if (UStaticMesh* M = Env(TEXT("Soglia_Lampione"))) for (int i = 0; i < 8; i++) Prop(M, FVector(FMath::Cos(i * PI / 4) * 900, -400 + FMath::Sin(i * PI / 4) * 900, 0), FVector(1), FLinearColor(1,1,1,0));
	if (UStaticMesh* M = Env(TEXT("Soglia_Carro"))) Prop(M, FVector(700, 600, 0), FVector(1), FLinearColor(1,1,1,0))->SetActorRotation(FRotator(0, 35, 0));
	// staccionata di legno attorno all'orlo della Gola (lascia libero il varco dell'argano, a sud)
	if (UStaticMesh* M = Env(TEXT("Soglia_Staccionata"))) for (int i = 0; i < 22; i++) { const float a = (i + 0.5f) / 22.f * 2 * PI; if (FMath::Abs(FMath::Sin(a) + 1.f) < 0.12f) continue; Prop(M, FVector(FMath::Cos(a) * 860, 1800 + FMath::Sin(a) * 860, 0), FVector(1), FLinearColor(1,1,1,0))->SetActorRotation(FRotator(0, FMath::RadiansToDegrees(a) + 90.f, 0)); }
	// dentro la vecchia staccionata tonda: il CAMPO D'ADDESTRAMENTO DELLA GENDARMERIA. Le reclute si scontrano a coppie con le spade di legno;
	// a est la caserma della Gendarmeria e il tiro con l'arco, a ovest la Scuola dei Discensori (chi vuole scendere nella Gola impara qui)
	{ const FVector Cg(0, 1800, 0); const FLinearColor Tal(1, 1, 1, 0);
	  auto Pz = [&](const TCHAR* N, const FVector& L, float Yaw, float Sc = 1.f) { if (UStaticMesh* M = Env(N)) { if (AActor* X = Prop(M, L, FVector(Sc), Tal)) X->SetActorRotation(FRotator(0, Yaw, 0)); return true; } return false; };
	  for (int32 d = 0; d < 6; d++) { const float a = d / 6.f * 2.f * PI; const FVector Pm = Cg + FVector(FMath::Cos(a) * 560.f, FMath::Sin(a) * 560.f, 0); const float Yw = FMath::RadiansToDegrees(a) + 180.f;
		if (!Pz(TEXT("Gend_Dummy"), Pm, Yw)) { Prop(CylMesh, Pm + FVector(0, 0, 90), FVector(0.35f, 0.35f, 1.8f), FLinearColor(0.5f, 0.38f, 0.22f)); Prop(SphereMesh, Pm + FVector(0, 0, 195), FVector(0.35f), FLinearColor(0.75f, 0.68f, 0.5f)); } }   // i manichini lungo la staccionata
	  if (!Pz(TEXT("Gend_WeaponStand"), Cg + FVector(-700, -250, 0), 90.f)) Prop(CubeMesh, Cg + FVector(-700, -250, 80), FVector(0.3f, 2.2f, 1.6f), FLinearColor(0.35f, 0.26f, 0.16f));   // le spade di legno
	  Pz(TEXT("Gend_WeaponStand"), Cg + FVector(-700, 250, 0), 90.f); Pz(TEXT("Gend_Bench"), Cg + FVector(0, -720, 0), 0.f); Pz(TEXT("Gend_Bucket_Wooden_1"), Cg + FVector(250, -700, 0), 0.f);
	  Pz(TEXT("Gend_Shield_Wooden"), Cg + FVector(-640, 520, 60), 60.f);
	  // la CASERMA DELLA GENDARMERIA, a est del campo: stendardi, torce, botti, casse, la tavola del rancio
	  const FVector Gd(2900, 1800, 0);
	  House(Gd, FVector(8, 6, 3.8f), TEXT("gendarmeria"), TEXT("Gendarmeria di Soglia — qui si addestrano le guardie e si forma l'esercito del Concilio"), FLinearColor(0.38f, 0.36f, 0.4f));
	  for (int32 t = -1; t <= 1; t += 2) { Pz(TEXT("Gend_Banner_1"), Gd + FVector(t * 300, -340, 0), 0.f); Pz(TEXT("Gend_Torch_Metal"), Gd + FVector(t * 150, -310, 230), 180.f); }
	  for (int32 k = 0; k < 3; k++) Pz(TEXT("Gend_Barrel"), Gd + FVector(-520 + k * 80, -420 - (k % 2) * 70, 0), k * 40.f);
	  Pz(TEXT("Gend_Crate_Wooden"), Gd + FVector(480, -430, 0), 15.f); Pz(TEXT("Gend_Crate_Wooden"), Gd + FVector(480, -430, 93), 50.f); Pz(TEXT("Gend_Chest_Wood"), Gd + FVector(560, -560, 0), -20.f);
	  Pz(TEXT("Gend_Table_Large"), Gd + FVector(0, -700, 0), 0.f); for (int32 k = 0; k < 4; k++) Pz(TEXT("Gend_Stool"), Gd + FVector(-110 + k * 75, -770 + (k % 2) * 150, 0), k * 30.f);
	  // il TIRO CON L'ARCO: una corsia tra la caserma e l'orlo, i bersagli in fondo, la linea di tiro segnata a terra
	  const FVector Ta(1900, 3700, 0);
	  for (int32 b = 0; b < 4; b++) { const FVector Bp = Ta + FVector(-300 + b * 200, 0, 0);
		Prop(CylMesh, Bp + FVector(0, 0, 140), FVector(1.0f, 1.0f, 0.1f), FLinearColor(0.85f, 0.8f, 0.6f))->SetActorRotation(FRotator(90, 0, 0));
		Prop(CylMesh, Bp + FVector(0, -6, 140), FVector(0.6f, 0.6f, 0.1f), FLinearColor(0.75f, 0.15f, 0.12f))->SetActorRotation(FRotator(90, 0, 0));
		Prop(CylMesh, Bp + FVector(0, -12, 140), FVector(0.22f, 0.22f, 0.1f), FLinearColor(0.95f, 0.8f, 0.2f))->SetActorRotation(FRotator(90, 0, 0));
		Prop(CylMesh, Bp + FVector(0, 30, 70), FVector(0.12f, 0.12f, 1.4f), FLinearColor(0.4f, 0.3f, 0.2f)); }
	  Prop(CubeMesh, Ta + FVector(0, -1100, -48), FVector(9.f, 0.12f, 0.03f), FLinearColor(0.85f, 0.82f, 0.75f), false);   // la linea di tiro
	  Pz(TEXT("Gend_Peg_Rack"), Ta + FVector(-600, -1150, 120), 0.f); Pz(TEXT("Gend_Barrel"), Ta + FVector(600, -1150, 0), 0.f);
	  if (AActor* Cart = Prop(CubeMesh, Ta + FVector(-700, -1000, 120), FVector(1.4f, 0.15f, 0.8f), FLinearColor(0.4f, 0.3f, 0.2f)))
		Interactables.Add({ Cart, TEXT("luogo:servizio"), TEXT("Tiro con l'arco della Gendarmeria — gli arcieri si esercitano ogni mattina") });
	  if (AActor* Cart = Prop(CubeMesh, Cg + FVector(0, -1000, 120), FVector(1.6f, 0.15f, 0.9f), FLinearColor(0.4f, 0.3f, 0.2f)))
		Interactables.Add({ Cart, TEXT("luogo:servizio"), TEXT("Campo d'addestramento della Gendarmeria — le reclute di Dorn e gli allievi della Scuola dei Discensori si scontrano con le spade di legno: i gendarmi insegnano a combattere a chi deve scendere nella Gola") });
	  // la SCUOLA DEI DISCENSORI, a ovest del campo: corde, carrucole, una parete per imparare a calarsi
	  const FVector Sd(-2900, 1800, 0);
	  House(Sd, FVector(8, 6, 3.4f), TEXT("scuola_discensori"), TEXT("Scuola dei Discensori — qui si impara a calarsi nella Gola; a combattere lo insegnano i gendarmi, nel campo accanto"), FLinearColor(0.42f, 0.36f, 0.3f));
	  Prop(CubeMesh, Sd + FVector(0, 900, 300), FVector(4.f, 0.4f, 6.f), FLinearColor(0.35f, 0.32f, 0.3f));                // la parete da arrampicata
	  for (int32 c = 0; c < 3; c++) Prop(CylMesh, Sd + FVector(-120 + c * 120, 860, 300), FVector(0.04f, 0.04f, 6.f), FLinearColor(0.7f, 0.6f, 0.4f), false);   // le corde
	  Prop(CubeMesh, Sd + FVector(0, 880, 610), FVector(4.4f, 1.2f, 0.2f), FLinearColor(0.4f, 0.3f, 0.2f));                // la trave con le carrucole
	  Pz(TEXT("Gend_Crate_Wooden"), Sd + FVector(420, -420, 0), 10.f); Pz(TEXT("Gend_Bench"), Sd + FVector(0, -700, 0), 0.f); Pz(TEXT("Gend_Torch_Metal"), Sd + FVector(-200, -310, 230), 180.f); Pz(TEXT("Gend_Torch_Metal"), Sd + FVector(200, -310, 230), 180.f); }
	House(FVector(-1200, 200, 0), FVector(7, 5, 3.2f), TEXT("guild"), TEXT("Gilda dei Discensori"), FLinearColor(0.35f,0.3f,0.28f));
	House(FVector( 1200, 200, 0), FVector(6, 5, 2.8f), TEXT("smith"), TEXT("Fucina di Brannock"), FLinearColor(0.3f,0.28f,0.3f));
	House(FVector(-1200, -900, 0), FVector(5, 4, 2.6f), TEXT("shop"), TEXT("Erborista — Erbe amare"), FLinearColor(0.3f,0.4f,0.25f));
	House(FVector( 1200, -900, 0), FVector(5, 4, 2.6f), TEXT("inn"), TEXT("Locanda del Gradino"), FLinearColor(0.45f,0.35f,0.2f));
	House(FVector(0, -1900, 0), FVector(8, 5, 4.0f), TEXT("temple"), TEXT("Chiesa della Fiamma Vigile"), FLinearColor(0.75f,0.72f,0.65f));
	House(FVector(-2200, -200, 0), FVector(4, 4, 2.2f), TEXT("stable"), TEXT("Stalla — compra una cavalcatura"), Wood);
	House(FVector( 2200, -1500, 0), FVector(4, 3, 2.0f), TEXT("casa_sela"), TEXT("Quartiere degli esuli — baracca di Sela e Tam"), FLinearColor(0.25f,0.3f,0.35f));
	House(FVector( 2200, -600, 0), FVector(4, 3, 2.0f), TEXT("casa_ghorza"), TEXT("Quartiere degli esuli — casa di Ghorza"), FLinearColor(0.3f,0.25f,0.2f));
	// fuoco del bivacco cittadino
	{ UStaticMesh* FalM = Env(TEXT("Falo_Bivacco")); AActor* Fire = FalM ? Prop(FalM, FVector(0, -400, 0), FVector(1.f), FLinearColor(1, 1, 1, 0)) : Prop(CylMesh, FVector(0, -400, 10), FVector(1.2f, 1.2f, 0.25f), FLinearColor(1.f,0.5f,0.1f)); GolaFiammeFalo(Fire); Interactables.Add({Fire, TEXT("fire"), TEXT("Falò — Riposa e salva")}); }
	// figure degli NPC (secondo la routine del giorno) e guardie della Vigilanza
	BuildCityDistricts(House); BuildCrowd(); BuildTombini();
	if (CityChaos >= 2 && !Flags.Contains(TEXT("rivolta_vista"))) { Flags.Add(TEXT("rivolta_vista")); FTimerHandle Tr; GetWorldTimerManager().SetTimer(Tr, [this]() { Msg(TEXT("Soglia brucia. I bassifondi sono insorti: il Re Ardovan è stato appeso alle porte del castello, la regina Ysmera è prigioniera del Re dei Banditi. Per le strade comandano loro.")); }, 2.5f, false); }
	if (!Flags.Contains(TEXT("mira_cucina_fatta")) && !FParse::Param(FCommandLine::Get(), TEXT("collaudo"))) Flags.Add(TEXT("visita_casa_dovuta"));   // a inizio gioco: prima passa da casa
	// e poi a ogni traguardo di progresso (ogni 5 piani nuovi raggiunti): quando risali, la famiglia ti aspetta a cena
	if (DeepestFloor >= VisitaGiorno && FamPath != 2 && !Flags.Contains(TEXT("visita_casa_dovuta")) && !FParse::Param(FCommandLine::Get(), TEXT("collaudo"))) { Flags.Add(TEXT("visita_casa_dovuta"));
		FTimerHandle Tv; GetWorldTimerManager().SetTimer(Tv, [this]() { Msg(TEXT("La mamma ha mandato a dire: «Stasera vieni a cena. Non si discute.» Passa da casa prima di tornare nella Gola.")); }, 2.f, false); }   // la città grande attorno alla piazza
	NpcActors.Empty(); BuildNpcFigures(); UpdateNpcFigures(); BuildCitizens();
	// Erranti per strada: crescono col Grigiore della città
	{ const int32 NErranti = World.ErrantiInCitta;
	  for (int i = 0; i < NErranti; i++) if (UStaticMesh* SM = GolaMesh(TEXT("Errante_Citta"))) Prop(SM, FVector(FMath::FRandRange(-2000.f, 2000.f), FMath::FRandRange(-1700.f, 300.f), 0), FVector(1.f), FLinearColor(0.4f,0.4f,0.42f), false)->SetActorRotation(FRotator(0, FMath::FRandRange(0.f, 360.f), 0)); }
	// prigione (torre della Vigilanza) e specchio del creatore
	House(FVector(-2200, 1000, 0), FVector(3, 3, 3.5f), TEXT("prigione"), TEXT("Torre della Vigilanza"), FLinearColor(0.3f,0.3f,0.32f));
	{ // specchio: cornice di legno scuro + lastra chiara (il modello del bioma del Sole era enorme e copriva la piazza)
	  if (AStaticMeshActor* MzCorniceSpecchio = Cast<AStaticMeshActor>(Prop(CubeMesh, FVector(600, -300, 100), FVector(0.14f, 1.3f, 2.0f), FLinearColor(0.18f, 0.11f, 0.06f))))
	  {
	      // Stesso legno delle travi di Cenere. Se manca, resta la tinta di Prop.
	      if (UMaterialInterface* MzLegnoSpecchio = GcmPBR(MzCorniceSpecchio, TEXT("medieval_wood"), 145.f, FLinearColor(.55f,.39f,.28f)))
	      {
	          MzCorniceSpecchio->GetStaticMeshComponent()->SetMaterial(0, MzLegnoSpecchio);
	      }
	  }
	  AActor* Mirror = Prop(CubeMesh, FVector(594, -300, 100), FVector(0.06f, 1.1f, 1.8f), FLinearColor(0.022f, 0.024f, 0.028f));
	  // Cristallo argentato solo sulla lastra. Il materiale dedicato evita la pietra automatica di TexMatFor.
	  if (UStaticMeshComponent* MzLastraSpecchio = Mirror ? Mirror->FindComponentByClass<UStaticMeshComponent>() : nullptr)
	  {
	      if (UMaterialInstanceDynamic* MzVetroSpecchio = SkinMID(MzLastraSpecchio, BaseMat, TEXT("Cristallo"), FLinearColor(0.36f, 0.44f, 0.50f), 0.45f))
	      {
	          MzVetroSpecchio->SetScalarParameterValue(TEXT("Spec"), 0.70f);
	          MzLastraSpecchio->SetMaterial(0, MzVetroSpecchio);
	      }
	  }
	  Interactables.Add({Mirror, TEXT("specchio"), TEXT("Specchio — Cambia aspetto")}); }
	MzLuceCitta(FVector(0,-400,160), 6000.f, FLinearColor(1.f,0.6f,0.25f));
	// mura e torri
	/* (13 nov) mura con QUATTRO PORTE: prima erano quattro muri pieni e dalla piazza non si usciva (Brendon: "dalla Gilda alla Gola a piedi non ci arrivi"). Varco di 9 m al centro di ogni lato, con due pilastri */
	/* (21 nov) mura interne TOLTE: la piazza stava chiusa in quattro muri di pietra alti 3 m in mezzo alla citta (che ha le sue mura a 195 m). Brendon: "un muro di sassi", "non riesco a uscire dal villaggio"; la prova a piedi restava incastrata 150 s davanti al muro nord, che nascondeva anche la Gola. Restano le quattro torri d angolo. gola.MuraInterne 1 = di nuovo su. */
	static IConsoleVariable* MzCvMi = IConsoleManager::Get().RegisterConsoleVariable(TEXT("gola.MuraInterne"), 0, TEXT("1 = le vecchie mura attorno alla piazza"), ECVF_Default);
	if (MzCvMi->GetInt() != 0) for (int i = -1; i <= 1; i += 2) for (int Sg = -1; Sg <= 1; Sg += 2) { const float Cm = Sg * 1725.f;
		Tri(Prop(CubeMesh, FVector(i * 2950, Cm, 150), FVector(1, 25.5f, 3), Stone), TEXT("Pietra_Soglia"), 1.f, FLinearColor(1.1f, 1.05f, 1.f)); Tri(Prop(CubeMesh, FVector(Cm, i * 2950, 150), FVector(25.5f, 1, 3), Stone), TEXT("Pietra_Soglia"), 1.f, FLinearColor(1.1f, 1.05f, 1.f));
		Prop(CylMesh, FVector(i * 2950, Sg * 500.f, 230), FVector(1.6f, 1.6f, 4.6f), Stone); Prop(CylMesh, FVector(Sg * 500.f, i * 2950, 230), FVector(1.6f, 1.6f, 4.6f), Stone); }
	TArray<AActor*> MzTorriCenere, MzLampioniCenere;
	for (int x = -1; x <= 1; x += 2) for (int y = -1; y <= 1; y += 2)
	{
		if (STorre) Prop(STorre, FVector(x*2950, y*2950, 0), FVector(0.75f), FLinearColor(1,1,1,0));
		else MzTorriCenere.Add(Prop(CylMesh, FVector(x*2950, y*2950, 300), FVector(2.4f, 2.4f, 6), Stone));
	}
	// casse e barili fisici (Skyrim grab)
	{ UStaticMesh* CasM = Env(TEXT("Cassa_Piccola"));
	  for (int i = 0; i < 14; i++) { const FVector CL(FMath::FRandRange(-1800.f, 1800.f), FMath::FRandRange(-1700.f, 600.f), 60); if (FVector::Dist2D(CL, FVector(0, -300, 0)) < 500.f) continue;   // niente casse sul punto di partenza
		Prop(CasM ? CasM : CubeMesh, CL, CasM ? FVector(1.f) : FVector(0.6f), CasM ? FLinearColor(1, 1, 1, 0) : Wood, true, true, TEXT("prop")); } }
	// lampioni
	for (int i = 0; i < 8; i++) { const FVector P(FMath::Cos(i * PI / 4) * 900, -400 + FMath::Sin(i * PI / 4) * 900, 0); if (!Env(TEXT("Soglia_Lampione"))) MzLampioniCenere.Add(Prop(CylMesh, P + FVector(0,0,150), FVector(0.15f, 0.15f, 3), Stone)); MzLuceCitta(P + FVector(0,0,320), 1800.f, FLinearColor(1.f,0.75f,0.4f)); }
	{ // (14 nov) a città COSTRUITA: terreno a conca con le montagne attorno (GolaTerreno.cpp), tutto appoggiato sul terreno, materiali fotografici sulle case
	  extern void GolaTerrenoApplica(UWorld* W, TArray<AActor*>& FloorActors, UStaticMesh* Cubo); extern float GolaTerrenoAltezza(float X, float Y);
	  extern void GolaCittaMateriali(TArray<AActor*>& FloorActors, UObject* Outer);
	  GolaTerrenoApplica(GetWorld(), FloorActors, CubeMesh); GolaCittaMateriali(FloorActors, this);
	  if (!MzLampioniCenere.IsEmpty() || !MzTorriCenere.IsEmpty())
	  {
	      extern void GolaPiazzaCenere(AActor*, UStaticMesh*, UStaticMesh*, const TArray<AActor*>&, const TArray<AActor*>&);
	      if (AActor* MzDettagli = GetWorld()->SpawnActor<AActor>())
	      {
	          FloorActors.Add(MzDettagli);
	          GolaPiazzaCenere(MzDettagli, CubeMesh, CylMesh, MzLampioniCenere, MzTorriCenere);
	      }
	  }
	  for (TPair<FString, FVector>& Dp : CityDoors) Dp.Value.Z += GolaTerrenoAltezza(Dp.Value.X, Dp.Value.Y);
	  for (FVector& Hp : CityHomes) Hp.Z += GolaTerrenoAltezza(Hp.X, Hp.Y); }
if (FParse::Param(FCommandLine::Get(), TEXT("diagpiazza"))) {   /* (19 nov) diagnosi del soffitto sopra la piazza: cosa c'è attorno al falò e a che quota rispetto al terreno */		extern float GolaTerrenoAltezza(float X, float Y); UE_LOG(LogTemp, Warning, TEXT("[PIAZZA] terreno al falò %.0f, al centro %.0f"), GolaTerrenoAltezza(0.f, -400.f), GolaTerrenoAltezza(0.f, 0.f));
		for (TActorIterator<AStaticMeshActor> Mc(GetWorld()); Mc; ++Mc) { const UStaticMeshComponent* C2 = Mc->GetStaticMeshComponent(); if (!C2 || !C2->GetStaticMesh() || !C2->GetStaticMesh()->GetName().Contains(TEXT("Chiesa"))) continue; FVector O2, E2; Mc->GetActorBounds(false, O2, E2);
			UE_LOG(LogTemp, Warning, TEXT("[PIAZZA] CHIESA %s pos %s rot %s scala %s, ingombro x %.0f..%.0f y %.0f..%.0f"), *Mc->GetName(), *Mc->GetActorLocation().ToCompactString(), *Mc->GetActorRotation().ToCompactString(), *Mc->GetActorScale3D().ToCompactString(), O2.X - E2.X, O2.X + E2.X, O2.Y - E2.Y, O2.Y + E2.Y); }		for (TActorIterator<AActor> It(GetWorld()); It; ++It) { const FVector L2 = It->GetActorLocation(); if (FVector::Dist2D(L2, FVector(0, -400, 0)) > 1500.f) continue; FVector O, E; It->GetActorBounds(false, O, E); if (E.GetMax() < 20.f) continue;			const UStaticMeshComponent* Sm = It->FindComponentByClass<UStaticMeshComponent>(); UE_LOG(LogTemp, Warning, TEXT("[PIAZZA] %s (%s) a %s, scatola z %.0f..%.0f, terreno %.0f, in FloorActors %d, nascosto %d"), *It->GetName(), Sm && Sm->GetStaticMesh() ? *Sm->GetStaticMesh()->GetName() : TEXT("-"), *L2.ToCompactString(), O.Z - E.Z, O.Z + E.Z, GolaTerrenoAltezza(L2.X, L2.Y), FloorActors.Contains(*It) ? 1 : 0, It->IsHidden() ? 1 : 0); } }		{ const FVector MzO(0.f, -200.f, GolaTerrenoAltezza(0.f, -200.f) + 180.f); for (int32 MzP : { 20, 45, 80 }) for (int32 MzY = 0; MzY < 360; MzY += 45) { FHitResult MzH; const FVector MzD = FRotator((float)MzP, (float)MzY, 0.f).Vector();			if (GetWorld()->LineTraceSingleByChannel(MzH, MzO, MzO + MzD * 6000.f, ECC_Visibility) && MzH.GetActor()) { const UStaticMeshComponent* MzSm = Cast<UStaticMeshComponent>(MzH.GetComponent()); UE_LOG(LogTemp, Warning, TEXT("[PIAZZA] su %d/%d: %s (%s) a %.0f cm, punto %s"), MzP, MzY, *MzH.GetActor()->GetName(), MzSm && MzSm->GetStaticMesh() ? *MzSm->GetStaticMesh()->GetName() : *MzH.GetComponent()->GetClass()->GetName(), MzH.Distance, *MzH.ImpactPoint.ToCompactString()); } } }		for (const float MzYy : { -500.f, -900.f, -1500.f }) for (const ECollisionChannel MzCh : { ECC_Visibility, ECC_Pawn }) { const FVector MzA(0.f, MzYy, GolaTerrenoAltezza(0.f, MzYy) + 3000.f); FHitResult MzH2;			if (GetWorld()->LineTraceSingleByChannel(MzH2, MzA, MzA - FVector(0, 0, 3200.f), MzCh) && MzH2.GetComponent()) UE_LOG(LogTemp, Warning, TEXT("[PIAZZA] giu y=%.0f canale %d: %s.%s z %.0f (terreno %.0f)"), MzYy, (int32)MzCh, *MzH2.GetActor()->GetName(), *MzH2.GetComponent()->GetName(), MzH2.ImpactPoint.Z, GolaTerrenoAltezza(0.f, MzYy)); }
}

static bool GArrivoCorde = false;   /* (22 nov) risalito con la corda dal piano 1: si arriva alla balza delle corde (GolaMolo.cpp) */
extern bool GolaNerysUsa(AGolaGameMode* GM, const FString& K, AGolaCharacter* P);
extern bool GolaNerysScelta(AGolaGameMode* GM, int32 Idx);
extern void GolaYsmeraCrea(AGolaGameMode* GM);
extern bool GolaYsmeraUsa(AGolaGameMode* GM, const FString& K, AGolaCharacter* P);

// La quota logica può trovarsi sotto le assi o tra due triangoli del rilievo.
// La prima superficie che sostiene la capsula determina il centro di arrivo.
static bool GolaAppoggioArrivo(AGolaCharacter* MzP, const FVector& MzPiede, bool bMzBalza, FVector& MzCentro)
{
    UWorld* MzMondo = MzP->GetWorld();
    float MzRaggio, MzMeta;
    MzP->GetCapsuleComponent()->GetScaledCapsuleSize(MzRaggio, MzMeta);
    const FCollisionShape MzForma = FCollisionShape::MakeCapsule(MzRaggio, MzMeta);
    FCollisionQueryParams MzFiltro;
    MzFiltro.AddIgnoredActor(MzP);
    // Al molo il piano delle assi è comune a tutta la balza, più alto del terreno.
    // Nei corridoi il punto iniziale deve restare sotto il soffitto.
    const FVector MzBase = MzPiede + FVector::UpVector * MzMeta;
    const FVector MzSopra = MzBase + FVector::UpVector * (bMzBalza ? 360. : 75.);
    FHitResult MzSuolo;
    if (!MzMondo->SweepSingleByChannel(MzSuolo, MzSopra, MzBase - FVector::UpVector * 55.,
        FQuat::Identity, ECC_Pawn, MzForma, MzFiltro) || MzSuolo.bStartPenetrating ||
        !MzP->GetCharacterMovement()->IsWalkable(MzSuolo) || Cast<APawn>(MzSuolo.GetActor())) return false;
    // Evita il fianco di una pedana e gli oggetti alti, compreso il segno della Pietra.
    if (FVector::Dist2D(MzSuolo.ImpactPoint, MzPiede) >= MzRaggio * 0.85f ||
        (!bMzBalza && MzSuolo.ImpactPoint.Z - MzPiede.Z > MzP->GetCharacterMovement()->MaxStepHeight)) return false;
    const FVector MzProva = MzSuolo.Location + FVector::UpVector * 2.;
    if (MzMondo->OverlapBlockingTestByChannel(MzProva, FQuat::Identity, ECC_Pawn, MzForma, MzFiltro)) return false;
    MzCentro = MzProva;
    return true;
}

void AGolaGameMode::EnterCity() {
	bArrivoVerificato = false;
	TracciaDa = 0; BoccaDescent = 0.f;
	bRimescolaVaganti = true;   /* (13 nov) al prossimo ingresso nel dungeon i padroni vaganti cambiano piano */
	if (InInterior()) ExitInterior();
	ClearFloor(); CurrentFloor = 0; TimeOnFloor = 0; GolaTam::Aggiorna(this); BuildCity();
    if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)))
    {
        extern FVector GolaCordeArrivo();
        const FVector MzMeta = GArrivoCorde ? GolaCordeArrivo() : FVector(0, -200, 120.f + GolaTerrenoAltezza(0.f, -200.f));
        FVector MzCentro = MzMeta;
        bool bMzAppoggio = false;
        for (double MzScarto : {0., 80., -80.})
        {
            FVector MzPiede = MzMeta + FVector(0, MzScarto, 0);
            MzPiede.Z = GolaTerrenoAltezza(MzPiede.X, MzPiede.Y);
            if (GolaAppoggioArrivo(P, MzPiede, GArrivoCorde, MzCentro)) { bMzAppoggio = true; break; }
        }
        if (!bMzAppoggio) UE_LOG(LogTemp, Warning, TEXT("[ARRIVO] appoggio non verificato in citta, corde=%d"), int32(GArrivoCorde));
        bArrivoVerificato = P->SetActorLocation(MzCentro) && bMzAppoggio;
        if (GArrivoCorde)
        {
            if (APlayerController* MzPc = Cast<APlayerController>(P->GetController())) MzPc->SetControlRotation(FRotator(-10.f, 0.f, 0.f));
            GArrivoCorde = false;
            Msg(TEXT("Mani callose ti tirano oltre l'orlo. «Ancora uno vivo!» grida un calatore, e suona la campana."));
        }
        CheckRank(P);
    }
	ShowArea(TEXT("SOGLIA"), TEXT("la città sull'orlo della Gola")); SettaCitta(); BassifondiCostruisci(); RitiCostruisci(); GolaIndiziPiano(this);   // tossici di cenere, Lenzo, ospedale e carri medici; l'altare del prete e il pentacolo del Mercato Nero
	if (RitoVitaSalvata > 0.f) if (AGolaCharacter* Pr = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) { Pr->MaxHP = RitoVitaSalvata; RitoVitaSalvata = 0.f; }
	StartAmbient(TEXT("Soglia"), nullptr);
	GolaMood(GetWorld(), 0);
	GolaYsmeraCrea(this);
	GolaMisuraMemoria(TEXT("citta"), 0, FloorActors.Num());
}


// ---------------- Audio d'ambiente ----------------
void AGolaGameMode::StartAmbient(const FString& Kit, const FVector* BraceLoc) {
	if (IsValid(Ambient)) { Ambient->FadeOut(1.5f, 0.f); } Ambient = nullptr;
	if (IsValid(AmbientBrace)) { AmbientBrace->FadeOut(1.f, 0.f); } AmbientBrace = nullptr;
	if (USoundBase* S = GolaSound(TEXT("Amb_") + Kit)) { const float AV = 0.55f * FGolaOpt::Get().Ambiente; Ambient = UGameplayStatics::SpawnSound2D(this, S, AV); if (Ambient) Ambient->FadeIn(2.5f, AV); }
	if (BraceLoc) { if (USoundBase* S = GolaSound(TEXT("Amb_Brace"))) AmbientBrace = UGameplayStatics::SpawnSoundAtLocation(this, S, *BraceLoc, FRotator::ZeroRotator, FGolaOpt::Get().Ambiente, 1.f, 0.f, GolaAttenuation()); }
}


// ---------------- Dungeon floor ----------------
FIntPoint AGolaGameMode::RandomWalkable() const { for (int i = 0; i < 500; i++) { FIntPoint T(FMath::RandRange(1, MapN-2), FMath::RandRange(1, MapN-2)); if (Walk(T)) return T; } return FIntPoint(MapN/2, MapN/2); }

// ============================================================================
//  GENERAZIONE PIANI — SEMPRE DIVERSI, MA DENTRO UN RANGE FISSO E CON GLI ELEMENTI BASE
//  Range: griglia 64x64 tile (Tile=260 cm), 12..17 stanze (+1 ogni 4 piani), stanze 5..12 tile.
//  Elementi base presenti su OGNI piano:
//    - PORTA D'INGRESSO (StairsUp: da dove arrivi; sui piani 1 e x5 è la Pietra del Ritorno)
//    - PORTA D'USCITA (StairsDown: scale -> piano dopo; nei piani >= BoccaStart è La Bocca con l'argano)
//    - portatore della Chiave del Piano (cassa-chiave al 50%, altrimenti addosso a un mob)
//    - forzieri piccoli + casse grandi (logica Dark Cloud)
//    - torce, mob secondo lo SPAWN RATE DEL PIANO (costante), bivacco ogni 5 piani, fonte benedetta ogni 3
//    - stanza del boss SOLO sui piani x10 (sempre presente, anche se il boss è a spasso: allora è vuota)
//  Tutto il resto (posizioni, forma, corridoi, loot) cambia ad ogni ingresso.
// ============================================================================
// KHR_lights_punctual delle dieci varianti A, riferimento anche per lo sfarfallio.
static constexpr float GolaCandeleCenere = 45.f;

void AGolaGameMode::BuildFloorGeometry(int32 F) {
	GolaStanzeAzzera(); { static const float MzAmp[10] = { 0.f, 260.f, 190.f, 380.f, 230.f, 330.f, 210.f, 250.f, 300.f, 260.f }; GolaRilievoImposta((F >= 11 && F != 69 && F <= 100) ? MzAmp[FMath::Clamp((F - 1) / 10, 0, 9)] : 0.f, F, MapN * Tile * 0.5f + Tile); }   /* (14 nov) rilievo del piano */ Map.Init(0, MapN * MapN); Seen.Init(0, MapN * MapN); VoidMap.Init(0, MapN * MapN); PitC = FIntPoint(MapN / 2, MapN / 2); PitR = 0;
	const bool bLairFloor = (F % 10 == 0);   // solo i boss hanno la tana; i miniboss (5,15,25...) vagano liberi
	// FORMA PER BIOMA (Brendon, 8 nov): ogni blocco di 10 piani ha le sue regole. Raggio del baratro (frazione del lato), aree (raggio min/max),
	// stanze laterali in più o in meno, ponti sul vuoto, colore del fondo. Il dungeon resta procedurale e diverso a ogni discesa.
	struct FBiomaForma { float PitR; int32 ZMin, ZMax, Stanze, Ponti; FLinearColor Fondo; };
	static const FBiomaForma GForme[10] = {
		{ 0.12f, 10, 14, 14, 1, FLinearColor(0.75f, 0.72f, 0.65f) },   // Cripte di Sale: labirinto di cripte e nicchie, aree piccole
		{ 0.13f, 15, 21, -10, 2, FLinearColor(0.3f, 0.6f, 0.2f) },     // Bosco Rovesciato: grandi caverne organiche
		{ 0.18f, 12, 17, 0, 4, FLinearColor(0.15f, 0.35f, 0.75f) },    // Lago degli Annegati: un lago al centro, tanti ponti
		{ 0.16f, 13, 18, 0, 2, FLinearColor(1.f, 0.4f, 0.08f) },       // Caldera Bianca: il baratro brilla di lava
		{ 0.18f, 12, 17, 0, 3, FLinearColor(0.1f, 0.55f, 0.6f) },      // Mare Sepolto
		{ 0.13f, 13, 19, 4, 2, FLinearColor(0.5f, 0.5f, 0.45f) },      // Pietra che Respira
		{ 0.15f, 12, 18, 0, 2, FLinearColor(1.f, 0.85f, 0.3f) },       // Sole Nero
		{ 0.14f, 12, 18, 6, 3, FLinearColor(0.7f, 0.6f, 0.4f) },       // Tempo Rotto
		{ 0.14f, 15, 21, -6, 2, FLinearColor(0.8f, 0.1f, 0.12f) },     // Ventre
		{ 0.2f, 12, 17, 0, 1, FLinearColor(0.05f, 0.02f, 0.05f) } };   // la Bocca
	const FBiomaForma& BF = GForme[FMath::Clamp((F - 1) / 10, 0, 9)];
	const bool bAnello = F != 69;   // il Velluto resta com'è (salottini e reception)
	// (8 nov, sera) Brendon: "la Gola non è il cerchio in mezzo, tutta la mappa è la Gola". Il piano è un GRANDE CERCHIO (le pareti del pozzo
	// tutt'attorno), niente buco nero al centro: qua e là AFFACCI e crepacci da cui si vede il baratro sotto.
	const int32 PitRT = 0; (void)BF.PitR;
	const float RaggioGola = MapN * 0.5f - 3.f;   // oltre: la parete del pozzo
	auto NelCerchio = [&](int32 x, int32 y, float Margine) { return FMath::Square(x - MapN / 2) + FMath::Square(y - MapN / 2) <= FMath::Square(RaggioGola - Margine); };
	// GENERATORE (mappe 6 volte più grandi, più varie): sale di forme diverse, caverne, grandi saloni con colonnati, corridoi larghi e tortuosi, anelli.
	TArray<FIntRect> Rooms; const int32 NRooms = FMath::Max(10, 26 + FMath::RandRange(0, 10) + F / 3 + BF.Stanze);   // stanze laterali (nicchie) oltre alle AREE, più o meno secondo il bioma
	auto GenIn = [&](int32 x, int32 y) { return x > 0 && y > 0 && x < MapN - 1 && y < MapN - 1; };
	auto GenSet = [&](int32 x, int32 y, uint8 V = 1) { if (GenIn(x, y)) Map[y * MapN + x] = V; };
	auto Carve = [&](FIntRect R) { for (int y = R.Min.Y; y < R.Max.Y; y++) for (int x = R.Min.X; x < R.Max.X; x++) GenSet(x, y); };
	auto GenCentro = [](const FIntRect& R) { return R.Min + (R.Max - R.Min) / 2; };
	// corridoio: largo 1..3, a volte tortuoso (passo a caso che punta verso la meta)
	auto GenCorr = [&](FIntPoint A, FIntPoint B) { const int32 Lw = FMath::RandRange(0, 9) < 6 ? 1 : FMath::RandRange(2, 3); const bool bTort = FMath::FRand() < 0.35f;
		auto GenPen = [&](int32 x, int32 y) { for (int32 a = 0; a < Lw; a++) for (int32 b = 0; b < Lw; b++) GenSet(x + a, y + b); };
		if (!bTort) { for (int x = FMath::Min(A.X, B.X); x <= FMath::Max(A.X, B.X); x++) GenPen(x, A.Y); for (int y = FMath::Min(A.Y, B.Y); y <= FMath::Max(A.Y, B.Y); y++) GenPen(B.X, y); return; }
		FIntPoint GC = A; for (int32 n = 0; n < 4000 && GC != B; n++) { GenPen(GC.X, GC.Y); if (FMath::FRand() < 0.7f) { if (GC.X != B.X && (FMath::RandBool() || GC.Y == B.Y)) GC.X += GC.X < B.X ? 1 : -1; else if (GC.Y != B.Y) GC.Y += GC.Y < B.Y ? 1 : -1; }
			else { GC.X = FMath::Clamp(GC.X + FMath::RandRange(-1, 1), 1, MapN - 2); GC.Y = FMath::Clamp(GC.Y + FMath::RandRange(-1, 1), 1, MapN - 2); } } GenPen(B.X, B.Y); };
	// AREE STILE MONSTER HUNTER: 10-14 grandi zone naturali numerate (area 1 = accampamento, la più lontana = nido), collegate da passaggi naturali.
	ZoneMap.Init(0, MapN * MapN); ZoneRects.Empty();
	extern bool GolaSezioniPiano(TArray<uint8>&, TArray<uint8>&, TArray<FIntRect>&, TArray<FIntRect>&, int32, int32);   /* (22 nov) il dungeon a sezioni fatte a mano (GolaSezioni.cpp): per ora le Cripte di Sale */
	const bool bMzSezioni = F >= 1 && F <= 100 && F != 69 && !FParse::Param(FCommandLine::Get(), TEXT("nosezioni")) && GolaSezioniPiano(Map, ZoneMap, Rooms, ZoneRects, MapN, F);
	if (!bMzSezioni) { extern void GolaSezioniAzzera(); GolaSezioniAzzera(); }
	bool bMzLava = false;   /* (23 nov) Caldera: le caselle di lava "l" diventano vuoto (niente muro, bordo invisibile che blocca), il disco di lava di GolaAcqua.cpp le riempie */
	if (bMzSezioni && F >= 31 && F <= 40) { extern const TArray<FVector2D>* GolaSezioniPunti(TCHAR C); if (const TArray<FVector2D>* MzLp = GolaSezioniPunti(TEXT('l')))
		for (const FVector2D& Q : *MzLp) { const int32 x = FMath::RoundToInt(Q.X / 260.f) + MapN / 2, y = FMath::RoundToInt(Q.Y / 260.f) + MapN / 2; if (x > 0 && y > 0 && x < MapN - 1 && y < MapN - 1 && Map[y * MapN + x] == 0) { VoidMap[y * MapN + x] = 1; bMzLava = true; } } }
	if (!bMzSezioni) { const int32 NZ = 10 + FMath::RandRange(0, 4); TArray<FIntPoint> Cz;
	  Cz.Add(FIntPoint(MapN / 2, 18));   // area 1: l'accampamento, in alto al centro
	  for (int32 t = 0; t < 12000 && Cz.Num() < NZ; t++) { const float Sp = t < 4000 ? 34.f : t < 8000 ? 30.f : 26.f;   // se non ci stanno, le aree si avvicinano un po': mai meno di 10
		const FIntPoint Q(FMath::RandRange(22, MapN - 23), FMath::RandRange(22, MapN - 23)); bool bOk = (PitRT <= 0 || FVector2D(Q - PitC).Size() > PitRT + BF.ZMin + 3) && (!bAnello || NelCerchio(Q.X, Q.Y, (float)BF.ZMax + 2.f)); /* le aree stanno dentro il cerchio della Gola */ for (const FIntPoint& O : Cz) if (FVector2D(Q - O).Size() < Sp) { bOk = false; break; } if (bOk) Cz.Add(Q); }
	  for (int32 z = 0; z < Cz.Num(); z++) { const int32 Rz = z == 0 ? 11 : FMath::RandRange(BF.ZMin, BF.ZMax); const FIntRect ZR(Cz[z] - FIntPoint(Rz, Rz), Cz[z] + FIntPoint(Rz, Rz)); const int32 Wz = Rz * 2;
		TArray<uint8> Cv; Cv.Init(0, Wz * Wz);   // forma organica: ellisse rumorosa + automa cellulare
		for (int32 y = 0; y < Wz; y++) for (int32 x = 0; x < Wz; x++) { const float Dx = (x - Rz) / (float)Rz, Dy = (y - Rz) / (float)Rz; const float D = FMath::Sqrt(Dx * Dx + Dy * Dy); Cv[y * Wz + x] = (D < 0.62f || (D < 1.f && FMath::FRand() < 0.62f - (D - 0.62f) * 1.2f)) ? 1 : 0; }
		for (int32 it = 0; it < 4; it++) { TArray<uint8> Nx = Cv; for (int32 y = 1; y < Wz - 1; y++) for (int32 x = 1; x < Wz - 1; x++) { int32 Nn = 0; for (int32 dy = -1; dy <= 1; dy++) for (int32 dx = -1; dx <= 1; dx++) Nn += Cv[(y + dy) * Wz + x + dx]; Nx[y * Wz + x] = Nn >= 5 ? 1 : 0; } Cv = Nx; }
		if (z > 0) for (int32 k = 0; k < FMath::RandRange(2, 6); k++) { const int32 px = FMath::RandRange(4, Wz - 5), py = FMath::RandRange(4, Wz - 5); const int32 r = FMath::RandRange(1, 2); for (int32 y = py - r; y <= py + r; y++) for (int32 x = px - r; x <= px + r; x++) Cv[y * Wz + x] = 0; }   // rocce/pilastri naturali in mezzo all'area
		for (int32 y = 0; y < Wz; y++) for (int32 x = 0; x < Wz; x++) if (Cv[y * Wz + x]) { const int32 gx = ZR.Min.X + x, gy = ZR.Min.Y + y; if (gx > 0 && gy > 0 && gx < MapN - 1 && gy < MapN - 1) { Map[gy * MapN + gx] = 1; ZoneMap[gy * MapN + gx] = (uint8)(z + 1); } }
		for (int32 x = ZR.Min.X + 2; x < ZR.Max.X - 2; x++) if (x > 0 && x < MapN - 1) Map[Cz[z].Y * MapN + x] = 1; for (int32 y = ZR.Min.Y + 2; y < ZR.Max.Y - 2; y++) if (y > 0 && y < MapN - 1) Map[y * MapN + Cz[z].X] = 1;
		Rooms.Add(ZR); ZoneRects.Add(ZR); }
	  // passaggi naturali: albero minimo (ogni area raggiungibile) + 2-4 collegamenti in più per gli anelli. Larghi o stretti come una gola, a volte tortuosi.
	  TArray<int32> In; In.Add(0); TArray<TPair<int32, int32>> Edges;
	  while (In.Num() < Cz.Num()) { int32 Ba = -1, Bb = -1; float Bd = 1e9f; for (int32 a : In) for (int32 b = 0; b < Cz.Num(); b++) if (!In.Contains(b)) { const float D = FVector2D(Cz[a] - Cz[b]).Size(); if (D < Bd) { Bd = D; Ba = a; Bb = b; } } if (Bb < 0) break; In.Add(Bb); Edges.Add(TPair<int32, int32>(Ba, Bb)); }
	  for (int32 k = 0; k < FMath::RandRange(2, 4); k++) { const int32 a = FMath::RandRange(0, Cz.Num() - 1), b = FMath::RandRange(0, Cz.Num() - 1); if (a != b && FVector2D(Cz[a] - Cz[b]).Size() < 70.f) Edges.Add(TPair<int32, int32>(a, b)); }
	  for (const TPair<int32, int32>& Ed : Edges) { FIntPoint Cc = Cz[Ed.Key]; const FIntPoint Bt = Cz[Ed.Value]; const int32 Lw = FMath::RandRange(0, 2) == 0 ? 2 : FMath::RandRange(3, 5);
		for (int32 n = 0; n < 6000 && Cc != Bt; n++) { for (int32 a = -Lw / 2; a <= Lw / 2; a++) for (int32 b = -Lw / 2; b <= Lw / 2; b++) { const int32 x = Cc.X + a, y = Cc.Y + b; if (x > 0 && y > 0 && x < MapN - 1 && y < MapN - 1) Map[y * MapN + x] = 1; }
			if (FMath::FRand() < 0.78f) { if (Cc.X != Bt.X && (FMath::RandBool() || Cc.Y == Bt.Y)) Cc.X += Cc.X < Bt.X ? 1 : -1; else if (Cc.Y != Bt.Y) Cc.Y += Cc.Y < Bt.Y ? 1 : -1; } else { Cc.X = FMath::Clamp(Cc.X + FMath::RandRange(-1, 1), 2, MapN - 3); Cc.Y = FMath::Clamp(Cc.Y + FMath::RandRange(-1, 1), 2, MapN - 3); } } }
	}
	const int32 NZone = Rooms.Num();
	for (int i = 0; i < (bMzSezioni ? 0 : NRooms); i++) {
		const int32 Tipo = i % 9 == 4 ? 5 : FMath::RandRange(0, 9);   // 0-3 rettangolo, 4 tonda, 5 salone, 6 croce, 7 a L, 8 caverna, 9 rettangolo con buco
		int w = FMath::RandRange(5, 13), h = FMath::RandRange(5, 13); if (Tipo == 5) { w = FMath::RandRange(18, 28); h = FMath::RandRange(14, 22); } if (Tipo == 8) { w = h = FMath::RandRange(12, 20); }
		FIntRect R(FMath::RandRange(1, MapN - w - 2), FMath::RandRange(1, MapN - h - 2), 0, 0); R.Max = R.Min + FIntPoint(w, h);
		if (Rooms.Num() == 0) { R.Min = FIntPoint(MapN / 2 - 4, 4); R.Max = R.Min + FIntPoint(9, 9); }
		const FIntPoint GC = GenCentro(R);
		bool bFattaAMano = false; if (Rooms.Num() > 0 && FMath::FRand() < 0.55f) { FIntRect Rs; if (GolaStanzaIncolla(Map, MapN, FMath::Clamp((F - 1) / 10, 0, 9), GC, Rs)) { R = Rs; bFattaAMano = true; } }   /* (13 nov) più di metà delle stanze sono fatte a mano */
		if (!bFattaAMano) switch (Tipo) {
			case 4: { const float Rr = FMath::Min(w, h) * 0.5f; for (int y = R.Min.Y; y < R.Max.Y; y++) for (int x = R.Min.X; x < R.Max.X; x++) if (FMath::Square(x - GC.X) + FMath::Square(y - GC.Y) <= Rr * Rr) GenSet(x, y); break; }
			case 5: { Carve(R); for (int y = R.Min.Y + 2; y < R.Max.Y - 2; y += 4) for (int x = R.Min.X + 2; x < R.Max.X - 2; x += 4) GenSet(x, y, 0);   // salone con colonnato (le colonne sono muri)
				break; }
			case 6: { Carve(FIntRect(R.Min.X, GC.Y - 2, R.Max.X, GC.Y + 2)); Carve(FIntRect(GC.X - 2, R.Min.Y, GC.X + 2, R.Max.Y)); break; }
			case 7: { Carve(FIntRect(R.Min.X, R.Min.Y, R.Max.X, R.Min.Y + FMath::Max(3, h / 2))); Carve(FIntRect(R.Min.X, R.Min.Y, R.Min.X + FMath::Max(3, w / 2), R.Max.Y)); break; }
			case 8: {   // caverna: automa cellulare locale (forme organiche)
				TArray<uint8> Cv; Cv.Init(0, w * h); for (int32 k = 0; k < w * h; k++) Cv[k] = FMath::FRand() < 0.58f ? 1 : 0;
				for (int32 it = 0; it < 4; it++) { TArray<uint8> Nx = Cv; for (int32 y = 0; y < h; y++) for (int32 x = 0; x < w; x++) { int32 Nn = 0; for (int32 dy = -1; dy <= 1; dy++) for (int32 dx = -1; dx <= 1; dx++) { const int32 xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= w || yy >= h) continue; Nn += Cv[yy * w + xx]; } Nx[y * w + x] = Nn >= 5 ? 1 : 0; } Cv = Nx; }
				for (int32 y = 0; y < h; y++) for (int32 x = 0; x < w; x++) if (Cv[y * w + x]) GenSet(R.Min.X + x, R.Min.Y + y);
				for (int32 x = R.Min.X; x < R.Max.X; x++) GenSet(x, GC.Y); for (int32 y = R.Min.Y; y < R.Max.Y; y++) GenSet(GC.X, y);   // sempre attraversabile al centro
				break; }
			case 9: { Carve(R); if (w >= 9 && h >= 9) for (int y = GC.Y - 2; y < GC.Y + 2; y++) for (int x = GC.X - 2; x < GC.X + 2; x++) if (x != GC.X) GenSet(x, y, 0); break; }   // un pozzo al centro (con un passaggio)
			default: Carve(R); break;
		}
		GenSet(GC.X, GC.Y);   // il centro è sempre camminabile (ci passano i corridoi)
		Rooms.Add(R);
		{ int32 Bz = 0; float Bd = 1e9f; for (int32 z = 0; z < NZone; z++) { const float D = FVector2D(GenCentro(Rooms[z]) - GC).Size(); if (D < Bd) { Bd = D; Bz = z; } } if (NZone > 0) GenCorr(GenCentro(Rooms[Bz]), GC); else if (Rooms.Num() > 1) GenCorr(GenCentro(Rooms[Rooms.Num() - 2]), GC); }   // ogni nicchia si apre sull'area più vicina
	}
	// ANELLI: collegamenti extra tra stanze vicine, così non è un percorso unico
	for (int32 k = 0; k < (bMzSezioni ? 0 : NRooms / 3); k++) { const int32 a = FMath::RandRange(0, Rooms.Num() - 1); int32 Best = -1; float Bd = 1e9f;
		for (int32 b = 0; b < Rooms.Num(); b++) if (b != a && FMath::Abs(b - a) > 2) { const float D = FVector2D(GenCentro(Rooms[a]) - GenCentro(Rooms[b])).Size(); if (D < Bd) { Bd = D; Best = b; } }
		if (Best >= 0 && Bd < MapN * 0.35f) GenCorr(GenCentro(Rooms[a]), GenCentro(Rooms[Best])); }
	// l'ultima stanza (le scale) lontana dall'ingresso: scegli la stanza più lontana e mettila in fondo alla lista
	if (!bMzSezioni) { int32 Far = Rooms.Num() - 1; float Fd = 0.f; for (int32 b = 1; b < FMath::Max(2, NZone); b++) {   // il nido è l'AREA più lontana dall'accampamento
		if (!Rooms.IsValidIndex(b)) break; const float D = FVector2D(GenCentro(Rooms[b]) - GenCentro(Rooms[0])).Size(); if (D > Fd) { Fd = D; Far = b; } } Rooms.Swap(Far, Rooms.Num() - 1); }
	// ---- ANELLO SUL VUOTO (Brendon, 8 nov): al centro di ogni piano il baratro della Gola. Niente muri verso il vuoto: una staccionata,
	// e giù il buio con le luci dei piani di sotto. Alcuni PONTI lo attraversano da parte a parte (più ponti al Lago). ----
	BuchiVuoto.Empty();
	if (bAnello) {
		// il CERCHIO: fuori dal raggio è parete del pozzo
		for (int32 y = 0; y < MapN; y++) for (int32 x = 0; x < MapN; x++) if (!NelCerchio(x, y, 0.f)) Map[y * MapN + x] = 0;
		// gli AFFACCI sul baratro: crepacci e balconate sparsi (6-10), lontani dall'accampamento e dalla tana; da lì si vede il vuoto giù in fondo
		const FIntRect ArR = bLairFloor ? ArenaRect() : FIntRect(0, 0, 0, 0); const FIntPoint Campo = Rooms.Num() ? Rooms[0].Min + (Rooms[0].Max - Rooms[0].Min) / 2 : FIntPoint(MapN / 2, 18);
		const int32 NAff = FMath::RandRange(6, 10); int32 Fatti = 0;
		for (int32 t = 0; t < 4000 && Fatti < NAff; t++) {
			const FIntPoint T(FMath::RandRange(8, MapN - 9), FMath::RandRange(8, MapN - 9)); if (Map[T.Y * MapN + T.X] == 0 || !NelCerchio(T.X, T.Y, 8.f)) continue;
			if (FVector2D(T - Campo).Size() < 22.f) continue; if (bLairFloor && T.X >= ArR.Min.X - 14 && T.X <= ArR.Max.X + 14 && T.Y >= ArR.Min.Y - 14 && T.Y <= ArR.Max.Y + 14) continue;
			bool bVicino = false; for (const FBox2D& Bu : BuchiVuoto) if (FVector2D::Distance(Bu.GetCenter(), FVector2D(T.X, T.Y)) < 26.f) { bVicino = true; break; } if (bVicino) continue;
			// una direzione verso la roccia: il crepaccio si apre sul bordo dell'area, non in mezzo al passaggio
			static const FIntPoint D4a[4] = { FIntPoint(1, 0), FIntPoint(-1, 0), FIntPoint(0, 1), FIntPoint(0, -1) }; FIntPoint Dr(0, 0);
			for (const FIntPoint& Dd : D4a) { int32 k = 1; while (k < 6 && Map[(T.Y + Dd.Y * k) * MapN + T.X + Dd.X * k] != 0) k++; if (k < 6) { Dr = Dd; break; } } if (Dr == FIntPoint(0, 0)) continue;
			const int32 Ra = FMath::RandRange(2, 4); const FIntPoint C = T + Dr * (Ra + 2);
			int32 X0 = MapN, Y0 = MapN, X1 = -1, Y1 = -1;
			for (int32 dy = -Ra - 1; dy <= Ra + 1; dy++) for (int32 dx = -Ra - 1; dx <= Ra + 1; dx++) { const int32 x = C.X + dx, y = C.Y + dy; if (x <= 1 || y <= 1 || x >= MapN - 2 || y >= MapN - 2) continue;
				const float Dd2 = FMath::Sqrt((float)(dx * dx + dy * dy)) + FMath::FRandRange(-0.6f, 0.6f); if (Dd2 > Ra + 0.3f) continue;
				Map[y * MapN + x] = 0; VoidMap[y * MapN + x] = 1; X0 = FMath::Min(X0, x); Y0 = FMath::Min(Y0, y); X1 = FMath::Max(X1, x); Y1 = FMath::Max(Y1, y); }
			for (int32 k = 1; k <= Ra + 1; k++) { const FIntPoint Q = T + Dr * k; if (VoidMap[Q.Y * MapN + Q.X]) break; Map[Q.Y * MapN + Q.X] = 1; }   // il passaggio fino all'orlo
			if (X1 >= X0) { BuchiVuoto.Add(FBox2D(FVector2D(X0, Y0), FVector2D(X1 + 1, Y1 + 1))); Fatti++; } }
	}
	if (PitRT > 0) { PitR = PitRT; const FIntRect ArR = bLairFloor ? ArenaRect() : FIntRect(0, 0, 0, 0);
		for (int32 y = 0; y < MapN; y++) for (int32 x = 0; x < MapN; x++) { if (bLairFloor && x >= ArR.Min.X - 1 && x <= ArR.Max.X && y >= ArR.Min.Y - 1 && y <= ArR.Max.Y) continue;
			if (FMath::Square(x - PitC.X) + FMath::Square(y - PitC.Y) <= PitR * PitR) { Map[y * MapN + x] = 0; VoidMap[y * MapN + x] = 1; } }
		const float A0 = FMath::FRandRange(0.f, PI);
		for (int32 p = 0; p < BF.Ponti; p++) { const float A = A0 + p * PI / FMath::Max(1, BF.Ponti) + FMath::FRandRange(-0.15f, 0.15f); const FVector2D Dv(FMath::Cos(A), FMath::Sin(A)), Pv(-Dv.Y, Dv.X);
			for (int32 t = -(PitR + 14); t <= PitR + 14; t++) for (int32 w = -1; w <= 1; w++) { const int32 x = FMath::RoundToInt(PitC.X + Dv.X * t + Pv.X * w), y = FMath::RoundToInt(PitC.Y + Dv.Y * t + Pv.Y * w);
				if (x <= 0 || y <= 0 || x >= MapN - 1 || y >= MapN - 1) continue; Map[y * MapN + x] = 1; VoidMap[y * MapN + x] = 0; } } }   // il ponte (e il suo imbocco nella roccia)
	if (bLairFloor) {
		// ARENA DEL BOSS FATTA A MANO: stessa forma per tutti (niente caso), una per blocco. I buchi diventano pilastri/acqua/lava (muri del kit per ora).
		const FIntRect LairR = ArenaRect(); Lair = LairR.Min + FIntPoint(8, 8); const int32 Blk = FMath::Clamp((F - 1) / 10, 0, 9);
		for (int dy = -8; dy < 8; dy++) for (int dx = -8; dx < 8; dx++) { const FIntPoint T = Lair + FIntPoint(dx, dy); if (T.X <= 0 || T.Y <= 0 || T.X >= MapN - 1 || T.Y >= MapN - 1) continue; if (ArenaFloor(Blk, dx, dy)) Map[T.Y * MapN + T.X] = 1; VoidMap[T.Y * MapN + T.X] = 0; }   // l'arena non è mai sul vuoto (un affaccio che la toccava faceva cadere il padrone: "mai comparso")
		FIntPoint A = Rooms.Last().Min + (Rooms.Last().Max - Rooms.Last().Min)/2; for (int y = FMath::Min(A.Y, Lair.Y); y <= FMath::Max(A.Y, Lair.Y); y++) Map[y*MapN+A.X] = 1; for (int x = FMath::Min(A.X, Lair.X); x <= FMath::Max(A.X, Lair.X); x++) Map[Lair.Y*MapN+x] = 1; }
	// COLLEGAMENTI attorno al baratro: ogni zona calpestabile deve essere raggiungibile dall'accampamento. Se il vuoto ne ha isolata una,
	// si scava un passaggio nella roccia (mai attraverso il vuoto) fino alla parte già collegata.
	if ((PitR > 0 || bAnello) && Rooms.Num()) {
		FIntPoint S0 = Rooms[0].Min + (Rooms[0].Max - Rooms[0].Min) / 2; for (int32 t = 0; t < 200 && !Walk(S0); t++) S0 = Rooms[0].Min + FIntPoint(FMath::RandRange(0, Rooms[0].Width() - 1), FMath::RandRange(0, Rooms[0].Height() - 1));
		TArray<uint8> Raggiunto; const int32 NN = MapN * MapN; static const int32 Dx4[4] = { 1, -1, 0, 0 }, Dy4[4] = { 0, 0, 1, -1 };
		auto Riempi = [&]() { Raggiunto.Init(0, NN); if (!Walk(S0)) return; TArray<int32> Q; Q.Add(S0.Y * MapN + S0.X); Raggiunto[Q[0]] = 1;
			for (int32 h = 0; h < Q.Num(); h++) { const int32 Cc = Q[h], Cx2 = Cc % MapN, Cy2 = Cc / MapN; for (int32 k = 0; k < 4; k++) { const int32 Nx = Cx2 + Dx4[k], Ny = Cy2 + Dy4[k]; if (!Walk(FIntPoint(Nx, Ny))) continue; const int32 Ni = Ny * MapN + Nx; if (Raggiunto[Ni]) continue; Raggiunto[Ni] = 1; Q.Add(Ni); } } };
		Riempi();
		for (int32 Giro = 0; Giro < 40; Giro++) { int32 Iso = -1; for (int32 k = 0; k < NN && Iso < 0; k++) if (Map[k] != 0 && !Raggiunto[k]) Iso = k; if (Iso < 0) break;
			TArray<int32> Prev; Prev.Init(-1, NN); TArray<int32> Q; Q.Add(Iso); Prev[Iso] = Iso; int32 Arrivo = -1;   // dalla zona isolata attraverso la roccia (non il vuoto) fino alla parte collegata
			for (int32 h = 0; h < Q.Num() && Arrivo < 0; h++) { const int32 Cc = Q[h], Cx2 = Cc % MapN, Cy2 = Cc / MapN;
				for (int32 k = 0; k < 4; k++) { const int32 Nx = Cx2 + Dx4[k], Ny = Cy2 + Dy4[k]; if (Nx <= 0 || Ny <= 0 || Nx >= MapN - 1 || Ny >= MapN - 1) continue; const int32 Ni = Ny * MapN + Nx;
					if (Prev[Ni] >= 0 || VoidMap[Ni] || (bAnello && !NelCerchio(Nx, Ny, 1.f))) continue; Prev[Ni] = Cc; if (Raggiunto[Ni]) { Arrivo = Ni; break; } Q.Add(Ni); } }
			if (Arrivo < 0) { for (int32 k = 0; k < NN; k++) if (Map[k] != 0 && !Raggiunto[k]) { Map[k] = 0; } break; }   // non collegabile: quella parte si chiude
			for (int32 Cc = Arrivo; Cc != Iso; Cc = Prev[Cc]) Map[Cc] = 1; Map[Iso] = 1;
			Riempi(); } }
	// LUCI: una lampada per stanza (le lontane le spegne LuciTick), così il dungeon è illuminato ma costa poco
	FloorLights.Empty();
	// (Brendon, 8 nov) ogni padrone ucciso schiarisce un po' il suo blocco: la luce torna piano piano (prepara il colpo di scena del piano 100)
	float LuceBlocco = 1.f; { const int32 MB = MajorBrainOf(F); if (MB >= 0 && Brains.IsValidIndex(MB) && !Brains[MB].bAlive) LuceBlocco = 1.45f; }
	for (const FIntRect& R : Rooms) { const FIntPoint Cc = R.Min + (R.Max - R.Min) / 2; if (!Walk(Cc)) continue;
		if (APointLight* L = GetWorld()->SpawnActor<APointLight>(TileToWorld(Cc, 330.f), FRotator::ZeroRotator)) { L->PointLightComponent->SetMobility(EComponentMobility::Movable);
			L->PointLightComponent->SetIntensity(6500.f * LuceBlocco); L->PointLightComponent->SetAttenuationRadius(FMath::Clamp(FMath::Max(R.Width(), R.Height()) * Tile * 0.75f, 1200.f, 4200.f));
			L->PointLightComponent->SetCastShadows(false); L->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.82f, 0.62f)); FloorActors.Add(L); FloorLights.Add(L); } }
	StairsUp = Rooms[0].Min + (Rooms[0].Max - Rooms[0].Min)/2;
	StairsDown = bLairFloor ? Lair + FIntPoint(0, 4) : Rooms.Last().Min + (Rooms.Last().Max - Rooms.Last().Min)/2;
	// le porte NON stanno in mezzo alla stanza: l'ingresso addossato a un muro, l'uscita scavata nella roccia (buco con la scala che scende).
	// Nei piani della Bocca resta la bocca di carne nel pavimento con l'argano: ci si cala dentro.
	NicchiaUscita = FIntPoint(-1, -1); NicchiaDir = FIntPoint(0, 1); IngressoDir = FIntPoint(0, 1);
	{ FIntPoint Dd; const FIntPoint U = CasellaAlMuro(StairsUp, 14, false, Dd); if (U.X >= 0) { StairsUp = U; IngressoDir = Dd; } }
	// SI SCENDE IN MODO DIVERSO PER BIOMA: nel Bosco, nella Caldera, nel Mare e nel Tempo ci si cala con la corda da un affaccio sul baratro;
	// negli altri c'è la porta con la scala nella parete della Gola
	{ const int32 BkD = FMath::Clamp((F - 1) / 10, 0, 9); bScendiCorda = !bLairFloor && F < BoccaStart && (BkD == 1 || BkD == 3 || BkD == 4 || BkD == 7) && BuchiVuoto.Num() > 0; }
	if (bScendiCorda) { float Bd = -1.f; FIntPoint Bt(-1, -1); FIntPoint BtDir(0, 1);
		static const FIntPoint D4c[4] = { FIntPoint(1, 0), FIntPoint(-1, 0), FIntPoint(0, 1), FIntPoint(0, -1) };
		for (int32 y = 1; y < MapN - 1; y++) for (int32 x = 1; x < MapN - 1; x++) { const FIntPoint T(x, y); if (!Walk(T)) continue;
			for (const FIntPoint& Dd : D4c) if (IsVoid(T + Dd) && Walk(T - Dd)) { const float D = FVector2D(T - StairsUp).Size(); if (D > Bd) { Bd = D; Bt = T; BtDir = Dd; } break; } }
		if (Bt.X >= 0) { StairsDown = Bt; NicchiaDir = BtDir; } else bScendiCorda = false; }
	if (!bScendiCorda && F < BoccaStart) { FIntPoint Dd; const FIntPoint Dn2 = CasellaAlMuro(StairsDown, bLairFloor ? 6 : 16, true, Dd); if (Dn2.X >= 0) { StairsDown = Dn2; NicchiaDir = Dd; NicchiaUscita = Dn2 + Dd; } }
	if (FParse::Param(FCommandLine::Get(), TEXT("verificapiano"))) {
		/* Verifica sulla griglia finale, dopo affacci, tana ed eventuale spostamento della corda. */
		TArray<int32> MzPassi;
		MzPassi.Init(-1, MapN * MapN);
		TArray<FIntPoint> MzFila;
		auto MzIndice = [&](const FIntPoint& MzCasella) { return MzCasella.Y * MapN + MzCasella.X; };
		if (Walk(StairsUp)) {
			MzFila.Add(StairsUp);
			MzPassi[MzIndice(StairsUp)] = 0;
		}
		const FIntPoint MzDirezioni[] = {{1,0}, {-1,0}, {0,1}, {0,-1}};
		for (int32 MzTesta = 0; MzTesta < MzFila.Num(); ++MzTesta) {
			const FIntPoint MzDa = MzFila[MzTesta];
			for (const FIntPoint& MzDelta : MzDirezioni) {
				const FIntPoint MzA = MzDa + MzDelta;
				if (!Walk(MzA) || MzPassi[MzIndice(MzA)] >= 0) continue;
				MzPassi[MzIndice(MzA)] = MzPassi[MzIndice(MzDa)] + 1;
				MzFila.Add(MzA);
			}
		}
		const int32 MzDistanza = Walk(StairsDown) ? MzPassi[MzIndice(StairsDown)] : -1;
		UE_LOG(LogTemp, Display, TEXT("[PERCORSO_GOLA] piano=%d passi=%d raggiunte=%d"), F, MzDistanza, MzFila.Num());
	}
	// la CORDA DI RISALITA: cala dopo 10 minuti di gioco in un punto a caso, lontano dall'arrivo (va cercata). Nei piani della Pietra del Ritorno non serve.
	CordaSu = FIntPoint(-1, -1); CordaSuAttore = nullptr; bPortaAperta = false;
	if (!(F % 5 == 0 || F == 1)) { float Bd = 0.f; for (int32 t = 0; t < 120; t++) { const FIntPoint Q(FMath::RandRange(2, MapN - 3), FMath::RandRange(2, MapN - 3)); if (!Walk(Q)) continue;
		const float D = FVector2D(Q - StairsUp).Size(); if (D > Bd && FVector2D(Q - StairsDown).Size() > 20.f) { Bd = D; CordaSu = Q; } if (Bd > 45.f) break; } }

	// biome palette
	FLinearColor Wall, Floor;
	if (F <= 10) { Wall = FLinearColor(0.62f,0.6f,0.55f); Floor = FLinearColor(0.5f,0.48f,0.42f); }         // sale
	else if (F <= 20) { Wall = FLinearColor(0.12f,0.2f,0.1f); Floor = FLinearColor(0.1f,0.14f,0.08f); }    // bosco rovesciato
	else if (F <= 30) { Wall = FLinearColor(0.1f,0.16f,0.22f); Floor = FLinearColor(0.06f,0.1f,0.14f); }   // lago
	else if (F <= 40) { Wall = FLinearColor(0.75f,0.85f,0.95f); Floor = FLinearColor(0.6f,0.75f,0.9f); }   // caldera bianca
	else if (F <= 50) { Wall = FLinearColor(0.1f,0.25f,0.4f); Floor = FLinearColor(0.08f,0.15f,0.25f); }   // mare pensile
	else if (F <= 60) { Wall = FLinearColor(0.25f,0.3f,0.22f); Floor = FLinearColor(0.2f,0.2f,0.18f); }    // selva di pietra viva
	else if (F <= 70) { Wall = FLinearColor(0.04f,0.04f,0.06f); Floor = FLinearColor(0.9f,0.9f,0.8f); }    // sole nero: pareti nere, pavimento abbagliante
	else if (F <= 80) { Wall = FLinearColor(0.5f,0.45f,0.4f); Floor = FLinearColor(0.35f,0.3f,0.28f); }    // rovescio del tempo (cenere)
	else if (F <= 90) { Wall = FLinearColor(0.5f,0.2f,0.22f); Floor = FLinearColor(0.35f,0.12f,0.14f); }   // il ventre (carne)
	else { Wall = FLinearColor(0.15f,0.1f,0.14f); Floor = FLinearColor(0.1f,0.06f,0.09f); }                // la bocca
	const float Grey = (F >= 41 && F <= 100) ? 0.f : FMath::Clamp(F / 40.f, 0.f, 0.6f); Wall = FMath::Lerp(Wall, FLinearColor(0.3f,0.3f,0.3f), Grey); Floor = FMath::Lerp(Floor, FLinearColor(0.2f,0.2f,0.2f), Grey);
	// ---- KIT MODULARE DI BLENDER (Content_Raw/Env): se importato, i cubi restano solo come collisione invisibile ----
	const TCHAR* Kit = F <= 10 ? TEXT("Sale") : F <= 20 ? TEXT("Bosco") : F <= 30 ? TEXT("Lago") : F <= 40 ? TEXT("Caldera") : F <= 50 ? TEXT("Mare") : F <= 60 ? TEXT("Pietra") : F <= 70 ? TEXT("Sole") : F <= 80 ? TEXT("Tempo") : F <= 90 ? TEXT("Ventre") : TEXT("Bocca");
	auto Env = [](const FString& N) { return GolaEnvMesh(N); };
	UStaticMesh* KWall = Env(FString(Kit) + TEXT("_Muro")); UStaticMesh* KFloor = Env(FString(Kit) + TEXT("_Pavimento"));
	// (12 nov) KIT FOTOGRAFICI (Fab): nelle Cripte di Sale pareti e pavimenti in pietra del kit Medieval Dungeon (serie Crypt).
	// Le misure non si conoscono a priori: ogni pezzo viene adattato alla casella leggendone i limiti (vedi Inst). Se manca, resta il kit di Blender.
	// Il generatore conserva stanze, collegamenti e collisioni. Cambia soltanto il rivestimento.
	extern UStaticMesh* GolaNuovoModello(const TCHAR*, const TCHAR*);
	const int32 MzIndiceKit = (F - 1) / 10 + 1;
	auto MzPezzoBioma = [MzIndiceKit](int32 Parte) {
		return GolaNuovoModello(TEXT("Kit"), *FString::Printf(TEXT("B%02d_%02d_A"), MzIndiceKit, Parte));
	};
	const bool bMzPianoComune = F >= 1 && F <= 100 && F != 69;
	UStaticMesh* MzParete = bMzPianoComune ? MzPezzoBioma(1) : nullptr;
	UStaticMesh* MzSuolo = MzParete ? MzPezzoBioma(4) : nullptr;
	const bool bMzModuli = MzParete && MzSuolo;
	bool bKitFab = bMzModuli;
	if (bMzModuli) {
		KWall = MzParete;
		KFloor = MzSuolo;
		UE_LOG(LogTemp, Log, TEXT("[ARTE] piano %d, %s e %s"), F, *KWall->GetName(), *KFloor->GetName());
	}
	if (!bKitFab && F <= 10) { UStaticMesh* Cw = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/MedievalDungeon/Meshes/Architecture/Crypt/SM_Crypt_Wall.SM_Crypt_Wall"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		UStaticMesh* Cf = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/MedievalDungeon/Meshes/Architecture/Crypt/SM_Crypt_Floor.SM_Crypt_Floor"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (Cw && Cf) { Cw->AddToRoot(); Cf->AddToRoot(); KWall = Cw; KFloor = Cf; bKitFab = true; } }
	// (14 nov) KIT "ROVINATO" di Geometry Script (gola_gs_kit.py) dal piano 11 in giù: muri e pavimenti irregolari al posto delle lastre lisce di Blender
	bool bKitGS = bMzModuli && GolaRilievoAmpiezza() > 0.f; TArray<UStaticMesh*> MuriGS, PaviGS; UStaticMesh* SoffittoGS = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/LaGola/GS/SM_GS_Soffitto_A.SM_GS_Soffitto_A"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (SoffittoGS) SoffittoGS->AddToRoot();
	if (!bKitFab) { for (const TCHAR* Nm : { TEXT("Muro_A"), TEXT("Muro_B"), TEXT("Muro_C") }) if (UStaticMesh* Mg = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/GS/SM_GS_%s.SM_GS_%s"), Nm, Nm), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Mg->AddToRoot(); MuriGS.Add(Mg); }
		for (const TCHAR* Nm : { TEXT("Pavimento_A"), TEXT("Pavimento_B") }) if (UStaticMesh* Mg = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/GS/SM_GS_%s.SM_GS_%s"), Nm, Nm), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Mg->AddToRoot(); PaviGS.Add(Mg); }
		if (MuriGS.Num() && PaviGS.Num() && F != 69) { KWall = MuriGS[0]; KFloor = PaviGS[0]; bKitFab = true; bKitGS = true; } }
	// adattamento di un pezzo esterno alla casella: centrato, scalato (pavimento = casella intera; muro = lato della casella x 420 di altezza),
	// girato in modo che il lato lungo del muro stia sull'asse X locale (la convenzione del kit di Blender)
	TMap<UStaticMesh*, FTransform> KitFit;
	auto Adatta = [&](UStaticMesh* MK, bool bMuro) -> FTransform {
		if (const FTransform* Fx = KitFit.Find(MK)) return *Fx;
		const FBox BK = MK->GetBoundingBox(); const FVector EK = BK.GetExtent(), CtK = BK.GetCenter();
		FTransform RK;
		if (bMuro) { const bool bLungoY = EK.Y > EK.X; const float Lungo = FMath::Max(1.f, bLungoY ? EK.Y : EK.X), Spess = FMath::Max(1.f, bLungoY ? EK.X : EK.Y);
			const float Sl = (Tile + 10.f) / (2.f * Lungo), Sz = 420.f / (2.f * FMath::Max(1.f, EK.Z)), Ss = bKitGS && !bMzModuli ? Sl : FMath::Clamp(Sl, 0.2f, 3.f) * FMath::Min(1.f, 40.f / (2.f * Spess * Sl));   /* il kit rovinato non va schiacciato: i rigonfiamenti sono nello spessore */
			const FVector ScK = bLungoY ? FVector(Ss, Sl, Sz) : FVector(Sl, Ss, Sz);
			RK = FTransform(FQuat::Identity, FVector(-CtK.X, -CtK.Y, -BK.Min.Z)) * FTransform(FQuat::Identity, FVector::ZeroVector, ScK) * FTransform(FRotator(0, (bLungoY ? 90.f : 0.f) + GKitFabYaw, 0).Quaternion()); }
		else { const FVector ScK(Tile / (2.f * FMath::Max(1.f, EK.X)), Tile / (2.f * FMath::Max(1.f, EK.Y)), 1.f);
			RK = FTransform(FQuat::Identity, FVector(-CtK.X, -CtK.Y, -BK.Max.Z)) * FTransform(FQuat::Identity, FVector::ZeroVector, FVector(ScK.X, ScK.Y, (ScK.X + ScK.Y) * 0.5f)); }
		KitFit.Add(MK, RK); return RK; };
	if (!KFloor) KFloor = Env(F <= 80 ? TEXT("Pietra_Pavimento") : TEXT("Ventre_Pavimento"));
	AActor* KitActor = GetWorld()->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); FloorActors.Add(KitActor);
	USceneComponent* KitRoot = NewObject<USceneComponent>(KitActor, TEXT("KitRoot")); KitActor->SetRootComponent(KitRoot); KitRoot->RegisterComponent();
	TMap<UStaticMesh*, UHierarchicalInstancedStaticMeshComponent*> KitISM;
	UStaticMesh* BraceFloor = Env(TEXT("Brace_Pavimento"));   // (13 nov) dichiarata prima di Inst, che la usa
	auto Inst = [&](UStaticMesh* M, const FTransform& T) {
		if (!M) return; const bool bMuroK = (M == KWall), bPavK = (M == KFloor);
		static TArray<UStaticMesh*> MzCripta; static bool bMzCryptCercata = false;
		if (bMuroK && bKitFab && !bMzModuli && !bKitGS && F <= 10 && !bMzCryptCercata) {
			bMzCryptCercata = true;
			for (const TCHAR* Nc : { TEXT("SM_Crypt_Wall_Decorative_A"), TEXT("SM_Crypt_Wall_Decorative_B"), TEXT("SM_Crypt_Wall_Decorative_C"), TEXT("SM_Crypt_Wall_Decorative_D") }) if (UStaticMesh* Mc = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/MedievalDungeon/Meshes/Architecture/Crypt/%s.%s"), Nc, Nc), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Mc->AddToRoot(); MzCripta.Add(Mc); }
		}
		if (bMuroK && bKitFab && !bMzModuli && !bKitGS && F <= 10 && MzCripta.Num() && FMath::FRand() < 0.5f) M = MzCripta[FMath::RandRange(0, MzCripta.Num() - 1)];   /* (22 nov) Cripte: meta dei muri sono quelli decorati della serie Crypt (prima un solo muro liscio ripetuto) */
		if (bKitGS && bMuroK && MuriGS.Num()) M = MuriGS[FMath::RandRange(0, MuriGS.Num() - 1)]; else if (bKitGS && bPavK && PaviGS.Num()) M = PaviGS[FMath::RandRange(0, PaviGS.Num() - 1)];   /* varianti del kit rovinato */
		const bool bMuroVar = MzCripta.Contains(M); if (bMuroVar) { UHierarchicalInstancedStaticMeshComponent*& Cv = KitISM.FindOrAdd(M); if (!Cv) { Cv = NewObject<UHierarchicalInstancedStaticMeshComponent>(KitActor); Cv->SetMobility(EComponentMobility::Movable); Cv->SetStaticMesh(M); Cv->SetCullDistances(0, 9000); Cv->SetCollisionEnabled(ECollisionEnabled::NoCollision); Cv->SetupAttachment(KitRoot); Cv->RegisterComponent(); } Cv->AddInstance(Adatta(M, true) * T); return; }
		UHierarchicalInstancedStaticMeshComponent*& C = KitISM.FindOrAdd(M);
		if (!C) { C = NewObject<UHierarchicalInstancedStaticMeshComponent>(KitActor); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetCullDistances(0, 9000);   // (14 nov) 90 m: oltre la nebbia del piano non si vede comunque. costruito tutto, ma oltre ~140 m non si disegna
			 C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetupAttachment(KitRoot); C->RegisterComponent();
			 if (bMuroK && !bMzModuli && (!bKitFab || bKitGS)) { extern UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta); UMaterialInterface* Tm = GolaCieloAperto(F) ? GcmPBR(KitActor, TEXT("rock_wall_10"), 520.f, (F >= 11 && F <= 20) ? FLinearColor(0.55f, 0.62f, 0.5f) : (F <= 30) ? FLinearColor(0.42f, 0.48f, 0.46f) : FLinearColor(0.75f, 0.75f, 0.7f)) : nullptr;   /* (14 nov) piani aperti: pareti di roccia, non muri di mattoni */
			   if (!Tm) Tm = TexMatFor(KitActor, Wall, FVector(4, 1, 4), 20 + FMath::Clamp((F - 1) / 10, 0, 9)); if (Tm) for (int32 i = 0; i < C->GetNumMaterials(); i++) C->SetMaterial(i, Tm); }
			 if (M == SoffittoGS) if (UMaterialInterface* Ts = TexMatFor(KitActor, Wall * 0.6f, FVector(4, 1, 4), 20 + FMath::Clamp((F - 1) / 10, 0, 9))) for (int32 i = 0; i < C->GetNumMaterials(); i++) C->SetMaterial(i, Ts);   /* soffitto grezzo: roccia del bioma */
			 if (bPavK && !bMzModuli && bKitGS) { extern UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);
				 static const TCHAR* SuoloB[10] = { TEXT("monastery_stone_floor"), TEXT("forest_floor"), TEXT("muddy_tracks"), TEXT("dry_ground_rocks"), TEXT("rocks_ground_05"), TEXT("stony_dirt_path"), TEXT("burned_ground_01"), TEXT("dirt_floor"), TEXT("rocks_ground_05"), TEXT("burned_ground_01") };   /* (14 nov) il suolo del bioma, non il ciottolato della piazza */
				 const FLinearColor TintaS = FMath::Lerp(FLinearColor::White, Floor * 2.2f, 0.35f);
				 UMaterialInterface* Tp = GcmPBR(KitActor, SuoloB[FMath::Clamp((F - 1) / 10, 0, 9)], 300.f, TintaS); if (!Tp) Tp = TexMatFor(KitActor, Floor, FVector(4, 4, 0.2f));
				 if (Tp) for (int32 i = 0; i < C->GetNumMaterials(); i++) C->SetMaterial(i, Tp); }   /* pavimento rovinato: texture del bioma */
			 if (M == BraceFloor && BaseMat) { UMaterialInstanceDynamic* Mb = UMaterialInstanceDynamic::Create(BaseMat, KitActor); Mb->SetVectorParameterValue("Color", FLinearColor(0.32f, 0.07f, 0.02f)); for (int32 i = 0; i < C->GetNumMaterials(); i++) C->SetMaterial(i, Mb); }   // (13 nov) le braci accecavano lo schermo: brace scura
			 if (M == KFloor && F == 69 && BaseMat) { UMaterialInstanceDynamic* Mq = UMaterialInstanceDynamic::Create(BaseMat, KitActor); Mq->SetVectorParameterValue("Color", FLinearColor(0.32f, 0.015f, 0.04f)); for (int32 i = 0; i < C->GetNumMaterials(); i++) C->SetMaterial(i, Mq); }   // il Velluto: moquette rossa (non il pavimento abbagliante del sole nero)   // pareti: mattoni nelle cripte di sale e nel tempo, roccia viva altrove (prima: intonaco liscio)
			 if (bMzModuli && bPavK && F >= 1 && F <= 10)
			 {
				 extern bool GolaRivestiLastre(UHierarchicalInstancedStaticMeshComponent*, int32, float);
				 GolaRivestiLastre(C, F, Tile);
			 }
		}
		if (bKitGS && bMuroK && GolaRilievoAmpiezza() > 0.f) { FTransform MzT = T; const FVector MzL = T.GetLocation(); MzT.SetLocation(MzL - FVector(0, 0, 130.f)); MzT.SetScale3D(FVector(1.f, 1.f, (GolaRilievoSoffitto(MzL.X, MzL.Y) + 330.f) / 420.f)); C->AddInstance(Adatta(M, true) * MzT); return; }   /* (14 nov) muri affondati nel terreno e alti fino al soffitto variabile */
		C->AddInstance(bKitFab && (bMuroK || bPavK) ? Adatta(M, bMuroK) * T : T);
	};
	const bool bKit = KWall != nullptr;
	// (12 nov) CAVERNE VERE: nei piani 11-70 i muri vengono rivestiti a tratti da massi fotografici (pacchetto Lava Tube di Fab), girati e scalati a caso
	TArray<UStaticMesh*> Massi; TMap<UStaticMesh*, FBox> MassiB;
	if (F >= 11 && F <= 70) { static const TCHAR* NomiMassi[] = { TEXT("SM_Rockfall01A"), TEXT("SM_Rockfall01C"), TEXT("SM_Rockfall01E"), TEXT("SM_Rockfall01G"), TEXT("SM_Rockfall02A"), TEXT("SM_Rockfall02C"),
			TEXT("SM_Rockfall03A"), TEXT("SM_Rockfall03B"), TEXT("SM_Rockfall04A"), TEXT("SM_Rockfall05A"), TEXT("SM_Rockfall06A") };
		for (const TCHAR* NMs : NomiMassi) { const FString Pth = FString::Printf(TEXT("/Game/BillemotdonggulLavaTubePack/Mesh/%s.%s"), NMs, NMs);
			UStaticMesh* MsL = LoadObject<UStaticMesh>(nullptr, *Pth, nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (!MsL) { const FString Pth2 = FString::Printf(TEXT("/Game/BillemotdonggulLavaTubePack/%s.%s"), NMs, NMs); MsL = LoadObject<UStaticMesh>(nullptr, *Pth2, nullptr, LOAD_NoWarn | LOAD_Quiet); }
			if (MsL) { MsL->AddToRoot(); Massi.Add(MsL); MassiB.Add(MsL, MsL->GetBoundingBox()); } }
		UE_LOG(LogTemp, Log, TEXT("[Gola] massi delle caverne caricati: %d"), Massi.Num()); }
	UStaticMesh* Staccionata = Env(TEXT("Soglia_Staccionata")); if (!Staccionata) Staccionata = Env(TEXT("Borgo_Prop_WoodenFence_Single"));   // l'orlo del baratro, come in città
	TArray<FVector> Torce;   // dove stanno le torce a muro: ognuna avrà la sua luce calda che trema
	for (AActor* FloorCube : LastraConBuco(-50.f, 1.f, Floor, true, false, true))   // pavimento (collisione) intero, anche sotto i ponti, tranne il buco della scala d'uscita
		if (UStaticMeshComponent* C = FloorCube->FindComponentByClass<UStaticMeshComponent>()) { if (KFloor || PitR > 0) C->SetVisibility(false); if (GolaRilievoAmpiezza() > 0.f) { C->SetCanEverAffectNavigation(false); } }   /* col rilievo si cammina sulla mesh continua; la lastra resta sotto come rete di sicurezza */
	if (!GolaCieloAperto(F)) for (AActor* MzSof : LastraConBuco(420.f + (GolaRilievoAmpiezza() > 0.f ? GolaRilievoAmpiezza() + 520.f : 0.f), 1.f, Wall * 0.6f, true)) if (MzSof && bKitGS && SoffittoGS) MzSof->SetActorHiddenInGame(true); // soffitto (col kit rovinato la lastra piatta resta solo come chiusura invisibile), aperto sopra il baratro (non nei piani a cielo rubato)
	// la SELVA DI BRACE: su alcuni piani (11-60) una stanza è invasa da vegetazione di fiamma e alberi di fuoco
	FIntRect Brace(0,0,0,0);
	if (!bMzSezioni && F >= 11 && F <= 60 && Rooms.Num() > 4 && FMath::FRand() < 0.35f) { Brace = Rooms[FMath::RandRange(2, Rooms.Num() - 2)]; Flags.Add(FString::Printf(TEXT("brace_%d"), F)); }
	auto InBraceTile = [&](int32 x, int32 y) { return Brace.Area() > 0 && x >= Brace.Min.X && x < Brace.Max.X && y >= Brace.Min.Y && y < Brace.Max.Y; };
	{ // (14 nov) distanza di ogni casella calpestabile dal muro più vicino (in caselle, max 12): guida l'altezza del soffitto (GolaPavimento.cpp)
	  extern void GolaRilievoDistanze(const TArray<uint8>& Dist, int32 MapN, float Tile); TArray<uint8> MzD; MzD.Init(0, MapN * MapN); TArray<FIntPoint> MzQ;
	  for (int32 y = 0; y < MapN; y++) for (int32 x = 0; x < MapN; x++) if (Walk(FIntPoint(x, y))) { bool bBordo = false; for (int32 d = 0; d < 4 && !bBordo; d++) { static const int32 Dx[4] = { 1, -1, 0, 0 }, Dy[4] = { 0, 0, 1, -1 }; if (!Walk(FIntPoint(x + Dx[d], y + Dy[d]))) bBordo = true; }
		  if (bBordo) { MzD[y * MapN + x] = 1; MzQ.Add(FIntPoint(x, y)); } }
	  for (int32 q = 0; q < MzQ.Num(); q++) { const FIntPoint P = MzQ[q]; const uint8 Dv = MzD[P.Y * MapN + P.X];
		  for (int32 dy = -1; dy <= 1; dy++) for (int32 dx = -1; dx <= 1; dx++) { const FIntPoint Nn(P.X + dx, P.Y + dy); if (Nn.X < 0 || Nn.Y < 0 || Nn.X >= MapN || Nn.Y >= MapN || !Walk(Nn) || MzD[Nn.Y * MapN + Nn.X] != 0) continue; MzD[Nn.Y * MapN + Nn.X] = (uint8)FMath::Min(250, (int32)Dv + 1); MzQ.Add(Nn); } }
	  GolaRilievoDistanze(MzD, MapN, Tile); }
	TArray<FVector> CentriPav;   /* caselle del pavimento continuo (kit rovinato) */
	UStaticMesh* MzPil = nullptr;
	FVector MzScalaPil(1.0), MzBasePil = FVector::ZeroVector;
	if (bKitFab && !bKitGS && F <= 10) {
		MzPil = bMzModuli ? MzPezzoBioma(6) : LoadObject<UStaticMesh>(nullptr, TEXT("/Game/MedievalDungeon/Meshes/Architecture/Crypt/SM_Crypt_Pillar.SM_Crypt_Pillar"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (MzPil) {
			const FBox MzB = MzPil->GetBoundingBox();
			const FVector MzDim = MzB.GetSize();
			const double MzAltezza = 425.0 / FMath::Max(1.0, MzDim.Z);
			const double MzLato = FMath::Min(MzAltezza, 80.0 / FMath::Max3(1.0, MzDim.X, MzDim.Y));
			MzScalaPil = FVector(MzLato, MzLato, MzAltezza);
			MzBasePil = FVector(MzB.GetCenter().X, MzB.GetCenter().Y, MzB.Min.Z) * MzScalaPil;
		}
	}
	// NaturaLuci/Modelli/N01_luce_A ... N10_luce_A. Il lotto Interchange mantiene la
	// geometria, ma scarta il figlio Bagliore. glTF (x,y,z) in m -> UE (x,z,y) in cm.
	// I colori di KHR_lights_punctual sono già lineari.
	struct FLumeCenere { FVector Nodo; FLinearColor Colore; };
	static const FLumeCenere MzLumiCenere[] = {
		{ FVector(0.000000, 0., 155.000000), FLinearColor(1.000000000f, 0.284452062f, 0.034230207f) }, // N01
		{ FVector(51.144759, 0., 111.706488), FLinearColor(0.101145164f, 0.982826255f, 0.781750678f) }, // N02
		{ FVector(0.000000, 0., 155.000000), FLinearColor(1.000000000f, 0.659223992f, 0.197516431f) }, // N03
		{ FVector(0.000000, 0., 155.000000), FLinearColor(0.093875867f, 0.618685727f, 1.000000000f) }, // N04
		{ FVector(43.557425, 0., 108.675141), FLinearColor(0.049433458f, 0.923993335f, 0.867135538f) }, // N05
		{ FVector(0.000000, 0., 155.000000), FLinearColor(0.227136526f, 0.612065600f, 1.000000000f) }, // N06
		{ FVector(0.000000, 0., 155.000000), FLinearColor(1.000000000f, 0.652370105f, 0.106156068f) }, // N07
		{ FVector(0.000000, 0., 155.000000), FLinearColor(0.254915857f, 0.835527791f, 0.363603898f) }, // N08
		{ FVector(54.469208, 0., 108.712329), FLinearColor(0.151058047f, 0.789313742f, 0.404540823f) }, // N09
		{ FVector(0.000000, 0., 155.000000), FLinearColor(1.000000000f, 0.073827766f, 0.011126082f) }, // N10
	};
	UStaticMesh* MzLume = bMzModuli ? GolaNuovoModello(TEXT("Natura"), *FString::Printf(TEXT("N%02d_luce_A"), MzIndiceKit)) : nullptr;
	const FLumeCenere* MzLuceKHR = MzLume ? &MzLumiCenere[MzIndiceKit-1] : nullptr;
	UStaticMesh* MzTorcia = MzLume ? nullptr : Env(TEXT("Torcia_Muro"));
	FVector MzPiedeLume = FVector::ZeroVector;
	double MzScalaLume = 1.0;
	if (MzLume) {
		const FBox MzB = MzLume->GetBoundingBox();
		const FVector MzDim = MzB.GetSize();
		MzScalaLume = FMath::Min(210.0 / FMath::Max(1.0, MzDim.Z), 70.0 / FMath::Max3(1.0, MzDim.X, MzDim.Y));
		MzPiedeLume = FVector(MzB.GetCenter().X, MzB.GetCenter().Y, MzB.Min.Z) * MzScalaLume;
	}
	TArray<FVector> CentriTutti;   /* (15 nov) tutte le caselle calpestabili: servono alle Cripte (alberi di sale, salamoia, colonna di sale) */
	for (int y = 0; y < MapN; y++) for (int x = 0; x < MapN; x++) {
		if (!Walk(FIntPoint(x, y))) continue;
		const FVector C = TileToWorld(FIntPoint(x, y), 0);
		UStaticMesh* FM = InBraceTile(x, y) && BraceFloor ? BraceFloor : KFloor;
		if (bKitGS) CentriPav.Add(C); CentriTutti.Add(C); if (bKitGS && FM == KFloor) {} else Inst(FM, FTransform(FRotator(0, 90.f * FMath::RandRange(0, 3), 0), C, FVector(1)));
		if (bKitGS && SoffittoGS && !GolaCieloAperto(F) && GolaRilievoAmpiezza() <= 0.f) Inst(SoffittoGS, FTransform(FRotator(0, 90.f * FMath::RandRange(0, 3), 0), C + FVector(0, 0, 465.f), FVector(Tile / 400.f + 0.03f, Tile / 400.f + 0.03f, 1.f)));   /* (14 nov) soffitto irregolare al posto della lastra piatta */
		if (!bKit) continue;
		if (MzPil) {
			for (int32 sx = -1; sx <= 1; sx += 2) for (int32 sy = -1; sy <= 1; sy += 2) if (!Walk(FIntPoint(x + sx, y)) && !Walk(FIntPoint(x, y + sy))) {
				UHierarchicalInstancedStaticMeshComponent*& Cp = KitISM.FindOrAdd(MzPil); if (!Cp) { Cp = NewObject<UHierarchicalInstancedStaticMeshComponent>(KitActor); Cp->SetMobility(EComponentMobility::Movable); Cp->SetStaticMesh(MzPil); Cp->SetCullDistances(0, 9000); Cp->SetCollisionEnabled(ECollisionEnabled::NoCollision); Cp->SetupAttachment(KitRoot); Cp->RegisterComponent(); }
				const FRotator MzAngolo(0, 90.f * ((x + y) % 4), 0);
				Cp->AddInstance(FTransform(MzAngolo, C + FVector(sx * Tile * 0.5f, sy * Tile * 0.5f, 0) - MzAngolo.RotateVector(MzBasePil), MzScalaPil)); } }
		// un muro su ogni lato che confina con roccia piena, rivolto verso il corridoio
		const FIntPoint D4[4] = { {1,0}, {-1,0}, {0,1}, {0,-1} };
		for (const FIntPoint& D : D4) if (!Walk(FIntPoint(x + D.X, y + D.Y))) {
			const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(-(float)D.X, (float)D.Y)) + GKitYaw;
			if (IsNicchia(FIntPoint(x + D.X, y + D.Y))) continue;   // lì si apre il buco con la scala: niente muro
			if (IsVoid(FIntPoint(x + D.X, y + D.Y))) { Inst(Staccionata, FTransform(FRotator(0, Yaw + 90.f, 0), C + FVector(D.X, D.Y, 0) * (Tile * 0.5f - 10.f), FVector(0.9f))); continue; }   // verso il baratro: la staccionata dell'orlo, non un muro (né torce)
			Inst(KWall, FTransform(FRotator(0, Yaw, 0), C + FVector(D.X, D.Y, 0) * (Tile * 0.5f + 25.f), FVector(1)));
			if (Massi.Num() && FMath::FRand() < 0.34f) { UStaticMesh* Ms = Massi[FMath::RandRange(0, Massi.Num() - 1)]; const FBox& Bm = MassiB[Ms]; const FVector Em = Bm.GetExtent();
				const float ScMs = FMath::FRandRange(0.8f, 1.35f) * Tile / (2.f * FMath::Max3(1.f, (float)Em.X, (float)Em.Y)); const FRotator RotMs(0, FMath::FRandRange(0.f, 360.f), 0);
				const FVector OffMs = RotMs.RotateVector(FVector(Bm.GetCenter().X, Bm.GetCenter().Y, Bm.Min.Z) * ScMs);
				Inst(Ms, FTransform(RotMs, C + FVector(D.X, D.Y, 0) * (Tile * 0.5f - 20.f) - FVector(OffMs.X, OffMs.Y, OffMs.Z + 15.f), FVector(ScMs))); }
			if (FMath::FRand() < 0.09f && (MzLume || MzTorcia)) {
				const FVector MzVerso(D.X, D.Y, 0);
				const FRotator MzGiro(0, Yaw, 0);
				if (MzLume) {
					const FVector MzPosto = C + MzVerso * (Tile * 0.5f - 35.f);
					const FTransform MzPosaLume(MzGiro, MzPosto - MzGiro.RotateVector(MzPiedeLume), FVector(MzScalaLume));
					Inst(MzLume, MzPosaLume);
					Torce.Add(MzPosaLume.TransformPosition(MzLuceKHR->Nodo));
				} else {
					Inst(MzTorcia, FTransform(MzGiro, C + MzVerso * (Tile * 0.5f - 15.f), FVector(1)));
					Torce.Add(C + MzVerso * (Tile * 0.5f - 60.f) + FVector(0, 0, 230));
				}
			}
		}
	}
{ extern void GolaSezioniArredaBosco(UWorld*, TArray<AActor*>&, int32); GolaSezioniArredaBosco(GetWorld(), FloorActors, F); } { extern void GolaSezioniArredaLago(UWorld*, TArray<AActor*>&, int32); GolaSezioniArredaLago(GetWorld(), FloorActors, F); } { extern void GolaSezioniArredaCaldera(UWorld*, TArray<AActor*>&, int32); GolaSezioniArredaCaldera(GetWorld(), FloorActors, F); } { extern void GolaSezioniArredaMare(UWorld*, TArray<AActor*>&, int32); GolaSezioniArredaMare(GetWorld(), FloorActors, F); } { extern void GolaSezioniArredaPietra(UWorld*, TArray<AActor*>&, int32); GolaSezioniArredaPietra(GetWorld(), FloorActors, F); }   /* (22 nov) felci, radici e alberi a testa in giu dalle piante del bosco */
if (!bKitGS && F >= 1 && F <= 10 && CentriTutti.Num()) { { extern void GolaSezioniGruppi(TCHAR, float, TArray<FVector2D>&, TArray<float>&); extern UMaterialInterface* GcmPBR(UObject*, const TCHAR*, float, FLinearColor); TArray<FVector2D> MzG; TArray<float> MzR; GolaSezioniGruppi(TEXT('C'), 400.f, MzG, MzR);   /* (22 nov) LA COLONNA DI SALE delle piante: una rupe bianca che sale fino a perdersi in alto, con una luce fredda alla base */
	  UStaticMesh* MzRupe = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Megascans/3D_Assets/IcelandicBoulder/SM_IcelandicBoulder.SM_IcelandicBoulder"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!MzRupe) MzRupe = GolaMeshPH(TEXT("boulder_01"));   /* tre massi allungati e impilati (la rupe piatta stirata in alto era una striscia) */ UMaterialInterface* MzSale = GcmPBR(this, TEXT("white_rough_plaster"), 260.f, FLinearColor(1.05f, 1.05f, 1.06f));
	  for (int32 k = 0; k < MzG.Num() && MzRupe; k++) { const FBox Bb = MzRupe->GetBoundingBox(); const float Lx = FMath::Max(1.f, (float)FMath::Max(Bb.GetSize().X, Bb.GetSize().Y)), Lz = FMath::Max(1.f, (float)Bb.GetSize().Z);
		const float Larg = FMath::Max(300.f, MzR[k] * 2.f); const FVector P(MzG[k].X, MzG[k].Y, GolaRilievoQuota(MzG[k].X, MzG[k].Y) - 40.f);
		for (int32 Pz = 0; Pz < 3; Pz++) { const float Lp = Larg * (1.f - Pz * 0.18f); const FVector Sc(Lp / Lx, Lp / Lx, 900.f / Lz); const FVector Pp = P + FVector(0.f, 0.f, Pz * 600.f - Bb.Min.Z * Sc.Z);
		  if (AActor* Co = Prop(MzRupe, Pp, Sc, FLinearColor(1, 1, 1, 0), true)) { Co->SetActorRotation(FRotator(FMath::FRandRange(-4.f, 4.f), FMath::FRandRange(0.f, 360.f), FMath::FRandRange(-4.f, 4.f))); if (MzSale) if (UStaticMeshComponent* Cc = Co->FindComponentByClass<UStaticMeshComponent>()) for (int32 i = 0; i < Cc->GetNumMaterials(); i++) Cc->SetMaterial(i, MzSale); } }
		if (APointLight* Lc = GetWorld()->SpawnActor<APointLight>(P + FVector(0, 0, 250.f), FRotator::ZeroRotator)) { Lc->PointLightComponent->SetLightColor(FLinearColor(0.7f, 0.85f, 1.f)); Lc->PointLightComponent->SetIntensity(6000.f); Lc->PointLightComponent->SetAttenuationRadius(1600.f); Lc->PointLightComponent->SetCastShadows(false); FloorActors.Add(Lc); } } }
   /* (15 nov) LE CRIPTE DI SALE: alberi di sale vivi, pozze di salamoia a specchio, la colonna di sale gigante */ { extern void GolaArredoBioma(UWorld* W, TArray<AActor*>& FA, const TArray<FVector>& Centri, int32 F); GolaArredoBioma(GetWorld(), FloorActors, CentriTutti, F); }   /* (20 nov) sepolture, statue, pilastri spezzati, ossa */ 		extern void GolaAlberiViviPiano(UWorld* W, TArray<AActor*>& FloorActors, const TArray<FVector>& Centri, int32 F); GolaAlberiViviPiano(GetWorld(), FloorActors, CentriTutti, F);		extern void GolaAcquaPiano(UWorld* W, TArray<AActor*>& FA, const TArray<FVector>& Centri, const TArray<FBox2D>& Affacci, float RaggioCorona, int32 F); GolaAcquaPiano(GetWorld(), FloorActors, CentriTutti, TArray<FBox2D>(), MapN * Tile * 0.5f * 1.42f + 3000.f, F);		extern void GolaFormaGigante(UWorld* W, TArray<AActor*>& FA, float RaggioCorona, int32 F); if (GolaCieloAperto(F)) GolaFormaGigante(GetWorld(), FloorActors, MapN * Tile * 0.5f * 1.42f + 3000.f, F); }
	if (GolaCieloAperto(F) && bAnello) { extern void GolaRocciaPiena(UWorld*, TArray<AActor*>&, const TArray<uint8>&, const TArray<uint8>&, int32, float, UMaterialInterface*, int32, float); extern UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);   /* (25 nov) le stanze sono scavate nella roccia */
		GolaRocciaPiena(GetWorld(), FloorActors, Map, VoidMap, MapN, Tile, GcmPBR(this, TEXT("rock_wall_10"), 520.f, F <= 10 ? FLinearColor(0.4f, 0.43f, 0.5f) : FMath::Lerp(FLinearColor(0.62f, 0.62f, 0.62f), Wall * 1.6f, 0.45f)), F * 13, bKitGS ? 0.f : 415.f); }
	if (bKitGS && CentriPav.Num()) { extern void GolaPavimentoContinuo(UWorld* W, TArray<AActor*>& FloorActors, const TArray<FVector>& Centri, float Tile, UMaterialInterface* Mat, int32 Seme, UMaterialInterface* MatSoffitto);
		extern UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);
		static const TCHAR* SuoloP[10] = { TEXT("monastery_stone_floor"), TEXT("forest_floor"), TEXT("muddy_tracks"), TEXT("dry_ground_rocks"), TEXT("dirt_floor"), TEXT("stony_dirt_path"), TEXT("burned_ground_01"), TEXT("dirt_floor"), TEXT("muddy_tracks"), TEXT("burned_ground_01") };
		UMaterialInterface* MzPav = GcmPBR(this, SuoloP[FMath::Clamp((F - 1) / 10, 0, 9)], (F >= 41 && F <= 50) || (F >= 81 && F <= 90) ? 520.f : 300.f, (F >= 11 && F <= 20) ? FLinearColor(0.62f, 0.66f, 0.54f) : (F >= 21 && F <= 30) ? FLinearColor(0.5f, 0.52f, 0.48f) : (F >= 41 && F <= 50) ? FLinearColor(0.85f, 0.78f, 0.64f) : (F >= 81 && F <= 90) ? FLinearColor(0.55f, 0.3f, 0.3f) : FMath::Lerp(FLinearColor::White, Floor * 2.2f, 0.35f));   /* Bosco: suolo verde muschio */ UE_LOG(LogTemp, Warning, TEXT("[Gola] materiale del pavimento: %s (%s)"), MzPav ? *MzPav->GetName() : TEXT("NESSUNO: riserva"), SuoloP[FMath::Clamp((F - 1) / 10, 0, 9)]); if (bMzModuli && MzSuolo->GetMaterial(0)) MzPav = MzSuolo->GetMaterial(0);
		if (!MzPav) MzPav = TexMatFor(this, Floor, FVector(4, 4, 0.2f));
		UMaterialInterface* MzSoff = (GolaRilievoAmpiezza() > 0.f && !GolaCieloAperto(F)) ? TexMatFor(this, Wall * 0.6f, FVector(4, 1, 4), 20 + FMath::Clamp((F - 1) / 10, 0, 9)) : nullptr;
		GolaPavimentoContinuo(GetWorld(), FloorActors, CentriPav, Tile, MzPav, F * 37, MzSoff);
		{ extern void GolaVegetazionePiano(UWorld* W, TArray<AActor*>& FloorActors, const TArray<FVector>& Centri, float Tile, int32 F, float MezzoLato, const TArray<FBox2D>& Affacci);
		  TArray<FBox2D> MzAff; for (const FBox2D& Bv : BuchiVuoto) { const FVector MzA = TileToWorld(FIntPoint(Bv.Min.X, Bv.Min.Y)) - FVector(Tile * 0.5f, Tile * 0.5f, 0), MzB = TileToWorld(FIntPoint(Bv.Max.X, Bv.Max.Y)) - FVector(Tile * 0.5f, Tile * 0.5f, 0); MzAff.Add(FBox2D(FVector2D(MzA.X, MzA.Y), FVector2D(MzB.X, MzB.Y))); }   /* gli affacci in coordinate del mondo: da li sorgono le guglie del Bosco Rovesciato */
		  GolaVegetazionePiano(GetWorld(), FloorActors, CentriPav, Tile, F, MapN * Tile * 0.5f, MzAff);
		  extern void GolaAlberiViviPiano(UWorld* W, TArray<AActor*>& FloorActors, const TArray<FVector>& Centri, int32 F); GolaAlberiViviPiano(GetWorld(), FloorActors, CentriPav, F);
		  extern void GolaAcquaPiano(UWorld* W, TArray<AActor*>& FA, const TArray<FVector>& Centri, const TArray<FBox2D>& Affacci, float RaggioCorona, int32 F); GolaAcquaPiano(GetWorld(), FloorActors, CentriPav, MzAff, MapN * Tile * 0.5f * 1.42f + 3000.f, F);
		  extern void GolaArredoBioma(UWorld* W, TArray<AActor*>& FA, const TArray<FVector>& Centri, int32 F); GolaArredoBioma(GetWorld(), FloorActors, CentriPav, F); }   /* (15 nov) arredo degli strati profondi (GolaArredoBiomi.cpp) */   /* (15 nov) alberi vivi e ACQUA (pozze, lago, cascate: GolaAcqua.cpp) */ }   /* (14 nov) vegetazione dello strato e parete della Gola attorno */   /* (14 nov) pavimento unico senza giunture (GolaPavimento.cpp) */
	// Il nucleo emissivo circonda il nodo. Evita che le sue stesse pareti oscurino la luce.
	if (MzLume) if (auto* MzIstanzeLume = KitISM.FindRef(MzLume)) MzIstanzeLume->SetCastShadow(false);
	int32 MzNumeroLumi = 0;
	for (const FVector& Tp : Torce)
	{
		if (MzNumeroLumi >= 220) break;
		APointLight* L = GetWorld()->SpawnActor<APointLight>(Tp, FRotator::ZeroRotator);
		if (!L) continue;
		UPointLightComponent* Lc = L->PointLightComponent;
		Lc->SetMobility(EComponentMobility::Movable);
		if (MzLuceKHR)
		{
			Lc->SetUseInverseSquaredFalloff(true);
			Lc->SetIntensityUnits(ELightUnits::Candelas);
			Lc->SetIntensity(GolaCandeleCenere);
			Lc->SetAttenuationRadius(500.f); // portata KHR di 5 m, indipendente dalla scala del supporto
			Lc->SetLightColor(MzLuceKHR->Colore);
			L->Tags.Add(TEXT("LumeCenere"));
		}
		else
		{
			Lc->SetIntensity(3400.f);
			Lc->SetAttenuationRadius(820.f);
			Lc->SetLightColor(FLinearColor(1.f, 0.55f, 0.22f));
		}
		Lc->SetCastShadows(false);
		Lc->MaxDrawDistance = 4300.f;
		Lc->MaxDistanceFadeRange = 1200.f;
		Lc->bAffectTranslucentLighting = false;
		L->Tags.Add(TEXT("torcia"));
		FloorActors.Add(L);
		FloorLights.Add(L);
		++MzNumeroLumi;
	}
	// arredo per bioma: 1-3 pezzi per stanza (lapidi, alberi rovesciati, campane annegate, guglie, relitti, clessidre, costole, denti)
	{ TArray<FString> Dec;
	  switch ((F - 1) / 10) { case 0: Dec = {TEXT("Sale_Lapide"), TEXT("Sale_Pilastro"), TEXT("Braciere")}; break; case 1: Dec = {TEXT("Albero_Rovesciato_1"), TEXT("Albero_Rovesciato_2"), TEXT("Funghi_Vuoto"), TEXT("Bosco_Radici_Pendenti")}; break;
	    case 2: Dec = {TEXT("Campana_Annegata"), TEXT("Ponte_Rotto"), TEXT("Barca_Affondata"), TEXT("Canneto"), TEXT("Canneto"), TEXT("Pontile_Marcio")}; break; case 3: Dec = {TEXT("Guglia_Ghiaccio"), TEXT("Fuoco_Freddo_Fiamme"), TEXT("Cristalli_Ghiaccio"), TEXT("Esploratore_Congelato"), TEXT("Stalattiti_Ghiaccio")}; break; case 4: Dec = {TEXT("Relitto_Appeso"), TEXT("Mare_Scoglio"), TEXT("Ancora_Gigante"), TEXT("Costole_Balena"), TEXT("Conchiglia_Gigante")}; break;
	    case 5: Dec = {TEXT("Pietra_Statua_1"), TEXT("Pietra_Statua_2"), TEXT("Pietra_Statua_3"), TEXT("Sale_Pilastro")}; break; case 6: Dec = {TEXT("Sole_Obelisco"), TEXT("Sole_Specchio"), TEXT("Sale_Arco")}; break; case 7: Dec = {TEXT("Clessidra"), TEXT("Tempo_Ingranaggio"), TEXT("Tempo_Orologio_Rotto")}; break; case 8: Dec = {TEXT("Ventre_Costola_Arco"), TEXT("Ventre_Sacche"), TEXT("Villi"), TEXT("Villi"), TEXT("Pozza_Acida"), TEXT("Cuore_nel_Muro")}; break; default: Dec = {TEXT("Bocca_Dente_Colonna"), TEXT("Ugola"), TEXT("Dente_Cariato"), TEXT("Inghiottiti"), TEXT("Fili_di_Saliva")}; }
	  if (bMzSezioni && F >= 11) Dec.Reset();   /* (23 nov) i pezzi bassi vecchi del Bosco (alberi neri, funghi grigi) stonano con l arredo vero delle sezioni */
  if (Dec.Num())   for (const FIntRect& R : Rooms) { if (R.Area() < 30) continue; const int32 n = FMath::RandRange(1, 3);
	    for (int i = 0; i < n; i++) { const FIntPoint T(FMath::RandRange(R.Min.X + 1, R.Max.X - 2), FMath::RandRange(R.Min.Y + 1, R.Max.Y - 2)); if (InBraceTile(T.X, T.Y) || T == StairsDown || !Walk(T)) continue;   /* niente arredi sospesi sopra il baratro */
	      const FString DN = Dec[FMath::RandRange(0, Dec.Num() - 1)]; const float Z = (DN.Contains(TEXT("Radici")) || DN.Contains(TEXT("Stalattiti")) || DN == TEXT("Ugola") || DN.Contains(TEXT("Saliva"))) ? 370.f : 0.f;   // radici, stalattiti, ugola e saliva pendono dal soffitto
	      if (UStaticMesh* M = Env(DN)) { float MzS = FMath::FRandRange(0.85f, 1.2f); if (!M->GetPathName().StartsWith(TEXT("/Game/LaGola/"))) MzS *= 320.f / FMath::Max(50.f, (float)M->GetBoundingBox().GetExtent().GetMax() * 2.f);   /* (14 nov) pezzi dei pacchetti Fab: portati a ~3 m */
		      Inst(M, FTransform(FRotator(0, FMath::FRandRange(0.f, 360.f), 0), TileToWorld(T, Z), FVector(MzS))); } } } }
	// Selva di Brace: alberi di fuoco, felci ed erba di brace, rocce di lava, luce arancione
	if (Brace.Area() > 0) {
		UStaticMesh* Trees[3] = { GolaMesh(TEXT("Albero_Fuoco_1")), GolaMesh(TEXT("Albero_Fuoco_2")), GolaMesh(TEXT("Albero_Fuoco_3")) };
		UStaticMesh* Felce = GolaMesh(TEXT("Felce_Brace")); UStaticMesh* Erba = GolaMesh(TEXT("Erba_Brace")); UStaticMesh* Roccia = Env(TEXT("Brace_Roccia_Lava"));
		for (int y = Brace.Min.Y; y < Brace.Max.Y; y++) for (int x = Brace.Min.X; x < Brace.Max.X; x++) {
			const FVector C = TileToWorld(FIntPoint(x, y), 0) + FVector(FMath::FRandRange(-80.f, 80.f), FMath::FRandRange(-80.f, 80.f), 0); const float r = FMath::FRand();
			if (r < 0.16f) Inst(Trees[FMath::RandRange(0, 2)], FTransform(FRotator(0, FMath::FRandRange(0.f, 360.f), 0), C, FVector(FMath::FRandRange(0.8f, 1.3f))));
			else if (r < 0.45f) Inst(Felce, FTransform(FRotator(0, FMath::FRandRange(0.f, 360.f), 0), C, FVector(FMath::FRandRange(0.8f, 1.4f))));
			else if (r < 0.8f) Inst(Erba, FTransform(FRotator(0, FMath::FRandRange(0.f, 360.f), 0), C, FVector(1)));
			else if (r < 0.86f) Inst(Roccia, FTransform(FRotator(0, FMath::FRandRange(0.f, 360.f), 0), C, FVector(FMath::FRandRange(0.5f, 1.f))));
		}
		for (int i = 0; i < 3; i++) { APointLight* L = GetWorld()->SpawnActor<APointLight>(TileToWorld(FIntPoint(FMath::RandRange(Brace.Min.X, Brace.Max.X - 1), FMath::RandRange(Brace.Min.Y, Brace.Max.Y - 1)), 250), FRotator::ZeroRotator);
			L->PointLightComponent->SetIntensity(7000); L->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.4f, 0.08f)); L->PointLightComponent->AttenuationRadius = 1400; FloorActors.Add(L); }
		BraceRoom = Brace;
	} else BraceRoom = FIntRect(0,0,0,0);
	// arredo macabro: ossari, candele colate, gabbie appese al soffitto, un altare di sangue; trappole nei corridoi
	{ UStaticMesh* Oss = Env(TEXT("Ossario")); UStaticMesh* Can = Env(TEXT("Candele")); UStaticMesh* Gab = Env(TEXT("Gabbia_Appesa")); UStaticMesh* Alt = Env(TEXT("Altare_Sangue"));
	  for (const FIntRect& R : Rooms) { if (R.Area() < 25 || (BraceRoom.Area() > 0 && R == BraceRoom)) continue;
	    auto Spot = [&]() { return TileToWorld(FIntPoint(FMath::RandRange(R.Min.X + 1, R.Max.X - 2), FMath::RandRange(R.Min.Y + 1, R.Max.Y - 2)), 0.f); };
	    if (FMath::FRand() < 0.35f) Inst(Oss, FTransform(FRotator(0.f, FMath::FRandRange(0.f, 360.f), 0.f), Spot(), FVector(FMath::FRandRange(0.8f, 1.3f))));
	    if (FMath::FRand() < 0.3f) Inst(Can, FTransform(FRotator(0.f, FMath::FRandRange(0.f, 360.f), 0.f), Spot(), FVector(1.f)));
	    if (F <= 50 && FMath::FRand() < 0.25f) Inst(Gab, FTransform(FRotator(0.f, FMath::FRandRange(0.f, 360.f), 0.f), Spot() + FVector(0, 0, 370.f), FVector(1.f))); }
	  if (F >= 11 && Rooms.Num() > 3) { const FIntRect& R = Rooms[FMath::RandRange(1, Rooms.Num() - 2)]; Inst(Alt, FTransform(FRotator(0.f, FMath::FRandRange(0.f, 360.f), 0.f), TileToWorld(R.Min + (R.Max - R.Min) / 2, 0.f), FVector(1.f))); } }
	// TANA DEL BOSS: il pezzo centrale secondo il bioma (trono d'ossa, nido, cerchio rituale) dietro il punto del boss, bracieri agli angoli
	if (bLairFloor) {
		const int32 Blk = FMath::Clamp((F - 1) / 10, 0, 9);
		const TCHAR* CP = (Blk == 0 || Blk == 5 || Blk == 6) ? TEXT("Trono_Ossa") : (Blk == 1 || Blk == 2 || Blk == 4) ? TEXT("Nido_Mostro") : TEXT("Cerchio_Rituale");
		Inst(Env(CP), FTransform(FRotator(0.f, 180.f + GKitYaw, 0.f), TileToWorld(Lair + FIntPoint(0, -3), 0.f), FVector(1.2f)));
		const FIntRect LR = ArenaRect();
		if (UStaticMesh* Br = Env(TEXT("Braciere"))) for (const FIntPoint& Dir : { FIntPoint(-1, -1), FIntPoint(1, -1), FIntPoint(-1, 1), FIntPoint(1, 1) })   // bracieri: l'ultimo punto calpestabile lungo ogni diagonale
			for (int32 r = 7; r >= 2; r--) { const FIntPoint Cn = Lair + Dir * r; if (Walk(Cn)) { Inst(Br, FTransform(FRotator::ZeroRotator, TileToWorld(Cn, 0.f), FVector(1.3f))); break; } }
		// il cancello sigillato nel muro di fondo, dietro il trono: la via verso il blocco successivo (stessa rotazione dei muri del kit)
		if (UStaticMesh* Gt = Env(TEXT("Cancello_Boss"))) { const FIntPoint GT(Lair.X, Lair.Y - 7); const FIntPoint GD(0, -1);
			const float GYaw = FMath::RadiansToDegrees(FMath::Atan2(-(float)GD.X, (float)GD.Y)) + GKitYaw;
			Inst(Gt, FTransform(FRotator(0.f, GYaw, 0.f), TileToWorld(GT, 0.f) + FVector(GD.X, GD.Y, 0) * (Tile * 0.5f - 30.f), FVector(1.f)));
			UE_LOG(LogTemp, Warning, TEXT("[EIDOLON] cancello della tana (%s): X=%.0f Y=%.0f Z=%.0f"), *Gt->GetName(), TileToWorld(GT, 0.f).X, TileToWorld(GT, 0.f).Y, TileToWorld(GT, 0.f).Z); }
		if (UStaticMesh* Os = Env(TEXT("Ossario"))) for (const FIntPoint& O : { FIntPoint(-5, 2), FIntPoint(5, 2), FIntPoint(-3, 5), FIntPoint(4, -4) }) if (Walk(Lair + O)) Inst(Os, FTransform(FRotator(0.f, 37.f * O.X + 11.f * O.Y, 0.f), TileToWorld(Lair + O, 0.f), FVector(1.f)));   // ossa sempre negli stessi punti
	}
	BuildTraps(F, Rooms);
	if (F == 69) BuildVelluto(Rooms);   // il piano delle succubi: reception all'ingresso, salottini, tende di velluto, divanetti
	// walls as runs
	// l'ORLO del baratro: collisione invisibile alta (non si cade) che non blocca la camera (si vede giù); i muri veri non vanno sul vuoto
	if (PitR > 0 || BuchiVuoto.Num() || bMzLava) for (int y = 0; y < MapN; y++) { int run = -1; for (int x = 0; x <= MapN; x++) { const bool W = (x < MapN) && VoidMap[y*MapN+x] != 0 && [&]{ for (int dy=-1; dy<=1; dy++) for (int dx=-1; dx<=1; dx++) if (Walk(FIntPoint(x+dx, y+dy))) return true; return false; }();
		if (W && run < 0) run = x; if (!W && run >= 0) { const float cx = (run + x - 1) / 2.f; AActor* OA = Prop(CubeMesh, FVector((cx - MapN/2) * Tile, (y - MapN/2) * Tile, 180), FVector((x - run) * Tile / 100.f, Tile / 100.f, 4.6f), Wall);
			if (UStaticMeshComponent* OC = OA->FindComponentByClass<UStaticMeshComponent>()) { OC->SetVisibility(false); OC->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore); OC->SetCanEverAffectNavigation(true); } run = -1; } } }
	for (int y = 0; y < MapN; y++) { int run = -1; for (int x = 0; x <= MapN; x++) { const bool W = (x < MapN) && Map[y*MapN+x] == 0 && VoidMap[y*MapN+x] == 0 && !IsNicchia(FIntPoint(x, y)) && [&]{ for (int dy=-1; dy<=1; dy++) for (int dx=-1; dx<=1; dx++) { FIntPoint N(x+dx, y+dy); if (Walk(N)) return true; } return false; }();
		if (W && run < 0) run = x; if (!W && run >= 0) { const float cx = (run + x - 1) / 2.f; AActor* WA = Prop(CubeMesh, FVector((cx - MapN/2) * Tile, (y - MapN/2) * Tile, 180), FVector((x - run) * Tile / 100.f, Tile / 100.f, 4.6f), Wall); if (bKit) if (UStaticMeshComponent* WC = WA->FindComponentByClass<UStaticMeshComponent>()) WC->SetVisibility(false); run = -1; } } }
	// il FONDO del baratro: buio, molto più giù, con qualche luce dei piani di sotto (del colore del bioma) e, in alto, quelle dei piani di sopra
	for (const FBox2D& Bv : BuchiVuoto) {   // sotto ogni affaccio: il fondo buio molto più giù, con le luci dei piani di sotto del colore del bioma
		const FVector Cw = TileToWorld(FIntPoint(FMath::RoundToInt(Bv.GetCenter().X - 0.5f), FMath::RoundToInt(Bv.GetCenter().Y - 0.5f))); const float Lato = (Bv.GetSize().GetMax() + 6.f) * Tile;
		Prop(CubeMesh, Cw + FVector(0, 0, -6000.f), FVector(Lato / 100.f, Lato / 100.f, 1.f), FLinearColor(0.004f, 0.004f, 0.006f), false);
		if (F == 40) { extern void GolaMareSotto(UWorld*, TArray<AActor*>&, const FVector&, float); GolaMareSotto(GetWorld(), FloorActors, Cw + FVector(0, 0, -3200.f), Lato); }   /* (23 nov notte) dal 40 si vede laggiù il mare che dal 41 sta sopra la testa */
		for (int32 k = 0; k < 7; k++) Prop(SphereMesh, Cw + FVector(FMath::FRandRange(-0.4f, 0.4f) * Lato, FMath::FRandRange(-0.4f, 0.4f) * Lato, -FMath::FRandRange(1500.f, 5500.f)), FVector(FMath::FRandRange(0.15f, 0.4f)), BF.Fondo, false);
		if (APointLight* Pl = GetWorld()->SpawnActor<APointLight>(Cw + FVector(0, 0, -2500.f), FRotator::ZeroRotator)) { Pl->PointLightComponent->SetIntensity(40000.f); Pl->PointLightComponent->SetAttenuationRadius(4000.f);
			Pl->PointLightComponent->SetLightColor(BF.Fondo); Pl->PointLightComponent->SetCastShadows(false); FloorActors.Add(Pl); } }
	if (PitR > 0) { const FVector Cw = TileToWorld(PitC); const float Lato = (2 * PitR + 2) * Tile;
		Prop(CubeMesh, Cw + FVector(0, 0, -7000.f), FVector(Lato / 100.f, Lato / 100.f, 1.f), FLinearColor(0.004f, 0.004f, 0.006f), false);
		for (int32 k = 0; k < 22; k++) { const bool bSotto = k < 13; const float Ra = FMath::Sqrt(FMath::FRand()) * PitR * Tile * 0.85f, An = FMath::FRandRange(0.f, 2.f * PI);
			const FVector L = Cw + FVector(FMath::Cos(An) * Ra, FMath::Sin(An) * Ra, bSotto ? -FMath::FRandRange(1500.f, 6000.f) : FMath::FRandRange(1800.f, 7000.f));
			Prop(SphereMesh, L, FVector(FMath::FRandRange(0.15f, 0.45f)), bSotto ? BF.Fondo : FLinearColor(1.f, 0.72f, 0.32f), false); }
		for (int32 k = 0; k < 4; k++) if (APointLight* Pl = GetWorld()->SpawnActor<APointLight>(Cw + FVector(FMath::FRandRange(-1.f, 1.f) * PitR * Tile * 0.5f, FMath::FRandRange(-1.f, 1.f) * PitR * Tile * 0.5f, k < 3 ? -3500.f : 4500.f), FRotator::ZeroRotator)) {
			Pl->PointLightComponent->SetIntensity(k < 3 ? 60000.f : 30000.f); Pl->PointLightComponent->SetAttenuationRadius(6000.f); Pl->PointLightComponent->SetLightColor(k < 3 ? BF.Fondo : FLinearColor(1.f, 0.75f, 0.4f)); Pl->PointLightComponent->SetCastShadows(false); FloorActors.Add(Pl); } }
	// stairs — or, in the final ten floors (LA BOCCA), a mouth of flesh with a rotten winch to lower yourself into
	if (F >= BoccaStart && GolaMesh(TEXT("La_Bocca"))) {
		const FVector M = TileToWorld(StairsDown, 0);
		AActor* B = Prop(GolaMesh(TEXT("La_Bocca")), M, FVector(1.f), FLinearColor(0.4f,0.22f,0.2f)); B->Tags.Add("bocca_mesh");
		AActor* Hook = Prop(CubeMesh, M + FVector(0, 0, 20), FVector(0.3f, 0.15f, 0.5f), FLinearColor(0.25f,0.25f,0.28f)); Interactables.Add({Hook, TEXT("bocca"), FString::Printf(TEXT("Il gancio — Calati nella Bocca (piano %d)"), F + 1)});
		APointLight* L = GetWorld()->SpawnActor<APointLight>(M + FVector(0,0,120), FRotator::ZeroRotator); L->PointLightComponent->SetIntensity(1500); L->PointLightComponent->SetLightColor(FLinearColor(0.6f,0.3f,0.3f)); FloorActors.Add(L);
	} else if (F >= BoccaStart) {
		const FVector M = TileToWorld(StairsDown, 0);
		Prop(CylMesh, M + FVector(0,0,-40), FVector(4.5f, 4.5f, 0.8f), FLinearColor(0.35f,0.2f,0.2f), false);           // gengiva
		Prop(CylMesh, M + FVector(0,0,-200), FVector(3.2f, 3.2f, 4.f), FLinearColor(0.02f,0.01f,0.01f), false);         // gola
		for (int i = 0; i < 16; i++) { const float a = i * PI / 8; Prop(CubeMesh, M + FVector(FMath::Cos(a) * 330, FMath::Sin(a) * 330, 20), FVector(0.25f, 0.25f, 0.6f), FLinearColor(0.85f,0.8f,0.65f), false)->SetActorRotation(FRotator(FMath::RandRange(-20,20), a * 57.3f, FMath::RandRange(-15,15))); } // denti
		for (int i = 0; i < 24; i++) { const float a = FMath::FRandRange(0, 2*PI), r = FMath::FRandRange(500.f, 900.f); Prop(SphereMesh, M + FVector(FMath::Cos(a) * r, FMath::Sin(a) * r, FMath::FRandRange(60.f, 300.f)), FVector(0.5f, 0.35f, 0.6f), FLinearColor(0.3f,0.28f,0.26f), false)->SetActorRotation(FRotator(0, a * 57.3f + 180, 0)); } // volti nella roccia
		Prop(CubeMesh, M + FVector(380, 0, 250), FVector(0.3f, 0.3f, 5.f), FLinearColor(0.08f,0.06f,0.05f))->SetActorRotation(FRotator(0,0,25));  // trave argano
		Prop(CubeMesh, M + FVector(60, 0, 470), FVector(6.5f, 0.25f, 0.25f), FLinearColor(0.08f,0.06f,0.05f));            // braccio
		Prop(CylMesh, M + FVector(0, 0, 250), FVector(0.05f, 0.05f, 4.2f), FLinearColor(0.2f,0.2f,0.22f), false);           // catena
		AActor* Hook = Prop(CubeMesh, M + FVector(0, 0, 60), FVector(0.3f, 0.15f, 0.5f), FLinearColor(0.25f,0.25f,0.28f)); Interactables.Add({Hook, TEXT("bocca"), FString::Printf(TEXT("Il gancio — Calati nella Bocca (piano %d)"), F + 1)});
		APointLight* L = GetWorld()->SpawnActor<APointLight>(M + FVector(0,0,120), FRotator::ZeroRotator); L->PointLightComponent->SetIntensity(1500); L->PointLightComponent->SetLightColor(FLinearColor(0.6f,0.3f,0.3f)); FloorActors.Add(L);
	} else {
	AActor* Dn = Prop(CubeMesh, TileToWorld(StairsDown, 30), FVector(1.6f, 1.6f, 0.6f), FLinearColor(0.1f,0.1f,0.12f));
	Interactables.Add({Dn, TEXT("stairs_down"), bScendiCorda ? FString::Printf(TEXT("La corda sul baratro — Calati al piano %d"), F + 1) : FString::Printf(TEXT("Porta d'uscita — Piano %d"), F + 1)});
	if (Dn) if (UStaticMeshComponent* DnC = Dn->FindComponentByClass<UStaticMeshComponent>()) DnC->SetCollisionEnabled(ECollisionEnabled::QueryOnly);   // il segnaposto non deve far inciampare davanti al buco
	const bool bFunghi = bScendiCorda && (F - 1) / 10 == 1;   /* (15 nov) Bosco Rovesciato: si scende di fungo in fungo (GolaFunghi.cpp) */
	if (bFunghi) {
		if (Dn) if (UStaticMeshComponent* DnC = Dn->FindComponentByClass<UStaticMeshComponent>()) DnC->SetVisibility(false);
		extern FVector GolaFunghiDiscesa(UWorld* W, TArray<AActor*>& FA, const FVector& Orlo, const FVector& Centro, float Rg, int32 F);
		extern void GolaCorrenteAggiungi(UWorld* W, TArray<AActor*>& FA, const FVector& Base, float Raggio, float ZTop);
		extern void GolaFunghiNeon(bool b); GolaFunghiNeon(F >= 16);
		extern void GolaFungoPedana(UWorld* W, TArray<AActor*>& FA, const FVector& Top, float Diam, const FVector& GamboVerso, FRandomStream& R); extern void GolaAncoraAggiungi(UWorld* W, TArray<AActor*>& FA, const FVector& Anello, const FVector& Arrivo);
		const FVector MzOrlo = TileToWorld(StairsDown, 0.f) + FVector(NicchiaDir.X, NicchiaDir.Y, 0) * (Tile * 0.42f);
		int32 MzBest = -1; float MzD = 1e12f; TArray<FBox2D> MzMondo;
		for (const FBox2D& Bv : BuchiVuoto) { const FVector MzA = TileToWorld(FIntPoint(Bv.Min.X, Bv.Min.Y)) - FVector(Tile * 0.5f, Tile * 0.5f, 0), MzB = TileToWorld(FIntPoint(Bv.Max.X, Bv.Max.Y)) - FVector(Tile * 0.5f, Tile * 0.5f, 0);
			MzMondo.Add(FBox2D(FVector2D(MzA.X, MzA.Y), FVector2D(MzB.X, MzB.Y))); const float D2 = FVector2D::DistSquared(MzMondo.Last().GetCenter(), FVector2D(MzOrlo.X, MzOrlo.Y)); if (D2 < MzD) { MzD = D2; MzBest = MzMondo.Num() - 1; } }
		if (MzBest >= 0) {
			const FBox2D& Eb = MzMondo[MzBest]; const FVector MzC(Eb.GetCenter().X, Eb.GetCenter().Y, MzOrlo.Z);
			const FVector MzFondo = GolaFunghiDiscesa(GetWorld(), FloorActors, MzOrlo, MzC, FMath::Min(Eb.GetExtent().X, Eb.GetExtent().Y), F);
			if (Dn) Dn->SetActorLocation(MzFondo + FVector(0, 0, 40.f));
			if (Interactables.Num() && Interactables.Last().Actor == Dn) Interactables.Last().Label = FString::Printf(TEXT("Il fungo più profondo — Scendi al piano %d"), F + 1);
			for (int32 k = 0; k < MzMondo.Num(); k++) if (k != MzBest) {   // negli altri affacci una corrente per attraversare il vuoto
				const FVector2D Cc = MzMondo[k].GetCenter(); const float Rk = FMath::Min(MzMondo[k].GetExtent().X, MzMondo[k].GetExtent().Y); if (Rk < 240.f) continue;
				const float Ak = FMath::FRandRange(0.f, 2.f * PI); const FVector Pk(Cc.X + FMath::Cos(Ak) * Rk * 0.4f, Cc.Y + FMath::Sin(Ak) * Rk * 0.4f, 0.f);   /* a 0,7 a volte finiva sopra il bordo calpestabile */
				GolaCorrenteAggiungi(GetWorld(), FloorActors, FVector(Pk.X, Pk.Y, GolaRilievoQuota(Pk.X, Pk.Y) - 4000.f), FMath::Min(260.f, Rk * 0.45f), GolaRilievoQuota(Pk.X, Pk.Y) + 250.f);
				/* AREA SEGRETA: un fungo altissimo sulla guglia, con un forziere. Da terra l anello e troppo lontano: prima la corrente ti alza, poi il rampino */
				{ const float MzZs = GolaRilievoQuota(Pk.X, Pk.Y) + 1750.f; const FVector MzLed(Cc.X + FMath::Cos(Ak) * Rk * 0.3f, Cc.Y + FMath::Sin(Ak) * Rk * 0.3f, MzZs); FRandomStream MzRsg(F * 97 + k);
				  GolaFungoPedana(GetWorld(), FloorActors, MzLed, 420.f, MzLed + FVector(0, 0, 900.f), MzRsg);
				  GolaAncoraAggiungi(GetWorld(), FloorActors, MzLed + FVector(FMath::Cos(Ak), FMath::Sin(Ak), 0.f) * 190.f + FVector(0, 0, 70.f), MzLed + FVector(0, 0, 10.f));
				  if (AGolaChest* MzCh = GetWorld()->SpawnActor<AGolaChest>(MzLed + FVector(-FMath::Cos(Ak) * 90.f, -FMath::Sin(Ak) * 90.f, 40.f), FRotator(0, FMath::RadiansToDegrees(Ak) + 180.f, 0))) { MzCh->Setup(true, F, false); FloorActors.Add(MzCh); } } }
			GolaAncoraAggiungi(GetWorld(), FloorActors, MzOrlo + FVector(0, 0, 160.f), MzOrlo + FVector(-NicchiaDir.X, -NicchiaDir.Y, 0) * 120.f);   /* dal fondo dei funghi si risale col rampino */ }
	}
	else
	if (bScendiCorda) {   // il palo piantato sull'orlo, la corda arrotolata e il capo che scende nel buio
		if (Dn) if (UStaticMeshComponent* DnC = Dn->FindComponentByClass<UStaticMeshComponent>()) DnC->SetVisibility(false);
		const FVector Orlo = TileToWorld(StairsDown, 0.f) + FVector(NicchiaDir.X, NicchiaDir.Y, 0) * (Tile * 0.42f); const FLinearColor Legno(0.3f, 0.2f, 0.11f), Canapa(0.62f, 0.52f, 0.34f);
		Prop(CylMesh, Orlo - FVector(NicchiaDir.X, NicchiaDir.Y, 0) * 60.f + FVector(0, 0, 70.f), FVector(0.22f, 0.22f, 1.6f), Legno, true);   // il palo
		Prop(CylMesh, Orlo - FVector(NicchiaDir.X, NicchiaDir.Y, 0) * 60.f + FVector(0, 0, 120.f), FVector(0.34f, 0.34f, 0.3f), Canapa, false);   // la corda avvolta
		Prop(CylMesh, Orlo + FVector(0, 0, 40.f), FVector(0.06f, 0.06f, 0.7f), Canapa, false)->SetActorRotation(FRotator(0.f, 0.f, 0.f));   // il capo sull'orlo
		Prop(CylMesh, Orlo + FVector(NicchiaDir.X, NicchiaDir.Y, 0) * 30.f + FVector(0, 0, -1500.f), FVector(0.05f, 0.05f, 30.f), Canapa * 0.8f, false);   // giù nel vuoto
		if (APointLight* Pl = GetWorld()->SpawnActor<APointLight>(Orlo + FVector(0, 0, 180.f), FRotator::ZeroRotator)) { Pl->PointLightComponent->SetIntensity(1800.f); Pl->PointLightComponent->SetAttenuationRadius(800.f); Pl->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.7f, 0.4f)); Pl->PointLightComponent->SetCastShadows(false); FloorActors.Add(Pl); } }
	else CostruisciNicchia(F, Wall);
	}
	// PORTA DELLA TANA: il piano del boss è un piano come gli altri, ma la Chiave del Piano apre la tana (ogni varco attorno all'arena ha la sua porta)
	bLairOpen = false;
	{ const int32 LB = MajorBrainOf(F); if (LB < 0 || !Brains[LB].bAlive) bLairOpen = true; }   // padrone già morto (anche se ucciso mentre vagava): niente porta
	if (bLairFloor && !bLairOpen) { int32 MzAnello = 0, MzDentro = 0; for (int dy = -9; dy <= 8; dy++) for (int dx = -9; dx <= 8; dx++) { const bool MzBordo = dx == -9 || dx == 8 || dy == -9 || dy == 8; if (Walk(Lair + FIntPoint(dx, dy))) { if (MzBordo) MzAnello++; else MzDentro++; } }
		UE_LOG(LogTemp, Warning, TEXT("[Gola] tana del piano %d: %d varchi nell'anello, %d caselle calpestabili dentro, stanze %d"), F, MzAnello, MzDentro, Rooms.Num()); }   /* (15 nov) diagnosi: a volte il collaudo trova 0 porte */
	if (bLairFloor && !bLairOpen) for (int dy = -9; dy <= 8; dy++) for (int dx = -9; dx <= 8; dx++) { if (dx != -9 && dx != 8 && dy != -9 && dy != 8) continue; const FIntPoint T = Lair + FIntPoint(dx, dy); if (!Walk(T)) continue;
		AActor* D = Prop(CubeMesh, TileToWorld(T, 230.f), FVector(Tile / 100.f, Tile / 100.f, 4.6f), FLinearColor(0.16f, 0.12f, 0.1f)); D->Tags.Add("porta_tana");
		Interactables.Add({D, TEXT("lair_door"), TEXT("Porta della Tana — serve la Chiave del Piano")}); }
	AActor* Up = Prop(CubeMesh, TileToWorld(StairsUp, 30), FVector(1.6f, 1.6f, 0.6f), FLinearColor(0.7f,0.7f,0.75f));
	extern bool GolaRivestiOggettoCripte(AActor*, const TCHAR*, double, FVector, double);
	bool bArcoCenere = false;
	if (F == 1 || F == 5 || F == 10) {
		const FVector VersoMuro(IngressoDir.X, IngressoDir.Y, 0);
		bArcoCenere = GolaRivestiOggettoCripte(Up, TEXT("Ritorno"), 240.0,
			VersoMuro * (Tile * 0.5f - 44.f) - FVector(0, 0, 30),
			FMath::RadiansToDegrees(FMath::Atan2((float)IngressoDir.X, -(float)IngressoDir.Y)));
	}
	// porte del piano modellate in Blender: l'arco con le scale che scendono (uscita) e l'arco con la porta (ingresso),
	// addossati a un muro della loro casella come i pezzi del kit (stessa rotazione, quindi gola.KitYaw corregge anche loro)
	{ auto Arch = [&](const FIntPoint& ArT, const TCHAR* ArN, AActor* ArMarker, FIntPoint ArD) {
		UStaticMesh* ArM = Env(ArN); if (!ArM || !ArMarker) return;
		if (Walk(ArT + ArD)) { static const FIntPoint ArDirs[4] = { FIntPoint(1, 0), FIntPoint(-1, 0), FIntPoint(0, 1), FIntPoint(0, -1) }; for (const FIntPoint& ArDd : ArDirs) if (!Walk(ArT + ArDd) && !IsVoid(ArT + ArDd)) { ArD = ArDd; break; } }
		const float ArYaw = FMath::RadiansToDegrees(FMath::Atan2(-(float)ArD.X, (float)ArD.Y)) + GKitYaw;
		AActor* ArA = Prop(ArM, TileToWorld(ArT, 0.f) + FVector(ArD.X, ArD.Y, 0) * (Tile * 0.5f - 30.f), FVector(1.f), Wall * 0.8f, false);   /* (13 nov) pietra del bioma: col materiale di Blender gli archi erano lastre bianche */
		if (ArA) ArA->SetActorRotation(FRotator(0.f, ArYaw, 0.f));
		if (FCString::Strcmp(ArN, TEXT("Scale_Uscita")) == 0) {   // l'anta della porta d'uscita: chiusa finché non la apri con la chiave
			AActor* Lf = Prop(CubeMesh, TileToWorld(ArT, 0.f) + FVector(ArD.X, ArD.Y, 0) * (Tile * 0.5f - 30.f) + FVector(0, 0, 160), FVector(2.6f, 0.18f, 3.2f), FLinearColor(0.16f, 0.1f, 0.06f), false);
			if (Lf) { Lf->SetActorRotation(FRotator(0.f, ArYaw, 0.f)); ExitLeaf = Lf; ExitLeaf0 = Lf->GetActorLocation(); } }
		if (UStaticMeshComponent* ArC = ArMarker->FindComponentByClass<UStaticMeshComponent>()) ArC->SetVisibility(false);
	  };
	  if (!bArcoCenere && (F % 5 == 0 || F == 1)) Arch(StairsUp, TEXT("Porta_Ingresso"), Up, IngressoDir);   // la Pietra del Ritorno sta nel suo arco; negli altri piani all'arrivo non c'è porta: si torna su solo con la corda di risalita
	  if (!bScendiCorda) for (const FInteractable& ArI : Interactables) if (ArI.Kind == TEXT("stairs_down") && ArI.Actor && FVector::Dist2D(ArI.Actor->GetActorLocation(), TileToWorld(StairsDown)) < 50.f) { Arch(StairsDown, TEXT("Scale_Uscita"), ArI.Actor, NicchiaDir); break; }
	} if (F % 5 == 0 || F == 1) Interactables.Add({Up, TEXT("return"), TEXT("Pietra del Ritorno — Torna a Soglia")});
	else if (Up) { if (UStaticMeshComponent* UpC = Up->FindComponentByClass<UStaticMeshComponent>()) { UpC->SetVisibility(false); UpC->SetCollisionEnabled(ECollisionEnabled::NoCollision); } }
	/* (18 dic, unione Eidolon) Pietra del Ritorno: se è ancora il cubo, il segnale d'uscita verso la superficie del GPT di Simone; il cubo resta invisibile per l'interazione */
	if (!bArcoCenere && (F % 5 == 0 || F == 1) && Up) if (UStaticMeshComponent* EidUc = Up->FindComponentByClass<UStaticMeshComponent>()) if (EidUc->IsVisible() && EidUc->GetStaticMesh() == CubeMesh)
		if (UStaticMesh* EidMk = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Eidolon/Modelli/SM_Abyss001_SurfaceExitMarker/SM_Abyss001_SurfaceExitMarker.SM_Abyss001_SurfaceExitMarker"), nullptr, LOAD_NoWarn | LOAD_Quiet)) {
			EidUc->SetVisibility(false); if (AActor* EidA = Prop(EidMk, TileToWorld(StairsUp, 0), FVector(1.f), FLinearColor(1, 1, 1, 0), true)) { EidA->SetActorRotation(FRotator(0.f, FMath::RadiansToDegrees(FMath::Atan2((float)IngressoDir.Y, (float)IngressoDir.X)) + 180.f, 0.f)); EidA->Tags.Add("eidolon"); UE_LOG(LogTemp, Warning, TEXT("[EIDOLON] segnale d'uscita alla Pietra del Ritorno: X=%.0f Y=%.0f"), EidA->GetActorLocation().X, EidA->GetActorLocation().Y); } }
	// bivacco ogni 5 piani
	// ACCAMPAMENTO (area 1): tenda e cassa di rifornimenti; PUNTI DI RACCOLTA in ogni area (erbe, minerali, ossa), una volta per piano
	FIntPoint CasellaFuoco = StairsUp + FIntPoint(2, 0);
	{ auto Vicino = [&](FIntPoint Q) { for (int32 Rr = 0; Rr <= 4; Rr++) for (int32 dy = -Rr; dy <= Rr; dy++) for (int32 dx = -Rr; dx <= Rr; dx++) { const FIntPoint Z = Q + FIntPoint(dx, dy); if (Walk(Z) && Z != StairsUp && Z != StairsUp - IngressoDir) return Z; } return Q; };
	  if (F == 5 || F == 10) CasellaFuoco = Vicino(CasellaFuoco);
      const FIntPoint MzPostoCassa = Vicino(StairsUp + FIntPoint(-2, -2));
      if (F % 5 == 0)
      {
          const FIntPoint MzPrima = CasellaFuoco;
          const bool bMzSicuro = GolaSpostaFuocoCampo(*this, MzPostoCassa, CasellaFuoco);
          UE_LOG(LogTemp, Display, TEXT("[BIVACCO] piano=%d sicuro=%d da=%d,%d a=%d,%d"),
              F, int32(bMzSicuro), MzPrima.X, MzPrima.Y, CasellaFuoco.X, CasellaFuoco.Y);
      }
      extern bool GolaTendaGilda(AActor*, float);
      extern bool GolaRisorsaCenere(AActor*, const TCHAR*);
      FVector MzCentroTenda = FVector::ZeroVector;
      FRotator MzVersoTenda = FRotator::ZeroRotator;
      bool bMzMontata = false;
      if (GolaPosaTendaCampo20(*this, MzPostoCassa, CasellaFuoco, F, MzCentroTenda, MzVersoTenda))
      {
          AActor* MzTenda = Prop(CubeMesh, MzCentroTenda, FVector(3.f, 2.2f, 2.2f), FLinearColor(0.55f, 0.48f, 0.35f));
          if (IsValid(MzTenda))
          {
              MzTenda->SetActorRotation(MzVersoTenda);
              bMzMontata = GolaTendaGilda(MzTenda, float(MzVersoTenda.Yaw));
              // Una tenda assente non deve lasciare una collisione o una parete bianca.
              if (!bMzMontata)
              {
                  MzTenda->SetActorEnableCollision(false);
                  MzTenda->SetActorHiddenInGame(true);
              }
          }
      }
      UE_LOG(LogTemp, Display, TEXT("[CAMPO_POSA] piano=%d tenda=%d centro=%s yaw=%.1f"),
          F, int32(bMzMontata), *MzCentroTenda.ToString(), MzVersoTenda.Yaw);
	  AActor* Cassa = Prop(CubeMesh, TileToWorld(MzPostoCassa, 40), FVector(1.f, 0.7f, 0.7f), FLinearColor(0.45f, 0.32f, 0.16f));
	  if (F <= 10) GolaRivestiOggettoCripte(Cassa, TEXT("Cassone_Base"), 100.0, FVector(0, 0, -40), 0.0);
	  if (Cassa) Interactables.Add({Cassa, TEXT("rifornimenti"), TEXT("Cassa di rifornimenti della Gilda")});
	  static const TCHAR* Tipi[3] = { TEXT("erbe"), TEXT("minerale"), TEXT("ossa") }; static const TCHAR* Lab[3] = { TEXT("Erbe della Gola — Raccogli"), TEXT("Vena di minerale — Scava"), TEXT("Ossa antiche — Raccogli") };
	  static const FLinearColor Cl[3] = { FLinearColor(0.3f, 0.7f, 0.3f), FLinearColor(0.5f, 0.55f, 0.65f), FLinearColor(0.85f, 0.82f, 0.72f) };
	  for (int32 z = 1; z < ZoneRects.Num(); z++) for (int32 k = 0; k < FMath::RandRange(2, 3); k++) { const FIntRect& ZR = ZoneRects[z]; FIntPoint T(FMath::RandRange(ZR.Min.X, ZR.Max.X - 1), FMath::RandRange(ZR.Min.Y, ZR.Max.Y - 1));
		for (int32 t = 0; t < 30 && !Walk(T); t++) T = FIntPoint(FMath::RandRange(ZR.Min.X, ZR.Max.X - 1), FMath::RandRange(ZR.Min.Y, ZR.Max.Y - 1)); if (!Walk(T)) continue;
		const int32 Ty = FMath::RandRange(0, 2);
        // Non perdere un raccolto sotto una tenda e non cambiare la sequenza casuale del piano.
        auto MzRaccoglibile = [&](FIntPoint MzQ)
        {
            if (!Walk(MzQ) || IsVoid(MzQ) || IsNicchia(MzQ) || MzQ == StairsUp || MzQ == StairsDown ||
                MzQ == MzPostoCassa || MzQ == CordaSu || (F % 5 == 0 && MzQ == CasellaFuoco)) return false;
            const FVector MzBase = TileToWorld(MzQ);
            if (bMzMontata && FVector::Dist2D(MzBase, MzCentroTenda) < 240.) return false;
            for (const FInteractable& MzVicino : Interactables)
                if (IsValid(MzVicino.Actor) && FVector::Dist2D(MzBase, MzVicino.Actor->GetActorLocation()) < 140.) return false;
            return true;
        };
        if (!MzRaccoglibile(T))
        {
            const FIntPoint MzOrigine = T;
            bool bMzTrovata = false;
            for (int32 MzR = 1; MzR <= 3 && !bMzTrovata; ++MzR)
                for (int32 MzY = -MzR; MzY <= MzR && !bMzTrovata; ++MzY)
                    for (int32 MzX = -MzR; MzX <= MzR; ++MzX)
                    {
                        if (FMath::Max(FMath::Abs(MzX), FMath::Abs(MzY)) != MzR) continue;
                        const FIntPoint MzQ = MzOrigine + FIntPoint(MzX, MzY);
                        if (!ZR.Contains(MzQ) || !MzRaccoglibile(MzQ)) continue;
                        T = MzQ;
                        bMzTrovata = true;
                        break;
                    }
            if (!bMzTrovata)
            {
                UE_LOG(LogTemp, Warning, TEXT("[CAMPO] piano=%d zona=%d risorsa=%s senza posto"), F, z, Tipi[Ty]);
                continue;
            }
        }
        AActor* Rc = Prop(Ty == 1 ? CubeMesh : CylMesh, TileToWorld(T, 30), Ty == 1 ? FVector(0.8f, 0.8f, 0.6f) : FVector(0.6f, 0.6f, 0.4f), Cl[Ty], false);
		if (IsValid(Rc))
        {
            if (!GolaRisorsaCenere(Rc, Tipi[Ty]))
            {
                UE_LOG(LogTemp, Warning, TEXT("[CAMPO] risorsa=%s ripiego=1"), Tipi[Ty]);
            }
            Interactables.Add({Rc, FString::Printf(TEXT("raccolta:%s"), Tipi[Ty]), Lab[Ty]});
        }
      }
    }
	if (F % 5 == 0) {
		UStaticMesh* FalM = Env(TEXT("Falo_Bivacco"));
		AActor* Fire = FalM ? Prop(FalM, TileToWorld(CasellaFuoco, 0), FVector(1.f), FLinearColor(1, 1, 1, 0), false)
			: Prop(CylMesh, TileToWorld(CasellaFuoco, 10), FVector(1.2f, 1.2f, 0.25f), FLinearColor(1.f,0.5f,0.1f));
		if (F > 10 || !GolaRivestiOggettoCripte(Fire, TEXT("Bivacco"), 210.0, FVector(0, 0, FalM ? 0 : -10), 0.0))
			GolaFiammeFalo(Fire);
		Interactables.Add({Fire, TEXT("fire"), TEXT("Fuoco del bivacco — Riposa")});
		if (APointLight* L = GetWorld()->SpawnActor<APointLight>(TileToWorld(CasellaFuoco, 150), FRotator::ZeroRotator)) {
			L->PointLightComponent->SetIntensity(5000);
			L->PointLightComponent->SetLightColor(FLinearColor(1.f,0.6f,0.25f));
			FloorActors.Add(L);
		}
	}
	// fonte benedetta ogni 3 piani (non nella Caldera: lì l'acqua è ghiaccio)
	// PAGINE DEL DIARIO: frammenti di lore lasciati da un Discensore; si trovano in ordine, scendendo
	if (F % 3 == 0 && !(F >= 31 && F <= 40)) { FIntPoint T = RandomWalkable(); UStaticMesh* FM = GolaMesh(TEXT("Fonte_Benedetta")); AActor* Fonte = Prop(FM ? FM : CylMesh, TileToWorld(T, FM ? 0 : 20), FM ? FVector(1.f) : FVector(1.4f, 1.4f, 0.4f), FLinearColor(0.5f,0.8f,1.f));
		if (F <= 10) GolaRivestiOggettoCripte(Fonte, TEXT("Fonte"), 140.0, FVector(0, 0, FM ? 0 : -20), 0.0);
		Interactables.Add({Fonte, TEXT("fonte"), TEXT("Fonte benedetta — Bevi e riempi le fiasche")}); APointLight* L = GetWorld()->SpawnActor<APointLight>(TileToWorld(T, 120), FRotator::ZeroRotator); L->PointLightComponent->SetIntensity(1800); L->PointLightComponent->SetLightColor(FLinearColor(0.5f,0.8f,1.f)); FloorActors.Add(L); }
	// torches
	for (int i = 0; i < 10; i++) { APointLight* L = GetWorld()->SpawnActor<APointLight>(TileToWorld(RandomWalkable(), 260), FRotator::ZeroRotator); L->PointLightComponent->SetIntensity(2500 * (1.f - Grey)); L->PointLightComponent->SetLightColor(F <= 10 ? FLinearColor(1.f,0.7f,0.4f) : F <= 20 ? FLinearColor(0.5f,1.f,0.6f) : FLinearColor(0.4f,0.6f,1.f)); L->PointLightComponent->AttenuationRadius = 1400; FloorActors.Add(L); }
	// debris props (grabbable)
	for (int i = 0; i < 12; i++) Prop(i % 3 ? CubeMesh : SphereMesh, TileToWorld(RandomWalkable(), 60), FVector(0.4f + FMath::FRand() * 0.3f), Wall * 0.8f, true, true, TEXT("prop"));
	if (F >= 31 && F <= 40) { // criovulcano: cono di ghiaccio al centro, colate congelate, neve che sale
		AActor* V = Prop(CylMesh, TileToWorld(FIntPoint(MapN/2, MapN/2), 0), FVector(6, 6, 7), FLinearColor(0.8f,0.9f,1.f), false); V->Tags.Add("criovulcano");
		for (int i = 0; i < 6; i++) { const float a = i * PI / 3; Prop(CubeMesh, TileToWorld(FIntPoint(MapN/2, MapN/2), 5) + FVector(FMath::Cos(a) * 900, FMath::Sin(a) * 900, 0), FVector(8, 1.2f, 0.1f), FLinearColor(0.55f,0.8f,1.f), false)->Tags.Add("colata_gelo"); }
		APointLight* L = GetWorld()->SpawnActor<APointLight>(TileToWorld(FIntPoint(MapN/2, MapN/2), 700), FRotator::ZeroRotator); L->PointLightComponent->SetIntensity(9000); L->PointLightComponent->SetLightColor(FLinearColor(0.5f,0.8f,1.f)); L->PointLightComponent->AttenuationRadius = 3500; FloorActors.Add(L);
	}
	// Gravità rotta: sassi e cristalli sospesi che non cadono (più scendi, più ce ne sono); dal piano 11 anche piante verso l'alto
	{ const int32 NFloat = F <= 5 ? 0 : 4 + F; const FLinearColor Crystal = F <= 10 ? FLinearColor(1.f,0.6f,0.9f) : F <= 20 ? FLinearColor(0.6f,1.f,0.7f) : F <= 30 ? FLinearColor(0.5f,0.8f,1.f) : FLinearColor(0.9f,0.95f,1.f);
	  for (int i = 0; i < NFloat; i++) { const FIntPoint T = RandomWalkable(); const float Z = FMath::FRandRange(140.f, 380.f); const bool bCrystal = FMath::FRand() < 0.35f;
	    UStaticMesh* FMesh = bCrystal ? GolaMesh(FMath::FRand() < 0.5f ? TEXT("Cristallo_1") : TEXT("Cristallo_2")) : GolaMesh(*FString::Printf(TEXT("Sasso_Fluttuante_%d"), FMath::RandRange(1, 3)));
if (!FMesh && !bCrystal) { static const TCHAR* MzSassi[] = { TEXT("SM_Rockfall01A"), TEXT("SM_Rockfall01C"), TEXT("SM_Rockfall02A") }; const TCHAR* MzN = MzSassi[FMath::RandRange(0, 2)]; FMesh = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/BillemotdonggulLavaTubePack/Mesh/%s.%s"), MzN, MzN), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!FMesh) continue; }   /* (13 nov) niente piu cubi che fluttuano come casse: sasso vero o niente */
	    AActor* A = Prop(FMesh ? FMesh : (bCrystal ? SphereMesh : CubeMesh), TileToWorld(T, Z), FVector(FMath::FRandRange(0.2f, 0.9f) * (FMesh ? 1.2f : 1.f)), FMesh ? FLinearColor(1, 1, 1, 0) : (bCrystal ? Crystal : Wall * 0.9f), false); A->Tags.Add("fluttuante"); A->SetActorRotation(FRotator(FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f)));
	    if (bCrystal) { APointLight* L = GetWorld()->SpawnActor<APointLight>(TileToWorld(T, Z), FRotator::ZeroRotator); L->PointLightComponent->SetIntensity(900); L->PointLightComponent->SetLightColor(Crystal); L->PointLightComponent->AttenuationRadius = 500; L->AttachToActor(A, FAttachmentTransformRules::KeepWorldTransform); FloorActors.Add(L); } }
	  // vegetazione che interagisce: piante carnivore (mordono chi passa) e funghi del Vuoto (attirano gli Spiriti, alzano il Vuoto)
	  if (F >= 11) for (int i = 0; i < 2 + F / 15; i++) { const FIntPoint T = RandomWalkable(); UStaticMesh* MzCarn = GolaMeshPH(TEXT("anthurium_botany_01")); AActor* C = MzCarn ? Prop(MzCarn, TileToWorld(T, 0), FVector(1.6f), FLinearColor(1, 1, 1, 0), false) : Prop(SphereMesh, TileToWorld(T, 40), FVector(0.9f, 0.9f, 0.5f), FLinearColor(0.35f, 0.08f, 0.1f), false);   /* (23 nov) pianta vera al posto della sfera */ C->Tags.Add("pianta_carnivora"); }
	  if (F >= 6) for (int i = 0; i < 1 + F / 12; i++) { const FIntPoint T = RandomWalkable(); AActor* Fu = Prop(CylMesh, TileToWorld(T, 20), FVector(0.5f, 0.5f, 0.3f), FLinearColor(0.4f, 0.35f, 0.55f), false); Fu->Tags.Add("fungo"); APointLight* L = GetWorld()->SpawnActor<APointLight>(TileToWorld(T, 80), FRotator::ZeroRotator); L->PointLightComponent->SetIntensity(400); L->PointLightComponent->SetLightColor(FLinearColor(0.5f, 0.3f, 0.8f)); L->PointLightComponent->AttenuationRadius = 400; FloorActors.Add(L); }
	  /* (18 dic, unione Eidolon) Bosco Rovesciato 11-20: pochi pezzi del bosco del GPT di Simone, senza collisione (non bloccano i percorsi) */
  if (F >= 1 && F <= 20) { static const TCHAR* EidBosco[] = { TEXT("riftroot_tangle"), TEXT("buried_forest_root_arch_refined"), TEXT("hollow_trunk_pin"), TEXT("fern_basin_handwheel") };
    static const TCHAR* EidMiniera[] = { TEXT("QuarryTimberSet"), TEXT("QuarryRailSection"), TEXT("QuarryTimberSet"), TEXT("QuarryRailSection") };   /* MineBorer è una creatura, non un attrezzo */   /* (18 dic) Cripte di Sale: "il Concilio dice che la Gola è solo una miniera" -> attrezzi di miniera di Simone */
    for (int i = 0; i < 4; i++) { const FString EidN = F <= 10 ? EidMiniera[i] : EidBosco[i]; UStaticMesh* EidM = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Eidolon/Modelli/%s/SM_%s.SM_%s"), *EidN, *EidN, *EidN), nullptr, LOAD_NoWarn | LOAD_Quiet);
      if (!EidM) continue; const FIntPoint T = RandomWalkable(); if (AActor* EidA = Prop(EidM, TileToWorld(T, 0), FVector(1.f), FLinearColor(1, 1, 1, 0), false)) { EidA->SetActorRotation(FRotator(0, FMath::FRandRange(0.f, 360.f), 0)); EidA->Tags.Add("eidolon"); { extern FVector GEidolonPrimo; if (i == 0) GEidolonPrimo = EidA->GetActorLocation(); } UE_LOG(LogTemp, Warning, TEXT("[EIDOLON] %s a X=%.0f Y=%.0f"), *EidN, EidA->GetActorLocation().X, EidA->GetActorLocation().Y); } } }
  if (F >= 11) for (int i = 0; i < 6 + F / 3; i++) { const FIntPoint T = RandomWalkable(); UStaticMesh* PM = GolaMeshPH(TEXT("shrub_04")); AActor* Pl = PM ? Prop(PM, TileToWorld(T, 0), FVector(FMath::FRandRange(0.9f, 1.3f)), FLinearColor(1, 1, 1, 0), false) : Prop(CylMesh, TileToWorld(T, 300), FVector(0.08f, 0.08f, 2.4f), FLinearColor(0.15f,0.3f,0.12f), false); if (PM) Pl->SetActorRotation(FRotator(0, FMath::FRandRange(0.f, 360.f), 0));   /* (23 nov) cespuglio vero al posto della pianta di Blender (sfere verdi) */ Pl->Tags.Add("pianta_su"); Pl->Tags.Add("cibo"); } }
	// chests: 1 key chest (big, forced) + small chests + big chests
	{ const int32 NSmall = 16 + F / 2, NBig = 10 + F / 4;
	  for (int i = 0; i < NSmall; i++) { AGolaChest* Ch = GetWorld()->SpawnActor<AGolaChest>(TileToWorld(RandomWalkable(), 30), FRotator(0, FMath::FRandRange(0.f, 360.f), 0)); Ch->Setup(false, F, false); FloorActors.Add(Ch); }
	  for (int i = 0; i < NBig; i++) { AGolaChest* Ch = GetWorld()->SpawnActor<AGolaChest>(TileToWorld(RandomWalkable(), 40), FRotator(0, FMath::FRandRange(0.f, 360.f), 0)); Ch->Setup(true, F, false); FloorActors.Add(Ch); }
	  // la chiave del piano la porta SEMPRE un mostro a caso del piano (regola di design)
	  bKeyOnMob = true; }
GolaStanzeArreda(this, F, Wall);   /* (13 nov) forzieri, bracieri, altari e statue delle stanze fatte a mano */
	// Nav bounds
	ANavMeshBoundsVolume* NB = GetWorld()->SpawnActor<ANavMeshBoundsVolume>(FVector::ZeroVector, FRotator::ZeroRotator);
	if (NB) { NB->GetRootComponent()->SetMobility(EComponentMobility::Movable);  FloorActors.Add(NB);
		// un volume creato a runtime non ha forma (il pennello si costruisce solo nell'editor): gli do una scatola di collisione, così i limiti del navmesh non sono vuoti
		if (UBrushComponent* BC = NB->GetBrushComponent()) { if (!BC->BrushBodySetup) { BC->BrushBodySetup = NewObject<UBodySetup>(BC); BC->BrushBodySetup->AggGeom.BoxElems.Add(FKBoxElem(MapN * Tile + 600.f, MapN * Tile + 600.f, 2000.f)); } BC->UpdateBounds(); UE_LOG(LogTemp, Warning, TEXT("[NAV] limiti %s"), *NB->GetComponentsBoundingBox(true).ToString()); }
		if (UNavigationSystemV1* NS = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld())) { NS->OnNavigationBoundsUpdated(NB); if (!NS->GetDefaultNavDataInstance(FNavigationSystem::DontCreate)) { ANavigationData* ND = NS->GetDefaultNavDataInstance(FNavigationSystem::Create); UE_LOG(LogTemp, Warning, TEXT("[NAV] navmesh creato a runtime: %s"), ND ? *ND->GetName() : TEXT("FALLITO")); } } }
}

// Il segnaposto continua a gestire collisioni e interazione. La mesh figlia
// segue la rotazione dei raccoglibili senza ereditare la scala del segnaposto.
bool GolaRivestiOggettoCripte(AActor* Bersaglio, const TCHAR* Nome, double Larghezza, FVector Offset, double Yaw) {
	if (!Bersaglio) return false;
	UStaticMeshComponent* Segno = Cast<UStaticMeshComponent>(Bersaglio->GetRootComponent());
	if (!Segno || !Segno->IsVisible()) return false;
	extern UStaticMesh* GolaNuovoModello(const TCHAR* Gruppo, const TCHAR* NomeModello);
	UStaticMesh* Modello = GolaNuovoModello(TEXT("Oggetti"), Nome);
	if (!Modello) return false;
	const FBox B = Modello->GetBoundingBox();
	const double Lato = FMath::Max(B.GetSize().X, B.GetSize().Y);
	if (Lato <= 0.01 || Segno->GetComponentScale().GetAbs().GetMin() <= 0.0001) return false;
	const double Scala = Larghezza / Lato;
	const FRotator Rot(0, Yaw, 0);
	FVector Piede(B.GetCenter().X, B.GetCenter().Y, B.Min.Z);
	// Il bivacco è asimmetrico, la luce e il punto di riposo restano sul fuoco.
	if (FCString::Strcmp(Nome, TEXT("Bivacco")) == 0) Piede.X = Piede.Y = 0.0;
	UStaticMeshComponent* Aspetto = NewObject<UStaticMeshComponent>(Bersaglio);
	Aspetto->SetupAttachment(Segno);
	Aspetto->SetAbsolute(false, false, true);
	Aspetto->SetRelativeScale3D(FVector(Scala));
	Aspetto->SetRelativeRotation(Rot);
	Aspetto->SetRelativeLocation((Offset - Rot.RotateVector(Piede * Scala)) / Segno->GetComponentScale());
	Aspetto->SetStaticMesh(Modello);
	Aspetto->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Aspetto->SetCanEverAffectNavigation(false);
	Aspetto->SetCullDistance(Larghezza < 120.0 ? 6000.f : 15000.f);
	Aspetto->RegisterComponent();
	Segno->SetVisibility(false);
	return true;
}

static void GolaFiammeFalo(AActor* Fire) {   /* (13 nov) il braciere vero del kit MedievalDungeon con le sue fiamme (Cascade P_Pit_Fire) */
	extern bool GolaFaloCenere(AActor*);
	if (GolaFaloCenere(Fire)) return;
	if (!Fire) return; UStaticMeshComponent* C = Fire->FindComponentByClass<UStaticMeshComponent>(); if (!C || !C->GetStaticMesh() || C->GetStaticMesh()->GetName() != TEXT("SM_Fire_Pit")) return;
	static UParticleSystem* PS = nullptr; if (!PS) { PS = LoadObject<UParticleSystem>(nullptr, TEXT("/Game/MedievalDungeon/Particles/P_Pit_Fire.P_Pit_Fire"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (PS) PS->AddToRoot(); }
	if (PS) if (UParticleSystemComponent* MzPc = UGameplayStatics::SpawnEmitterAttached(PS, C, NAME_None, FVector(0, 0, 25.f), FRotator::ZeroRotator, EAttachLocation::KeepRelativeOffset, true)) {
		/* (19 nov) il fumo di P_Pit_Fire da vicino era una macchia scura enorme sopra la piazza (foto 08b, 09): via il fumo, restano le fiamme */
		static bool MzLog = false; for (UParticleEmitter* MzEm : PS->Emitters) if (MzEm) { const FString MzN = MzEm->EmitterName.ToString(); if (!MzLog) UE_LOG(LogTemp, Warning, TEXT("[FALO] emettitore %s"), *MzN);
			if (MzN.Contains(TEXT("Smoke"), ESearchCase::IgnoreCase) || MzN.Contains(TEXT("Fumo"), ESearchCase::IgnoreCase)) MzPc->SetEmitterEnable(MzEm->EmitterName, false); } MzLog = true; }
}
static float GolaTaglioEsposizione = 0.f;   /* (13 nov) secondi in cui l esposizione si riallinea di colpo dopo un cambio di luogo */
void AGolaGameMode::EnterFloor(int32 F) {
	bArrivoVerificato = false;
    // Anche il gancio della Bocca e l'argano dopo Continua passano da qui.
    if (F == 101) { EnterFinale(); return; }
    GolaTaglioEsposizione = 1.2f;
    const bool bMzDiscesa = CurrentFloor == 0 || (TracciaDa != 0 && F == FMath::Abs(TracciaDa) + 1);
	if (InInterior()) { for (int32 i = Interactables.Num() - 1; i >= 0; i--) if (InteriorActors.Contains(Interactables[i].Actor)) Interactables.RemoveAt(i); for (AActor* A : InteriorActors) if (IsValid(A)) A->Destroy(); InteriorActors.Empty(); InteriorKind.Empty(); }
	if (AGolaCharacter* Pr = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) Pr->bUltimoRespiroUsato = false; DaysAwayToday = true;   // l'amuleto si ricarica a ogni piano
	if (F > DeepestFloor && DeepestFloor > 0) { FamilyDay(); ChaosStep(); }   // la famiglia cambia a ogni passo avanti nella Gola (non coi giorni: quelli servono solo alle routine)
	GolaMisuraMemoria(TEXT("prima_discesa"), CurrentFloor, FloorActors.Num());
    ClearFloor();
    GolaMisuraMemoria(TEXT("rilascio"), CurrentFloor, FloorActors.Num());
    bKeyOnMob = false; bMappaPiano = false; RinforziPiano = -1;
	if (AGolaCharacter* Pr = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) {   // il prezzo del rito: metà vita per il piano scelto, poi torna
		if (RitoVitaSalvata > 0.f) { Pr->MaxHP = RitoVitaSalvata; RitoVitaSalvata = 0.f; }
		if (F == RitoPianoPenale) { RitoVitaSalvata = Pr->MaxHP; Pr->MaxHP *= 0.5f; Pr->HP = FMath::Min(Pr->HP, Pr->MaxHP); RitoPianoPenale = -1; Msg(TEXT("Il prezzo del rito: su questo piano hai metà della tua vita.")); } } KeyHintT = 0.f; IntroFloor = -1; HuntHintT = FMath::FRandRange(HuntFirstMin, HuntFirstMax); bHuntNear = false; CurrentFloor = F; TimeOnFloor = 0; KillsByTier.Empty(); EcoT = 0; FungoT = 30.f; DeepestFloor = FMath::Max(DeepestFloor, F);
	GolaTam::Aggiorna(this);
	BuildFloorGeometry(F); QuestFloor(F); SettaPiano(F); SuccubiPiano(F);
	if (bLoreOn) GolaIndiziPiano(this);
	if (bLoreOn) GolaPatto::Piano(this);
	{ extern void GolaRocceAiCubi(UWorld* W, TArray<AActor*>& FloorActors, UStaticMesh* Cubo, const TSet<AActor*>& Escludi, int32 Piano); TSet<AActor*> MzInt; for (const FInteractable& Ii : Interactables) if (Ii.Actor) MzInt.Add(Ii.Actor); GolaRocceAiCubi(GetWorld(), FloorActors, CubeMesh, MzInt, F); }   /* (14 nov) i blocchi-cubo visibili diventano massi veri (GolaRocceAiCubi.cpp) */
	// lastra scura sotto tutto il piano: tra le mattonelle si vedevano righe bianche (il cielo sotto il pavimento)
	LastraConBuco(-45.f, 0.5f, FLinearColor(0.02f, 0.018f, 0.016f), false, true, true);   // aperta sotto il baratro (lì si vede il fondo) e sotto la scala d'uscita
	GolaMood(GetWorld(), F, Flags.Contains(TEXT("coppia_morta")));
	BuildFauna(F);
	GolaMisuraMemoria(TEXT("piano"), F, FloorActors.Num());
	GolaSfx2D(this, TEXT("Porta"), 0.8f);
	{ const FString AmbKit = F <= 10 ? TEXT("Sale") : F <= 20 ? TEXT("Bosco") : F <= 30 ? TEXT("Lago") : F <= 40 ? TEXT("Caldera") : F <= 50 ? TEXT("Mare") : F <= 60 ? TEXT("Pietra") : F <= 70 ? TEXT("Sole") : F <= 80 ? TEXT("Tempo") : F <= 90 ? TEXT("Ventre") : TEXT("Bocca");
	  const bool bHasBrace = BraceRoom.Area() > 0; const FVector BraceC = bHasBrace ? TileToWorld(BraceRoom.Min + (BraceRoom.Max - BraceRoom.Min) / 2, 120) : FVector::ZeroVector; StartAmbient(AmbKit, bHasBrace ? &BraceC : nullptr); }
	if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) {
        // La direzione resta quella con più spazio libero. Misura l'appoggio solo
        // dopo lo spostamento in avanti, senza passare dentro la Pietra.
        float BestYaw = 0.f;
        int32 BestRun = -1;
        const FVector MzScala = TileToWorld(StairsUp);
        for (int32 d = 0; d < 8; ++d)
        {
            const float Yw = d * 45.f;
            const FVector Dv = FRotator(0, Yw, 0).Vector();
            int32 Run = 0;
            for (int32 k = 1; k <= 8; ++k)
            {
                if (!IsWalkableWorld(MzScala + Dv * Tile * k)) break;
                ++Run;
            }
            if (Run > BestRun) { BestRun = Run; BestYaw = Yw; }
        }
        const FVector MzDirezione = FRotator(0, BestYaw, 0).Vector();
        const float MzPassi = BestRun >= 2 ? FMath::Min(2.f, BestRun - 0.5f) : 0.f;
        FVector MzCentro;
        auto MzProvaArrivo = [&](FVector MzPiede)
        {
            if (!IsWalkableWorld(MzPiede)) return false;
            MzPiede.Z = GolaRilievoQuota(MzPiede.X, MzPiede.Y);
            return GolaAppoggioArrivo(P, MzPiede, false, MzCentro);
        };
        bool bMzAppoggio = MzProvaArrivo(MzScala + MzDirezione * Tile * MzPassi);
        if (!bMzAppoggio && BestRun >= 1) bMzAppoggio = MzProvaArrivo(MzScala + MzDirezione * Tile);
        if (!bMzAppoggio && MzPassi > 0.f) bMzAppoggio = MzProvaArrivo(MzScala);
        for (int32 MzDir = 0; !bMzAppoggio && MzDir < 4; ++MzDir)
            bMzAppoggio = MzProvaArrivo(MzScala + FRotator(0, MzDir * 90.f, 0).Vector() * Tile);
        if (!bMzAppoggio) UE_LOG(LogTemp, Warning, TEXT("[ARRIVO] appoggio non verificato al piano %d, ripiego sulla scala"), F);
        AppoggioScelto = bMzAppoggio ? MzCentro : FVector::ZeroVector;
        const bool bMzCollocato = bMzAppoggio ? P->SetActorLocation(MzCentro) : P->SetActorLocation(TileToWorld(StairsUp, 140));
		P->bHasFloorKey = false;
		bArrivoVerificato = bMzCollocato && bMzAppoggio;
        if (bArrivoVerificato && F >= 1 && F <= 100)
		{
			if (TracciaDa != 0 && F == FMath::Abs(TracciaDa) + 1)
			{
				if (TracciaDa > 0) GolaTraccia(FString::Printf(TEXT("uscita_giocata %d"), TracciaDa));
				else GolaTraccia(FString::Printf(TEXT("discesa_avamposto %d"), -TracciaDa));
			}
			GolaTraccia(FString::Printf(TEXT("ingresso %d"), F));
            if (bMzDiscesa && P->UIState == 3 && FinFase == 0 &&
                !FParse::Param(FCommandLine::Get(), TEXT("collaudo")) &&
                !FParse::Param(FCommandLine::Get(), TEXT("provadiscesa")))
                SaveGame(TEXT("automatico"));
		}
		TracciaDa = 0;
        // Tornando al Velluto gli abitanti sono amici e la resa non si ripete.
        if (F == 69 && bVellutoVinto) P->bHasFloorKey = true;
        RevealAround(MzScala);
        P->SetActorRotation(FRotator(0, BestYaw, 0));
        if (APlayerController* PCf = Cast<APlayerController>(P->GetController())) PCf->SetControlRotation(FRotator(-12.f, BestYaw, 0));
        if (bMzCollocato && FVector::Dist2D(P->GetActorLocation(), MzScala) > 1.) RevealAround(P->GetActorLocation());
		// ATTI DELLA STORIA: un messaggio quando entri per la prima volta in un blocco
		{ static const TCHAR* Acts[] = { TEXT("ATTO I — LE CRIPTE DI SALE. Il Concilio dice che la Gola è solo una miniera. Le lapidi dicono altro."), TEXT("ATTO II — IL BOSCO ROVESCIATO. Qui gli alberi crescono verso il basso, e qualcosa cresce verso di te."), TEXT("ATTO II — IL LAGO. L'acqua ricorda chi vi è annegato. Non bere."), TEXT("ATTO II — LA CALDERA BIANCA. Il vulcano erutta ghiaccio. Il fuoco è freddo. La tua sete raddoppia."), TEXT("ATTO III — IL MARE PENSILE. L'oceano è sul soffitto. La pioggia sale."), TEXT("ATTO III — LA SELVA DI PIETRA VIVA. La roccia respira. Le statue erano Discensori."), TEXT("ATTO III — IL SOLE NERO. La luce fa buio. Le ombre camminano da sole. Il tuo nome comincia a sfaldarsi."), TEXT("ATTO IV — IL ROVESCIO DEL TEMPO. Le cure feriscono, le ferite curano. Tuo nonno ti aspetta più giù, ed è un bambino."), TEXT("ATTO IV — IL VENTRE. Carne. Respiro. Ti stai facendo digerire e ti senti a casa."), TEXT("ATTO V — LA BOCCA. Non si scende: ci si cala. Ogni piano ti chiede un ricordo. Il fondo chiede il resto.") };
		  const int32 Blk = FMath::Clamp((F - 1) / 10, 0, 9); const FString Fl = FString::Printf(TEXT("atto_%d"), Blk); if (!Flags.Contains(Fl)) { Flags.Add(Fl); Msg(Acts[Blk]); for (auto& N : Npcs) if (Blk >= 3) FGolaNpcBrain::Event(N, "boss_ucciso", 0.3f, TEXT("è sceso oltre ogni limite"), View()); } }
		if (F > RankMaxFloor(P->Rank)) { Msg(FString::Printf(TEXT("Piano %d — oltre il tuo rango. La Gilda non ti coprirà."), F)); if (F == RankMaxFloor(P->Rank) + 1) AddCrime(TEXT("discesa_illegale"), 1, false, FVector::ZeroVector); }
		{ static const TCHAR* Bio[] = { TEXT("Le Cripte di Sale"), TEXT("Il Bosco Rovesciato"), TEXT("Il Lago degli Annegati"), TEXT("La Caldera Bianca"), TEXT("Il Mare Sepolto"), TEXT("La Pietra che Respira"), TEXT("Il Sole Nero"), TEXT("Il Tempo Rotto"), TEXT("Il Ventre"), TEXT("La Bocca") };
		  ShowArea(FString::Printf(TEXT("PIANO %d"), F), FString(Bio[FMath::Clamp((F - 1) / 10, 0, 9)]) + (GolaCieloAperto(F) ? TEXT("  ·  un cielo rubato") : TEXT(""))); }
	}
	// i mostri si spargono in proporzione allo spazio calpestabile: una sala grande ne ha tanti, un corridoio pochi.
	// Così resta vuota solo qualche zona piccola, ogni tanto (il caso), e non le sale enormi
	int32 Calp = 0; for (uint8 c : Map) if (c != 0) Calp++;
	const int32 N = F == 69 ? FMath::Clamp(FMath::RoundToInt(Calp / 55.f * 0.25f), 40, 90) : FMath::Clamp(FMath::RoundToInt(Calp / 55.f * (1.f + F / 120.f)), 34, 520);   /* il Velluto è affollato ma non troppo: con 886 succubi Unreal si piantava (ognuna ha i suoi gruppetti) */ for (int i = 0; i < N; i++) SpawnMob(F, false);   // il Velluto è affollato
	UE_LOG(LogTemp, Log, TEXT("[Gola] piano %d: %d caselle calpestabili, %d mostri"), F, Calp, N);
	if (F != 69) { MediaMostri = (MediaMostri * MediaN + N) / (MediaN + 1); MediaN = FMath::Min(MediaN + 1, 50); }   // la soglia della caccia dei padroni: 12 piani di mostri, in media
	for (FBossBrain& MzBak : Brains) GolaBakunawa::Fissa(MzBak);
	BossSestoPiano(F); BossTanaCristalli(F);   // il padrone al sesto piano del blocco (regola di Brendon) e i cristalli di minerale nella tana
	MedicoGolaSpawn(F);   // a volte un medico della peste in una zona tranquilla (1 su 5, 1 su 50 nei piani dei padroni)
	if (F == 69) {   // il VELLUTO: la tana delle succubi ha il suo bancone, si beve anche qui (richiesta di Brendon)
		const FIntPoint VlBt0 = StairsUp + FIntPoint(2, 2); FIntPoint VlBt = VlBt0; for (int32 VlT = 0; VlT < 40 && !Walk(VlBt); VlT++) VlBt = StairsUp + FIntPoint(FMath::RandRange(-4, 4), FMath::RandRange(-4, 4));
		if (Walk(VlBt)) { Prop(CubeMesh, TileToWorld(VlBt, 55), FVector(2.4f, 0.8f, 1.1f), FLinearColor(0.28f, 0.03f, 0.08f));
			for (int32 VlBv = 0; VlBv < 3; VlBv++) { AActor* VlBo = Prop(CubeMesh, TileToWorld(VlBt, 130) + FVector(-70.f + VlBv * 70.f, 0, 0), FVector(0.14f, 0.14f, 0.4f), VlBv == 2 ? FLinearColor(0.45f, 0.02f, 0.1f) : FLinearColor(0.6f, 0.55f, 0.65f), false);
				Interactables.Add({ VlBo, FString::Printf(TEXT("bevi:%d"), VlBv), FString::Printf(TEXT("Il bancone del Velluto — %s"), VlBv == 0 ? TEXT("birra (5)") : VlBv == 1 ? TEXT("grappa (12)") : TEXT("vino rosso come le labbra (15)")) }); } } }
	if (bKeyOnMob) {   // IL PORTACHIAVI (richiesta di Brendon): un mostro "un po' più speciale", più forte di quelli base, lontano dall'arrivo; lo trovi con le orme o con la mappa del piano
		TArray<AGolaFoe*> Can; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bBoss && !It->bMini && It->bHostile && !It->bGuard && !It->bPhantom && FVector::Dist2D(It->GetActorLocation(), TileToWorld(StairsUp)) > 4000.f) Can.Add(*It);
		if (Can.Num() == 0) for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bBoss && !It->bMini && It->bHostile && !It->bGuard) Can.Add(*It);
		Can.Sort([](const AGolaFoe& A, const AGolaFoe& B) { return A.Def.Tier > B.Def.Tier; }); const int32 Top = FMath::Max(1, Can.Num() / 4);   // tra i più forti del piano
		if (Can.Num()) { AGolaFoe* Pc = Can[FMath::RandRange(0, Top - 1)]; Pc->bCarriesKey = true; Pc->bPortaChiave = true;
			Pc->MaxHP *= 3.f; Pc->HP = Pc->MaxHP; for (auto& A : Pc->Def.Attacks) A.Damage *= 1.3f; Pc->Def.Scale *= 1.25f; Pc->Def.Aura = FLinearColor(1.f, 0.78f, 0.22f); Pc->Ricostruisci(); } }
	PianoMappaEIndizi();
	GolaBakunawa::Piano(this);
	if (bRimescolaVaganti && F > 0) { bRimescolaVaganti = false; RimescolaVaganti(); }   /* (13 nov) a ogni ingresso nel dungeon */
	for (int b = 0; b < Brains.Num(); b++) if (Brains[b].bAlive && Brains[b].Floor == F && !Brains[b].bTraveling) SpawnBossActor(b);
	for (int b = 0; b < Brains.Num(); b++) if (Brains[b].bAlive && Brains[b].bVagante && F == Brains[b].LairFloor && Brains[b].Floor != F)
		Msg(FString::Printf(TEXT("La tana è vuota. %s vaga in uno dei piani del suo blocco, evoluto: prima o poi lo incontrerai."), *Bosses[b].Name));
	SpawnNemeses(F); PrincipeSpawn(F);
	if (F % 10 == 0) { const int32 B = MajorBrainOf(F); if (B >= 0 && Brains[B].bAlive && Brains[B].Floor != F) Msg(FString::Printf(TEXT("La tana è vuota: %s è a caccia nel blocco. Aprila con la Chiave del Piano e tornerà — oppure trovalo prima tu (Bussola di Sangue: B)."), *Bosses[B].Name)); }
	else if (F % 5 == 0) { const int32 B = MiniBrainOf(F); if (B >= 0 && Brains[B].bAlive) Msg(TEXT("Qualcosa di grosso si aggira su questo piano.")); }
	GolaDubbioPiano(this);
}

void AGolaGameMode::SpawnMob(int32 F, bool bNearPlayer) {
	// spawn rate del piano (costante) x equilibrio ecologico (variabile): più predatori morti -> più prede; più prede morte -> più predatori attirati dalle carogne
	auto Wt = [&](const FGolaMobDef& M) { if (F == 69 && !(M.Name.Contains(TEXT("Succub")) || M.Name == TEXT("Matrona del Velluto"))) return 0.f;   // al Velluto ci sono solo loro
		const float B = PreyBoost(); return M.Weight(F) * (M.Tier <= 2 ? B : 1.f / B); };
	static const bool bMzNoMostri = FParse::Param(FCommandLine::Get(), TEXT("nomostri")); if (bMzNoMostri) return;   /* (24 nov) -nomostri: prova delle prestazioni senza i mostri comuni */
	float Total = 0; for (auto& M : Mobs) Total += Wt(M); if (Total <= 0) return;
	float R = FMath::FRand() * Total; int32 Pick = 0; for (int i = 0; i < Mobs.Num(); i++) { R -= Wt(Mobs[i]); if (R <= 0) { Pick = i; break; } }
	FIntPoint T = RandomWalkable(); if (FVector::Dist2D(TileToWorld(T), TileToWorld(StairsUp)) < 600) T = RandomWalkable();
	AGolaFoe* Foe = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(TileToWorld(T, 120)));
	if (!Foe) return; Foe->Init(Mobs[Pick], F, FMath::FRand() < GolaEliteChance(F));
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (P && P->Vuoto >= 50 && FMath::FRand() < 0.25f && P->LacerLevel() < 4) { Foe->bPhantom = true; Foe->Def.Tint = FLinearColor(0.5f,0.5f,0.6f,0.5f); }
	Foe->FinishSpawning(FTransform(TileToWorld(T, 120)));
	if (bNearPlayer && P) { Foe->Aware = EGolaAware::Caccia; Foe->LastKnown = P->GetActorLocation(); Foe->SearchT = 25.f; }   // mandato a cercarti: sa più o meno dove sei
	// un capo non arriva mai da solo: la sua banda lo segue (gregari del clan; il re porta anche un capo)
	const FGolaMobDef& D = Mobs[Pick];
	if (D.Leadership > 0 && !D.Clan.IsEmpty()) {
		const int32 NG = D.Rank >= 2 ? FMath::RandRange(6, 9) : FMath::RandRange(3, 5);
		TArray<int32> Grunts, Chiefs; for (int32 i = 0; i < Mobs.Num(); i++) if (Mobs[i].Clan == D.Clan && F >= Mobs[i].MinFloor - 6 && F <= Mobs[i].MaxFloor + 6) { if (Mobs[i].Rank == 0) Grunts.Add(i); else if (Mobs[i].Rank == 1) Chiefs.Add(i); }   // solo gregari che vivono a questa profondità
		auto Escort = [&](int32 Idx, float Ang) { const FVector Loc = TileToWorld(T, 120) + FRotator(0, Ang, 0).Vector() * FMath::FRandRange(220.f, 420.f);
			AGolaFoe* G = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(Loc)); if (!G) return; G->Init(Mobs[Idx], F, FMath::FRand() < GolaEliteChance(F)); G->Leader = Foe; G->FinishSpawning(FTransform(Loc)); };
		for (int32 k = 0; k < NG && Grunts.Num(); k++) Escort(Grunts[FMath::RandRange(0, Grunts.Num() - 1)], 360.f * k / NG);
		if (D.Rank >= 2) for (int32 k = 0; k < 2 && Chiefs.Num(); k++) Escort(Chiefs[0], 90.f + 180.f * k);
		if (D.Rank >= 2) { const bool bLei = D.Name.StartsWith(TEXT("Matrona")) || D.Name.StartsWith(TEXT("Regina")) || D.Name.EndsWith(TEXT("a")); Msg(FString::Printf(TEXT("Tamburi nel buio. %s %s è %s con la sua corte."), bLei ? TEXT("La") : TEXT("Il"), *D.Name, bLei ? TEXT("scesa") : TEXT("sceso"))); }   // «Il Matrona... è sceso» suonava sbagliato
	}
}
void AGolaGameMode::GolaMoodRefresh() { GolaMood(GetWorld(), CurrentFloor, Flags.Contains(TEXT("coppia_morta"))); }
void AGolaGameMode::SpawnBossActor(int32 B) {
	const FGolaBossDef& D = Bosses[Brains[B].Index];
	FIntPoint T = (!D.bMini && CurrentFloor == Brains[B].LairFloor) ? Lair : RandomWalkable();
	if (T != Lair || D.bMini) {   // un padrone in giro per i piani non nasce addosso a te: la partita lunga dell'8 nov moriva 3 volte di fila all'arrivo (Gashadokuro a 3 m dalla porta)
		const APawn* Pp = UGameplayStatics::GetPlayerPawn(this, 0); const FVector PL = Pp ? Pp->GetActorLocation() : TileToWorld(StairsUp);
		// almeno 250 m da te e dall'arrivo se il piano lo consente (richiesta di Brendon), altrimenti il punto più lontano trovato
		auto Lontano = [&](FIntPoint Q) { return FMath::Min(FVector::Dist2D(TileToWorld(Q), TileToWorld(StairsUp)), FVector::Dist2D(TileToWorld(Q), PL)); };
		FIntPoint Best = T; float BestD = Lontano(T);
		for (int32 k = 0; k < 80 && BestD < 25000.f; k++) { const FIntPoint Q = RandomWalkable(); const float Dq = Lontano(Q); if (Dq > BestD) { BestD = Dq; Best = Q; } }
		T = Best; UE_LOG(LogTemp, Warning, TEXT("[Gola] padrone %s: comparsa a %.0f m da te e dall'arrivo (tu a %s, arrivo %s)"), *D.Name, BestD / 100.f, *PL.ToCompactString(), *TileToWorld(StairsUp).ToCompactString()); }
	extern FVector GolaStanzaBoss(AGolaGameMode*, const FString&, int32); const FVector MzSpL = (!D.bMini && T == Lair) ? GolaStanzaBoss(this, D.Name, D.LairFloor) + FVector(0.f, 650.f, 160.f) : TileToWorld(T, 160);   /* (28 nov) nella tana: la stanza del padrone sempre uguale */
	AGolaFoe* Foe = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(MzSpL), nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn);   // mai dentro la scenografia
	Foe->InitBoss(D, CurrentFloor);
	Foe->FinishSpawning(FTransform(MzSpL)); if (!D.bMini) BossApplicaStadi(Foe, B); ActiveBoss = Foe; BossBarName = Foe->BossName + Foe->BossTitolo;   // gli stadi (fino a 3 evoluzioni) dopo la nascita: Build fuori dal Tick
	Msg(FString::Printf(TEXT("%s%s è qui."), *Foe->BossName, *Foe->BossTitolo));
	if (!D.bMini && D.LairFloor != 70 && T == Lair && Brains[B].Stadio() > 0) {   // tornato nella tana già evoluto: lo trovi chino sui resti, a mangiare
		for (int32 k = 0; k < 3; k++) { const FVector Rl = TileToWorld(T, 0) + FVector(FMath::FRandRange(-260.f, 260.f), FMath::FRandRange(-260.f, 260.f), 2.f);
			Prop(CubeMesh, Rl, FVector(FMath::FRandRange(1.f, 1.8f), FMath::FRandRange(0.6f, 1.2f), 0.04f), FLinearColor(0.3f, 0.02f, 0.02f), false); Prop(SphereMesh, Rl + FVector(0, 0, 20), FVector(0.45f, 0.35f, 0.3f), FLinearColor(0.78f, 0.74f, 0.66f), false); }
		Msg(FString::Printf(TEXT("%s è chino sui resti di qualcosa. Mastica. Ti sente, e alza la testa."), *Foe->BossName)); }
	if (D.LairFloor == 100 && CurrentFloor == 100) CoppiaInizia(Foe, MzSpL);   // con Erebo c'è sempre Nyx
}

// ---------------- World sim: wandering + evolution ----------------
int32 AGolaGameMode::MajorBrainOf(int32 F) const { for (int i = 0; i < Brains.Num(); i++) if (!Bosses[i].bMini && F >= Brains[i].BlockMin() && F <= Brains[i].BlockMax()) return i; return -1; }
int32 AGolaGameMode::MiniBrainOf(int32 F) const { for (int i = 0; i < Brains.Num(); i++) if (Bosses[i].bMini && F >= Bosses[i].LairFloor - 4 && F <= Bosses[i].LairFloor + 5) return i; return -1; }
void AGolaGameMode::AddEvo(int32 B, float Pts) {   // l'evoluzione IN GIRO (la prima delle tre): solo mentre vaga o è in viaggio, mai dalla tana
	if (B < 0 || Brains[B].bEvolved || !Brains[B].bAlive) return; FBossBrain& Br = Brains[B];
	if (!(Br.bRoaming || Br.bTraveling || Br.Floor != Br.LairFloor)) return;
	Br.Evo += Pts; if (Br.Evo >= 60) { Br.bEvolved = true; Msg(TEXT("Qualcosa nell'abisso è cambiato.")); } }   // requisito raggiunto: l'evoluzione si vedrà in combattimento, a fine barra (BossFineBarra)

// PADRONI (regole di Brendon, 8 nov): restano nella tana finché nel loro blocco non hai ucciso quanti mostri ci sono in 12 piani;
// poi una sola caccia sul tuo piano; se non lo uccidi torna nella tana e ci resta, e lì evolve mangiando mostri e cristalli di minerale.
// Al sesto piano del blocco compare comunque due volte (la prima fissa: la prima volta che ci arrivi). Niente di tutto questo per Erebo e Nyx (blocco 91-100).
void AGolaGameMode::WorldTick(float Dt, AGolaCharacter* P) {
	for (int b = 0; b < Brains.Num(); b++) {
		FBossBrain& B = Brains[b]; if (!B.bAlive || Bosses[b].bMini || B.bVagante) continue;   /* il vagante resta dove lo ha messo RimescolaVaganti */
		const bool bPlayerInBlock = CurrentFloor >= B.BlockMin() && CurrentFloor <= B.BlockMax();
		if (B.bTraveling) { B.TravelT -= Dt; if (B.TravelT <= 0) { B.bTraveling = false; B.Floor = B.Dest; B.bRoaming = (B.Floor != B.LairFloor); B.RoamT = FMath::FRandRange(120.f, 180.f);
				if (B.Floor == B.LairFloor && B.bCaccia) { B.bCaccia = false; B.bInTana = true; }   // la caccia è finita: d'ora in poi resta nella tana
				if (B.Floor == CurrentFloor) { SpawnBossActor(b); } else if (bPlayerInBlock) Msg(TEXT("Un ruggito sale dal basso...")); } continue; }
		if (B.bRoaming) { B.RoamT -= Dt; if (FMath::FRand() < Dt * 0.1f) AddEvo(b, 5); /* divora i mostri del piano */
			if (B.Floor != CurrentFloor && FMath::FRand() < Dt * 0.004f) B.Umani++;   // dove non lo vedi, a volte trova un Discensore smarrito
			if (B.RoamT <= 0) { B.bRoaming = false; B.bTraveling = true; B.Dest = B.LairFloor; B.TravelT = 8.f * FMath::Max(1, FMath::Abs(B.Dest - B.Floor)); if (B.Floor == CurrentFloor && ActiveBoss && ActiveBoss->BossName == Bosses[b].Name && !ActiveBoss->bDead) { ActiveBoss->Destroy(); ActiveBoss = nullptr; BossBarName.Empty(); Msg(TEXT("...si allontana, verso la sua tana.")); } } continue; }
		if (CurrentFloor == B.LairFloor && B.Floor == B.LairFloor && bLairOpen) { B.Restless = 0; continue; }   // tana aperta e tu sei lì: niente evoluzioni durante lo scontro
		// NELLA TANA, dopo la caccia: altre due evoluzioni. Il tempo passa mentre sei nel suo blocco, non mentre sei sul suo piano.
		if (B.bInTana && B.Floor == B.LairFloor && bPlayerInBlock && CurrentFloor != B.LairFloor) {
			if (!B.bEvoMostri) { B.Mangiati += Dt / 30.f; if (B.Mangiati >= 25.f) BossEvolviTana(b, false); }
			if (!B.bEvoMinerali && B.Cristalli > 0) { B.Minerali += Dt / 40.f; if (B.Minerali >= 18.f) BossEvolviTana(b, true); } }
		if (B.LairFloor > 96) continue;   // Erebo e Nyx non escono dalla loro tana
		// LA CACCIA: solo dopo SogliaCaccia() uccisioni nel suo blocco, una volta sola
		if (!B.bInTana && !B.bCaccia && bPlayerInBlock && B.Floor == B.LairFloor && CurrentFloor != B.LairFloor && B.KillsBlock >= SogliaCaccia()) {
			B.CheckT -= Dt; if (B.CheckT <= 0) { B.CheckT = 20; B.bCaccia = true; B.bTraveling = true; B.Dest = CurrentFloor; B.TravelT = 8.f * FMath::Max(1, FMath::Abs(B.Dest - B.Floor));
				Msg(FString::Printf(TEXT("Hai sparso troppo sangue in questo blocco. %s ne ha sentito l'odore: sta salendo verso di te."), *Bosses[b].Name)); } }
	}
}
void AGolaGameMode::OnKill(AGolaFoe* F) {
	Kills++; KillsByTier.FindOrAdd(F->Def.Tier)++;
	{ extern void GolaStorieUccisione(AGolaGameMode*, const FString&); GolaStorieUccisione(this, F->Def.Name); }   /* (21 nov) "quando uccidi <nome>" delle storie */
	if (F->bCarriesKey) { F->bCarriesKey = false; DropKey(F->GetActorLocation()); }   // la chiave cade a terra: raccoglila
	else if (bKeyOnMob && !KeyDrop.IsValid()) {   // pietà: dopo 12 uccisioni sul piano senza chiave, il portatore l'ha persa nella mischia e la lascia cadere questo mostro
		int32 FK = 0; for (auto& Kv : KillsByTier) FK += Kv.Value; AGolaCharacter* PK = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
		if (FK >= 25 && PK && !PK->bHasFloorKey) {   /* pietà più tardi (prima 12): ora il portachiavi si trova con le orme e la mappa del piano */ for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) It->bCarriesKey = false; DropKey(F->GetActorLocation()); Msg(TEXT("Qualcosa tintinna tra i resti: la chiave del piano.")); } }
	const int32 B = MajorBrainOf(CurrentFloor); if (B >= 0) { Brains[B].Restless += F->bElite ? 15 : 6; Brains[B].KillsBlock++; }   // la caccia del padrone parte dopo SogliaCaccia() uccisioni nel suo blocco
	// drops
	static const TCHAR* Mats[] = { TEXT("Sale nero"), TEXT("Osso cavo"), TEXT("Zanna"), TEXT("Spora"), TEXT("Seta"), TEXT("Campana rotta"), TEXT("Brina eterna"), TEXT("Rame del mare"), TEXT("Pelle di pietra"), TEXT("Lanterna nera"), TEXT("Cenere di tempo"), TEXT("Carne del Ventre"), TEXT("Grigio della Bocca") };
	const int32 Mi = CurrentFloor <= 30 ? FMath::Clamp((CurrentFloor - 1) / 5, 0, 5) : FMath::Clamp(6 + (CurrentFloor - 31) / 10, 6, 12); if (FMath::FRand() < 0.45f) { Materials.FindOrAdd(Mats[Mi])++; Msg(FString::Printf(TEXT("+1 %s"), Mats[Mi])); }
}
void AGolaGameMode::OnFoeDied(AGolaFoe* F) {
	if (!F || F == FinAbel.Get() || F == FinDuelloMira.Get()) return; // il karma della scelta non cambia per la morte di Abel
	if (GolaTam::GiaCaduto(this, F)) return;
	extern bool GolaArenaAttiva();
	extern bool GolaStanzaBossDentro(const FVector&);
	if (F->bBoss && F->bDead && CurrentFloor >= 10 && CurrentFloor < 100 && CurrentFloor % 10 == 0
		&& bLairOpen && !GolaArenaAttiva() && GolaStanzaBossDentro(F->GetActorLocation()))
	{
		const int32 MzIndiceTana = MajorBrainOf(CurrentFloor);
		if (Brains.IsValidIndex(MzIndiceTana) && F->BrainIdx == MzIndiceTana && Brains[MzIndiceTana].bAlive)
			GolaTraccia(FString::Printf(TEXT("padroni_sconfitti %d"), CurrentFloor));
	}
	if (CurrentFloor == 100 && F->bDead && bLairOpen && !GolaArenaAttiva() && GolaStanzaBossDentro(F->GetActorLocation()))
	{
		if (F == CoppiaNyx.Get()) Flags.Add(TEXT("duello_nyx"));
		if (F == CoppiaErebo.Get()) Flags.Add(TEXT("duello_erebo"));
	}
	if (F && !F->bGuard) { const FString Nm = F->BossName.IsEmpty() ? F->Def.Name : F->BossName; const bool bNew = !BestiaryKills.Contains(Nm); BestiaryKills.FindOrAdd(Nm)++; if (bNew) { BestiaryInfo.Add(Nm, FString::Printf(TEXT("%d|%s"), (int32)F->Def.Fam, F->Def.Voice.Num() ? *F->Def.Voice[0] : TEXT(""))); Msg(FString::Printf(TEXT("Nuova voce nel bestiario: %s (L)"), *Nm)); } }
	NemesisOnFoeDied(F); SewerFoeDied(F); if (F && F->Def.Name == TEXT("Principe Calen")) PrincipeMorto(Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)));
	if (F && F->bCarriesKey) { F->bCarriesKey = false; DropKey(F->GetActorLocation()); }   // ucciso da un altro mostro o da una trappola: la chiave cade lo stesso
	if (F && F->bHostile && Cast<AGolaCharacter>(F->LastHitter)) QuestKill(F);
	if ((F->bBoss || F->bMini) && bExamActive) { Flags.Add("exam_done"); Msg(TEXT("Hai la zanna del guardiano. Torna da Orwen.")); }
	// Il primo caduto non conclude il duello. Conservare il padrone vivo anche
    // nel salvataggio, così una sconfitta non lascia la stanza vuota al rientro.
    const bool bMzDuello = CurrentFloor == 100 && (F == CoppiaErebo.Get() || F == CoppiaNyx.Get());
    AGolaFoe* MzAltro = bMzDuello ? (F == CoppiaErebo.Get() ? CoppiaNyx.Get() : CoppiaErebo.Get()) : nullptr;
    const bool bMzSuperstite = MzAltro && !MzAltro->bDead;
    if (F->bBoss && !bMzSuperstite && CurrentFloor % 10 == 0 && !GolaArenaAttiva()) {   /* (28 nov) padrone battuto nella sua stanza: dopo 5 s torni nel piano, davanti alla tana aperta */
		AGolaCharacter* MzPw = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
		if (MzPw && GolaStanzaBossDentro(MzPw->GetActorLocation())) { TWeakObjectPtr<AGolaCharacter> MzWp = MzPw; const FVector MzRit = TileToWorld(Lair, 140.f); FTimerHandle MzTh;
			GetWorldTimerManager().SetTimer(MzTh, [MzWp, MzRit]() { if (MzWp.IsValid() && MzWp->HP > 0.f) MzWp->SetActorLocation(MzRit, false, nullptr, ETeleportType::TeleportPhysics); }, 5.f, false);
			Msg(TEXT("La tana trema. Fra poco la Gola ti riporta fuori.")); } }
	if (F->bBoss && !bLairOpen && CurrentFloor % 10 == 0) { bLairOpen = true; for (FInteractable& I : Interactables) if (I.Kind == TEXT("lair_door") && I.Actor) { I.Actor->Destroy(); I.Actor = nullptr; } Interactables.RemoveAll([](const FInteractable& I) { return I.Kind == TEXT("lair_door"); }); }
	if (F->bBoss) if (AGolaCharacter* Pw = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) if (Pw->Armi.Num() < 30) {   // il padrone lascia un'arma della LINEA 10 (non si vende in nessun negozio)
		TArray<const FGolaArmaDef*> Cand; for (const FGolaArmaDef& D : FGolaGear::Armi()) if (D.bCatalogo && D.Linea == 10 && D.Livello == 1 && D.PianoMin <= CurrentFloor + 5) Cand.Add(&D);
		if (Cand.Num()) { const FGolaArmaDef* D = Cand[FMath::RandRange(0, Cand.Num() - 1)]; Pw->Armi.Add(FGolaGear::Nuova(D->Nome)); Msg(FString::Printf(TEXT("Tra i resti del padrone: %s (%s)."), *D->Nome, *D->Etichetta)); } }
	if ((F->bBoss || F->bMini) && !GolaTam::Caduta(this, F)) GolaPatto::Parole(this, F);
	if (F->bBoss || F->bMini) {
        if (bMzSuperstite)
        {
            ActiveBoss = MzAltro;
            BossBarName = MzAltro->BossName;
        }
        else
        {
            if (bMzDuello)
            {
                const int32 MzIndice = MajorBrainOf(100);
                if (!Flags.Contains(TEXT("duello_nyx")) || !Flags.Contains(TEXT("duello_erebo")))
                {
                    Msg(TEXT("Il duello è incompleto. Rientra al centesimo piano per riprovare."));
                    return;
                }
                if (Brains.IsValidIndex(MzIndice)) Brains[MzIndice].bAlive = false;
            }
            else
            {
                for (auto& B : Brains)
                    if (Bosses[B.Index].Name == F->BossName || Bosses[B.Index].EvolvedName == F->BossName)
                        B.bAlive = false;
            }
            if (CurrentFloor == 70 && F->bBoss && !GolaArenaAttiva()) GolaIndiziPiano(this);
            BossBarName.Empty();
            ActiveBoss = nullptr;
            Msg(FString::Printf(TEXT("%s è caduto. Le scale sono aperte."), *F->BossName));
        }
        World.BossesDead++; AddOnore(F->bBoss ? 6 : 3, TEXT("padrone della Gola abbattuto")); const bool bErrante = F->bBoss && CurrentFloor % 10 != 0; { FString K = F->BossName; K.RemoveFromStart(TEXT("Il ")); K.RemoveFromStart(TEXT("La ")); int32 Sp = -1; if (K.FindChar(TEXT(' '), Sp)) K = K.Left(Sp); Flags.Add(TEXT("ucciso_") + K); } if (bErrante) { Flags.Add(TEXT("preda_errante")); AddOnore(3, TEXT("preda errante: abbattuto fuori dalla sua tana")); Msg(TEXT("Preso fuori dalla tana: la sua tana resterà aperta e la ricompensa della gilda è doppia.")); } if (F->BossName.StartsWith(TEXT("Il Patto"))) { FTimerHandle T; GetWorldTimerManager().SetTimer(T, [this]{ OpenDecision(TEXT("patto")); }, 4.f, false); } for (auto& N : Npcs) FGolaNpcBrain::Event(N, "boss_ucciso", 1, F->BossName, View()); SpreadRumor(TEXT("gilda"), TEXT("bene_boss")); if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) { P->GuildPoints += (F->bBoss ? 400 : 150) * (bErrante ? 2 : 1); CheckRank(P); } }
	if (CurrentFloor == 70 && F->bBoss) GolaBakunawa::Vittoria(this, F);
}
void AGolaGameMode::OnPlayerDied(AGolaCharacter* P) {
	GolaPassoInterrotto();
	BossSconfittaTua(P);   /* (13 nov) non più punti di evoluzione per le tue morti: se stavi combattendo un padrone, diventa vagante (GolaBossVita.cpp) */
	NemesisOnPlayerDied(P);   // chi ti ha ucciso si fa un nome
	// lose half materials
	for (auto& Kv : Materials) Kv.Value /= 2;
	{ const int32 Lost = P ? P->Monete / 2 : 0; if (P) P->Monete -= Lost; Msg(Lost > 0 ? FString::Printf(TEXT("Sei caduto. Ti risvegli a Soglia, un pezzo in meno. La Gola si tiene %d monete."), Lost) : FString(TEXT("Sei caduto. Ti risvegli a Soglia, un pezzo in meno."))); }
	EnterCity();
}




// ---------------- PAGINE DEL DIARIO (lore a pezzi, in ordine) ----------------
int32 AGolaGameMode::LorePageCount() const { return GolaPagineTotali(); }
FString AGolaGameMode::LorePage(int32 I) const { return GolaPagina(I); }

// ---------------- MONETE ----------------
void AGolaGameMode::DropCoins(const FVector& At, int32 Amount) {
	const int32 NPiles = FMath::Clamp(Amount / 4 + 1, 1, 6); int32 Left = Amount;
	for (int32 i = 0; i < NPiles; i++) {
		const int32 A = i == NPiles - 1 ? Left : FMath::Max(1, Amount / NPiles); Left -= A;
		AActor* C = Prop(CylMesh, At + FVector(FMath::FRandRange(-70.f, 70.f), FMath::FRandRange(-70.f, 70.f), -30.f), FVector(0.16f, 0.16f, 0.03f), FLinearColor(1.f, 0.78f, 0.22f), false);
		C->SetActorRotation(FRotator(70.f, FMath::FRandRange(0.f, 360.f), 0.f));
		FGolaCoin K; K.A = C; K.Amount = A; K.T = -0.35f * i; Coins.Add(K);
	}
	if (APointLight* L = GetWorld()->SpawnActor<APointLight>(At, FRotator::ZeroRotator)) { L->PointLightComponent->SetIntensity(700.f); L->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.8f, 0.3f)); L->PointLightComponent->SetAttenuationRadius(260.f); L->SetLifeSpan(6.f); FloorActors.Add(L); }
}
void AGolaGameMode::DropKey(const FVector& At) {
	AActor* K = Prop(CubeMesh, At + FVector(0, 0, -40), FVector(0.12f, 0.35f, 0.05f), FLinearColor(1.f, 0.82f, 0.3f), false); KeyDrop = K;
	if (CurrentFloor >= 1 && CurrentFloor <= 10) GolaRivestiOggettoCripte(K, TEXT("Chiave"), 35.0, FVector::ZeroVector, 0.0);
	if (APointLight* L = GetWorld()->SpawnActor<APointLight>(At + FVector(0, 0, 30), FRotator::ZeroRotator)) { L->PointLightComponent->SetIntensity(2500.f); L->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.8f, 0.3f)); L->PointLightComponent->SetAttenuationRadius(420.f); L->AttachToActor(K, FAttachmentTransformRules::KeepWorldTransform); FloorActors.Add(L); }
	Msg(TEXT("Qualcosa tintinna a terra: era lui a portare la CHIAVE DEL PIANO."));
}
void AGolaGameMode::CoinsTick(float Dt, AGolaCharacter* P) {
	const FVector PL = P->GetActorLocation();
	if (AActor* K = KeyDrop.Get()) { K->AddActorWorldRotation(FRotator(0.f, 120.f * Dt, 0.f)); if (FVector::Dist2D(K->GetActorLocation(), PL) < 120.f) { if (!P->bHasFloorKey) { P->bHasFloorKey = true; GolaTraccia(FString::Printf(TEXT("chiave %d"), CurrentFloor)); } K->Destroy(); KeyDrop = nullptr; GolaSfx(this, TEXT("Cassa"), PL, 0.8f, 1.4f); Msg(TEXT("Hai la CHIAVE DEL PIANO. Le scale ora si aprono.")); } }
	for (int32 i = Coins.Num() - 1; i >= 0; i--) {
		FGolaCoin& K = Coins[i]; AActor* A = K.A.Get(); if (!A) { Coins.RemoveAt(i); continue; }
		K.T += Dt; A->AddActorWorldRotation(FRotator(0.f, 220.f * Dt, 0.f));
		FVector L = A->GetActorLocation(); const FVector To = PL - L; const float D = To.Size();
		if (K.T > 0.4f && D < 420.f) { L += To.GetSafeNormal() * FMath::Min(D, (300.f + 1400.f * (1.f - D / 420.f)) * Dt); A->SetActorLocation(L); }   // calamita
		else if (K.T < 0.4f) A->AddActorWorldOffset(FVector(0, 0, (K.T < 0.f ? 0.f : 260.f * (0.4f - K.T)) * Dt));
		if (D < 80.f) { P->Monete += K.Amount; P->Pops.Add({ PL + FVector(0, 0, 120), (float)K.Amount, (float)GetWorld()->GetTimeSeconds(), true, true }); GolaSfx(this, TEXT("Cassa"), PL, 0.35f); A->Destroy(); Coins.RemoveAt(i); }
		else if (K.T > 40.f) { A->Destroy(); Coins.RemoveAt(i); }
	}
}

// ---------------- INTERNI ----------------
static FString NpcRigAsset(const FString& Id);
static TSet<FString> GNpcMH;   /* (21 nov) personaggi con un nome sui corpi MakeHuman (animazioni della folla) */
void AGolaGameMode::EnterInterior(const FString& Kind, const FString& Label, AActor* Door) {
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P) return;
	if (InInterior()) ExitInterior();
	InteriorKind = Kind; InteriorReturn = Door ? Door->GetActorLocation() + FVector(0, -170, 30) : P->GetActorLocation();
	const FVector O(200000.f, 0.f, 0.f); const bool bPiacere = Kind == TEXT("piacere");   // lontano da tutto: a 40000 la campagna del borgo arrivava fin lì e un albero spuntava dentro la Casa del Peccato
	const bool bTemple = Kind == TEXT("temple"), bInn = Kind == TEXT("inn"), bSmith = Kind == TEXT("smith"), bShop = Kind == TEXT("shop"), bGuild = Kind == TEXT("guild"), bHome = Kind.StartsWith(TEXT("casa_"));
	// ogni edificio ha la sua sala: la Gilda è un salone di pietra alto, la Locanda una sala di legno bassa e calda (prima erano la stessa stanza)
	const float W = bPiacere ? 3600.f : bGuild ? 2200.f : bInn ? 2000.f : bTemple ? 1400.f : bSmith || bShop ? 1500.f : 1300.f, D = bPiacere ? 3000.f : bGuild ? 1600.f : bInn ? 1500.f : bTemple ? 2800.f : bSmith || bShop ? 1200.f : 1100.f, Hh = bPiacere ? 620.f : bGuild ? 700.f : bInn ? 420.f : bTemple ? 1150.f : 440.f;   /* (15 nov) la chiesa: navata lunga 28 m, alta 11,5 */   /* (13 nov) interni più grandi: Gilda 22x16 m, Locanda 20x15, Tempio 18x17 alto 9 */   // la Casa del Peccato è grande: trenta cortigiane
	const FLinearColor Wood(0.32f, 0.2f, 0.11f), Plank(0.42f, 0.28f, 0.16f), StoneC(0.36f, 0.34f, 0.32f), WallC = bPiacere ? FLinearColor(0.16f, 0.02f, 0.05f) : bTemple ? FLinearColor(0.7f, 0.68f, 0.62f) : bSmith ? FLinearColor(0.28f, 0.25f, 0.24f) : bGuild ? FLinearColor(0.42f, 0.4f, 0.38f) : FLinearColor(0.48f, 0.4f, 0.32f);   /* la Casa del Peccato: velluto scuro */
	auto Add = [&](AActor* A) { if (A) InteriorActors.Add(A); return A; };
	auto Box = [&](FVector L, FVector Sz, FLinearColor C, bool bCol = true) { return Add(Prop(CubeMesh, O + L, Sz / 100.f, C, bCol)); };
	auto BoxT = [&](FVector L, FVector Sz, FLinearColor C, int32 Forza, bool bCol = true) {   // come Box, ma con la texture scelta (pietra, legno, assi del pavimento...)
		AActor* A = Box(L, Sz, C, bCol); if (AStaticMeshActor* Sm = Cast<AStaticMeshActor>(A)) if (UMaterialInterface* Tm = TexMatFor(Sm, C, Sz / 100.f, Forza)) Sm->GetStaticMeshComponent()->SetMaterial(0, Tm); return A; };
	auto Pz = [&](const TCHAR* N, FVector L, float Yaw, float Sc = 1.f) -> AActor* {   // modelli veri del kit (barili, panche, stendardi...)
		UStaticMesh* M = GolaEnvMesh(N); if (!M) return nullptr;
		AActor* X = Add(Prop(M, O + L, FVector(Sc), FLinearColor(1, 1, 1, 0))); if (X) X->SetActorRotation(FRotator(0, Yaw, 0)); return X; };
	// guscio
	const int32 MzI0 = InteriorActors.Num();   /* (15 nov) per rivestire pavimento, soffitto e pareti con i materiali fotografici */
	if (bGuild) BoxT(FVector(0, 0, -10), FVector(W, D, 20), StoneC, 4);   // lastricato di pietra
	else if (bInn) BoxT(FVector(0, 0, -10), FVector(W, D, 20), Plank, 8);   // assi di legno consumate
	else if (bPiacere) BoxT(FVector(0, 0, -10), FVector(W, D, 20), FLinearColor(0.16f, 0.07f, 0.05f), 8);   // legno scuro lucido
	else if (bTemple) BoxT(FVector(0, 0, -10), FVector(W, D, 20), StoneC, 4);   /* lastricato della chiesa */
	else Box(FVector(0, 0, -10), FVector(W, D, 20), Plank);
	Box(FVector(0, 0, Hh + 10), FVector(W, D, 20), bPiacere ? FLinearColor(0.05f, 0.02f, 0.035f) : Wood);
	const int32 WallTex = bInn ? 5 : bTemple ? 7 : 0;   // la Locanda ha le pareti di legno, la Gilda di pietra
	BoxT(FVector(0, D / 2 + 10, Hh / 2), FVector(W, 20, Hh), WallC, WallTex); BoxT(FVector(0, -D / 2 - 10, Hh / 2), FVector(W, 20, Hh), WallC, WallTex);
	BoxT(FVector(W / 2 + 10, 0, Hh / 2), FVector(20, D, Hh), WallC, WallTex); BoxT(FVector(-W / 2 - 10, 0, Hh / 2), FVector(20, D, Hh), WallC, WallTex);
	if (bPiacere) for (int i = -1; i <= 1; i++) Box(FVector(i * W / 4.f, 0, Hh - 10), FVector(26, D, 26), Wood);   // travi (la chiesa ha le capriate; gli altri le travi fotografiche qui sotto)
	if (!bTemple && !bPiacere && InteriorActors.Num() >= MzI0 + 6) {   /* (15 nov) INTERNI FOTOGRAFICI: pietra o intonaco, assi o lastricato, travi a vista, intelaiatura di legno, finestre con la luce */
		const bool bPietra = bGuild || bSmith;
		auto Rivesti = [&](int32 k, const TCHAR* Id, float Sc, FLinearColor T) { if (AStaticMeshActor* Sm = Cast<AStaticMeshActor>(InteriorActors[MzI0 + k])) if (UMaterialInterface* Mm = GcmPBR(Sm, Id, Sc, T)) Sm->GetStaticMeshComponent()->SetMaterial(0, Mm); };
		Rivesti(0, bGuild ? TEXT("stone_pathway") : bSmith ? TEXT("dirt_floor") : TEXT("weathered_peeling_timber"), bGuild ? 220.f : 140.f, bGuild ? FLinearColor(0.62f, 0.6f, 0.56f) : bPietra ? FLinearColor::White : FLinearColor(0.72f, 0.58f, 0.46f));   /* (23 nov) monastery_stone_floor a lastre chiare sembrava una scacchiera */
		Rivesti(1, TEXT("weathered_peeling_timber"), 160.f, FLinearColor(0.45f, 0.36f, 0.28f));
		for (int32 k = 2; k < 6; k++) Rivesti(k, bPietra ? TEXT("old_stone_wall") : TEXT("worn_mossy_plasterwall"), 300.f, bPietra ? FLinearColor(0.9f, 0.88f, 0.85f) : FLinearColor(0.85f, 0.8f, 0.72f));
		UMaterialInterface* MzLegno = GcmPBR(this, TEXT("weathered_peeling_timber"), 140.f, FLinearColor(0.55f, 0.42f, 0.32f));
		auto Trave = [&](FVector L, FVector Sz) { if (AStaticMeshActor* Sm = Cast<AStaticMeshActor>(Box(L, Sz, Wood, false))) if (MzLegno) Sm->GetStaticMeshComponent()->SetMaterial(0, MzLegno); };
		for (float x = -W / 2 + 150.f; x < W / 2; x += 300.f) Trave(FVector(x, 0, Hh - 22.f), FVector(28, D, 36));   // travi del soffitto
		if (!bPietra) {   // intelaiatura di legno sull'intonaco (niente pali davanti alla porta)
			for (float x = -W / 2 + 10.f; x <= W / 2; x += 250.f) { Trave(FVector(x, D / 2 - 4, Hh / 2), FVector(22, 10, Hh)); if (FMath::Abs(x) > 160.f) Trave(FVector(x, -D / 2 + 4, Hh / 2), FVector(22, 10, Hh)); }
			for (float y = -D / 2 + 10.f; y <= D / 2; y += 250.f) { Trave(FVector(W / 2 - 4, y, Hh / 2), FVector(10, 22, Hh)); Trave(FVector(-W / 2 + 4, y, Hh / 2), FVector(10, 22, Hh)); }
			for (int32 s = -1; s <= 1; s += 2) { Trave(FVector(0, s * (D / 2 - 4), Hh * 0.62f), FVector(W, 10, 20)); Trave(FVector(s * (W / 2 - 4), 0, Hh * 0.62f), FVector(10, D, 20)); } }
		for (int32 s = -1; s <= 1; s += 2) for (int32 k = 0; k < 2; k++) {   // finestre: vetro chiaro e un fascio di luce del giorno
			const float Yf = -D / 4.f + k * D / 2.f; Box(FVector(s * (W / 2 - 7), Yf, Hh * 0.56f), FVector(6, 120, 160), FLinearColor(1.f, 0.9f, 0.72f), false);
			if (ASpotLight* Sl = GetWorld()->SpawnActor<ASpotLight>(O + FVector(s * (W / 2 - 120.f), Yf, Hh * 0.62f), FVector(-s, 0.1f, -0.9f).Rotation())) {   /* lontano dal muro: accanto alla finestra faceva una macchia bianca */
				Sl->SpotLightComponent->SetIntensity(5000.f); Sl->SpotLightComponent->SetLightColor(FLinearColor(1.f, 0.9f, 0.75f)); Sl->SpotLightComponent->SetAttenuationRadius(1300.f);
				Sl->SpotLightComponent->SetOuterConeAngle(28.f); Sl->SpotLightComponent->SetInnerConeAngle(10.f); Sl->SpotLightComponent->SetCastShadows(false); InteriorActors.Add(Sl); } }
	}
	if (bGuild) {   // zoccolo di legno scuro lungo le pareti e pilastri di pietra: un salone, non una stanza
		BoxT(FVector(0, D / 2 - 4, 60), FVector(W, 8, 120), Wood, 5, false); BoxT(FVector(W / 2 - 4, 0, 60), FVector(8, D, 120), Wood, 5, false); BoxT(FVector(-W / 2 + 4, 0, 60), FVector(8, D, 120), Wood, 5, false);
		BoxT(FVector(-W / 4.f, -D / 2 + 4, 60), FVector(W / 2 - 160, 8, 120), Wood, 5, false); BoxT(FVector(W / 4.f, -D / 2 + 4, 60), FVector(W / 2 - 160, 8, 120), Wood, 5, false);
		for (int a = -1; a <= 1; a += 2) for (int b = -1; b <= 1; b += 2) BoxT(FVector(a * (W / 2 - 60), b * (D / 2 - 60), Hh / 2), FVector(70, 70, Hh), StoneC, 7); }
	if (bInn) { for (int a = -1; a <= 1; a += 2) for (int b = -1; b <= 1; b += 2) Box(FVector(a * 230.f, b * 150.f, Hh / 2), FVector(30, 30, Hh), Wood); }   // pali che reggono le travi
	// porta d'uscita (parete sud)
	AActor* Ex = Box(FVector(0, -D / 2 + 4, 110), FVector(130, 10, 220), FLinearColor(0.18f, 0.11f, 0.06f), false);
	Interactables.Add({Ex, TEXT("exit"), FString(TEXT("Esci — ")) + Label});
	// bancone del servizio, contro la parete nord: è qui che si parla con chi lavora nell'edificio
	if (!bHome) { AActor* Ct = Box(FVector(0, D / 2 - 170, 55), FVector(bTemple ? 260 : 420, 70, 110), bTemple ? StoneC : Wood);
		AActor* CtTop = Box(FVector(0, D / 2 - 170, 112), FVector(bTemple ? 280 : 440, 84, 8), Plank, false);
		/* (18 dic, unione Eidolon) Gilda: il banco di registrazione e il registro del GPT di Simone al posto del cubo; il cubo resta invisibile per collisione e interazione */
		if (bGuild && Ct) if (UStaticMesh* EidDesk = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Eidolon/Modelli/SM_Guild_RegistrationDesk/SM_Guild_RegistrationDesk.SM_Guild_RegistrationDesk"), nullptr, LOAD_NoWarn | LOAD_Quiet)) {
			// Il piano di quercia e' a 105 cm. La piuma arriva a 134 cm.
			constexpr float MzScalaBanco = 0.85f;
			constexpr float MzPianoBanco = 105.2f * MzScalaBanco;
			// FocusInteractable scarta gli attori nascosti. Oscurare solo la mesh del blocco.
			if (UStaticMeshComponent* MzBloccoBanco = Ct->FindComponentByClass<UStaticMeshComponent>())
				MzBloccoBanco->SetVisibility(false);
			Ct->SetActorScale3D(FVector(4.82f, 0.88f, MzPianoBanco / 100.f));
			Ct->SetActorLocation(O + FVector(0, D / 2 - 170, MzPianoBanco / 2.f));
			if (CtTop) CtTop->SetActorHiddenInGame(true);
			for (int32 EidK = -1; EidK <= 1; EidK += 2) if (AActor* EidA = Add(Prop(EidDesk, O + FVector(EidK * 121.f, D / 2 - 170, 0), FVector(1.f, 1.1f, MzScalaBanco), FLinearColor(1, 1, 1, 0), false))) EidA->SetActorRotation(FRotator(0, 180.f, 0));
			if (UStaticMesh* EidLed = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Eidolon/Modelli/SM_Guild_Ledger/SM_Guild_Ledger.SM_Guild_Ledger"), nullptr, LOAD_NoWarn | LOAD_Quiet))
				// Sul lato libero del piano destro, lontano da calamaio e sigillo.
				if (AActor* EidL = Add(Prop(EidLed, O + FVector(43.f, D / 2 - 170, MzPianoBanco), FVector(1.f), FLinearColor(1, 1, 1, 0), false))) EidL->SetActorRotation(FRotator(0, 170.f, 0)); }
		const FString CL = bGuild ? FString(TEXT("Bancone della Gilda — Orwen")) : bSmith ? FString(TEXT("Incudine di Brannock")) : bShop ? FString(TEXT("Bancone dell'erborista")) : bInn ? FString(TEXT("Bancone della locanda — Garin")) : Kind == TEXT("taverna") ? FString(TEXT("Bancone della taverna — ordina")) : bTemple ? FString(TEXT("Altare del Concilio")) : FString(TEXT("Bancone — ")) + Label;
		Interactables.Add({Ct, Kind, CL});
		if (bInn || bPiacere) for (int32 Bv = 0; Bv < 3; Bv++) {   // ALCOL solo nei locali dove ha senso bere (Locanda, Casa del Peccato; la taverna ha il suo menu): bottiglie sul bancone
			static const FLinearColor BvC[3] = { FLinearColor(0.35f, 0.2f, 0.08f), FLinearColor(0.75f, 0.78f, 0.72f), FLinearColor(0.35f, 0.04f, 0.08f) };
			AActor* Bt = Box(FVector(-170.f + Bv * 55.f + (bPiacere ? 0.f : -40.f), D / 2 - 175, 140), FVector(14, 14, 40), BvC[Bv], false);
			Interactables.Add({ Bt, FString::Printf(TEXT("bevi:%d"), Bv), FString::Printf(TEXT("Bevi — %s"), Bv == 0 ? TEXT("Birra del Mulo (5)") : Bv == 1 ? TEXT("Grappa di sale nero (12)") : TEXT("Vino delle cave (15)")) }); }
		// chi lavora qui sta dietro al bancone (figura riggata con l'animazione di riposo)
		const FString Host = bGuild ? TEXT("orwen") : bSmith ? TEXT("brannoc") : bInn ? TEXT("oste") : bTemple ? TEXT("padre_aldo") : TEXT("maud"); const FString As = NpcRigAsset(Host);
		if (USkeletalMesh* SK = (As.IsEmpty() || (bTemple && Flags.Contains(TEXT("cust_aldo_morto")))) ? nullptr : LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/SK_%s.SK_%s"), *As, *As, *As)))
			if (ASkeletalMeshActor* SA = GetWorld()->SpawnActor<ASkeletalMeshActor>(O + FVector(0, D / 2 - 90, 0), FRotator(0, 180.f, 0))) {   // il corpo di Blender guarda verso +Y ruotato di -90: 180 lo gira verso la porta
				SA->GetSkeletalMeshComponent()->SetSkeletalMesh(SK); SA->GetSkeletalMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); SA->GetSkeletalMeshComponent()->SetAnimationMode(EAnimationMode::AnimationSingleNode);
				GolaGroundRig(SA, 0.f); TintByName(SA->GetSkeletalMeshComponent(), BaseMat, GetTypeHash(Host), FLinearColor::MakeFromHSV8((uint8)(GetTypeHash(Host) % 255), 150, 120));
				if (UAnimSequence* An = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/A_%s_Idle.A_%s_Idle"), *As, *As, *As)))
				{
#if WITH_EDITOR
					An->WaitOnExistingCompression(true);
					if (An->IsCompressedDataValid())
#endif
					SA->GetSkeletalMeshComponent()->PlayAnimation(An, true);
				}
				InteriorActors.Add(SA); FloorActors.Add(SA); } }
	else { AActor* Bed = Box(FVector(-350, 250, 30), FVector(200, 110, 60), FLinearColor(0.45f, 0.3f, 0.25f)); Interactables.Add({Bed, Kind, Label}); }
	// (12 nov) ARREDO FOTOGRAFICO (Poly Haven CC0): oggetti veri per ogni edificio; se un modello non è importato quel pezzo non compare
	{ auto Ph = [&](const TCHAR* Id, FVector L, float Yaw, float Sc = 1.f, bool bCol = false) -> AActor* { UStaticMesh* M = GolaMeshPH(Id);
		if (!M && FCString::Strcmp(Id, TEXT("old_bed_frame")) == 0) { M = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Eidolon/Modelli/SM_Guild_RecruitBed/SM_Guild_RecruitBed.SM_Guild_RecruitBed"), nullptr, LOAD_NoWarn | LOAD_Quiet); Sc = 1.f; }   /* (18 dic, unione Eidolon) senza il letto Poly Haven, la branda della recluta di Simone */
		if (!M) return nullptr;
		AActor* X = Add(Prop(M, O + L, FVector(Sc), FLinearColor(1, 1, 1, 0), bCol)); if (X) X->SetActorRotation(FRotator(0, Yaw, 0)); return X; };
	  const float Hw = W / 2.f, Hd = D / 2.f;
	  if (bInn) { Ph(TEXT("lantern_chandelier_01"), FVector(-W / 4.f, 0, Hh - 140), 0.f); Ph(TEXT("lantern_chandelier_01"), FVector(W / 4.f, 0, Hh - 140), 45.f);
		Ph(TEXT("wine_barrel_01"), FVector(-Hw + 90, -Hd + 260, 0), 30.f, 1.f, true); Ph(TEXT("wooden_barrels_01"), FVector(Hw - 120, -Hd + 160, 0), -20.f, 1.f, true);
		for (int a = -1; a <= 1; a += 2) for (int b = 0; b < 2; b++) { const FVector Tl(a * 430.f, -300.f + b * 300.f, 78.f);
			Ph(TEXT("wooden_bowl_01"), Tl + FVector(-30, 10, 0), 0.f); Ph(TEXT("wooden_spoon"), Tl + FVector(-10, 25, 0), 70.f); if ((a + b) & 1) Ph(TEXT("wine_bottles_01"), Tl + FVector(35, -10, 0), 15.f); }
		Ph(TEXT("wooden_broom"), FVector(Hw - 30, Hd - 60, 0), 10.f); }
	  if (bGuild) { Ph(TEXT("wooden_bookshelf_worn"), FVector(-Hw + 40, -150, 0), 90.f, 1.f, true); Ph(TEXT("book_encyclopedia_set_01"), FVector(380, -120, 86), 0.f);
		Ph(TEXT("wooden_candlestick"), FVector(330, -190, 86), 0.f); Ph(TEXT("brass_candleholders"), FVector(0, Hd - 170, 116), 0.f); Ph(TEXT("lantern_chandelier_01"), FVector(0, 0, Hh - 160), 0.f); }
	  if (bSmith) { Ph(TEXT("sledgehammer_01"), FVector(-260, 120, 0), 20.f); Ph(TEXT("wooden_hammer_01"), FVector(-330, 140, 122), 80.f); Ph(TEXT("handsaw_wood"), FVector(Hw - 40, 60, 140), -90.f);
		Ph(TEXT("wooden_bucket_02"), FVector(-200, 230, 0), 0.f, 1.f, true); Ph(TEXT("wooden_axe"), FVector(Hw - 40, -60, 120), -90.f); Ph(TEXT("wooden_barrels_01"), FVector(Hw - 120, Hd - 120, 0), 40.f, 1.f, true); }
	  if (bShop) { Ph(TEXT("painted_wooden_shelves"), FVector(Hw - 50, 0, 0), -90.f, 1.f, true); Ph(TEXT("ceramic_pot"), FVector(-120, Hd - 170, 112), 0.f); Ph(TEXT("brass_pot_01"), FVector(60, Hd - 175, 112), 30.f);
		Ph(TEXT("wicker_basket_01"), FVector(-Hw + 120, -Hd + 140, 0), 0.f, 1.f, true); Ph(TEXT("wicker_basket_02"), FVector(-Hw + 230, -Hd + 120, 0), 40.f, 1.f, true); Ph(TEXT("pot_enamel_01"), FVector(160, Hd - 170, 112), 0.f); }
	  if (bTemple) { Ph(TEXT("brass_candleholders"), FVector(-110, Hd - 170, 112), 0.f); Ph(TEXT("brass_candleholders"), FVector(110, Hd - 170, 112), 0.f); Ph(TEXT("wooden_candlestick"), FVector(-420, Hd - 120, 0), 0.f); Ph(TEXT("wooden_candlestick"), FVector(420, Hd - 120, 0), 0.f); }
	  if (bHome) { Ph(TEXT("spinning_wheel_01"), FVector(Hw - 140, -Hd + 160, 0), -30.f, 1.f, true); Ph(TEXT("wooden_broom"), FVector(-Hw + 30, -Hd + 60, 0), 5.f); Ph(TEXT("wooden_bucket_01"), FVector(Hw - 90, 120, 0), 0.f, 1.f, true);
		Ph(TEXT("wooden_lantern_01"), FVector(200, -100, 80), 0.f); }
	  if (Kind == TEXT("casa_mia")) { Ph(TEXT("old_bed_frame"), FVector(-Hw + 140, Hd - 130, 0), 0.f, 1.f, true); Ph(TEXT("wooden_bookshelf_worn"), FVector(Hw - 40, 0, 0), -90.f, 0.8f, true); } }
	// (13 nov) PERSONE DENTRO GLI EDIFICI: avventori, fedeli, apprendisti e qualche volto noto di Soglia. Seduti, che bevono, mangiano, parlano o lavorano.
	{ auto Persona = [&](const TCHAR* As, FVector L, float Yaw, const TCHAR* Anim, const FString& Chi) {
		if ((FString(As).StartsWith(TEXT("Cittadino")) || FString(As).StartsWith(TEXT("NPC_"))) && FPackageName::DoesPackageExist(TEXT("/Game/LaGola/NPC/Umani/Anim2/A_Umano_CivIdle"))) {   /* (23 nov) persone dentro gli edifici sui corpi MakeHuman: i vecchi Cittadino tinti di blu e verde sembravano manichini */
			static const TCHAR* MzBody[] = { TEXT("Umano_01_UomoAdulto"), TEXT("Umano_02_DonnaAdulta"), TEXT("Umano_03_UomoAnziano"), TEXT("Umano_04_DonnaAnziana"), TEXT("Umano_05_Ragazzo"), TEXT("Umano_06_Ragazza") };
			const FString MzB = MzBody[GetTypeHash(Chi) % 6u]; USkeletalMesh* MzSK = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/NPC/Umani/SK_%s.SK_%s"), *MzB, *MzB), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (MzSK) { ASkeletalMeshActor* MzSA = GetWorld()->SpawnActor<ASkeletalMeshActor>(O + L, FRotator(0, Yaw, 0)); if (!MzSA) return;
				USkeletalMeshComponent* MzK = MzSA->GetSkeletalMeshComponent(); MzK->SetSkeletalMesh(MzSK); MzK->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				if (USkeleton* MzSk = MzSK->GetSkeleton()) for (int32 Bi = 0; Bi < MzSk->GetReferenceSkeleton().GetNum(); Bi++) MzSk->SetBoneTranslationRetargetingMode(Bi, EBoneTranslationRetargetingMode::Skeleton);
				MzK->SetAnimationMode(EAnimationMode::AnimationBlueprint); MzK->SetAnimInstanceClass(UGolaAnimInstance::StaticClass()); MzK->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered; GolaGroundRig(MzSA, 0.f);
				static const TCHAR* MzIdle[] = { TEXT("CivIdle"), TEXT("CivIdle2"), TEXT("CivIdle3"), TEXT("CivIdle4") }; const TCHAR* MzI = MzIdle[(GetTypeHash(Chi) >> 4) % 4u];
				if (UAnimSequence* MzAn = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/NPC/Umani/Anim2/A_Umano_%s.A_Umano_%s"), MzI, MzI), nullptr, LOAD_NoWarn | LOAD_Quiet)) {
#if WITH_EDITOR
					MzAn->WaitOnExistingCompression(true); if (MzAn->IsCompressedDataValid())
#endif
					{ MzAn->AddToRoot(); GolaAnimGioca(MzK, MzAn, true, 0.f); } }
				InteriorActors.Add(MzSA); FloorActors.Add(MzSA); Interactables.Add({ MzSA, TEXT("avventore:") + Chi, TEXT("Parla — ") + Chi }); return; } }
		USkeletalMesh* SK = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/SK_%s.SK_%s"), As, As, As), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!SK) return;
		ASkeletalMeshActor* SA = GetWorld()->SpawnActor<ASkeletalMeshActor>(O + L, FRotator(0, Yaw, 0)); if (!SA) return;
		USkeletalMeshComponent* K = SA->GetSkeletalMeshComponent(); K->SetSkeletalMesh(SK); K->SetCollisionEnabled(ECollisionEnabled::NoCollision); K->SetAnimationMode(EAnimationMode::AnimationSingleNode);
		K->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered; GolaGroundRig(SA, 0.f);
		if (FString(As).StartsWith(TEXT("Cittadino"))) TintByName(K, BaseMat, GetTypeHash(Chi), FLinearColor::MakeFromHSV8((uint8)(GetTypeHash(Chi) % 255), 110, 90));
		UAnimSequence* An = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/A_%s_%s.A_%s_%s"), As, As, Anim, As, Anim), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!An) An = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/A_%s_Idle.A_%s_Idle"), As, As, As), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (An) {
#if WITH_EDITOR
			An->WaitOnExistingCompression(true); if (!An->IsCompressedDataValid()) An = nullptr;
#endif
			if (An) { An->AddToRoot(); K->PlayAnimation(An, true); K->SetPosition(FMath::FRandRange(0.f, 2.f)); } }
		InteriorActors.Add(SA); FloorActors.Add(SA); Interactables.Add({ SA, TEXT("avventore:") + Chi, TEXT("Parla — ") + Chi }); };
	  static const TCHAR* Cit[] = { TEXT("Cittadino_1"), TEXT("Cittadino_2"), TEXT("Cittadino_3"), TEXT("Cittadino_4"), TEXT("Cittadino_5"), TEXT("Cittadino_6") };
	  if (bInn) { for (int a = -1; a <= 1; a += 2) for (int b = 0; b < 2; b++) { const FVector Tl(a * 430.f, -300.f + b * 300.f, 0);
			Persona(Cit[(a + 1 + b * 2) % 6], Tl + FVector(-70.f, -85.f, 0), 20.f, b ? TEXT("Eat") : TEXT("Drink"), b ? TEXT("Un mulattiere") : TEXT("Una lavandaia"));
			Persona(Cit[(a + 3 + b) % 6], Tl + FVector(70.f, 85.f, 0), 200.f, TEXT("Sit"), a > 0 ? TEXT("Un vecchio minatore") : TEXT("Un pellegrino")); }
		Persona(TEXT("NPC_Ghorza"), FVector(-W / 2 + 320.f, -D / 2 + 360.f, 0), 60.f, TEXT("Drink"), TEXT("Ghorza"));
		Persona(Cit[4], FVector(W / 2 - 350.f, 0, 0), -90.f, TEXT("Talk"), TEXT("Un mercante di sale")); }
	  if (bGuild) { Persona(Cit[0], FVector(-W / 2 + 380.f, -420.f, 0), 60.f, TEXT("Idle"), TEXT("Una Discensore di rango E"));   /* lontana dalla bacheca: davanti copriva la E */
		Persona(Cit[2], FVector(330.f, -250.f, 0), 40.f, TEXT("Talk"), TEXT("Un Discensore ferito")); Persona(Cit[5], FVector(450.f, -230.f, 0), 220.f, TEXT("Talk"), TEXT("Una cartografa"));
		if (!Flags.Contains(TEXT("cust_dorn_morto"))) Persona(TEXT("NPC_Capitano_Dorn"), FVector(-300.f, -D / 2 + 300.f, 0), 70.f, TEXT("Idle"), TEXT("Capitano Dorn")); }
	  if (bTemple) for (int32 r2 = 0; r2 < 4; r2++) Persona(Cit[(r2 * 2) % 6], FVector((r2 % 2 ? 1.f : -1.f) * (150.f + (r2 % 3) * 60.f), -D / 2 + 700.f + (2 + r2 * 2) * 135.f - 20.f, 0), 90.f, TEXT("Sit"), r2 == 1 ? TEXT("Una vedova in preghiera") : TEXT("Un devoto della Fiamma"));
	  if (bSmith) Persona(Cit[3], FVector(-200.f, 60.f, 0), 120.f, TEXT("Work"), TEXT("L'apprendista di Brannock"));
	  if (bShop) { Persona(Cit[1], FVector(-150.f, -150.f, 0), 80.f, TEXT("Talk"), TEXT("Una madre con la febbre in casa")); Persona(TEXT("NPC_Sela"), FVector(W / 2 - 260.f, -D / 2 + 260.f, 0), 135.f, TEXT("Idle"), TEXT("Sela")); } }
	// arredo per tipo
	FRandomStream R(GetTypeHash(Kind));
	auto Table = [&](FVector L) { Box(L + FVector(0, 0, 75), FVector(160, 90, 8), Plank); for (int a = -1; a <= 1; a += 2) for (int b = -1; b <= 1; b += 2) Box(L + FVector(a * 70, b * 36, 36), FVector(8, 8, 72), Wood, false); for (int a = -1; a <= 1; a += 2) Box(L + FVector(a * 120, 0, 24), FVector(40, 40, 48), Wood); };
	if (bInn) {   // LOCANDA DEL GRADINO: tavoli con sgabelli, camino acceso, botti dietro il bancone, scala per le stanze
		for (int a = -1; a <= 1; a += 2) for (int b = 0; b < 2; b++) { const FVector Tl(a * 430.f, -300.f + b * 300.f, 0);
			if (!Pz(TEXT("Gend_Table_Large"), Tl, 90.f)) Table(Tl);
			for (int s = 0; s < 4; s++) Pz(TEXT("Gend_Stool"), Tl + FVector((s % 2 ? 1 : -1) * 70.f, (s < 2 ? -1 : 1) * 85.f, 0), s * 35.f); }
		// il camino sulla parete est, col fuoco vivo
		const float Fy = 260.f;
		BoxT(FVector(W / 2 - 55, Fy, 110), FVector(90, 300, 220), StoneC, 7); Box(FVector(W / 2 - 98, Fy, 60), FVector(10, 170, 110), FLinearColor(0.03f, 0.02f, 0.02f), false);
		BoxT(FVector(W / 2 - 70, Fy, 230), FVector(130, 340, 30), StoneC, 7, false); BoxT(FVector(W / 2 - 40, Fy, (230 + Hh) / 2), FVector(70, 200, Hh - 230), StoneC, 7, false);
		if (!Pz(TEXT("Falo_Bivacco"), FVector(W / 2 - 150, Fy, 0), 0.f, 0.6f)) Box(FVector(W / 2 - 140, Fy, 25), FVector(60, 80, 30), FLinearColor(1.f, 0.35f, 0.08f), false);
		{ APointLight* Fl = GetWorld()->SpawnActor<APointLight>(O + FVector(W / 2 - 200, Fy, 90), FRotator::ZeroRotator); Fl->PointLightComponent->SetIntensity(14000.f); Fl->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.42f, 0.12f)); Fl->PointLightComponent->SetAttenuationRadius(800.f); InteriorActors.Add(Fl); }
		// botti e mensole con le bottiglie dietro il bancone
		for (int k = 0; k < 3; k++) Pz(TEXT("Gend_Barrel"), FVector(-330 + k * 75.f, D / 2 - 55, 0), k * 50.f);
		for (int k = 0; k < 2; k++) Pz(TEXT("Gend_Barrel"), FVector(300 + k * 75.f, D / 2 - 55, 0), k * 70.f);
		for (int sh = 0; sh < 2; sh++) { Box(FVector(0, D / 2 - 14, 170 + sh * 70.f), FVector(380, 24, 6), Plank, false);
			for (int j = 0; j < 9; j++) Box(FVector(-170 + j * 42.f, D / 2 - 16, 186 + sh * 70.f), FVector(10, 10, 26), FLinearColor(R.FRandRange(0.15f, 0.45f), R.FRandRange(0.25f, 0.5f), R.FRandRange(0.1f, 0.3f)), false); }
		// la scala di legno lungo la parete ovest: porta alle stanze (per ora chiuse)
		for (int st = 0; st < 6; st++) BoxT(FVector(-W / 2 + 100, -150 + st * 55.f, (st + 1) * 20.f), FVector(160, 55, (st + 1) * 40.f), Plank, 5);
		BoxT(FVector(-W / 2 + 100, 300, 250), FVector(160, 180, 20), Plank, 5);
		Box(FVector(-W / 2 + 4, 330, 330), FVector(8, 110, 150), FLinearColor(0.18f, 0.11f, 0.06f), false);   // porta delle stanze
		Box(FVector(-W / 2 + 185, 75, 300), FVector(6, 450, 6), Wood, false); for (int k = 0; k < 6; k++) Box(FVector(-W / 2 + 185, -150 + k * 75.f, 90 + k * 40.f + 40.f), FVector(6, 6, 90), Wood, false);   // corrimano
		for (int t = -1; t <= 1; t += 2) Pz(TEXT("Gend_Bench"), FVector(t * 420.f, -D / 2 + 70, 0), 0.f); }   // panche ai lati della porta, non davanti
	if (bGuild) { AActor* Bb = Box(FVector(-W / 2 + 30, 120, 200), FVector(12, 300, 200), FLinearColor(0.55f, 0.48f, 0.36f), false);   // bacheca delle missioni
		Interactables.Add({Bb, TEXT("bacheca"), TEXT("Bacheca delle taglie — Leggi")});
		extern bool GolaLanternaGilda(AGolaGameMode*, const FVector&);
		GolaLanternaGilda(this, O + FVector(-W / 2 + 50, 120, 370));
		for (int i = 0; i < 6; i++) Box(FVector(-W / 2 + 40, 20 + (i % 3) * 90, 160 + (i / 3) * 80), FVector(4, 60, 45), FLinearColor(0.9f, 0.86f, 0.74f), false);
		// GILDA DEI DISCENSORI: stendardi ai lati del bancone, rastrelliere d'armi, tavolo con la pianta della Gola, panche per chi aspetta
		for (int t = -1; t <= 1; t += 2) if (!Pz(TEXT("Gend_Banner_1"), FVector(t * 380.f, D / 2 - 40, 0), 0.f, 1.3f)) Box(FVector(t * 380.f, D / 2 - 15, 330), FVector(150, 10, 260), FLinearColor(0.35f, 0.08f, 0.06f), false);
		Box(FVector(0, D / 2 - 12, 420), FVector(520, 8, 120), FLinearColor(0.35f, 0.08f, 0.06f), false);   // il drappo rosso della Gilda sopra il bancone
		for (int k = 0; k < 3; k++) Pz(TEXT("Gend_WeaponStand"), FVector(W / 2 - 90, -300 + k * 220.f, 0), 90.f);
		for (int k = 0; k < 3; k++) Pz(TEXT("Gend_Shield_Wooden"), FVector(W / 2 - 25, -300 + k * 220.f, 260), -90.f);
		Table(FVector(380, -150, 0)); Box(FVector(380, -150, 84), FVector(140, 80, 1), FLinearColor(0.82f, 0.74f, 0.55f), false);   // la pianta dei piani conosciuti
		Box(FVector(380, -150, 85), FVector(30, 30, 1), FLinearColor(0.02f, 0.02f, 0.02f), false);   // la Gola, al centro della pianta
		for (int k = 0; k < 2; k++) Pz(TEXT("Gend_Bench"), FVector(-380, -260 + k * 200.f, 0), 0.f);
		Pz(TEXT("Gend_Chest_Wood"), FVector(-W / 2 + 90, -D / 2 + 110, 0), 90.f); Pz(TEXT("Gend_Crate_Wooden"), FVector(W / 2 - 110, -D / 2 + 100, 0), 20.f);
		for (int t = -1; t <= 1; t += 2) for (int k = 0; k < 2; k++) { const FVector Tp(t * (W / 2 - 15), -250 + k * 500.f, 280);   // torce alle pareti
			Pz(TEXT("Gend_Torch_Metal"), Tp, t > 0 ? -90.f : 90.f);
			APointLight* Tl = GetWorld()->SpawnActor<APointLight>(O + Tp + FVector(-t * 60.f, 0, 40), FRotator::ZeroRotator); Tl->PointLightComponent->SetIntensity(2500.f); Tl->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.55f, 0.2f)); Tl->PointLightComponent->SetAttenuationRadius(500.f); InteriorActors.Add(Tl); } }
	if (bSmith) { Box(FVector(-360, 180, 60), FVector(170, 140, 120), StoneC); Box(FVector(-360, 180, 125), FVector(120, 90, 10), FLinearColor(1.f, 0.35f, 0.08f), false);   // forgia accesa
		for (int i = 0; i < 4; i++) Box(FVector(W / 2 - 30, -200 + i * 110, 150), FVector(8, 14, 120), FLinearColor(0.5f, 0.5f, 0.55f), false); }
	if (bShop) for (int s2 = 0; s2 < 3; s2++) { Box(FVector(-W / 2 + 40, -150 + s2 * 150, 150 + s2 * 0), FVector(40, 120, 300), Wood); for (int j = 0; j < 4; j++) Box(FVector(-W / 2 + 60, -150 + s2 * 150 + R.FRandRange(-40, 40), 60 + j * 70), FVector(18, 18, 26), FLinearColor(R.FRandRange(0.2f, 0.6f), R.FRandRange(0.4f, 0.8f), R.FRandRange(0.2f, 0.5f)), false); }
	if (bTemple) {   // (15 nov) LA CHIESA DELLA FIAMMA VIGILE: basilica a tre navate. Colonne con archi, cleristorio con le finestre alte da cui scende la luce,
		// capriate di legno sotto il tetto a due falde, panche ai lati della corsia rossa, candelieri, e in fondo il BRACIERE della Fiamma dietro l'altare.
		const float Hw = W / 2.f, Hd = D / 2.f, Xc = 380.f, Zc = 640.f, Ztt = Hh - 320.f;
		const float Ya = -Hd + 520.f, Yb = Hd - 560.f;
		UStaticMesh* Col = GolaEnvMesh(TEXT("Sale_Pilastro"));
		for (int32 s = -1; s <= 1; s += 2) {
			for (float y = Ya; y <= Yb + 1.f; y += 400.f) {
				bool bCol = false;
				if (Col) { const FBox Cb = Col->GetBoundingBox(); const float Sz = Zc / FMath::Max(1.f, (float)Cb.GetSize().Z); const float Sxy = FMath::Min(Sz, 75.f / FMath::Max(1.f, (float)FMath::Max(Cb.GetSize().X, Cb.GetSize().Y)));
					if (Add(Prop(Col, O + FVector(s * Xc, y, -Cb.Min.Z * Sz), FVector(Sxy, Sxy, Sz), FLinearColor(1, 1, 1, 0)))) bCol = true; }
				if (!bCol) BoxT(FVector(s * Xc, y, Zc / 2), FVector(70, 70, Zc), StoneC, 7);
				BoxT(FVector(s * Xc, y, Zc + 20), FVector(110, 110, 40), StoneC, 7);   // capitello
			}
			BoxT(FVector(s * Xc, (Ya + Yb) / 2, Zc + 80), FVector(80, Yb - Ya + 130, 80), StoneC, 7);   // architrave sopra le colonne
			BoxT(FVector(s * Xc, (Ya + Yb) / 2, (Zc + 120 + Ztt) / 2), FVector(50, Yb - Ya + 130, Ztt - Zc - 120), WallC, 7);   // cleristorio
			Box(FVector(s * (Xc + Hw) / 2, 0, Zc + 125), FVector(Hw - Xc, D, 20), Wood);   // soffitto delle navate laterali
			for (float y = Ya + 200.f; y < Yb; y += 400.f) {   // FINESTRE ALTE: vetro chiaro e un fascio di luce che scende nella navata
				Box(FVector(s * (Xc - 28), y, (Zc + 120 + Ztt) / 2 + 40), FVector(6, 110, 300), FLinearColor(1.f, 0.9f, 0.72f), false);
				Box(FVector(s * (Xc - 31), y, (Zc + 120 + Ztt) / 2 + 40), FVector(4, 14, 300), FLinearColor(0.05f, 0.05f, 0.05f), false);   // la colonnina della bifora
				if (ASpotLight* Sl = GetWorld()->SpawnActor<ASpotLight>(O + FVector(s * (Xc - 60), y, (Zc + 120 + Ztt) / 2 + 40), FVector(-s, 0.15f, -0.75f).Rotation())) {
					Sl->SpotLightComponent->SetIntensity(16000.f); Sl->SpotLightComponent->SetLightColor(FLinearColor(1.f, 0.88f, 0.68f)); Sl->SpotLightComponent->SetAttenuationRadius(1800.f);
					Sl->SpotLightComponent->SetOuterConeAngle(24.f); Sl->SpotLightComponent->SetInnerConeAngle(8.f); Sl->SpotLightComponent->SetCastShadows(false); InteriorActors.Add(Sl); } }
			for (float y = Ya; y < Yb; y += 500.f) Box(FVector(s * (Hw - 6), y + 250.f, 380), FVector(6, 90, 260), FLinearColor(0.85f, 0.75f, 0.55f), false);   // finestre basse delle navate laterali
		}
		// capriate e tetto a due falde sopra la navata centrale
		const float Pd = FMath::RadiansToDegrees(FMath::Atan2(300.f, Xc)), Lr = FMath::Sqrt(Xc * Xc + 300.f * 300.f);
		for (int32 s = -1; s <= 1; s += 2) if (AActor* Tf = BoxT(FVector(s * Xc / 2, 0, Ztt + 160), FVector(Lr + 60, D, 14), Wood, 5)) Tf->SetActorRotation(FRotator(-s * Pd, 0, 0));
		for (float y = -Hd + 250.f; y < Hd - 100.f; y += 360.f) {
			Box(FVector(0, y, Ztt + 10), FVector(2 * Xc + 40, 30, 36), Wood);   // catena
			Box(FVector(0, y, Ztt + 150), FVector(24, 24, 290), Wood, false);   // monaco
			for (int32 s = -1; s <= 1; s += 2) if (AActor* Pu = Box(FVector(s * Xc / 2, y, Ztt + 150), FVector(Lr, 26, 30), Wood, false)) Pu->SetActorRotation(FRotator(-s * Pd, 0, 0)); }
		// corsia rossa e panche
		Box(FVector(0, -100, 1), FVector(150, D - 700, 2), FLinearColor(0.32f, 0.04f, 0.04f), false);
		UStaticMesh* Pan = GolaMeshPH(TEXT("painted_wooden_bench"));
		for (float y = -Hd + 700.f; y < Hd - 950.f; y += 135.f) for (int32 s = -1; s <= 1; s += 2) {
			if (Pan) { const FBox Pb = Pan->GetBoundingBox(); const bool bLungoX = Pb.GetSize().X >= Pb.GetSize().Y; const float Ps = 240.f / FMath::Max(1.f, (float)(bLungoX ? Pb.GetSize().X : Pb.GetSize().Y));
				if (AActor* Pp = Add(Prop(Pan, O + FVector(s * 205.f, y, -Pb.Min.Z * Ps), FVector(Ps), FLinearColor(1, 1, 1, 0)))) { Pp->SetActorRotation(FRotator(0, bLungoX ? 0.f : 90.f, 0)); if (AStaticMeshActor* MzPa = Cast<AStaticMeshActor>(Pp)) if (UMaterialInterface* MzLe = GcmPBR(MzPa, TEXT("weathered_peeling_timber"), 120.f, FLinearColor(0.42f, 0.3f, 0.2f))) for (int32 Mi = 0; Mi < MzPa->GetStaticMeshComponent()->GetNumMaterials(); Mi++) MzPa->GetStaticMeshComponent()->SetMaterial(Mi, MzLe); } }   /* le panche dipinte di bianco stonavano: legno scuro */
			else { Box(FVector(s * 205.f, y, 24), FVector(240, 40, 48), Wood); Box(FVector(s * 205.f, y - 22, 60), FVector(240, 6, 70), Wood, false); } }
		// il BRACIERE DELLA FIAMMA VIGILE sul suo piedistallo dietro l'altare, tra due stendardi
		BoxT(FVector(0, Hd - 60, 50), FVector(170, 110, 100), StoneC, 7);
		if (UStaticMesh* FalM = GolaEnvMesh(TEXT("Falo_Bivacco"))) { if (AActor* Fi = Add(Prop(FalM, O + FVector(0, Hd - 60, 100), FVector(1.3f), FLinearColor(1, 1, 1, 0), false))) GolaFiammeFalo(Fi); }
		if (APointLight* Fl = GetWorld()->SpawnActor<APointLight>(O + FVector(0, Hd - 120, 330), FRotator::ZeroRotator)) { Fl->PointLightComponent->SetIntensity(16000.f); Fl->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.5f, 0.16f)); Fl->PointLightComponent->SetAttenuationRadius(1500.f); InteriorActors.Add(Fl); }
		for (int32 s = -1; s <= 1; s += 2) { Box(FVector(s * 260.f, Hd - 12, 620), FVector(130, 8, 520), FLinearColor(0.38f, 0.05f, 0.04f), false); Box(FVector(s * 260.f, Hd - 16, 620), FVector(20, 6, 520), FLinearColor(0.75f, 0.55f, 0.18f), false); }
		Box(FVector(0, Hd - 14, 900), FVector(320, 8, 40), FLinearColor(0.75f, 0.55f, 0.18f), false);   // fascia d'oro sopra il braciere
		// lampadari sopra la navata e candelieri lungo le navate laterali
		UStaticMesh* MzLamp = GolaMeshPH(TEXT("lantern_chandelier_01"));
		for (int32 k = 0; k < 3 && MzLamp; k++) if (AActor* La = Add(Prop(MzLamp, O + FVector(0, -Hd + 800.f + k * 800.f, Ztt - 180.f), FVector(1.3f), FLinearColor(1, 1, 1, 0), false))) {
			if (APointLight* Ll = GetWorld()->SpawnActor<APointLight>(O + FVector(0, -Hd + 800.f + k * 800.f, Ztt - 260.f), FRotator::ZeroRotator)) { Ll->PointLightComponent->SetIntensity(3500.f); Ll->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.62f, 0.3f)); Ll->PointLightComponent->SetAttenuationRadius(900.f); InteriorActors.Add(Ll); } }
		for (int32 s = -1; s <= 1; s += 2) for (float y = Ya + 200.f; y < Yb; y += 800.f) if (UStaticMesh* Cs = GolaMeshPH(TEXT("wooden_candlestick"))) Add(Prop(Cs, O + FVector(s * (Hw - 70.f), y, 0), FVector(1.4f), FLinearColor(1, 1, 1, 0), false));
	}
	if (bHome) { Table(FVector(200, -100, 0)); Box(FVector(W / 2 - 50, 250, 60), FVector(60, 80, 120), StoneC); }
	if (Kind == TEXT("bisca") || Kind == TEXT("arena")) {   // la fossa dei ratti del sale: 4 ratti, 3 puntate (20 / 100 / 500) — 12 posti dove puntare attorno alla fossa
		Box(FVector(0, 80, 20), FVector(360, 360, 40), FLinearColor(0.75f, 0.72f, 0.66f));   // il sale sul fondo della fossa
		for (int32 s = 0; s < 4; s++) Box(FVector(s < 2 ? 0 : (s == 2 ? 190 : -190), s >= 2 ? 80 : (s == 0 ? 270 : -110), 45), s < 2 ? FVector(380, 20, 90) : FVector(20, 380, 90), Wood);
		for (int32 b = 0; b < 3; b++) for (int32 r = 0; r < 4; r++) { const int32 Pt = b == 0 ? 20 : b == 1 ? 100 : 500;
			AActor* Bet = Box(FVector(-330 + r * 220, -250 - b * 70, 50), FVector(70, 40, 100), FLinearColor(0.35f + b * 0.15f, 0.25f, 0.15f), true);
			Interactables.Add({Bet, FString::Printf(TEXT("ratto:%d"), b * 4 + r), FString::Printf(TEXT("[%d monete] "), Pt) + RattoLabel(r)}); } }
	if (Kind == TEXT("stalla_grande")) {   // SCUDERIE: recinti in vendita, box tuoi, sacchi del cibo, pali d'addestramento, maniscalco, sellaio, recinto dell'allevamento, pista
		auto Spot = [&](FVector L, FVector Sz, FLinearColor C, const FString& Id, const FString& Lb) { AActor* A = Box(L + FVector(0, 0, Sz.Z * 0.5f), Sz, C, true); Interactables.Add({A, TEXT("scud:") + Id, Lb}); };
		const TArray<FGolaRazza>& Rz = FGolaScuderia::Razze();
		for (int32 r = 0; r < Rz.Num(); r++) Spot(FVector(-W / 2 + 80 + r * 115, D / 2 - 80, 0), FVector(90, 60, 110), FLinearColor(0.4f, 0.3f, 0.18f), FString::Printf(TEXT("compra:%d"), r), FString::Printf(TEXT("Compra: %s — %d monete (%s)"), Rz[r].Nome, Rz[r].Prezzo, Rz[r].Desc));
		for (int32 b = 0; b < 4; b++) Spot(FVector(-W / 2 + 120 + b * 200, -D / 2 + 140, 0), FVector(150, 90, 90), FLinearColor(0.32f, 0.22f, 0.12f), FString::Printf(TEXT("box:%d"), b), Stalla.IsValidIndex(b) ? FString::Printf(TEXT("Box %d: %s"), b + 1, *Stalla[b].Nome) : FString::Printf(TEXT("Box %d: vuoto"), b + 1));
		static const TCHAR* Cibo[] = { TEXT("Fieno"), TEXT("Avena"), TEXT("Mele"), TEXT("Carne") };
		for (int32 c = 0; c < 4; c++) Spot(FVector(W / 2 - 90, -250 + c * 110, 0), FVector(60, 60, 60), FLinearColor(0.6f, 0.5f, 0.25f), FString::Printf(TEXT("nutri:%d"), c), FString::Printf(TEXT("Dai %s a chi hai scelto — %d monete"), Cibo[c], FGolaScuderia::PrezzoCibo(c)));
		static const TCHAR* St[] = { TEXT("velocità"), TEXT("resistenza"), TEXT("coraggio"), TEXT("carico") };
		for (int32 s = 0; s < 4; s++) Spot(FVector(-200 + s * 130, 0, 0), FVector(30, 30, 140), Wood, FString::Printf(TEXT("addestra:%d"), s), FString::Printf(TEXT("Addestra la %s (2 giorni)"), St[s]));
		Spot(FVector(330, 150, 0), FVector(90, 70, 100), FLinearColor(0.3f, 0.3f, 0.32f), TEXT("ferri"), TEXT("Maniscalco — ferri migliori"));
		Spot(FVector(330, 20, 0), FVector(90, 70, 100), FLinearColor(0.45f, 0.3f, 0.2f), TEXT("bardatura"), TEXT("Sellaio — sella, borse, corazza"));
		Spot(FVector(-360, 150, 0), FVector(120, 90, 50), FLinearColor(0.4f, 0.5f, 0.3f), TEXT("alleva"), TEXT("Recinto dell'allevamento"));
		Spot(FVector(-360, 20, 0), FVector(120, 60, 120), FLinearColor(0.6f, 0.2f, 0.15f), TEXT("corsa"), TEXT("Corsa di oggi — 50 monete, vinci il triplo"));
		Spot(FVector(330, -110, 0), FVector(90, 60, 100), FLinearColor(0.5f, 0.45f, 0.3f), TEXT("vendi"), TEXT("Vendi chi hai scelto"));
		Spot(FVector(330, -230, 0), FVector(90, 60, 100), FLinearColor(0.35f, 0.25f, 0.2f), TEXT("allarga"), TEXT("Compra un box in più — 400 monete")); }
	if (Kind == TEXT("baba")) for (int32 i = 0; i < BabaCount(); i++) {   // gabbie e vasche lungo le pareti, una per specie
		const FVector At(-W / 2 + 130 + (i % 4) * 280, i < 4 ? D / 2 - 120 : -D / 2 + 220, 0);
		AActor* Cage = Box(At + FVector(0, 0, 60), FVector(120, 90, 120), Wood, true);
		Box(At + FVector(0, 0, 70), FVector(40, 40, 40), BabaColor(i), false);   // l'animale (segnaposto colorato finché non ci sono i modelli)
		Interactables.Add({Cage, FString::Printf(TEXT("baba:%d"), i), BabaLabel(i)}); }
	if (Kind == TEXT("casa_mia")) { AActor* Bed = Box(FVector(-W / 2 + 140, D / 2 - 130, 30), FVector(200, 110, 60), FLinearColor(0.5f, 0.35f, 0.3f));
		if (Bed && !GolaMeshPH(TEXT("old_bed_frame")) && LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Eidolon/Modelli/SM_Guild_RecruitBed/SM_Guild_RecruitBed.SM_Guild_RecruitBed"), nullptr, LOAD_NoWarn | LOAD_Quiet)) Bed->SetActorScale3D(FVector(0.02f));   /* (18 dic) nasconderlo non basta (gli interni rimettono visibile tutto): lo rimpicciolisco; c'è la branda di Simone: il cubo resta solo per dormire */
		Interactables.Add({Bed, TEXT("letto"), TEXT("Dormi fino al mattino e salva")});
		AActor* Chest = Box(FVector(-W / 2 + 60, -60, 35), FVector(90, 60, 70), Wood); Interactables.Add({Chest, TEXT("baule"), TEXT("Baule — deposito")});
		// LA TUA FAMIGLIA: mamma, papà, tua sorella e il fratellino appena nato nella culla
		struct FFam { const TCHAR* Id; const TCHAR* Label; const TCHAR* Asset; FVector At; float Yaw; };
		static const FFam Fam[] = { { TEXT("fam_mamma"), TEXT("Parla — Mamma (Eva)"), TEXT("Cittadino_2"), FVector(150, 120, 0), 200.f }, { TEXT("fam_papa"), TEXT("Parla — Papà (Isaia)"), TEXT("Cittadino_1"), FVector(300, -150, 0), 150.f },
			{ TEXT("fam_sorella"), TEXT("Parla — Tua sorella (Mira)"), TEXT("Cittadino_4"), FVector(-150, 200, 0), 220.f } };
		for (const FFam& F : Fam) { if (!FamilyPresent(F.Id)) continue; const bool bMorto = (FString(F.Id) == TEXT("fam_mamma") && Flags.Contains(TEXT("fam_morta_mamma"))) || (FString(F.Id) == TEXT("fam_papa") && Flags.Contains(TEXT("fam_morto_papa")));
			USkeletalMesh* SK = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/SK_%s.SK_%s"), F.Asset, F.Asset, F.Asset));
			AActor* Who = nullptr;
			if (SK) if (ASkeletalMeshActor* SA = GetWorld()->SpawnActor<ASkeletalMeshActor>(O + F.At, FRotator(0, F.Yaw, 0))) {
				const double MzAltezzaFamiliare = SK->GetImportedBounds().BoxExtent.Z * 2.;
				if (MzAltezzaFamiliare >= 1. && MzAltezzaFamiliare <= 2.5) SA->SetActorScale3D(FVector(100.));
				SA->GetSkeletalMeshComponent()->SetSkeletalMesh(SK); SA->GetSkeletalMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); SA->GetSkeletalMeshComponent()->SetAnimationMode(EAnimationMode::AnimationSingleNode); GolaGroundRig(SA, 0.f);
				if (UAnimSequence* An = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/A_%s_Idle.A_%s_Idle"), F.Asset, F.Asset, F.Asset)))
				{
#if WITH_EDITOR
					An->WaitOnExistingCompression(true);
					if (An->IsCompressedDataValid())
#endif
					{ if (An->GetSkeleton() == SK->GetSkeleton()) SA->GetSkeletalMeshComponent()->PlayAnimation(An, true); }
				}
				if (bMorto) { SA->SetActorRotation(FRotator(0, F.Yaw, 90)); SA->GetSkeletalMeshComponent()->Stop(); Box(F.At + FVector(30, 0, 1), FVector(260, 180, 2), FLinearColor(0.25f, 0.01f, 0.01f), false); Box(F.At + FVector(260, -120, 1), FVector(120, 40, 2), FLinearColor(0.22f, 0.01f, 0.01f), false); }   // il fatto
				InteriorActors.Add(SA); FloorActors.Add(SA); Who = SA; }
			if (!Who) Who = Box(F.At + FVector(0, 0, 85), FVector(45, 45, 170), FLinearColor(0.5f, 0.4f, 0.35f));
			Interactables.Add({Who, F.Id, F.Label}); }
		AActor* Crib = Box(FVector(-300, 260, 35), FVector(90, 60, 50), Plank); const bool bMzCullaVuota = Flags.Contains(TEXT("fam_indagine")) || FamPath == 2 || Flags.Contains(TEXT("finale_fatto"));
		if (!bMzCullaVuota && DeepestFloor >= 1) Box(FVector(-300, 260, 66), FVector(30, 30, 18), FLinearColor(0.9f, 0.85f, 0.75f), false);   // culla e fagottino (vuota se Abel è sparito)
		Interactables.Add({Crib, TEXT("fam_neonato"), bMzCullaVuota ? TEXT("La culla di Abel") : (DeepestFloor < 1 ? TEXT("La vecchia culla, vuota") : TEXT("Il tuo fratellino (Abel), nella culla"))}); }
	if (!bTemple) for (int i = 0; i < 5; i++) if (UStaticMesh* CM = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/LaGola/Env/SM_Cassa_Piccola.SM_Cassa_Piccola"))) Add(Prop(CM, O + FVector(R.FRandRange(-W / 2 + 80, W / 2 - 80), -D / 2 + 90 + R.FRandRange(0, 60), 0), FVector(1.f), FLinearColor(1, 1, 1, 0)));
	// luci calde (e una fredda nel tempio)
	const FLinearColor LC = bTemple ? FLinearColor(1.f, 0.7f, 0.42f) : FLinearColor(1.f, 0.66f, 0.34f);   /* (15 nov) la chiesa: la luce fredda viene dalle finestre, quella calda dalle candele */
	for (int i = -1; i <= 1; i++) { APointLight* L = GetWorld()->SpawnActor<APointLight>(O + FVector(i * (bGuild || bInn ? W / 4.f : 360.f), 0, Hh - 70), FRotator::ZeroRotator); L->PointLightComponent->SetIntensity(bSmith && i == -1 ? 9000 : bInn ? 2600 : bGuild ? 5200 : bTemple ? 1800 : 4200); L->PointLightComponent->SetLightColor(bSmith && i == -1 ? FLinearColor(1.f, 0.4f, 0.12f) : bGuild ? FLinearColor(0.95f, 0.88f, 0.75f) : LC); L->PointLightComponent->SetAttenuationRadius(900.f); InteriorActors.Add(L); }
	P->SetActorLocation(O + FVector(0, -D / 2 + 150, 100)); if (APlayerController* PC = Cast<APlayerController>(P->GetController())) PC->SetControlRotation(FRotator(-12, 90, 0));
	ShowArea(Label.ToUpper(), bGuild ? TEXT("parla con Orwen al bancone") : bHome ? TEXT("una casa di Soglia") : TEXT("il bancone è in fondo alla sala"));
	if (Kind == TEXT("piacere") && !Flags.Contains(TEXT("massacro_velluto")) && !(!Flags.Contains(TEXT("finale_fatto")) && Flags.Contains(TEXT("mira_morta")) && !Flags.Contains(TEXT("mira_trovata")))) {   // (la sera della furia per Mira la Casa è un'altra cosa)   // le succubi che hai vinto al piano 69 lavorano qui: si vedono, ammiccano, non combattono
		const int32 NS = FMath::Min(Rep.FindRef(TEXT("succubi_bordello")), 8); const FGolaMobDef* Ds = Mobs.FindByPredicate([](const FGolaMobDef& M) { return M.Name == TEXT("Succube"); });
		for (int32 k = 0; Ds && k < NS; k++) { const FVector At = O + FVector(-W / 2 + 300 + (k % 4) * ((W - 600) / 3.f), (k < 4 ? -D / 2 + 520.f : -D / 2 + 760.f), 110.f);
			AGolaFoe* Sf = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(FRotator(0, -90, 0), At)); if (!Sf) break;
			Sf->Init(*Ds, 69, false); Sf->bSeduce = false; Sf->bHostile = false; Sf->bArresa = true;
			Sf->Def.Voice = { TEXT("«Oh, il Discensore che ci ha battute. Passa quando vuoi.»"), TEXT("«Qui su si sta meglio che al 69. Più luce, meno frustini.»"), TEXT("«Ti tengo il divanetto caldo.» *occhiolino*"), TEXT("«Le regine ti salutano. Non dimenticano.»") };
			Sf->FinishSpawning(FTransform(FRotator(0, -90, 0), At)); Add(Sf); }
		MoglieInterno(O, W, D);
		CortigianeInterno(O, W, D);   // trenta cortigiane diverse tra cui scegliere
		if (NS > 0 && !Flags.Contains(TEXT("peccato_visto"))) { Flags.Add(TEXT("peccato_visto")); Msg(FString::Printf(TEXT("Alla Casa del Peccato ti riconoscono subito: %d succubi del piano 69 ti salutano dai divanetti."), Rep.FindRef(TEXT("succubi_bordello")))); } }
	if (Kind == TEXT("piacere") && !Flags.Contains(TEXT("finale_fatto")) && Flags.Contains(TEXT("mira_morta")) && !Flags.Contains(TEXT("mira_trovata"))) { Flags.Add(TEXT("mira_trovata"));   // il karma negativo arriva fin qui
		FTimerHandle Tm; GetWorldTimerManager().SetTimer(Tm, [this]() { if (InteriorKind == TEXT("piacere")) Msg(GolaDubbioTenutaria(this)); }, 1.2f, false);
		// LA FURIA: il cliente che era con lei è ancora qui. Lo cerchi. Poi non ti fermi più. Dopo, la Vigilanza ti dà la caccia.
		FTimerHandle Tf; GetWorldTimerManager().SetTimer(Tf, [this, O]() {
			AGolaCharacter* Pf = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!Pf || InteriorKind != TEXT("piacere")) return;
			Pf->FuriaT = 90.f; Msg(TEXT("Il cliente che era con lei ride al piano di sopra, come se niente fosse. Non senti più niente. Solo il sangue nelle orecchie. (FURIA: danni ×2, dolore dimezzato)"));
			auto Spawn = [this](const TCHAR* Nm, float Hp, float Dmg, FVector At) { FGolaMobDef G; G.Name = Nm; G.Fam = EGolaFam::Errante; G.HP = Hp; G.Speed = 380; G.Scale = 1.f; G.Tint = FLinearColor(0.35f, 0.15f, 0.2f); G.XP = 10;
				G.Attacks = { FGolaAttackDef{} }; G.Attacks[0].Damage = Dmg; G.Attacks[0].Range = 140; G.Attacks[0].Windup = 0.5f; G.Attacks[0].Cooldown = 1.2f;
				AGolaFoe* F = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(At)); if (!F) return; F->Init(G, 3, false); F->bHostile = true; F->FinishSpawning(FTransform(At)); FloorActors.Add(F); InteriorActors.Add(F); };
			Spawn(TEXT("Il cliente di Mira"), 60, 6, O + FVector(300, 250, 100));
			for (int32 i = 0; i < 4; i++) Spawn(TEXT("Buttafuori della Casa del Peccato"), 90, 12, O + FVector(-350 + i * 230, 200, 100));
			for (int32 i = 0; i < 3; i++) Spawn(TEXT("Cliente della Casa del Peccato"), 40, 6, O + FVector(-300 + i * 300, -150, 100));
			for (int32 i = 0; i < 4; i++) Spawn(TEXT("Cortigiana della Casa del Peccato"), 25, 3, O + FVector(-400 + i * 260, -300, 100));   // non si salva nessuno
			Flags.Add(TEXT("massacro_velluto")); CityChaos = FMath::Max(CityChaos, 1); AddOnore(-25.f, TEXT("il massacro della Casa del Peccato")); AddCrime(TEXT("omicidio plurimo"), 4, true, Pf->GetActorLocation()); World.Wanted = 4; CityViolenceT = 300.f;   // le guardie ti danno la caccia: quelle in strada ti attaccano a vista   // la città comincia a scivolare nel caos
		}, 6.f, false); }
	if (Kind == TEXT("casa_mia")) { Flags.Remove(TEXT("visita_casa_dovuta")); VisitaGiorno = (DeepestFloor / 5 + 1) * 5;   // visita fatta: la prossima al prossimo traguardo (ogni 5 piani)
		if (!GolaDubbioVisita(this) && FamilyPresent(TEXT("fam_sorella")) && !Flags.Contains(TEXT("mira_cucina_fatta")) && FamStage() == 0 && FamPath == 0) { FTimerHandle Tc; GetWorldTimerManager().SetTimer(Tc, [this]() { if (InteriorKind == TEXT("casa_mia") && FamilyPresent(TEXT("fam_sorella"))) CuocaInizia(); }, 1.5f, false); } }
	GolaCustodiaLuoghi(this, O);
	GolaIndiziPiano(this);
	GolaMood(GetWorld(), -1);
}
void AGolaGameMode::ExitInterior() {
	for (int32 i = Interactables.Num() - 1; i >= 0; i--) if (InteriorActors.Contains(Interactables[i].Actor)) Interactables.RemoveAt(i);
	for (AActor* A : InteriorActors) if (IsValid(A)) A->Destroy(); InteriorActors.Empty();
	if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) if (InInterior()) { P->SetActorLocation(InteriorReturn); if (APlayerController* PC = Cast<APlayerController>(P->GetController())) PC->SetControlRotation(FRotator(-12, -90, 0)); }
	InteriorKind.Empty(); GolaMood(GetWorld(), CurrentFloor);
}

// ---------------- Interaction ----------------
void AGolaGameMode::Interact(AGolaCharacter* P) {
	if (MenuKind > 0 || (FinFase > 0 && FinFase != 4)) return;
	FInteractable* Best = FocusInteractable(P);
	if (!Best) return;
	const FString K = Best->Kind;
	if (bLoreOn && GolaPatto::Usa(this, *Best)) return;
	if (GolaContrattoUsa(this, K)) return;
	if (GolaCustodiaPassaggio(this, P, K)) return;
	if (GolaBakunawa::Usa(this, K, P)) return;
	if (GolaNerysUsa(this, K, P)) return;
	if (GolaYsmeraUsa(this, K, P)) return;
	if (bLoreOn && GolaIndizioUsa(this, K, P)) return;
	if (bLoreOn) GolaIndizioDialogo(this, K, P);
	if (ZeroInvito(K)) return;
	if (FedeInteract(K, P)) return; if (FinaleInteract(K, P)) return;   // edicole, botteghe, servizi del borgo, case private (GolaBorgo.cpp)
	if (K.StartsWith(TEXT("folla:")) && TryCatchThief(FCString::Atoi(*K.Mid(6)), P)) return;
	if (K.StartsWith(TEXT("folla:")) && MoglieInteract(FCString::Atoi(*K.Mid(6)), P)) return;   // la moglie del cliente della Casa del Peccato
	if (K.StartsWith(TEXT("moglie_"))) { MoglieCasa(K, P); return; }
	if (K.StartsWith(TEXT("folla:"))) { const FString T = CrowdTalk(FCString::Atoi(*K.Mid(6))); if (!T.IsEmpty()) Msg(T); return; }
	if (K == TEXT("luogo:pesca")) { PescaApri(); return; }
	if (K == TEXT("luogo:pesca_av")) { PescaLuogo = FMath::Clamp(AvampostoN, 1, 4); PescaApri(); return; }   // laghetto dell'avamposto: pesci rari
	if (K == TEXT("taverna")) { TavernaApri(); return; }
	if (K == TEXT("bordello") || K == TEXT("piacere")) { BordelloEntra(P); return; }
	if (K.StartsWith(TEXT("cortigiana:"))) { BordelloEntra(P, FCString::Atoi(*K.Mid(11))); return; }   // hai scelto tu con chi   // la Casa del Peccato: cortigiane e, dopo il piano 69, le succubi
	if (K.StartsWith(TEXT("succube:"))) { for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (It->GetName() == K.Mid(8)) { VellutoAccetta(*It); break; } return; }
	// Non cambiare piano mentre il Tick deve ancora concludere il transito precedente.
	if ((PortaApreT > 0.f || BoccaDescent > 0.f) &&
		(K == "stairs_down" || K == "stairs_up" || K == "return" || K == "lair_door")) return;
	if ((K == TEXT("stairs_down") || K == TEXT("stairs_up") || K == TEXT("return")) && CurrentFloor == 69 && VellutoBloccato()) { VellutoGuerra(); Msg(TEXT("Le porte del Velluto sono sbarrate col velluto e col ferro. «Te ne vai già? No, tesoro. Da qui non esci finché non vinci.»")); return; }
	if (K == TEXT("velluto_reception")) { Msg(TEXT("La receptionist alza gli occhi, rossetto nero e sorriso storto: «Ingresso libero, tesoro. Le stanze sono tutte occupate... dalle ragazze che ti aspettano. Le regine sono in fondo. Se vinci tu, lavoriamo per te.»")); return; }
	if (K == TEXT("rifornimenti")) { if (Flags.Contains(FString::Printf(TEXT("rif_%d_%d"), CurrentFloor, World.Day))) { Msg(TEXT("La cassa è vuota. La Gilda la riempie una volta al giorno.")); return; } Flags.Add(FString::Printf(TEXT("rif_%d_%d"), CurrentFloor, World.Day)); P->Potions++; P->AcquaBenedetta = FMath::Min(5, P->AcquaBenedetta + 1); Msg(TEXT("Rifornimenti della Gilda: +1 erba curativa, +1 acqua benedetta.")); return; }
	if (K.StartsWith(TEXT("raccolta:"))) {
        if (!IsValid(Best->Actor) || Best->Actor->IsHidden()) return;
        const FString T = K.Mid(9);
        if (T != TEXT("erbe") && T != TEXT("minerale") && T != TEXT("ossa")) return;
        const int32 N = FMath::RandRange(1, 3);
		const FString Mat = T == TEXT("erbe") ? TEXT("Erba della Gola") : T == TEXT("minerale") ? TEXT("Minerale della Gola") : TEXT("Ossa antiche"); Materials.FindOrAdd(Mat) += N;
		if (T == TEXT("erbe") && FMath::FRand() < 0.35f) { P->Potions++; Msg(FString::Printf(TEXT("+%d %s e un'erba curativa."), N, *Mat)); } else Msg(FString::Printf(TEXT("+%d %s"), N, *Mat));
		GolaSfx2D(this, T == TEXT("minerale") ? TEXT("Colpo_Metallo") : TEXT("Pozione"), 0.6f, 1.1f);
		Best->Actor->SetActorHiddenInGame(true);
        Best->Actor->SetActorEnableCollision(false);
        Best->Kind = TEXT("raccolto");
        UE_LOG(LogTemp, Display, TEXT("[RACCOLTA] piano=%d tipo=%s quantita=%d radice=%s nascosta=%d collisione=%d"),
            CurrentFloor, *T, N, *Best->Actor->GetName(), int32(Best->Actor->IsHidden()), int32(Best->Actor->GetActorEnableCollision()));
        return;
    }
	if (K.StartsWith(TEXT("negozio:"))) { NegozioApri(K.Mid(8)); return; }
	if (K.StartsWith(TEXT("avv:"))) { Msg(AvampostoVoce(FCString::Atoi(*K.Mid(4)))); return; }
	if (K == TEXT("avamposto_fabbro")) { AvampostoRipara(P); return; }
	if (K == TEXT("avamposto_scendi")) { const int32 F = AvampostoN * 20 + 1; TracciaDa = -AvampostoN * 20; ExitInterior(); EnterFloor(F); return; }
	if (K == TEXT("avamposto_ritorno")) { SaveGame(TEXT("avamposto")); ExitInterior(); EnterCity(); return; }
	if (K == TEXT("fabbri") || K == TEXT("frecciaio") || K == TEXT("armaiolo") || K == TEXT("sarto") || K == TEXT("gioielliere") || K == TEXT("accessori") || K == TEXT("alchimista") || K == TEXT("canne")) { NegozioApri(K); return; }
	if (K == TEXT("mappa_piano")) { for (int32 k = 0; k < Seen.Num(); k++) Seen[k] = 1; bMappaPiano = true; Msg(TEXT("Srotoli la pergamena: qualcuno ha disegnato tutto il piano, fino all'ultima nicchia. Scale, padrone, casse: ora li vedi sulla mappa.")); GolaSfx2D(this, TEXT("Cassa"), 0.5f, 1.3f); if (Best->Actor) Best->Actor->Destroy(); Best->Actor = nullptr; Best->Kind = TEXT("raccolto"); return; }
	if (K == TEXT("indizio_chiave")) {   // dove sta il portachiavi: direzione e distanza, e un segnalino dorato sulla minimappa per un po'
		AGolaFoe* Pc = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (It->bCarriesKey && !It->bDead) { Pc = *It; break; }
		if (!Pc) { Msg(KeyDrop.IsValid() ? TEXT("Le orme finiscono in una pozza di sangue: la chiave è già per terra, da qualche parte.") : TEXT("Le orme non portano da nessuna parte: chi aveva la chiave non c'è più.")); return; }
		const FVector D = Pc->GetActorLocation() - P->GetActorLocation(); const float Ang = FMath::RadiansToDegrees(FMath::Atan2(D.X, -D.Y));   // 0 = nord (-Y), 90 = est (+X)
		static const TCHAR* Dir[8] = { TEXT("nord"), TEXT("nord-est"), TEXT("est"), TEXT("sud-est"), TEXT("sud"), TEXT("sud-ovest"), TEXT("ovest"), TEXT("nord-ovest") };
		const int32 Di = ((FMath::RoundToInt(Ang / 45.f) % 8) + 8) % 8; KeyHintT = 120.f;
		Msg(FString::Printf(TEXT("Orme pesanti, artigli, e un campanello spezzato: chi ha la chiave è passato di qui. È a %s, a circa %.0f metri. È più grosso degli altri: lo riconoscerai."), Dir[Di], D.Size2D() / 100.f)); return; }
	if (K.StartsWith(TEXT("tossico:"))) { TossicoParla(FCString::Atoi(*K.Mid(8))); return; }
	if (K == TEXT("medico_citta")) { MedicoCitta(P); return; }
	if (K == TEXT("medico_gola")) { AGolaFoe* Mg = MedicoGola.Get(); if (!Mg || Mg->bDead) { Msg(TEXT("Il medico è morto. La borsa delle cure è sparsa per terra, rotta.")); return; } NegozioApri(TEXT("medico_gola")); return; }
	if (K.StartsWith(TEXT("bevi:"))) { TavernaOrdina(FMath::Clamp(FCString::Atoi(*K.Mid(5)), 0, 2), P); return; }   // un bicchiere al bancone (Locanda, Casa del Peccato, il Velluto): la vista ondeggia, il coraggio sale
	if (K.StartsWith(TEXT("cristallo:"))) {   // cristallo di minerale magico nella tana: se lo prendi tu, il padrone non può mangiarlo (niente evoluzione dei minerali)
		const int32 Bc = FCString::Atoi(*K.Mid(10)); const int32 Ec = BossElemMinerale(Bc);
		if (Brains.IsValidIndex(Bc)) Brains[Bc].Cristalli = FMath::Max(0, Brains[Bc].Cristalli - 1);
		Materials.FindOrAdd(FString::Printf(TEXT("Minerale magico (%s)"), FGolaGear::ElemNome(Ec)))++;
		Msg(Brains.IsValidIndex(Bc) && Brains[Bc].Cristalli == 0 ? TEXT("Hai preso l'ultimo cristallo: il padrone di questa tana non avrà più niente da mangiare qui.") : TEXT("Stacchi il cristallo: è caldo, vibra. Uno in meno per il padrone."));
		GolaSfx2D(this, TEXT("Colpo_Metallo"), 0.6f, 1.4f); if (Best->Actor) Best->Actor->Destroy(); Best->Actor = nullptr; Best->Kind = TEXT("raccolto"); return; }
	// i LUOGHI APERTI della città: prima rispondevano tutti "presto qui ci sarà qualcosa da fare"
	if (K == TEXT("luogo:alimentari")) { if (World.Hour < 6.f || World.Hour > 20.f) { Msg(TEXT("Il mercato alimentare è chiuso: i banchi riaprono all'alba.")); return; } TavernaApri(); Msg(TEXT("«Pane nero, zuppa, pesce salato. Mangia: laggiù non trovi niente di buono.»")); return; }   // il cibo come alla taverna (coraggio, sazietà)
	if (K == TEXT("rito:benedici")) { RitoApri(true); return; }
	if (K == TEXT("rito:maledici")) { if (World.Hour > 5.f && World.Hour < 21.f) { Msg(TEXT("Il pentacolo è coperto da un telo. «Torna col buio», dice una voce da sotto la bancarella.")); return; } RitoApri(false); return; }
	if (K == TEXT("luogo:mercatonero")) { if (World.Hour > 5.f && World.Hour < 21.f) { Msg(TEXT("Di giorno qui ci sono solo casse vuote. Il Mercato Nero apre col buio.")); return; } NegozioApri(TEXT("mercatonero")); return; }
	if (K == TEXT("luogo:arena")) { EnterInterior(TEXT("arena"), TEXT("Arena — la fossa dei ratti del sale"), Best->Actor); return; }   // le scommesse sui ratti (la stessa fossa della bisca)
	if (K == TEXT("luogo:addestramento")) {   // allenamento con le reclute di Dorn: monete in cambio di pratica con l'arma che impugni
		const int32 Costo = 15; if (World.Hour < 6.f || World.Hour > 17.f) { Msg(TEXT("Le reclute sono rientrate in caserma. Si torna ad allenarsi domattina.")); return; }
		if (P->Monete < Costo) { Msg(FString::Printf(TEXT("Il sergente vuole %d monete per un'ora sul campo."), Costo)); return; }
		P->Monete -= Costo; P->UsaAbilita(P->AbilitaArma(), 40.f); P->Stamina = FMath::Max(0.f, P->Stamina - 40.f); World.Hour = FMath::Min(23.9f, World.Hour + 1.f);
		Msg(FString::Printf(TEXT("Un'ora di colpi contro i manichini e le reclute di Dorn (-%d monete). L'arma ti pesa meno in mano."), Costo)); GolaSfx2D(this, TEXT("Colpo_Metallo"), 0.6f, 1.f); return; }
	if (K == TEXT("luogo:cimitero") || K == TEXT("luogo:giardini")) {   // un posto quieto: una volta al giorno il Vuoto si ritira un poco
		const bool bCim = K == TEXT("luogo:cimitero"); const FString Fl = FString::Printf(TEXT("quiete_%s_%d"), bCim ? TEXT("cim") : TEXT("giar"), World.Day);
		if (!bCim && (World.Hour < 8.f || World.Hour > 19.f)) { Msg(TEXT("I cancelli dei Giardini della Regina sono chiusi. Le guardie della Corte ti guardano storto.")); return; }
		if (Flags.Contains(Fl)) { Msg(bCim ? TEXT("Hai già passato del tempo tra le lapidi, oggi.") : TEXT("Hai già camminato nei giardini, oggi.")); return; }
		Flags.Add(Fl); P->AddVuoto(-15.f); P->Stamina = P->MaxStamina;
		Msg(bCim ? TEXT("Ti siedi tra le lapidi dei Discensori che non sono tornati. Nessuno ti chiama per nome, qui. Il Vuoto si ritira un poco.") : TEXT("Siepi potate, acqua che scorre, niente che abbia fame. Per un momento la Gola sembra lontana. Il Vuoto si ritira un poco."));
		return; }
	if (K.StartsWith(TEXT("luogo:"))) { Msg(Best->Label); return; }   // gli altri luoghi raccontano solo cosa sono
	if (K == TEXT("fam_sorella")) { MiraOpen(); return; }   // con Mira puoi passare del tempo
	if (K == TEXT("fam_mamma") || K == TEXT("fam_papa")) { FamTalk(K); return; }   // visite: tutte le opzioni di dialogo
	if (K.StartsWith(TEXT("fam_"))) { Msg(FamilyLine(K)); if (K == TEXT("fam_neonato") && DeepestFloor >= 1) Flags.Add(TEXT("abel_visto")); return; }   // la famiglia: dipende dal karma e da quanto sei stato via
	if (K.StartsWith(TEXT("ratto:"))) { const int32 Ix = FCString::Atoi(*K.Mid(6)); RattiScommessa(Ix % 4, Ix / 4 == 0 ? 20 : Ix / 4 == 1 ? 100 : 500, P); return; }
	if (K == TEXT("setta") && SettaPrendi(P)) return;
	if (K == TEXT("setta_muro")) { if (Flags.Contains(TEXT("campana_ossidiana"))) { Msg(TEXT("La campana d'ossidiana vibra senza suono. Il muro si apre come una bocca.")); EnterSetta(1); } else Msg(TEXT("Un muro con inciso una campana senza batacchio. La pietra è tiepida, come se dietro ci fosse qualcuno.")); return; }
	if (K == TEXT("setta_lapide")) { Msg(TEXT("La lapide scivola di lato. Sotto, una scala che scende nel buio.")); EnterSetta(2); return; }
	if (K == TEXT("setta_esci")) { ExitInterior(); return; }
	if (K.StartsWith(TEXT("indizio:"))) { const int32 Ix = FCString::Atoi(*K.Mid(8)); Flags.Add(FString::Printf(TEXT("indizio_%d"), Ix)); CurDlg = FGolaDialogue(); CurDlg.Id = TEXT("indizio"); FGolaNode Nd; Nd.Speaker = TEXT("Indizio della setta"); Nd.Line = SettaIndizio(Ix); FGolaChoice Ch; Ch.Text = TEXT("Metti via"); Nd.Choices.Add(Ch); CurDlg.Nodes.Add(Nd); DlgNode = 0; return; }
	if (K == TEXT("setta")) { Msg(TEXT("«...la terza campana, quando il sale diventa nero...» Si accorgono di te e smettono di parlare.")); CultLife = 0.f; return; }
	if (K.StartsWith(TEXT("fogne:"))) { EnterSewers(FCString::Atoi(*K.Mid(6))); return; }
	if (K.StartsWith(TEXT("fogne_esci:"))) { InteriorReturn = TombinoCitta(FCString::Atoi(*K.Mid(11)) - 1) + FVector(0, -180, 100); ExitInterior(); Msg(TEXT("Risali all'aria aperta. Puzzi di sale e di fogna.")); return; }
	if (K == TEXT("fogne_quest")) { SewerQuestTalk(P); return; }
	if (K.StartsWith(TEXT("fogne_cassa:"))) { if (Flags.Contains(K)) { Msg(TEXT("Vuota. L'hai già aperta.")); return; } Flags.Add(K); const int32 G = FMath::RandRange(15, 60); P->Monete += G; Msg(FString::Printf(TEXT("Nella cassa marcia: %d monete bagnate."), G)); return; }
	if (K == TEXT("fogne_grata")) { if (GolaDubbioGrata(this)) return; if (Flags.Contains(TEXT("grata_fogne"))) { Msg(TEXT("Sotto la grata non c'è più niente.")); return; } Flags.Add(TEXT("grata_fogne")); P->Monete += 120; Msg(TEXT("Infili il braccio tra le sbarre: un anello d'oro incrostato di sale. Lo venderai bene. (+120 monete)")); return; }
	if (K.StartsWith(TEXT("scud:"))) { ScuderiaAzione(K.Mid(5), P); return; }
	if (K.StartsWith(TEXT("baba:"))) { BabaBuy(FCString::Atoi(*K.Mid(5)), P); return; }
	if (K == TEXT("letto")) { World.Hour = 7.f; World.Day++; P->HP = P->MaxHP; GolaTam::Aggiorna(this, true); SaveGame(TEXT("letto")); return; }
	if (K == TEXT("baule")) { BauleTab = 0; OpenMenu(12); return; }   // deposito
	if (K.StartsWith(TEXT("avventore:"))) { const FString Chi = K.Mid(10);   // (13 nov) le persone dentro gli edifici
		static const TMap<FString, TArray<FString>> Mie = {
			{ TEXT("Ghorza"), { TEXT("«Bevo per quelli che non tornano. Stanotte bevo parecchio.»"), TEXT("«Gli umani contano i piani. Noi contiamo i morti.»") } },
			{ TEXT("Capitano Dorn"), { TEXT("«Anche la Vigilanza ha sete, Discensore. Non dirlo in giro.»"), TEXT("«Se qualcuno sale dalla Gola senza la Gilda, voglio saperlo.»") } },
			{ TEXT("Sela"), { TEXT("«La malva nera cresce solo dove qualcuno ha pianto.»"), TEXT("«Maud vende, io raccolgo. Così almeno nessuna delle due mente.»") } } };
		static const TArray<FString> Comuni = { TEXT("«Dicono che al piano tre canti qualcuno. Io dico che è il vento nelle ossa.»"), TEXT("«La birra del Mulo è l'unica cosa onesta di Soglia.»"),
			TEXT("«Mio fratello è sceso col rango F. È tornato col rango S... e senza un occhio.»"), TEXT("«Non guardare troppo a lungo nella Gola. Guarda indietro.»"), TEXT("«Il sale si mangia anche la luce, laggiù.»"),
			TEXT("«Se vedi un Errante in città non toccarlo: chiama la Vigilanza.»"), TEXT("«Ho venduto il mio cavallo per una mappa. La mappa era sbagliata.»") };
		const TArray<FString>* LMie = Mie.Find(Chi); const FString TFrase = LMie ? (*LMie)[FMath::RandRange(0, LMie->Num() - 1)] : Comuni[FMath::RandRange(0, Comuni.Num() - 1)];
		Msg(FString::Printf(TEXT("%s: %s"), *Chi, *TFrase)); return; }
	if (K.StartsWith(TEXT("door:"))) { FString L = Best->Label; L.RemoveFromStart(TEXT("Entra — ")); EnterInterior(K.Mid(5), L, Best->Actor); return; }
	if (K == "exit") { ExitInterior(); return; }
	if (K == "bacheca") { OpenMenu(1); return; }   // bacheca delle missioni della Gilda (menu)
	if (K == "lair_door") {
		if (!P->bHasFloorKey) { Msg(TEXT("La porta della tana non ha maniglia, solo una serratura. Serve la Chiave del Piano.")); return; }
		const int32 MzLb = MajorBrainOf(CurrentFloor);
		if (!Brains.IsValidIndex(MzLb) || !Bosses.IsValidIndex(MzLb) || Brains[MzLb].LairFloor != CurrentFloor ||
			!Brains[MzLb].bAlive || bLairOpen) return;

		extern FVector GolaStanzaBoss(AGolaGameMode*, const FString&, int32);
		const FVector MzC = GolaStanzaBoss(this, Bosses[MzLb].Name, Bosses[MzLb].LairFloor);
		// Se il trasferimento fallisce, la chiave e la porta restano disponibili per riprovare.
		if (!P->SetActorLocation(MzC + FVector(0.f, -1550.f, P->GetSimpleCollisionHalfHeight() + 10.f),
			false, nullptr, ETeleportType::TeleportPhysics)) return;
		P->bHasFloorKey = false; bLairOpen = true; for (FInteractable& I : Interactables) if (I.Kind == TEXT("lair_door") && I.Actor) { I.Actor->Destroy(); I.Actor = nullptr; }
		Interactables.RemoveAll([](const FInteractable& I) { return I.Kind == TEXT("lair_door"); }); GolaSfx2D(this, TEXT("Porta"), 1.f, 0.7f);
		GolaTraccia(FString::Printf(TEXT("tana_aperta %d"), CurrentFloor));
		P->SetActorRotation(FRotator(0.f, 90.f, 0.f));
		if (APlayerController* MzPc = Cast<APlayerController>(P->GetController())) MzPc->SetControlRotation(FRotator(-8.f, 90.f, 0.f));

		FBossBrain& MzRichiamo = Brains[MzLb];
		if (MzRichiamo.Floor != CurrentFloor || MzRichiamo.bTraveling)
		{
			MzRichiamo.bRoaming = false;
			MzRichiamo.Dest = CurrentFloor;
			MzRichiamo.Restless = 0.f;
			if (MzRichiamo.bVagante)
			{
				// WorldTick salta i vaganti. Mantieni la loro forma e le due fasi.
				MzRichiamo.bTraveling = false;
				MzRichiamo.TravelT = 0.f;
				MzRichiamo.Floor = CurrentFloor;
				SpawnBossActor(MzLb);
			}
			else
			{
				// Anche una partenza ancora in corso va deviata verso la tana.
				MzRichiamo.bTraveling = true;
				MzRichiamo.TravelT = 6.f;
				Msg(FString::Printf(TEXT("Dalla tana sale un richiamo. %s torna a casa: hai pochi secondi."), *Bosses[MzLb].Name));
				return;
			}
		}
		if (IsValid(ActiveBoss) && !ActiveBoss->bDead && ActiveBoss->bBoss && ActiveBoss->BrainIdx == MzLb)
		{
			ActiveBoss->SetActorLocation(MzC + FVector(0.f, 650.f, 200.f), false, nullptr, ETeleportType::TeleportPhysics);
			P->LockTarget = ActiveBoss;
			IntroFloor = -1;
		}
		GolaBakunawa::Ingresso(this, P, MzC);
		Msg(FString::Printf(TEXT("Entri nella tana di %s."), *Bosses[MzLb].Name));
		return;
	}
	if ((K == "stairs_down" || K == "stairs_down_argano") && CurrentFloor == 0 && Flags.Contains(TEXT("visita_casa_dovuta")) && !FParse::Param(FCommandLine::Get(), TEXT("collaudo")) && !FParse::Param(FCommandLine::Get(), TEXT("partita"))) {
		Msg(TEXT("Prima di scendere passa da casa: la tua famiglia ti aspetta. (Casa tua, vicino alla piazza)")); return; }
	if ((K == "stairs_down" || K == "stairs_down_argano") && CurrentFloor == 0 && Flags.Contains(TEXT("zero_mira")) && !Flags.Contains(TEXT("finale_fatto"))) { if (FinFase == 0) FinaleRiprendi(); return; }
	if ((K == "stairs_down" || K == "stairs_down_argano") && CurrentFloor == 0 && Flags.Contains(TEXT("fin_iniziato")) && !Flags.Contains(TEXT("finale_fatto"))) { FinaleRiprendi(); return; }
	if (K == "stairs_down" && CurrentFloor == 0 && DeepestFloor > 1 && !FParse::Param(FCommandLine::Get(), TEXT("collaudo")) && !FParse::Param(FCommandLine::Get(), TEXT("partita"))) { ArganoSel = FMath::Clamp(ArganoSel > 0 ? ArganoSel : DeepestFloor, 1, DeepestFloor); if (const int32 PM = PianoMissione()) { ArganoSel = FMath::Clamp(PM, 1, DeepestFloor); Msg(FString::Printf(TEXT("Missione della Gilda: vai al piano %d.%s"), PM, PM > DeepestFloor ? TEXT(" L'argano arriva solo fin dove sei già sceso: il resto a piedi.") : TEXT(""))); } OpenMenu(6); return; }   // ARGANO: scegli il piano, fino al più profondo che hai conquistato
	if (K == "stairs_down") {
		if (CurrentFloor > 0 && !P->bHasFloorKey && !(CurrentFloor % 10 == 0 && bLairOpen)) { Msg(TEXT("Le scale sono sigillate. Serve la Chiave del Piano.")); return; }
		if (CurrentFloor >= BoccaStart) return; // dal 91 si usa esclusivamente il gancio
		if (CurrentFloor > 0 && CurrentFloor % 10 == 0)
		{
			const int32 MzGuardiano = MajorBrainOf(CurrentFloor);
			// Il padrone può essere lontano o in viaggio senza un attore sul piano.
			if (!bLairOpen || !Brains.IsValidIndex(MzGuardiano) || Brains[MzGuardiano].bAlive)
			{
				Msg(TEXT("Per scendere devi aprire la tana e sconfiggere il padrone."));
				return;
			}
		}
		if (CurrentFloor > 0 && !bPortaAperta)
		{
			// Anche senza il modello dell'anta si può scegliere se scendere o tornare.
			if (bScendiCorda || !ExitLeaf.IsValid()) { PortaApertaECorda(); return; }
			PortaApreT = PortaDurata;
			PortaDest = CurrentFloor + 1;
			P->GetCharacterMovement()->DisableMovement();
			GolaSfx2D(this, TEXT("Porta"), 1.f, 0.6f);
			P->Say(TEXT("La chiave gira. La porta si apre."));
			return;
		}
		if (CurrentFloor > 0 && CurrentFloor % 5 == 0) Checkpoint = CurrentFloor + 1;
		TracciaDa = CurrentFloor;
		if (const int32 Av = AvampostoDi(CurrentFloor + 1)) { EnterAvamposto(Av); return; }
		const int32 MzPartenza = CurrentFloor;
        EnterFloor(CurrentFloor + 1);
        if (bArrivoVerificato && CurrentFloor == MzPartenza + 1 && (MzPartenza == 0 || MzPartenza == 1))
            GolaPassoPiano(MzPartenza, CurrentFloor, MzPartenza == 0 ? TEXT("gabbia") : TEXT("uscita"));
        return;
	}
	if (K == "bocca") {
        if (!P->bHasFloorKey && !(CurrentFloor == 100 && bLairOpen)) { Msg(TEXT("Il gancio non scende: la Bocca vuole la Chiave del Piano.")); return; }
        if (BoccaDescent > 0.f) return;
        if (CurrentFloor == 100)
        {
            // La chiave apre la tana e viene consumata. Non basta averla in borsa.
            const int32 MzPadrone = MajorBrainOf(CurrentFloor);
            const bool bMzPatto = GolaSetteVersi(this) && (Flags.Contains(TEXT("ninna_nyx")) != Flags.Contains(TEXT("ninna_erebo")));
            const bool bMzSconfitti = Flags.Contains(TEXT("coppia_morta")) &&
                !Flags.Contains(TEXT("ninna_nyx")) && !Flags.Contains(TEXT("ninna_erebo"));
            if ((!bMzSconfitti && !bMzPatto) || !bLairOpen || !Brains.IsValidIndex(MzPadrone) || Brains[MzPadrone].bAlive ||
                (CoppiaNyx.IsValid() && !CoppiaNyx->bDead) || (CoppiaErebo.IsValid() && !CoppiaErebo->bDead))
            {
                Msg(TEXT("Il gancio resta fermo. Sconfiggi Erebo e Nyx nella tana."));
                return;
            }
        }

        BoccaDescent = 6.f; BoccaTarget = CurrentFloor + 1; P->GetCharacterMovement()->DisableMovement(); P->Say(TEXT("Ti agganci. La catena cigola. Le pareti ti guardano.")); P->AddVuoto(8.f); return; }
	if (K == "stairs_up") { if (CurrentFloor > BoccaStart) { Msg(TEXT("La Bocca si è richiusa sopra di te. Solo la Pietra del Ritorno porta su.")); return; } if (CurrentFloor <= 1)
        {
            const bool bMzRientro = CurrentFloor == 1;
            GArrivoCorde = true;
            EnterCity();
            if (bMzRientro && bArrivoVerificato && CurrentFloor == 0)
            {
                GolaPassoPiano(1, 0, TEXT("corda"));
                SaveGame(TEXT("Corda di risalita"));
            }
            return;
        } EnterFloor(CurrentFloor - 1); return; }
	if (K == "return")
    {
        const int32 MzOrigine = CurrentFloor;
        SaveGame(TEXT("Pietra del Ritorno"));
        EnterCity();
        if (MzOrigine == 1 && bArrivoVerificato && CurrentFloor == 0) GolaPassoPiano(1, 0, TEXT("pietra"));
        return;
    }
	if (K == "fonte") { P->Sete = 100.f; P->AcquaBenedetta = FMath::Min(5, P->AcquaBenedetta + 2); Msg(TEXT("Bevi dalla fonte. Sete piena, +2 Acqua benedetta (max 5).")); return; }
	if (K == "fire") { P->RestAtFire(); SaveGame(TEXT("fuoco")); if (P->Lacer >= 50 && !Flags.Contains("spettro_offered")) { Flags.Add("spettro_offered"); StartDialogue("spettro"); } return; }
	if (K == "guild") { Flags.Add("obj_gilda"); CheckRank(P); if (bExamActive && Flags.Contains("exam_done")) { bExamActive = false; Flags.Remove("exam_done"); Flags.Add("exam_done_once"); P->GuildPoints += 300; Msg(TEXT("Orwen: «Sei tornato con la zanna. Promosso.» (+300 Gilda)")); CheckRank(P); return; } StartDialogue("gilda"); return; }
	if (K == "smith" && !Flags.Contains("act_repair") && !Flags.Contains("act_evolve")) { if (!Flags.Contains("brannoc_seen")) { Flags.Add("brannoc_seen"); StartDialogue("brannoc"); } else OpenMenu(4); return; }   // dopo la prima chiacchierata: la fucina (menu)
	if (K == "smith") { const bool bEvo = Flags.Contains("act_evolve"); Flags.Remove("act_repair"); Flags.Remove("act_evolve");
		if (bEvo) { // fucina: prova i rami in ordine; il primo pronto evolve (costa 5 materiali); altrimenti mostra la scheda con le soglie mancanti
			int32 Tot = 0; for (auto& Kv : Materials) Tot += Kv.Value; const FGolaWeaponNode* N = FGolaWeaponDB::Find(P->Weapon.Name);
			if (!N || N->Branches.Num() == 0) { Msg(TEXT("Brannock: «Questa è al massimo. Non c'è altro ferro da darle.»")); return; }
			if (Tot < 5) { Msg(FString::Printf(TEXT("Brannock: «Cinque materiali per il fuoco. Ne hai %d.»\n%s"), Tot, *P->WeaponSheet())); return; }
			for (int32 i = 0; i < N->Branches.Num(); i++) { FString Out; if (P->TryEvolve(i, Out)) { int32 Left = 5; for (auto& Kv : Materials) { const int32 take = FMath::Min(Kv.Value, Left); Kv.Value -= take; Left -= take; } Msg(FString::Printf(TEXT("Brannock: «Ecco.» %s"), *Out)); NpcEvent("brannoc", "aiuto", 0.4f, TEXT("gli hai dato lavoro")); return; } }
			Msg(TEXT("Brannock: «Non è pronta. Guarda le soglie.»\n") + P->WeaponSheet()); return; }
		// gemma: il primo materiale in inventario diventa una gemma d'affinità
		for (auto& Kv : Materials) if (Kv.Value > 0) { FString Out; P->ApplyGem(Kv.Key, Out); Kv.Value--; P->WeaponWHP = 100; Msg(FString::Printf(TEXT("Brannock ripara l'arma e incastona %s"), *Out)); return; }
		if (P->WeaponWHP < 100.f && P->Monete >= 10) { P->Monete -= 10; P->WeaponWHP = 100; Msg(TEXT("Brannock ripara l'arma per 10 monete. Porta materiali: diventano gemme d'affinità.")); return; }
		P->WeaponWHP = 100; Msg(TEXT("Brannock ripara l'arma. Porta materiali: diventano gemme d'affinità.")); return; }
	if (K == "shop" && !Flags.Contains("erb_seen")) { Flags.Add("erb_seen"); StartDialogue("erborista"); return; }
	if (K == "shop" && Flags.Contains("erb_seen")) { NegozioApri(TEXT("erborista")); return; }   // negozio dell'erborista: la manina come gli altri negozi
	if (K == "shop" && P->Potions < 3 && P->Monete >= 15) { P->Monete -= 15; P->Potions++; Msg(FString::Printf(TEXT("Erborista: «Erba curativa, quindici monete.» (erbe %d, monete %d)"), P->Potions, P->Monete)); return; }
	if (K == "shop" && !P->bHasCompass) { int32 Tot = 0; for (auto& Kv : Materials) Tot += Kv.Value; if (Tot >= 8) { for (auto& Kv : Materials) Kv.Value = 0; P->bHasCompass = true; Msg(TEXT("Erborista: «Una Bussola di Sangue. Punta verso chi ha mangiato di più.» (−8 materiali) Premi B.")); return; } Msg(FString::Printf(TEXT("Erborista: la Bussola di Sangue costa 8 materiali (hai %d). Erba amara gratis, intanto."), Tot)); }
	if (K == "shop" && P->AcquaBenedetta < 5) { int32 Tot = 0; for (auto& Kv : Materials) Tot += Kv.Value; if (Tot >= 1) { for (auto& Kv : Materials) if (Kv.Value > 0) { Kv.Value--; break; } P->AcquaBenedetta++; Msg(FString::Printf(TEXT("Erborista: «Acqua benedetta, un materiale la fiasca.» (%d/5)"), P->AcquaBenedetta)); return; } }
	if (K == "shop") { P->Lacer = FMath::Min(100.f, P->Lacer + 1.f); P->AddVuoto(-25.f); P->HP = FMath::Min(P->MaxHP * (1.f - P->Lacer / 200.f), P->HP + 40); Msg(TEXT("Erba amara: il Vuoto si ritira, ma ti costa un pezzo di te.")); return; }
	if (K == "inn" && P->HP < P->MaxHP * 0.9f && P->Monete >= 8) { P->Monete -= 8; P->HP = P->MaxHP; P->Stamina = P->MaxStamina; P->Sete = 100.f; Msg(TEXT("Garin: «Zuppa calda e un letto. Otto monete.» Vita, stamina e sete al massimo.")); return; }
	if (K == "inn") { StartDialogue("oste"); return; }
	if (K == "temple") { StartDialogue("concilio"); return; }
	if (K == "stable") {   // stalla: compri le cavalcature con le monete; poi le richiami ovunque (tasto 1)
		static const TCHAR* Nm[] = { TEXT("il cavallo"), TEXT("il cervo bianco"), TEXT("il cinghiale da guerra") };
		if (P->bMounted) { P->ToggleMount(); }
		const int32 Kd = P->MountKind;
		if (!P->OwnsMount(Kd)) {
			const int32 Pr = AGolaCharacter::MountPrice(Kd);
			if (P->Monete >= Pr) { P->Monete -= Pr; P->MountsOwned |= (1 << Kd); P->SetupMountRig(); Msg(FString::Printf(TEXT("Stalliere: «%s è tuo.» (−%d monete) Premi 1 ovunque per richiamarlo con un fischio."), Nm[Kd], Pr)); P->ToggleMount(); }
			else { P->MountKind = (Kd + 1) % 3; Msg(FString::Printf(TEXT("Stalliere: «%s costa %d monete, ne hai %d.» (E di nuovo: guarda %s, %d monete)"), Nm[Kd], Pr, P->Monete, Nm[P->MountKind], AGolaCharacter::MountPrice(P->MountKind))); }
			return; }
		// già tuo: la volta dopo ti mostra l'animale successivo
		P->MountKind = (Kd + 1) % 3; P->SetupMountRig();
		Msg(P->OwnsMount(P->MountKind) ? FString::Printf(TEXT("Stalliere: «Ti preparo %s.» Premi 1 per salire."), Nm[P->MountKind]) : FString::Printf(TEXT("Stalliere: «Vuoi anche %s? %d monete.» (E per comprarlo)"), Nm[P->MountKind], AGolaCharacter::MountPrice(P->MountKind)));
		return; }
	if (K.StartsWith("npc_")) { TalkToNpc(K.Mid(4)); return; }
	if (K.StartsWith(TEXT("sto_ogg:"))) { extern void GolaStorieOggetto(AGolaGameMode*, const FString&); GolaStorieOggetto(this, K); return; }   /* (21 nov) oggetti nascosti delle storie */
	if (K.StartsWith(TEXT("sto_npc:"))) { extern bool GolaStorieParla(AGolaGameMode*, const FString&); if (!GolaStorieParla(this, K.Mid(8))) Msg(Best->Label + TEXT(" non ha niente da dirti, adesso.")); return; }   /* (21 nov) le comparse delle storie (GolaStorie.cpp) */
	if (K == "specchio") { P->OpenCreator(true); return; }
	if (K == "prigione") { if (World.Wanted >= 2) { Msg(TEXT("Ti consegni alla Vigilanza.")); GoToPrison(); } else Msg(TEXT("Torre della Vigilanza. Dorn ti guarda passare.")); return; }
	if (K == "npc_sela_OLD") { if (Flags.Contains("quest_sale") && SaleCollected >= 3 && !Flags.Contains("quest_sale_done")) { Flags.Add("quest_sale_done"); Rep.FindOrAdd("Elfi") += 8; P->GuildPoints += 120; P->AddXP(150); FinishQuestFor(TEXT("sela"), TEXT("il sale nero per le lapidi"), 8); Msg(TEXT("Sela prende il sale nero. «Allora è vero. Le lapidi hanno ancora i nostri nomi.» (+120 Gilda, +150 XP)")); return; } StartDialogue("sela"); return; }
	if (K == "npc_ghorza") { StartDialogue("ghorza"); return; }
}

EGuildRank AGolaGameMode::RankFor(int32 Pts) const { return Pts >= 6000 ? EGuildRank::S : Pts >= 3000 ? EGuildRank::A : Pts >= 1500 ? EGuildRank::B : Pts >= 700 ? EGuildRank::C : Pts >= 300 ? EGuildRank::D : Pts >= 100 ? EGuildRank::E : EGuildRank::F; }
int32 AGolaGameMode::RankMaxFloor(EGuildRank R) const { switch (R) { case EGuildRank::F: return 5; case EGuildRank::E: return 8; case EGuildRank::D: return 10; case EGuildRank::C: return 15; case EGuildRank::B: return 20; case EGuildRank::A: return 30; default: return 999; } }
void AGolaGameMode::CheckRank(AGolaCharacter* P) { if (!P || (int32)P->Rank >= 6) return; if (P->GuildPoints >= RankPoints((int32)P->Rank + 1) && !Flags.Contains(FString::Printf(TEXT("esame_avvisato_%d"), (int32)P->Rank))) { Flags.Add(FString::Printf(TEXT("esame_avvisato_%d"), (int32)P->Rank)); Msg(FString::Printf(TEXT("Hai i punti per il rango %s: l'ESAME DI PROMOZIONE ti aspetta sulla bacheca della Gilda."), *RankName((int32)P->Rank + 1))); } }

void AGolaGameMode::SpawnProjectile(AGolaFoe* From, const FGolaAttackDef& A) {
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P) return;
	const FVector S = From->GetActorLocation() + FVector(0,0,60); const FVector D = (P->GetActorLocation() - S).GetSafeNormal();
	AGolaProjectile* Pr = GetWorld()->SpawnActor<AGolaProjectile>(S, D.Rotation()); if (Pr) { Pr->Atk = A; Pr->Owner_ = From; Pr->Vel = D * 1100.f;
		// aspetto del proiettile secondo chi lo lancia
		const FString& N = From->Def.Name; const TCHAR* L = TEXT("Spina");
		if (N.Contains(TEXT("Brina")) || N.Contains(TEXT("Gelat")) || N.Contains(TEXT("Ghiaccio")) || N.Contains(TEXT("Yuki")) || N.Contains(TEXT("Jotun")) || N.Contains(TEXT("Freddo"))) L = TEXT("Ghiaccio");
		else if (N.Contains(TEXT("Fuoco")) || N.Contains(TEXT("Surtr")) || N.Contains(TEXT("Brace")) || From->Def.Fam == EGolaFam::Demone) L = TEXT("Fuoco");
		else if (From->Def.Fam == EGolaFam::NonMorto || From->Def.Fam == EGolaFam::Spirito) L = TEXT("Anima");
		else if (From->Def.Fam == EGolaFam::Drago || From->Def.Fam == EGolaFam::Errante) L = TEXT("Bile");
		Pr->SetLook(L);
	}
}
FString AGolaGameMode::CompassReading() const {
	const int32 B = MajorBrainOf(CurrentFloor > 0 ? CurrentFloor : 1); if (B < 0 || !Brains[B].bAlive) return TEXT("La bussola è ferma: nessun padrone in questo blocco.");
	const FBossBrain& Br = Brains[B];
	if (Br.bTraveling) return TEXT("La bussola gira impazzita: si sta muovendo tra i piani.");
	if (Br.Floor != CurrentFloor) return FString::Printf(TEXT("La bussola punta %s: piano %d."), Br.Floor > CurrentFloor ? TEXT("in basso") : TEXT("in alto"), Br.Floor);
	if (ActiveBoss && !ActiveBoss->bDead) { if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) { const FVector D = ActiveBoss->GetActorLocation() - P->GetActorLocation(); const float Yaw = D.Rotation().Yaw - P->GetControlRotation().Yaw; const float Y = FMath::UnwindDegrees(Yaw); const TCHAR* Dir = FMath::Abs(Y) < 30 ? TEXT("davanti") : Y > 150 || Y < -150 ? TEXT("dietro") : Y > 0 ? TEXT("a destra") : TEXT("a sinistra"); return FString::Printf(TEXT("È su questo piano, %s, a %d metri."), Dir, (int)(D.Size() / 100)); } }
	return TEXT("È su questo piano.");
}
void AGolaGameMode::StartDialogue(const FString& Id) {
	CurDlg = FGolaDialogueDB::Get(Id, Flags, DeepestFloor); DlgNode = CurDlg.Nodes.Num() ? 0 : -1;
	if (Id == "gilda" && bExamActive) Msg(TEXT("Orwen: «L'esame è ancora in corso. Torna con la zanna.»"));
}
void AGolaGameMode::Choose(int32 Idx) {
	if (!InDialogue()) return; const FGolaNode& Nd = CurDlg.Nodes[DlgNode];
	if (Nd.Choices.Num() == 0) { DlgNode = -1; return; }
	if (Idx < 0 || Idx >= Nd.Choices.Num()) return;
	if (GolaContrattoScelta(this, Idx)) return;
	if (CurDlg.Id == TEXT("cust_posta"))
	{
		DlgNode = -1;
		if (Idx == 0)
		{
			extern bool GolaDepositaPosta(AGolaGameMode*, bool);
			GolaDepositaPosta(this, true);
		}
		else if (Idx == 1) StartDialogue(TEXT("gilda"));
		return;
	}
	if (GolaCustodiaScegli(this, Idx)) return;
	if (GolaCustodiaConferma(this, Idx))
	{
		if (InteriorKind == TEXT("custodia")) GolaCustodiaAggiorna(this);
		if (InteriorKind == TEXT("bisca") && Flags.Contains(TEXT("cust_vendita")))
			for (FInteractable& Punto : Interactables)
				if (Punto.Kind == TEXT("cust_garin"))
				{
					Punto.Kind = TEXT("avventore:Garin");
					Punto.Label = TEXT("Parla a Garin");
				}
		return;
	}
	if (GolaBakunawa::Scelta(this, Idx)) return;
	if (GolaNerysScelta(this, Idx)) return;
	const FGolaChoice Ch = Nd.Choices[Idx];
	if (CurDlg.Id == TEXT("zero_ascolto")) { if (FadeNeroT <= 0.f) DlgNode = -1; return; }
	if (CurDlg.Id.StartsWith(TEXT("zero_"))) { ZeroScegli(Idx); return; }
	if (CurDlg.Id == TEXT("fin_offerta") || CurDlg.Id == TEXT("fin_cuore") || CurDlg.Id == TEXT("fin_nerys_mappa")) { FinaleScegli(Idx); return; }
	if (!Ch.RepRace.IsEmpty() && Ch.RepDelta) { Rep.FindOrAdd(Ch.RepRace) += Ch.RepDelta; Log.Insert(FString::Printf(TEXT("Reputazione %s %+d"), *Ch.RepRace, Ch.RepDelta), 0); }
	if (Ch.Flag.StartsWith(TEXT("stoapri:"))) { extern bool GolaStorieParla(AGolaGameMode*, const FString&); if (!GolaStorieParla(this, Ch.Flag.Mid(8))) DlgNode = -1; return; }
	if (Ch.Flag.StartsWith(TEXT("sto:"))) { extern void GolaStorieScelta(AGolaGameMode*, const FString&); GolaStorieScelta(this, Ch.Flag); if (InDialogue()) DlgNode = Ch.Next; return; }   /* (21 nov) storie */
	if (Ch.Flag.StartsWith("mira_") && CurDlg.Id == TEXT("mira")) { MiraChoose(Ch.Flag); return; }
	if (Ch.Flag.StartsWith("famd_")) { FamChoose(Ch.Flag); return; }
	if (Ch.Flag.StartsWith("rito_") && RitoScelta(Ch.Flag)) return;   // benedizione e maledizione delle armi
	if (Ch.Flag.StartsWith("tossico_") && TossicoScelta(Ch.Flag)) return;   // la storia di Lenzo nei bassifondi
	if (Ch.Flag.StartsWith("fam_")) if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) P->SetFamiliar(Ch.Flag == "fam_corvo" ? 0 : Ch.Flag == "fam_lucciola" ? 1 : Ch.Flag == "fam_salamandra" ? 2 : 3);
	if (Ch.Flag.StartsWith("guardia_")) { AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); DlgNode = -1; DlgNpc.Empty();
		if (Ch.Flag == "guardia_paga") { int32 Tot = 0; for (auto& Kv : Materials) Tot += Kv.Value; if (Tot >= World.Taglia) { float Left = World.Taglia; for (auto& Kv : Materials) { const int32 take = FMath::Min(Kv.Value, (int32)Left); Kv.Value -= take; Left -= take; } World.Wanted = 0; World.Taglia = 0; Msg(TEXT("Paghi. La guardia sputa a terra e se ne va.")); NpcEvent("dorn", "regalo", 0.5f, TEXT("ha pagato la taglia")); } else { Msg(TEXT("Non hai abbastanza materiali. In cella.")); GoToPrison(); } }
		else if (Ch.Flag == "guardia_cella") GoToPrison();
		else { for (AGolaFoe* G : Guards) if (IsValid(G)) G->bHostile = true; AddCrime(TEXT("evasione"), 1, true, P ? P->GetActorLocation() : FVector::ZeroVector); Msg(TEXT("Le guardie sguainano. Se ne uccidi una, è omicidio.")); }
		return; }
	if (Ch.Flag.StartsWith("npc_") && !DlgNpc.IsEmpty()) {
		AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); FGolaNpcState* N = NpcById(DlgNpc); if (!N || !P) { DlgNode = -1; return; }
		const FGolaWorldView V = View(); const FString F = Ch.Flag; FGolaNode Nd2; Nd2.Speaker = N->Name;
		if (F == "npc_talk") { FGolaNpcBrain::Event(*N, "parlato", N->Talks < 3 ? 0.5f : 0.2f, TEXT(""), V); Nd2.Line = N->Talks < 2 ? FString::Printf(TEXT("«Sono %s. %s. Da quanto sei a Soglia?» (Si apre un po'.)"), *N->Name, *N->Role) : N->Affinita > 40 ? TEXT("«Sai una cosa? Con te riesco a parlare. Con gli altri no.»") : N->Umore < -0.3f ? TEXT("«Non è una buona giornata. Ma grazie di essere passato.»") : TEXT("«Il solito. La Gola di sotto, il Concilio di sopra, e noi in mezzo.»"); }
		else if (F == "npc_world") { extern FString GolaStorieBattuta(AGolaGameMode*, const FString&); const FString MzBt = GolaStorieBattuta(this, N->Id); Nd2.Line = MzBt.IsEmpty() ? FGolaNpcBrain::WorldComment(*N, V) : MzBt; }   /* (21 nov) prima i commenti su ciò che è successo nelle storie */
		else if (F == "npc_abel") { Flags.Add(TEXT("abel_chiesto_") + N->Id);   /* (30 nov, spunto di Brendon) chi conobbe Elia ventotto anni fa svia il discorso; gli altri si stupiscono che tu lo chieda */
			static const TSet<FString> MzSanno = { TEXT("brannoc"), TEXT("ghorza"), TEXT("orwen"), TEXT("dorn"), TEXT("ysolde") };
			if (MzSanno.Contains(N->Id)) { static const TCHAR* MzEvasive[] = { TEXT("Un attimo di silenzio di troppo. «Il piccolo? Sta bene, immagino.» Ti volta le spalle. «Hai altro da chiedere? Ho da fare.»"),
				TEXT("Il sorriso gli resta sulla faccia, ma gli occhi no. «Certe domande, ragazzo, non si fanno a voce alta. Non qui.» Poi ride, troppo forte, e cambia discorso."),
				TEXT("«Abel.» Lo ripete piano, come una parola che non diceva da tempo. «Tu bada a scendere e a tornare. Il resto non è affar tuo.»") };
				Nd2.Line = MzEvasive[GetTypeHash(N->Id) % 3]; }
			else { static const TCHAR* MzNormali[] = { TEXT("«Il piccolo di casa tua? Certo. Tua madre lo porta al mercato tutte le mattine. Perché me lo chiedi così?»"), TEXT("«Abel? Ma se c'è sempre stato. Ti senti bene? La Gola ti confonde, all'inizio. Capita a tutti.»"), TEXT("Ti guarda strano. «Tuo fratello. Sì. Perché, cosa dovrei ricordare?»") };
				Nd2.Line = MzNormali[GetTypeHash(N->Id) % 3]; } }
		else if (F == "npc_gift") { int32 Tot = 0; for (auto& Kv : Materials) Tot += Kv.Value; if (Tot >= 1) { for (auto& Kv : Materials) if (Kv.Value > 0) { Kv.Value--; break; } FGolaNpcBrain::Event(*N, "regalo", 1, TEXT("materiale della Gola"), V); Nd2.Line = N->ValAvidita > 0.5f ? TEXT("«Oh. Questo vale qualcosa. Sei più furbo di quanto sembri.»") : N->ValGola < -0.5f ? TEXT("«...Viene da laggiù? Lo prendo, ma lo porto in chiesa.»") : TEXT("«Grazie. Nessuno porta mai niente a nessuno, qui.»"); } else Nd2.Line = TEXT("Non hai niente da dare."); }
		else if (F == "npc_flirt") { const float Before = N->Romance; FGolaNpcBrain::Event(*N, "flirt", 1, TEXT(""), V); if (N->Romance > Before) { Nd2.Line = N->Romance >= 60 ? TEXT("«...Allora torna. Torna davvero.» (Ti prende la mano.)") : N->Romance >= 30 ? TEXT("«Alle mura. Dopo il tramonto. Non farmi aspettare.» (Sorride, poi guarda altrove.)") : TEXT("«Dici così a tutti i Discensori?» (Ma arrossisce.)"); if (N->Romance >= 60 && !Flags.Contains("romance_" + N->Id)) { Flags.Add("romance_" + N->Id); AddGola(N->ValGola * 5, TEXT("legame")); Msg(FString::Printf(TEXT("%s è legata a te. Le sue emozioni ora pesano sulle tue: se soffre, il Vuoto sale; se è felice, il Grigiore rallenta."), *N->Name)); } } else Nd2.Line = N->bRomanceable ? TEXT("«Non adesso. Non so ancora chi sei.»") : TEXT("«Ti sbagli di persona.» (Un passo indietro.)"); }
		else if (F == "npc_bribe") { int32 Tot = 0; for (auto& Kv : Materials) Tot += Kv.Value; if (Tot >= 6) { for (auto& Kv : Materials) Kv.Value = 0; FGolaDecisions::Apply(TEXT("dorn"), TEXT("A"), World, Npcs, Flags, Nd2.Line); } else Nd2.Line = TEXT("«Sei materiali della Gola. Non uno di meno.»"); }
		else if (F == "npc_quest") { if (N->Id != TEXT("tam")) Flags.Add(N->Id + "_quest"); FGolaNpcBrain::Event(*N, "quest_accettata", 1, TEXT(""), V);
			if (N->Id == "sela") { Flags.Add("quest_sale"); Nd2.Line = TEXT("«Sale nero. Tre pugni, dai piani alti. Con quello riscrivo i nomi che il Concilio ha raschiato via.»"); Msg(TEXT("Nuova missione: 3 Sale nero per Sela (piani 1–10)")); }
			else if (N->Id == "ghorza") { Nd2.Line = TEXT("«Si chiamava Ruk. Un demone del piano 12 l'ha preso. Portami il suo corno, e per me sarai un'orca.»"); Msg(TEXT("Nuova missione: uccidi un Demone al piano 12 per Ghorza")); }
			else if (N->Id == "vedova_irma") { Nd2.Line = TEXT("«Si chiama Edric. Ha una cicatrice sulla mano sinistra. Piano sette, diceva. Sette.»"); Msg(TEXT("Nuova missione: cerca Edric al piano 7 (decisione: la verità o una bugia)")); }
			else if (N->Id == "tam") { OpenDecision(TEXT("tam")); return; }
			else Nd2.Line = TEXT("«Grazie.»"); }
		else if (F == "npc_decision") { OpenDecision(Ch.RequireFlag); return; }
		else { DlgNode = -1; DlgNpc.Empty(); return; }
		FGolaChoice Back; Back.Text = TEXT("..."); Back.Next = -1; Nd2.Choices.Add(Back); CurDlg.Nodes.Add(Nd2); DlgNode = CurDlg.Nodes.Num() - 1; return;
	}
	if (Ch.Flag.StartsWith("dec_")) { FString Id, C; Ch.Flag.Mid(4).Split(TEXT("_"), &Id, &C); FString Out; FGolaDecisions::Apply(Id, C, World, Npcs, Flags, Out); Msg(Out); Log.Insert(TEXT("DECISIONE: ") + Out.Left(60), 0); DlgNode = -1; if (Id == TEXT("tam")) GolaTam::Aggiorna(this); return; }
	if (!Ch.Flag.IsEmpty()) { Flags.Add(Ch.Flag); if (Ch.Flag == "exam_active") bExamActive = true; if (Ch.Flag == "quest_sale") Msg(TEXT("Nuova missione: 3 Sale nero per Sela (piani 1–10)")); }
	DlgNode = Ch.Next;
	if (DlgNode < 0 && (Ch.Flag == "act_repair" || Ch.Flag == "act_evolve")) if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) Interact(P);
}
void AGolaGameMode::Shout(AGolaFoe* F, const FString& S) {
	// se il testo comincia col nome del mostro è narrazione ("Ghoul fiuta l'aria."): niente virgolette, niente nome doppio
	if (F && S.StartsWith(F->Def.Name)) ShoutMsg = S;
	else ShoutMsg = F ? FString::Printf(TEXT("%s: «%s»"), *F->Def.Name, *S) : FString::Printf(TEXT("I volti: «%s»"), *S);
	ShoutT = 4.f;
}
void AGolaGameMode::Msg(const FString& S) { if (S.IsEmpty()) return;
	{ const float Ora = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.f; for (int32 i = 0; i < Log.Num() && i < 6; i++) if (Log[i] == S && LogT.IsValidIndex(i) && Ora - LogT[i] < 12.f) return; }   // la stessa riga ripetuta tre volte in pochi secondi riempiva il registro ("il goblin scappato torna")
	WorldMsg = S; WorldMsgT = 3.5f + S.Len() / 30.f; if (Log.Num() == 0 || Log[0] != S) { if (S.Contains(TEXT("«"))) { const int32 Co = S.Find(TEXT(":")), Q = S.Find(TEXT("«")); VoiceLine(Co > 0 && Co < Q ? S.Left(Co) : FString(), S, false); } Log.Insert(S, 0); LogT.Insert(GetWorld()->GetTimeSeconds(), 0); } if (Log.Num() > 8) { Log.SetNum(8); LogT.SetNum(8); } }
void AGolaGameMode::TintByName(UMeshComponent* K, UMaterialInterface* Base, uint32 Seed, FLinearColor Cloth) {
	if (!K || !Base) return;
	const TArray<FName> Slots = K->GetMaterialSlotNames();
	for (int32 i = 0; i < K->GetNumMaterials(); i++) {
		UMaterialInterface* Cur = K->GetMaterial(i); FString N = (Slots.IsValidIndex(i) ? Slots[i].ToString() : FString()) + TEXT(" ") + (Cur ? Cur->GetName() : FString()); N = N.ToLower();
		FLinearColor C = Cloth; bool bSet = true;
		const float V = (Seed % 100) / 100.f;
		if (N.Contains(TEXT("occhi"))) { if (Base) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(Base, K); D->SetVectorParameterValue("Color", FLinearColor::LerpUsingHSV(FLinearColor(0.06f, 0.035f, 0.02f), FLinearColor(0.05f, 0.1f, 0.14f), FMath::Frac(V * 5.3f))); K->SetMaterial(i, D); } continue; }   // occhi scuri, castani o azzurri: si vedono
		else if (N.Contains(TEXT("denti"))) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(Base, K); D->SetVectorParameterValue("Color", FLinearColor(0.75f, 0.72f, 0.62f)); K->SetMaterial(i, D); continue; }
		else if (N.Contains(TEXT("pelle"))) C = FLinearColor::LerpUsingHSV(FLinearColor(0.85f, 0.62f, 0.5f), FLinearColor(0.45f, 0.3f, 0.22f), V);
		else if (N.Contains(TEXT("capelli"))) C = FLinearColor::LerpUsingHSV(FLinearColor(0.08f, 0.05f, 0.03f), FLinearColor(0.45f, 0.3f, 0.15f), FMath::Frac(V * 3.7f));
		else if (N.Contains(TEXT("acciaio")) || N.Contains(TEXT("ferro"))) C = FLinearColor(0.3f, 0.31f, 0.35f);
		else if (N.Contains(TEXT("oro"))) C = FLinearColor(0.85f, 0.65f, 0.25f);
		else if (N.Contains(TEXT("cuoio")) || N.Contains(TEXT("stivali"))) C = N.Contains(TEXT("stivali")) ? FLinearColor(0.18f, 0.11f, 0.06f) : FLinearColor(0.42f, 0.25f, 0.12f);
		else if (N.Contains(TEXT("legno"))) C = FLinearColor(0.4f, 0.27f, 0.14f);
		else if (N.Contains(TEXT("rosso"))) C = FLinearColor(0.55f, 0.08f, 0.06f);
		else if (N.Contains(TEXT("verde"))) C = FLinearColor(0.2f, 0.35f, 0.15f);
		else if (N.Contains(TEXT("lino")) || N.Contains(TEXT("grembiule"))) C = FLinearColor(0.5f, 0.45f, 0.36f);   // il lino quasi bianco "bruciava" in camera
		else if (N.Contains(TEXT("stoffa")) || N.Contains(TEXT("mantello")) || N.Contains(TEXT("top")) || N.Contains(TEXT("bottom")) || N.Contains(TEXT("tunica"))) C = Cloth;
		else bSet = false;
		if (!bSet) continue;
		float Til = 3.f; const TCHAR* Tx = N.Contains(TEXT("pelle")) ? TEXT("PelleUmana") : TexForSlot(N, Til); if (N.Contains(TEXT("pelle"))) Til = 5.f;
		if (UMaterialInstanceDynamic* D = SkinMID(K, Base, Tx, C, Til)) K->SetMaterial(i, D);
	}
}
UMaterialInstanceDynamic* AGolaGameMode::SkinMID(UMeshComponent* K, UMaterialInterface* Base, const TCHAR* Tex, FLinearColor C, float Tiling) {
	static TWeakObjectPtr<UMaterialInterface> Skin; static bool bTried = false;
	if (!bTried || !Skin.IsValid()) { bTried = true; Skin = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Materials/M_GolaSkin4.M_GolaSkin4"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!Skin.IsValid()) Skin = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Materials/M_GolaSkin3.M_GolaSkin3")); if (Skin.IsValid()) Skin->AddToRoot(); }
	UTexture* T = nullptr;
	if (Tex && Skin.IsValid()) { static TMap<FString, TWeakObjectPtr<UTexture>> Cache; const FString Key(Tex); if (TWeakObjectPtr<UTexture>* F = Cache.Find(Key)) T = F->Get(); if (!T) { T = LoadObject<UTexture>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Textures/T_%s_D.T_%s_D"), Tex, Tex)); if (T) T->AddToRoot(); Cache.Add(Key, T); } }   // ricaricata se il cambio di livello l'aveva liberata: prima i mostri tornavano grigi
	if (T) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(Skin.Get(), K); D->SetTextureParameterValue("Albedo", T); D->SetScalarParameterValue("Tiling", Tiling); D->SetVectorParameterValue("Color", C);
		const FString Tn(Tex); D->SetScalarParameterValue("Ruvido", Tn == TEXT("Ferro_Battuto") ? 0.45f : Tn == TEXT("Cristallo") || Tn == TEXT("Ghiaccio_Caldera") ? 0.2f : Tn == TEXT("Carne") ? 0.4f : Tn == TEXT("PelleUmana") ? 0.82f : 0.85f); D->SetScalarParameterValue("Bright", Tn == TEXT("PelleUmana") ? 1.35f : 1.6f); return D; }
	if (!Base) return nullptr;
	UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(Base, K); D->SetVectorParameterValue("Color", C); return D;
}
const TCHAR* AGolaGameMode::TexForSlot(const FString& N, float& Til) {
	auto H = [&N](std::initializer_list<const TCHAR*> L) { for (const TCHAR* W : L) if (N.Contains(W)) return true; return false; };
	Til = 3.f;
	if (H({ TEXT("occhi"), TEXT("eye"), TEXT("iride"), TEXT("pupill"), TEXT("glow"), TEXT("fiamma"), TEXT("luce"), TEXT("brace"), TEXT("emiss"), TEXT("vetro"), TEXT("acqua") })) return nullptr;
	if (H({ TEXT("rosso"), TEXT("verde") })) { Til = 6.f; return TEXT("Stoffa"); }   // "rosso" contiene "osso": prima le stoffe colorate
	if (H({ TEXT("squam"), TEXT("scagli"), TEXT("scale"), TEXT("wing") })) { Til = 4.f; return TEXT("Scaglie"); }
	if (H({ TEXT("pellicc"), TEXT("fur"), TEXT("pelo"), TEXT("capelli"), TEXT("barba"), TEXT("hair"), TEXT("criniera") })) { Til = 6.f; return TEXT("Pelliccia"); }
	if (H({ TEXT("claw"), TEXT("tooth"), TEXT("dent"), TEXT("bone"), TEXT("osso"), TEXT("ossa"), TEXT("corn"), TEXT("horn"), TEXT("costol"), TEXT("artigl"), TEXT("tana") })) { Til = 3.f; return TEXT("Ossario"); }
	if (H({ TEXT("ferro"), TEXT("iron"), TEXT("acciaio"), TEXT("ottone"), TEXT("oro"), TEXT("corona"), TEXT("metal"), TEXT("lama"), TEXT("catena") })) { Til = 3.f; return TEXT("Ferro_Battuto"); }
	if (H({ TEXT("legno"), TEXT("wood"), TEXT("marcio"), TEXT("rastrell"), TEXT("scopa"), TEXT("manico") })) { Til = 2.f; return TEXT("Legno_Marcio"); }
	if (H({ TEXT("carne"), TEXT("cuore"), TEXT("sangue"), TEXT("gengiv"), TEXT("vena"), TEXT("flesh"), TEXT("bocca"), TEXT("lingua") })) { Til = 2.f; return TEXT("Carne"); }
	if (H({ TEXT("ghiacc"), TEXT("brina"), TEXT("_ice") })) { Til = 2.f; return TEXT("Ghiaccio_Caldera"); }
	if (H({ TEXT("cristall"), TEXT("crystal"), TEXT("gemma") })) { Til = 2.f; return TEXT("Cristallo"); }
	if (H({ TEXT("moss"), TEXT("muschi"), TEXT("alga"), TEXT("alghe"), TEXT("fango"), TEXT("mud") })) { Til = 2.f; return TEXT("Roccia_Bagnata"); }
	if (H({ TEXT("cortecc"), TEXT("radic"), TEXT("bark") })) { Til = 2.f; return TEXT("Corteccia_Rovesciata"); }
	if (H({ TEXT("cuoio"), TEXT("stivali"), TEXT("leather"), TEXT("cintur"), TEXT("guant"), TEXT("verruc") })) { Til = 4.f; return TEXT("Cuoio"); }
	if (H({ TEXT("stoffa"), TEXT("stracci"), TEXT("_rag"), TEXT("saio"), TEXT("sudario"), TEXT("tunica"), TEXT("mantello"), TEXT("lino"), TEXT("kimono"), TEXT("benda"), TEXT("sacco"), TEXT("grembiule"), TEXT("top"), TEXT("bottom"), TEXT("intimo"), TEXT("amauti"), TEXT("cap"), TEXT("bordo"), TEXT("cloth") })) { Til = 6.f; return TEXT("Stoffa"); }
	if (H({ TEXT("skin"), TEXT("pelle"), TEXT("body"), TEXT("corpo") })) { Til = 3.f; return TEXT("Cuoio"); }
	return nullptr;
}
bool AGolaGameMode::MatColor(UMaterialInterface* M, FLinearColor& Out) {
	if (!M) return false;
	for (const TCHAR* Pn : { TEXT("BaseColor"), TEXT("Base Color"), TEXT("DiffuseColor"), TEXT("Diffuse"), TEXT("Color"), TEXT("BaseColorFactor"), TEXT("Albedo") }) {
		FLinearColor C; if (M->GetVectorParameterValue(FHashedMaterialParameterInfo(FName(Pn)), C)) { Out = C; return true; } }
	return false;
}
void AGolaGameMode::TexturizeCreature(UMeshComponent* K, UMaterialInterface* Base, FLinearColor Tint, bool bColoriPropri) {
	if (!K) return;
	const TArray<FName> Slots = K->GetMaterialSlotNames(); int32 nTex = 0;
	for (int32 i = 0; i < K->GetNumMaterials(); i++) {
		UMaterialInterface* Cur = K->GetMaterial(i); FString N = (Slots.IsValidIndex(i) ? Slots[i].ToString() : FString()) + TEXT(" ") + (Cur ? Cur->GetName() : FString()); N = N.ToLower();
		const bool bLuce = N.Contains(TEXT("occhi")) || N.Contains(TEXT("eye")) || N.Contains(TEXT("glow")) || N.Contains(TEXT("fiamma")) || N.Contains(TEXT("luce")) || N.Contains(TEXT("brace")) || N.Contains(TEXT("emiss"));
		if (bLuce) continue;   // occhi e bagliori restano quelli del modello
		if (N.Contains(TEXT("mi_fab_")) || (Cur && Cur->GetBaseMaterial() && Cur->GetBaseMaterial()->GetName() == TEXT("M_Gola_Creatura")) || (Cur && !Cur->GetPathName().StartsWith(TEXT("/Game/LaGola/")) && !Cur->GetPathName().StartsWith(TEXT("/InterchangeAssets/")) && !Cur->GetPathName().StartsWith(TEXT("/Engine/")))) continue;   /* anche i materiali originali dei pacchetti Fab (Whisper ecc.) */   /* (23 nov) creature scaricate da Fab: tengono i loro materiali veri (gola_fab_import.py) */
		float Til = 3.f; const TCHAR* Tx = TexForSlot(N, Til); if (!Tx) { Tx = TEXT("Pelle"); Til = 3.f; }   // il resto del corpo: pelle di bestia (prima restava il grigio dell'import)
		FLinearColor C; const bool bMat = MatColor(Cur, C);
		if (bColoriPropri) {   // il colore è scritto nel nome del materiale (_cRRGGBB): i materiali importati non lo espongono come parametro
			bool bHex = false; for (int32 p = N.Find(TEXT("_c")); p != INDEX_NONE && !bHex; p = N.Find(TEXT("_c"), ESearchCase::IgnoreCase, ESearchDir::FromStart, p + 2)) {
				const FString H = N.Mid(p + 2, 6); bool bOk = H.Len() == 6; for (TCHAR Ch : H) if (!FChar::IsHexDigit(Ch)) bOk = false;
				if (bOk) { C = FLinearColor(FParse::HexDigit(H[0]) * 16 + FParse::HexDigit(H[1]), FParse::HexDigit(H[2]) * 16 + FParse::HexDigit(H[3]), FParse::HexDigit(H[4]) * 16 + FParse::HexDigit(H[5])) / 255.f; bHex = true; } }
			if (!bHex) {   // tabella generata dai modelli di Blender: asset + chiave del materiale -> colore (vince la chiave più lunga che compare nel nome dello slot)
				const AGolaFoe* Fo = Cast<AGolaFoe>(K->GetOwner()); const FString AL = Fo ? Fo->CreatureAsset.ToLower() : FString(); int32 BestLen = 0;
				for (const FGolaColoreVelluto& E : GColoriVelluto) if (AL == E.Asset) { const FString Ch = FString(TEXT("_")) + E.Chiave; if (Ch.Len() > BestLen && N.Contains(Ch)) { BestLen = Ch.Len(); C = E.Colore; bHex = true; } } }
			if (!bHex && !bMat) C = FLinearColor(0.8f, 0.7f, 0.65f);
			{ static int32 LogV = 0; if (LogV++ < 40) UE_LOG(LogTemp, Warning, TEXT("[VELLUTO] slot '%s' -> colore %s (%s)"), *N, *C.ToString(), bHex ? TEXT("trovato") : TEXT("NON trovato")); }
			if (N.Contains(TEXT("pelle"))) { Tx = TEXT("PelleUmana"); Til = 5.f; }
			C.A = 1.f; if (UMaterialInstanceDynamic* D = SkinMID(K, nullptr, Tx, C, Til)) { K->SetMaterial(i, D); nTex++; } continue; }   // abiti e capelli col loro colore
		C = bMat ? FLinearColor::LerpUsingHSV(C, Tint, 0.4f) : FLinearColor::LerpUsingHSV(FLinearColor(0.35f, 0.3f, 0.26f), Tint, 0.45f);   /* (23 nov) tinta del mostro più leggera: a 0,75 uscivano manichini giallo limone e viola acceso */
		{ FLinearColor H = C.LinearRGBToHSV(); H.G = FMath::Clamp(H.G * 0.85f + 0.05f, 0.f, 0.42f); H.B = FMath::Clamp(H.B, 0.1f, 0.7f);   /* colori di pelle, osso, terra: saturazione bassa */ C = H.HSVToLinearRGB(); }
		C.A = 1.f; if (UMaterialInstanceDynamic* D = SkinMID(K, nullptr, Tx, C, Til)) { K->SetMaterial(i, D); nTex++; }
	}
	static int32 Logged = 0; if (Logged++ < 6) UE_LOG(LogTemp, Log, TEXT("[Gola] texture creatura %s: %d slot su %d"), *GetNameSafe(K->GetOwner()), nTex, K->GetNumMaterials());
}
// PRESENTAZIONE DEL PADRONE: la prima volta che lo vedi su questo piano (in tana o mentre vaga) — nome, epiteto, ruggito. Una volta per piano, mai durante uno scontro già iniziato.
FString AGolaGameMode::BossEpithet(const FString& N) {
	static const TCHAR* T[][2] = {
		{ TEXT("Annis"), TEXT("quella che canta ai bambini del primo piano") }, { TEXT("Gashadokuro"), TEXT("le ossa di chi è morto di fame qui sotto") }, { TEXT("Ossa Cave"), TEXT("le ossa di chi è morto di fame qui sotto") }, { TEXT("Mille Figli"), TEXT("partorisce le pareti della Gola") },
		{ TEXT("Leshy"), TEXT("il bosco che si ricorda la strada") }, { TEXT("Chimera"), TEXT("tre fami in un solo corpo") },
		{ TEXT("Bukavac"), TEXT("l'urlo che viene dal lago") }, { TEXT("Nuckelavee"), TEXT("il cavaliere senza pelle") },
		{ TEXT("Cuore di Ghiaccio"), TEXT("batte una volta ogni inverno") }, { TEXT("Surtr"), TEXT("il fuoco che cade verso l'alto") },
		{ TEXT("Kraken"), TEXT("le braccia sotto la caldera") }, { TEXT("Hafgufa"), TEXT("l'isola che respira") },
		{ TEXT("Pastore"), TEXT("conta il suo gregge di statue") }, { TEXT("Madre di Pietra"), TEXT("partorisce le pareti della Gola") },
		{ TEXT("Camazotz"), TEXT("spegne le torce, poi ti trova") }, { TEXT("Bakunawa"), TEXT("ha già mangiato sei lune") },
		{ TEXT("Cronomante"), TEXT("ti ha già visto morire") }, { TEXT("Ouroboros"), TEXT("la fine che ricomincia") },
		{ TEXT("La Lingua"), TEXT("assaggia chi scende") }, { TEXT("Falag"), TEXT("il serpente sotto il fondo") },
		{ TEXT("Prima Gola"), TEXT("la bocca da cui è nato tutto") }, { TEXT("Erebo"), TEXT("l'Oscurità, l'amante della Notte") } };
	for (auto& R : T) if (N.Contains(R[0])) return R[1];
	return TEXT("un padrone della Gola");
}
void AGolaGameMode::BossIntroTick(AGolaCharacter* P) {
	// CACCIA AL PADRONE ERRANTE: finché non l'hai visto, ogni tanto, di rado e a caso (2-5 minuti), lo senti e capisci da che parte è (niente girovagare alla cieca)
	if (P && ActiveBoss && !ActiveBoss->bDead && CurrentFloor > 0 && IntroFloor != CurrentFloor && !(CurrentFloor % 10 == 0 && ActiveBoss->bBoss)) {
		HuntHintT -= GetWorld()->GetDeltaSeconds();
		{ const float Mn = FVector::Dist2D(ActiveBoss->GetActorLocation(), P->GetActorLocation()) / 100.f;   // abbastanza vicino: un battito che accelera (agitazione), nessuna scritta
		  if (Mn < HuntNearResetM) { const float K = FMath::Clamp((HuntNearResetM - Mn) / FMath::Max(1.f, HuntNearResetM - 8.f), 0.f, 1.f); HeartT -= GetWorld()->GetDeltaSeconds();
			if (HeartT <= 0.f) { HeartT = FMath::Lerp(1.5f, 0.42f, K); GolaSfx2D(this, TEXT("Passo"), 0.25f + 0.55f * K, 0.45f + 0.15f * K); } } else HeartT = 0.f; }
		if (HuntHintT <= 0.f) { HuntHintT = FMath::FRandRange(HuntMin, HuntMax); const FVector D = ActiveBoss->GetActorLocation() - P->GetActorLocation(); const float M = D.Size2D() / 100.f;
			const float Y = FMath::UnwindDegrees(D.Rotation().Yaw - P->GetControlRotation().Yaw);   // come la Bussola: relativo a dove guardi
			const TCHAR* Dw = FMath::Abs(Y) < 30 ? TEXT("davanti a te") : (Y > 150 || Y < -150) ? TEXT("alle tue spalle") : Y > 0 ? TEXT("alla tua destra") : TEXT("alla tua sinistra");
			GolaSfx(this, TEXT("Esplosione"), P->GetActorLocation() + D.GetSafeNormal2D() * 900.f, 0.35f, 0.4f);   // un tonfo sordo: va bene per ossa, spiriti, draghi e bestie
			Msg(FString::Printf(TEXT("Qualcosa di grosso si muove %s, %s."), Dw, M > 60.f ? TEXT("lontano") : M > 25.f ? TEXT("non troppo lontano") : TEXT("vicinissimo"))); } }
	if (!P || !ActiveBoss || ActiveBoss->bDead || CurrentFloor <= 0 || IntroFloor == CurrentFloor) return;
	const float D = FVector::Dist2D(P->GetActorLocation(), ActiveBoss->GetActorLocation());
	FHitResult H; const bool bSee = D < 1800.f && !GetWorld()->LineTraceSingleByChannel(H, P->GetActorLocation() + FVector(0, 0, 60), ActiveBoss->GetActorLocation() + FVector(0, 0, 60), ECC_WorldStatic);
	if (!bSee && D > 700.f) return;
	IntroFloor = CurrentFloor; ShowArea(ActiveBoss->BossName.ToUpper(), BossEpithet(ActiveBoss->BossName));
	GolaSfx2D(this, TEXT("Boss"), 0.9f); GolaSfx(this, TEXT("Ruggito"), ActiveBoss->GetActorLocation(), 1.f, 0.7f);
	if (P) P->Kick(9.f, 0.5f);
}
void AGolaGameMode::ShowArea(const FString& Title, const FString& Sub) { AreaTitle = Title; AreaSub = Sub; AreaT = 5.f; }
// interattivo "a fuoco": il più vicino davanti a te, e resta quello finché non ti allontani (niente sfarfallio tra due NPC)
FInteractable* AGolaGameMode::FocusInteractable(AGolaCharacter* P) {
	if (!P) return nullptr;
	const FVector Loc = P->GetActorLocation(); const FVector Fw = FRotator(0, P->GetControlRotation().Yaw, 0).Vector();
	FInteractable* Cur = nullptr; FInteractable* Best = nullptr; float BS = 1e9f;
	for (auto& I : Interactables) { if (!I.Actor || I.Actor->IsHidden()) continue; const FVector D = I.Actor->GetActorLocation() - Loc; const float Dist = D.Size2D(); if (Dist > 340.f || FMath::Abs(D.Z) > 300.f) continue;
		const float Facing = FVector::DotProduct(D.GetSafeNormal2D(), Fw); const float Score = Dist * (1.6f - 0.6f * Facing) * (I.Kind.StartsWith(TEXT("npc_")) ? 0.4f : I.Kind.StartsWith(TEXT("door:")) ? 1.25f : 1.f);   // le persone vincono sulle porte
		if (I.Actor == FocusActor.Get()) Cur = &I; if (Score < BS) { BS = Score; Best = &I; } }
	if (Cur && Best != Cur) { const float CD = (Cur->Actor->GetActorLocation() - Loc).Size2D(); if (CD < 300.f) Best = Cur; }   // isteresi
	FocusActor = Best ? Best->Actor : nullptr; return Best;
}
// obiettivo corrente: testo semplice + punto del mondo dove andare
bool AGolaGameMode::CurrentObjective(AGolaCharacter* P, FString& Text, FVector& Where, FString& Sub) {
	Where = FVector::ZeroVector; Sub.Empty(); if (!P) return false;
	auto Find = [&](const TCHAR* Kind) -> AActor* { for (auto& I : Interactables) if (I.Actor && I.Kind == Kind) return I.Actor; return nullptr; };
	if (InteriorKind == TEXT("custodia") && !FinFase)
	{
		const bool MzLetto = Flags.Contains(TEXT("cust_registro"));
		AActor* MzPunto = MzLetto ? nullptr : Find(TEXT("cust_registro"));
		if (MzPunto) Text = TEXT("Leggi il Registro della Fiamma");
		else
		{
			MzPunto = Find(TEXT("cust_risali"));
			Text = TEXT("Risali in sacrestia");
			if (Flags.Contains(TEXT("cust_furto")) && !Flags.Contains(TEXT("cust_vendita")))
				Sub = TEXT("Garin compra la cenere alla bisca");
			else if (MzLetto && !Flags.Contains(TEXT("cust_dorn_morto")) && !Flags.Contains(TEXT("cust_dorn_patto")))
				Sub = TEXT("Mostra il registro a Dorn");
		}
		if (IsValid(MzPunto)) Where = MzPunto->GetActorLocation();
		return true;
	}
	if (FinFase > 0)
	{
		if (FinFase == 4 && InteriorKind == TEXT("finale_gigante") && FinPasso == 0)
		{
			const bool bMzVene = FinSquarci < 3;
			AActor* MzObiettivo = Find(bMzVene ? TEXT("fin_squarcia") : TEXT("fin_fuoco"));
			if (!IsValid(MzObiettivo)) return false;
			Text = bMzVene ? TEXT("Apri le vene di Varn") : TEXT("Raggiungi il cuore di Varn");
			Sub = bMzVene ? TEXT("Segui il battito tra le costole") : TEXT("Scegli il destino della Gola");
			Where = MzObiettivo->GetActorLocation();
			return true;
		}
		if (FinFase == 2)
		{
			if (FinPasso == 1)
			{
				Text = Flags.Contains(TEXT("fam_dubbio_papa")) ? TEXT("Raggiungi Eva al Tempio") : TEXT("Corri da Isaia a casa");
				Where = FinIsaiaPos;
				return true;
			}
			Text = Flags.Contains(TEXT("fin_alleanza")) ? TEXT("Spezza la difesa della Gilda") : TEXT("Difendi Soglia");
			for (const auto& MzNemico : FinServi)
				if (MzNemico.IsValid() && !MzNemico->bDead) { Where = MzNemico->GetActorLocation(); return true; }
		}
		if (FinFase == 1 || FinFase == 4 || FinFase == 6)
		{
			if (!IsValid(ActiveBoss) || ActiveBoss->bDead) return false;
			Text = FinFase == 6 ? TEXT("Affronta Mira") : TEXT("Affronta Abel");
			Where = ActiveBoss->GetActorLocation();
			return true;
		}
		return false;
	}
	if (CurrentFloor == 0) {
		if (InInterior() && (Flags.Contains("obj_gilda") || InteriorKind != TEXT("guild"))) { Text = TEXT("Esci dall'edificio"); Sub = TEXT("La porta alle tue spalle"); if (AActor* A = Find(TEXT("exit"))) { Where = A->GetActorLocation(); return true; } return true; }
		if (!Flags.Contains("obj_gilda")) { Text = TEXT("Registrati alla Gilda dei Discensori"); Sub = TEXT("Il grande edificio a ovest della piazza"); if (AActor* A = Find(TEXT("guild"))) { Where = A->GetActorLocation(); Sub = TEXT("Parla con Orwen al bancone"); return true; } if (AActor* A = Find(TEXT("door:guild"))) { Where = A->GetActorLocation(); return true; } return false; }
		if (Flags.Contains(TEXT("visita_casa_dovuta")) && !FParse::Param(FCommandLine::Get(), TEXT("collaudo")) && !FParse::Param(FCommandLine::Get(), TEXT("partita"))) {
			Text = TEXT("Passa da casa prima di scendere");
			Sub = DeepestFloor < 1 ? TEXT("Dai anche un'occhiata alla vecchia culla") : TEXT("La tua famiglia ti aspetta vicino alla piazza");
			if (AActor* MzCasa = Find(TEXT("door:casa_mia"))) Where = MzCasa->GetActorLocation();
			return true;
		}
		Text = TEXT("Scendi nella Gola con l'Argano");
		Sub = DeepestFloor < 5 ? TEXT("Raggiungi il molo a nord della piazza") : TEXT("A nord della piazza, oltre la staccionata");
		if (DeepestFloor >= 1 && DeepestFloor < 5 && FamPath == 0 && FamStage() == 0 && !Flags.Contains(TEXT("fam_fatto"))) {
			Sub = Flags.Contains(TEXT("abel_visto"))
				? TEXT("Molo a nord. Puoi chiedere di tuo fratello in città")
				: TEXT("Molo a nord. A casa puoi controllare la culla");
		}
		if (AActor* A = Find(TEXT("stairs_down"))) { Where = A->GetActorLocation(); return true; } return false;
	}
	const bool bMzTana = CurrentFloor > 0 && CurrentFloor % 10 == 0;
    if (bMzTana && bLairOpen)
    {
        const int32 MzIndice = MajorBrainOf(CurrentFloor);
        if (!Brains.IsValidIndex(MzIndice) || Brains[MzIndice].bAlive)
        {
            Text = TEXT("Sconfiggi il padrone");
            Sub = TEXT("La tana è aperta");
            if (IsValid(ActiveBoss) && !ActiveBoss->bDead) Where = ActiveBoss->GetActorLocation();
            else if (AActor* MzPorta = Find(TEXT("lair_door"))) Where = MzPorta->GetActorLocation();
            return true;
        }
    }
    else if (bMzTana && P->bHasFloorKey)
    {
        Text = TEXT("Apri la tana del padrone");
        Sub = TEXT("Usa la Chiave del Piano");
        if (AActor* MzPorta = Find(TEXT("lair_door"))) Where = MzPorta->GetActorLocation();
        return true;
    }
    else if (!P->bHasFloorKey) {
        Text = TEXT("Trova la Chiave del Piano");
		if (bKeyOnMob) { if (AActor* KA = KeyDrop.Get()) { Sub = TEXT("È caduta a terra: raccoglila"); Where = KA->GetActorLocation(); return true; } Sub = TEXT("Il mostro con la chiave tintinna da vicino."); return true; }
		else { Sub = TEXT("È chiusa in una cassa grande"); for (TActorIterator<AGolaChest> It(GetWorld()); It; ++It) if (It->Content == EChestContent::Key && !It->bOpened) { Where = It->GetActorLocation(); return true; } }
		return true;
	}
	Text = FString::Printf(TEXT("Scendi al piano %d"), CurrentFloor + 1); Sub = TEXT("Raggiungi la porta d'uscita");
	if (AActor* A = Find(TEXT("stairs_down"))) { Where = A->GetActorLocation(); return true; } if (AActor* B = Find(TEXT("bocca"))) { Where = B->GetActorLocation(); return true; }
	return true;
}
void AGolaGameMode::TogglePause() { bPaused = !bPaused; UGameplayStatics::SetGamePaused(this, bPaused); }

#include "GolaProf.h"
void GolaSentinellaTick(AGolaGameMode* GM, float Dt);   // GolaSentinella.cpp: prestazioni e stati anomali
void AGolaGameMode::Tick(float Dt) {
	{ extern void GolaCieloSegui(UWorld* W); GolaCieloSegui(GetWorld()); { static float MzSto = 0.f; MzSto += Dt; if (MzSto >= 1.f) { MzSto = 0.f; extern void GolaStorieTick(AGolaGameMode*); GolaStorieTick(this); } extern void GolaStorieTickVeloce(AGolaGameMode*, float); GolaStorieTickVeloce(this, Dt); } extern void GolaErbaTick(UWorld* W, bool bCitta); GolaErbaTick(GetWorld(), CurrentFloor <= 0 && !InInterior()); extern void GolaAlberiViviTick(UWorld* W, float Dt); if (CurrentFloor > 0) GolaAlberiViviTick(GetWorld(), Dt); extern void GolaCorrentiTick(UWorld* W, float Dt); GolaCorrentiTick(GetWorld(), Dt); extern void GolaRampinoTick(UWorld* W, float Dt); GolaRampinoTick(GetWorld(), Dt); extern void GolaTrappoleTick(UWorld* W, float Dt); GolaTrappoleTick(GetWorld(), Dt); extern void GolaMeteoTick(UWorld* W, float Dt); GolaMeteoTick(GetWorld(), Dt); extern void GolaPosturaTick(UWorld* W, float Dt); GolaPosturaTick(GetWorld(), Dt); }   /* (15 nov) la cupola del cielo segue la camera */
	Super::Tick(Dt); GolaSentinellaTick(this, Dt);
	{ extern void GolaVoragineTick(float Dt); GolaVoragineTick(Dt); extern void GolaVoragineEsposizione(UWorld* W, bool bCitta, float Dt); GolaVoragineEsposizione(GetWorld(), CurrentFloor <= 0 && !InInterior(), Dt);
	  if (CurrentFloor <= 0 && !InInterior()) if (APawn* MzPw = UGameplayStatics::GetPlayerPawn(this, 0)) { extern float GolaTerrenoAltezza(float X, float Y); const FVector MzL = MzPw->GetActorLocation(); const float MzH = GolaTerrenoAltezza(MzL.X, MzL.Y);
		if (FVector2D::Distance(FVector2D(MzL), FVector2D(0.f, 10500.f)) > 6100.f && MzL.Z < MzH + 20.f) MzPw->SetActorLocation(FVector(MzL.X, MzL.Y, MzH + 110.f), false, nullptr, ETeleportType::TeleportPhysics);
		static float MzNpcT = 0.f; if ((MzNpcT -= Dt) <= 0.f) { MzNpcT = 0.4f; for (TActorIterator<AGolaFoe> MzIt(GetWorld()); MzIt; ++MzIt) { const FVector MzF = MzIt->GetActorLocation(); const float MzHf = GolaTerrenoAltezza(MzF.X, MzF.Y); if (MzF.Z < MzHf + 10.f && FVector2D::Distance(FVector2D(MzF), FVector2D(0.f, 10500.f)) > 6100.f) MzIt->SetActorLocation(FVector(MzF.X, MzF.Y, MzHf + 100.f), false, nullptr, ETeleportType::TeleportPhysics); } } } }   /* (14 nov) rete di sicurezza: mai sotto il terreno a conca (arrivi e teletrasporti a quota fissa) */   /* il respiro rosso della Gola; guardare nell abisso */
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P) return;
	if (GolaTaglioEsposizione > 0.f) { GolaTaglioEsposizione -= FMath::Min(Dt, 0.05f); if (APlayerController* MzPc = UGameplayStatics::GetPlayerController(this, 0)) if (MzPc->PlayerCameraManager) MzPc->PlayerCameraManager->SetGameCameraCutThisFrame(); }   /* l arrivo nei piani era azzurro-bianco per secondi: l occhio partiva adattato al nero del caricamento */
	if (CurrentFloor > 0) RevealAround(P->GetActorLocation());
	WorldMsgT -= Dt; ShoutT -= Dt; AreaT -= Dt; TimeOnFloor += Dt;
	if (CurrentFloor > 0 && CordaSu.X >= 0 && !CordaSuAttore.IsValid() && TimeOnFloor >= 600.f) CordaSuCala();   // dopo 10 minuti di gioco (la pausa ferma il tempo) cala la corda di risalita
	{ // la chiave resta invisibile, ma il mostro che la porta tintinna quando gli sei vicino: nella partita automatica 13 uccisioni non bastavano a trovarla
	  static float JingleT = 0.f; static int32 HintFloor = -1; JingleT -= Dt;
	  { static int32 MzOrmePiano = -1; static float MzOrmeT = 0.f; if (MzOrmePiano != CurrentFloor) { MzOrmePiano = CurrentFloor; MzOrmeT = 0.f; } MzOrmeT += Dt;   /* (29 nov) dopo 6 minuti senza chiave le orme del portatore compaiono da sole: nella partita automatica 19 minuti al piano 1 */
	    if (MzOrmeT > 360.f && MzOrmeT - Dt <= 360.f && CurrentFloor > 0 && bKeyOnMob && !KeyDrop.IsValid() && !P->bHasFloorKey) { for (TActorIterator<AGolaFoe> MzIt(GetWorld()); MzIt; ++MzIt) if (MzIt->bCarriesKey && !MzIt->bDead) { const FVector MzD = MzIt->GetActorLocation() - P->GetActorLocation(); const float MzAng = FMath::RadiansToDegrees(FMath::Atan2(MzD.X, -MzD.Y)); static const TCHAR* MzDir[8] = { TEXT("nord"), TEXT("nord-est"), TEXT("est"), TEXT("sud-est"), TEXT("sud"), TEXT("sud-ovest"), TEXT("ovest"), TEXT("nord-ovest") }; KeyHintT = 120.f; Msg(FString::Printf(TEXT("Un campanello spezzato tintinna lontano: chi ha la chiave e a %s, a circa %.0f metri. Segui il segno dorato sulla mappa."), MzDir[((FMath::RoundToInt(MzAng / 45.f) % 8) + 8) % 8], MzD.Size2D() / 100.f)); break; } } }
	  if (JingleT <= 0.f && CurrentFloor > 0 && bKeyOnMob && !KeyDrop.IsValid()) { JingleT = 4.f;
	    for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (It->bCarriesKey && !It->bDead && FVector::Dist(It->GetActorLocation(), P->GetActorLocation()) < 1100.f) {
	      GolaSfx(this, TEXT("Colpo_Metallo"), It->GetActorLocation(), 0.4f, 2.4f, 0.12f);
	      if (HintFloor != CurrentFloor) { HintFloor = CurrentFloor; Msg(TEXT("Un tintinnio di chiavi, qui vicino. Uno di questi mostri la porta.")); }
	      break; } } }
	if (PortaApreT > 0.f) { PortaApreT -= Dt; const float K = FMath::Clamp(1.f - PortaApreT / PortaDurata, 0.f, 1.f);   // le ante scendono nel pavimento con un tremito
		if (AActor* Lf = ExitLeaf.Get()) Lf->SetActorLocation(ExitLeaf0 + FVector(FMath::Sin(K * 60.f) * 2.f * (1.f - K), 0, -330.f * FMath::InterpEaseInOut(0.f, 1.f, K, 2.f)));
		if (PortaApreT <= 0.f) { PortaApreT = 0.f; P->GetCharacterMovement()->SetMovementMode(MOVE_Walking); PortaApertaECorda(); } return; }   // (8 nov) la porta resta aperta e cade la corda di risalita: scegli tu se scendere o tornare su   // sotto il 100: il fondo, Abel;   // dopo i padroni dei piani 20/40/60/80: l'avamposto
	if (BoccaDescent > 0) { BoccaDescent -= Dt; P->AddActorWorldOffset(FVector(0, 0, -90.f * Dt), false); P->AddControllerYawInput(14.f * Dt); if (FMath::Fmod(BoccaDescent, 2.f) < Dt) { static const TCHAR* W[] = { TEXT("...non scendere..."), TEXT("...resta con noi..."), TEXT("...anche tu, presto..."), TEXT("...ci ricordiamo di te...") }; Shout(nullptr, W[FMath::RandRange(0,3)]); } if (BoccaDescent <= 0) { P->GetCharacterMovement()->SetMovementMode(MOVE_Walking); TracciaDa = CurrentFloor; EnterFloor(BoccaTarget); } return; }
	{ GOLA_PROF("Luci"); LuciTick(Dt, P); } { GOLA_PROF("Varie"); EsecuzioneTick(Dt, P); FedeTick(Dt, P); WorldTick(Dt, P); CiboTick(Dt, P); SettaTick(Dt, P); CutsceneTick(Dt, P); CoppiaTick(Dt, P); FinaleTick(Dt, P); BossIntroTick(P); MountTick(Dt, P); SewerNightTick(Dt, P); }
	{ extern void GolaPgFotoTick(AGolaCharacter*, float); GolaPgFotoTick(P, Dt); extern void GolaPgPoseTick(AGolaCharacter*, float); GolaPgPoseTick(P, Dt); extern void GolaPgControlla(AGolaCharacter*, float); GolaPgControlla(P, Dt); }   /* -fotopg -fotopose */
	{ extern void GolaPrecaricaTick(AGolaGameMode*, float); GolaPrecaricaTick(this, Dt); }   /* (24 nov) i pezzi del prossimo strato in sottofondo */
	{ extern void GolaAnimaliTick(AGolaGameMode*, float, AGolaCharacter*); GOLA_PROF("Animali"); GolaAnimaliTick(this, Dt, P); }   /* (24 nov) gatti, corvi e maiali di Soglia */
	if (CurrentFloor == 0 && !InInterior()) { GOLA_PROF("Culto"); CultTick(Dt, P); }
	if (CurrentFloor > 0 && !InInterior()) { { GOLA_PROF("Ecologia"); EcologyTick(Dt, P); } { GOLA_PROF("Rumore"); NoiseTick(Dt, P); } { GOLA_PROF("Regista"); DirectorTick(Dt, P); } { GOLA_PROF("Pericoli"); HazardTick(Dt, P); } }
	{ GOLA_PROF("Vfx+monete"); VfxTick(Dt); CoinsTick(Dt, P); }
	if (CurrentFloor == 0) { { GOLA_PROF("Cittadini"); CitizensTick(Dt, P); } if (!InInterior() && P->UIState == 3) { GOLA_PROF("Folla"); CrowdTick(Dt, P); } }
	else { GOLA_PROF("Fauna+trappole"); FaunaTick(Dt, P); TrapTick(Dt, P); }
	{ // MENU PRINCIPALE leggero: dietro il titolo la città è solo uno sfondo. Niente folla, metà risoluzione, 30 fotogrammi; tutto torna come prima appena si gioca
	  const bool bMenu = P->UIState != 3;
	  if (bMenu != bMenuLeggero) { bMenuLeggero = bMenu;
		if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("t.MaxFPS"))) V->Set(bMenu ? 30.f : (float)GolaFpsMax, ECVF_SetByCode);
		if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage"))) V->Set(bMenu ? 50.f : (float)GolaRisoluzione, ECVF_SetByCode);
		if (bMenu) { for (FGolaCrowdBody& B : CrowdPool) { if (AActor* X = B.A.Get()) X->SetActorHiddenInGame(true); if (B.Agent >= 0 && Crowd.IsValidIndex(B.Agent)) Crowd[B.Agent].Body = -1; B.Agent = -1; }
			if (UHierarchicalInstancedStaticMeshComponent* I = CrowdImpostors.Get()) I->SetVisibility(false); }
		else if (UHierarchicalInstancedStaticMeshComponent* I = CrowdImpostors.Get()) I->SetVisibility(true); } }
	// calendario: 1 minuto reale = 1 ora di gioco
	// giorno e notte visibili a Soglia: il sole gira con l'ora, di notte cala la luce e il cielo si fa blu scuro
	if (CurrentFloor == 0 && !InInterior()) { SunT -= Dt; if (SunT <= 0.f) { SunT = 0.5f;
		const float H = World.Hour; const float Day = FMath::Clamp(FMath::Sin((H - 6.f) / 12.f * PI), -1.f, 1.f);   // 1 a mezzogiorno, <0 di notte
		const float Pitch = -FMath::Lerp(4.f, 70.f, FMath::Max(0.f, Day)); const float Yaw = (H - 6.f) / 12.f * 180.f;
		for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It) { if (It->GetRootComponent() && It->GetRootComponent()->Mobility != EComponentMobility::Movable) It->GetRootComponent()->SetMobility(EComponentMobility::Movable); It->SetActorRotation(FRotator(Day > 0.f ? Pitch : -30.f, Yaw, 0.f));
			if (ULightComponent* C = It->GetLightComponent()) { C->SetIntensity(Day > 0.f ? FMath::Lerp(1.5f, 6.f, Day) : 0.35f); C->SetLightColor(Day > 0.f ? FLinearColor::LerpUsingHSV(FLinearColor(1.f, 0.55f, 0.3f), FLinearColor(1.f, 0.96f, 0.9f), FMath::Min(1.f, Day * 2.f)) : FLinearColor(0.45f, 0.55f, 0.9f)); } }
		for (TActorIterator<ASkyLight> It(GetWorld()); It; ++It) if (USkyLightComponent* C = It->GetLightComponent()) C->SetIntensity(Day > 0.f ? FMath::Lerp(0.35f, 1.f, Day) : 0.18f);
	} }
	// la città parla: ogni tanto la persona di Soglia più vicina dice qualcosa (dicerie, lore, paura del Grigiore)
	if (CurrentFloor == 0 && !InInterior() && !InDialogue()) { BarkT -= Dt; if (BarkT <= 0.f) { BarkT = FMath::FRandRange(18.f, 30.f);
		static const TMap<FString, TArray<FString>> Lines = {
			{ TEXT("sela"), { TEXT("Le erbe crescono meglio dove nessuno le calpesta. Come noi esuli."), TEXT("Il sale nero sulle lapidi... qualcuno di voi se lo ricorda ancora?") } },
			{ TEXT("ghorza"), { TEXT("Gli umani chiamano il Grigiore una malattia. Noi lo chiamiamo il conto."), TEXT("Scendi pure. Ma non chiedermi di piangerti.") } },
			{ TEXT("brannoc"), { TEXT("Portami materiali del fondo: il ferro di quaggiù non ha anima."), TEXT("Un'arma che non evolve è un'arma che muore.") } },
			{ TEXT("orwen"), { TEXT("Rango F, rango S... la Gola non legge i registri. Ma io sì."), TEXT("Tre Discensori questa settimana. Ne sono tornati due.") } },
			{ TEXT("dorn"), { TEXT("Niente risse in piazza. La Vigilanza ha già abbastanza statue da contare."), TEXT("Se vedi un Errante in città, non toccarlo. Chiamami.") } },
			{ TEXT("padre_aldo"), { TEXT("Il Concilio dice che il Cuore ci salverà. Il Concilio dice molte cose."), TEXT("Prega, se vuoi. Laggiù nessuno ti sente, quassù forse.") } },
			{ TEXT("tam"), { TEXT("Mia sorella dice che sono troppo piccolo per scendere. Ho già visto il piano due!"), TEXT("Sai che i ratti di sale cantano? Di notte, piano piano.") } },
			{ TEXT("oste"), { TEXT("Birra per chi sale, minestra per chi scende. Per chi non torna, una candela."), TEXT("Stanotte qualcuno ha cantato dal fondo. Nessuno ha dormito.") } } };
		static const TArray<FString> Generic = { TEXT("Hai sentito? Al piano tre hanno visto un Soldato di Aurenne che chiamava sua figlia."), TEXT("Mio cugino è diventato grigio in un mese. Prima le mani, poi la voce."), TEXT("Dicono che in fondo c'è un Cuore che batte. Io dico che c'è solo fame."), TEXT("Gli elfi ci guardano come se ce lo meritassimo."), TEXT("Di notte l'argano cigola da solo. Qualcuno sale."), TEXT("Non comprare l'acqua dai carri. Solo quella benedetta tiene lontano il Vuoto.") };
		const FVector PL = P->GetActorLocation(); FGolaNpcState* Best = nullptr; float BD = 600.f;
		for (auto& N : Npcs) if (N.bAlive) if (AActor** A = NpcActors.Find(N.Id)) if (*A && !(*A)->IsHidden()) { const float D = FVector::Dist2D((*A)->GetActorLocation(), PL); if (D < BD) { BD = D; Best = &N; } }
		if (Best) { const TArray<FString>* L = Lines.Find(Best->Id); const FString T = (L && FMath::FRand() < 0.7f) ? (*L)[FMath::RandRange(0, L->Num() - 1)] : Generic[FMath::RandRange(0, Generic.Num() - 1)]; Msg(FString::Printf(TEXT("%s: «%s»"), *Best->Name, *T)); }
		else if (Citizens.Num() > 0 && FMath::FRand() < 0.5f) { for (const FGolaCitizen& C : Citizens) if (C.A.IsValid() && FVector::Dist2D(C.A->GetActorLocation(), PL) < 500.f) { Msg(FString::Printf(TEXT("Un passante: «%s»"), *Generic[FMath::RandRange(0, Generic.Num() - 1)])); break; } }
	} }
	World.Hour += Dt / 60.f; if (World.Hour >= 24.f) { World.Hour -= 24.f; World.Day++; ScuderiaGiorno(); PeccatoGiorno(); World.WantedDecay += 1; if (World.Wanted > 0 && World.WantedDecay >= 3 && World.Wanted < 4) { World.Wanted--; World.WantedDecay = 0; Msg(TEXT("La Vigilanza si è un po' dimenticata di te.")); } if (Flags.Contains("argano_rotto") && World.Day % 7 == 0) World.ErrantiInCitta++; }
	World.SlowT -= Dt; if (World.SlowT <= 0) { World.SlowT = 10.f; SlowWorldTick(); }
	if (bInPrison) { World.PrisonT -= Dt; if (World.PrisonT <= 0) { bInPrison = false; World.Wanted = 0; World.Taglia = 0; World.Day += 3; GolaTam::Aggiorna(this, true); P->Lacer = FMath::Min(100.f, P->Lacer + 3.f); for (auto& Kv : Materials) Kv.Value /= 2; P->SetActorLocation(FVector(-1900, 800, 120)); Msg(TEXT("Tre giorni di cella. Esci con metà dei materiali, +3 Grigiore e nessuna taglia.")); for (auto& N : Npcs) if (N.ValOnore > 0.5f) FGolaNpcBrain::Event(N, "crimine_visto", 0.5f, TEXT("è stato in prigione"), View()); else if (N.ValAvidita > 0.5f) FGolaNpcBrain::Event(N, "aiuto", 0.3f, TEXT("ha fatto la galera senza fare nomi"), View()); } return; }
	{ GOLA_PROF("Fluttuanti"); const float T = GetWorld()->GetTimeSeconds(); for (AActor* A : FloorActors) if (A && A->Tags.Contains("fluttuante")) { const float Ph = (float)(GetTypeHash(A) % 628) / 100.f; A->AddActorWorldOffset(FVector(0, 0, FMath::Sin(T * 0.7f + Ph) * 8.f * Dt)); A->AddActorWorldRotation(FRotator(0, 6.f * Dt, 3.f * Dt)); } }
	if (CurrentFloor > 0) { GOLA_PROF("ContaMostri"); SpawnT -= Dt; int32 N = 0; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && !It->bBoss && !It->bMini) N++; if (SpawnT <= 0 && N < 40 + CurrentFloor) { SpawnT = 15.f; SpawnMob(CurrentFloor, true); } }
	if (CurrentFloor > 0) { GOLA_PROF("Nemesi"); NemesisTick(Dt, P); }
	if (ActiveBoss && !ActiveBoss->bDead) { BossBarPct = ActiveBoss->HP / ActiveBoss->MaxHP; BossBarName = ActiveBoss->BossName + ActiveBoss->BossTitolo; const int32 B = MajorBrainOf(CurrentFloor); if (B >= 0 && ActiveBoss->HP < ActiveBoss->MaxHP * 0.3f && FMath::FRand() < Dt * 0.02f) AddEvo(B, 15); }
}

void AGolaGameMode::RevealAround(const FVector& Loc) {
	if (Seen.Num() != MapN * MapN) return;
	const int32 cx = FMath::RoundToInt(Loc.X / Tile) + MapN / 2, cy = FMath::RoundToInt(Loc.Y / Tile) + MapN / 2; const int32 R = 11;   // camminando si scopre un bel pezzo di mappa attorno (prima 5 caselle: troppo poco)
	for (int y = cy - R; y <= cy + R; y++) for (int x = cx - R; x <= cx + R; x++) if (x >= 0 && y >= 0 && x < MapN && y < MapN && (x-cx)*(x-cx)+(y-cy)*(y-cy) <= R*R) Seen[y*MapN+x] = 1;
}


// ============================================================================
//  MONDO VIVO — NPC, voci, Vigilanza, onore, decisioni
// ============================================================================
FGolaWorldView AGolaGameMode::View() const {
	FGolaWorldView V; V.Day = World.Day; V.Hour = World.Hour; V.DeepestFloor = DeepestFloor; V.BossesDead = World.BossesDead; V.CityGrigiore = World.CityGrigiore; V.Erranti = World.ErrantiInCitta;
	V.Onore = World.Onore; V.AsseGola = World.AsseGola; V.Wanted = World.Wanted; V.Prigionie = World.Prigionie; V.Flags = Flags; V.RepSpecie = Rep;
	if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) { V.PlayerSpecie = P->Look.Specie; V.PlayerLacer = P->Lacer; V.Rank = P->Rank; }
	return V;
}
void AGolaGameMode::NpcEvent(const FString& Id, const FString& Kind, float Val, const FString& Detail) { if (FGolaNpcState* N = NpcById(Id)) FGolaNpcBrain::Event(*N, Kind, Val, Detail, View()); }
void AGolaGameMode::SpreadRumor(const FString& Origin, const FString& Rumor) { World.Rumors.Add(TPair<FString, float>(Origin + TEXT("|") + Rumor, (float)World.Day + World.Hour / 24.f)); }
void AGolaGameMode::AddOnore(float D, const FString& Why) { World.Onore = FMath::Clamp(World.Onore + D, -100.f, 100.f); if (FMath::Abs(D) >= 3) Log.Insert(FString::Printf(TEXT("Onore %+.0f: %s"), D, *Why), 0); }
void AGolaGameMode::AddGola(float D, const FString& Why) { const float Prev = World.AsseGola; World.AsseGola = FMath::Clamp(World.AsseGola + D, -100.f, 100.f); if (FMath::Abs(D) >= 3) Log.Insert(FString::Printf(TEXT("Gola %+.0f: %s"), D, *Why), 0); if ((Prev < 40 && World.AsseGola >= 40) || (Prev > -40 && World.AsseGola <= -40)) { const bool bAbb = World.AsseGola > 0; for (auto& N : Npcs) FGolaNpcBrain::Event(N, bAbb ? "abbracciato_gola" : "ripudiato_gola", 1, TEXT("la tua scelta è visibile a tutti"), View()); Msg(bAbb ? TEXT("Soglia lo vede: hai ABBRACCIATO la Gola. Gli esuli ti seguono, la chiesa ti teme.") : TEXT("Soglia lo vede: hai RIPUDIATO la Gola. La chiesa ti ama, il fondo ti rifiuta.")); } }
void AGolaGameMode::AddCrime(const FString& Kind, int32 Sev, bool bWit, const FVector& Where) {
	FGolaCrime C; C.Kind = Kind; C.Severity = Sev; C.Day = World.Day; C.bWitnessed = bWit; World.Crimes.Add(C); World.WantedDecay = 0;
	AddOnore(-4.f * Sev, Kind);
	if (bWit || Kind == "omicidio") { World.Wanted = FMath::Clamp(World.Wanted + Sev, 0, 4); World.Taglia += 3 * Sev; Msg(FString::Printf(TEXT("CRIMINE (%s): livello ricercato %d, taglia %.0f materiali."), *Kind, World.Wanted, World.Taglia)); }
	else Log.Insert(FString::Printf(TEXT("Crimine non visto: %s"), *Kind), 0);
	// chi era vicino lo ha visto (in città tutti i presenti in piazza)
	if (CurrentFloor == 0 && bWit) for (auto& N : Npcs) if (N.Place == "piazza" || N.Place == "mercato" || FMath::FRand() < 0.3f) FGolaNpcBrain::Event(N, "crimine_visto", 1, Kind, View());
	SpreadRumor(TEXT("piazza"), TEXT("male_") + Kind);
}
void AGolaGameMode::SlowWorldTick() {
	GolaCustodiaGuardie(this);
	const FGolaWorldView V = View();
	for (auto& N : Npcs) FGolaNpcBrain::SlowTick(N, V, 10.f);   // 10 s reali = 10 minuti di gioco
	// voci: un evento raggiunge gli amici (Social > 0.5) con un ritardo di mezza giornata
	for (int32 i = World.Rumors.Num() - 1; i >= 0; i--) { const float Age = (World.Day + World.Hour / 24.f) - World.Rumors[i].Value; if (Age < 0.5f) continue; FString Origin, R; World.Rumors[i].Key.Split(TEXT("|"), &Origin, &R); for (auto& N : Npcs) { bool bNear = false; for (auto& Kv : N.Social) if (Kv.Value > 0.5f && (Kv.Key == Origin || Origin == "piazza" || Origin == "gilda")) bNear = true; if (bNear && !N.Rumors.Contains(R)) N.Rumors.Add(R); } World.Rumors.RemoveAt(i); }
	// Grigiore della città: sale con la profondità e l'abbraccio, scende con l'onore
	World.CityGrigiore = FMath::Clamp(DeepestFloor / 100.f * 0.6f + FMath::Max(0.f, World.AsseGola) / 100.f * 0.4f - FMath::Max(0.f, World.Onore) / 100.f * 0.2f, 0.f, 1.f);
	if (CurrentFloor == 0) {
		GolaTam::Aggiorna(this);
		UpdateNpcFigures();
		// Vigilanza: le guardie ti cercano se sei ricercato
		if (World.Wanted >= 2 && !GolaCustodiaTregua(this) && Guards.Num() < 2 + World.Wanted) { GuardSpawnT -= 10.f; if (GuardSpawnT <= 0) { GuardSpawnT = 20.f; FGolaMobDef G; G.Name = TEXT("Guardia della Vigilanza"); G.Fam = EGolaFam::Bestia; G.HP = 90; G.Speed = 420; G.Scale = 1.f; G.Tint = FLinearColor(0.35f, 0.35f, 0.4f); G.XP = 20; G.Attacks = { FGolaAttackDef{} }; G.Attacks[0].Damage = 12; G.Attacks[0].Range = 150; G.Attacks[0].Windup = 0.5f; G.Attacks[0].Cooldown = 1.2f; AGolaFoe* F = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(FVector(-2000, 900, 120))); F->Init(G, 3, false); F->bGuard = true; F->bHostile = false; F->FinishSpawning(FTransform(FVector(-2000, 900, 120))); FloorActors.Add(F); Guards.Add(F); } }
		Guards.RemoveAll([](AGolaFoe* F) { return !IsValid(F) || F->bDead; });
	}
	// legami: se la persona amata soffre, il Vuoto sale; se è felice, il Grigiore rallenta
	if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) for (auto& N : Npcs) if (Flags.Contains("romance_" + N.Id)) { if (N.Umore < -0.3f || N.Lutto > 0.5f) P->AddVuoto(1.5f); else if (N.Umore > 0.3f) P->Lacer = FMath::Max(0.f, P->Lacer - 0.05f); }
}
void AGolaGameMode::GuardReached(AGolaFoe* Guard) {
	if (InDialogue() || bInPrison) return;
	FGolaDialogue D; D.Id = TEXT("guardia"); FGolaNode N; N.Speaker = TEXT("Guardia della Vigilanza");
	N.Line = FString::Printf(TEXT("«Fermo. Sei ricercato (livello %d). Taglia: %.0f materiali. Dorn ti vuole in cella.»"), World.Wanted, World.Taglia);
	FGolaChoice A; A.Text = FString::Printf(TEXT("Pago la taglia (%.0f materiali)"), World.Taglia); A.Flag = TEXT("guardia_paga"); N.Choices.Add(A);
	FGolaChoice B; B.Text = TEXT("Mi consegno (3 giorni di cella)"); B.Flag = TEXT("guardia_cella"); N.Choices.Add(B);
	FGolaChoice C; C.Text = TEXT("Resisto all'arresto"); C.Flag = TEXT("guardia_resisti"); N.Choices.Add(C);
	D.Nodes.Add(N); CurDlg = D; DlgNode = 0; DlgNpc = TEXT("guardia");
}
void AGolaGameMode::GoToPrison() { bInPrison = true; World.PrisonT = 45.f; World.Prigionie++; if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) { P->SetActorLocation(FVector(-2200, 1000, 120)); } for (AGolaFoe* G : Guards) if (IsValid(G)) G->bHostile = false; Msg(TEXT("Cella della Torre. Il tempo passa. (45 secondi)")); AddOnore(2, TEXT("ha pagato il suo debito")); }
void AGolaGameMode::TalkToNpc(const FString& Id) {
	if (GolaCustodiaParla(this, Id)) return;
	if (GolaTam::Parla(this, Id)) return;
	FGolaNpcState* N = NpcById(Id); if (!N) return; const FGolaWorldView V = View(); FString Why;
	if (!FGolaNpcBrain::WillTalk(*N, V, Why)) { Msg(Why); return; }
	DlgNpc = Id; CurDlg = FGolaNpcBrain::BuildMenu(*N, V);
	{ extern FString GolaStorieVoceMenu(AGolaGameMode*, const FString&); const FString MzSv = GolaStorieVoceMenu(this, Id);   /* (21 nov) una storia in corso: una voce in più in cima al menu (il resto del menu, botteghe comprese, resta) */
	  if (!MzSv.IsEmpty() && CurDlg.Nodes.Num()) { FGolaChoice MzC; MzC.Text = MzSv; MzC.Flag = TEXT("stoapri:") + Id; CurDlg.Nodes[0].Choices.Insert(MzC, 0); } }
	// decisioni disponibili con questo NPC
	auto Dec = [&](const TCHAR* DecId, const TCHAR* Text, bool bCond) { if (bCond && !World.Decisions.Contains(DecId)) { FGolaChoice C; C.Text = Text; C.Flag = TEXT("npc_decision"); C.RequireFlag = DecId; CurDlg.Nodes[0].Choices.Insert(C, CurDlg.Nodes[0].Choices.Num() - 1); } };
	if (Id == "padre_aldo") { Dec(TEXT("tempio"), TEXT("Benedici la mia arma."), DeepestFloor >= 5); Dec(TEXT("argano"), TEXT("Il Concilio vuole chiudere l'Argano di notte: che ne pensi?"), DeepestFloor >= 10); }
	if (Id == "dorn") { Dec(TEXT("erranti"), TEXT("Vuoi davvero bruciare gli Erranti?"), World.ErrantiInCitta > 0 || World.CityGrigiore > 0.3f); }
	if (Id == "sela") { Dec(TEXT("sale"), TEXT("Il sale nero: lo diamo alla chiesa o riscriviamo i nomi?"), Flags.Contains("quest_sale_done")); }
	if (Id == "vedova_irma") { Dec(TEXT("irma"), TEXT("Ho trovato qualcosa al piano 7."), Flags.Contains("vedova_irma_quest") && DeepestFloor >= 7); }
	if (Id == "orwen") { Dec(TEXT("gilda"), TEXT("Il Discensore morto il mese scorso: cosa è successo davvero?"), (int32)V.Rank >= (int32)EGuildRank::C); }
	GolaContrattoVoce(this);
	DlgNode = 0; FGolaNpcBrain::Event(*N, "parlato", 0.1f, TEXT(""), V); NpcPlay(Id, TEXT("Talk"));
}
void AGolaGameMode::OpenDecision(const FString& Id) {
	for (const auto& D : FGolaDecisions::All()) if (D.Id == Id) { FGolaDialogue Dl; Dl.Id = TEXT("dec_") + Id; FGolaNode N; N.Speaker = TEXT("DECISIONE"); N.Line = D.Title + TEXT(" (Irreversibile: cambia la città e chi ci vive.)"); FGolaChoice A; A.Text = D.OptionA; A.Flag = TEXT("dec_") + Id + TEXT("_A"); N.Choices.Add(A); if (!D.OptionB.IsEmpty()) { FGolaChoice B; B.Text = D.OptionB; B.Flag = TEXT("dec_") + Id + TEXT("_B"); N.Choices.Add(B); } if (!D.OptionC.IsEmpty()) { FGolaChoice Cc; Cc.Text = D.OptionC; Cc.Flag = TEXT("dec_") + Id + TEXT("_C"); N.Choices.Add(Cc); } FGolaChoice X; X.Text = TEXT("Non ora."); X.Next = -1; N.Choices.Add(X); Dl.Nodes.Add(N); CurDlg = Dl; DlgNode = 0; return; }
}
FVector AGolaGameMode::PlaceLoc(const FString& Pl) const {
	extern float GolaTerrenoAltezza(float X, float Y); auto MzT = [](float X, float Y, float) { return FVector(X, Y, GolaTerrenoAltezza(X, Y)); };   /* (15 nov) la città è una conca: i posti dei personaggi seguono il terreno (Sela era sotto terra) */
	if (Pl == "gilda") return MzT(-1200, 560, 0); if (Pl == "fucina") return MzT(1200, 560, 0); if (Pl == "bottega") return MzT(-1200, -600, 0); if (Pl == "locanda") return MzT(1200, -600, 0);
	if (Pl == "tempio") return MzT(250, -2650, 0);   /* sul sagrato: a (0,-1550) c era la navata della chiesa */ if (Pl == "esuli") return MzT(2200, -900, 0); if (Pl == "argano") return MzT(250, 900, 0); if (Pl == "piazza") return MzT(FMath::FRandRange(-500.f, 500.f), FMath::FRandRange(-500.f, 200.f), 0);
	if (Pl == "mercato") return MzT(-600, -200, 0); if (Pl == "mura") return MzT(2600, 1400, 0); if (Pl == "cimitero") return MzT(-2500, -1800, 0); if (Pl == "casa") return MzT(FMath::FRandRange(-1800.f, 1800.f), -1200, 0);
	return FVector(0, 0, -5000);   // assente: fuori scena
}
static FString NpcRigAsset(const FString& Id) {
	static const TMap<FString, FString> M = { {TEXT("sela"),TEXT("NPC_Sela")}, {TEXT("ghorza"),TEXT("NPC_Ghorza")}, {TEXT("brannoc"),TEXT("NPC_Brannoc")}, {TEXT("ysolde"),TEXT("NPC_Ysolde")},
		{TEXT("oste"),TEXT("NPC_Garin_Oste")}, {TEXT("orwen"),TEXT("NPC_Orwen")}, {TEXT("maud"),TEXT("NPC_Maud")}, {TEXT("vedova_irma"),TEXT("NPC_Vedova_Irma")}, {TEXT("padre_aldo"),TEXT("NPC_Padre_Aldo")},
		{TEXT("tam"),TEXT("NPC_Tam")}, {TEXT("dorn"),TEXT("NPC_Capitano_Dorn")}, {TEXT("nerys"),TEXT("NPC_Nerys")}, {TEXT("hilde"),TEXT("NPC_Hilde")} };
	if (const FString* F = M.Find(Id)) return *F; return FString();
}
void AGolaGameMode::NpcPlay(const FString& Id, const FString& Act) {
	AActor** R = NpcRigs.Find(Id); if (!R || !*R) return; if (const FString* Cur = NpcAnim.Find(Id)) if (*Cur == Act) return;
	const FString As = NpcRigAsset(Id); ASkeletalMeshActor* SA = Cast<ASkeletalMeshActor>(*R); if (!SA) return;
	if (GNpcMH.Contains(Id)) {   /* (21 nov) corpo MakeHuman: le animazioni Mixamo della folla */
		const TCHAR* Nm = Act == TEXT("Talk") ? TEXT("CivIdle2") : Act == TEXT("Work") ? TEXT("CivIdle3") : Act == TEXT("Death") ? TEXT("Death") : Act == TEXT("Pray") || Act == TEXT("Sit") ? TEXT("CivIdle4") : TEXT("CivIdle");
		UAnimSequence* Sm = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/NPC/Umani/Anim2/A_Umano_%s.A_Umano_%s"), Nm, Nm));
#if WITH_EDITOR
		if (Sm) { Sm->WaitOnExistingCompression(true); if (!Sm->IsCompressedDataValid()) return; }
#endif
		if (Sm) { Sm->AddToRoot(); GolaAnimGioca(SA->GetSkeletalMeshComponent(), Sm, Act != TEXT("Death"), 0.3f); NpcAnim.Add(Id, Act); } return; }
	UAnimSequence* S = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/A_%s_%s.A_%s_%s"), *As, *As, *Act, *As, *Act));
	if (!S) S = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/A_%s_Idle.A_%s_Idle"), *As, *As, *As));
#if WITH_EDITOR
	if (S) { S->WaitOnExistingCompression(true); if (!S->IsCompressedDataValid()) return; }   // animazione ancora in compressione (gioco lanciato dall'editor): crash, come per i mostri
#endif
	if (S) S->AddToRoot();   // e mai liberata mentre un PNG la usa
	if (S) { SA->GetSkeletalMeshComponent()->PlayAnimation(S, true); NpcAnim.Add(Id, Act); }
}
// (21 nov) Brendon vede in piazza figure grigie con l'elmo a blocco: erano i vecchi corpi fatti a mano dei personaggi con un nome (SK_NPC_*), tinti di un colore piatto.
// I personaggi UMANI ora usano i corpi MakeHuman della folla (pelle, occhi, capelli, abiti medievali) scelti per età e sesso; elfi, orchi e gli altri restano com'erano.
// gola.NpcUmani 0 = vecchi corpi.
static FString NpcUmano(const FGolaNpcState& N)
{
	static IConsoleVariable* CvNu = IConsoleManager::Get().RegisterConsoleVariable(TEXT("gola.NpcUmani"), 1, TEXT("1 = personaggi umani con un nome sui corpi MakeHuman"), ECVF_Default);
	if (CvNu->GetInt() == 0 || N.Specie == EGolaSpecie::Orco || N.Specie == EGolaSpecie::Demone) return FString();   /* (23 nov) anche elfi, nani e fate sui corpi MakeHuman: i vecchi corpi tinti piatti sembravano manichini (orchi e demoni restano finché non ci sono corpi loro) */
	static const TMap<FString, FString> M = { {TEXT("dorn"), TEXT("Umano_01_UomoAdulto")}, {TEXT("oste"), TEXT("Umano_01_UomoAdulto")}, {TEXT("brannoc"), TEXT("Umano_01_UomoAdulto")},
		{TEXT("orwen"), TEXT("Umano_02_DonnaAdulta")}, {TEXT("padre_aldo"), TEXT("Umano_03_UomoAnziano")}   /* Orwen è la Maestra di Gilda */, {TEXT("maud"), TEXT("Umano_04_DonnaAnziana")}, {TEXT("vedova_irma"), TEXT("Umano_04_DonnaAnziana")},
		{TEXT("tam"), TEXT("Umano_05_Ragazzo")}, {TEXT("nerys"), TEXT("Umano_06_Ragazza")}, {TEXT("sela"), TEXT("Umano_02_DonnaAdulta")}, {TEXT("ysolde"), TEXT("Umano_02_DonnaAdulta")}, {TEXT("hilde"), TEXT("Umano_02_DonnaAdulta")} };
	const FString* F = M.Find(N.Id); if (!F) { static const TCHAR* MzF[] = { TEXT("Umano_02_DonnaAdulta"), TEXT("Umano_06_Ragazza"), TEXT("Umano_04_DonnaAnziana") }; static const TCHAR* MzM[] = { TEXT("Umano_01_UomoAdulto"), TEXT("Umano_03_UomoAnziano"), TEXT("Umano_05_Ragazzo") };
		const bool bF = N.Id.EndsWith(TEXT("a")) || N.Id.EndsWith(TEXT("e")); const uint32 MzH = GetTypeHash(N.Id) % 3u; static FString MzOut; MzOut = bF ? MzF[MzH] : MzM[MzH];   /* nome che finisce in a/e: donna (Ghorza, Ysolde...) */
		return FPackageName::DoesPackageExist(FString::Printf(TEXT("/Game/LaGola/NPC/Umani/SK_%s"), *MzOut)) ? MzOut : FString(); }
	return FPackageName::DoesPackageExist(FString::Printf(TEXT("/Game/LaGola/NPC/Umani/SK_%s"), **F)) ? *F : FString();
}
// Il luogo resta lo stesso tra due aggiornamenti della routine e dopo una ripresa.
// Usa lo stesso punto per la figura, il suo corpo agganciato e l'interazione.
static FVector GolaPostoNpc(const AGolaGameMode* MzModo, const FString& MzId, const FString& MzLuogo) {
	if (MzLuogo != TEXT("casa") && MzLuogo != TEXT("piazza")) return MzModo->PlaceLoc(MzLuogo);
	extern float GolaTerrenoAltezza(float X, float Y);
	FRandomStream MzPosto(static_cast<int32>(GetTypeHash(MzId)));
	const bool bMzCasa = MzLuogo == TEXT("casa");
	const float MzX = bMzCasa ? MzPosto.FRandRange(-1800.f, 1800.f) : MzPosto.FRandRange(-500.f, 500.f);
	const float MzY = bMzCasa ? -1200.f : MzPosto.FRandRange(-500.f, 200.f);
	return FVector(MzX, MzY, GolaTerrenoAltezza(MzX, MzY));
}
void AGolaGameMode::BuildNpcFigures() {
	NpcRigs.Empty(); NpcAnim.Empty(); GNpcMH.Empty();
	for (auto& N : Npcs) {
		if (!N.bAlive || (N.Id == TEXT("nerys") && N.bLeftTown) || (N.Id == TEXT("tam") && N.bLeftTown)) continue;
		const FLinearColor Col = N.Specie == EGolaSpecie::Elfo ? FLinearColor(0.35f,0.4f,0.5f) : N.Specie == EGolaSpecie::Orco ? FLinearColor(0.35f,0.3f,0.25f) : N.Specie == EGolaSpecie::Nano ? FLinearColor(0.4f,0.3f,0.25f) : N.Specie == EGolaSpecie::Fata ? FLinearColor(0.7f,0.6f,0.9f) : FLinearColor(0.5f,0.42f,0.38f);
		// 1) corpo riggato da Blender (SK_NPC_*), se importato: una figura invisibile fa da collisione/interazione, il corpo vero è attaccato sopra
		const FString As = NpcRigAsset(N.Id); const FString Mh = NpcUmano(N);
		USkeletalMesh* SK = !Mh.IsEmpty() ? LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/NPC/Umani/SK_%s.SK_%s"), *Mh, *Mh)) : As.IsEmpty() ? nullptr : LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/SK_%s.SK_%s"), *As, *As, *As));
		AActor* A = nullptr;
		if (SK) {
			A = Prop(CylMesh, GolaPostoNpc(this, N.Id, N.Place) + FVector(0, 0, 90), FVector(0.5f, 0.5f, 1.8f), Col);   // il cilindro (alto 180) poggia a terra, non a metà sotto
			if (UStaticMeshComponent* C = A->FindComponentByClass<UStaticMeshComponent>()) C->SetVisibility(false);
			ASkeletalMeshActor* SA = GetWorld()->SpawnActor<ASkeletalMeshActor>(A->GetActorLocation() - FVector(0, 0, 90), FRotator(0, FMath::FRandRange(0.f, 360.f), 0));
			if (SA) {
				SA->GetSkeletalMeshComponent()->SetSkeletalMesh(SK); SA->GetSkeletalMeshComponent()->SetAnimationMode(EAnimationMode::AnimationSingleNode);
				if (!Mh.IsEmpty()) { GNpcMH.Add(N.Id); SA->GetSkeletalMeshComponent()->SetAnimationMode(EAnimationMode::AnimationBlueprint); SA->GetSkeletalMeshComponent()->SetAnimInstanceClass(UGolaAnimInstance::StaticClass());
				  if (USkeleton* MzSk = SK->GetSkeleton()) for (int32 Bi = 0; Bi < MzSk->GetReferenceSkeleton().GetNum(); Bi++) MzSk->SetBoneTranslationRetargetingMode(Bi, EBoneTranslationRetargetingMode::Skeleton); }   /* come la folla: dalle animazioni solo le rotazioni */
				SA->GetSkeletalMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				if (!Mh.IsEmpty() && (N.Specie == EGolaSpecie::Nano || N.Specie == EGolaSpecie::Fata)) SA->SetActorScale3D(FVector(N.Specie == EGolaSpecie::Nano ? 0.74f : 0.86f));   /* nani e fate più bassi */
				GolaGroundRig(SA, A->GetActorLocation().Z - 90.f);   // piedi a terra: alcuni NPC erano mezzi dentro il pavimento
				SA->Tags.Add(TEXT("GolaNoTerreno")); SA->AttachToActor(A, FAttachmentTransformRules::KeepWorldTransform); FloorActors.Add(SA); NpcRigs.Add(N.Id, SA); NpcPlay(N.Id, TEXT("Idle"));
				{ const uint32 Hs = GetTypeHash(N.Id); if (Mh.IsEmpty()) TintByName(SA->GetSkeletalMeshComponent(), BaseMat, Hs, FLinearColor::MakeFromHSV8((uint8)(Hs % 255), 150, 120)); }
				// aura discreta: ogni personaggio di Soglia ha la sua tinta (sempre la stessa per lo stesso NPC)
				if (UPointLightComponent* Au = NewObject<UPointLightComponent>(SA)) {
					const float Hue = (float)(GetTypeHash(N.Id) % 360);
					Au->SetupAttachment(SA->GetRootComponent()); Au->SetRelativeLocation(FVector(0, 0, 120)); Au->SetLightColor(FLinearColor::MakeFromHSV8((uint8)(Hue / 360.f * 255.f), 120, 255));
					Au->SetIntensity(450.f); Au->SetAttenuationRadius(260.f); Au->SetCastShadows(false); Au->RegisterComponent();
				}
			}
		} else {
			// 2) vecchie statue statiche come riserva
			const FString MeshName = N.Id == "sela" ? TEXT("NPC_Sela") : N.Id == "ghorza" ? TEXT("NPC_Ghorza") : N.Id == "brannoc" || N.Id == "hilde" ? TEXT("NPC_Brannoc") : N.Id == "orwen" ? TEXT("NPC_Orwen") : N.Id == "maud" || N.Id == "ysolde" || N.Id == "vedova_irma" || N.Id == "nerys" ? TEXT("NPC_Maud") : N.Id == "tam" ? TEXT("Esploratore_Smarrito") : N.Id == "dorn" ? TEXT("Soldato_Aurenne") : TEXT("NPC_Oste");
			UStaticMesh* SM = GolaMesh(*MeshName); A = Prop(SM ? SM : CylMesh, GolaPostoNpc(this, N.Id, N.Place), SM ? FVector(N.Id == "hilde" ? 0.9f : 1.f) : FVector(0.5f, 0.5f, 1.8f), Col);
		}
		A->Tags.Add("npc"); A->Tags.Add(*N.Id); A->Tags.Add(TEXT("GolaNoTerreno")); NpcActors.Add(N.Id, A); Interactables.Add({A, TEXT("npc_") + N.Id, N.Name + TEXT(" — ") + N.Role});
	}
}
void AGolaGameMode::UpdateNpcFigures() {
	for (auto& N : Npcs) if (AActor** A = NpcActors.Find(N.Id)) if (*A) {
		const bool bMzRig = NpcRigs.Contains(N.Id);
		const FVector Want = GolaPostoNpc(this, N.Id, N.Place) + FVector(0, 0, bMzRig ? 90.f : 0.f);
		if (!(*A)->GetActorLocation().Equals(Want, 1.f)) (*A)->SetActorLocation(Want);
		const bool bHide = !N.bAlive || N.Place == "assente" || (N.Id == TEXT("tam") && N.bLeftTown); (*A)->SetActorHiddenInGame(bHide); (*A)->SetActorEnableCollision(!bHide);
		if (AActor** R = NpcRigs.Find(N.Id)) if (*R) {
			(*R)->SetActorHiddenInGame(bHide);
			// cosa fa adesso -> animazione: parla con te, lavora, siede, comanda, prega... altrimenti respira
			const FString D = N.Doing.ToLower(); FString Act = TEXT("Idle");
			if (DlgNpc == N.Id && DlgNode >= 0) Act = TEXT("Talk");
			else if (!N.bAlive) Act = TEXT("Death");
			else if (D.Contains(TEXT("forg")) || D.Contains(TEXT("lavor")) || D.Contains(TEXT("ripar")) || D.Contains(TEXT("raccogl")) || D.Contains(TEXT("pulis")) || D.Contains(TEXT("porta"))) Act = TEXT("Work");
			else if (D.Contains(TEXT("beve")) || D.Contains(TEXT("brinda"))) Act = TEXT("Drink");
			else if (D.Contains(TEXT("sied")) || D.Contains(TEXT("riposa")) || D.Contains(TEXT("prega")) || D.Contains(TEXT("piange"))) Act = TEXT("Sit");
			else if (D.Contains(TEXT("ordin")) || D.Contains(TEXT("pattugl")) || D.Contains(TEXT("sorveglia"))) Act = TEXT("Command");
			else if (D.Contains(TEXT("mangia"))) Act = TEXT("Eat");
			else if (D.Contains(TEXT("parla")) || D.Contains(TEXT("chiacchier")) || D.Contains(TEXT("litiga"))) Act = TEXT("Talk");
			NpcPlay(N.Id, Act);
			// guarda il giocatore quando è vicino (presenza: ti seguono con lo sguardo)
			if (APawn* P = UGameplayStatics::GetPlayerPawn(this, 0)) { const FVector To = P->GetActorLocation() - (*R)->GetActorLocation(); if (To.Size2D() < 600.f) (*R)->SetActorRotation(FRotator(0, To.Rotation().Yaw - 90.f, 0)); }
		}
		for (auto& I : Interactables) if (I.Actor == *A) I.Label = FString::Printf(TEXT("%s — %s (%s)"), *N.Name, *N.Doing, *FGolaNpcBrain::Mood(N));
	}
}
void AGolaGameMode::FinishQuestFor(const FString& NpcId, const FString& Detail, int32 Honor) {
	NpcEvent(NpcId, "quest_finita", 1, Detail); AddOnore(Honor, Detail);
	if (FGolaNpcState* N = NpcById(NpcId)) { for (const FString& K : N->Kin) NpcEvent(K, "aiuto_parente", 1, Detail + TEXT(" (per ") + N->Name + TEXT(")")); for (auto& Kv : N->Social) if (Kv.Value > 0.5f && !N->Kin.Contains(Kv.Key)) NpcEvent(Kv.Key, "aiuto_amico", 1, Detail + TEXT(" (per ") + N->Name + TEXT(")")); else if (Kv.Value < -0.4f) NpcEvent(Kv.Key, "danno_amico", -0.3f, TEXT("ha aiutato ") + N->Name); }
	SpreadRumor(NpcId, TEXT("bene_quest"));
}

// ============================================================================
//  ECOLOGIA DEL PIANO: la vegetazione vive. Le piante mangiate ricrescono; le carnivore mordono; i funghi chiamano gli Spiriti.
// ============================================================================
void AGolaGameMode::EcologyTick(float Dt, AGolaCharacter* P) {
	EcoT -= Dt; if (EcoT > 0) return; EcoT = 2.f;   // ogni 2 secondi
	for (AActor* A : FloorActors) {
		if (!A) continue;
		if (A->Tags.Contains("cibo")) { const FVector S = A->GetActorScale3D(); if (S.X < 1.f) A->SetActorScale3D(FVector(FMath::Min(1.f, S.X + 0.022f))); }   // ricresce in ~90 s
		else if (A->Tags.Contains("pianta_carnivora")) {
			if (P && FVector::Dist(P->GetActorLocation(), A->GetActorLocation()) < 170.f) { FGolaAttackDef Bite; Bite.Damage = 8.f + CurrentFloor * 0.4f; Bite.Kind = EGolaAtk::Normale; if (P->ReceiveHit(nullptr, Bite, A->GetActorLocation())) P->Say(TEXT("Una pianta ti morde la caviglia.")); }
			for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && !It->bBoss && FVector::Dist(It->GetActorLocation(), A->GetActorLocation()) < 170.f) { It->HurtBy(nullptr, 6.f + CurrentFloor * 0.5f); }
		}
		else if (A->Tags.Contains("fungo")) {
			if (P && FVector::Dist(P->GetActorLocation(), A->GetActorLocation()) < 260.f) P->AddVuoto(0.6f);
			FungoT -= 2.f; if (FungoT <= 0) { FungoT = 60.f; int32 NSpir = 0; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->Def.Fam == EGolaFam::Spirito) NSpir++; if (NSpir < 3) { for (int32 i = 0; i < Mobs.Num(); i++) if (Mobs[i].Fam == EGolaFam::Spirito && Mobs[i].Weight(CurrentFloor) > 0) { AGolaFoe* Foe = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(A->GetActorLocation() + FVector(0, 0, 120))); if (Foe) { Foe->Init(Mobs[i], CurrentFloor, false); Foe->FinishSpawning(FTransform(A->GetActorLocation() + FVector(0, 0, 120))); Shout(nullptr, TEXT("...qualcosa esce dal fungo...")); } break; } } }
		}
	}
}

// ============================================================================
//  SALVATAGGIO
// ============================================================================
#include "GolaRipresaSicura.inl"

void AGolaGameMode::SaveGame(const FString& Why) {
    // Il secondo processo deve poter leggere senza risalvare neppure all’ingresso.
    if (FParse::Param(FCommandLine::Get(), TEXT("rileggipartita"))) return;
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P) return;
	// Le scelte costruite nel passo 83 vivono solo in memoria, anche durante i cambi di scena.
	if (FParse::Param(FCommandLine::Get(), TEXT("collaudo")) && FParse::Param(FCommandLine::Get(), TEXT("provacustodia"))) return;
	if (P->TestStep == 83 && FParse::Param(FCommandLine::Get(), TEXT("collaudo"))) return;
	UGolaSaveGame* S = Cast<UGolaSaveGame>(UGameplayStatics::CreateSaveGameObject(UGolaSaveGame::StaticClass())); if (!S) return;
	S->Look = P->Look; S->Cls = (uint8)P->Cls; S->HP = P->HP; S->MaxHP = RitoVitaSalvata > 0.f ? RitoVitaSalvata : P->MaxHP; S->Stamina = P->Stamina; S->MaxStamina = P->MaxStamina; S->Vuoto = P->Vuoto; S->Lacer = P->Lacer; S->Sete = P->Sete;
	S->Level = P->Level; S->XP = P->XP; S->StatVita = P->StatVita; S->StatStamina = P->StatStamina; S->StatForza = P->StatForza; S->StatDestrezza = P->StatDestrezza; S->StatSpirito = P->StatSpirito; S->FreePoints = P->FreePoints; S->PerkPoints = P->PerkPoints; S->Perks = P->Perks.Array();
	S->Rank = (uint8)P->Rank; S->GuildPoints = P->GuildPoints; S->Potions = P->Potions; S->AcquaBenedetta = P->AcquaBenedetta; S->bHasCompass = P->bHasCompass; S->Monete = P->Monete; S->MountsOwned = P->MountsOwned; S->MountKind = P->MountKind; S->BountyNeed = BountyNeed; S->BountyHave = BountyHave; S->BountyFloor = BountyFloor; S->BountyPay = BountyPay; S->BountyPts = BountyPts; S->BountyText = BountyText; S->QuestsSer = SerializeQuests(); S->Familiar = IsValid(P->Familiar) ? (int32)P->Familiar->Kind : -1;
	S->Attivi = { P->Attivi[0], P->Attivi[1], P->Attivi[2] }; S->Stati.Empty(); for (float V : P->Stato) S->Stati.Add(V);
	S->Armi = P->Armi; S->ArmaSel = P->ArmaSel; S->Indossa = P->Indossa; S->ArmatureBorsa = P->ArmatureBorsa; S->Borsa = P->Borsa; S->Pg = P->Pg; S->BauleArmi = BauleArmi; S->BauleAcc = BauleAcc; S->PuntiPesca = PuntiPesca; S->ReStagno = ReStagno; S->Esche = Esche; S->RegistroPesca = RegistroPesca;
	S->WeaponName = P->Weapon.Name; S->WStats = P->WStats; S->WeaponLevel = P->WeaponLevel; S->WeaponABS = P->WeaponABS; S->WeaponWHP = P->WeaponWHP;
	S->World = World; S->Npcs = Npcs; S->Flags = Flags.Array(); S->BestiaryKills = BestiaryKills; S->BestiaryInfo = BestiaryInfo; S->BestiaryCombos = BestiaryCombos; S->FamDegrado = FamDegrado; S->PrincipeFloor = PrincipeFloor; S->CityChaos = CityChaos; S->FamLegame = FamLegame; S->MiraChieste = MiraChieste; S->VisitaGiorno = VisitaGiorno; S->MiraLegame = MiraLegame; S->MiraFatte = MiraFatte; S->FamPath = FamPath; S->FamPositive = FamPositive; S->FamPosDay = FamPosDay; S->SewerQuest = SewerQuest; S->SewerRats = SewerRats; S->Stalla = Stalla; S->Puledri = Puledri; S->StallaSel = StallaSel; S->StallaBox = StallaBox; S->Rep = Rep; S->Materials = Materials; S->Checkpoint = Checkpoint; S->DeepestFloor = DeepestFloor; S->SaleCollected = SaleCollected;
	for (auto& B : Brains) { S->BossAlive.Add(B.bAlive); S->BossKills.Add(B.KillsBlock);
		S->BossStato.Add((B.bEvolved ? 1 : 0) | (B.bEvoMostri ? 2 : 0) | (B.bEvoMinerali ? 4 : 0) | (B.bInTana ? 8 : 0) | (B.bCaccia ? 16 : 0) | (FMath::Clamp(B.Sesto, 0, 15) << 8) | (FMath::Clamp(B.Cristalli, 0, 15) << 12) | (FMath::Clamp(B.Umani, 0, 0x7FFF) << 16) | (FMath::Clamp(B.StadioVisto, 0, 3) << 5) | (B.bVagante ? 128 : 0)); }
	S->MediaMostri = MediaMostri; S->SavedAt = FDateTime::Now();
    const FString MzSlot(SaveSlot());
    if (GolaRipresa::bProvaFallita)
    {
        UE_LOG(LogTemp, Warning, TEXT("[ARCHIVIO_TEST] scrittura=bloccata"));
        return;
    }
    if (!GolaRipresa::Valido(*S))
    {
        Msg(TEXT("Salvataggio annullato. I dati della partita non sono validi."));
        return;
    }
    TArray<uint8> MzNuovi;
    if (!UGameplayStatics::SaveGameToMemory(S, MzNuovi) || !GolaRipresa::Decodifica(MzNuovi))
    {
        Msg(TEXT("Salvataggio annullato. Impossibile verificare i nuovi dati."));
        return;
    }
    if (!GolaRipresa::Preparato(MzSlot))
    {
        Msg(TEXT("Salvataggio personale protetto. Verifica del file o copia di sicurezza non riuscita."));
        return;
    }
    if (!UGameplayStatics::SaveDataToSlot(MzNuovi, MzSlot, 0))
    {
        if (MzSlot == GolaRipresa::Personale) GolaRipresa::bPersonaleProtetto = true;
        Msg(TEXT("Scrittura del salvataggio non riuscita."));
        return;
    }
    if (Why == TEXT("verifica ripresa") && MzSlot.StartsWith(TEXT("LaGola_QA_")))
    {
        UE_LOG(LogTemp, Display, TEXT("[ARCHIVIO_FINALE] salvato=%s byte=%d"), *MzSlot, MzNuovi.Num());
    }
    if (MzSlot.StartsWith(TEXT("LaGola_QA_")))
        UE_LOG(LogTemp, Display, TEXT("[ARCHIVIO_TEST] salvato=%s byte=%d"), *MzSlot, MzNuovi.Num());
    Msg(FString::Printf(TEXT("Salvato (%s)."), *Why));
}
const TCHAR* AGolaGameMode::SaveSlot() {
    static const FString MzSlot = GolaRipresa::ScegliSlot(FCommandLine::Get());
    static const bool bMzConProva = FParse::Param(FCommandLine::Get(), TEXT("provaarchivio"));
    if (bMzConProva)
    {
        static const bool bMzEsito = []() {
            const bool bOk = GolaRipresa::ProvaInMemoria();
            UE_LOG(LogTemp, Display, TEXT("[ARCHIVIO] memoria=%s"), bOk ? TEXT("PASS") : TEXT("KO"));
            return bOk;
        }();
        if (!bMzEsito)
        {
            GolaRipresa::bProvaFallita = true;
            return GolaRipresa::Collaudo;
        }
    }
    return *MzSlot;
}
bool AGolaGameMode::LoadGame() {
    TArray<uint8> MzDati;
    UGolaSaveGame* S = nullptr;
    const GolaRipresa::ELettura MzLettura = GolaRipresa::Leggi(SaveSlot(), MzDati, S);
    if (MzLettura == GolaRipresa::ELettura::Assente) return false;
    if (MzLettura != GolaRipresa::ELettura::Valida || !S)
    {
        Msg(TEXT("Salvataggio illeggibile o incompatibile. Caricamento annullato."));
        return false;
    }
    AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
    if (!IsValid(P)) return false;
    // Preparare il famiglio prima di sostituire quello attuale. SetFamiliar
    // applica anche gli effetti di un nuovo patto e presume uno spawn riuscito.
    AGolaFamiliar* MzFamiglio = nullptr;
    if (S->Familiar >= 0)
    {
        MzFamiglio = GetWorld()->SpawnActor<AGolaFamiliar>(P->GetActorLocation() + FVector(0, 0, 150), FRotator::ZeroRotator);
        if (!IsValid(MzFamiglio)) { Msg(TEXT("Impossibile ripristinare il famiglio.")); return false; }
        MzFamiglio->Init(static_cast<EFamiliarKind>(S->Familiar), P);
    }
    if (IsValid(P->Familiar)) P->Familiar->Destroy();
    P->Familiar = MzFamiglio;
    // SetClass ignora la classe caricata se sono rimaste armi della sessione precedente.
    P->Armi.Reset();
    P->ArmaSel = -1;
	RitoVitaSalvata = 0.f; RitoPianoPenale = -1;
	P->Look = S->Look; P->bCreatorOpen = false; P->ApplyLook(); P->SetClass((EGolaClass)S->Cls); P->HP = S->HP; P->MaxHP = S->MaxHP; P->Stamina = S->Stamina; P->MaxStamina = S->MaxStamina; P->Vuoto = S->Vuoto; P->Lacer = S->Lacer; P->Sete = S->Sete;
	P->Level = S->Level; P->XP = S->XP; P->StatVita = S->StatVita; P->StatStamina = S->StatStamina; P->StatForza = S->StatForza; P->StatDestrezza = S->StatDestrezza; P->StatSpirito = S->StatSpirito; P->FreePoints = S->FreePoints; P->PerkPoints = S->PerkPoints; P->Perks = TSet<FString>(S->Perks);
	if (!P->StatVita && !P->StatStamina && !P->StatForza && !P->StatDestrezza && !P->StatSpirito) { P->StatVita = P->StatStamina = P->StatForza = P->StatDestrezza = P->StatSpirito = 3; }   // salvataggi di prima degli attributi alla Cyberpunk: tutti partono da 3
	P->Rank = (EGuildRank)S->Rank; P->GuildPoints = S->GuildPoints; P->Potions = S->Potions; P->AcquaBenedetta = S->AcquaBenedetta; P->bHasCompass = S->bHasCompass; P->Monete = S->Monete; P->MountsOwned = S->MountsOwned; P->MountKind = S->MountKind; BountyNeed = S->BountyNeed; BountyHave = S->BountyHave; BountyFloor = S->BountyFloor; BountyPay = S->BountyPay; BountyPts = S->BountyPts; BountyText = S->BountyText; LoadQuests(S->QuestsSer);
	for (int32 a = 0; a < 3; a++) P->Attivi[a] = S->Attivi.IsValidIndex(a) ? S->Attivi[a] : FString(); for (int32 i = 0; i < 6; i++) P->Stato[i] = S->Stati.IsValidIndex(i) ? S->Stati[i] : 0.f; P->VoltoKarma = -999.f;
	if (S->Indossa.Num()) P->Indossa = S->Indossa; P->ArmatureBorsa = S->ArmatureBorsa; P->Borsa = S->Borsa; BauleArmi = S->BauleArmi; BauleAcc = S->BauleAcc; P->Pg = S->Pg; P->Pg.Init(); PuntiPesca = S->PuntiPesca; ReStagno = S->ReStagno; Esche = S->Esche; RegistroPesca = S->RegistroPesca;
	if (S->Armi.Num()) { P->Armi = S->Armi; P->ArmaSel = FMath::Clamp(S->ArmaSel, 0, P->Armi.Num() - 1); }
	if (!S->WeaponName.IsEmpty()) { P->EquipWeapon(S->WeaponName); P->WStats = S->WStats; P->Weapon.Attack = S->WStats.Attacco; } P->WeaponLevel = S->WeaponLevel; P->WeaponABS = S->WeaponABS; P->WeaponWHP = S->WeaponWHP;
	World = S->World; if (S->Npcs.Num()) Npcs = S->Npcs; BestiaryKills = S->BestiaryKills; BestiaryInfo = S->BestiaryInfo; BestiaryCombos = S->BestiaryCombos; FamDegrado = S->FamDegrado; PrincipeFloor = S->PrincipeFloor; CityChaos = S->CityChaos; FamLegame = S->FamLegame; MiraChieste = S->MiraChieste; VisitaGiorno = S->VisitaGiorno; MiraLegame = S->MiraLegame; MiraFatte = S->MiraFatte; FamPath = S->FamPath; FamPositive = S->FamPositive; FamPosDay = S->FamPosDay; SewerQuest = S->SewerQuest; SewerRats = S->SewerRats; Stalla = S->Stalla; Puledri = S->Puledri; StallaSel = S->StallaSel; StallaBox = FMath::Max(4, S->StallaBox); Flags = TSet<FString>(S->Flags); Rep = S->Rep; Materials = S->Materials; Checkpoint = S->Checkpoint; DeepestFloor = S->DeepestFloor; SaleCollected = S->SaleCollected;
	for (int32 i = 0; i < Brains.Num() && i < S->BossAlive.Num(); i++) Brains[i].bAlive = S->BossAlive[i];
	for (int32 i = 0; i < Brains.Num() && i < S->BossStato.Num(); i++) { const int32 V = S->BossStato[i]; FBossBrain& B = Brains[i];   // padroni: stadi, tana, comparse al sesto piano, cristalli, umani
		B.bEvolved = (V & 1) != 0; B.bEvoMostri = (V & 2) != 0; B.bEvoMinerali = (V & 4) != 0; B.bInTana = (V & 8) != 0; B.bCaccia = false; B.Sesto = (V >> 8) & 15; B.Cristalli = (V >> 12) & 15; B.Umani = (V >> 16) & 0x7FFF; B.StadioVisto = (V >> 5) & 3; B.bVagante = (V & 128) != 0;
		if (B.bEvoMinerali) B.ElemMin = BossElemMinerale(i); }
    for (int32 MzIndice = 0; MzIndice < Brains.Num() && MzIndice < S->BossKills.Num(); ++MzIndice)
        Brains[MzIndice].KillsBlock = S->BossKills[MzIndice];
	if (S->BossStato.Num() == 0) for (FBossBrain& B : Brains) B.Cristalli = 3;   // salvataggio vecchio: cristalli al loro posto
	for (FBossBrain& MzBak : Brains) GolaBakunawa::Fissa(MzBak);
	MediaMostri = S->MediaMostri > 1.f ? S->MediaMostri : 200.f; MediaN = 10;
	GolaDubbioInizio(this);
	GolaTam::Aggiorna(this);
	GolaTracciaInizio(true);
	return true;
}

uint32 AGolaGameMode::VoiceHash(const FString& T) {
	FString N; N.Reserve(T.Len()); bool bSp = false;
	for (TCHAR Ch : T) { if (FChar::IsWhitespace(Ch)) { bSp = true; continue; } if (bSp && N.Len()) N.AppendChar(TEXT(' ')); bSp = false; N.AppendChar(Ch); }
	FTCHARToUTF8 U(*N); uint32 H = 0x811c9dc5u; const uint8* B = (const uint8*)U.Get(); for (int32 k = 0; k < U.Length(); k++) { H ^= B[k]; H *= 0x01000193u; } return H;
}
void GolaCaricaDopo(const FString& Package, TFunction<void(UObject*)> Fine);   /* GolaSentinella.cpp */
void AGolaGameMode::VoiceLine(const FString& Speaker, const FString& Text, bool bWhole) {
	if (GolaSenzaAudio() || Text.IsEmpty() || FParse::Param(FCommandLine::Get(), TEXT("muto")) || !FGolaOpt::Get().bVoci || FGolaOpt::Get().Voci <= 0.01f) return;
	FString Seg; const int32 A = Text.Find(TEXT("«")); if (A >= 0) { const int32 B = Text.Find(TEXT("»"), ESearchCase::CaseSensitive, ESearchDir::FromStart, A + 1); if (B > A) Seg = Text.Mid(A + 1, B - A - 1); }
	if (Seg.IsEmpty() && bWhole) Seg = Text; if (Seg.IsEmpty()) return;
	LastVoiced = Seg;
	const FString Sp = Speaker.ToLower();
	auto Has = [&Sp](std::initializer_list<const TCHAR*> L) { for (const TCHAR* W : L) if (Sp.Contains(W)) return true; return false; };
	const bool bF = Has({ TEXT("sela"), TEXT("ghorza"), TEXT("ysolde"), TEXT("orwen"), TEXT("maud"), TEXT("erborist"), TEXT("irma"), TEXT("vedova"), TEXT("nerys"), TEXT("hilde"), TEXT("maestra"), TEXT("madre"), TEXT("mamma"), TEXT("mira"), TEXT("sorella"), TEXT("donna"), TEXT("ragazza"), TEXT("strega"), TEXT("annis") });
	float Pitch = 1.f;   // un tono per personaggio: stesse due voci, persone diverse
	if (Has({ TEXT("brannoc") })) Pitch = 0.82f; else if (Has({ TEXT("ghorza") })) Pitch = 0.86f; else if (Has({ TEXT("dorn"), TEXT("guardia"), TEXT("capitano") })) Pitch = 0.9f; else if (Has({ TEXT("aldo"), TEXT("lettore"), TEXT("padre") })) Pitch = 0.88f;
	else if (Has({ TEXT("tam") })) Pitch = 1.12f; else if (Has({ TEXT("nerys") })) Pitch = 1.14f; else if (Has({ TEXT("sela") })) Pitch = 1.07f; else if (Has({ TEXT("irma") })) Pitch = 0.92f; else if (Has({ TEXT("orwen") })) Pitch = 0.95f; else if (Has({ TEXT("???"), TEXT("gola"), TEXT("bocca") })) Pitch = 0.72f;
	else if (Has({ TEXT("oste"), TEXT("garin") })) Pitch = 0.96f; else if (Has({ TEXT("diario") })) Pitch = 0.93f; else if (!Sp.IsEmpty()) Pitch = 0.94f + (GetTypeHash(Sp) % 13) * 0.01f;
	const FString Nm = FString::Printf(TEXT("V_%08x_%s"), VoiceHash(Seg), bF ? TEXT("F") : TEXT("M"));
	/* (24 nov) la voce si legge in sottofondo e parte quando e pronta: prima ogni battuta nuova fermava il gioco */
	static int32 GVoceN = 0; const int32 MioN = ++GVoceN; TWeakObjectPtr<AGolaGameMode> Io(this);
	if (VoiceAC) VoiceAC->Stop();
	GolaCaricaDopo(TEXT("/Game/LaGola/Audio/Voci/") + Nm, [Io, MioN, Nm, Seg, Speaker, Pitch](UObject* MzO) {
		USoundBase* Snd = Cast<USoundBase>(MzO);
		if (!Snd) { static int32 Miss = 0; if (Miss++ < 20) UE_LOG(LogTemp, Log, TEXT("[Gola] voce mancante %s per \"%s\""), *Nm, *Seg.Left(50)); return; }
		if (!Io.IsValid() || MioN != GVoceN) return;   /* intanto e partita un altra battuta */
		if (Io->VoiceAC) Io->VoiceAC->Stop();
		Io->VoiceAC = UGameplayStatics::SpawnSound2D(Io.Get(), Snd, FGolaOpt::Get().Voci, Pitch, 0.f, nullptr, false, false);
		static int32 Said = 0; if (Said++ < 10) UE_LOG(LogTemp, Log, TEXT("[Gola] voce %s (%s, tono %.2f)"), *Nm, *Speaker, Pitch);
	});
}

void AGolaGameMode::NoteCombo(const FString& Boss, const FString& Combo) {
	if (Boss.IsEmpty() || Combo.IsEmpty()) return; FString& S = BestiaryCombos.FindOrAdd(Boss); TArray<FString> L; S.ParseIntoArray(L, TEXT(";"));
	if (!L.Contains(Combo)) { L.Add(Combo); S = FString::Join(L, TEXT(";")); if (L.Num() == 1) Msg(FString::Printf(TEXT("Combo annotata nel bestiario: %s (L)"), *Combo)); }
}
FString AGolaGameMode::BestiaryEntry(const FString& Name) const {
	const FString* Inf = BestiaryInfo.Find(Name); const int32* K = BestiaryKills.Find(Name); if (!Inf) return FString();
	FString FamS, Voice; if (!Inf->Split(TEXT("|"), &FamS, &Voice)) FamS = *Inf;
	const EGolaFam Fam = (EGolaFam)FMath::Clamp(FCString::Atoi(*FamS), 0, 5);
	static const TCHAR* FamN[] = { TEXT("Bestia"), TEXT("Non morto"), TEXT("Spirito"), TEXT("Demone"), TEXT("Drago"), TEXT("Errante") };
	static const TCHAR* Trick[] = { TEXT("Morde due volte: dopo il primo colpo resta pronto a schivare."), TEXT("Trattiene il colpo: il cerchio resta acceso più a lungo. Aspetta che cada, poi para."), TEXT("Scivola di lato prima di colpire: guarda dove riappare il cerchio."), TEXT("Finge: se il cerchio si spegne a metà, il colpo vero arriva subito dopo."), TEXT("Dopo il colpo pesante sbuffa un'onda: allontanati, non parare."), TEXT("Finge come i demoni, ma è stato uno di voi: conosce i tuoi tempi.") };
	FString Weak = FGolaWeaponDB::AffinityOf(Fam); if (Fam == EGolaFam::NonMorto || Fam == EGolaFam::Demone) Weak += TEXT(", Sacro"); if (Fam == EGolaFam::Errante || Fam == EGolaFam::Spirito) Weak += TEXT(", Vuoto");
	FString Out = FString::Printf(TEXT("%s — uccisi: %d.  %s  Debole a: %s (gemme alla fucina di Brannock)."), FamN[(int32)Fam], K ? *K : 0, Trick[(int32)Fam], *Weak);
	if (!Voice.IsEmpty()) Out += FString::Printf(TEXT("  L'hai sentito dire: «%s»"), *Voice);
	if (const FString* Co = BestiaryCombos.Find(Name)) Out += FString::Printf(TEXT("  Combo viste: %s. Finita la combo resta esausto: è lì che colpisci."), *Co->Replace(TEXT(";"), TEXT(" · ")));
	return Out;
}

// ---------------- ARENE DEI BOSS ----------------
FIntRect AGolaGameMode::ArenaRect() const { return FIntRect(MapN / 2 - 8, MapN - 18, MapN / 2 + 8, MapN - 2); }
// forma fissa per blocco (dx, dy dal centro, -8..7). Restano sempre libere la croce centrale (ingresso da ovest/est, trono e scale) e la colonna fino al cancello.
bool AGolaGameMode::ArenaFloor(int32 Blk, int32 dx, int32 dy) {
	const float R2 = (float)(dx * dx + dy * dy); const bool bCircle = R2 <= 7.5f * 7.5f;
	const bool bKeep = (dy == 0 && FMath::Abs(dx) <= 7) || (dx == 0 && dy >= -7 && dy <= 4);
	bool bIn = false, bHole = false;
	switch (Blk) {
	case 0:  bIn = bCircle; bHole = (FMath::Abs(dx) == 4 || FMath::Abs(dx) == 5) && (FMath::Abs(dy) == 4 || FMath::Abs(dy) == 5); break;   // Cripte del Sale: fossa rotonda, 4 pilastri d'ossa per ripararsi dai proiettili
	case 1:  bIn = bCircle; bHole = R2 <= 2.6f * 2.6f; break;                                                                  // Bosco Rovesciato: anello attorno all'albero capovolto
	case 2:  bIn = FMath::Abs(dx) <= 3 || FMath::Abs(dy) <= 3; break;                                                       // Lago delle Campane: croce di passerelle, angoli d'acqua
	case 3:  bIn = FMath::Abs(dx) <= 7 && FMath::Abs(dy) <= 7; bHole = (dx == dy || dx == -dy) && FMath::Abs(dx) >= 2 && FMath::Abs(dx) <= 6; break;   // Caldera: quadrato spaccato da una X di lava
	case 4:  bIn = FMath::Abs(dx) <= 4; bHole = FMath::Abs(dx) == 3 && (dy == -5 || dy == -1 || dy == 3); break;               // Mare Pensile: corridoio-nave con colonne
	case 5:  { bIn = bCircle; const float Ang = FMath::RadiansToDegrees(FMath::Atan2((float)dy, (float)dx)); const float Off = FMath::Fmod(Ang + 360.f + 22.5f, 45.f); bHole = R2 >= 4.5f * 4.5f && R2 <= 5.5f * 5.5f && Off > 15.f && Off < 30.f; break; }   // Selva di Pietra: cerchio di 8 statue
	default: bIn = bCircle; break;                                                                                             // Sole Nero e oltre: cerchio aperto, niente ripari
	}
	return bIn && (!bHole || bKeep);
}

void AGolaGameMode::LuciTick(float Dt, AGolaCharacter* P) {
	LuciT -= Dt; if (LuciT > 0.f || !P) return; LuciT = 0.3f;
	FiltroSoglia(P);
	if (CurrentFloor > 0 && !InInterior() && ZoneMap.Num() == MapN * MapN) {   // AREA in cui sei (stile Monster Hunter)
		const int32 x = FMath::RoundToInt(P->GetActorLocation().X / Tile) + MapN / 2, y = FMath::RandRange(0, 0) + FMath::RoundToInt(P->GetActorLocation().Y / Tile) + MapN / 2;
		const int32 Z = (x >= 0 && y >= 0 && x < MapN && y < MapN) ? ZoneMap[y * MapN + x] : 0;
		static int32 MzPianoDetto = 0; extern FString GolaPianoAutoreNome(int32);   /* (17 dic) al primo passo su un piano di Simone compare il suo nome */
		if (Z > 0 && CurrentFloor != MzPianoDetto) { MzPianoDetto = CurrentFloor; const FString MzNome = GolaPianoAutoreNome(CurrentFloor); if (!MzNome.IsEmpty()) { ZonaAttuale = Z; Msg(FString::Printf(TEXT("PIANO %d — %s"), CurrentFloor, *MzNome)); } }
		if (Z > 0 && Z != ZonaAttuale) { ZonaAttuale = Z; Msg(FString::Printf(TEXT("AREA %d — %s"), Z, *NomeZona(Z))); } }
	const FVector PL = P->GetActorLocation(); const FVector Fw = FRotator(0, P->GetControlRotation().Yaw, 0).Vector();
	// (12 nov, ottimizzazione) le OMBRE delle luci puntiformi costano moltissimo: in città 63 luci su 77 le proiettavano (scheda video a 25 ms).
	// Ora l'ombra ce l'hanno solo le 3 luci più vicine entro 15 m (con un margine, così non lampeggiano); le altre illuminano senza ombra.
	{ TArray<TPair<float, UPointLightComponent*>> Vicine; const UWorld* Wl = GetWorld();
	  auto& MzSpente = GolaLuciSpentePerDistanza();   /* (14 nov) luci oltre 50 m spente da qui (e riaccese solo da qui): l illuminazione costava 7 ms */
	  for (TObjectIterator<UPointLightComponent> It; It; ++It) { UPointLightComponent* C = *It; if (!IsValid(C) || C->GetWorld() != Wl || !C->IsRegistered() || !IsValid(C->GetOwner())) continue;
		{ const float MzD2 = FVector::DistSquared(C->GetComponentLocation(), PL); const float MzR = C->AttenuationRadius + 3500.f; const bool bLontana = MzD2 > MzR * MzR;
		  if (bLontana && C->IsVisible()) { C->SetVisibility(false); MzSpente.Add(C); } else if (!bLontana && MzSpente.Contains(C)) { C->SetVisibility(true); MzSpente.Remove(C); } }
		const float D2 = FVector::DistSquared(C->GetComponentLocation(), PL); const float Lim = C->CastShadows ? 1700.f : 1500.f;
		if (D2 < Lim * Lim && C->IsVisible()) Vicine.Add({ D2, C }); else if (C->CastShadows) C->SetCastShadows(false); }
	  Vicine.Sort([](const TPair<float, UPointLightComponent*>& X, const TPair<float, UPointLightComponent*>& Y) { return X.Key < Y.Key; });
	  for (int32 i = 0; i < Vicine.Num(); i++) { const bool bOmbra = i < ((CurrentFloor > 0 && GolaCieloAperto(CurrentFloor)) ? 1 : 3) && !Vicine[i].Value->GetOwner()->IsA(APawn::StaticClass());   /* (14 nov) cielo aperto: 1 sola luce con ombra (c e il sole); mai ombre dalla luce del giocatore */ if (Vicine[i].Value->CastShadows != bOmbra) { Vicine[i].Value->SetCastShadows(bOmbra); Vicine[i].Value->ContactShadowLength = bOmbra ? 0.05f : 0.f; Vicine[i].Value->MarkRenderStateDirty(); } }   /* (13 nov) contact shadow sulle 3 luci con ombra: oggetti e piedi appoggiati davvero */ }
	for (const TWeakObjectPtr<APointLight>& W : FloorLights) if (APointLight* L = W.Get()) { if (!IsValid(L->PointLightComponent) || L->GetWorld() != GetWorld()) continue; const FVector D = L->GetActorLocation() - PL; const float Dd = D.Size2D();
		const bool bOn = Dd < (L->PointLightComponent->IsVisible() ? 4800.f : 4200.f);   /* (12 nov) solo la distanza, con un margine: girando la camera le luci non saltano più */ (void)Fw;
		if (L->PointLightComponent->IsVisible() != bOn) L->PointLightComponent->SetVisibility(bOn);
		if (bOn && Dd < 3500.f && L->Tags.Contains(TEXT("torcia")))
		{
			// Una sola estrazione come prima. La fiamma oscilla sempre intorno al valore originale.
			const float MzFiamma = L->Tags.Contains(TEXT("LumeCenere"))
				? GolaCandeleCenere * FMath::FRandRange(0.90f, 1.10f) : FMath::FRandRange(2700.f, 3900.f);
			L->PointLightComponent->SetIntensity(MzFiamma);
		}
	}
}

void AGolaGameMode::FiltroSoglia(AGolaCharacter* P) {
	if (!P) return;
	// strade di Soglia: grigie (le fogne no). Dentro case e negozi i colori restano. Col karma negativo i colori restano SOLO nei posti loschi (Velluto, bisca, mercato nero, covo, fumeria, pegni).
	static const TSet<FString> Loschi = { TEXT("piacere"), TEXT("bisca"), TEXT("mercatonero"), TEXT("covo"), TEXT("fumeria"), TEXT("pegni") };
	bool bLosco = InInterior() && Loschi.Contains(InteriorKind);
	if (!InInterior()) if (const FVector* Mn = CityDoors.Find(TEXT("mercatonero"))) bLosco = FVector::Dist2D(*Mn, P->GetActorLocation()) < 1100.f;   // il mercato nero è all'aperto
	const bool bGrigia = CurrentFloor == 0 && InteriorKind != TEXT("fogne") && (World.Onore < 0.f ? !bLosco : !InInterior());   // le fogne hanno sempre i colori normali
	static bool bCaricato = false; if (!bCaricato) { bCaricato = true; PPSoglia = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/PP/M_PP_Soglia.M_PP_Soglia"));
		if (PPSoglia) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(PPSoglia, this); D->SetScalarParameterValue("Grigio", 0.5f); PPSoglia = D; } }   // il Grigiore a metà: l'atmosfera resta, ma pietra, legno ed erba si vedono
	if (bGrigia != bSogliaGrigia) { bSogliaGrigia = bGrigia;
		for (TActorIterator<APostProcessVolume> It(GetWorld()); It; ++It) { FPostProcessSettings& S = It->Settings;
			if (PPSoglia) { S.WeightedBlendables.Array.RemoveAll([this](const FWeightedBlendable& B) { return B.Object == PPSoglia; }); if (bGrigia) S.WeightedBlendables.Array.Add(FWeightedBlendable(1.f, PPSoglia)); }
			else { S.bOverride_ColorSaturation = true; S.ColorSaturation = bGrigia ? FVector4(0.08f, 0.08f, 0.08f, 1.f) : FVector4(0.9f, 0.9f, 0.9f, 1.f); } } }   // senza il materiale: tutto grigio, anche tu
	// il protagonista resta a colori (stencil 1) finché il karma non è negativo
	const bool bColori = World.Onore >= 0.f; const int32 Sv = bColori ? 1 : 0;
	TArray<UPrimitiveComponent*> Comps; P->GetComponents<UPrimitiveComponent>(Comps);
	for (UPrimitiveComponent* C : Comps) if (C && (C->IsA<USkeletalMeshComponent>() || C->IsA<UStaticMeshComponent>())) { if (!C->bRenderCustomDepth || C->CustomDepthStencilValue != Sv) { C->SetRenderCustomDepth(Sv > 0); C->SetCustomDepthStencilValue(Sv); } }
}

FString AGolaGameMode::NomeZona(int32 Z) const {
	if (Z == 1) return TEXT("l'accampamento");
	static const TCHAR* Luogo[] = { TEXT("la Radura"), TEXT("il Pozzo"), TEXT("la Cattedrale"), TEXT("il Guado"), TEXT("la Spaccatura"), TEXT("la Conca"), TEXT("il Colonnato"), TEXT("la Gola Stretta"), TEXT("il Salone"), TEXT("la Piana"), TEXT("la Grotta"), TEXT("il Catino"), TEXT("la Terrazza"), TEXT("il Nido") };
	static const TCHAR* Di[] = { TEXT("dei Sussurri"), TEXT("delle Ossa"), TEXT("del Sale Nero"), TEXT("degli Annegati"), TEXT("delle Radici"), TEXT("dei Denti"), TEXT("della Brina"), TEXT("delle Campane"), TEXT("del Vuoto"), TEXT("dei Pellegrini"), TEXT("delle Lanterne"), TEXT("del Respiro") };
	const uint32 H = GetTypeHash(CurrentFloor * 131 + Z * 17); return FString::Printf(TEXT("%s %s"), Luogo[H % UE_ARRAY_COUNT(Luogo)], Di[(H / 13) % UE_ARRAY_COUNT(Di)]);
}

// ============================================================================
//  MAPPA DEL PIANO e ORME DEL PORTATORE (richiesta di Brendon, 8 nov): nel piano si trova una mappa che mostra tutto
//  (punti, padroni, casse) e un indizio su dove sta chi ha la chiave. Così non serve uccidere mille mostri per passare.
// ============================================================================
void AGolaGameMode::PianoMappaEIndizi() {
	if (CurrentFloor <= 0 || CurrentFloor == 69 || ZoneRects.Num() < 3) return;
	auto Posa = [&](int32 Zona, const TCHAR* Kind, const TCHAR* Lab, FLinearColor C, FVector Sc) {
		const FIntRect& R = ZoneRects[Zona]; FIntPoint T = R.Min + (R.Max - R.Min) / 2;
		for (int32 t = 0; t < 40 && !Walk(T); t++) T = FIntPoint(FMath::RandRange(R.Min.X, R.Max.X - 1), FMath::RandRange(R.Min.Y, R.Max.Y - 1)); if (!Walk(T)) return;
		Prop(CylMesh, TileToWorld(T, 45.f), FVector(0.45f, 0.45f, 0.9f), FLinearColor(0.35f, 0.32f, 0.28f));   // il piedistallo
		if (AActor* X = Prop(CubeMesh, TileToWorld(T, 100.f), Sc, C, false)) {
			if (CurrentFloor <= 10 && FCString::Strcmp(Kind, TEXT("mappa_piano")) == 0)
				GolaRivestiOggettoCripte(X, TEXT("Mappa"), 50.0, FVector::ZeroVector, 0.0);
			X->Tags.Add("fluttuante");
			Interactables.Add({ X, Kind, Lab });
		}
		if (APointLight* L = GetWorld()->SpawnActor<APointLight>(TileToWorld(T, 160.f), FRotator::ZeroRotator)) { L->PointLightComponent->SetIntensity(1200.f); L->PointLightComponent->SetLightColor(C); L->PointLightComponent->SetAttenuationRadius(500.f); FloorActors.Add(L); } };
	const int32 Za = FMath::RandRange(2, ZoneRects.Num() - 1); int32 Zb = FMath::RandRange(1, ZoneRects.Num() - 1); if (Zb == Za) Zb = Za > 1 ? Za - 1 : Za + 1; Zb = FMath::Clamp(Zb, 1, ZoneRects.Num() - 1);
	Posa(Za, TEXT("mappa_piano"), TEXT("Mappa del piano — Prendi (mostra tutto: scale, padrone, casse)"), FLinearColor(0.85f, 0.75f, 0.5f), FVector(0.5f, 0.35f, 0.04f));
	Posa(Zb, TEXT("indizio_chiave"), TEXT("Orme fresche e un campanello rotto — Esamina (chi ha la chiave?)"), FLinearColor(1.f, 0.8f, 0.25f), FVector(0.18f, 0.18f, 0.18f));
}
// lastra (o soffitto) su tutto il piano tranne il quadrato del baratro: 4 strisce attorno al buco (o una lastra intera se non c'è il baratro)
TArray<AActor*> AGolaGameMode::LastraConBuco(float Z, float SzZ, FLinearColor C, bool bCollisione, bool bBaratro, bool bNicchie) {
	const float Mezzo = MapN * Tile * 0.5f + 1000.f;
	// si parte dalla lastra intera e si sottraggono i buchi (il quadrato del baratro, la casella della scala d'uscita): ogni buco spezza i rettangoli in al più 4
	TArray<FBox2D> Pezzi; Pezzi.Add(FBox2D(FVector2D(-Mezzo, -Mezzo), FVector2D(Mezzo, Mezzo)));
	TArray<FBox2D> Buchi;
	if (bBaratro && PitR > 0) { const FVector Cw = TileToWorld(PitC); const float H = (PitR + 0.5f) * Tile; Buchi.Add(FBox2D(FVector2D(Cw.X - H, Cw.Y - H), FVector2D(Cw.X + H, Cw.Y + H))); }
	if (bBaratro) for (const FBox2D& Bv : BuchiVuoto) { const FVector A = TileToWorld(FIntPoint(Bv.Min.X, Bv.Min.Y)) - FVector(Tile * 0.5f, Tile * 0.5f, 0), B = TileToWorld(FIntPoint(Bv.Max.X, Bv.Max.Y)) - FVector(Tile * 0.5f, Tile * 0.5f, 0);
		Buchi.Add(FBox2D(FVector2D(A.X, A.Y), FVector2D(B.X, B.Y))); }   // gli affacci: lì sotto c'è il vuoto
	if (bNicchie && NicchiaUscita.X >= 0) { const FVector Nw = TileToWorld(NicchiaUscita); const float H = Tile * 0.5f; Buchi.Add(FBox2D(FVector2D(Nw.X - H, Nw.Y - H), FVector2D(Nw.X + H, Nw.Y + H))); }
	for (const FBox2D& Bu : Buchi) { TArray<FBox2D> Nuovi;
		for (const FBox2D& Pz : Pezzi) {
			if (Bu.Min.X >= Pz.Max.X || Bu.Max.X <= Pz.Min.X || Bu.Min.Y >= Pz.Max.Y || Bu.Max.Y <= Pz.Min.Y) { Nuovi.Add(Pz); continue; }
			const float Iy0 = FMath::Max(Pz.Min.Y, Bu.Min.Y), Iy1 = FMath::Min(Pz.Max.Y, Bu.Max.Y);
			Nuovi.Add(FBox2D(Pz.Min, FVector2D(Pz.Max.X, Iy0)));                                   // sotto il buco
			Nuovi.Add(FBox2D(FVector2D(Pz.Min.X, Iy1), Pz.Max));                                   // sopra
			Nuovi.Add(FBox2D(FVector2D(Pz.Min.X, Iy0), FVector2D(FMath::Max(Pz.Min.X, Bu.Min.X), Iy1)));   // a sinistra
			Nuovi.Add(FBox2D(FVector2D(FMath::Min(Pz.Max.X, Bu.Max.X), Iy0), FVector2D(Pz.Max.X, Iy1)));   // a destra
		}
		Pezzi = MoveTemp(Nuovi); }
	TArray<AActor*> Out;
	for (const FBox2D& Pz : Pezzi) { if (Pz.Max.X - Pz.Min.X < 1.f || Pz.Max.Y - Pz.Min.Y < 1.f) continue;
		if (AActor* A = Prop(CubeMesh, FVector((Pz.Min.X + Pz.Max.X) * 0.5f, (Pz.Min.Y + Pz.Max.Y) * 0.5f, Z), FVector((Pz.Max.X - Pz.Min.X) / 100.f, (Pz.Max.Y - Pz.Min.Y) / 100.f, SzZ), C, bCollisione)) Out.Add(A); }
	return Out;
}
// RINFORZI: l'ultimo rimasto, scappato, torna con dei compagni (la prima volta sola: i nuovi non richiamano)
void AGolaGameMode::ChiamaRinforzi(AGolaFoe* Chi) {
	if (!Chi || Chi->bDead || CurrentFloor <= 0) { UE_LOG(LogTemp, Warning, TEXT("[RINFORZI] niente: chi %d morto %d piano %d"), Chi != nullptr, Chi ? Chi->bDead : 0, CurrentFloor); return; }
	if (RinforziPiano == CurrentFloor) { Chi->Indole = 0; Chi->Aware = EGolaAware::Allerta; return; }   // una sola chiamata per piano: niente rinforzi a oltranza
	RinforziPiano = CurrentFloor;
	const int32 N = FMath::RandRange(3, 5); int32 Fatti = 0;
	for (int32 k = 0; k < N; k++) { const FVector At = Chi->GetActorLocation() + FRotator(0, k * 360.f / N, 0).Vector() * 260.f + FVector(0, 0, 60);
		AGolaFoe* F = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(At), nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn); if (!F) continue;
		F->Init(Chi->Def, CurrentFloor, false); F->bRinforziFatti = true; F->Indole = 0; F->Aware = EGolaAware::Allerta; F->FinishSpawning(FTransform(At)); FloorActors.Add(F); Fatti++; }
	Chi->Indole = 0; Chi->Aware = EGolaAware::Allerta; UE_LOG(LogTemp, Warning, TEXT("[RINFORZI] %s ne chiama %d, arrivati %d"), *Chi->Def.Name, N, Fatti);
	if (Fatti > 0) Msg(FString::Printf(TEXT("%s è tornato. E non è solo."), *Chi->Def.Name));
}
// FINE DEL PIANO (Brendon, 8 nov): aperta la porta (o legata la corda sul baratro), davanti a te cade una corda di risalita: proseguire o tornare su
void AGolaGameMode::PortaApertaECorda() {
	bPortaAperta = true;
	APawn* Pp = UGameplayStatics::GetPlayerPawn(this, 0);
	if (CurrentFloor > 1 && CurrentFloor < BoccaStart && Pp) {   // al piano 1 la Pietra del Ritorno è già all'arrivo
		const FVector Davanti = Pp->GetActorLocation() + Pp->GetActorForwardVector() * 160.f; FIntPoint T(FMath::RoundToInt(Davanti.X / Tile) + MapN / 2, FMath::RoundToInt(Davanti.Y / Tile) + MapN / 2);
		if (!Walk(T)) T = FIntPoint(FMath::RoundToInt(Pp->GetActorLocation().X / Tile) + MapN / 2, FMath::RoundToInt(Pp->GetActorLocation().Y / Tile) + MapN / 2);
		if (CordaSuAttore.IsValid()) Msg(TEXT("La via è aperta. La corda di risalita è ancora giù, dove l'hai vista: scendi o torna su."));
		else { CordaSu = T; CordaSuCala(); }
	}
	Msg(bScendiCorda ? TEXT("La corda è legata al palo e scende nel buio. Interagisci di nuovo per calarti al piano dopo.") : TEXT("La porta è aperta. Interagisci di nuovo per scendere, oppure prendi la corda di risalita per tornare su."));
}
// LA CORDA DI RISALITA: ogni tanto la Gilda cala dall'alto una corda per i Discensori che vogliono tornare su. Va cercata.
void AGolaGameMode::CordaSuCala() {
	if (CordaSu.X < 0 || CordaSuAttore.IsValid()) return;
	// Mantieni la corda raggiungibile senza sovrapporre il suo bersaglio alla scala.
    const auto MzLibera = [this](const FVector& Punto)
    {
        for (const FInteractable& I : Interactables)
            if (IsValid(I.Actor) && !I.Actor->IsHidden() && FVector::Dist2D(I.Actor->GetActorLocation(), Punto) < 150.)
                return false;
        return true;
    };
    FVector B = TileToWorld(CordaSu, 0.f);
    if (!MzLibera(B))
    {
        const FIntPoint MzVicini[] = { {1,0}, {-1,0}, {0,1}, {0,-1} };
        for (const FIntPoint MzD : MzVicini)
        {
            const FIntPoint MzC = CordaSu + MzD;
            if (!Walk(MzC) || IsVoid(MzC)) continue;
            const FVector MzProposta = TileToWorld(MzC);
            if (!MzLibera(MzProposta)) continue;
            CordaSu = MzC;
            B = MzProposta;
            break;
        }
        if (!MzLibera(B))
        {
            for (const FIntPoint MzD : MzVicini)
            {
                const FVector MzProposta = B + FVector(MzD.X, MzD.Y, 0.) * (Tile * .39);
                if (!MzLibera(MzProposta) || !IsWalkableWorld(MzProposta)) continue;
                B = MzProposta;
                B.Z = GolaRilievoQuota(B.X, B.Y);
                break;
            }
        }
        if (!MzLibera(B)) UE_LOG(LogTemp, Warning, TEXT("[CORDA] spazio ridotto presso la scala"));
    }
     const FLinearColor Canapa(0.62f, 0.52f, 0.34f);
	AActor* Co = Prop(CylMesh, B + FVector(0, 0, 900.f), FVector(0.06f, 0.06f, 18.f), Canapa, false);   // dal buio di sopra fino a terra
	Prop(CylMesh, B + FVector(0, 0, 8.f), FVector(0.5f, 0.5f, 0.16f), Canapa * 0.85f, false);   // l'avanzo arrotolato a terra
	Prop(CubeMesh, B + FVector(0, 0, 130.f), FVector(0.5f, 0.08f, 0.08f), FLinearColor(0.3f, 0.2f, 0.1f), false);   // il bastone per il piede
	if (APointLight* Pl = GetWorld()->SpawnActor<APointLight>(B + FVector(0, 0, 220.f), FRotator::ZeroRotator)) { Pl->PointLightComponent->SetIntensity(2500.f); Pl->PointLightComponent->SetAttenuationRadius(900.f); Pl->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.85f, 0.6f)); Pl->PointLightComponent->SetCastShadows(false); FloorActors.Add(Pl); }
	AActor* Seg = Prop(CubeMesh, B + FVector(0, 0, 60.f), FVector(0.6f, 0.6f, 1.2f), Canapa, false); if (Seg) if (UStaticMeshComponent* Sc = Seg->FindComponentByClass<UStaticMeshComponent>()) Sc->SetVisibility(false);
	Interactables.Add({Seg, TEXT("stairs_up"), FString::Printf(TEXT("Corda di risalita — Risali al piano %d"), CurrentFloor - 1)});
	CordaSuAttore = Co ? Co : Seg; GolaSfx2D(this, TEXT("Porta"), 0.6f, 0.5f);
	Msg(TEXT("Lontano, uno strappo di corda: la Gilda ha calato una corda di risalita. Se vuoi tornare su, trovala."));
}
// una casella calpestabile vicino a Pref che tocca la roccia (non il vuoto) su un lato. Con bNicchia la roccia dietro deve poter
// ospitare un buco largo una casella: roccia anche ai suoi due fianchi e in fondo (così la scala scende dentro la parete)
FIntPoint AGolaGameMode::CasellaAlMuro(FIntPoint Pref, int32 Raggio, bool bNicchia, FIntPoint& OutDir) const {
	static const FIntPoint D4[4] = { FIntPoint(1, 0), FIntPoint(-1, 0), FIntPoint(0, 1), FIntPoint(0, -1) };
	auto Roccia = [&](FIntPoint Q) { return Q.X > 0 && Q.Y > 0 && Q.X < MapN - 1 && Q.Y < MapN - 1 && Map[Q.Y * MapN + Q.X] == 0 && !IsVoid(Q); };
	FIntPoint Best(-1, -1); int32 BestD = MAX_int32;
	for (int32 dy = -Raggio; dy <= Raggio; dy++) for (int32 dx = -Raggio; dx <= Raggio; dx++) { const FIntPoint T = Pref + FIntPoint(dx, dy); if (!Walk(T)) continue;
		const int32 Dd = dx * dx + dy * dy; if (Dd >= BestD) continue;
		for (const FIntPoint& D : D4) { const FIntPoint N = T + D, P(-D.Y, D.X);
			if (!Roccia(N) || !Walk(T - D)) continue;   // davanti alla porta ci si deve poter stare
			if (bNicchia && (!Roccia(N + D) || !Roccia(N + P) || !Roccia(N - P))) continue;
			if (!Walk(T + P) && !Walk(T - P)) continue;   // non in fondo a un budello largo una casella
			Best = T; BestD = Dd; OutDir = D; break; } }
	return Best;
}
// IL BUCO NELLA ROCCIA: la scala scende dentro la parete, nel buio; attorno, la bocca della grotta ha l'aspetto del bioma
void AGolaGameMode::CostruisciNicchia(int32 F, FLinearColor Wall) {
	if (NicchiaUscita.X < 0) return;
	const FIntPoint D = NicchiaDir, P(-D.Y, D.X);
	const FVector Nw = TileToWorld(NicchiaUscita, 0.f), Dv(D.X, D.Y, 0), Pv(P.X, P.Y, 0);
	const FVector Faccia = Nw - Dv * Tile * 0.5f;   // il filo della parete, dove si apre il buco
	const float Yaw = FMath::RadiansToDegrees(FMath::Atan2((float)D.Y, (float)D.X));
	const FLinearColor Scuro = Wall * 0.35f;
	auto Box = [&](const FVector& L, const FVector& HalfAlong /* lungo D, lungo P, alto */, FLinearColor Cc, bool bColl) {
		AActor* A = Prop(CubeMesh, L, FVector(HalfAlong.X * 2.f / 100.f, HalfAlong.Y * 2.f / 100.f, HalfAlong.Z * 2.f / 100.f), Cc, bColl);
		if (A) A->SetActorRotation(FRotator(0.f, Yaw, 0.f)); return A; };
	// fianchi e fondo del pozzo della scala: scendono ben sotto il pavimento (lì non c'è lastra)
	Box(Nw + Pv * (Tile * 0.5f + 20.f) + FVector(0, 0, 60.f), FVector(Tile * 0.5f, 20.f, 480.f), Wall, true);
	Box(Nw - Pv * (Tile * 0.5f + 20.f) + FVector(0, 0, 60.f), FVector(Tile * 0.5f, 20.f, 480.f), Wall, true);
	Box(Nw + Dv * (Tile * 0.5f + 20.f) + FVector(0, 0, 60.f), FVector(20.f, Tile * 0.5f + 40.f, 480.f), FLinearColor(0.01f, 0.01f, 0.012f), true);
	Box(Nw + FVector(0, 0, -440.f), FVector(Tile * 0.5f + 40.f, Tile * 0.5f + 40.f, 20.f), FLinearColor(0.005f, 0.005f, 0.006f), true);   // il fondo, nero
	// gli scalini: se c'è il pezzo di Blender (arco + scala) lo mette Arch(); altrimenti scalini di pietra
	if (!LoadObject<UStaticMesh>(nullptr, TEXT("/Game/LaGola/Env/SM_Scale_Uscita.SM_Scale_Uscita"))) for (int32 k = 0; k < 9; k++) {
		const float Av = -Tile * 0.5f + 14.f + k * 28.f, Zs = -18.f - k * 34.f;
		Box(Nw + Dv * Av + FVector(0, 0, Zs), FVector(14.f, Tile * 0.5f - 6.f, 17.f), FMath::Lerp(Wall * 0.8f, FLinearColor(0.01f, 0.01f, 0.01f), k / 8.f), false); }
	// il passaggio è chiuso da una collisione invisibile: si scende solo con la chiave (la porta), non ci si butta
	if (AActor* Blk = Box(Faccia + Dv * 30.f + FVector(0, 0, 180.f), FVector(20.f, Tile * 0.5f, 240.f), Wall, true))
		if (UStaticMeshComponent* Bc = Blk->FindComponentByClass<UStaticMeshComponent>()) { Bc->SetVisibility(false); Bc->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore); }
	// architrave sopra il buco (la roccia sopra l'apertura)
	Box(Faccia + Dv * 40.f + FVector(0, 0, 360.f), FVector(40.f, Tile * 0.5f + 30.f, 60.f), Wall * 0.85f, false);
	// luce fioca che sale dal fondo, del colore del bioma
	const int32 Blk10 = FMath::Clamp((F - 1) / 10, 0, 9);
	static const FLinearColor LuceB[10] = { FLinearColor(1.f, 0.85f, 0.6f), FLinearColor(0.5f, 1.f, 0.4f), FLinearColor(0.3f, 0.6f, 1.f), FLinearColor(1.f, 0.35f, 0.1f), FLinearColor(0.2f, 0.5f, 1.f),
		FLinearColor(0.6f, 0.9f, 0.5f), FLinearColor(1.f, 1.f, 0.9f), FLinearColor(0.8f, 0.75f, 0.7f), FLinearColor(1.f, 0.25f, 0.2f), FLinearColor(0.8f, 0.2f, 0.4f) };
	if (APointLight* Pl = GetWorld()->SpawnActor<APointLight>(Nw + Dv * 60.f + FVector(0, 0, -250.f), FRotator::ZeroRotator)) {
		Pl->PointLightComponent->SetIntensity(2500.f); Pl->PointLightComponent->SetAttenuationRadius(700.f); Pl->PointLightComponent->SetLightColor(LuceB[Blk10]); Pl->PointLightComponent->SetCastShadows(false); FloorActors.Add(Pl); }
	// LA BOCCA DELLA GROTTA, diversa per bioma: massi attorno all'apertura + il dettaglio del luogo
	FRandomStream Rs(F * 7919 + NicchiaUscita.X * 31 + NicchiaUscita.Y);
	for (int32 k = 0; k < 9; k++) { const float A = PI * (k / 8.f); const FVector Off = Pv * FMath::Cos(A) * (Tile * 0.55f) + FVector(0, 0, FMath::Sin(A) * 330.f + 10.f);
		AActor* M = nullptr; { static const TCHAR* MzBocca[] = { TEXT("SM_Rockfall01A"), TEXT("SM_Rockfall01C"), TEXT("SM_Rockfall02A"), TEXT("SM_Rockfall03A") }; const TCHAR* MzBn = MzBocca[k % 4];
			UStaticMesh* MzRm = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/BillemotdonggulLavaTubePack/Mesh/%s.%s"), MzBn, MzBn), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (MzRm) { if (AStaticMeshActor* MzA = GetWorld()->SpawnActor<AStaticMeshActor>(Faccia - Dv * 25.f + Off, FRotator::ZeroRotator)) { MzA->SetMobility(EComponentMobility::Movable); MzA->GetStaticMeshComponent()->SetStaticMesh(MzRm);
				MzA->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); const float MzR = FMath::Max(1.f, MzRm->GetBounds().SphereRadius); MzA->SetActorScale3D(FVector(Rs.FRandRange(60.f, 95.f) / MzR)); FloorActors.Add(MzA); M = MzA; } }
			else M = Prop(SphereMesh, Faccia - Dv * 25.f + Off, FVector(Rs.FRandRange(0.7f, 1.2f), Rs.FRandRange(0.6f, 1.f), Rs.FRandRange(0.7f, 1.3f)), Wall * Rs.FRandRange(0.25f, 0.4f), false); }   /* (13 nov) massi veri: le sfere color parete sembravano palle bianche attorno alla porta */
		if (M) M->SetActorRotation(FRotator(Rs.FRandRange(-30.f, 30.f), Rs.FRandRange(0.f, 360.f), 0.f)); }
	auto Dettaglio = [&](UStaticMesh* Ms, const FVector& Off, const FVector& Sc, FLinearColor Cc, const FRotator& R) { if (AActor* A = Prop(Ms, Faccia - Dv * 40.f + Off, Sc, Cc, false)) A->SetActorRotation(R); };
	for (int32 k = 0; k < 7; k++) { const float S = Rs.FRandRange(-1.f, 1.f); const FVector Lato = Pv * S * Tile * 0.6f; const float Zr = Rs.FRandRange(0.f, 300.f);
		switch (Blk10) {
		case 0: Dettaglio(CubeMesh, Lato + FVector(0, 0, Zr), FVector(0.25f, 0.25f, Rs.FRandRange(0.6f, 1.2f)), FLinearColor(0.5f, 0.5f, 0.47f), FRotator(Rs.FRandRange(-35.f, 35.f), Rs.FRandRange(0.f, 90.f), Rs.FRandRange(-35.f, 35.f))); break;   // cristalli di sale
		case 1: Dettaglio(CylMesh, Lato + FVector(0, 0, 330.f - Rs.FRandRange(0.f, 120.f)), FVector(0.08f, 0.08f, Rs.FRandRange(1.f, 2.2f)), FLinearColor(0.12f, 0.08f, 0.04f), FRotator(Rs.FRandRange(-20.f, 20.f), 0.f, Rs.FRandRange(-20.f, 20.f))); break;   // radici che pendono
		case 2: Dettaglio(SphereMesh, Lato + FVector(0, 0, Zr * 0.4f), FVector(0.3f, 0.3f, 0.08f), FLinearColor(0.05f, 0.12f, 0.16f), FRotator::ZeroRotator); break;   // pozze d'acqua scura
		case 3: Dettaglio(CubeMesh, Lato + FVector(0, 0, Zr), FVector(0.18f, 0.18f, Rs.FRandRange(0.8f, 1.6f)), FLinearColor(0.85f, 0.92f, 1.f), FRotator(Rs.FRandRange(-25.f, 25.f), Rs.FRandRange(0.f, 90.f), Rs.FRandRange(-25.f, 25.f))); break;   // schegge di ghiaccio bianco
		case 4: Dettaglio(SphereMesh, Lato + FVector(0, 0, Zr), FVector(0.25f, 0.18f, 0.35f), FLinearColor(0.75f, 0.35f, 0.3f), FRotator::ZeroRotator); break;   // coralli del mare pensile
		case 5: Dettaglio(CubeMesh, Lato + FVector(0, 0, 330.f), FVector(0.2f, 0.2f, Rs.FRandRange(0.6f, 1.1f)), Wall * 0.7f, FRotator(180.f, 0.f, 0.f)); break;   // denti di pietra viva
		case 6: Dettaglio(CubeMesh, Lato + FVector(0, 0, Zr), FVector(0.3f, 0.06f, 0.5f), FLinearColor(0.02f, 0.02f, 0.025f), FRotator(Rs.FRandRange(-40.f, 40.f), Yaw, 0.f)); break;   // ossidiana nera
		case 7: Dettaglio(CylMesh, Lato + FVector(0, 0, Zr), FVector(0.4f, 0.4f, 0.04f), FLinearColor(0.45f, 0.42f, 0.38f), FRotator(90.f, Yaw, 0.f)); break;   // ingranaggi di cenere
		case 8: Dettaglio(CylMesh, Lato + FVector(0, 0, Zr), FVector(0.12f, 0.12f, 1.4f), FLinearColor(0.85f, 0.75f, 0.65f), FRotator(0.f, Yaw, 70.f)); break;   // costole del ventre
		default: Dettaglio(CubeMesh, Lato + FVector(0, 0, 330.f), FVector(0.2f, 0.2f, 0.6f), FLinearColor(0.85f, 0.8f, 0.65f), FRotator(180.f, 0.f, 0.f)); break;   // denti
		} }
}
