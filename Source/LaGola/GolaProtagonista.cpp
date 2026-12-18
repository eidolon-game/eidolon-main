// (24 nov) IL PROTAGONISTA NUOVO (Brendon: "sistema solo il protagonista"). Corpo, capelli, barbe, sopracciglia e vestiti di MakeHuman (CC0) sullo stesso
// scheletro di SK_Gola_Corpo: valgono tutte le animazioni di prima. Pelli e occhi fotografici, 97 morph. Pezzi in /Game/LaGola/Protagonista
// (Tools/Blender/protagonista_esporta.py -> Content/Python/gola_pg_import.py). gola.Protagonista 0 = corpo vecchio.
#include "GolaCharacter.h"
#include "GolaAppearance.h"
#include "GolaGear.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "HAL/IConsoleManager.h"

static int32 GpgV = 1; static FAutoConsoleVariableRef GpgCv(TEXT("gola.Protagonista"), GpgV, TEXT("1 = corpo nuovo del protagonista (MakeHuman fotografico), 0 = corpo vecchio"));
static TMap<TWeakObjectPtr<AGolaCharacter>, TMap<FName, TWeakObjectPtr<USkeletalMeshComponent>>> GpgPezzi;
static bool GpgAttivo = false;
bool GolaPgAttivo() { return GpgAttivo; }
USkeletalMesh* GolaPgCorpo()   /* nullptr = non ancora importato o spento */
{
	USkeletalMesh* M = GpgV ? LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/LaGola/Protagonista/SK_PG_Corpo.SK_PG_Corpo"), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr; GpgAttivo = M != nullptr; return M;
}
void GolaPgPezziDi(AGolaCharacter* C, TArray<USkeletalMeshComponent*>& Out)
{
	if (TMap<FName, TWeakObjectPtr<USkeletalMeshComponent>>* T = GpgPezzi.Find(C)) for (auto& P : *T) if (P.Value.IsValid() && P.Value->GetSkeletalMeshAsset()) Out.Add(P.Value.Get());
}
static USkeletalMeshComponent* GpgMetti(AGolaCharacter* C, const TCHAR* Posto, const FString& Nome)
{
	TMap<FName, TWeakObjectPtr<USkeletalMeshComponent>>& T = GpgPezzi.FindOrAdd(C); TWeakObjectPtr<USkeletalMeshComponent>& W = T.FindOrAdd(FName(Posto)); USkeletalMeshComponent* K = W.Get();
	USkeletalMesh* M = Nome.IsEmpty() ? nullptr : LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Protagonista/SK_PG_%s.SK_PG_%s"), *Nome, *Nome), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!K) { if (!M) return nullptr; K = NewObject<USkeletalMeshComponent>(C, FName(*FString::Printf(TEXT("PG_%s"), Posto))); K->SetupAttachment(C->GetMesh()); K->SetCollisionEnabled(ECollisionEnabled::NoCollision); K->RegisterComponent(); W = K; }
	if (K->GetSkeletalMeshAsset() != M) { K->EmptyOverrideMaterials(); K->SetSkeletalMesh(M); }
	K->SetLeaderPoseComponent(C->GetMesh()); K->SetVisibility(M != nullptr); K->SetHiddenInGame(C->GetMesh()->bHiddenInGame); K->bUseAttachParentBound = true; return M ? K : nullptr;
}
static UMaterialInstanceDynamic* GpgMid(USkeletalMeshComponent* K, int32 i)
{
	UMaterialInterface* M = K->GetMaterial(i); if (UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(M)) return D; return M ? K->CreateDynamicMaterialInstance(i, M) : nullptr;
}
static UTexture2D* GpgTex(const FString& N) { return LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Protagonista/Tex/%s.%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet); }
FLinearColor GolaPgTintaPelle(const FGolaAppearance& L)
{
	const FLinearColor Rif(0.75f, 0.58f, 0.48f); return FLinearColor(FMath::Clamp(L.Pelle.R / Rif.R, 0.12f, 1.35f), FMath::Clamp(L.Pelle.G / Rif.G, 0.12f, 1.35f), FMath::Clamp(L.Pelle.B / Rif.B, 0.12f, 1.5f)) * 0.44f;
}
// ---- i tratti in piu del volto (cursori 0..1, 0,5 = medio); il nome e quello del morph
const TArray<FString>& GolaPgTratti()
{
	static const TArray<FString> T = { TEXT("Naso_Ponte"), TEXT("Naso_Punta"), TEXT("Naso_Narici"), TEXT("Naso_Sporge"), TEXT("Occhi_Alti"), TEXT("Occhi_Taglio"), TEXT("Occhi_Aperti"), TEXT("Occhi_Borse"),
		TEXT("Sopracciglia_Alte"), TEXT("Sopracciglia_Angolo"), TEXT("Labbro_Sopra"), TEXT("Labbro_Sotto"), TEXT("Bocca_Angoli"), TEXT("Bocca_Alta"), TEXT("Guance"), TEXT("Mento_Lungo"), TEXT("Mento_Fossetta"),
		TEXT("Fronte_Sporge"), TEXT("Testa_Larga"), TEXT("Orecchie_Sporgenti"), TEXT("Collo_Lungo") };
	return T;
}
void GolaPgVolto(const FGolaAppearance& L, TFunctionRef<void(const TCHAR*, float)> Set)
{
	auto Cp = [&](const FString& N, float W) { if (FMath::Abs(W) > 0.01f) Set(*(N + (W > 0.f ? TEXT("_P") : TEXT("_M"))), FMath::Min(FMath::Abs(W), 1.2f)); };
	auto S = [](float V) { return (V - 0.5f) * 2.f; };
	/* volto di base: dieci fisionomie fisse, a cui si sommano i cursori */
	TMap<FString, float> Off; if (L.VoltoBase > 0) { FRandomStream R(L.VoltoBase * 7717 + 31); for (const FString& T : GolaPgTratti()) Off.Add(T, R.FRandRange(-0.55f, 0.55f)); for (const TCHAR* T : { TEXT("Mascella_Larga"), TEXT("Zigomi"), TEXT("Mento_Sporge"), TEXT("Naso_Lungo"), TEXT("Naso_Largo"), TEXT("Occhi_Grandi"), TEXT("Occhi_Distanti"), TEXT("Bocca_Larga"), TEXT("Fronte_Alta"), TEXT("Testa_Lunga") }) Off.Add(T, R.FRandRange(-0.5f, 0.5f)); }
	auto O = [&](const TCHAR* N) { const float* F = Off.Find(N); return F ? *F : 0.f; };
	Cp(TEXT("Mascella_Larga"), S(L.Mascella) + O(TEXT("Mascella_Larga"))); Cp(TEXT("Zigomi"), S(L.Zigomi) + O(TEXT("Zigomi"))); Cp(TEXT("Mento_Sporge"), S(L.Mento) + O(TEXT("Mento_Sporge")));
	Cp(TEXT("Naso_Lungo"), S(L.Naso) + O(TEXT("Naso_Lungo"))); Cp(TEXT("Naso_Largo"), S(L.NasoLargo) + O(TEXT("Naso_Largo"))); Cp(TEXT("Occhi_Grandi"), S(L.Occhi) + O(TEXT("Occhi_Grandi"))); Cp(TEXT("Occhi_Distanti"), S(L.OcchiDist) + O(TEXT("Occhi_Distanti")));
	Cp(TEXT("Bocca_Larga"), S(L.Bocca) + O(TEXT("Bocca_Larga"))); Cp(TEXT("Fronte_Alta"), S(L.Fronte) + O(TEXT("Fronte_Alta"))); Cp(TEXT("Testa_Lunga"), S(L.Testa) + O(TEXT("Testa_Lunga")));
	for (const FString& T : GolaPgTratti()) { const float* V = L.Tratti.Find(T); float W = (V ? S(*V) : 0.f) + O(*T); if (T.StartsWith(TEXT("Labbro_"))) W += S(L.Labbra); Cp(T, W); }
}
// ---- vesti, capelli, pelle, occhi
void GolaPgVesti(AGolaCharacter* C)
{
	if (!C || !GpgAttivo) return; USkeletalMeshComponent* M = C->GetMesh(); const FGolaAppearance& L = C->Look; const bool bF = L.Sesso == EGolaSesso::Femminile;
	for (UStaticMeshComponent* S : { C->HairMesh, C->BeardMesh }) if (S) S->SetVisibility(false);
	static const TCHAR* Cap[] = { TEXT("short02"), TEXT("short04"), TEXT("short01"), TEXT("afro01"), TEXT("long01"), TEXT("ponytail01"), TEXT("braid01"), TEXT("culturalibre_hair_01"), TEXT("elvs_unkempt_french_braid"), TEXT("rehmanpolanski_hair_bun_brown"), TEXT("sonntag78_junglebook_hair"), TEXT("culturalibre_hair_05"), TEXT("cortu_short_messy_hair"), TEXT("toigo_blunt_bob") };
	static const TCHAR* Sop[] = { TEXT("001"), TEXT("005"), TEXT("009"), TEXT("010"), TEXT("012") };
	const float* Me = L.Tratti.Find(TEXT("MostraElmo")); bool bElmo = false, bElmoPes = false; if (Me && *Me > 0.5f) for (const FGolaArmatura& A : C->Indossa) if (A.Posto == EGolaPosto::Elmo) { bElmo = true; bElmoPes = A.bPesante; }
	const int32 Ci = L.Capelli; USkeletalMeshComponent* Kc = GpgMetti(C, TEXT("Capelli"), !bElmo && Ci >= 0 && Ci < UE_ARRAY_COUNT(Cap) ? FString(TEXT("Cap_")) + Cap[Ci] : FString());
	USkeletalMeshComponent* Ks = GpgMetti(C, TEXT("Sopracciglia"), FString(TEXT("Sopr_")) + Sop[FMath::Clamp(L.Sopracciglia, 0, 4)]);
	USkeletalMeshComponent* Kb = GpgMetti(C, TEXT("Barba"), L.Barba == 1 || L.Barba == 4 ? TEXT("Barba_vikingbeard") : L.Barba == 2 ? TEXT("Barba_vikingmoustache") : L.Barba == 3 ? TEXT("Barba_beardfaun") : TEXT(""));
	USkeletalMeshComponent* Kf = GpgMetti(C, TEXT("Baffi"), L.Barba == 4 ? TEXT("Barba_vikingmoustache") : TEXT(""));
	for (USkeletalMeshComponent* K : { Kc, Ks, Kb, Kf }) if (K) for (int32 i = 0; i < K->GetNumMaterials(); i++) if (UMaterialInstanceDynamic* D = GpgMid(K, i)) { D->SetVectorParameterValue("Tinta", L.CapelliColore * (K == Ks ? 0.8f : 1.f)); D->SetScalarParameterValue("Forza", K == Kc ? 2.6f : 2.0f); }
	// vestiti: quello che indossi davvero (25 nov); senza armatura, quelli della classe. Sempre vestito
	struct FGpgAbito { const TCHAR* Nome; const TCHAR* Pezzo; FLinearColor T; float Grigio; };
	static const FGpgAbito Ab[] = { { TEXT("Giubba imbottita"), TEXT("Veste_Maglione"), FLinearColor(0.3f, 0.2f, 0.12f), 1.f }, { TEXT("Cotta di maglia"), TEXT("Veste_Tunica"), FLinearColor(1.7f, 1.65f, 1.6f), 0.f }, { TEXT("Mantello del Discensore"), TEXT("Veste_Tonaca"), FLinearColor(0.42f, 0.4f, 0.4f), 0.6f },
		{ TEXT("Corazza di Brace"), TEXT("Veste_Tunica"), FLinearColor(2.1f, 0.85f, 0.45f), 0.6f }, { TEXT("Pelliccia del Ghiacciaio"), TEXT("Veste_Maglione"), FLinearColor(0.85f, 0.92f, 1.f), 1.f }, { TEXT("Usbergo d'Ambra"), TEXT("Veste_Tunica"), FLinearColor(2.2f, 1.55f, 0.6f), 0.6f }, { TEXT("Veste delle Correnti"), TEXT("Veste_Tonaca"), FLinearColor(0.8f, 1.f, 1.1f), 1.f },
		{ TEXT("Scaglie dell'Annegato"), TEXT("Veste_Tunica"), FLinearColor(0.75f, 1.02f, 1.08f), 0.85f }, { TEXT("Corteccia Viva"), TEXT("Veste_Tunica"), FLinearColor(0.85f, 0.88f, 0.55f), 0.85f }, { TEXT("Armatura del Giuramento"), TEXT("Veste_Tunica"), FLinearColor(2.4f, 2.35f, 2.2f), 0.8f }, { TEXT("Manto della Lacrima Nera"), TEXT("Veste_Tonaca"), FLinearColor(0.12f, 0.1f, 0.14f), 1.f } };
	const bool bMaglia = C->Cls == EGolaClass::Spadaccino || C->Cls == EGolaClass::Scudiero;
	FString Torso = bMaglia ? TEXT("Veste_Tunica") : TEXT("Veste_Maglione"); float Gri = bMaglia ? 0.f : 1.f; FLinearColor Tin = C->Cls == EGolaClass::Spadaccino ? FLinearColor(1.75f, 1.4f, 1.25f) : C->Cls == EGolaClass::Scudiero ? FLinearColor(1.25f, 1.5f, 1.95f) : C->Cls == EGolaClass::Arciere ? FLinearColor(0.16f, 0.2f, 0.1f) : FLinearColor(0.24f, 0.17f, 0.11f);
	bool bGuanti = C->Indossa.Num() == 0, bAcciaioM = false, bAcciaioP = false;
	for (const FGolaArmatura& A : C->Indossa) { if (A.Posto == EGolaPosto::Guanti) { bGuanti = true; bAcciaioM = A.bPesante; } if (A.Posto == EGolaPosto::Stivali) bAcciaioP = A.bPesante; if (A.Posto == EGolaPosto::Corpo) for (const FGpgAbito& Q : Ab) if (A.Nome == Q.Nome) { Torso = Q.Pezzo; Tin = Q.T; Gri = Q.Grigio; } }
	auto Tingi = [](USkeletalMeshComponent* K, FLinearColor T, float G) { if (K) for (int32 i = 0; i < K->GetNumMaterials(); i++) if (UMaterialInstanceDynamic* D = GpgMid(K, i)) { D->SetVectorParameterValue("Tinta", T); D->SetScalarParameterValue("Grigio", G); } };
	if (C->GearMesh) { USkeletalMesh* Tr = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Protagonista/SK_PG_%s.SK_PG_%s"), *Torso, *Torso), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (C->GearMesh->GetSkeletalMeshAsset() != Tr) { C->GearMesh->EmptyOverrideMaterials(); C->GearMesh->SetSkeletalMesh(Tr); }
		C->GearMesh->SetRelativeScale3D(FVector(1.f)); C->GearMesh->SetLeaderPoseComponent(M); C->GearMesh->SetVisibility(Tr != nullptr); if (Tr) Tingi(C->GearMesh, Tin, Gri); }
	GpgMetti(C, TEXT("Pantaloni"), Torso == TEXT("Veste_Tonaca") ? TEXT("") : TEXT("Veste_Pantaloni")); Tingi(GpgMetti(C, TEXT("Stivali"), TEXT("Veste_Stivali")), bAcciaioP ? FLinearColor(0.75f, 0.76f, 0.8f) : FLinearColor(0.8f, 0.74f, 0.68f), bAcciaioP ? 1.f : 0.f);
	Tingi(GpgMetti(C, TEXT("Elmo"), bElmo ? TEXT("Veste_Cappuccio") : TEXT("")), bElmoPes ? FLinearColor(1.1f, 1.12f, 1.2f) : FLinearColor(0.8f, 0.6f, 0.45f), bElmoPes ? 1.f : 0.f);   /* cappuccio di cuoio o camaglio di ferro */
	Tingi(GpgMetti(C, TEXT("Guanti"), bGuanti ? TEXT("Veste_Guanti") : TEXT("")), bAcciaioM ? FLinearColor(2.2f, 2.25f, 2.4f) : FLinearColor(1.f, 0.85f, 0.7f), bAcciaioM ? 1.f : 0.f);
	// pelle e occhi
	static const TCHAR* PM[] = { TEXT("M_Giovane"), TEXT("M_Adulto"), TEXT("M_Anziano"), TEXT("M_Africano"), TEXT("M_Asiatico"), TEXT("M_Lentiggini"), TEXT("M_Rosso"), TEXT("M_Tatuato"), TEXT("M_Aksel") };
	static const TCHAR* PF[] = { TEXT("F_Giovane"), TEXT("F_Adulta"), TEXT("F_Anziana"), TEXT("F_Africana"), TEXT("F_Asiatica"), TEXT("F_Lentiggini"), TEXT("F_Rossa"), TEXT("F_Chiara"), TEXT("F_Chiara") };
	const float* Tp = L.Tratti.Find(TEXT("TipoPelle")); const int32 Pi = FMath::Clamp(Tp ? FMath::RoundToInt(*Tp) : 0, 0, 8);
	UTexture2D* Pel = GpgTex(FString(TEXT("T_PG_Pelle_")) + (bF ? PF[Pi] : PM[Pi]));
	static const TCHAR* Oc[] = { TEXT("brown"), TEXT("brownlight"), TEXT("brownlight"), TEXT("green"), TEXT("bluegreen"), TEXT("blue"), TEXT("ice"), TEXT("grey"), TEXT("grey"), TEXT("grey"), TEXT("brownlight"), TEXT("brown") };
	const int32 Oi = FMath::Clamp(FGolaCreator::NearestPal(L, TEXT("ColoreOcchi")), 0, 11); UTexture2D* Occ = GpgTex(FString(TEXT("T_PG_Occhi_")) + Oc[Oi]);
	const TArray<FName> Sl = M->GetMaterialSlotNames();
	for (int32 i = 0; i < M->GetNumMaterials(); i++) { const FString N = (Sl.IsValidIndex(i) ? Sl[i].ToString() : FString()).ToLower(); UMaterialInstanceDynamic* D = GpgMid(M, i); if (!D) continue;
		if (N.Contains(TEXT("pelle"))) { if (Pel) D->SetTextureParameterValue("Pelle", Pel); D->SetVectorParameterValue("Tinta", GolaPgTintaPelle(L)); }
		else if (N.Contains(TEXT("occhi"))) { if (Occ) D->SetTextureParameterValue("Occhi", Occ); D->SetVectorParameterValue("Tinta", Oi == 8 ? FLinearColor(0.9f, 0.6f, 1.4f) : Oi == 9 ? FLinearColor(1.6f, 0.35f, 0.3f) : Oi == 10 ? FLinearColor(1.4f, 1.15f, 0.6f) : Oi == 11 ? FLinearColor(0.35f, 0.35f, 0.35f) : FLinearColor::White); }
		else if (N.Contains(TEXT("ciglia"))) { D->SetVectorParameterValue("Tinta", FLinearColor(0.16f, 0.12f, 0.09f)); D->SetScalarParameterValue("Forza", 1.2f); } }
}

// ---------------------------------------------------------------- -fotopg: otto personaggi, corpo intero e volto (Saved/Foto/pg_N_corpo.png, pg_N_volto.png)
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/World.h"
#include "UnrealClient.h"
#include "Misc/Paths.h"
void GolaPgFotoTick(AGolaCharacter* P, float Dt)
{
	static const bool bOn = FParse::Param(FCommandLine::Get(), TEXT("fotopg")); if (!bOn || !P) return;
	static float T = 12.f; static int32 N = 0; static ACameraActor* Cam = nullptr; T -= Dt; if (T > 0.f) return;
	APlayerController* Pc = Cast<APlayerController>(P->GetController()); if (!Pc) return;
	if (N == 0 && P->UIState != 2) { P->OpenCreator(false); T = 3.f; return; }
	if (N >= 16) { Pc->ConsoleCommand(TEXT("quit")); T = 99.f; return; }
	static bool bScatta = false;
	if (!bScatta) { const int32 K = N / 2; FGolaAppearance L; L.Sesso = K % 2 ? EGolaSesso::Femminile : EGolaSesso::Maschile;
		static const int32 Cap[] = { 0, 6, 1, 8, 12, 4, 10, 7 }, Pel[] = { 1, 0, 2, 5, 3, 4, 7, 3 }, Bar[] = { 0, 0, 4, 0, 3, 0, 1, 0 }, Col[] = { 1, 0, 8, 6, 0, 2, 3, 0 }, Oc[] = { 0, 3, 5, 4, 1, 7, 6, 2 };
		L.Capelli = Cap[K]; L.Tratti.Add(TEXT("TipoPelle"), (float)Pel[K]); L.Barba = Bar[K]; FGolaCreator::Set(L, TEXT("ColoreCapelli"), (float)Col[K]); FGolaCreator::Set(L, TEXT("ColoreOcchi"), (float)Oc[K]); L.VoltoBase = K; L.Sopracciglia = K % 5; L.Muscoli = 0.4f + 0.05f * K; L.Eta = K == 2 ? 0.8f : 0.3f;
		if (K == 6) { L.Specie = EGolaSpecie::Elfo; } P->Look = L; static const EGolaClass Cl[] = { EGolaClass::Spadaccino, EGolaClass::Scudiero, EGolaClass::Arciere, EGolaClass::Pistolero }; P->SetClass(Cl[K % 4]); P->ApplyLook();
		if (!Cam) { Cam = P->GetWorld()->SpawnActor<ACameraActor>(); Cam->GetCameraComponent()->bConstrainAspectRatio = false; }
		const FVector F = P->GetActorForwardVector(), R = P->GetActorRightVector(), H = P->GetMesh()->GetBoneLocation(TEXT("head")); const bool bV = N % 2 == 1;
		const FVector Da = bV ? H + F * 85.f + R * 30.f + FVector(0, 0, 10) : P->GetActorLocation() + F * 260.f + R * 90.f + FVector(0, 0, 25), A = bV ? H + FVector(0, 0, 3) + R * -8.f : P->GetActorLocation() + FVector(0, 0, 5);
		Cam->SetActorLocationAndRotation(Da, (A - Da).Rotation()); Cam->GetCameraComponent()->SetFieldOfView(bV ? 40.f : 55.f); Pc->SetViewTarget(Cam); bScatta = true; T = N == 0 ? 14.f : 3.f; return; }
	FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Foto") / FString::Printf(TEXT("pg_%d_%s.png"), N / 2 + 1, N % 2 ? TEXT("volto") : TEXT("corpo")), false, false); bScatta = false; N++; T = 1.f;
}
// -fotopose: il protagonista nelle animazioni vere, di tre quarti e di lato (Saved/Foto/posa_<nome>.png)
void GolaPgPoseTick(AGolaCharacter* P, float Dt)
{
	static const bool bOn = FParse::Param(FCommandLine::Get(), TEXT("fotopose")); if (!bOn || !P) return;
	static const TCHAR* Nm[] = { TEXT("Idle"), TEXT("Walk"), TEXT("Run"), TEXT("Attack"), TEXT("Attack2"), TEXT("Pesante"), TEXT("Block"), TEXT("Dodge"), TEXT("Cast"), TEXT("Shoot_Bow"), TEXT("Sit"), TEXT("Drink"), TEXT("Hurt"), TEXT("Squarcio") };
	static float T = 12.f; static int32 N = 0, Fase = 0; static ACameraActor* Cam = nullptr; T -= Dt; if (T > 0.f) return;
	APlayerController* Pc = Cast<APlayerController>(P->GetController()); if (!Pc) return; if (P->UIState != 2) { P->OpenCreator(false); T = 4.f; return; }
	if (N >= UE_ARRAY_COUNT(Nm)) { Pc->ConsoleCommand(TEXT("quit")); T = 99.f; return; }
	if (Fase == 0) { FGolaAppearance L; L.Sesso = N % 2 ? EGolaSesso::Femminile : EGolaSesso::Maschile; L.Capelli = N % 14; L.Tratti.Add(TEXT("TipoPelle"), (float)(N % 7)); L.VoltoBase = N % 10; if (N % 2 == 0) L.Tratti.Add(TEXT("MostraElmo"), 1.f); P->Look = L; P->SetClass(N == 9 ? EGolaClass::Arciere : N % 3 == 0 ? EGolaClass::Scudiero : EGolaClass::Spadaccino); { P->Indossa.Empty(); static const TCHAR* Pv[] = { TEXT("Giubba imbottita"), TEXT("Cotta di maglia"), TEXT("Mantello del Discensore"), TEXT("Corazza di Brace"), TEXT("Pelliccia del Ghiacciaio"), TEXT("Usbergo d'Ambra"), TEXT("Veste delle Correnti"), TEXT("Scaglie dell'Annegato"), TEXT("Corteccia Viva"), TEXT("Armatura del Giuramento"), TEXT("Manto della Lacrima Nera"), TEXT("Manopole d'acciaio") }; for (const FGolaArmatura& Ar : FGolaGear::Armature()) if (Ar.Nome == Pv[N % 12] || Ar.Nome == (N % 4 == 0 ? TEXT("Cappuccio di cuoio") : TEXT("Elmo di ferro")) || (N % 2 && Ar.Nome == TEXT("Manopole d'acciaio")) || (N % 3 == 1 && Ar.Nome == TEXT("Schinieri"))) P->Indossa.Add(Ar); } P->ApplyLook();
		if (!Cam) { Cam = P->GetWorld()->SpawnActor<ACameraActor>(); Cam->GetCameraComponent()->bConstrainAspectRatio = false; }
		const FVector F = P->GetActorForwardVector(), R = P->GetActorRightVector(); const FVector Da = P->GetActorLocation() + F * 230.f + R * (N % 2 ? -200.f : 190.f) + FVector(0, 0, 45), A = P->GetActorLocation() + R * -45.f; Cam->SetActorLocationAndRotation(Da, (A - Da).Rotation()); Cam->GetCameraComponent()->SetFieldOfView(50.f); Pc->SetViewTarget(Cam);
		Fase = 1; T = N == 0 ? 8.f : 1.5f; return; }
	if (Fase == 1) { P->PlayerAnimCur.Empty(); P->PlayerAnimLock = 0.f; P->PlayerAnim(Nm[N], true, 3.f); Fase = 2; T = 0.55f + 0.1f * (N % 3); return; }
	FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Foto") / FString::Printf(TEXT("posa_%02d_%s.png"), N, Nm[N]), false, false); Fase = 0; N++; T = 1.f;
}
// (25 nov) la spada corta e quella fotogrammetrica Megascans (gola_spada_vera.py): prima era una sbarra grigia senza materiale
#include "Components/StaticMeshComponent.h"
void GolaSpadaVera(UStaticMeshComponent* W)
{
	if (!W || !W->GetStaticMesh()) return; const FString N = W->GetStaticMesh()->GetName(); if (N != TEXT("SM_Spada_Corta") && N != TEXT("SM_W_Spada_Corta") && N != TEXT("SM_Spada_Vera")) return;
	UStaticMesh* S = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/LaGola/Weapons/SM_Spada_Vera.SM_Spada_Vera"), nullptr, LOAD_NoWarn | LOAD_Quiet); UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Megascans/3D_Assets/Sword/MI_Sword.MI_Sword"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!S || !M) return; W->EmptyOverrideMaterials(); W->SetStaticMesh(S); for (int32 i = 0; i < W->GetNumMaterials(); i++) W->SetMaterial(i, M);
}
// ogni mezzo secondo: se hai cambiato armatura, il protagonista si cambia
void GolaPgControlla(AGolaCharacter* P, float Dt)
{
	static float T = 0.f; static FString Prima; T -= Dt; if (T > 0.f || !P || !GpgAttivo) return; T = 0.5f;
	FString Ora; for (const FGolaArmatura& A : P->Indossa) Ora += A.Nome + TEXT("|"); if (Ora == Prima) return; Prima = Ora; GolaPgVesti(P); P->ApplyMorphs();
}
