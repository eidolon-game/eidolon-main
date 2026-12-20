// =====================================================================================
//  INTERFACCIA DI LA GOLA
//  Titolo -> Introduzione -> Creatore -> Gioco (con pausa, comandi, dialoghi, obiettivo e segnalino).
//  Comandi umani: frecce / WASD / croce del controller per muoversi nei menù, Invio / A per confermare,
//  Esc / B per tornare indietro, mouse opzionale. Le scritte dei tasti seguono il dispositivo usato per ultimo.
// =====================================================================================
#include "GolaHUD.h"
#include "GolaTraccia.h"
#include "GolaDubbio.h"
#include "GolaTam.h"
#include "GolaProf.h"
#include "Engine/TextureRenderTarget2D.h"
#include "ImageUtils.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#if !UE_BUILD_SHIPPING
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"
#endif
#include "Misc/ScopeExit.h"
#include "GolaCharacter.h"
#include "GolaGameMode.h"
#include "GolaPatto.h"
#include "GolaNinna.h"
#include "GolaChest.h"
#include "GolaFamiliar.h"
#include "GolaFoe.h"
#include "GolaAppearance.h"
#include "GolaAtelier.h"
#include "EngineUtils.h"
#include "Engine/Canvas.h"
#include "Engine/World.h"
#include "CollisionQueryParams.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Font.h"
#include "Engine/Engine.h"
#include "CanvasItem.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "HAL/PlatformTime.h"
#include "RenderUtils.h"
#include "Engine/Texture2D.h"
#include "GolaAudio.h"
#include "Engine/SceneCapture2D.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "GameFramework/SpringArmComponent.h"

// ---------------------------------------------------------------- palette
static const FLinearColor CGold(0.96f, 0.78f, 0.42f), CText(0.92f, 0.9f, 0.85f), CDim(0.58f, 0.56f, 0.53f), CPanel(0.03f, 0.03f, 0.04f, 0.82f), CEdge(0.6f, 0.47f, 0.25f, 0.55f);

UFont* AGolaHUD::FS() const { return GEngine->GetSmallFont(); }
UFont* AGolaHUD::FM() const { return GEngine->GetMediumFont(); }
UFont* AGolaHUD::FL() const { return GEngine->GetLargeFont(); }

void AGolaHUD::Txt(const FString& T, float X, float Y, UFont* F, float Sc, FLinearColor C, int32 Align, bool bShadow) {
	if (!Canvas || T.IsEmpty()) return;
	float TW = 0, TH = 0; if (Align) GetTextSize(T, TW, TH, F, Sc * S);
	FCanvasTextItem It(FVector2D(Align == 1 ? X - TW * 0.5f : Align == 2 ? X - TW : X, Y), FText::FromString(T), F, C);
	It.Scale = FVector2D(Sc * S); if (bShadow) It.EnableShadow(FLinearColor(0, 0, 0, 0.85f * C.A), FVector2D(1.5f, 1.5f));
	Canvas->DrawItem(It);
}
float AGolaHUD::TxtW(const FString& T, UFont* F, float Sc) { float TW = 0, TH = 0; GetTextSize(T, TW, TH, F, Sc * S); return TW; }
void AGolaHUD::Box(float X, float Y, float W, float H, FLinearColor Fill, FLinearColor Edge) {
	DrawRect(Fill, X, Y, W, H);
	if (Edge.A > 0) { DrawRect(Edge, X, Y, W, 1); DrawRect(Edge, X, Y + H - 1, W, 1); DrawRect(Edge, X, Y, 1, H); DrawRect(Edge, X + W - 1, Y, 1, H); }
}
void AGolaHUD::Bar(float X, float Y, float W, float H, float Pct, FLinearColor C, const FString& Label, float Cap) {
	DrawRect(FLinearColor(0, 0, 0, 0.55f), X - 1, Y - 1, W + 2, H + 2);
	DrawRect(FLinearColor(0.12f, 0.11f, 0.1f, 0.9f), X, Y, W, H);
	DrawRect(C, X, Y, W * FMath::Clamp(Pct, 0.f, 1.f), H);
	DrawRect(FLinearColor(1, 1, 1, 0.12f), X, Y, W * FMath::Clamp(Pct, 0.f, 1.f), FMath::Max(1.f, H * 0.3f));
	if (Cap < 1.f) DrawRect(FLinearColor(0.35f, 0.35f, 0.37f, 0.9f), X + W * Cap, Y, W * (1.f - Cap), H);   // vita tolta dal Grigiore
	if (!Label.IsEmpty()) Txt(Label, X + 6 * S, Y + H * 0.5f - 7 * S, FS(), 0.95f, CText);
}
// testo a capo: restituisce l'altezza usata
float AGolaHUD::Wrap(const FString& T, float X, float Y, float MaxW, UFont* F, float Sc, FLinearColor C, float LineH, int32 Align, int32 MaxChars) {
	TArray<FString> Words; T.ParseIntoArray(Words, TEXT(" ")); FString Line; float Yy = Y; int32 Shown = 0;
	auto Flush = [&]() { if (!Line.IsEmpty()) { Txt(Line, X, Yy, F, Sc, C, Align); Yy += LineH; Line.Empty(); } };
	for (const FString& Wd : Words) {
		FString Cand = Line.IsEmpty() ? Wd : Line + TEXT(" ") + Wd;
		if (MaxChars >= 0 && Shown + Wd.Len() > MaxChars) { const int32 Left = FMath::Max(0, MaxChars - Shown); if (Left > 0) Line = (Line.IsEmpty() ? TEXT("") : Line + TEXT(" ")) + Wd.Left(Left); Flush(); return Yy - Y; }
		if (!Line.IsEmpty() && TxtW(Cand, F, Sc) > MaxW) { Flush(); Line = Wd; } else Line = Cand;
		Shown += Wd.Len() + 1;
	}
	Flush(); return Yy - Y;
}

// ---------------------------------------------------------------- input
bool AGolaHUD::JP(std::initializer_list<FKey> Keys) const { if (!PC) return false; for (const FKey& Kk : Keys) if (PC->WasInputKeyJustPressed(Kk)) return true; return false; }
bool AGolaHUD::Held(std::initializer_list<FKey> Keys) const { if (!PC) return false; for (const FKey& Kk : Keys) if (PC->IsInputKeyDown(Kk)) return true; return false; }
void AGolaHUD::PollDirs(float Dt, bool bWASD) {
	bool H[4];
	H[0] = Held({ EKeys::Up, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_LeftStick_Up }) || (bWASD && Held({ EKeys::W }));
	H[1] = Held({ EKeys::Down, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftStick_Down }) || (bWASD && Held({ EKeys::S }));
	H[2] = Held({ EKeys::Left, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_LeftStick_Left }) || (bWASD && Held({ EKeys::A }));
	H[3] = Held({ EKeys::Right, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_LeftStick_Right }) || (bWASD && Held({ EKeys::D }));
	for (int i = 0; i < 4; i++) {
		Dir[i] = 0;
		static const FKey JK[4][2] = { { EKeys::Up, EKeys::Gamepad_DPad_Up }, { EKeys::Down, EKeys::Gamepad_DPad_Down }, { EKeys::Left, EKeys::Gamepad_DPad_Left }, { EKeys::Right, EKeys::Gamepad_DPad_Right } };
		static const FKey WK[4] = { EKeys::W, EKeys::S, EKeys::A, EKeys::D };
		if (JP({ JK[i][0], JK[i][1] }) || (bWASD && JP({ WK[i] }))) { Dir[i] = 1; RepT[i] = 0.38f; continue; }   // anche i tocchi rapidissimi contano
		if (!H[i]) { RepT[i] = 0.f; continue; }
		if (RepT[i] <= 0.f) { Dir[i] = 1; RepT[i] = 0.38f; continue; }   // prima pressione, poi ripetizione
		RepT[i] -= Dt; if (RepT[i] <= 0.f) { Dir[i] = 1; RepT[i] = 0.075f; }
	}
}
bool AGolaHUD::Confirm() const { return JP({ EKeys::Enter, EKeys::SpaceBar, EKeys::Gamepad_FaceButton_Bottom }); }
bool AGolaHUD::Back() const { return JP({ EKeys::Escape, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right }); }
bool AGolaHUD::Click() const { return JP({ EKeys::LeftMouseButton }); }
void AGolaHUD::DetectDevice() {
	if (!PC || !P) return;
	float Mx = 0, My = 0; bMouseMoved = false;
	if (PC->GetMousePosition(Mx, My)) { Mouse = FVector2D(Mx, My); if (FVector2D::Distance(Mouse, LastMouse) > 3.f) { bMouseMoved = true; P->bPad = false; } LastMouse = Mouse; }
	const float LX = FMath::Abs(PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftX)) + FMath::Abs(PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY)) + FMath::Abs(PC->GetInputAnalogKeyState(EKeys::Gamepad_RightX)) + FMath::Abs(PC->GetInputAnalogKeyState(EKeys::Gamepad_RightY));
	if (LX > 0.5f || JP({ EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Top, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder, EKeys::Gamepad_LeftTrigger, EKeys::Gamepad_RightTrigger, EKeys::Gamepad_Special_Right, EKeys::Gamepad_Special_Left })) P->bPad = true;
	if (JP({ EKeys::W, EKeys::A, EKeys::S, EKeys::D, EKeys::E, EKeys::L, EKeys::Up, EKeys::Down, EKeys::Left, EKeys::Right, EKeys::Enter, EKeys::Escape, EKeys::SpaceBar, EKeys::LeftMouseButton })) P->bPad = false;
}
// etichette dei tasti in parole che capisce chiunque
FString AGolaHUD::K(const TCHAR* Act) const {
	const bool bP = P && P->bPad; const FString A(Act);
	struct FKL { const TCHAR* Act; const TCHAR* Kb; const TCHAR* Pad; };
	static const FKL T[] = {
		{ TEXT("muovi"), TEXT("WASD / frecce"), TEXT("levetta sinistra") }, { TEXT("camera"), TEXT("mouse"), TEXT("levetta destra") },
		{ TEXT("attacca"), TEXT("clic sinistro"), TEXT("RT") }, { TEXT("para"), TEXT("clic destro"), TEXT("LT") },
		{ TEXT("schiva"), TEXT("Spazio"), TEXT("B") }, { TEXT("corri"), TEXT("Ctrl"), TEXT("tieni B") }, { TEXT("usa"), TEXT("E"), TEXT("A") },
		{ TEXT("afferra"), TEXT("Q"), TEXT("X") }, { TEXT("lancia"), TEXT("R"), TEXT("Y") },
		{ TEXT("erba"), TEXT("H"), TEXT("croce su") }, { TEXT("acqua"), TEXT("J"), TEXT("croce giù") },
		{ TEXT("dono1"), TEXT("Shift"), TEXT("LB") }, { TEXT("dono2"), TEXT("F"), TEXT("RB") }, { TEXT("dono3"), TEXT("G"), TEXT("L3") },
		{ TEXT("abilita"), TEXT("K"), TEXT("View") }, { TEXT("bussola"), TEXT("B"), TEXT("croce sinistra") }, { TEXT("visuale"), TEXT("V"), TEXT("R3") },
		{ TEXT("pausa"), TEXT("Esc"), TEXT("Start") }, { TEXT("conferma"), TEXT("Invio"), TEXT("A") }, { TEXT("indietro"), TEXT("Esc"), TEXT("B") },
		{ TEXT("scegli"), TEXT("frecce"), TEXT("croce") }, { TEXT("valore"), TEXT("← →"), TEXT("croce ← →") }, { TEXT("schede"), TEXT("Q / E"), TEXT("LB / RB") },
		{ TEXT("casuale"), TEXT("R"), TEXT("Y") }, { TEXT("comandi"), TEXT("F1"), TEXT("View") } };
	for (const FKL& E : T) if (A == E.Act) return FString::Printf(TEXT("[%s]"), bP ? E.Pad : E.Kb);
	return FString::Printf(TEXT("[%s]"), Act);
}

// ================================================================ DRAW
static bool GolaHudDuelloAbel(const AGolaGameMode* Mondo) {
	// La sala delle vene usa lo stesso quadro compatto del duello anche prima del ritorno di Abel.
	return Mondo && ((Mondo->CurrentFloor == 101 && Mondo->FinFase == 1) || Mondo->FinFase == 4);
}

static bool GolaHudNinnaAlFondo(const AGolaGameMode* Mondo) {
	return Mondo && Mondo->CurrentFloor == 101 &&
		(Mondo->Flags.Contains(TEXT("ninna_nyx")) || Mondo->Flags.Contains(TEXT("ninna_erebo")));
}

void AGolaHUD::DrawHUD() { GOLA_PROF("HUD");
	Super::DrawHUD();
	P = Cast<AGolaCharacter>(GetOwningPawn()); GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); PC = GetOwningPlayerController();
	if (!P || !GM || !Canvas || !PC) return;
	const double Now = FPlatformTime::Seconds(); RealDt = LastReal > 0 ? FMath::Clamp((float)(Now - LastReal), 0.f, 0.1f) : 0.016f; LastReal = Now; Clock += RealDt;
	const float W = Canvas->SizeX, H = Canvas->SizeY; S = FMath::Clamp(H / 720.f * 1.15f, 0.8f, 2.4f) * FGolaOpt::Get().Interfaccia;
	ON_SCOPE_EXIT { if (GM && GM->FadeNeroT > 0.f && Canvas) { GM->FadeNeroT = FMath::Max(0.f, GM->FadeNeroT - RealDt); const float D = GM->FadeNeroDur, T = D - GM->FadeNeroT;   // dissolvenza in nero (le scene che non si mostrano)
		const float A = FMath::Clamp(FMath::Min(T / 0.6f, GM->FadeNeroT / 0.8f), 0.f, 1.f); DrawRect(FLinearColor(0, 0, 0, A), 0, 0, W, H);
		if (!GM->FadeNeroTesto.IsEmpty() && A > 0.6f) Txt(GM->FadeNeroTesto, W * 0.5f, H * 0.5f, FM(), 1.1f, FLinearColor(0.85f, 0.75f, 0.8f, (A - 0.6f) / 0.4f), 1); } };
	if (GM->InDialogue() && GM->CurDlg.Id == TEXT("zero_ascolto"))
	{
		DrawRect(FLinearColor::Black, 0, 0, W, H);
		if (GM->FadeNeroT > 0.f) return;
		const FString MzContatto = TEXT("[02 2327 2327](tel:+390223272327?oai_link_source=model_response_hotline)");
		const FString MzNumero = MzContatto.Mid(1, MzContatto.Find(TEXT("]")) - 1);
		const float MzScala = FMath::Min(1.f, W / (840.f * S));
		Txt(TEXT("La casa vuota"), W * .5f, H * .25f, FM(), 1.15f * MzScala, CGold, 1);
		Txt(TEXT("Se stai attraversando un momento difficile, parlane con qualcuno."), W * .5f, H * .42f, FS(), MzScala, FLinearColor::White, 1);
		Txt(FString(TEXT("Telefono Amico Italia   ")) + MzNumero, W * .5f, H * .54f, FM(), MzScala, FLinearColor::White, 1);
		Txt(TEXT("Invio / A   Chiudi"), W * .5f, H * .76f, FS(), MzScala, CText, 1);
		if (JP({ EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom })) GM->Choose(0);
		return;
	}
	DetectDevice();
	PollDirs(RealDt, P->UIState != 3 || bPauseOpen);
	{ static int32 LastFloor = -99; static bool bLastIn = false; const bool bIn = GM->InInterior();   // cambio piano / porta: breve dissolvenza dal nero, copre il fotogramma in cui il piano nuovo non è ancora pronto
	  if (LastFloor != -99 && (GM->CurrentFloor != LastFloor || bIn != bLastIn) && P->UIState == 3) FadeIn = FMath::Min(FadeIn, 0.25f); LastFloor = GM->CurrentFloor; bLastIn = bIn; }
	FadeIn = FMath::Min(1.f, FadeIn + RealDt * 0.7f);
	switch (P->UIState) {
		case 0: DrawTitle(W, H); break;
		case 1: DrawIntro(W, H); break;
		case 2: DrawCreator(W, H); break;
		default: DrawPlay(W, H); break;
	}
	if (GM->CutLine >= 0) {   // CUTSCENE: bande nere e una frase alla volta
		DrawRect(FLinearColor::Black, 0, 0, W, H * 0.12f); DrawRect(FLinearColor::Black, 0, H * 0.88f, W, H * 0.12f);
		const bool bTitolo = GM->CutLine == 6; const float A = FMath::Clamp(GM->CutT / 0.8f, 0.f, 1.f);
		Txt(AGolaGameMode::CutTesto(GM->CutLine), W * 0.5f, bTitolo ? H * 0.45f : H * 0.9f, bTitolo ? FL() : FM(), bTitolo ? 1.4f : 1.05f, bTitolo ? FLinearColor(0.7f, 0.6f, 1.f, A) : FLinearColor(1, 1, 1, A), 1); }
	if (bControls) DrawControls(W, H);
	if (FadeIn < 1.f) DrawRect(FLinearColor(0, 0, 0, 1.f - FadeIn), 0, 0, W, H);
}

// ---------------------------------------------------------------- TITOLO
void AGolaHUD::DrawTitle(float W, float H) {
	const bool bSave = UGameplayStatics::DoesSaveGameExist(AGolaGameMode::SaveSlot(), 0);
	TArray<FString> Items = { TEXT("Nuova partita") }; if (bSave) Items.Add(TEXT("Continua")); Items.Add(TEXT("Comandi")); Items.Add(TEXT("Opzioni")); Items.Add(TEXT("Esci"));
	TitleSel = FMath::Clamp(TitleSel, 0, Items.Num() - 1);
	// sfondo: la città dietro, scurita a sinistra
	{ const int32 Cols = 48; const float GW = W * 0.6f; for (int i = 0; i < Cols; i++) { const float X0 = FMath::RoundToFloat(GW * i / Cols), X1 = FMath::RoundToFloat(GW * (i + 1) / Cols); DrawRect(FLinearColor(0, 0, 0, 0.85f * FMath::Square(1.f - (float)i / Cols)), X0, 0, X1 - X0, H); } }
	DrawRect(FLinearColor(0, 0, 0, 0.35f), 0, 0, W, H * 0.1f); DrawRect(FLinearColor(0, 0, 0, 0.35f), 0, H * 0.9f, W, H * 0.1f);
	const float X = W * 0.08f;
	Txt(TEXT("LA GOLA"), X, H * 0.16f, FL(), 3.6f, CGold);
	DrawRect(FLinearColor(CGold.R, CGold.G, CGold.B, 0.5f), X + 4 * S, H * 0.16f + 112 * S, 300 * S, 1);
	Txt(TEXT("Il mondo si sta spegnendo. Tu scendi."), X + 4 * S, H * 0.16f + 122 * S, FM(), 1.15f, CText);
	if (bOptions) { DrawOptions(W, H); return; }
	if (!bControls) {
		if (Down()) TitleSel = (TitleSel + 1) % Items.Num(); if (Up()) TitleSel = (TitleSel - 1 + Items.Num()) % Items.Num();
		bool bGo = Confirm();
		for (int i = 0; i < Items.Num(); i++) {
			const float Y = H * 0.48f + i * 46 * S; const bool bSel = i == TitleSel;
			if (bMouseMoved && In(X - 10 * S, Y - 6 * S, 340 * S, 40 * S)) TitleSel = i;
			if (Click() && In(X - 10 * S, Y - 6 * S, 340 * S, 40 * S)) { TitleSel = i; bGo = true; }
			if (bSel) { DrawRect(FLinearColor(0.96f, 0.78f, 0.42f, 0.13f), X - 12 * S, Y - 6 * S, 340 * S, 40 * S); DrawRect(CGold, X - 12 * S, Y - 6 * S, 3 * S, 40 * S); }
			Txt(Items[i], X + 6 * S, Y, FM(), 1.5f, bSel ? FLinearColor::White : CDim);
		}
		if (bGo) {
			const FString It = Items[TitleSel];
			if (It == TEXT("Nuova partita")) { P->UIState = 1; IntroPage = 0; IntroT = 0.f; FadeIn = 0.f; }
			else if (It == TEXT("Continua")) { if (GM->LoadGame()) { GM->EnterCity(); P->StartPlay(); GM->Msg(TEXT("Partita caricata.")); GM->FinaleRiprendi(); FadeIn = 0.f; } }
			else if (It == TEXT("Comandi")) bControls = true;
			else if (It == TEXT("Opzioni")) { bOptions = true; OptSel = 0; }
			else UKismetSystemLibrary::QuitGame(this, PC, EQuitPreference::Quit, false);
		}
	} else if (Back() || Confirm() || Click()) bControls = false;
	Txt(FString::Printf(TEXT("%s scegli    %s conferma"), *K(TEXT("scegli")), *K(TEXT("conferma"))), X, H * 0.93f, FS(), 1.1f, CDim);
	Txt(TEXT("versione di prova"), W - 20 * S, H * 0.93f, FS(), 1.f, FLinearColor(0.4f, 0.4f, 0.4f), 2);
}

// ---------------------------------------------------------------- INTRODUZIONE
void AGolaHUD::DrawIntro(float W, float H) {
	static const TCHAR* Pages[] = {
		TEXT("Varnhal. Al centro del continente si apre la Gola: un pozzo senza fondo, nato mille anni fa, quando gli dei scesero sotto terra e non risalirono più."),
		TEXT("Da trent'anni gli umani si spengono. Prima perdono i colori, poi la voce, poi restano fermi come statue di cenere. Lo chiamano il Grigiore."),
		TEXT("Le cronache dicono che in fondo alla Gola batte il Cuore del Patto. Chi lo raggiunge può riscrivere la vita di ogni popolo."),
		TEXT("Il Concilio manda un Portatore. Anche tu ti stai spegnendo, ma tu non ti fermi. Ogni passo ti lacera. Ogni passo ti rende più forte."),
		TEXT("Soglia, la città sull'orlo dell'Abisso. Qui comincia la tua discesa.") };
	const int32 N = UE_ARRAY_COUNT(Pages);
	IntroT += RealDt;
	DrawRect(FLinearColor(0.01f, 0.01f, 0.012f, 0.97f), 0, 0, W, H);
	const FString Pg(Pages[FMath::Clamp(IntroPage, 0, N - 1)]);
	const int32 Chars = FMath::FloorToInt(IntroT * 45.f);   // il testo si scrive da solo
	const float A = FMath::Clamp(IntroT * 1.5f, 0.f, 1.f);
	Wrap(Pg, W * 0.5f, H * 0.4f, W * 0.62f, FM(), 1.45f, FLinearColor(CText.R, CText.G, CText.B, A), 36 * S, 1, Chars);
	for (int i = 0; i < N; i++) DrawRect(i == IntroPage ? CGold : FLinearColor(0.3f, 0.3f, 0.3f), W * 0.5f - N * 12 * S + i * 24 * S, H * 0.78f, 14 * S, 3 * S);
	Txt(FString::Printf(TEXT("%s avanti    %s salta"), *K(TEXT("conferma")), *K(TEXT("indietro"))), W * 0.5f, H * 0.86f, FS(), 1.1f, CDim, 1);
	const bool bDone = Chars >= Pg.Len();
	if (Confirm() || Click() || (bDone && IntroT > Pg.Len() / 45.f + 5.f)) { if (!bDone) IntroT = 100.f; else { IntroPage++; IntroT = 0.f; } }
	if (Back() || IntroPage >= N) { IntroPage = 0; P->OpenCreator(false); FadeIn = 0.f; }
}

// ---------------------------------------------------------------- CREATORE
void AGolaHUD::DrawCreator(float W, float H)
{
    using namespace GolaAtelier;
    FGolaAppearance& Aspetto = P->Look;
    if (!Attivo(Aspetto))
    {
        Inizia(Aspetto, P->bCreatorFromMirror);
        P->ApplyLook();
    }

    // L'altezza minima lascia spazio ai comandi e al pulsante anche nella prova a 960 x 540.
    TGuardValue<float> ScalaHUD(S, FMath::Min3(S, H / 700.f, W / 1050.f));
    const float Margine = 26 * S, Larghezza = FMath::Min(504 * S, .44f * W);
    const float Spazio = Larghezza - 2 * Margine, Fine = Larghezza - Margine;
    const float TabY = 108 * S, TabW = Spazio / 6.f, Passo = 37 * S;
    const float Fondo = H - 164 * S, PulsanteY = H - 94 * S;
    const FLinearColor Oro(.92f,.65f,.34f), Avorio(.98f,.94f,.82f), Cenere(.60f,.64f,.62f);
    const FLinearColor FondoScuro(.009f,.016f,.019f,.965f), RigaOro(.93f,.68f,.36f,.25f);
    auto Scrivi = [&](const FString& Testo, float X, float Y, float MaxW, float Scala, FLinearColor Colore, int32 Allinea = 0)
    {
        const float Misura = TxtW(Testo, FS(), Scala);
        Txt(Testo, X, Y, FS(), Scala * FMath::Min(1.f, MaxW / FMath::Max(1.f, Misura)), Colore, Allinea, false);
    };

    static const TCHAR* Titoli[] = { TEXT("Origine"), TEXT("Corpo"), TEXT("Volto"), TEXT("Tratti"), TEXT("Parti"), TEXT("Tinte") };
    int32& Tab = P->CreatorTab;
    int32& Riga = P->CreatorRow;
    Tab = FMath::Clamp(Tab, 0, 5);
    // L'inquadratura è una preferenza temporanea, non un tratto del salvataggio.
    static TWeakObjectPtr<AGolaHUD> UltimoHUD;
    static int32 Vista = INDEX_NONE;
    if (UltimoHUD.Get() != this) { UltimoHUD = this; Vista = INDEX_NONE; }
    auto Apri = [&](int32 Pagina)
    {
        Tab = (Pagina + 6) % 6;
        Riga = 0;
        TrascinaFd.Empty();
        Vista = INDEX_NONE;
    };
    if (JP({ EKeys::Q, EKeys::Gamepad_LeftShoulder, EKeys::PageUp })) Apri(Tab - 1);
    if (JP({ EKeys::E, EKeys::Tab, EKeys::Gamepad_RightShoulder, EKeys::PageDown })) Apri(Tab + 1);
    if (Click() && In(Margine, TabY, Spazio, 34 * S))
        Apri(FMath::Clamp(FMath::FloorToInt(float(Mouse.X - Margine) / TabW), 0, 5));

    const TArray<FCampo>& Righe = Scheda(Tab);
    const int32 Totale = Righe.Num();
    const float Inizio = (Tab == 5 ? 196.f : 156.f) * S;
    const int32 Visibili = FMath::Max(1, FMath::FloorToInt((Fondo - Inizio) / Passo));
    Riga = FMath::Clamp(Riga, 0, Totale);
    if (Down()) Riga = (Riga + 1) % (Totale + 1);
    if (Up()) Riga = (Riga + Totale) % (Totale + 1);
    if (PC->WasInputKeyJustPressed(EKeys::MouseScrollDown)) Riga = FMath::Min(Riga + 1, Totale);
    if (PC->WasInputKeyJustPressed(EKeys::MouseScrollUp)) Riga = FMath::Max(0, Riga - 1);
    if (!PC->IsInputKeyDown(EKeys::LeftMouseButton)) TrascinaFd.Empty();

    auto Cambia = [&](const FCampo& Campo, int32 Direzione)
    {
        if (Campo.Nome == TEXT("Specie")) CambiaSpecie(Aspetto, Direzione);
        else if (!Campo.Opzioni.IsEmpty())
        {
            const int32 N = Campo.Opzioni.Num();
            Imposta(Aspetto, Campo.Nome, float((Indice(Aspetto, Campo.Nome) + Direzione + N) % N));
        }
        else
        {
            const bool bFine = Held({ EKeys::LeftShift, EKeys::Gamepad_LeftTrigger });
            const float Scatto = Tab == 5 ? (bFine ? 1.f : 8.f) / 255.f : (bFine ? .01f : .05f);
            Imposta(Aspetto, Campo.Nome, Valore(Aspetto, Campo.Nome) + Direzione * Scatto);
        }
        P->ApplyLook();
    };
    if (Riga < Totale && (Left() || Right())) Cambia(Righe[Riga], Left() ? -1 : 1);
    if (JP({ EKeys::R, EKeys::Gamepad_FaceButton_Top })) { Casuale(Aspetto); P->ApplyLook(); }
    if (JP({ EKeys::F, EKeys::Gamepad_FaceButton_Left }))
    {
        Profilo(Aspetto, Indice(Aspetto, TEXT("ProfiloAtelier")));
        P->ApplyLook();
    }
    const float Rx = PC->GetInputAnalogKeyState(EKeys::Gamepad_RightX)
        + (Held({ EKeys::C }) ? 1.f : 0.f) - (Held({ EKeys::Z }) ? 1.f : 0.f);
    if (FMath::Abs(Rx) > .2f) P->AddActorWorldRotation(FRotator(0, Rx * 120.f * RealDt, 0));
    const bool bVolto = Tab == 2 || Tab == 3 || (Tab == 4 && Riga >= 1 && Riga <= 8)
        || (Tab == 5 && Riga < 9);
    bool bVicino = Vista == INDEX_NONE ? bVolto : Vista == 1;
    if (JP({ EKeys::V, EKeys::Gamepad_RightThumbstick }) || (Click() && In(W - 164*S, Margine, 138*S, 36*S)))
    {
        bVicino = !bVicino;
        Vista = bVicino ? 1 : 0;
    }
    if (P->Boom)
    {
        float Quota = -3.f;
        if (bVicino && P->GetMesh() && P->GetMesh()->DoesSocketExist(TEXT("head")))
            Quota = float(P->GetMesh()->GetSocketLocation(TEXT("head")).Z - P->GetActorLocation().Z) + (Aspetto.Corna > 0 ? 6.f : -1.f);
        const float ScalaCorpo = Aspetto.HeightCm() / 175.f;
        const bool bCorna = Aspetto.Corna > 0 && !Indice(Aspetto, TEXT("Cappuccio"));
        const float Distanza = (bVicino ? (bCorna ? 96.f : 74.f) : (bCorna ? 258.f : 228.f)) * ScalaCorpo;
        P->Boom->TargetArmLength = FMath::FInterpTo(P->Boom->TargetArmLength, Distanza, RealDt, 4.5f);
        P->Boom->SocketOffset = FMath::VInterpTo(P->Boom->SocketOffset, FVector(0, -.406f * Distanza, Quota), RealDt, 4.5f);
    }
    bool bStart = Click() && In(Margine, PulsanteY, Spazio, 48 * S);
    if (Confirm()) { if (Riga == Totale) bStart = true; else Riga = Totale; }
    if (Back())
    {
        Vista = INDEX_NONE;
        TrascinaFd.Empty();
        if (P->bCreatorFromMirror) { P->CloseCreator(true); return; }
        P->EnterCreatorStage(false);
        P->UIState = 0;
        P->EnterMenuCamera(0);
        FadeIn = 0.f;
        return;
    }

    DrawRect(FondoScuro, 0, 0, Larghezza, H);
    DrawRect(RigaOro, Larghezza - 1, 0, 1, H);
    const int32 Base = Indice(Aspetto, TEXT("ProfiloAtelier"));
    const FString& Romano = Scheda(0)[1].Opzioni[Base];
    DrawRect(Oro, Margine, 28*S, 22*S, 2*S);
    Scrivi(P->bCreatorFromMirror ? TEXT("SPECCHIO") : TEXT("IL PORTATORE"), Margine + 32*S, 20*S, Spazio*.6f, .86f, Oro);
    Scrivi(P->bPad ? TEXT("LB / RB   Schede") : TEXT("Q / E   Schede"), Fine, 20*S, Spazio*.37f, .82f, Cenere, 2);
    Txt(FGolaNpcDB::SpecieName(Aspetto.Specie), Margine, 47*S, FM(), 1.65f, Avorio, 0, false);
    Scrivi(FString::Printf(TEXT("Profilo %s   ·   %d cm"), *Romano, FMath::RoundToInt(Aspetto.HeightCm())),
        Fine, 57*S, Spazio*.45f, 1.f, Avorio, 2);
    for (int32 I = 0; I < 6; ++I)
    {
        const float X = Margine + I * TabW;
        if (Tab == I) DrawRect(FLinearColor(.6f,.37f,.15f,.14f), X, TabY, TabW, 33*S);
        Scrivi(Titoli[I], X + TabW*.5f, TabY + 6*S, TabW - 8*S, .93f, Tab == I ? Oro : Cenere, 1);
        DrawRect(Tab == I ? Oro : RigaOro, X, TabY + 32*S, TabW, Tab == I ? 2*S : 1.f);
    }
    Box(W - 164*S, Margine, 138*S, 36*S, FondoScuro, RigaOro);
    Scrivi(FString(P->bPad ? TEXT("RS   ") : TEXT("V   ")) + (bVicino ? TEXT("Figura") : TEXT("Volto")),
        W - 95*S, Margine + 8*S, 128*S, .92f, Avorio, 1);

    if (Tab == 5)
    {
        // Ogni campione porta ai tre canali sRGB corrispondenti.
        for (int32 I = 0; I < 5; ++I)
        {
            const float X = Margine + I * Spazio / 5.f;
            const FString Nome = Righe[3*I].Nome.LeftChop(2);
            Box(X + 2*S, 153*S, Spazio / 5.f - 4*S, 27*S, Tinta(Aspetto, Nome), Riga / 3 == I ? Avorio : RigaOro);
            if (Click() && In(X, 153*S, Spazio / 5.f, 27*S)) Riga = 3*I;
        }
    }

    const int32 Prima = (FMath::Min(Riga, Totale - 1) / Visibili) * Visibili;
    const int32 Ultima = FMath::Min(Prima + Visibili, Totale);
    const float VX = Margine + .43f * Spazio, VW = Fine - VX;
    for (int32 I = Prima; I < Ultima; ++I)
    {
        const FCampo& Campo = Righe[I];
        const float Y = Inizio + (I - Prima) * Passo;
        const bool bDentro = In(Margine, Y, Spazio, Passo);
        if (bDentro && (bMouseMoved || Click()) && TrascinaFd.IsEmpty()) Riga = I;
        const bool bSel = I == Riga;
        if (bSel)
        {
            DrawRect(FLinearColor(.91f,.65f,.34f,.13f), Margine - 6*S, Y, Spazio + 12*S, Passo - 2*S);
            DrawRect(Oro, Margine - 6*S, Y, 2*S, Passo - 2*S);
        }
        Scrivi(Campo.Etichetta, Margine + 4*S, Y + 8*S, VX - Margine - 13*S, .93f, bSel ? Avorio : Cenere);
        const float V = Valore(Aspetto, Campo.Nome);
        if (Campo.Nome == TEXT("ProfiloAtelier"))
        {
            const float Quinto = VW / 5.f;
            for (int32 J = 0; J < 5; ++J)
            {
                const float X = VX + J * Quinto;
                Box(X + S, Y + 2*S, Quinto - 3*S, Passo - 7*S, J == Base ? Oro : FondoScuro, RigaOro);
                Scrivi(Campo.Opzioni[J], X + Quinto*.5f, Y + 7*S, Quinto - 4*S, .96f, J == Base ? FondoScuro : Avorio, 1);
                if (Click() && In(X, Y, Quinto, Passo)) { Profilo(Aspetto, J); P->ApplyLook(); }
            }
        }
        else if (!Campo.Opzioni.IsEmpty())
        {
            const int32 J = FMath::Clamp(FMath::RoundToInt(V), 0, Campo.Opzioni.Num() - 1);
            const FString Scelta = Campo.Nome == TEXT("Specie") ? FGolaNpcDB::SpecieName(Aspetto.Specie) : Campo.Opzioni[J];
            Scrivi(Scelta, VX + VW*.5f, Y + 8*S, VW - 44*S, .96f, bSel ? Oro : Avorio, 1);
            for (int32 Verso : { -1, 1 })
            {
                const float X = Verso < 0 ? VX + 6*S : Fine - 6*S;
                DrawLine(X, Y + 17*S, X - Verso * 5*S, Y + 12*S, Oro, 1.5f*S);
                DrawLine(X, Y + 17*S, X - Verso * 5*S, Y + 22*S, Oro, 1.5f*S);
            }
            if (Click() && In(VX, Y, VW, Passo)) Cambia(Campo, Mouse.X < VX + VW*.5f ? -1 : 1);
        }
        else
        {
            const float Barra = VW - 68*S, Centro = Y + 17*S;
            const float Quota = FMath::Clamp(V, 0.f, 1.f);
            const FLinearColor Tono = Tab == 5 ? (I % 3 == 0 ? FLinearColor(.93f,.30f,.24f)
                : I % 3 == 1 ? FLinearColor(.36f,.81f,.46f) : FLinearColor(.33f,.59f,.94f)) : Oro;
            DrawRect(FLinearColor(1,1,1,.17f), VX, Centro - S, Barra, 2*S);
            DrawRect(Tono, VX, Centro - S, Barra * Quota, 2*S);
            DrawRect(Cenere, VX + Barra*.5f, Centro - 3*S, S, 6*S);
            Circle(VX + Barra * Quota, Centro, (bSel ? 6.f : 4.f) * S, bSel ? Avorio : Tono, 4);
            const FString Numero = Campo.Nome == TEXT("Altezza")
                ? FString::Printf(TEXT("%d cm"), FMath::RoundToInt(Aspetto.HeightCm()))
                : FString::FromInt(FMath::RoundToInt(Quota * (Tab == 5 ? 255.f : 100.f)));
            Scrivi(Numero, Fine, Y + 8*S, 60*S, .9f, bSel ? Oro : Avorio, 2);
            if (Click() && In(VX - 6*S, Y, Barra + 12*S, Passo)) TrascinaFd = Campo.Nome;
            if (TrascinaFd == Campo.Nome)
            {
                const float Scala = Tab == 5 ? 255.f : 100.f;
                const float Nuovo = FMath::RoundToFloat(FMath::Clamp(float(Mouse.X - VX) / Barra, 0.f, 1.f) * Scala) / Scala;
                if (!FMath::IsNearlyEqual(Nuovo, V)) { Imposta(Aspetto, Campo.Nome, Nuovo); P->ApplyLook(); }
                Riga = I;
            }
        }
    }
    if (Totale > Visibili)
    {
        const float Binario = Visibili * Passo;
        DrawRect(RigaOro, Fine + 11*S, Inizio, 2*S, Binario);
        DrawRect(Oro, Fine + 11*S, Inizio + Binario * Prima / Totale, 2*S, Binario * (Ultima - Prima) / Totale);
        if (Click() && In(Fine + 5*S, Inizio, 15*S, Binario))
            Riga = FMath::Clamp(FMath::FloorToInt(float(Mouse.Y - Inizio) * Totale / Binario), 0, Totale - 1);
    }
    DrawRect(RigaOro, Margine, Fondo, Spazio, 1);
    const FString PosizioneRiga = FString::Printf(TEXT("%d / %d"), FMath::Min(Riga + 1, Totale), Totale);
    Scrivi(PosizioneRiga, Fine, Fondo + 8*S, 66*S, .8f, Oro, 2);
    FString Nota = P->bPad ? TEXT("Croce per scegliere e modificare   ·   LT per affinare")
                            : TEXT("Frecce per scegliere e modificare   ·   Maiusc per affinare");
    if (Tab == 0) Nota = TEXT("Cambiando specie o profilo riapplichi i valori iniziali.");
    if (Tab == 4 && Indice(Aspetto, TEXT("Cappuccio"))) Nota = TEXT("Il cappuccio copre capelli, corna, diadema e orecchini.");
    Scrivi(Nota, Margine, Fondo + 8*S, Spazio - 74*S, .82f, Cenere);
    Scrivi(P->bPad ? TEXT("Y   Casuale         X   Ripristina profilo         Leva destra   Ruota")
        : TEXT("R   Casuale         F   Ripristina profilo         Z / C   Ruota"),
        Margine, Fondo + 35*S, Spazio, .9f, Avorio);
    if (bMouseMoved && In(Margine, PulsanteY, Spazio, 48*S)) Riga = Totale;
    const bool bScelto = Riga == Totale;
    Box(Margine, PulsanteY, Spazio, 48*S, bScelto ? Oro : FLinearColor(.29f,.19f,.10f,.6f), Oro);
    const FString Azione = P->bCreatorFromMirror ? TEXT("CONFERMA ASPETTO") : TEXT("INIZIA IL VIAGGIO");
    Scrivi(Azione, Margine + Spazio*.5f, PulsanteY + 13*S, Spazio - 28*S, 1.06f, bScelto ? FondoScuro : Avorio, 1);
    Scrivi(P->bPad ? TEXT("B   Indietro") : TEXT("Esc   Indietro"), Margine, H - 34*S, Spazio*.44f, .84f, Cenere);
    Scrivi(FString(P->bPad ? TEXT("A   ") : TEXT("Invio   ")) + (bScelto ? TEXT("Conferma") : TEXT("Vai alla conferma")),
        Fine, H - 34*S, Spazio*.54f, .84f, Avorio, 2);
    extern bool GolaPgInPreparazione(AGolaCharacter*);
    if (GolaPgInPreparazione(P))
    {
        DrawRect(FLinearColor(.015f,.023f,.029f,1.f), Larghezza, 0, W - Larghezza, H);
        Scrivi(TEXT("Preparazione dei materiali…"), (W + Larghezza)*.5f, H*.5f - 10*S,
            W - Larghezza - 2*Margine, 1.15f, Oro, 1);
    }
    if (bStart)
    {
        Vista = INDEX_NONE;
        TrascinaFd.Empty();
        P->CloseCreator(true);
        GolaDubbioInizio(GM);
        GM->SaveGame(TEXT("nuovo portatore"));
        if (!P->bCreatorFromMirror)
        {
            GolaTracciaInizio(false);
            FadeIn = 0.f;
            P->PlayT = 0.f;
            TipsDone.Empty();
            GM->ShowArea(TEXT("SOGLIA"), TEXT("la città sull'orlo dell'Abisso"));
        }
    }
}

// ---------------------------------------------------------------- COMANDI
void AGolaHUD::DrawControls(float W, float H) {
	DrawRect(FLinearColor(0, 0, 0, 0.75f), 0, 0, W, H);
	const float PW = FMath::Min(W * 0.8f, 900 * S), PH = H * 0.8f, PX = (W - PW) * 0.5f, PY = H * 0.1f;
	Box(PX, PY, PW, PH, CPanel, CEdge);
	Txt(TEXT("COMANDI"), PX + PW * 0.5f, PY + 18 * S, FM(), 1.3f, CGold, 1);
	struct FR { const TCHAR* What; const TCHAR* Kb; const TCHAR* Pad; };
	static const FR R[] = {
		{ TEXT("Muoversi"), TEXT("W A S D  oppure  frecce"), TEXT("levetta sinistra") }, { TEXT("Girare la visuale"), TEXT("mouse"), TEXT("levetta destra") },
		{ TEXT("Colpo leggero  (verso il nemico mentre ti colpisce: PARATA)"), TEXT("clic sinistro"), TEXT("Quadrato") }, { TEXT("Colpo forte  (tieni premuto: carica a 3 livelli)"), TEXT("R"), TEXT("Triangolo") }, { TEXT("Magia / scudo / arco"), TEXT("clic destro (tieni premuto)"), TEXT("L2 (tieni premuto)") },
		{ TEXT("Schivare  (all'ultimo: schivata perfetta; poi attacca: affondo; premi di nuovo: un'altra)"), TEXT("Spazio"), TEXT("X") }, { TEXT("Correre  (tieni premuto; attacca correndo: fendente in corsa)"), TEXT("Ctrl / tieni Spazio"), TEXT("tieni R1") }, { TEXT("Parlare / usare / aprire"), TEXT("E"), TEXT("Cerchio") },
		{ TEXT("Afferrare / strappo col rampino"), TEXT("Q"), TEXT("L1 + Cerchio") }, { TEXT("Erba curativa"), TEXT("H"), TEXT("croce su") },
		{ TEXT("Acqua benedetta (sete)"), TEXT("J"), TEXT("croce giù") }, { TEXT("Doni del Grigiore"), TEXT("Shift,  F,  G"), TEXT("L1+Quadrato,  L1+Triangolo,  L3") },
		{ TEXT("Abilità"), TEXT("K"), TEXT("View") }, { TEXT("Mossa speciale (cambia con l arma)"), TEXT("X"), TEXT("L1") }, { TEXT("Modalità (Berserk, Furtiva...)"), TEXT("T"), TEXT("L3 + R3") }, { TEXT("Bussola di sangue"), TEXT("B"), TEXT("—") },
		{ TEXT("Prima / terza persona"), TEXT("V"), TEXT("R3") }, { TEXT("Aggancia il nemico"), TEXT("Tab  o  rotellina"), TEXT("R2") }, { TEXT("Pausa"), TEXT("Esc"), TEXT("Options") },
		{ TEXT("Risposte nei dialoghi"), TEXT("frecce + E  (o 1-4)"), TEXT("frecce + Cerchio") },
		{ TEXT("Personaggio ed equipaggiamento"), TEXT("C"), TEXT("View") }, { TEXT("Inventario  (Tab: armi, mappa)"), TEXT("I"), TEXT("—") },
		{ TEXT("Richiama / lascia la cavalcatura"), TEXT("1"), TEXT("—") }, { TEXT("Diario e bestiario"), TEXT("L"), TEXT("Pausa, poi Y") }, { TEXT("Menu di prova (aree, monete, nemici)"), TEXT("F10"), TEXT("—") } };
	const float C0 = PX + 40 * S, C1 = PX + PW * 0.42f, C2 = PX + PW * 0.72f;
	Txt(TEXT("tastiera e mouse"), C1, PY + 62 * S, FS(), 1.05f, P->bPad ? CDim : CGold); Txt(TEXT("controller"), C2, PY + 62 * S, FS(), 1.05f, P->bPad ? CGold : CDim);
	const float RH = FMath::Min(30.f * S, (PH - 140 * S) / UE_ARRAY_COUNT(R));
	for (int i = 0; i < (int)UE_ARRAY_COUNT(R); i++) { const float Y = PY + 92 * S + i * RH; if (i % 2 == 0) DrawRect(FLinearColor(1, 1, 1, 0.03f), PX + 20 * S, Y - 3 * S, PW - 40 * S, RH);
		Txt(R[i].What, C0, Y, FS(), 1.1f, CText); Txt(R[i].Kb, C1, Y, FS(), 1.1f, P->bPad ? CDim : FLinearColor::White); Txt(R[i].Pad, C2, Y, FS(), 1.1f, P->bPad ? FLinearColor::White : CDim); }
	Txt(FString::Printf(TEXT("%s chiudi"), *K(TEXT("indietro"))), PX + PW * 0.5f, PY + PH - 34 * S, FS(), 1.05f, CDim, 1);
}

// ---------------------------------------------------------------- OPZIONI (dalla pausa: volumi, doppiaggio, scossa, dimensione interfaccia)
void AGolaHUD::DrawOptions(float W, float H) {
	FGolaOpt& O = FGolaOpt::Get(); const int32 N = 7;
	const float PW = 560 * S, PH = 470 * S, PX = (W - PW) * 0.5f, PY = (H - PH) * 0.5f;
	Box(PX, PY, PW, PH, CPanel, CEdge); Txt(TEXT("OPZIONI"), PX + PW * 0.5f, PY + 18 * S, FM(), 1.3f, CGold, 1);
	if (Down()) OptSel = (OptSel + 1) % N; if (Up()) OptSel = (OptSel + N - 1) % N;
	const int32 Dx = (Right() ? 1 : 0) - (Left() ? 1 : 0); bool bGo = Confirm(); bool bChanged = false;
	float* Vals[] = { &O.Sfx, &O.Voci, &O.Ambiente, nullptr, &O.Scossa, &O.Interfaccia, nullptr };
	static const TCHAR* Nm[] = { TEXT("Effetti sonori"), TEXT("Volume delle voci"), TEXT("Suoni d'ambiente"), TEXT("Doppiaggio"), TEXT("Scossa della camera"), TEXT("Dimensione interfaccia"), TEXT("Indietro") };
	for (int32 i = 0; i < N; i++) { const float Y = PY + 74 * S + i * 52 * S; const bool bSel = i == OptSel;
		if (bMouseMoved && In(PX + 20 * S, Y - 6 * S, PW - 40 * S, 42 * S)) OptSel = i;
		const bool bClick = Click() && In(PX + 20 * S, Y - 6 * S, PW - 40 * S, 42 * S);
		if (bSel) DrawRect(FLinearColor(0.96f, 0.78f, 0.42f, 0.15f), PX + 20 * S, Y - 6 * S, PW - 40 * S, 42 * S);
		Txt(Nm[i], PX + 40 * S, Y, FM(), 1.05f, bSel ? FLinearColor::White : CDim);
		const float BX = PX + PW * 0.52f, BW = PW * 0.36f;
		if (Vals[i]) { const bool bUI = i == 5; const float Lo = bUI ? 0.8f : 0.f, Hi = bUI ? 1.3f : 1.f, St = bUI ? 0.05f : 0.1f;
			if (bSel && Dx) { *Vals[i] = FMath::Clamp(FMath::RoundToFloat((*Vals[i] + Dx * St) / St) * St, Lo, Hi); bChanged = true; }
			if (bClick) { const float MX = Mouse.X; if (MX >= BX && MX <= BX + BW) { *Vals[i] = FMath::Clamp(Lo + (Hi - Lo) * (MX - BX) / BW, Lo, Hi); bChanged = true; } OptSel = i; }
			const float T = (*Vals[i] - Lo) / (Hi - Lo);
			DrawRect(FLinearColor(1, 1, 1, 0.08f), BX, Y + 8 * S, BW, 10 * S); DrawRect(bSel ? CGold : FLinearColor(0.7f, 0.6f, 0.4f, 0.8f), BX, Y + 8 * S, BW * T, 10 * S);
			Txt(FString::Printf(TEXT("%d%%"), FMath::RoundToInt(*Vals[i] * 100)), BX + BW + 12 * S, Y, FS(), 1.05f, bSel ? FLinearColor::White : CDim); }
		else if (i == 3) { if ((bSel && (Dx || bGo)) || bClick) { O.bVoci = !O.bVoci; bChanged = true; bGo = false; OptSel = i; }
			Txt(O.bVoci ? TEXT("< Attivo >") : TEXT("< Solo sottotitoli >"), BX, Y, FM(), 1.05f, bSel ? FLinearColor::White : CDim); }
		else if ((bSel && bGo) || bClick) { bOptions = false; O.Save(); return; } }
	if (bChanged) { O.Clamp(); O.Save(); if (OptSel == 0) GolaSfx2D(this, TEXT("Cassa"), 0.6f); if (GM->Ambient) GM->Ambient->SetVolumeMultiplier(0.55f * O.Ambiente); if (GM->AmbientBrace) GM->AmbientBrace->SetVolumeMultiplier(O.Ambiente); if (!O.bVoci && GM->VoiceAC) GM->VoiceAC->Stop(); }
	Txt(TEXT("frecce sinistra/destra per regolare — salvato subito"), PX + PW * 0.5f, PY + PH - 34 * S, FS(), 1.f, CDim, 1);
	if (Back()) { bOptions = false; O.Save(); }
}

// ---------------------------------------------------------------- MINIGIOCO: LA ZUPPA DI SALE DOLCE (con Mira)
// Tre fasi: 1) TAGLIA — premi Conferma quando l'ago è nella zona verde (5 tagli)  2) MESCOLA — premi la freccia giusta prima che svanisca (10 giri)
// 3) FUOCO — tieni la fiamma nella zona giusta per 6 secondi, battendo Conferma (la fiamma cala da sola). Punti 0..21 -> 1..3 stelle.
void AGolaHUD::DrawCucina(float W, float H) {
	const float Dt = GetWorld()->GetDeltaSeconds();
	DrawRect(FLinearColor(0, 0, 0, 0.7f), 0, 0, W, H);
	const float PW = 720 * S, PH = 420 * S, PX = (W - PW) * 0.5f, PY = (H - PH) * 0.5f; Box(PX, PY, PW, PH, CPanel, CEdge);
	static const TCHAR* Fasi[] = { TEXT("1 · TAGLIA"), TEXT("2 · MESCOLA"), TEXT("3 · FUOCO") };
	Txt(TEXT("LA ZUPPA DI SALE DOLCE"), PX + PW * 0.5f, PY + 16 * S, FM(), 1.3f, CGold, 1);
	Txt(FString::Printf(TEXT("%s      punti %d"), Fasi[FMath::Clamp(GM->CuocaFase, 0, 2)], GM->CuocaPunti), PX + PW * 0.5f, PY + 52 * S, FS(), 1.1f, CText, 1);
	const float BX = PX + 60 * S, BW = PW - 120 * S, BY = PY + 190 * S, BH = 34 * S;
	GM->CuocaT += Dt;
	if (GM->CuocaFase == 0) {   // TAGLIA: ago che va avanti e indietro, sempre più veloce
		const float Sp = 1.2f + GM->CuocaPassi * 0.35f; GM->CuocaAgo = 0.5f + 0.5f * FMath::Sin(GM->CuocaT * Sp * PI);
		const float Z0 = 0.42f - GM->CuocaPassi * 0.02f, Z1 = 0.58f + GM->CuocaPassi * 0.0f;
		DrawRect(FLinearColor(1, 1, 1, 0.08f), BX, BY, BW, BH); DrawRect(FLinearColor(0.3f, 0.8f, 0.35f, 0.6f), BX + BW * Z0, BY, BW * (Z1 - Z0), BH); DrawRect(FLinearColor::White, BX + BW * GM->CuocaAgo - 2 * S, BY - 8 * S, 4 * S, BH + 16 * S);
		Txt(FString::Printf(TEXT("Taglia il fungo lucente: Conferma nella zona verde (%d / 5)"), GM->CuocaPassi), PX + PW * 0.5f, BY + 60 * S, FS(), 1.05f, CDim, 1);
		if (Confirm()) { const bool bOk = GM->CuocaAgo >= Z0 && GM->CuocaAgo <= Z1; if (bOk) GM->CuocaPunti += 1; GolaSfx2D(this, bOk ? TEXT("Colpo_Metallo") : TEXT("Blocco"), 0.6f, bOk ? 1.3f : 0.8f);
			if (++GM->CuocaPassi >= 5) { GM->CuocaFase = 1; GM->CuocaPassi = 0; GM->CuocaT = 0.f; GM->CuocaAttesa = FMath::RandRange(0, 1); } }
	} else if (GM->CuocaFase == 1) {   // MESCOLA: compare una freccia, hai poco tempo per premerla
		const float Win = FMath::Max(0.45f, 1.1f - GM->CuocaPassi * 0.06f); const float Resto = Win - GM->CuocaT;
		Txt(GM->CuocaAttesa == 0 ? TEXT("◄  SINISTRA") : TEXT("DESTRA  ►"), PX + PW * 0.5f, BY - 10 * S, FL(), 1.2f, FLinearColor(1.f, 0.85f, 0.4f), 1);
		DrawRect(FLinearColor(1, 1, 1, 0.08f), BX, BY + 50 * S, BW, 10 * S); DrawRect(CGold, BX, BY + 50 * S, BW * FMath::Clamp(Resto / Win, 0.f, 1.f), 10 * S);
		Txt(FString::Printf(TEXT("Mescola: premi la freccia giusta (%d / 10)"), GM->CuocaPassi), PX + PW * 0.5f, BY + 80 * S, FS(), 1.05f, CDim, 1);
		const bool bL = Left(), bR = Right();
		if (bL || bR || Resto <= 0.f) { const bool bOk = (bL && GM->CuocaAttesa == 0) || (bR && GM->CuocaAttesa == 1); if (bOk) GM->CuocaPunti += 1; GolaSfx2D(this, bOk ? TEXT("Pozione") : TEXT("Blocco"), 0.5f, bOk ? 1.2f : 0.7f);
			GM->CuocaT = 0.f; GM->CuocaAttesa = FMath::RandRange(0, 1); if (++GM->CuocaPassi >= 10) { GM->CuocaFase = 2; GM->CuocaPassi = 0; GM->CuocaFuoco = 0.3f; GM->CuocaInZona = 0.f; GM->CuocaT = 0.f; } }
	} else {   // FUOCO: la fiamma cala, ogni Conferma la alza; stai nella zona per 6 secondi su 12
		GM->CuocaFuoco = FMath::Clamp(GM->CuocaFuoco - Dt * 0.22f, 0.f, 1.f); if (Confirm()) GM->CuocaFuoco = FMath::Min(1.f, GM->CuocaFuoco + 0.12f);
		const bool bIn = GM->CuocaFuoco >= 0.55f && GM->CuocaFuoco <= 0.75f; if (bIn) GM->CuocaInZona += Dt;
		DrawRect(FLinearColor(1, 1, 1, 0.08f), BX, BY, BW, BH); DrawRect(FLinearColor(0.3f, 0.8f, 0.35f, 0.5f), BX + BW * 0.55f, BY, BW * 0.2f, BH); DrawRect(FLinearColor(1.f, 0.45f, 0.1f, 0.9f), BX, BY + 8 * S, BW * GM->CuocaFuoco, BH - 16 * S);
		Txt(FString::Printf(TEXT("Fuoco: batti Conferma per tenerlo nella zona verde — %.1f / 6 s (restano %.0f s)"), GM->CuocaInZona, FMath::Max(0.f, 12.f - GM->CuocaT)), PX + PW * 0.5f, BY + 60 * S, FS(), 1.05f, CDim, 1);
		if (GM->CuocaInZona >= 6.f || GM->CuocaT >= 12.f) { GM->CuocaPunti += FMath::RoundToInt(FMath::Min(6.f, GM->CuocaInZona)); GM->CuocaFine(); }
	}
	Txt(TEXT("Mira ti guarda le mani e trattiene una risata."), PX + PW * 0.5f, PY + PH - 40 * S, FS(), 1.f, CDim, 1);
}

// ---------------------------------------------------------------- PESCA (stile Dark Cloud)
void AGolaHUD::DrawPesca(float W, float H) {
	const float Dt = GetWorld()->GetDeltaSeconds(); if (!P) return;
	DrawRect(FLinearColor(0, 0, 0, 0.55f), 0, 0, W, H);
	const float PW = 760 * S, PH = 470 * S, PX = (W - PW) * 0.5f, PY = (H - PH) * 0.5f; Box(PX, PY, PW, PH, CPanel, CEdge);
	Txt(GM->PescaLuogo > 0 ? TEXT("LAGO DELL'AVAMPOSTO — pesci rari") : TEXT("STAGNO DEL SALE"), PX + PW * 0.5f, PY + 16 * S, FM(), 1.3f, CGold, 1);
	Txt(FString::Printf(TEXT("Punti Pesca: %d      Monete: %d"), GM->PuntiPesca, P->Monete), PX + PW * 0.5f, PY + 50 * S, FS(), 1.05f, CText, 1);
	int32& F = GM->PescaFase; int32& Sel = GM->PescaSel;
	auto Lista = [&](const TArray<FString>& Rows, float Y0, int32 Per) -> int32 {   // ritorna l'indice confermato o -1
		const int32 N = Rows.Num(); if (!N) return -1; if (Down()) Sel = (Sel + 1) % N; if (Up()) Sel = (Sel + N - 1) % N; Sel = FMath::Clamp(Sel, 0, N - 1);
		const int32 First = FMath::Clamp(Sel - Per / 2, 0, FMath::Max(0, N - Per)); int32 Go = -1;
		for (int32 i = First; i < FMath::Min(N, First + Per); i++) { const float Y = Y0 + (i - First) * 30 * S; const bool b = i == Sel;
			if (bMouseMoved && In(PX + 30 * S, Y - 4 * S, PW - 60 * S, 28 * S)) Sel = i; if (Click() && In(PX + 30 * S, Y - 4 * S, PW - 60 * S, 28 * S)) { Sel = i; Go = i; }
			if (b) DrawRect(FLinearColor(0.96f, 0.78f, 0.42f, 0.15f), PX + 30 * S, Y - 4 * S, PW - 60 * S, 28 * S);
			Txt(Rows[i], PX + 50 * S, Y, FS(), 1.1f, b ? FLinearColor::White : CDim); }
		if (Confirm()) Go = Sel; return Go; };
	const float Y0 = PY + 92 * S;
	if (F == -1) {   // cartello del pescatore
		TArray<FString> R = { TEXT("Pesca"), TEXT("Compra esche"), TEXT("Scambia Punti Pesca"), TEXT("Registro"), TEXT("Vai via") };
		const int32 G = Lista(R, Y0, 6);
		if (G == 0) { F = 0; Sel = 0; } else if (G == 1) { F = 6; Sel = 0; } else if (G == 2) { F = 4; Sel = 0; } else if (G == 3) { F = 5; Sel = 0; } else if (G == 4 || Back()) GM->CloseMenu();
	} else if (F == 0 || F == 6) {   // scegli esca / compra esche
		TArray<FString> R; for (int32 i = 0; i < AGolaGameMode::PescaNumEsche(); i++) { const FString N = AGolaGameMode::PescaEscaNome(i);
			R.Add(F == 0 ? FString::Printf(TEXT("%s   (hai %d)"), *N, GM->Esche.FindRef(N)) : FString::Printf(TEXT("%s x5   %d monete   (hai %d)"), *N, AGolaGameMode::PescaEscaPrezzo(i) * 5, GM->Esche.FindRef(N))); }
		Txt(F == 0 ? TEXT("Scegli l'esca: decide chi abbocca.") : TEXT("Il pescatore vende esche a mazzetti da cinque."), PX + PW * 0.5f, PY + PH - 40 * S, FS(), 1.f, CDim, 1);
		const int32 G = Lista(R, Y0, 8);
		if (G >= 0) { if (F == 6) GM->PescaCompraEsca(G, P); else GM->PescaLancia(G); }
		if (Back()) { F = -1; Sel = 0; }
	} else if (F == 1 || F == 2) {   // attesa e recupero
		const bool bPrem = Confirm() || Click(); const bool bTieni = Held({ EKeys::Enter, EKeys::SpaceBar, EKeys::Gamepad_FaceButton_Bottom, EKeys::LeftMouseButton });
		const int32 Sterzo = (Held({ EKeys::A, EKeys::Left, EKeys::Gamepad_LeftStick_Left, EKeys::Gamepad_DPad_Left }) ? -1 : 0) + (Held({ EKeys::D, EKeys::Right, EKeys::Gamepad_LeftStick_Right, EKeys::Gamepad_DPad_Right }) ? 1 : 0);
		GM->PescaTick(Dt, bPrem, bTieni, Sterzo);
		const float CX = PX + PW * 0.5f, WY = PY + 230 * S;
		DrawRect(FLinearColor(0.05f, 0.14f, 0.2f, 0.9f), PX + 40 * S, WY, PW - 80 * S, 120 * S);   // acqua
		if (F == 1) {
			const float Bob = GM->PescaMorso ? 22.f : GM->PescaFinta > 0.f ? 6.f * FMath::Sin(GM->PescaT * 40.f) : 2.f * FMath::Sin(GM->PescaT * 3.f);
			DrawRect(FLinearColor(0.9f, 0.2f, 0.15f), CX - 6 * S, WY + 30 * S + Bob * S, 12 * S, 16 * S); DrawRect(FLinearColor::White, CX - 6 * S, WY + 46 * S + Bob * S, 12 * S, 8 * S);
			Txt(GM->PescaMorso ? TEXT("ORA!  Conferma!") : TEXT("Aspetta che il galleggiante vada giù... non farti ingannare dai tremolii."), CX, PY + 150 * S, GM->PescaMorso ? FL() : FS(), 1.1f, GM->PescaMorso ? FLinearColor(1.f, 0.85f, 0.4f) : CDim, 1);
		} else {   // barra di tensione e distanza
			const float BX = PX + 60 * S, BW = PW - 120 * S, BY = PY + 150 * S;
			DrawRect(FLinearColor(1, 1, 1, 0.08f), BX, BY, BW, 22 * S); DrawRect(FLinearColor(0.85f, 0.2f, 0.15f, 0.45f), BX + BW * 0.85f, BY, BW * 0.15f, 22 * S);
			DrawRect(FLinearColor(0.3f, 0.9f, 0.35f, 0.25f), BX + BW * 0.45f, BY, BW * 0.35f, 22 * S);   // la zona verde
			const FLinearColor TC = GM->PescaTensione > 0.85f ? FLinearColor(1.f, 0.25f, 0.2f) : GM->PescaTensione < 0.15f ? FLinearColor(0.5f, 0.6f, 0.9f) : FLinearColor(0.4f, 0.85f, 0.4f);
			DrawRect(TC, BX, BY + 4 * S, BW * GM->PescaTensione, 14 * S);
			Txt(TEXT("TENSIONE"), BX, BY - 22 * S, FS(), 0.95f, CDim);
			{ const float Pr = GM->PescaLottaT > 0.f ? GM->PescaVerdeT / GM->PescaLottaT : 0.f; Txt(FString::Printf(TEXT("zona verde %d%%%s"), FMath::RoundToInt(Pr * 100.f), Pr >= 0.6f ? TEXT("  ★ perfetto") : TEXT("")), BX + BW, BY - 22 * S, FS(), 0.9f, Pr >= 0.6f ? CGold : CDim, 2);
			  DrawRect(FLinearColor(1, 1, 1, 0.08f), BX, BY + 28 * S, BW, 6 * S); DrawRect(GM->PescaStancoT > 0.f ? CGold : FLinearColor(0.9f, 0.6f, 0.2f), BX, BY + 28 * S, BW * (GM->PescaStancoT > 0.f ? 1.f : GM->PescaStanco), 6 * S); Txt(TEXT("fatica del pesce"), BX, BY + 36 * S, FS(), 0.75f, CDim); }
			// l'ombra del pesce che tira di lato, con la freccia; il salto fuori dall'acqua
			{ const float SX0 = PX + PW * 0.5f + GM->PescaX * (PW * 0.35f); const float SY0 = WY + 60 * S; const float Sz = FMath::Clamp(GM->PescaCm / 3.f, 14.f, 70.f) * S;
			  const bool bSalta = GM->PescaSaltoT > 0.f; const float Up = bSalta ? FMath::Sin((0.6f - GM->PescaSaltoT) / 0.6f * PI) * 70.f * S : 0.f;
			  DrawRect(FLinearColor(0.02f, 0.05f, 0.08f, bSalta ? 0.4f : 0.85f), SX0 - Sz * 0.5f, SY0 - Sz * 0.2f, Sz, Sz * 0.4f);
			  if (bSalta) DrawRect(FLinearColor(0.75f, 0.8f, 0.85f), SX0 - Sz * 0.5f, SY0 - Sz * 0.3f - Up, Sz, Sz * 0.4f);
			  if (GM->PescaStancoT <= 0.f) Txt(GM->PescaDir > 0 ? TEXT("►►") : TEXT("◄◄"), SX0, SY0 - Sz * 0.6f - 18 * S, FM(), 1.f, FLinearColor(1.f, 0.85f, 0.4f), 1);
			  DrawLine(PX + PW * 0.5f, PY + 205 * S, SX0, SY0 - Up, FLinearColor(0.85f, 0.85f, 0.85f, 0.6f), 1.5f * S); }
			if (GM->PescaAvvisoT > 0.f) Txt(TEXT("STA PER SALTARE — MOLLA!"), PX + PW * 0.5f, WY - 26 * S, FL(), 1.f, FLinearColor(1.f, 0.35f, 0.25f), 1);
			else if (GM->PescaStancoT > 0.f) Txt(TEXT("È STANCO — TIRA!"), PX + PW * 0.5f, WY - 26 * S, FL(), 1.f, CGold, 1);
			const float FX = PX + 60 * S + (PW - 160 * S) * GM->PescaDist; DrawRect(FLinearColor(0.75f, 0.8f, 0.85f), FX, WY + 50 * S + 8.f * FMath::Sin(GM->PescaT * 9.f) * S, 40 * S, 14 * S);
			DrawRect(FLinearColor(0.8f, 0.8f, 0.8f, 0.6f), PX + 60 * S, WY + 56 * S, FX - (PX + 60 * S), 2 * S);
			Txt(GM->PescaColpo > 0.f ? TEXT("STRATTONA! Molla!") : TEXT("Tieni premuto Conferma per tirare · A/D o frecce: tira dalla parte OPPOSTA al pesce · resta nella zona verde"), PX + PW * 0.5f, WY + 140 * S, FS(), 1.05f, GM->PescaColpo > 0.f ? FLinearColor(1.f, 0.5f, 0.3f) : CDim, 1);
		}
	} else if (F == 3) {   // esito
		Txt(GM->PescaEsito ? GM->PescaUltimo : FString(TEXT("Niente, stavolta.")), PX + PW * 0.5f, PY + 200 * S, FM(), 1.1f, GM->PescaEsito ? CGold : CDim, 1);
		Txt(GM->bPescaRilasciabile ? TEXT("Conferma: lancia ancora   ·   R / △: rimettilo in acqua (+onore)   ·   Indietro: cartello") : TEXT("Conferma: lancia ancora   ·   Indietro: cartello"), PX + PW * 0.5f, PY + PH - 40 * S, FS(), 1.f, CDim, 1);
		if (GM->bPescaRilasciabile && JP({ EKeys::R, EKeys::Gamepad_FaceButton_Top })) GM->PescaRilascia();
		if (Confirm() || Click()) { if (!GM->PescaLancia(GM->PescaEsca)) { F = 0; Sel = 0; } } else if (Back()) { F = -1; Sel = 0; }
	} else if (F == 4) {   // scambio
		TArray<FString> R; for (int32 i = 0; i < AGolaGameMode::PescaNumPremi(); i++) R.Add(FString::Printf(TEXT("%s   %d PP"), *AGolaGameMode::PescaPremioNome(i), AGolaGameMode::PescaPremioCosto(i)));
		const int32 G = Lista(R, Y0, 10); if (G >= 0) GM->PescaScambia(G, P); if (Back()) { F = -1; Sel = 0; }
	} else {   // registro
		TArray<FString> R; for (int32 i = 0; i < AGolaGameMode::PescaNumPesci(); i++) R.Add(GM->PescaRegistroRiga(i));
		Lista(R, Y0, 10); Txt(FString::Printf(TEXT("Re dello Stagno pescati: %d"), GM->ReStagno), PX + PW * 0.5f, PY + PH - 40 * S, FS(), 1.f, CGold, 1); if (Back() || Confirm()) { F = -1; Sel = 0; }
	}
}

// ---------------------------------------------------------------- TAVERNA DEL MULO ZOPPO
void AGolaHUD::DrawTaverna(float W, float H) {
	if (!P) return;
	DrawRect(FLinearColor(0, 0, 0, 0.55f), 0, 0, W, H);
	const float PW = 760 * S, PH = 470 * S, PX = (W - PW) * 0.5f, PY = (H - PH) * 0.5f; Box(PX, PY, PW, PH, CPanel, CEdge);
	Txt(TEXT("TAVERNA DEL MULO ZOPPO"), PX + PW * 0.5f, PY + 16 * S, FM(), 1.3f, CGold, 1);
	Txt(FString::Printf(TEXT("Monete: %d%s"), P->Monete, GM->CiboT > 0.f ? *FString::Printf(TEXT("      in corpo: %s (%.0f s)"), *GM->CiboNome, GM->CiboT) : TEXT("")), PX + PW * 0.5f, PY + 50 * S, FS(), 1.05f, CText, 1);
	const int32 N = AGolaGameMode::TavernaNum() + 1; int32& Sel = GM->MenuSel;
	if (Down()) Sel = (Sel + 1) % N; if (Up()) Sel = (Sel + N - 1) % N; Sel = FMath::Clamp(Sel, 0, N - 1);
	int32 Go = -1;
	for (int32 i = 0; i < N; i++) { const float Y = PY + 88 * S + i * 30 * S; const bool b = i == Sel;
		if (bMouseMoved && In(PX + 30 * S, Y - 4 * S, PW - 60 * S, 28 * S)) Sel = i; if (Click() && In(PX + 30 * S, Y - 4 * S, PW - 60 * S, 28 * S)) { Sel = i; Go = i; }
		if (b) DrawRect(FLinearColor(0.96f, 0.78f, 0.42f, 0.15f), PX + 30 * S, Y - 4 * S, PW - 60 * S, 28 * S);
		Txt(i < N - 1 ? GM->TavernaRiga(i) : FString(TEXT("Vai via")), PX + 50 * S, Y, FS(), 1.1f, b ? FLinearColor::White : CDim); }
	if (Sel < N - 1) Txt(AGolaGameMode::TavernaDesc(Sel), PX + PW * 0.5f, PY + PH - 40 * S, FS(), 1.f, CDim, 1);
	if (Confirm()) Go = Sel;
	if (Go >= 0) { if (Go == N - 1) GM->CloseMenu(); else GM->TavernaOrdina(Go, P); }
	if (Back()) GM->CloseMenu();
}

// ---------------------------------------------------------------- MENU ARMI (stile Dark Cloud)
// Sinistra: elenco armi (WHP, livello). Destra: scheda con barre (Attacco, Resistenza, Velocità, Magia, 6 elementi, 6 anti-famiglia),
// ABS verso il prossimo +1, gli slot (1 BLU per la sfera + normali, x2 evidenziati) e i rami di evoluzione con le barre di avanzamento.
// Colonna 0 = elenco armi (Conferma = impugna). Colonna 1 = Borsa accessori (Conferma = incastona nell'arma selezionata, per sempre).
// Tasto R (o Y) = sciogli in sfera di sintesi (dal +5).
void AGolaHUD::DrawArmi(float W, float H) {
	if (!P) return;
	DrawRect(FLinearColor(0, 0, 0, 0.72f), 0, 0, W, H);
	const float PW = 1100 * S, PH = 640 * S, PX = (W - PW) * 0.5f, PY = (H - PH) * 0.5f; PannelloDC(PX, PY, PW, PH, FLinearColor(0.1f, 0.22f, 0.55f));   // come il menu dell'arma di Dark Cloud: pannello blu, lista arancio, borsa verde
	Txt(TEXT("ARMI"), PX + 24 * S, PY + 14 * S, FM(), 1.3f, CGold); Txt(TEXT("L1 / R1 (Tab):  altre schede"), PX + PW - 24 * S, PY + 20 * S, FS(), 0.9f, CDim, 2);
	Txt(TEXT("Conferma: EQUIP / ATTACH   ·   Sinistra/Destra: armi ↔ borsa   ·   R: STATUS BREAK in sfera (+5)   ·   polveri e sostanze: dal menu OGGETTI   ·   Indietro: chiudi"), PX + PW * 0.5f, PY + PH - 30 * S, FS(), 0.95f, CDim, 1);
	if (P->Armi.Num() == 0) { Txt(TEXT("Nessuna arma."), PX + PW * 0.5f, PY + PH * 0.5f, FM(), 1.1f, CDim, 1); if (Back()) GM->CloseMenu(); return; }
	BarraSchede(W, 10); if (SchedaInput(10)) return;   // L1/R1: le altre schede (OGGETTI, EQUIPAGGIAMENTO, MAPPA)
	// MANI: Z / ◻ cambia l'altra mano (libera, scudo, magia, magia a due mani); C / L2 cambia l'elemento della magia; N / R2 cambia la modalità pronta
	if (JP({ EKeys::Z, EKeys::Gamepad_FaceButton_Left })) P->CicloManoSx(); if (JP({ EKeys::C, EKeys::Gamepad_LeftTrigger })) P->CicloElemMagia(); if (JP({ EKeys::N, EKeys::Gamepad_RightTrigger })) P->CicloModalita();
	Txt(FString::Printf(TEXT("In mano: %s"), *P->DescMani()), PX + 24 * S, PY + PH - 76 * S, FS(), 0.95f, CGold);
	Txt(FString::Printf(TEXT("Z / ◻: altra mano   ·   C / L2: elemento della magia   ·   N / R2: modalità pronta (%s)"), AGolaCharacter::NomeModo(P->ModoScelto)), PX + 24 * S, PY + PH - 54 * S, FS(), 0.85f, CDim);
	ArmiSel = FMath::Clamp(ArmiSel, 0, P->Armi.Num() - 1);
	if (Left()) ArmiCol = 0; if (Right() && P->Borsa.Num()) ArmiCol = 1;
	// --- elenco armi
	const float LX = PX + 20 * S, LY = PY + 56 * S, LW = 300 * S;
	PannelloDC(LX - 10 * S, LY - 12 * S, LW + 20 * S, FMath::Min(14, P->Armi.Num()) * 34 * S + 24 * S, FLinearColor(0.75f, 0.38f, 0.1f));
	if (ArmiCol == 0) { if (Down()) ArmiSel = (ArmiSel + 1) % P->Armi.Num(); if (Up()) ArmiSel = (ArmiSel + P->Armi.Num() - 1) % P->Armi.Num(); }
	for (int32 i = 0; i < P->Armi.Num() && i < 14; i++) { const FGolaArma& A = P->Armi[i]; const float Y = LY + i * 34 * S; const bool b = i == ArmiSel;
		if (bMouseMoved && In(LX, Y, LW, 30 * S)) { ArmiSel = i; ArmiCol = 0; } if (Click() && In(LX, Y, LW, 30 * S)) { ArmiSel = i; P->ArmaSel = i; }
		if (b) DrawRect(FLinearColor(0.96f, 0.78f, 0.42f, ArmiCol == 0 ? 0.2f : 0.08f), LX, Y, LW, 30 * S);
		Txt(FString::Printf(TEXT("%s%s +%d"), i == P->ArmaSel ? TEXT("► ") : TEXT("  "), *A.Def, A.Livello), LX + 6 * S, Y + 4 * S, FS(), 1.05f, b ? FLinearColor::White : CDim);
		const float Fr = A.WHPMax > 0.f ? A.WHP / A.WHPMax : 0.f; DrawRect(FLinearColor(1, 1, 1, 0.1f), LX + LW - 70 * S, Y + 12 * S, 60 * S, 6 * S);
		DrawRect(Fr < 0.25f ? FLinearColor(0.95f, 0.25f, 0.2f) : FLinearColor(0.4f, 0.85f, 0.4f), LX + LW - 70 * S, Y + 12 * S, 60 * S * Fr, 6 * S); }
	FGolaArma& A = P->Armi[ArmiSel]; const FGolaArmaValori T = A.Totale(); const FGolaArmaDef* D = FGolaGear::Arma(A.Def);
	// --- scheda
	const float SX = PX + 350 * S, SY = PY + 56 * S, BW = 220 * S;
	Txt(FString::Printf(TEXT("%s +%d"), *A.Def, A.Livello), SX, SY, FM(), 1.15f, CGold);
	{ const float WX = SX + 300 * S, WW = 160 * S; const float Fr = A.WHPMax > 0.f ? A.WHP / A.WHPMax : 0.f;   // la barra WHP grande, come in Dark Cloud
	  Txt(TEXT("WHP"), WX, SY + 2 * S, FS(), 0.95f, CText); DrawRect(FLinearColor(0, 0, 0, 0.5f), WX + 44 * S, SY + 6 * S, WW, 12 * S); DrawRect(Fr < 0.25f ? FLinearColor(0.95f, 0.25f, 0.2f) : FLinearColor(0.35f, 0.85f, 0.45f), WX + 44 * S, SY + 6 * S, WW * Fr, 12 * S);
	  Txt(FString::Printf(TEXT("%.0f/%.0f"), A.WHP, A.WHPMax), WX + 50 * S + WW, SY + 2 * S, FS(), 0.9f, CText);
	  if (P->ArmaSel == ArmiSel && (P->OlioT > 0.f || P->CoteT > 0.f)) Txt(FString::Printf(TEXT("%s%s"), P->OlioT > 0.f ? *FString::Printf(TEXT("olio %.0fs  "), P->OlioT) : TEXT(""), P->CoteT > 0.f ? *FString::Printf(TEXT("cote %.0fs"), P->CoteT) : TEXT("")), WX + 44 * S, SY + 20 * S, FS(), 0.8f, CGold); }
	if (D) Txt((D->Etichetta.IsEmpty() ? FString() : FString::Printf(TEXT("[%s]  "), *D->Etichetta)) + D->Desc, SX, SY + 30 * S, FS(), 0.95f, CDim);   /* arma benedetta, maledetta, reliquia */
	auto Barra = [&](const FString& N, float V, float Max, float X, float Y, FLinearColor C) { Txt(N, X, Y, FS(), 0.95f, CText); DrawRect(FLinearColor(1, 1, 1, 0.08f), X + 90 * S, Y + 5 * S, BW, 10 * S);
		DrawRect(C, X + 90 * S, Y + 5 * S, BW * FMath::Clamp(V / Max, 0.f, 1.f), 10 * S); Txt(FString::Printf(TEXT("%.0f"), V), X + 96 * S + BW, Y, FS(), 0.95f, CText); };
	const FLinearColor CS(0.85f, 0.75f, 0.5f);
	Barra(TEXT("Attacco"), T.Attacco, 150, SX, SY + 64 * S, CS); Barra(TEXT("Resistenza"), T.Resistenza, 100, SX, SY + 86 * S, CS); Barra(TEXT("Velocità"), T.Velocita, 100, SX, SY + 108 * S, CS); Barra(TEXT("Magia"), T.Magia, 100, SX, SY + 130 * S, CS);
	static const TCHAR* EN[] = { TEXT("Fuoco"), TEXT("Gelo"), TEXT("Tuono"), TEXT("Vento"), TEXT("Sacro"), TEXT("Vuoto"), TEXT("Acqua"), TEXT("Erba") };
	static const TCHAR* FN[] = { TEXT("Bestie"), TEXT("Non morti"), TEXT("Spiriti"), TEXT("Demoni"), TEXT("Draghi"), TEXT("Erranti") };
	for (int32 i = 0; i < GOLA_NELEM; i++) Barra(EN[i], T.Elem[i], 99, SX, SY + 162 * S + i * 17 * S, FGolaGear::ElemColore(i));
	for (int32 i = 0; i < 6; i++) Barra(FN[i], T.Anti[i], 99, SX + 370 * S, SY + 162 * S + i * 22 * S, FLinearColor(0.75f, 0.55f, 0.9f));
	// ABS
	const float AY = SY + 300 * S; Txt(TEXT("ABS"), SX, AY, FS(), 0.95f, CText); DrawRect(FLinearColor(1, 1, 1, 0.08f), SX + 90 * S, AY + 5 * S, BW * 2.f, 10 * S);
	DrawRect(FLinearColor(0.35f, 0.6f, 1.f), SX + 90 * S, AY + 5 * S, BW * 2.f * FMath::Clamp(A.ABS / A.AbsPerLivello(), 0.f, 1.f), 10 * S); Txt(FString::Printf(TEXT("%.0f / %.0f"), A.ABS, A.AbsPerLivello()), SX + 96 * S + BW * 2.f, AY, FS(), 0.95f, CText);
	// abilità
	{ FString Ab; for (int32 b = 0; b < GolaAbil::Count; b++) if (T.Abil & (1u << b)) { if (!Ab.IsEmpty()) Ab += TEXT(", "); Ab += GolaAbil::Nome(b); } if (!Ab.IsEmpty()) Txt(TEXT("Abilità: ") + Ab, SX, AY + 24 * S, FS(), 0.95f, FLinearColor(1.f, 0.85f, 0.5f)); }
	// SLOT: blu (sfera) + normali
	const float QY = AY + 56 * S, Q = 44 * S;
	auto Slot = [&](float X, const FGolaAccessorio* X0, FLinearColor Edge, const TCHAR* Tag) { DrawRect(FLinearColor(0, 0, 0, 0.5f), X, QY, Q, Q); DrawRect(Edge, X, QY, Q, 2 * S); DrawRect(Edge, X, QY + Q - 2 * S, Q, 2 * S); DrawRect(Edge, X, QY, 2 * S, Q); DrawRect(Edge, X + Q - 2 * S, QY, 2 * S, Q);
		if (X0 && !X0->Nome.IsEmpty()) Txt(X0->Nome.Left(3), X + Q * 0.5f, QY + 12 * S, FS(), 0.95f, FLinearColor::White, 1); if (Tag) Txt(Tag, X + Q - 14 * S, QY - 14 * S, FS(), 0.85f, FLinearColor(1.f, 0.85f, 0.3f)); };
	Slot(SX, &A.Sfera, FLinearColor(0.3f, 0.55f, 1.f), nullptr);
	for (int32 i = 0; i < A.SlotN; i++) Slot(SX + (i + 1) * (Q + 10 * S), A.Slot.IsValidIndex(i) ? &A.Slot[i] : nullptr, FLinearColor(0.7f, 0.7f, 0.7f), A.SlotX2(i) ? TEXT("x2") : nullptr);
	// rami di evoluzione
	if (D && D->Rami.Num()) { float RY = QY + Q + 18 * S; Txt(TEXT("Evoluzioni (alla fucina):"), SX, RY, FS(), 0.95f, CText);
		int32 MzRi = 0; const int32 MzRmax = FMath::Max(2, FMath::FloorToInt((PY + PH - 96 * S - RY) / (22 * S)));   /* (20 nov) l elenco delle evoluzioni non esce piu dal pannello */
		for (const FGolaRamo& R : D->Rami) { if (++MzRi > MzRmax) { Txt(FString::Printf(TEXT("… e altre %d (alla fucina)"), D->Rami.Num() - MzRmax), SX + 10 * S, RY + 22 * S, FS(), 0.9f, CDim); break; } RY += 22 * S; const float Pr = FGolaGear::ProgressoRamo(A, R); Txt(R.Verso, SX + 10 * S, RY, FS(), 0.95f, Pr >= 0.999f ? CGold : CDim);
			DrawRect(FLinearColor(1, 1, 1, 0.08f), SX + 200 * S, RY + 5 * S, BW, 10 * S); DrawRect(Pr >= 0.999f ? CGold : FLinearColor(0.6f, 0.6f, 0.6f), SX + 200 * S, RY + 5 * S, BW * Pr, 10 * S); } }
	// --- borsa accessori (colonna destra)
	const float GX = PX + PW - 230 * S, GY = PY + 56 * S; PannelloDC(GX - 12 * S, GY - 14 * S, 234 * S, FMath::Clamp(P->Borsa.Num(), 1, 16) * 26 * S + 46 * S, FLinearColor(0.15f, 0.45f, 0.22f)); Txt(TEXT("Borsa"), GX, GY - 4 * S, FS(), 1.05f, CGold);
	if (P->Borsa.Num()) { BorsaSel = FMath::Clamp(BorsaSel, 0, P->Borsa.Num() - 1); if (ArmiCol == 1) { if (Down()) BorsaSel = (BorsaSel + 1) % P->Borsa.Num(); if (Up()) BorsaSel = (BorsaSel + P->Borsa.Num() - 1) % P->Borsa.Num(); } }
	else { ArmiCol = 0; Txt(TEXT("vuota"), GX, GY + 24 * S, FS(), 0.95f, CDim); }
	for (int32 i = 0; i < P->Borsa.Num() && i < 16; i++) { const float Y = GY + 24 * S + i * 26 * S; const bool b = ArmiCol == 1 && i == BorsaSel;
		if (bMouseMoved && In(GX, Y, 210 * S, 24 * S)) { BorsaSel = i; ArmiCol = 1; } const bool bClick = Click() && In(GX, Y, 210 * S, 24 * S);
		if (b) DrawRect(FLinearColor(0.96f, 0.78f, 0.42f, 0.2f), GX, Y, 210 * S, 24 * S);
		Txt(P->Borsa[i].Nome, GX + 6 * S, Y + 2 * S, FS(), 0.95f, P->Borsa[i].bSfera ? FLinearColor(0.5f, 0.7f, 1.f) : b ? FLinearColor::White : CDim);
		if (bClick) { BorsaSel = i; ArmiCol = 1; if (FGolaGear::Incastona(A, P->Borsa[i])) { GM->Msg(FString::Printf(TEXT("%s incastonato in %s."), *P->Borsa[i].Nome, *A.Def)); P->Borsa.RemoveAt(i); } else GM->Msg(TEXT("Nessuno slot libero adatto.")); break; } }
	if (Confirm()) {
		if (ArmiCol == 0) { P->ArmaSel = ArmiSel; GM->Msg(FString::Printf(TEXT("Impugni %s."), *A.Def)); }
		else if (P->Borsa.IsValidIndex(BorsaSel) && P->Borsa[BorsaSel].bDaArmatura) {   // gemma da armatura: nel primo pezzo indossato con uno slot libero
			bool bOk = false; for (FGolaArmatura& Ar : P->Indossa) if (Ar.Slot.Num() < Ar.SlotN) { Ar.Slot.Add(P->Borsa[BorsaSel]); GM->Msg(FString::Printf(TEXT("%s incastonata in %s."), *P->Borsa[BorsaSel].Nome, *Ar.Nome)); P->Borsa.RemoveAt(BorsaSel); bOk = true; break; }
			if (!bOk) GM->Msg(TEXT("Nessuna armatura indossata ha uno slot libero.")); }
		else if (P->Borsa.IsValidIndex(BorsaSel)) { if (FGolaGear::Incastona(A, P->Borsa[BorsaSel])) { GM->Msg(FString::Printf(TEXT("%s incastonato in %s: lo assorbirà al prossimo livello."), *P->Borsa[BorsaSel].Nome, *A.Def)); P->Borsa.RemoveAt(BorsaSel); } else GM->Msg(A.Slot.Num() && P->Borsa[BorsaSel].bSfera ? TEXT("Lo slot blu è già occupato.") : TEXT("Nessuno slot libero adatto.")); } }
	if (JP({ EKeys::R, EKeys::Gamepad_FaceButton_Top })) { FGolaAccessorio Sf;
		if (P->ArmaSel == ArmiSel) GM->Msg(TEXT("Non puoi sciogliere l'arma che impugni."));
		else if (FGolaGear::Sciogli(A, Sf)) { P->Borsa.Add(Sf); GM->Msg(FString::Printf(TEXT("%s è diventata una sfera di sintesi."), *A.Def)); const int32 Cur = P->ArmaSel; P->Armi.RemoveAt(ArmiSel); if (Cur > ArmiSel) P->ArmaSel = Cur - 1; ArmiSel = FMath::Max(0, ArmiSel - 1); }
		else GM->Msg(A.bIniziale ? TEXT("L'arma iniziale non si scioglie.") : TEXT("Serve almeno +5 per sciogliere un'arma.")); }
	if (Back()) GM->CloseMenu();
}

// ---------------------------------------------------------------- NEGOZIO STILE DARK CLOUD
// ================================================================ MENU STILE DARK CLOUD
// Pannelli dai bordi spessi e chiari (il negozio arancio, la tua borsa blu), dentro una griglia di caselle scure con le icone;
// sotto, il riquadro con nome e descrizione dell'oggetto; in basso il contatore "quanti / quanti ne entrano"; il cestino nell'angolo
void AGolaHUD::PannelloDC(float X, float Y, float W, float H, FLinearColor Base) {   /* 20 nov: stile unico alla Cyberpunk (fondo scuro, filo sottile, angoli in brace); Base resta come tinta leggera */
	const FLinearColor Tinta(Base.R * 0.07f + 0.012f, Base.G * 0.07f + 0.011f, Base.B * 0.07f + 0.013f, 0.9f);
	const FLinearColor Filo(FMath::Lerp(Base.R, 0.62f, 0.6f), FMath::Lerp(Base.G, 0.5f, 0.6f), FMath::Lerp(Base.B, 0.32f, 0.6f), 0.45f);
	const FLinearColor Acceso(0.95f, 0.32f, 0.16f); const float T = FMath::Max(1.f, 2.f * S), L = 16 * S;
	DrawRect(FLinearColor(0, 0, 0, 0.35f), X + 4 * S, Y + 6 * S, W, H);
	DrawRect(Tinta, X, Y, W, H); DrawRect(FLinearColor(Base.R, Base.G, Base.B, 0.06f), X + 1, Y + 1, W - 2, H * 0.16f);
	DrawRect(Filo, X, Y, W, 1); DrawRect(Filo, X, Y + H - 1, W, 1); DrawRect(Filo, X, Y, 1, H); DrawRect(Filo, X + W - 1, Y, 1, H);
	DrawRect(Acceso, X, Y, L, T); DrawRect(Acceso, X, Y, T, L); DrawRect(Acceso, X + W - L, Y + H - T, L, T); DrawRect(Acceso, X + W - T, Y + H - L, T, L);
}
// ICONE VERE degli oggetti (riferimento: il video del negozio mandato da Brendon l'8 nov): una sagoma disegnata per ogni tipo, non più le sigle "FF", "EA".
// Cx, Cy = centro della casella, R = mezzo lato utile. Ritorna false se non sa disegnare quell'oggetto (allora resta la gemma con la sigla).
bool AGolaHUD::IconaVera(const FString& Nome, FLinearColor Col, float Cx, float Cy, float R) {
	if (!Canvas || Nome.IsEmpty()) return false;
	const float Lw = FMath::Max(1.5f, R * 0.13f);
	const FLinearColor Acciaio(0.82f, 0.85f, 0.9f), Scuro(0.18f, 0.16f, 0.15f), Legno(0.5f, 0.32f, 0.16f), Oro(0.95f, 0.75f, 0.3f), Cuoio(0.55f, 0.36f, 0.2f);
	auto Linea = [&](float X0, float Y0, float X1, float Y1, FLinearColor C, float T) { DrawLine(Cx + X0 * R, Cy + Y0 * R, Cx + X1 * R, Cy + Y1 * R, C, T); };
	auto Pieno = [&](float X, float Y, float W, float H, FLinearColor C) { DrawRect(C, Cx + X * R, Cy + Y * R, W * R, H * R); };
	auto Tondo = [&](float X, float Y, float Rr, FLinearColor C, int32 Lati = 16) { Circle(Cx + X * R, Cy + Y * R, Rr * R, C, Lati); };
	auto Gemma = [&](float X, float Y, float Rr, FLinearColor C, int32 Lati) {
		if (UTexture2D* Gt = TexUI(TEXT("gemma_bianca"))) { const float Lt = Rr * R * 2.4f; DrawTexture(Gt, Cx + X * R - Lt * 0.5f, Cy + Y * R - Lt * 0.5f, Lt, Lt, 0, 0, 1, 1, FLinearColor(FMath::Min(1.f, C.R * 1.25f), FMath::Min(1.f, C.G * 1.25f), FMath::Min(1.f, C.B * 1.25f), 1.f), BLEND_Translucent); return; }   // gemma sfaccettata resa in Blender, colorata
		FCanvasNGonItem G(FVector2D(Cx + X * R, Cy + Y * R), FVector2D(Rr * R, Rr * R), Lati, GWhiteTexture, C); Canvas->DrawItem(G);
		FCanvasNGonItem L(FVector2D(Cx + (X - Rr * 0.3f) * R, Cy + (Y - Rr * 0.3f) * R), FVector2D(Rr * 0.35f * R, Rr * 0.35f * R), Lati, GWhiteTexture, FLinearColor(1, 1, 1, 0.45f)); L.BlendMode = SE_BLEND_Translucent; Canvas->DrawItem(L); };
	// alone del colore dell'oggetto (elemento, rarità) dietro la sagoma
	Tondo(0.f, 0.f, 0.92f, FLinearColor(Col.R, Col.G, Col.B, 0.22f), 20);
	// ---- ARMI ----
	if (const FGolaArmaDef* D = FGolaGear::Arma(Nome)) { using X = EGolaArmaTipo; const FLinearColor Lama = FMath::Lerp(Acciaio, Col, 0.25f);
		switch (D->Tipo) {
		case X::Spada: case X::SpadaCorta: case X::LamaLunga: case X::Spadone: { const float L = D->Tipo == X::SpadaCorta ? 0.55f : D->Tipo == X::Spadone ? 0.85f : 0.72f; const float T = D->Tipo == X::Spadone ? Lw * 2.2f : Lw * 1.5f;
			Linea(-0.6f, 0.6f, L, -L, Lama, T); Linea(-0.6f, 0.6f, L, -L, FLinearColor(1, 1, 1, 0.6f), Lw * 0.4f);   // lama col filo chiaro
			Linea(-0.62f, 0.22f, -0.22f, 0.62f, Oro, Lw * 1.4f); Linea(-0.6f, 0.6f, -0.85f, 0.85f, Cuoio, Lw * 1.6f); Tondo(-0.88f, 0.88f, 0.1f, Oro); return true; }
		case X::DoppieLame: case X::Pugnali: { for (int32 s = -1; s <= 1; s += 2) { Linea(-0.55f * s, 0.55f, 0.45f * s, -0.5f, Lama, Lw * 1.3f); Linea(-0.62f * s, 0.3f, -0.3f * s, 0.62f, Oro, Lw); } return true; }
		case X::Ascia: { Linea(-0.55f, 0.75f, 0.35f, -0.65f, Legno, Lw * 1.4f); FCanvasNGonItem Tg(FVector2D(Cx + 0.32f * R, Cy - 0.45f * R), FVector2D(0.38f * R, 0.38f * R), 3, GWhiteTexture, Lama); Canvas->DrawItem(Tg); return true; }
		case X::Mazza: { Linea(-0.55f, 0.75f, 0.25f, -0.35f, Legno, Lw * 1.4f); Tondo(0.32f, -0.45f, 0.3f, Lama, 8); for (int32 k = 0; k < 6; k++) { const float A = k * PI / 3.f; Linea(0.32f, -0.45f, 0.32f + FMath::Cos(A) * 0.42f, -0.45f + FMath::Sin(A) * 0.42f, Lama, Lw); } return true; }
		case X::Lancia: { Linea(-0.8f, 0.8f, 0.55f, -0.55f, Legno, Lw * 1.2f); FCanvasNGonItem Pt(FVector2D(Cx + 0.62f * R, Cy - 0.62f * R), FVector2D(0.22f * R, 0.22f * R), 3, GWhiteTexture, Lama); Canvas->DrawItem(Pt); return true; }
		case X::Arco: { for (int32 k = 0; k < 8; k++) { const float A0 = -1.1f + k * 0.275f, A1 = A0 + 0.275f; Linea(-0.15f + FMath::Cos(A0) * 0.75f - 0.6f, FMath::Sin(A0) * 0.8f, -0.15f + FMath::Cos(A1) * 0.75f - 0.6f, FMath::Sin(A1) * 0.8f, Legno, Lw * 1.4f); }
			Linea(-0.4f, -0.72f, -0.4f, 0.72f, FLinearColor(0.9f, 0.88f, 0.8f), Lw * 0.5f); Linea(-0.4f, 0.f, 0.7f, 0.f, Lama, Lw * 0.8f); return true; }
		case X::Balestra: { Linea(-0.7f, 0.1f, 0.7f, 0.1f, Legno, Lw * 1.6f); Linea(0.25f, -0.55f, 0.25f, 0.75f, Lama, Lw * 1.3f); Linea(0.25f, -0.55f, -0.6f, 0.1f, FLinearColor(0.9f, 0.88f, 0.8f), Lw * 0.5f); Linea(0.25f, 0.75f, -0.6f, 0.1f, FLinearColor(0.9f, 0.88f, 0.8f), Lw * 0.5f); return true; }
		case X::Pistola: case X::PistolaPesante: case X::DoppiePistole: { const int32 N = D->Tipo == X::DoppiePistole ? 2 : 1; for (int32 k = 0; k < N; k++) { const float Oy = N == 2 ? (k ? 0.25f : -0.25f) : 0.f, Oxx = N == 2 ? (k ? 0.12f : -0.12f) : 0.f;
				Pieno(-0.6f + Oxx, -0.25f + Oy, D->Tipo == X::PistolaPesante ? 1.25f : 1.0f, 0.22f, Lama); Pieno(-0.55f + Oxx, -0.05f + Oy, 0.28f, 0.5f, Legno); Tondo(0.05f + Oxx, -0.14f + Oy, 0.09f, Col); } return true; }   // la pietra magica che la fa sparare
		case X::Bastone: { Linea(-0.6f, 0.8f, 0.3f, -0.45f, Legno, Lw * 1.4f); Gemma(0.38f, -0.58f, 0.24f, Col, 6); return true; }
		default: break; } }
	// ---- ARMATURE (7 posti) e SCUDI ----
	if (Nome.Contains(TEXT("Scudo"))) { FCanvasNGonItem Scd(FVector2D(Cx, Cy), FVector2D(0.7f * R, 0.8f * R), 6, GWhiteTexture, FMath::Lerp(Cuoio, Col, 0.3f)); Canvas->DrawItem(Scd); Tondo(0.f, 0.f, 0.25f, Oro, 12); return true; }
	for (const FGolaArmatura& A : FGolaGear::Armature()) if (A.Nome == Nome) { const FLinearColor M = A.bPesante ? FMath::Lerp(Acciaio, Col, 0.2f) : FMath::Lerp(Cuoio, Col, 0.2f);
		switch (A.Posto) {
		case EGolaPosto::Elmo: { Tondo(0.f, 0.05f, 0.62f, M, 18); Pieno(-0.62f, 0.05f, 1.24f, 0.62f, FLinearColor(0, 0, 0, 0)); Pieno(-0.66f, 0.12f, 1.32f, 0.14f, M * 0.8f); Pieno(-0.4f, -0.02f, 0.8f, 0.1f, Scuro); return true; }   // calotta, bordo e visiera
		case EGolaPosto::Corpo: { Pieno(-0.5f, -0.55f, 1.f, 1.1f, M); Pieno(-0.8f, -0.55f, 0.32f, 0.45f, M * 0.85f); Pieno(0.48f, -0.55f, 0.32f, 0.45f, M * 0.85f); Pieno(-0.06f, -0.45f, 0.12f, 0.9f, M * 0.7f); return true; }
		case EGolaPosto::Guanti: { Pieno(-0.4f, -0.2f, 0.8f, 0.75f, M); for (int32 k = 0; k < 4; k++) Pieno(-0.4f + k * 0.2f, -0.62f, 0.16f, 0.45f, M * 0.9f); Pieno(0.38f, -0.05f, 0.28f, 0.18f, M * 0.9f); return true; }
		case EGolaPosto::Stivali: { Pieno(-0.35f, -0.7f, 0.45f, 1.1f, M); Pieno(-0.35f, 0.25f, 0.95f, 0.35f, M); Pieno(-0.38f, 0.55f, 1.f, 0.1f, Scuro); return true; }
		case EGolaPosto::Anello1: case EGolaPosto::Anello2: { Tondo(0.f, 0.15f, 0.55f, Oro, 20); Tondo(0.f, 0.15f, 0.38f, FLinearColor(0.06f, 0.07f, 0.1f, 1.f), 20); Gemma(0.f, -0.42f, 0.22f, Col, 6); return true; }
		case EGolaPosto::Amuleto: { Linea(-0.55f, -0.75f, 0.f, 0.05f, Oro, Lw * 0.6f); Linea(0.55f, -0.75f, 0.f, 0.05f, Oro, Lw * 0.6f); Gemma(0.f, 0.32f, 0.36f, Col, 4); return true; }
		default: break; } }
	// ---- ACCESSORI: sfere di sintesi e gemme ----
	if (const FGolaAccessorio* X = FGolaGear::Accessorio(Nome)) { if (X->bSfera) { const bool bMaled = X->V.Elem[5] > X->V.Elem[4];   // sfera bianca perla per le armi benedette (Sacro), nera ossidiana per le maledette (Vuoto)
		if (UTexture2D* Sf = TexUI(bMaled ? TEXT("sfera_nera") : TEXT("sfera_bianca"))) { const float Lt = R * 1.5f; DrawTexture(Sf, Cx - Lt * 0.5f, Cy - Lt * 0.5f, Lt, Lt, 0, 0, 1, 1, FLinearColor::White, BLEND_Translucent); return true; } Tondo(0.f, 0.f, 0.6f, Col, 24); Tondo(-0.2f, -0.22f, 0.18f, FLinearColor(1, 1, 1, 0.55f), 12); } else Gemma(0.f, 0.f, 0.62f, Col, X->bDaArmatura ? 4 : 6); return true; }
	// ---- CONSUMABILI, MINERALI, CANNE ----
	const FString N = Nome.ToLower();
	if (N.Contains(TEXT("canna"))) { Linea(-0.75f, 0.8f, 0.6f, -0.75f, Legno, Lw); Linea(0.6f, -0.75f, 0.6f, 0.45f, FLinearColor(0.9f, 0.9f, 0.9f), Lw * 0.4f); Tondo(0.6f, 0.5f, 0.08f, FLinearColor(0.9f, 0.2f, 0.15f)); return true; }
	if (N.Contains(TEXT("minerale")) || N.Contains(TEXT("cristallo"))) { for (int32 k = -1; k <= 1; k++) { FCanvasNGonItem C(FVector2D(Cx + k * 0.32f * R, Cy + (k == 0 ? -0.15f : 0.2f) * R), FVector2D(0.22f * R, (k == 0 ? 0.55f : 0.38f) * R), 6, GWhiteTexture, Col); Canvas->DrawItem(C); } return true; }
	if (N.Contains(TEXT("erba"))) { Linea(0.f, 0.75f, 0.f, -0.1f, FLinearColor(0.25f, 0.5f, 0.2f), Lw); for (int32 s = -1; s <= 1; s++) Tondo(s * 0.3f, -0.2f - (s == 0 ? 0.25f : 0.f), 0.25f, N.Contains(TEXT("amara")) ? FLinearColor(0.55f, 0.3f, 0.6f) : FLinearColor(0.35f, 0.75f, 0.3f), 10); return true; }
	if (N.Contains(TEXT("acqua")) || N.Contains(TEXT("pozione")) || N.Contains(TEXT("antidoto")) || N.Contains(TEXT("lacrima")) || N.Contains(TEXT("unguento")) || N.Contains(TEXT("olio"))) {
		const FLinearColor Liq = N.Contains(TEXT("acqua")) ? FLinearColor(0.3f, 0.6f, 1.f) : Col; Tondo(0.f, 0.22f, 0.5f, FLinearColor(0.8f, 0.88f, 0.95f, 0.9f), 18); Tondo(0.f, 0.27f, 0.42f, Liq, 18);
		Pieno(-0.14f, -0.62f, 0.28f, 0.45f, FLinearColor(0.8f, 0.88f, 0.95f, 0.9f)); Pieno(-0.18f, -0.75f, 0.36f, 0.16f, Legno); Tondo(-0.16f, 0.08f, 0.1f, FLinearColor(1, 1, 1, 0.6f), 8); return true; }
	if (N.Contains(TEXT("polvere")) || N.Contains(TEXT("sale"))) { Pieno(-0.45f, -0.25f, 0.9f, 0.85f, FLinearColor(0.85f, 0.78f, 0.6f)); Pieno(-0.45f, -0.4f, 0.9f, 0.18f, Cuoio); Tondo(0.f, 0.2f, 0.22f, Col, 10); return true; }   // sacchetto
	if (N.Contains(TEXT("bussola"))) { Tondo(0.f, 0.f, 0.66f, Oro, 20); Tondo(0.f, 0.f, 0.54f, FLinearColor(0.1f, 0.07f, 0.06f), 20); Linea(0.f, 0.f, 0.34f, -0.34f, FLinearColor(0.9f, 0.1f, 0.08f), Lw); Linea(0.f, 0.f, -0.22f, 0.22f, Acciaio, Lw * 0.7f); return true; }
	if (N.Contains(TEXT("candela"))) { Pieno(-0.18f, -0.25f, 0.36f, 0.9f, FLinearColor(0.92f, 0.88f, 0.78f)); Tondo(0.f, -0.42f, 0.14f, FLinearColor(1.f, 0.7f, 0.2f), 10); return true; }
	if (N.Contains(TEXT("cote"))) { Pieno(-0.6f, -0.18f, 1.2f, 0.36f, FLinearColor(0.45f, 0.45f, 0.48f)); return true; }
	if (N.Contains(TEXT("ambra"))) { Gemma(0.f, 0.f, 0.55f, FLinearColor(1.f, 0.65f, 0.15f), 7); return true; }
	return false;
}

void AGolaHUD::IconaDC(const FString& Nome, FLinearColor Col, float X, float Y, float Sz, bool bSel, int32 Num) {
	DrawRect(FLinearColor(0.06f, 0.07f, 0.1f, 0.85f), X, Y, Sz, Sz);                          // la casella
	DrawRect(FLinearColor(1, 1, 1, 0.06f), X, Y, Sz, 2 * S);
	if (!Nome.IsEmpty() && IconaVera(Nome, Col, X + Sz * 0.5f, Y + Sz * 0.5f, Sz * 0.42f)) { if (Num > 1) Txt(FString::FromInt(Num), X + Sz - 4 * S, Y + Sz - 18 * S, FS(), 0.8f, FLinearColor::White, 2); }   // icona vera (video di riferimento di Brendon)
	else if (!Nome.IsEmpty()) {   // ripiego: una "gemma" del suo colore, con la luce in alto a sinistra e l'iniziale incisa
		const float M = Sz * 0.16f, G = Sz - 2 * M;
		DrawRect(Col * 0.45f, X + M + 2 * S, Y + M + 3 * S, G, G);
		DrawRect(Col, X + M, Y + M, G, G); DrawRect(FMath::Lerp(Col, FLinearColor::White, 0.45f), X + M + 3 * S, Y + M + 3 * S, G * 0.35f, G * 0.22f);
		FString Ab; TArray<FString> Pz; Nome.ParseIntoArray(Pz, TEXT(" ")); for (const FString& Q : Pz) if (Q.Len() > 2 && Ab.Len() < 2) Ab += Q.Left(1).ToUpper();
		if (Ab.IsEmpty()) Ab = Nome.Left(2);
		Txt(Ab, X + Sz * 0.5f, Y + Sz * 0.5f - 9 * S, FS(), 1.0f, FLinearColor(0.05f, 0.04f, 0.03f), 1, false);
		if (Num > 1) Txt(FString::FromInt(Num), X + Sz - 4 * S, Y + Sz - 18 * S, FS(), 0.8f, FLinearColor::White, 2); }
	if (bSel) {   // le quattro staffe dorate attorno alla casella scelta (come in Dark Cloud), che pulsano
		const float L = Sz * 0.3f, T = 3 * S, O = 3 * S * (1.f + 0.35f * FMath::Sin(Clock * 7.f)); const FLinearColor Go(1.f, 0.62f, 0.12f);
		DrawRect(Go, X - O, Y - O, L, T); DrawRect(Go, X - O, Y - O, T, L); DrawRect(Go, X + Sz + O - L, Y - O, L, T); DrawRect(Go, X + Sz + O - T, Y - O, T, L);
		DrawRect(Go, X - O, Y + Sz + O - T, L, T); DrawRect(Go, X - O, Y + Sz + O - L, T, L); DrawRect(Go, X + Sz + O - L, Y + Sz + O - T, L, T); DrawRect(Go, X + Sz + O - T, Y + Sz + O - L, T, L); }
}
int32 AGolaHUD::GrigliaDC(const TArray<FString>& Nomi, const TArray<FLinearColor>& Col, float X, float Y, int32 Cols, int32 Rows, int32& Sel, bool bAttiva, bool& bHover) {
	const float Sz = 64 * S, Gp = 8 * S; const int32 N = Nomi.Num(); const int32 Per = Cols * Rows;
	Sel = FMath::Clamp(Sel, 0, FMath::Max(0, N - 1));
	const int32 First = N > Per ? FMath::Clamp((Sel / Cols - Rows + 1) * Cols, 0, ((N - 1) / Cols - Rows + 1) * Cols) : 0;
	int32 Hit = -1; bHover = false;
	for (int32 k = 0; k < Per; k++) { const int32 i = First + k; const float CX = X + (k % Cols) * (Sz + Gp), CY = Y + (k / Cols) * (Sz + Gp);
		const bool bHa = i < N; IconaDC(bHa ? Nomi[i] : FString(), bHa && Col.IsValidIndex(i) ? Col[i] : FLinearColor::Gray, CX, CY, Sz, bAttiva && bHa && i == Sel);
		if (bHa && In(CX, CY, Sz, Sz)) { bHover = true; if (bMouseMoved) Sel = i; if (Click()) { Sel = i; Hit = i; } } }
	if (N > Per) {   // la barra di scorrimento a destra
		const float BH = Rows * (Sz + Gp) - Gp; const float Fr = (float)Per / N, Po = (float)First / FMath::Max(1, N - Per);
		DrawRect(FLinearColor(0, 0, 0, 0.5f), X + Cols * (Sz + Gp), Y, 6 * S, BH); DrawRect(FLinearColor(0.9f, 0.85f, 0.7f), X + Cols * (Sz + Gp), Y + (BH - BH * Fr) * Po, 6 * S, BH * Fr); }
	return Hit;
}
static FLinearColor GolaColoreOggetto(int32 Tipo, const FString& Nome) {
	if (Tipo == 0) return FLinearColor(0.72f, 0.74f, 0.8f);         // armi: acciaio
	if (Tipo == 1) return FLinearColor(0.62f, 0.44f, 0.26f);        // armature: cuoio
	if (Tipo == 3) { const int32 C = AGolaCharacter::CuraDi(Nome); return C >= 0 ? AGolaCharacter::ColoreStato(C) : FLinearColor(0.75f, 0.8f, 0.95f); }   // cure e polveri
	if (Tipo == 4) return FLinearColor(0.55f, 0.4f, 0.22f);         // canne da pesca
	if (const FGolaAccessorio* X = FGolaGear::Accessorio(Nome)) { int32 Be = -1; float Bv = 0.f; for (int32 e = 0; e < GOLA_NELEM; e++) if (X->V.Elem[e] > Bv) { Bv = X->V.Elem[e]; Be = e; }
		if (Be >= 0) return FGolaGear::ElemColore(Be); return X->bSfera ? FLinearColor(0.4f, 0.75f, 1.f) : FLinearColor(0.85f, 0.7f, 0.95f); }
	if (Nome.Contains(TEXT("Pozione")) || Nome.Contains(TEXT("erba")) || Nome.Contains(TEXT("Erba"))) return FLinearColor(0.45f, 0.85f, 0.4f);
	return FLinearColor(0.95f, 0.78f, 0.35f);                         // monete, sacchetti, il resto: oro
}

void AGolaHUD::DrawNegozio(float W, float H) {
	if (!P) return;
	DrawRect(FLinearColor(0, 0, 0, 0.55f), 0, 0, W, H);
	int32& Sel = GM->MenuSel; static int32 SelB = 0;
	// i dati restano quelli di prima: la merce del negozio e quello che puoi vendere
	TArray<FString> NomiN; TArray<FLinearColor> ColN; for (const auto& V : GM->NegozioVoci) { NomiN.Add(V.Nome); ColN.Add(GolaColoreOggetto(V.Tipo, V.Nome)); }
	const TArray<FString> Ids = GM->NegozioVendibili(P); TArray<FString> NomiB; TArray<FLinearColor> ColB;
	for (const FString& Id : Ids) { const FString Nm = GM->NegozioNomeVendibile(P, Id); NomiB.Add(Nm); ColB.Add(GolaColoreOggetto(FGolaGear::Arma(Nm) ? 0 : 2, Nm)); }
	// L1 / R1 (o Tab): passa dal negozio alla borsa; frecce: si muovono nella griglia, e dal bordo passano all'altro pannello
	if (JP({ EKeys::Tab, EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder, EKeys::Q })) NegozioPan = 1 - NegozioPan;
	const int32 Cols = 5, Rows = 4; int32& Cur = NegozioPan == 0 ? Sel : SelB; const int32 NC = NegozioPan == 0 ? NomiN.Num() : NomiB.Num();
	if (NC) { if (Right()) { if (Cur % Cols == Cols - 1 || Cur + 1 >= NC) { if (NegozioPan == 0) NegozioPan = 1; } else Cur++; }
		if (Left()) { if (Cur % Cols == 0) { if (NegozioPan == 1) NegozioPan = 0; } else Cur--; }
		if (Down() && Cur + Cols < NC) Cur += Cols; if (Up() && Cur - Cols >= 0) Cur -= Cols; }
	else if (Right() || Left()) NegozioPan = 1 - NegozioPan;
	// i due pannelli: NEGOZIO arancio a sinistra, BORSA blu a destra
	const float Sz = 64 * S, Gp = 8 * S, GW = Cols * (Sz + Gp) - Gp, GH = Rows * (Sz + Gp) - Gp;
	const float PW = GW + 60 * S, PH = GH + 70 * S, Y0 = H * 0.14f, XA = W * 0.5f - PW - 20 * S, XB = W * 0.5f + 20 * S;
	PannelloDC(XA, Y0, PW, PH, FLinearColor(0.93f, 0.45f, 0.3f)); PannelloDC(XB, Y0, PW, PH, FLinearColor(0.3f, 0.5f, 0.92f));
	// le etichette a bandiera in alto, come le linguette di Dark Cloud
	auto Bandiera = [&](const FString& T, float X, float Y, FLinearColor C) { const float Tw = TxtW(T, FM(), 1.1f) + 34 * S; DrawRect(C * 0.6f, X + 3 * S, Y + 4 * S, Tw, 34 * S); DrawRect(C, X, Y, Tw, 34 * S); Txt(T, X + 17 * S, Y + 5 * S, FM(), 1.1f, FLinearColor::White); };
	Bandiera(GM->NegozioKind.IsEmpty() ? FString(TEXT("NEGOZIO")) : GM->NegozioKind.ToUpper(), XA + 20 * S, Y0 - 24 * S, FLinearColor(0.95f, 0.55f, 0.2f));
	Bandiera(TEXT("BORSA"), XB + 20 * S, Y0 - 24 * S, FLinearColor(0.95f, 0.8f, 0.25f));
	Txt(TEXT("L1"), XB + 150 * S, Y0 - 18 * S, FS(), 1.f, CDim); Txt(TEXT("R1"), XB + PW - 40 * S, Y0 - 18 * S, FS(), 1.f, CDim);
	bool bHa = false, bHb = false; int32 GoA = -1, GoB = -1;
	GoA = GrigliaDC(NomiN, ColN, XA + 30 * S, Y0 + 30 * S, Cols, Rows, Sel, NegozioPan == 0, bHa);
	GoB = GrigliaDC(NomiB, ColB, XB + 30 * S, Y0 + 30 * S, Cols, Rows, SelB, NegozioPan == 1, bHb);
	if (bHa && bMouseMoved) NegozioPan = 0; if (bHb && bMouseMoved) NegozioPan = 1;
	// in fondo ai pannelli: monete (a sinistra) e quanti oggetti porti (a destra), come il "332" e il "52/70"
	Txt(FString::Printf(TEXT("Monete %d"), P->Monete), XB + 40 * S, Y0 + PH - 36 * S, FM(), 1.05f, FLinearColor(1.f, 0.85f, 0.4f));
	Txt(FString::Printf(TEXT("%d / %d"), NomiB.Num(), 70), XB + PW - 34 * S, Y0 + PH - 36 * S, FM(), 1.05f, FLinearColor::White, 2);
	// il riquadro dei comandi (a sinistra) e quello della descrizione (a destra)
	const float DY = Y0 + PH + 18 * S, DH = 110 * S;
	PannelloDC(XA + PW - 230 * S, DY, 230 * S, DH, FLinearColor(0.28f, 0.3f, 0.38f));
	Txt(ManoDa >= 0 ? TEXT("Conferma:  Lascia") : TEXT("Conferma:  Prendi"), XA + PW - 210 * S, DY + 22 * S, FM(), 1.f, FLinearColor::White);
	Txt(TEXT("Indietro:  Esci"), XA + PW - 210 * S, DY + 56 * S, FM(), 1.f, FLinearColor::White);
	PannelloDC(XB, DY, PW, DH, FLinearColor(0.28f, 0.3f, 0.38f));
	FString Nm, De;
	if (NegozioPan == 0 && GM->NegozioVoci.IsValidIndex(Sel)) { const auto& V = GM->NegozioVoci[Sel]; Nm = FString::Printf(TEXT("\"%s\"   %d monete"), *V.Nome, GM->ShopPrice(V.Prezzo, P));
		if (V.Tipo == 0) { if (const FGolaArmaDef* D = FGolaGear::Arma(V.Nome)) { const FGolaArma* Ca = P->ArmaInMano(); const FGolaArmaValori C = Ca ? Ca->Totale() : FGolaArmaValori();
			De = FString::Printf(TEXT("%sAttacco %.0f (%+.0f)  ·  WHP %.0f  ·  %d slot.  %s"), D->Etichetta.IsEmpty() ? TEXT("") : *FString::Printf(TEXT("[%s]  "), *D->Etichetta), D->Base.Attacco, D->Base.Attacco - C.Attacco, D->WHPMax, D->Slot, *D->Desc);
			for (int32 e = 0; e < GOLA_NELEM; e++) if (D->Base.Elem[e] > 0.f) De += FString::Printf(TEXT("  %s %.0f"), FGolaGear::ElemNome(e), D->Base.Elem[e]); } }
		else if (V.Tipo == 1) { for (const FGolaArmatura& A : FGolaGear::Armature()) if (A.Nome == V.Nome) { De = FString::Printf(TEXT("Difesa %.0f, %s. Si indossa subito."), A.Difesa, A.bPesante ? TEXT("pesante") : TEXT("leggera")); FString Rp, Dp; for (int32 e = 0; e < GOLA_NELEM; e++) { if (A.Res[e] > 0.f) Rp += FString::Printf(TEXT("%s%s %.0f%%"), Rp.IsEmpty() ? TEXT("") : TEXT(", "), FGolaGear::ElemNome(e), A.Res[e] * 100.f); if (A.Res[e] < 0.f) Dp += FString::Printf(TEXT("%s%s %.0f%%"), Dp.IsEmpty() ? TEXT("") : TEXT(", "), FGolaGear::ElemNome(e), -A.Res[e] * 100.f); } if (!Rp.IsEmpty()) De += TEXT("  Resiste: ") + Rp + TEXT("."); if (!Dp.IsEmpty()) De += TEXT("  Debole: ") + Dp + TEXT("."); break; } }   // profilo elementale dell'armatura
		else if (V.Tipo == 3) De = AGolaCharacter::DescOggetto(V.Nome) + TEXT("  Va nella borsa degli oggetti.");
		else if (V.Tipo == 5) De = V.Nome == TEXT("Erba curativa") ? FString::Printf(TEXT("Foglie di malva nera pestate col sale. Premi H per masticarne una: richiude le ferite. Ne hai %d."), P->Potions)
			: V.Nome == TEXT("Acqua benedetta") ? FString::Printf(TEXT("Acqua del pozzo di Soglia, benedetta da chi non ci crede più. Premi J: la sete si spegne. Fiasche %d/5."), P->AcquaBenedetta)
			: V.Nome == TEXT("Erba amara") ? FString::Printf(TEXT("Radice che cresce solo dove la Gola ha respirato. Il Vuoto si ritira subito di 30 (ora %.0f)."), P->Vuoto)
			: FString(TEXT("Un ago di ferro bagnato nel sangue di un boss. Premi B e punta verso chi ha mangiato di più. Se ne compra una sola."));
		else if (V.Tipo == 4) De = V.Nome == TEXT("Canna di salice") ? TEXT("La canna più semplice: basta per pescare allo Stagno e nei laghi degli avamposti.") : V.Nome == TEXT("Canna di frassino") ? TEXT("Regge meglio i pesci forti e recupera più in fretta.") : TEXT("La canna dei pescatori leggendari: i pesci più forti strattonano molto meno.");
		else if (const FGolaAccessorio* X = FGolaGear::Accessorio(V.Nome)) { if (X->V.Attacco) De += FString::Printf(TEXT("Attacco +%.0f  "), X->V.Attacco);
			for (int32 e = 0; e < GOLA_NELEM; e++) if (X->V.Elem[e]) De += FString::Printf(TEXT("%s +%.0f  "), FGolaGear::ElemNome(e), X->V.Elem[e]);
			De += X->bDaArmatura ? TEXT("Si incastona in un'armatura.") : TEXT("Si incastona in un'arma (menu armi, tasto I)."); } }
	else if (NegozioPan == 1 && Ids.IsValidIndex(SelB)) { Nm = FString::Printf(TEXT("\"%s\""), *NomiB[SelB]); De = FString::Printf(TEXT("Vendi per %d monete."), GM->NegozioPrezzoVendita(P, Ids[SelB])); }
	else De = NegozioPan == 0 ? TEXT("Il negozio non ha niente da venderti.") : TEXT("Non hai niente da vendere.");
	if (!Nm.IsEmpty()) Txt(Nm, XB + 24 * S, DY + 16 * S, FM(), 1.0f, FLinearColor::White);
	Wrap(De, XB + 24 * S, DY + 46 * S, PW - 48 * S, FS(), 1.f, FLinearColor(0.9f, 0.9f, 0.92f), 19 * S, 0, 220);
	Txt(TEXT("Conferma: la manina prende l'oggetto  ·  portalo nell'altro pannello e Conferma: compri o vendi  ·  △ / F: acquisto rapido  ·  Indietro: rimetti giù / esci"), W * 0.5f, H - 34 * S, FS(), 0.95f, CDim, 1);
	// LA MANINA (come in Dark Cloud): Conferma prende l'oggetto, la mano lo porta nell'altro pannello, Conferma lo lascia = compri o vendi
	if (Confirm()) { if (NegozioPan == 0) GoA = Sel; else GoB = SelB; }
	if (ManoDa >= 0 && Click() && GoA < 0 && GoB < 0) { if (ManoDa == 1 && In(XA, Y0, PW, PH)) GoA = 0; if (ManoDa == 0 && In(XB, Y0, PW, PH)) GoB = 0; }   // col mouse basta lasciarlo sul pannello
	const int32 Go = NegozioPan == 0 ? GoA : GoB; const int32 GoAltro = NegozioPan == 0 ? GoB : GoA; (void)GoAltro;
	if ((GoA >= 0 || GoB >= 0)) {
		const int32 Pan = GoA >= 0 ? 0 : 1; const int32 Ix = GoA >= 0 ? GoA : GoB;
		if (ManoDa < 0) { const bool bOk = Pan == 0 ? GM->NegozioVoci.IsValidIndex(Ix) : Ids.IsValidIndex(Ix);
			if (bOk) { ManoDa = Pan; ManoIdx = Ix; ManoNome = Pan == 0 ? NomiN[Ix] : NomiB[Ix]; ManoCol = Pan == 0 ? ColN[Ix] : ColB[Ix]; NegozioPan = 1 - Pan; GolaSfx2D(this, TEXT("Cassa"), 0.35f, 1.6f); } }
		else if (Pan == ManoDa) { ManoDa = -1; GolaSfx2D(this, TEXT("Cassa"), 0.3f, 0.9f); }   // rimesso dov'era
		else { if (ManoDa == 0 && GM->NegozioVoci.IsValidIndex(ManoIdx)) GM->NegozioCompra(ManoIdx, P); else if (ManoDa == 1 && Ids.IsValidIndex(ManoIdx)) GM->NegozioVendi(Ids[ManoIdx], P); ManoDa = -1; } }
	(void)Go;
	{ const float GX = NegozioPan == 0 ? XA + 30 * S : XB + 30 * S; const FVector2D Cc = CellaDC(GX, Y0 + 30 * S, Cols, Rows, FMath::Max(1, NegozioPan == 0 ? NomiN.Num() : NomiB.Num()), NegozioPan == 0 ? Sel : SelB);
	  if (ManoDa >= 0) { IconaDC(ManoNome, ManoCol, Cc.X + 14 * S, Cc.Y - 18 * S, 44 * S, true); Txt(ManoDa == 0 ? TEXT("Lascialo nella borsa per comprarlo") : TEXT("Lascialo al negozio per venderlo"), W * 0.5f, Y0 - 58 * S, FS(), 0.95f, CGold, 1); }
	  Manina(Cc.X + 8 * S, Cc.Y + 6 * S, ManoDa >= 0, 64 * S);
	  // il CARTELLINO DEL PREZZO accanto alla manina (come nel video di riferimento): quanto costa o quanto ti danno
	  { int32 MzPr = -1; const bool MzbCompra = ManoDa >= 0 ? ManoDa == 0 : NegozioPan == 0;
	    if (MzbCompra) { const int32 Ix = ManoDa >= 0 ? ManoIdx : Sel; if (GM->NegozioVoci.IsValidIndex(Ix)) MzPr = GM->ShopPrice(GM->NegozioVoci[Ix].Prezzo, P); }
	    else { const int32 Ix = ManoDa >= 0 ? ManoIdx : SelB; if (Ids.IsValidIndex(Ix)) MzPr = GM->NegozioPrezzoVendita(P, Ids[Ix]); }
	    if (MzPr >= 0) { const FString MzT = FString::Printf(TEXT("%s%d"), MzbCompra ? TEXT("") : TEXT("+"), MzPr); const float MzW = TxtW(MzT, FS(), 0.95f) + 30 * S, MzX = Cc.X + 58 * S, MzY = Cc.Y + 40 * S;
	      DrawRect(FLinearColor(0, 0, 0, 0.45f), MzX + 2 * S, MzY + 3 * S, MzW, 24 * S); DrawRect(FLinearColor(0.96f, 0.92f, 0.82f), MzX, MzY, MzW, 24 * S); Circle(MzX + 12 * S, MzY + 12 * S, 7 * S, FLinearColor(0.95f, 0.75f, 0.25f), 12);
	      Txt(MzT, MzX + 22 * S, MzY + 3 * S, FS(), 0.95f, MzbCompra && P->Monete < MzPr ? FLinearColor(0.75f, 0.12f, 0.1f) : FLinearColor(0.15f, 0.1f, 0.05f)); } } }
	// ACQUISTO RAPIDO (△ / Y / F): compra o vende l'oggetto sotto la manina senza trascinarlo
	if (ManoDa < 0 && JP({ EKeys::F, EKeys::Gamepad_FaceButton_Top })) { if (NegozioPan == 0 && GM->NegozioVoci.IsValidIndex(Sel)) GM->NegozioCompra(Sel, P); else if (NegozioPan == 1 && Ids.IsValidIndex(SelB)) GM->NegozioVendi(Ids[SelB], P); }
	if (Back()) { if (ManoDa >= 0) ManoDa = -1; else GM->CloseMenu(); }
}

// ---------------------------------------------------------------- BAULE DI CASA (deposito)
// Due colonne: addosso | nel baule. Schede Armi / Accessori. Conferma sposta dall'altra parte. L'arma in mano e quella iniziale restano addosso.
void AGolaHUD::DrawBaule(float W, float H) {
	if (!P) return;
	DrawRect(FLinearColor(0, 0, 0, 0.7f), 0, 0, W, H);
	const float PW = 900 * S, PH = 560 * S, PX = (W - PW) * 0.5f, PY = (H - PH) * 0.5f; Box(PX, PY, PW, PH, CPanel, CEdge);
	int32& Tab = GM->BauleTab; if (JP({ EKeys::Tab, EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder })) { Tab = 1 - Tab; GM->MenuSel = 0; }
	Txt(Tab == 0 ? TEXT("BAULE — [ARMI]  accessori") : TEXT("BAULE — armi  [ACCESSORI]"), PX + 24 * S, PY + 16 * S, FM(), 1.2f, CGold);
	if (Left()) BauleCol = 0; if (Right()) BauleCol = 1;
	TArray<FString> L, R;
	if (Tab == 0) { for (const FGolaArma& A : P->Armi) L.Add(FString::Printf(TEXT("%s +%d"), *A.Def, A.Livello)); for (const FGolaArma& A : GM->BauleArmi) R.Add(FString::Printf(TEXT("%s +%d"), *A.Def, A.Livello)); }
	else { for (const FGolaAccessorio& X : P->Borsa) L.Add(X.Nome); for (const FGolaAccessorio& X : GM->BauleAcc) R.Add(X.Nome); }
	const TArray<FString>& Cur = BauleCol == 0 ? L : R; int32& Sel = GM->MenuSel; const int32 N = Cur.Num();
	if (N) { if (Down()) Sel = (Sel + 1) % N; if (Up()) Sel = (Sel + N - 1) % N; Sel = FMath::Clamp(Sel, 0, N - 1); }
	int32 Go = -1;
	for (int32 c = 0; c < 2; c++) { const TArray<FString>& Rows = c == 0 ? L : R; const float X = PX + 24 * S + c * 440 * S, Y0 = PY + 64 * S;
		Txt(c == 0 ? TEXT("Addosso") : TEXT("Nel baule"), X, Y0 - 4 * S, FS(), 1.05f, CText);
		for (int32 i = 0; i < Rows.Num() && i < 14; i++) { const float Y = Y0 + 24 * S + i * 30 * S; const bool b = c == BauleCol && i == Sel;
			if (bMouseMoved && In(X, Y, 410 * S, 28 * S)) { BauleCol = c; Sel = i; } if (Click() && In(X, Y, 410 * S, 28 * S)) { BauleCol = c; Sel = i; Go = i; }
			if (b) DrawRect(FLinearColor(0.96f, 0.78f, 0.42f, 0.18f), X, Y, 410 * S, 28 * S);
			const bool bLock = c == 0 && Tab == 0 && P->Armi.IsValidIndex(i) && (P->Armi[i].bIniziale || i == P->ArmaSel);
			Txt(Rows[i] + (bLock ? TEXT("  (resta addosso)") : TEXT("")), X + 8 * S, Y + 4 * S, FS(), 1.f, b ? FLinearColor::White : CDim); } }
	if (Confirm()) Go = Sel;
	if (Go >= 0 && N) {
		if (Tab == 0) { if (BauleCol == 0) { if (P->Armi.IsValidIndex(Go) && !P->Armi[Go].bIniziale && Go != P->ArmaSel) { GM->BauleArmi.Add(P->Armi[Go]); const int32 C0 = P->ArmaSel; P->Armi.RemoveAt(Go); if (C0 > Go) P->ArmaSel = C0 - 1; } }
			else if (GM->BauleArmi.IsValidIndex(Go)) { P->Armi.Add(GM->BauleArmi[Go]); GM->BauleArmi.RemoveAt(Go); } }
		else { if (BauleCol == 0) { if (P->Borsa.IsValidIndex(Go)) { GM->BauleAcc.Add(P->Borsa[Go]); P->Borsa.RemoveAt(Go); } }
			else if (GM->BauleAcc.IsValidIndex(Go)) { P->Borsa.Add(GM->BauleAcc[Go]); GM->BauleAcc.RemoveAt(Go); } } }
	Txt(TEXT("Tab: armi ↔ accessori   ·   Sinistra/Destra: colonna   ·   Conferma: sposta   ·   Indietro: chiudi"), PX + PW * 0.5f, PY + PH - 30 * S, FS(), 0.95f, CDim, 1);
	if (Back()) GM->CloseMenu();
}

// ---------------------------------------------------------------- ABILITÀ E TALENTI (stile Skyrim: costellazioni)
// Sinistra/Destra: cambia abilità (16, in tre cieli). Su/Giù: scegli il talento della costellazione. Conferma: prendi un grado.
// In alto: livello del personaggio, punti talento, barra d'esperienza. Ogni abilità mostra il suo livello e la barra verso il prossimo.
void AGolaHUD::DrawCielo(float W, float H) {
	if (!P) return; P->Pg.Init(); FGolaPersonaggio& G = P->Pg;
	{ /* (20 nov) il cielo alla Skyrim: notte profonda, nebulose morbide, stelle che respirano */ const float MzT = GetWorld()->GetRealTimeSeconds();
	  DrawRect(FLinearColor(0.008f, 0.012f, 0.026f, 1.f), 0, 0, W, H);
	  static const FLinearColor MzNeb[3] = { FLinearColor(0.35f, 0.1f, 0.18f), FLinearColor(0.08f, 0.22f, 0.4f), FLinearColor(0.1f, 0.32f, 0.26f) };
	  const int32 MzCi = FGolaPerks::Cielo((EGolaAbilita)CieloAb);
	  for (int32 Nb = 0; Nb < 7; Nb++) { const float Nx = W * (0.15f + 0.7f * FMath::Frac(Nb * 0.618f + 0.11f)), Ny = H * (0.2f + 0.55f * FMath::Frac(Nb * 0.381f + 0.27f)); const FLinearColor Nc = MzNeb[(Nb + MzCi) % 3];
		for (int32 Ly = 0; Ly < 6; Ly++) { const float Rr = (90.f + Nb * 23.f) * S * (1.f + Ly * 0.55f); Circle(Nx + FMath::Sin(MzT * 0.05f + Nb) * 12.f * S, Ny, Rr, FLinearColor(Nc.R, Nc.G, Nc.B, 0.05f), 28); } }
	  for (int32 St = 0; St < 420; St++) { const float Sx = FMath::Frac(St * 0.7548777f) * W, Sy = FMath::Frac(St * 0.5698403f) * H; const float Br = 0.35f + 0.65f * FMath::Frac(St * 0.137f);
		const float Tw = 0.6f + 0.4f * FMath::Sin(MzT * (0.6f + FMath::Frac(St * 0.31f) * 1.6f) + St); const float Sz = (St % 17 == 0 ? 2.6f : St % 5 == 0 ? 1.7f : 1.1f) * S;
		DrawRect(FLinearColor(0.85f, 0.9f, 1.f, Br * Tw), Sx, Sy, Sz, Sz); if (St % 17 == 0) Circle(Sx + Sz * 0.5f, Sy + Sz * 0.5f, Sz * 2.5f, FLinearColor(0.7f, 0.8f, 1.f, 0.08f * Tw), 10); } }
	if (G.LivelliDaScegliere > 0) {   // LIVELLO: come Skyrim, +10 a Vita, Stamina o Magia
		static const TCHAR* Op[] = { TEXT("VITA"), TEXT("STAMINA"), TEXT("MAGIA") }; static const FLinearColor OC[] = { FLinearColor(0.9f, 0.3f, 0.3f), FLinearColor(0.35f, 0.85f, 0.4f), FLinearColor(0.4f, 0.55f, 1.f) };
		Txt(FString::Printf(TEXT("LIVELLO %d — scegli cosa cresce (+10)"), G.Livello), W * 0.5f, H * 0.3f, FL(), 1.2f, CGold, 1);
		if (Left()) LivSel = (LivSel + 2) % 3; if (Right()) LivSel = (LivSel + 1) % 3; int32 Go = -1;
		for (int32 i = 0; i < 3; i++) { const float X = W * 0.5f + (i - 1) * 240 * S, Y = H * 0.45f; const bool b = i == LivSel;
			if (bMouseMoved && In(X - 100 * S, Y - 10 * S, 200 * S, 60 * S)) LivSel = i; if (Click() && In(X - 100 * S, Y - 10 * S, 200 * S, 60 * S)) Go = i;
			DrawRect(OC[i] * (b ? 0.6f : 0.25f), X - 100 * S, Y - 10 * S, 200 * S, 60 * S); Txt(Op[i], X, Y + 6 * S, FM(), 1.2f, b ? FLinearColor::White : CDim, 1); }
		Txt(FString::Printf(TEXT("Vita %.0f   Stamina %.0f   Magia %.0f (+%.0f%% danno elementale)   (livelli da scegliere: %d)"), P->MaxHP, P->MaxStamina, G.Magia, G.Magia, G.LivelliDaScegliere), W * 0.5f, H * 0.6f, FS(), 1.05f, CText, 1);
		if (Confirm()) Go = LivSel;
		if (Go >= 0) { float V = P->MaxHP, St = P->MaxStamina, M = 0.f; if (FGolaPerks::ScegliLivello(G, Go, V, St, M)) { P->HP += V - P->MaxHP; P->MaxHP = V; P->Stamina += St - P->MaxStamina; P->MaxStamina = St; GM->Msg(FString::Printf(TEXT("+10 %s"), Op[Go])); } }
		if (Back()) GM->CloseMenu(); return; }
	const int32 NA = (int32)EGolaAbilita::Num;
	if (Left()) { CieloAb = (CieloAb + NA - 1) % NA; CieloSel = 0; } if (Right()) { CieloAb = (CieloAb + 1) % NA; CieloSel = 0; }
	const EGolaAbilita Ab = (EGolaAbilita)CieloAb; const int32 Cielo = FGolaPerks::Cielo(Ab);
	static const FLinearColor CC[3] = { FLinearColor(1.f, 0.45f, 0.35f), FLinearColor(0.45f, 0.65f, 1.f), FLinearColor(0.45f, 0.95f, 0.55f) };
	const FLinearColor Col = CC[Cielo];
	Txt(FString::Printf(TEXT("LIVELLO %d      punti talento: %d"), G.Livello, G.PuntiTalento), W * 0.5f, 24 * S, FM(), 1.2f, CGold, 1);
	{ const float Need = (G.Livello + 3) * 25.f; DrawRect(FLinearColor(1, 1, 1, 0.08f), W * 0.3f, 60 * S, W * 0.4f, 6 * S); DrawRect(CGold, W * 0.3f, 60 * S, W * 0.4f * FMath::Clamp(G.XpPersonaggio / Need, 0.f, 1.f), 6 * S); }
	// fila delle abilità in basso
	for (int32 i = 0; i < NA; i++) { const float X = W * 0.5f + (i - CieloAb) * 170 * S; if (X < -100 * S || X > W + 100 * S) continue; const bool b = i == CieloAb;
		const FGolaAbilitaStato& St = G.Ab[i];
		Txt(FGolaPerks::Nome((EGolaAbilita)i), X, H - 110 * S, b ? FM() : FS(), b ? 1.2f : 1.f, b ? FLinearColor::White : CC[FGolaPerks::Cielo((EGolaAbilita)i)] * 0.7f, 1);
		Txt(FString::Printf(TEXT("%.0f%s"), St.Livello, St.Leggendaria ? TEXT(" ★") : TEXT("")), X, H - 80 * S, FS(), 1.05f, b ? CGold : CDim, 1);
		if (b) { DrawRect(FLinearColor(1, 1, 1, 0.1f), X - 70 * S, H - 52 * S, 140 * S, 6 * S); DrawRect(Col, X - 70 * S, H - 52 * S, 140 * S * FMath::Clamp(St.Xp / FGolaPerks::XpPerLivello(St.Livello), 0.f, 1.f), 6 * S); } }
	// costellazione dell'abilità scelta
	TArray<const FGolaTalentoDef*> T; for (const FGolaTalentoDef& D : FGolaPerks::Talenti()) if (D.Ab == Ab) T.Add(&D);
	const float CX0 = W * 0.25f, CY0 = 100 * S, CW = W * 0.5f, CH = H - 260 * S;
	auto Pos = [&](const FGolaTalentoDef* D) { return FVector2D(CX0 + D->X * CW, CY0 + D->Y * CH); };
	for (const FGolaTalentoDef* D : T) if (D->Prima) if (const FGolaTalentoDef* Pr = FGolaPerks::Talento(D->Prima)) {   // linee tra le stelle
		const FVector2D A = Pos(Pr), B = Pos(D); if (G.Ha(D->Id)) { DrawLine(A.X, A.Y, B.X, B.Y, FLinearColor(Col.R, Col.G, Col.B, 0.18f), 7.f * S); DrawLine(A.X, A.Y, B.X, B.Y, FLinearColor(0.9f, 0.95f, 1.f, 0.9f), 1.6f * S); } else DrawLine(A.X, A.Y, B.X, B.Y, FLinearColor(0.7f, 0.8f, 1.f, 0.22f), 1.2f * S);   /* linee luminose come in Skyrim */
		const int32 Steps = 0; for (int32 k = 0; k < Steps; k++) { const FVector2D Q = A + (B - A) * (k / (float)Steps); DrawRect(G.Ha(D->Id) ? Col : FLinearColor(1, 1, 1, 0.18f), Q.X - 1 * S, Q.Y - 1 * S, 2 * S, 2 * S); } }
	if (T.Num()) { if (Down()) CieloSel = (CieloSel + 1) % T.Num(); if (Up()) CieloSel = (CieloSel + T.Num() - 1) % T.Num(); CieloSel = FMath::Clamp(CieloSel, 0, T.Num() - 1); }
	int32 Go = -1;
	for (int32 i = 0; i < T.Num(); i++) { const FVector2D Q = Pos(T[i]); const int32 Gr = G.Grado(T[i]->Id); const bool b = i == CieloSel; const float R = (b ? 11.f : 8.f) * S;
		if (bMouseMoved && In(Q.X - 16 * S, Q.Y - 16 * S, 32 * S, 32 * S)) CieloSel = i; if (Click() && In(Q.X - 16 * S, Q.Y - 16 * S, 32 * S, 32 * S)) { CieloSel = i; Go = i; }
		{ const FLinearColor Sc = Gr > 0 ? FLinearColor(1.f, 0.95f, 0.85f) : FLinearColor(0.55f, 0.62f, 0.75f);   /* stella col bagliore; le prese brillano e hanno i raggi */
		  for (int32 Gl = 3; Gl >= 1; Gl--) Circle(Q.X, Q.Y, R * (0.6f + Gl * 0.9f), FLinearColor(Gr > 0 ? Col.R : 0.5f, Gr > 0 ? Col.G : 0.6f, Gr > 0 ? Col.B : 0.8f, (Gr > 0 ? 0.16f : 0.06f) / Gl), 18);
		  Circle(Q.X, Q.Y, R * 0.42f, Sc, 14);
		  if (Gr > 0 || b) { const float Rl = R * (b ? 2.6f : 1.8f); DrawLine(Q.X - Rl, Q.Y, Q.X + Rl, Q.Y, FLinearColor(1, 1, 1, 0.55f), 1.2f * S); DrawLine(Q.X, Q.Y - Rl, Q.X, Q.Y + Rl, FLinearColor(1, 1, 1, 0.55f), 1.2f * S); }
		  if (b) Circle(Q.X, Q.Y, R * 1.6f, FLinearColor(1, 1, 1, 0.12f), 20); }
		Txt(T[i]->Gradi > 1 ? FString::Printf(TEXT("%s %d/%d"), T[i]->Nome, Gr, T[i]->Gradi) : FString(T[i]->Nome), Q.X, Q.Y + 12 * S, FS(), 0.95f, Gr > 0 ? FLinearColor::White : CDim, 1); }
	if (T.IsValidIndex(CieloSel)) { const FGolaTalentoDef* D = T[CieloSel]; FString Perche; const bool bOk = FGolaPerks::Prendibile(G, D->Id, Perche);
		Txt(D->Nome, W * 0.5f, H - 190 * S, FM(), 1.15f, Col, 1); Txt(D->Desc, W * 0.5f, H - 160 * S, FS(), 1.05f, CText, 1);
		Txt(bOk ? FString::Printf(TEXT("Conferma: prendi (richiede %s %d)"), FGolaPerks::Nome(D->Ab), D->Req + G.Grado(D->Id) * 20) : Perche, W * 0.5f, H - 136 * S, FS(), 1.f, bOk ? CGold : CDim, 1); }
	if (Confirm()) Go = CieloSel;
	if (Go >= 0 && T.IsValidIndex(Go)) { if (FGolaPerks::Prendi(G, T[Go]->Id)) GM->Msg(FString::Printf(TEXT("Talento: %s"), T[Go]->Nome)); }
	if (JP({ EKeys::L, EKeys::Gamepad_FaceButton_Top }) && G.Ab[CieloAb].Livello >= 100.f && FGolaPerks::RendiLeggendaria(G, Ab)) GM->Msg(FString::Printf(TEXT("%s è leggendaria: torna a 15, i punti talento tornano a te."), FGolaPerks::Nome(Ab)));
	Txt(TEXT("Sinistra/Destra: abilità   ·   Su/Giù: talento   ·   Conferma: prendi   ·   L: rendi leggendaria (a 100)   ·   Indietro: chiudi"), W * 0.5f, H - 24 * S, FS(), 0.95f, CDim, 1);
	if (Back()) GM->CloseMenu();
}

// ---------------------------------------------------------------- PAUSA
void AGolaHUD::DrawPause(float W, float H) {
	static const TCHAR* It[] = { TEXT("Riprendi"), TEXT("Comandi"), TEXT("Opzioni"), TEXT("Torna al titolo"), TEXT("Esci dal gioco") };
	DrawRect(FLinearColor(0, 0, 0, 0.6f), 0, 0, W, H);
	if (bOptions) { DrawOptions(W, H); return; }
	const float PW = 380 * S, PH = 350 * S, PX = (W - PW) * 0.5f, PY = (H - PH) * 0.5f;
	Box(PX, PY, PW, PH, CPanel, CEdge); Txt(TEXT("PAUSA"), PX + PW * 0.5f, PY + 18 * S, FM(), 1.3f, CGold, 1);
	if (P && !bControls) { const float CW = 300 * S, CH = 590 * S; SchedaPersonaggioDC(FMath::Max(10 * S, PX - CW - 30 * S), FMath::Max(10 * S, (H - CH) * 0.5f), CW, CH); }   // la scheda del personaggio accanto alla pausa
	if (!bControls) {
		if (!GM->QteAttivo() && GM->CutLine < 0) Txt(P->bPad ? TEXT("Y   Diario e bestiario") : TEXT("L   Diario e bestiario"), PX + PW * 0.5f, PY + PH - 32 * S, FS(), 1.f, CGold, 1);
		if (Down()) PauseSel = (PauseSel + 1) % 5; if (Up()) PauseSel = (PauseSel + 4) % 5;
		bool bGo = Confirm();
		for (int i = 0; i < 5; i++) { const float Y = PY + 74 * S + i * 50 * S; const bool bSel = i == PauseSel;
			if (bMouseMoved && In(PX + 20 * S, Y - 6 * S, PW - 40 * S, 40 * S)) PauseSel = i; if (Click() && In(PX + 20 * S, Y - 6 * S, PW - 40 * S, 40 * S)) { PauseSel = i; bGo = true; }
			if (bSel) DrawRect(FLinearColor(0.96f, 0.78f, 0.42f, 0.15f), PX + 20 * S, Y - 6 * S, PW - 40 * S, 40 * S);
			Txt(It[i], PX + PW * 0.5f, Y, FM(), 1.2f, bSel ? FLinearColor::White : CDim, 1); }
		if (bGo) {
			if (PauseSel == 0) { bPauseOpen = false; GM->TogglePause(); }
			else if (PauseSel == 1) bControls = true;
			else if (PauseSel == 2) { bOptions = true; OptSel = 0; }
			else if (PauseSel == 3) { GM->SaveGame(TEXT("uscita")); UGameplayStatics::OpenLevel(this, FName(TEXT("Gola"))); }
			else { GM->SaveGame(TEXT("uscita")); UKismetSystemLibrary::QuitGame(this, PC, EQuitPreference::Quit, false); }   /* (20 nov) uscendo si salva */
		}
		if (Back() || JP({ EKeys::Gamepad_Special_Right })) { bPauseOpen = false; GM->TogglePause(); }
	} else if (Back() || Confirm() || Click()) bControls = false;
}



static TArray<FString> GolaHudRighe(const AHUD& Hud, const FString& Testo, UFont* Font, float Scala, float Limite);

// ---------------------------------------------------------------- BACHECA DELLA GILDA e NEGOZIO
void AGolaHUD::DrawGuildMenu(float W, float H) {
	struct FRowM { FString L, R; bool bLocked = false; bool bGold = false; int32 Kind = 0; int32 Idx = 0; };   // Kind 1 consegna, 2 accetta, 3 compra, 9 chiudi
	TArray<FRowM> Rows; FString Title, Foot;
	if (GM->MenuKind == 4) { DrawForge(W, H); return; }
	if (GM->MenuKind == 6) { DrawArgano(W, H); return; }
	if (GM->MenuKind == 7) { DrawCucina(W, H); return; }
	if (GM->MenuKind == 8) { DrawPesca(W, H); return; }
	if (GM->MenuKind == 9) { DrawTaverna(W, H); return; }
	if (GM->MenuKind == 10) { DrawArmi(W, H); return; }
	if (GM->MenuKind == 14) { DrawOggetti(W, H); return; }
	if (GM->MenuKind == 15) { DrawEquip(W, H); return; }
	if (GM->MenuKind == 16) { DrawMappa(W, H); return; }
	if (GM->MenuKind == 11) { DrawNegozio(W, H); return; }
	if (GM->MenuKind == 12) { DrawBaule(W, H); return; }
	if (GM->MenuKind == 13) { DrawCielo(W, H); return; }
	if (GM->MenuKind == 3) {
		// Ordine visivo delle schede. DiaryTab conserva il valore storico 1 per il bestiario.
		const int32 MzSchede[] = { 0, 2, 1 };
		const TCHAR* MzTitoli[] = { TEXT("Diario del Lanternaio"), TEXT("Ninna nanna di Soglia"), TEXT("Bestiario") };
		const float MzW = FMath::Min(W - 40 * S, 940 * S), MzX = (W - MzW) * 0.5f;
		const float MzH = FMath::Min(H - 40 * S, 570 * S), MzY = (H - MzH) * 0.5f;
		const float MzTabW = MzW / 3.f;
		if (Back() || JP({ EKeys::L, EKeys::Gamepad_Special_Right })) { GM->CloseMenu(); return; }
		if (!AGolaGameMode::bLoreOn) DiaryTab = 1;
		else {
			int32 MzTab = DiaryTab == 0 ? 0 : DiaryTab == 2 ? 1 : 2;
			if (Left() || JP({ EKeys::Gamepad_LeftShoulder })) MzTab = (MzTab + 2) % 3;
			else if (Right() || JP({ EKeys::Gamepad_RightShoulder })) MzTab = (MzTab + 1) % 3;
			for (int32 MzI = 0; MzI < 3; ++MzI) {
				if (Click() && In(MzX + MzI * MzTabW, MzY, MzTabW, 52 * S)) MzTab = MzI;
			}
			if (DiaryTab != MzSchede[MzTab]) { DiaryTab = MzSchede[MzTab]; GM->MenuSel = 0; }
		}

		Box(MzX, MzY, MzW, MzH, CPanel, CEdge);
		for (int32 MzI = 0; MzI < 3; ++MzI) {
			if (!AGolaGameMode::bLoreOn && MzSchede[MzI] != 1) continue;
			const bool bMzAttiva = DiaryTab == MzSchede[MzI];
			const float MzTX = MzX + MzI * MzTabW;
			Txt(MzTitoli[MzI], MzTX + MzTabW * 0.5f, MzY + 17 * S, FM(), 1.15f, bMzAttiva ? CGold : CText, 1);
			DrawRect(bMzAttiva ? CGold : CEdge, MzTX, MzY + 50 * S, MzTabW, (bMzAttiva ? 3 : 1) * S);
		}

		// Soltanto voci raccolte. Nessuna posizione vuota tradisce ciò che manca.
		TArray<FString> MzVoci;
		const bool bMzBestie = DiaryTab == 1;
		if (bMzBestie) {
			GM->BestiaryKills.GetKeys(MzVoci);
			MzVoci.Sort();
		} else if (DiaryTab == 0) {
			const int32 MzTotale = GolaPagineTotali();
			// Il salvataggio conserva l'indice 19 per il foglio strappato, prima della firma.
			for (int32 MzPos = 0; MzPos < MzTotale; ++MzPos) {
				const int32 MzI = MzTotale > 19 && MzPos == 18 ? 19 : MzPos == 19 ? 18 : MzPos;
				if (!GM->Flags.Contains(FString::Printf(TEXT("pagina_%d"), MzI))) continue;
				FString MzPagina = GolaPagina(MzI);
				if (!MzPagina.IsEmpty()) MzVoci.Add(MoveTemp(MzPagina));
			}
			GolaPatto::Diario(GM, MzVoci);
		} else {
			for (int32 MzI = 1; MzI <= 7; ++MzI) {
				if (!GM->Flags.Contains(FString::Printf(TEXT("verso_%d"), MzI))) continue;
				FString MzVerso = GolaVerso(MzI);
				if (!MzVerso.IsEmpty()) MzVoci.Add(MoveTemp(MzVerso));
			}
		}

		const float MzFondo = MzY + MzH - 58 * S;
		const float MzCentro = W * 0.5f;
		const float MzChiudiX = MzX + MzW - 142 * S;
		if (Click() && In(MzChiudiX, MzFondo, 142 * S, 58 * S)) { GM->CloseMenu(); return; }
		DrawRect(CEdge, MzX, MzFondo, MzW, 1.f);
		Txt(P->bPad ? TEXT("B   Indietro") : TEXT("Esc   Indietro"), MzChiudiX + 71 * S, MzFondo + 19 * S, FS(), 1.f, CGold, 1);
		if (AGolaGameMode::bLoreOn) Txt(P->bPad ? TEXT("LB / RB   Schede") : TEXT("Sinistra / destra   Schede"), MzX + 24 * S, MzFondo + 19 * S, FS(), 1.f, CText);
		if (MzVoci.IsEmpty()) {
			const TCHAR* MzVuoto = bMzBestie ? TEXT("Il bestiario è ancora vuoto.") : DiaryTab == 0 ? TEXT("Non hai ancora trovato pagine.") : TEXT("Non hai ancora raccolto versi.");
			Txt(MzVuoto, MzCentro, H * 0.5f - 10 * S, FM(), 1.2f, CText, 1);
			return;
		}

		// Sfoglia senza aprire un dialogo o modificare le missioni. I versi formano una sola strofa.
		int32& MzSel = GM->MenuSel;
		const float MzRigaH = 29 * S, MzTop = MzY + 76 * S;
		const int32 MzCap = FMath::Max(1, FMath::FloorToInt((MzFondo - 18 * S - MzTop) / MzRigaH));
		const bool bMzSu = Up() || JP({ EKeys::MouseScrollUp });
		const bool bMzGiu = Down() || JP({ EKeys::MouseScrollDown }) || Confirm();
		if (DiaryTab == 2) {
			TArray<FString> MzStrofa;
			for (const FString& MzVerso : MzVoci) MzStrofa.Append(GolaHudRighe(*this, MzVerso, FS(), 1.25f * S, MzW - 80 * S));
			const int32 MzUltima = FMath::Max(0, MzStrofa.Num() - MzCap);
			MzSel = FMath::Clamp(MzSel + (bMzSu ? -1 : bMzGiu ? 1 : 0), 0, MzUltima);
			const int32 MzN = FMath::Min(MzCap, MzStrofa.Num());
			const float MzInizio = MzTop + (MzCap - MzN) * MzRigaH * 0.5f;
			for (int32 MzI = 0; MzI < MzN; ++MzI) Txt(MzStrofa[MzSel + MzI], MzCentro, MzInizio + MzI * MzRigaH, FS(), 1.25f, CText, 1);
			if (MzUltima > 0) Txt(TEXT("Su / giù   Scorri"), MzCentro, MzFondo + 19 * S, FS(), 1.f, CText, 1);
			return;
		}

		const float MzListaW = MzW * 0.32f;
		MzSel = FMath::Clamp(MzSel, 0, MzVoci.Num() - 1);
		if (bMzSu) MzSel = (MzSel + MzVoci.Num() - 1) % MzVoci.Num();
		else if (bMzGiu) MzSel = (MzSel + 1) % MzVoci.Num();
		const int32 MzPrima = FMath::Clamp(MzSel - MzCap / 2, 0, FMath::Max(0, MzVoci.Num() - MzCap));
		if (Click() && In(MzX, MzTop - 5 * S, MzListaW, MzCap * MzRigaH)) {
			const int32 MzClic = MzPrima + FMath::FloorToInt((Mouse.Y - MzTop + 5 * S) / MzRigaH);
			if (MzVoci.IsValidIndex(MzClic)) MzSel = MzClic;
		}
		DrawRect(CEdge, MzX + MzListaW, MzTop - 8 * S, 1.f, MzFondo - MzTop - 8 * S);
		for (int32 MzI = MzPrima; MzI < FMath::Min(MzVoci.Num(), MzPrima + MzCap); ++MzI) {
			const float MzRigaY = MzTop + (MzI - MzPrima) * MzRigaH;
			FString MzNome = MzVoci[MzI].Left(38).Replace(TEXT("\n"), TEXT(" "));
			if (MzNome.Len() < MzVoci[MzI].Len() || TxtW(MzNome, FS(), 1.f) > MzListaW - 40 * S) {
				while (!MzNome.IsEmpty() && TxtW(MzNome, FS(), 1.f) > MzListaW - 55 * S) MzNome.LeftChopInline(1, EAllowShrinking::No);
				MzNome += TEXT("…");
			}
			if (MzI == MzSel) DrawRect(FLinearColor(0.96f, 0.78f, 0.42f, 0.15f), MzX + 8 * S, MzRigaY - 5 * S, MzListaW - 16 * S, MzRigaH - 1);
			Txt(MzNome, MzX + 20 * S, MzRigaY, FS(), 1.f, MzI == MzSel ? CGold : CText);
		}
		const FString MzLettura = bMzBestie ? MzVoci[MzSel] + TEXT("\n") + GM->BestiaryEntry(MzVoci[MzSel]) : MzVoci[MzSel];
		const float MzTestoX = MzX + MzListaW + 28 * S, MzTestoW = MzW - MzListaW - 56 * S;
		TArray<FString> MzParagrafi;
		MzLettura.ParseIntoArrayLines(MzParagrafi, true);
		TArray<FString> MzRighe;
		float MzSc = 1.25f;
		for (;;) {
			MzRighe.Reset();
			for (const FString& MzPar : MzParagrafi) MzRighe.Append(GolaHudRighe(*this, MzPar, FS(), MzSc * S, MzTestoW));
			if (MzRighe.Num() * 22 * MzSc * S <= MzFondo - MzTop - 12 * S || MzSc <= 0.9f) break;
			MzSc = FMath::Max(0.9f, MzSc - 0.05f);
		}
		for (int32 MzI = 0; MzI < MzRighe.Num(); ++MzI) Txt(MzRighe[MzI], MzTestoX, MzTop + MzI * 22 * MzSc * S, FS(), MzSc, CText);
		Txt(P->bPad ? TEXT("Su / giù   Sfoglia     A   Avanti") : TEXT("Su / giù   Sfoglia     Invio   Avanti"), MzCentro, MzFondo + 19 * S, FS(), 1.f, CText, 1);
		return;
	}
	if (GM->MenuKind != 1) { DrawShop(W, H); return; }
	if (GM->MenuKind == 1) {
		GM->RefreshBoard(P);
		Title = FString::Printf(TEXT("BACHECA DELLA GILDA  —  rango %s  ·  %d punti"), *AGolaGameMode::RankName((int32)P->Rank), P->GuildPoints);
		const int32 Nx = (int32)P->Rank + 1; Foot = Nx <= 6 ? FString::Printf(TEXT("Prossimo rango %s: %d punti, poi l'esame. Rango più alto = missioni più difficili e pagate meglio, piani più profondi coperti dalla Gilda."), *AGolaGameMode::RankName(Nx), AGolaGameMode::RankPoints(Nx)) : FString(TEXT("Rango massimo."));
		for (int32 i = 0; i < GM->Quests.Num(); i++) { const FGolaQuest& Q = GM->Quests[i]; int32 Hv = Q.Have; if (Q.Type == 2) { int32 Tot = 0; for (auto& Kv : GM->Materials) Tot += Kv.Value; Hv = FMath::Min(Tot, Q.Need); }
			FRowM R; R.Kind = 1; R.Idx = i; R.bGold = Hv >= Q.Need; R.L = FString::Printf(TEXT("[in corso] %s"), *Q.Title); R.R = Hv >= Q.Need ? TEXT("CONSEGNA") : FString::Printf(TEXT("%d/%d"), Hv, Q.Need); Rows.Add(R); }
		for (int32 i = 0; i < GM->Board.Num(); i++) { const FGolaQuest& Q = GM->Board[i];
			FRowM R; R.Kind = 2; R.Idx = i; R.bLocked = Q.Rank > (int32)P->Rank; R.bGold = Q.Type == 4; R.L = FString::Printf(TEXT("[%s] %s"), *AGolaGameMode::RankName(Q.Rank), *Q.Title);
			R.R = R.bLocked ? FString::Printf(TEXT("serve rango %s"), *AGolaGameMode::RankName(Q.Rank)) : Q.Type == 4 ? TEXT("esame") : FString::Printf(TEXT("%d monete · %d pt"), Q.Pay, Q.Pts); Rows.Add(R); }
	} else {
		Title = FString::Printf(TEXT("ERBORISTA — ERBE AMARE  ·  monete %d"), P->Monete); Foot = FString::Printf(TEXT("Sconto della Gilda: %d%% (rango %s)."), 5 * (int32)P->Rank, *AGolaGameMode::RankName((int32)P->Rank));
		struct FItem { const TCHAR* N; int32 Base; }; static const FItem It[] = { { TEXT("Erba curativa (H)"), 15 }, { TEXT("Acqua benedetta (J)"), 12 }, { TEXT("Erba amara: il Vuoto si ritira"), 20 }, { TEXT("Bussola di sangue (B): trova i boss"), 120 } };
		for (int32 i = 0; i < 4; i++) { FRowM R; R.Kind = 3; R.Idx = i; R.L = It[i].N; const int32 Pr = GM->ShopPrice(It[i].Base, P);
			if (i == 0) R.L += FString::Printf(TEXT("   (ne hai %d)"), P->Potions); if (i == 1) R.L += FString::Printf(TEXT("   (%d/5)"), P->AcquaBenedetta);
			R.bLocked = (i == 3 && P->bHasCompass) || (i == 1 && P->AcquaBenedetta >= 5) || P->Monete < Pr; R.R = (i == 3 && P->bHasCompass) ? TEXT("già tua") : FString::Printf(TEXT("%d monete"), Pr); Rows.Add(R); }
		int32 Tot = 0; for (auto& Kv : GM->Materials) Tot += Kv.Value;
		FRowM Sv; Sv.Kind = 3; Sv.Idx = 9; Sv.L = FString::Printf(TEXT("Vendi tutti i materiali (%d)"), Tot); Sv.R = FString::Printf(TEXT("+%d monete"), Tot * 5); Sv.bLocked = Tot == 0; Rows.Add(Sv);
	}
	FRowM Cl; Cl.Kind = 9; Cl.L = TEXT("Chiudi"); Rows.Add(Cl);
	int32& Sel = GM->MenuSel; Sel = FMath::Clamp(Sel, 0, Rows.Num() - 1);
	if (Down()) Sel = (Sel + 1) % Rows.Num(); if (Up()) Sel = (Sel - 1 + Rows.Num()) % Rows.Num();
	DrawRect(FLinearColor(0, 0, 0, 0.55f), 0, 0, W, H);
	FString Story;   // la piccola storia della missione scelta (premessa): chi la chiede e perché
	if (Rows.IsValidIndex(Sel)) { const FRowM& Rs = Rows[Sel]; if (Rs.Kind == 1 && GM->Quests.IsValidIndex(Rs.Idx)) Story = GM->Quests[Rs.Idx].Giver + TEXT(": ") + GM->QuestStory(GM->Quests[Rs.Idx], false); else if (Rs.Kind == 2 && GM->Board.IsValidIndex(Rs.Idx)) Story = GM->Board[Rs.Idx].Giver + TEXT(": ") + GM->QuestStory(GM->Board[Rs.Idx], false); }
	const float StoryH = Story.IsEmpty() ? 0.f : 66 * S;
	const float PW = FMath::Min(W * 0.86f, 980 * S), RH = 30 * S, PH = 110 * S + Rows.Num() * RH + 40 * S + StoryH, PX = (W - PW) * 0.5f, PY = FMath::Max(20.f, (H - PH) * 0.5f);
	Box(PX, PY, PW, PH, CPanel, CEdge); Txt(Title, PX + 26 * S, PY + 16 * S, FM(), 1.1f, CGold);
	Txt(Foot, PX + 26 * S, PY + 46 * S, FS(), 0.9f, CDim);
	bool bGo = Confirm();
	for (int32 i = 0; i < Rows.Num(); i++) { const float Yr = PY + 76 * S + i * RH; const bool bS = i == Sel; const FRowM& R = Rows[i];
		if (bMouseMoved && In(PX + 16 * S, Yr - 3 * S, PW - 32 * S, RH)) Sel = i; if (Click() && In(PX + 16 * S, Yr - 3 * S, PW - 32 * S, RH)) { Sel = i; bGo = true; }
		if (bS) DrawRect(FLinearColor(0.96f, 0.78f, 0.42f, 0.15f), PX + 16 * S, Yr - 3 * S, PW - 32 * S, RH - 2);
		const FLinearColor C = R.bLocked ? FLinearColor(0.45f, 0.43f, 0.4f) : R.bGold ? CGold : (bS ? FLinearColor::White : CText);
		Txt(R.L, PX + 30 * S, Yr + 2 * S, FS(), 1.0f, C); Txt(R.R, PX + PW - 30 * S, Yr + 2 * S, FS(), 1.0f, C, 2); }
	if (!Story.IsEmpty()) { const float Sy = PY + PH - 28 * S - StoryH; DrawRect(FLinearColor(1, 1, 1, 0.04f), PX + 16 * S, Sy - 4 * S, PW - 32 * S, StoryH - 6 * S); Wrap(Story, PX + 30 * S, Sy, PW - 60 * S, FS(), 0.95f, FLinearColor(0.86f, 0.8f, 0.68f), 19 * S, 0, 260); }
	Txt(TEXT("frecce: scegli   ·   Invio: accetta / consegna / compra   ·   Esc: chiudi"), PX + PW * 0.5f, PY + PH - 28 * S, FS(), 0.85f, CDim, 1);
	if (bGo) { const FRowM R = Rows[Sel]; FString Why;
		if (R.Kind == 9) { GM->CloseMenu(); return; }
		if (R.Kind == 1) { GM->TurnIn(R.Idx, Why); GM->Msg(Why); }
		if (R.Kind == 2) { GM->AcceptQuest(R.Idx, Why); GM->Msg(Why); }
		if (R.Kind == 3) { if (R.Idx == 9) { int32 Tot = 0; for (auto& Kv : GM->Materials) { Tot += Kv.Value; Kv.Value = 0; } P->Monete += Tot * 5; GM->Msg(FString::Printf(TEXT("Venduti %d materiali: +%d monete."), Tot, Tot * 5)); }
			else if (!R.bLocked) { static const int32 Base[] = { 15, 12, 20, 120 }; const int32 Pr = GM->ShopPrice(Base[R.Idx], P); P->Monete -= Pr;
				if (R.Idx == 0) P->Potions++; else if (R.Idx == 1) P->AcquaBenedetta = FMath::Min(5, P->AcquaBenedetta + 1); else if (R.Idx == 2) P->AddVuoto(-30.f); else P->bHasCompass = true;
				GM->Msg(FString::Printf(TEXT("Comprato: %s (−%d monete)."), *R.L, Pr)); }
			else GM->Msg(TEXT("Non puoi comprarlo (monete insufficienti o già al massimo).")); } }
	if (Back()) GM->CloseMenu();
}


// ---------------------------------------------------------------- BOTTEGA DELL'ERBORISTA (Dark Cloud, rimodernato)
void AGolaHUD::Circle(float X, float Y, float R, FLinearColor C, int32 Sides) {
	if (!Canvas) return; FCanvasNGonItem It(FVector2D(X, Y), FVector2D(R, R), Sides, GWhiteTexture, C); It.BlendMode = SE_BLEND_Translucent; Canvas->DrawItem(It);
}
void AGolaHUD::ShopIcon(int32 Kind, float X, float Y, float Sz, FLinearColor Tint) {
	const float R = Sz * 0.5f; const float Cx = X + R, Cy = Y + R;
	Circle(Cx, Cy, R, FLinearColor(0, 0, 0, 0.45f)); Circle(Cx, Cy, R * 0.92f, FLinearColor(0.2f, 0.15f, 0.09f, 0.95f)); Circle(Cx, Cy - R * 0.1f, R * 0.7f, FLinearColor(1, 0.9f, 0.6f, 0.06f));
	switch (Kind) {
	case 0: {   // erba curativa: tre foglie verdi e lo stelo
		DrawLine(Cx, Cy + R * 0.6f, Cx, Cy - R * 0.1f, FLinearColor(0.3f, 0.45f, 0.18f), FMath::Max(1.f, Sz * 0.05f));
		for (int i = -1; i <= 1; i++) { FCanvasNGonItem L(FVector2D(Cx + i * R * 0.32f, Cy - R * 0.15f - (i == 0 ? R * 0.2f : 0)), FVector2D(R * 0.2f, R * 0.38f), 12, GWhiteTexture, i == 0 ? FLinearColor(0.35f, 0.75f, 0.28f) : FLinearColor(0.25f, 0.6f, 0.2f)); Canvas->DrawItem(L); }
		Circle(Cx - R * 0.05f, Cy - R * 0.45f, R * 0.08f, FLinearColor(1, 1, 0.8f, 0.5f), 8); break; }
	case 1: {   // acqua benedetta: fiasca azzurra col tappo
		Circle(Cx, Cy + R * 0.18f, R * 0.48f, FLinearColor(0.75f, 0.85f, 0.95f, 0.9f)); Circle(Cx, Cy + R * 0.22f, R * 0.4f, FLinearColor(0.25f, 0.55f, 0.95f, 0.95f));
		DrawRect(FLinearColor(0.75f, 0.85f, 0.95f, 0.9f), Cx - R * 0.14f, Cy - R * 0.55f, R * 0.28f, R * 0.4f); DrawRect(FLinearColor(0.5f, 0.32f, 0.16f), Cx - R * 0.18f, Cy - R * 0.68f, R * 0.36f, R * 0.18f);
		Circle(Cx - R * 0.16f, Cy + R * 0.05f, R * 0.1f, FLinearColor(1, 1, 1, 0.7f), 8); break; }
	case 2: {   // erba amara: radice viola scura con foglie spinose
		DrawLine(Cx, Cy + R * 0.65f, Cx, Cy - R * 0.05f, FLinearColor(0.35f, 0.2f, 0.3f), FMath::Max(1.f, Sz * 0.07f));
		for (int i = -1; i <= 1; i += 2) { FCanvasNGonItem L(FVector2D(Cx + i * R * 0.28f, Cy - R * 0.22f), FVector2D(R * 0.28f, R * 0.16f), 3, GWhiteTexture, FLinearColor(0.45f, 0.25f, 0.5f)); Canvas->DrawItem(L); }
		Circle(Cx, Cy - R * 0.42f, R * 0.18f, FLinearColor(0.6f, 0.3f, 0.65f), 6); break; }
	case 3: {   // bussola di sangue: cassa d'oro, quadrante scuro, ago rosso
		Circle(Cx, Cy, R * 0.66f, FLinearColor(0.85f, 0.65f, 0.25f)); Circle(Cx, Cy, R * 0.54f, FLinearColor(0.1f, 0.07f, 0.06f));
		const float A = Clock * 2.2f; DrawLine(Cx, Cy, Cx + FMath::Cos(A) * R * 0.48f, Cy + FMath::Sin(A) * R * 0.48f, FLinearColor(0.9f, 0.1f, 0.08f), FMath::Max(1.5f, Sz * 0.06f));
		DrawLine(Cx, Cy, Cx - FMath::Cos(A) * R * 0.3f, Cy - FMath::Sin(A) * R * 0.3f, FLinearColor(0.8f, 0.8f, 0.75f), FMath::Max(1.f, Sz * 0.04f)); Circle(Cx, Cy, R * 0.07f, FLinearColor(0.85f, 0.65f, 0.25f), 8); break; }
	case 4: {   // moneta
		Circle(Cx, Cy, R * 0.6f, FLinearColor(0.75f, 0.55f, 0.15f)); Circle(Cx, Cy, R * 0.48f, FLinearColor(0.98f, 0.8f, 0.3f)); DrawRect(FLinearColor(0.75f, 0.55f, 0.15f), Cx - R * 0.08f, Cy - R * 0.3f, R * 0.16f, R * 0.6f); break; }
	case 5: {   // incudine e martello
		DrawRect(FLinearColor(0.3f, 0.3f, 0.33f), Cx - R * 0.55f, Cy, R * 1.1f, R * 0.22f); DrawRect(FLinearColor(0.22f, 0.22f, 0.25f), Cx - R * 0.2f, Cy + R * 0.22f, R * 0.4f, R * 0.3f); DrawRect(FLinearColor(0.3f, 0.3f, 0.33f), Cx - R * 0.4f, Cy + R * 0.5f, R * 0.8f, R * 0.12f);
		DrawLine(Cx + R * 0.1f, Cy - R * 0.1f, Cx + R * 0.5f, Cy - R * 0.6f, FLinearColor(0.45f, 0.28f, 0.14f), FMath::Max(1.5f, Sz * 0.07f)); DrawRect(FLinearColor(0.55f, 0.55f, 0.6f), Cx + R * 0.3f, Cy - R * 0.75f, R * 0.4f, R * 0.2f);
		Circle(Cx - R * 0.3f, Cy - R * 0.1f, R * 0.06f, FLinearColor(1.f, 0.6f, 0.1f, 0.9f), 6); break; }
	case 6: {   // spada che evolve: lama chiara, alone dorato
		Circle(Cx, Cy, R * 0.7f, FLinearColor(1.f, 0.8f, 0.3f, 0.12f + 0.06f * FMath::Sin(Clock * 3.f)), 20);
		DrawLine(Cx - R * 0.45f, Cy + R * 0.45f, Cx + R * 0.45f, Cy - R * 0.45f, FLinearColor(0.85f, 0.88f, 0.92f), FMath::Max(2.f, Sz * 0.1f));
		DrawLine(Cx - R * 0.5f, Cy + R * 0.15f, Cx - R * 0.15f, Cy + R * 0.5f, FLinearColor(0.85f, 0.65f, 0.25f), FMath::Max(2.f, Sz * 0.08f)); break; }
	default: {  // materiale dell'Abisso: gemma grezza del suo colore
		FCanvasNGonItem G(FVector2D(Cx, Cy), FVector2D(R * 0.55f, R * 0.62f), 6, GWhiteTexture, Tint); Canvas->DrawItem(G);
		FCanvasNGonItem G2(FVector2D(Cx - R * 0.12f, Cy - R * 0.15f), FVector2D(R * 0.22f, R * 0.25f), 6, GWhiteTexture, FLinearColor(1, 1, 1, 0.35f)); G2.BlendMode = SE_BLEND_Translucent; Canvas->DrawItem(G2); break; }
	}
}
void AGolaHUD::DrawShop(float W, float H) {
	if (LastMenuKind != GM->MenuKind) { ShopOpenT = 0.f; ShopTab = 0; ShopLineT = 0.f; LastCoins = P->Monete; }
	LastMenuKind = GM->MenuKind;
	ShopOpenT = FMath::Min(1.f, ShopOpenT + RealDt * 4.f); ShopBuyT = FMath::Max(0.f, ShopBuyT - RealDt); CoinPulse = FMath::Max(0.f, CoinPulse - RealDt * 2.f); ShopLineT = FMath::Max(0.f, ShopLineT - RealDt);
	if (LastCoins >= 0 && LastCoins != P->Monete) CoinPulse = 1.f; LastCoins = P->Monete;
	const float Ease = 1.f - FMath::Pow(1.f - ShopOpenT, 3.f);
	static const TCHAR* Greet[] = { TEXT("«Entra, entra. Pulisciti i piedi: la Gola si attacca alle suole.»"), TEXT("«Erbe fresche di stamattina. Beh... di questa settimana.»"), TEXT("«Hai la faccia di chi è sceso. Ti serve qualcosa di amaro.»"), TEXT("«Non chiedermi da dove viene l'acqua. Chiedimi quanto costa.»") };
	static const TCHAR* Names[] = { TEXT("Erba curativa"), TEXT("Acqua benedetta"), TEXT("Erba amara"), TEXT("Bussola di sangue") };
	static const TCHAR* Desc[] = {
		TEXT("Foglie di malva nera pestate col sale. Premi H per masticarne una: richiude le ferite. Sa di terra bagnata."),
		TEXT("Acqua del pozzo di Soglia, benedetta da chi non ci crede più. Premi J: la sete si spegne per un bel po'. Ne porti al massimo 5."),
		TEXT("Radice che cresce solo dove la Gola ha respirato. Il Vuoto si ritira subito di 30. Amara come la verità."),
		TEXT("Un ago di ferro bagnato nel sangue di un boss. Premi B e punta verso chi ha mangiato di più. Se ne compra una sola.") };
	static const int32 Base[] = { 15, 12, 20, 120 };
	// righe: compra (4 voci) oppure vendi (un materiale per riga + vendi tutto)
	struct FSR { FString N, Sub; int32 Price = 0; bool bLocked = false; int32 Icon = 0; FString Mat; FLinearColor Tint = FLinearColor::White; };
	TArray<FSR> Rows; int32 Tot = 0; for (auto& Kv : GM->Materials) Tot += Kv.Value;
	if (ShopTab == 0) for (int32 i = 0; i < 4; i++) { FSR R; R.N = Names[i]; R.Icon = i; R.Price = GM->ShopPrice(Base[i], P);
		R.Sub = i == 0 ? FString::Printf(TEXT("ne hai %d"), P->Potions) : i == 1 ? FString::Printf(TEXT("fiasche %d/5"), P->AcquaBenedetta) : i == 2 ? FString::Printf(TEXT("Vuoto %.0f"), P->Vuoto) : (P->bHasCompass ? TEXT("già tua") : TEXT("pezzo unico"));
		R.bLocked = (i == 3 && P->bHasCompass) || (i == 1 && P->AcquaBenedetta >= 5) || P->Monete < R.Price; Rows.Add(R); }
	else { for (auto& Kv : GM->Materials) if (Kv.Value > 0) { FSR R; R.N = Kv.Key; R.Mat = Kv.Key; R.Icon = 9; R.Price = 5; R.Sub = FString::Printf(TEXT("x%d"), Kv.Value); const uint32 Hh = GetTypeHash(Kv.Key); R.Tint = FLinearColor::MakeFromHSV8((uint8)(Hh % 255), 120, 200); Rows.Add(R); }
		FSR All; All.N = FString::Printf(TEXT("Vendi tutto (%d)"), Tot); All.Icon = 4; All.Price = Tot * 5; All.bLocked = Tot == 0; All.Sub = TEXT("svuota la sacca"); Rows.Add(All); }
	int32& Sel = GM->MenuSel; Sel = FMath::Clamp(Sel, 0, FMath::Max(0, Rows.Num() - 1));
	if (Down()) Sel = (Sel + 1) % Rows.Num(); if (Up()) Sel = (Sel - 1 + Rows.Num()) % Rows.Num();
	if (ShopOpenT > 0.2f && (Left() || Right() || JP({ EKeys::Tab, EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder }))) { ShopTab = 1 - ShopTab; Sel = 0; ShopLine = ShopTab ? TEXT("«Fammi vedere cos'hai raccolto laggiù. Cinque monete al pezzo, non tratto.»") : Greet[(int32)(Clock) % 4]; ShopLineT = 4.f; }
	// sfondo: buio caldo
	DrawRect(FLinearColor(0.02f, 0.012f, 0.005f, 0.72f * Ease), 0, 0, W, H);
	for (int i = 0; i < 6; i++) DrawRect(FLinearColor(0.6f, 0.35f, 0.1f, 0.018f * Ease), W * (0.1f + i * 0.02f), H * (0.1f + i * 0.02f), W * (0.8f - i * 0.04f), H * (0.8f - i * 0.04f));
	const float PW = FMath::Min(W * 0.92f, 1120 * S), PH = FMath::Min(H * 0.88f, 600 * S), PX = (W - PW) * 0.5f, PY = (H - PH) * 0.5f + (1.f - Ease) * 60 * S;
	const FLinearColor Wood(0.16f, 0.09f, 0.045f, 0.97f), WoodHi(0.28f, 0.17f, 0.08f, 1.f), Parch(0.09f, 0.07f, 0.05f, 0.94f), Trim(0.85f, 0.66f, 0.3f, 0.9f);
	// insegna di legno con la cornice d'oro
	const float HH = 74 * S;
	Box(PX, PY, PW, HH, Wood, Trim); for (int i = 0; i < 4; i++) DrawRect(FLinearColor(0, 0, 0, 0.12f), PX + 2, PY + HH * (0.22f + i * 0.2f), PW - 4, 1);
	DrawRect(WoodHi, PX + 2, PY + 2, PW - 4, 3 * S);
	for (float Cx : { PX + 14 * S, PX + PW - 14 * S }) { FCanvasNGonItem D(FVector2D(Cx, PY + HH * 0.5f), FVector2D(7 * S, 7 * S), 4, GWhiteTexture, Trim); Canvas->DrawItem(D); }
	Txt(TEXT("ERBE  AMARE"), PX + PW * 0.5f, PY + 10 * S, FL(), 0.85f, CGold, 1);
	Txt(TEXT("bottega dell'erborista Maud  ·  Soglia"), PX + PW * 0.5f, PY + 46 * S, FS(), 0.95f, FLinearColor(0.85f, 0.75f, 0.55f), 1);
	{ const float Pu = 1.f + CoinPulse * 0.25f; ShopIcon(4, PX + PW - 190 * S, PY + 18 * S, 38 * S * Pu, FLinearColor::White);
	  Txt(FString::Printf(TEXT("%d"), P->Monete), PX + PW - 140 * S, PY + 22 * S, FM(), 1.25f * Pu, CoinPulse > 0 ? FLinearColor(1, 0.95f, 0.6f) : CGold); Txt(TEXT("monete"), PX + PW - 140 * S, PY + 50 * S, FS(), 0.8f, CDim); }
	// schede COMPRA / VENDI
	const float TY = PY + HH + 8 * S, TW2 = 150 * S, TH2 = 32 * S;
	for (int t = 0; t < 2; t++) { const float Tx = PX + 24 * S + t * (TW2 + 10 * S); const bool bOn = ShopTab == t;
		if (Click() && In(Tx, TY, TW2, TH2)) { ShopTab = t; Sel = 0; }
		Box(Tx, TY, TW2, TH2, bOn ? FLinearColor(0.35f, 0.22f, 0.08f, 0.95f) : FLinearColor(0.08f, 0.06f, 0.04f, 0.9f), bOn ? Trim : CEdge);
		Txt(t == 0 ? TEXT("COMPRA") : TEXT("VENDI"), Tx + TW2 * 0.5f, TY + 7 * S, FS(), 1.1f, bOn ? FLinearColor::White : CDim, 1); }
	Txt(P->bPad ? TEXT("LB / RB cambia scheda") : TEXT("sinistra / destra cambia scheda"), PX + 24 * S + 2 * (TW2 + 10 * S) + 6 * S, TY + 9 * S, FS(), 0.8f, CDim);
	// lista a sinistra
	const float LX = PX + 16 * S, LY = TY + TH2 + 8 * S, LW = PW * 0.56f, LH = PH - (LY - PY) - 104 * S, RH = FMath::Min(58 * S, LH / FMath::Max(1, Rows.Num()));
	Box(LX, LY, LW, LH, Parch, CEdge);
	bool bGo = Confirm() && ShopOpenT > 0.2f;
	for (int32 i = 0; i < Rows.Num(); i++) { const FSR& R = Rows[i]; const float Y = LY + 6 * S + i * RH; const bool bS = i == Sel;
		if (bMouseMoved && In(LX + 4 * S, Y, LW - 8 * S, RH - 4 * S)) Sel = i; if (Click() && In(LX + 4 * S, Y, LW - 8 * S, RH - 4 * S)) { Sel = i; bGo = true; }
		if (bS) { const float G = 0.18f + 0.06f * FMath::Sin(Clock * 5.f); DrawRect(FLinearColor(0.96f, 0.72f, 0.3f, G), LX + 4 * S, Y, LW - 8 * S, RH - 4 * S); DrawRect(Trim, LX + 4 * S, Y, 3 * S, RH - 4 * S);
			const float Bob = FMath::Sin(Clock * 8.f) * 4 * S; FCanvasNGonItem Ar(FVector2D(LX - 6 * S + Bob, Y + (RH - 4 * S) * 0.5f), FVector2D(9 * S, 9 * S), 3, GWhiteTexture, CGold); Canvas->DrawItem(Ar); }
		const float Isz = RH - 12 * S; ShopIcon(R.Icon, LX + 14 * S, Y + 4 * S, Isz, R.Tint);
		const FLinearColor C = R.bLocked ? FLinearColor(0.45f, 0.42f, 0.38f) : (bS ? FLinearColor::White : CText);
		Txt(R.N, LX + 24 * S + Isz, Y + 6 * S, FS(), 1.15f, C); Txt(R.Sub, LX + 24 * S + Isz, Y + RH * 0.5f + 2 * S, FS(), 0.85f, CDim);
		ShopIcon(4, LX + LW - 46 * S, Y + (RH - 22 * S) * 0.5f - 2 * S, 22 * S, FLinearColor::White);
		Txt(FString::Printf(TEXT("%s%d"), ShopTab ? TEXT("+") : TEXT(""), R.Price), LX + LW - 52 * S, Y + RH * 0.5f - 11 * S, FM(), 0.95f, R.bLocked ? C : (P->Monete >= R.Price || ShopTab ? CGold : FLinearColor(0.9f, 0.35f, 0.3f)), 2); }
	if (Rows.Num() == 1 && ShopTab == 1) Txt(TEXT("La sacca è vuota. I materiali cadono dai mostri dell'Abisso."), LX + LW * 0.5f, LY + 90 * S, FS(), 0.95f, CDim, 1);
	// scheda di dettaglio a destra
	const float DX = LX + LW + 12 * S, DW = PX + PW - 16 * S - DX, DY = LY, DH = LH;
	Box(DX, DY, DW, DH, Parch, CEdge);
	if (Rows.IsValidIndex(Sel)) { const FSR& R = Rows[Sel]; const float Big = FMath::Min(DW * 0.42f, 130 * S); const float Fl = FMath::Sin(Clock * 2.f) * 4 * S;
		Circle(DX + DW * 0.5f, DY + 20 * S + Big * 0.5f, Big * 0.62f, FLinearColor(1.f, 0.8f, 0.4f, 0.05f + 0.03f * FMath::Sin(Clock * 3.f)), 32);
		ShopIcon(R.Icon, DX + (DW - Big) * 0.5f, DY + 20 * S + Fl, Big, R.Tint);
		const float Ty = DY + 34 * S + Big; Txt(R.N, DX + DW * 0.5f, Ty, FM(), 1.15f, CGold, 1);
		const FString D = ShopTab == 0 && R.Icon < 4 ? FString(Desc[R.Icon]) : R.Mat.IsEmpty() ? FString(TEXT("Maud ti dà cinque monete per ogni materiale che porti su dalla Gola. Brannock il fabbro però li userebbe per la tua arma...")) : FString::Printf(TEXT("%s: roba dell'Abisso. A Maud vale cinque monete; Brannock il fabbro la incastonerebbe nell'arma. Pensaci."), *R.Mat);
		Wrap(D, DX + 18 * S, Ty + 34 * S, DW - 36 * S, FS(), 1.0f, CText, 20 * S);
		const FString Act = R.bLocked ? (ShopTab == 0 && P->Monete < R.Price ? TEXT("monete insufficienti") : TEXT("non disponibile")) : ShopTab == 0 ? FString::Printf(TEXT("%s  compra"), *K(TEXT("conferma"))) : FString::Printf(TEXT("%s  vendi"), *K(TEXT("conferma")));
		Box(DX + DW * 0.2f, DY + DH - 44 * S, DW * 0.6f, 32 * S, R.bLocked ? FLinearColor(0.1f, 0.08f, 0.07f, 0.9f) : FLinearColor(0.32f, 0.2f, 0.07f, 0.95f), R.bLocked ? CEdge : Trim);
		Txt(Act, DX + DW * 0.5f, DY + DH - 37 * S, FS(), 1.05f, R.bLocked ? CDim : FLinearColor::White, 1); }
	// Maud in basso: ritratto e battuta
	const float BY = PY + PH - 92 * S; Box(PX + 16 * S, BY, PW - 32 * S, 80 * S, Wood, CEdge);
	{ const float Fx = PX + 30 * S, Fy = BY + 8 * S, Fs = 64 * S; Box(Fx, Fy, Fs, Fs, FLinearColor(0.05f, 0.04f, 0.03f, 1), Trim);
	  DrawRect(FLinearColor(0.2f, 0.32f, 0.16f), Fx + Fs * 0.18f, Fy + Fs * 0.55f, Fs * 0.64f, Fs * 0.45f - 1);   // scialle verde
	  Circle(Fx + Fs * 0.5f, Fy + Fs * 0.4f, Fs * 0.2f, FLinearColor(0.85f, 0.65f, 0.52f), 16); Circle(Fx + Fs * 0.5f, Fy + Fs * 0.3f, Fs * 0.22f, FLinearColor(0.35f, 0.22f, 0.12f), 16); Circle(Fx + Fs * 0.5f, Fy + Fs * 0.45f, Fs * 0.17f, FLinearColor(0.85f, 0.65f, 0.52f), 16);
	  const bool bBlink = FMath::Frac(Clock * 0.3f) > 0.95f; for (int e = -1; e <= 1; e += 2) DrawRect(FLinearColor(0.1f, 0.07f, 0.05f), Fx + Fs * (0.5f + e * 0.08f) - 2 * S, Fy + Fs * 0.43f, 4 * S, bBlink ? 1 : 4 * S); }
	if (ShopLineT <= 0.f && ShopLine.IsEmpty()) { ShopLine = Greet[FMath::Abs((int32)GetTypeHash(GM->World.Day)) % 4]; ShopLineT = 99.f; }
	if (ShopLine != LastShopLine) { LastShopLine = ShopLine; GM->VoiceLine(TEXT("Maud"), ShopLine, false); }
	Txt(TEXT("Maud"), PX + 108 * S, BY + 10 * S, FS(), 1.05f, CGold); Wrap(ShopLine, PX + 108 * S, BY + 32 * S, PW - 150 * S, FS(), 1.0f, CText, 19 * S);
	Txt(TEXT("frecce: scegli  ·  Invio: compra/vendi  ·  Esc: esci"), PX + PW * 0.5f, PY + PH + 6 * S, FS(), 0.85f, CDim, 1);
	if (bGo && Rows.IsValidIndex(Sel)) { const FSR R = Rows[Sel];
		if (ShopTab == 0) {
			if (!R.bLocked) { P->Monete -= R.Price; const int32 i = R.Icon;
				if (i == 0) P->Potions++; else if (i == 1) P->AcquaBenedetta = FMath::Min(5, P->AcquaBenedetta + 1); else if (i == 2) P->AddVuoto(-30.f); else P->bHasCompass = true;
				GM->Msg(FString::Printf(TEXT("Comprato: %s (−%d monete)."), *R.N, R.Price)); ShopBuyT = 0.6f;
				static const TCHAR* Ty2[] = { TEXT("«Grazie, tesoro. Torna intero, mi raccomando.»"), TEXT("«Buona scelta. La Gola non perdona chi scende a mani vuote.»"), TEXT("«Usala bene. E non dire a nessuno quanto l'hai pagata.»") }; ShopLine = Ty2[FMath::RandRange(0, 2)]; ShopLineT = 4.f; }
			else { ShopLine = P->Monete < R.Price ? TEXT("«Non fa credito, la Gola. Nemmeno io.»") : TEXT("«Ne hai già abbastanza. Non sono mica una ladra.»"); ShopLineT = 4.f; } }
		else {
			if (!R.Mat.IsEmpty()) { if (int32* V = GM->Materials.Find(R.Mat)) if (*V > 0) { (*V)--; P->Monete += 5; GM->Msg(FString::Printf(TEXT("Venduto: %s (+5 monete)."), *R.Mat)); ShopLine = TEXT("«Puzza di laggiù... la prendo lo stesso.»"); ShopLineT = 4.f; } }
			else if (Tot > 0) { for (auto& Kv : GM->Materials) Kv.Value = 0; P->Monete += Tot * 5; GM->Msg(FString::Printf(TEXT("Venduti %d materiali: +%d monete."), Tot, Tot * 5)); ShopLine = TEXT("«Tutto? Mi svuoti la sacca e mi riempi la bottega. Affare fatto.»"); ShopLineT = 4.f; } } }
	if (ShopBuyT > 0) Txt(TEXT("+"), PX + PW - 60 * S, PY + 10 * S - (0.6f - ShopBuyT) * 40 * S, FL(), 0.8f, FLinearColor(1, 0.9f, 0.5f, ShopBuyT / 0.6f), 1);
	if (Back()) { GM->CloseMenu(); LastMenuKind = 0; ShopLine.Empty(); }
}


// ---------------------------------------------------------------- FUCINA DI BRANNOC (stesso stile della bottega)
void AGolaHUD::DrawForge(float W, float H) {
	if (LastMenuKind != GM->MenuKind) { ShopOpenT = 0.f; ForgeTab = 0; ForgeLine.Empty(); LastCoins = P->Monete; GM->MenuSel = 0; }
	LastMenuKind = GM->MenuKind;
	ShopOpenT = FMath::Min(1.f, ShopOpenT + RealDt * 4.f); CoinPulse = FMath::Max(0.f, CoinPulse - RealDt * 2.f);
	if (LastCoins >= 0 && LastCoins != P->Monete) CoinPulse = 1.f; LastCoins = P->Monete;
	const float Ease = 1.f - FMath::Pow(1.f - ShopOpenT, 3.f);
	int32 Tot = 0; for (auto& Kv : GM->Materials) Tot += Kv.Value;
	const FGolaWeaponNode* Node = FGolaWeaponDB::Find(P->Weapon.Name);
	struct FFR { FString N, Sub, Price, Detail; bool bLocked = false; int32 Icon = 5; int32 Act = 0; int32 Idx = 0; FString Mat; FLinearColor Tint = FLinearColor::White; };   // Act 1 ripara, 2 gemma, 3 evolvi
	TArray<FFR> Rows;
	if (ForgeTab == 0) { FFR R; R.N = TEXT("Ripara l'arma"); R.Act = 1; R.Icon = 5; R.Sub = FString::Printf(TEXT("durata %.0f / 100"), P->WeaponWHP); R.Price = P->WeaponWHP >= 100.f ? TEXT("integra") : TEXT("10 monete"); R.bLocked = P->WeaponWHP >= 100.f || P->Monete < 10;
		R.Detail = TEXT("Un'arma consumata colpisce a un quarto della forza. Brannock la rimette in sesto con dieci monete e un grugnito."); Rows.Add(R); }
	else if (ForgeTab == 1) { for (auto& Kv : GM->Materials) if (Kv.Value > 0) { FFR R; R.Act = 2; R.Icon = 9; R.Mat = Kv.Key; R.N = Kv.Key; const FString St = FGolaWeaponDB::GemStat(Kv.Key);
			R.Sub = FString::Printf(TEXT("x%d   →   %s +%s"), Kv.Value, *St, St == TEXT("Attacco") ? TEXT("2") : TEXT("6")); R.Price = TEXT("1 pezzo"); const uint32 Hh = GetTypeHash(Kv.Key); R.Tint = FLinearColor::MakeFromHSV8((uint8)(Hh % 255), 120, 200);
			R.Detail = FString::Printf(TEXT("Brannock incastona %s nell'arma: diventa una gemma d'affinità (%s). Le affinità servono a far evolvere l'arma lungo i suoi rami."), *Kv.Key, *St); Rows.Add(R); }
		if (Rows.Num() == 0) { FFR R; R.N = TEXT("Nessun materiale"); R.Sub = TEXT("cadono dai mostri dell'Abisso"); R.bLocked = true; R.Icon = 9; R.Price = TEXT("—"); R.Detail = TEXT("Porta su qualcosa dalla Gola: ogni pezzo diventa una gemma."); Rows.Add(R); } }
	else { if (Node) for (int32 i = 0; i < Node->Branches.Num(); i++) { const FGolaEvoBranch& B = Node->Branches[i]; FString Miss; const int32 Ok = FGolaWeaponDB::BranchProgress(P->WStats, B, Miss);
			FFR R; R.Act = 3; R.Idx = i; R.Icon = 6; R.N = B.To; R.Sub = Ok >= B.Req.Num() ? TEXT("PRONTA") : FString::Printf(TEXT("soglie %d/%d"), Ok, B.Req.Num()); R.Price = TEXT("5 materiali"); R.bLocked = Ok < B.Req.Num() || Tot < 5;
			R.Detail = B.Desc + (Ok < B.Req.Num() ? FString(TEXT("  Mancano: ")) + Miss : FString(TEXT("  Il ferro è pronto."))); Rows.Add(R); }
		if (Rows.Num() == 0) { FFR R; R.N = TEXT("Al massimo"); R.Sub = TEXT("non c'è altro ferro da darle"); R.bLocked = true; R.Icon = 6; R.Price = TEXT("—"); R.Detail = TEXT("Quest'arma ha raggiunto la sua forma finale. Brannock la guarda come si guarda un figlio cresciuto."); Rows.Add(R); } }
	int32& Sel = GM->MenuSel; Sel = FMath::Clamp(Sel, 0, FMath::Max(0, Rows.Num() - 1));
	if (Down()) Sel = (Sel + 1) % Rows.Num(); if (Up()) Sel = (Sel - 1 + Rows.Num()) % Rows.Num();
	if (ShopOpenT > 0.2f && (Right() || JP({ EKeys::Tab, EKeys::Gamepad_RightShoulder }))) { ForgeTab = (ForgeTab + 1) % 3; Sel = 0; }
	if (ShopOpenT > 0.2f && (Left() || JP({ EKeys::Gamepad_LeftShoulder }))) { ForgeTab = (ForgeTab + 2) % 3; Sel = 0; }
	DrawRect(FLinearColor(0.03f, 0.012f, 0.0f, 0.72f * Ease), 0, 0, W, H);
	const float PW = FMath::Min(W * 0.92f, 1120 * S), PH = FMath::Min(H * 0.88f, 600 * S), PX = (W - PW) * 0.5f, PY = (H - PH) * 0.5f + (1.f - Ease) * 60 * S;
	const FLinearColor Iron(0.12f, 0.11f, 0.11f, 0.97f), Ember(1.f, 0.45f, 0.12f, 0.9f), Parch(0.08f, 0.06f, 0.05f, 0.94f);
	const float HH = 74 * S; Box(PX, PY, PW, HH, Iron, Ember); DrawRect(FLinearColor(1.f, 0.4f, 0.1f, 0.08f + 0.04f * FMath::Sin(Clock * 4.f)), PX + 2, PY + HH - 10 * S, PW - 4, 8 * S);   // brace sotto l'insegna
	Txt(TEXT("FUCINA  DI  BRANNOC"), PX + PW * 0.5f, PY + 10 * S, FL(), 0.85f, FLinearColor(1.f, 0.7f, 0.35f), 1);
	Txt(FString::Printf(TEXT("%s  ·  Attacco %.0f  ·  durata %.0f"), *P->Weapon.Name, P->WStats.Attacco, P->WeaponWHP), PX + PW * 0.5f, PY + 46 * S, FS(), 0.95f, FLinearColor(0.85f, 0.75f, 0.6f), 1);
	{ const float Pu = 1.f + CoinPulse * 0.25f; ShopIcon(4, PX + PW - 190 * S, PY + 18 * S, 38 * S * Pu, FLinearColor::White); Txt(FString::Printf(TEXT("%d"), P->Monete), PX + PW - 140 * S, PY + 22 * S, FM(), 1.25f * Pu, CGold); Txt(FString::Printf(TEXT("materiali %d"), Tot), PX + PW - 140 * S, PY + 50 * S, FS(), 0.8f, CDim); }
	static const TCHAR* Tabs[] = { TEXT("RIPARA"), TEXT("INCASTONA"), TEXT("EVOLVI") };
	const float TY = PY + HH + 8 * S, TW2 = 150 * S, TH2 = 32 * S;
	for (int t = 0; t < 3; t++) { const float Tx = PX + 24 * S + t * (TW2 + 10 * S); const bool bOn = ForgeTab == t; if (Click() && In(Tx, TY, TW2, TH2)) { ForgeTab = t; Sel = 0; }
		Box(Tx, TY, TW2, TH2, bOn ? FLinearColor(0.4f, 0.15f, 0.05f, 0.95f) : FLinearColor(0.08f, 0.06f, 0.05f, 0.9f), bOn ? Ember : CEdge); Txt(Tabs[t], Tx + TW2 * 0.5f, TY + 7 * S, FS(), 1.1f, bOn ? FLinearColor::White : CDim, 1); }
	const float LX = PX + 16 * S, LY = TY + TH2 + 8 * S, LW = PW * 0.56f, LH = PH - (LY - PY) - 104 * S, RH = FMath::Min(58 * S, LH / FMath::Max(1, Rows.Num()));
	Box(LX, LY, LW, LH, Parch, CEdge); bool bGo = Confirm() && ShopOpenT > 0.2f;
	for (int32 i = 0; i < Rows.Num(); i++) { const FFR& R = Rows[i]; const float Y = LY + 6 * S + i * RH; const bool bS = i == Sel;
		if (bMouseMoved && In(LX + 4 * S, Y, LW - 8 * S, RH - 4 * S)) Sel = i; if (Click() && In(LX + 4 * S, Y, LW - 8 * S, RH - 4 * S)) { Sel = i; bGo = true; }
		if (bS) { DrawRect(FLinearColor(1.f, 0.45f, 0.12f, 0.16f + 0.06f * FMath::Sin(Clock * 5.f)), LX + 4 * S, Y, LW - 8 * S, RH - 4 * S); DrawRect(Ember, LX + 4 * S, Y, 3 * S, RH - 4 * S);
			FCanvasNGonItem Ar(FVector2D(LX - 6 * S + FMath::Sin(Clock * 8.f) * 4 * S, Y + (RH - 4 * S) * 0.5f), FVector2D(9 * S, 9 * S), 3, GWhiteTexture, FLinearColor(1.f, 0.6f, 0.25f)); Canvas->DrawItem(Ar); }
		const float Isz = RH - 12 * S; ShopIcon(R.Icon, LX + 14 * S, Y + 4 * S, Isz, R.Tint);
		const FLinearColor C = R.bLocked ? FLinearColor(0.45f, 0.42f, 0.38f) : (bS ? FLinearColor::White : CText);
		Txt(R.N, LX + 24 * S + Isz, Y + 6 * S, FS(), 1.15f, C); Txt(R.Sub, LX + 24 * S + Isz, Y + RH * 0.5f + 2 * S, FS(), 0.85f, R.Sub == TEXT("PRONTA") ? CGold : CDim);
		Txt(R.Price, LX + LW - 20 * S, Y + RH * 0.5f - 10 * S, FS(), 1.0f, R.bLocked ? C : FLinearColor(1.f, 0.7f, 0.35f), 2); }
	const float DX = LX + LW + 12 * S, DW = PX + PW - 16 * S - DX, DY = LY, DH = LH; Box(DX, DY, DW, DH, Parch, CEdge);
	if (Rows.IsValidIndex(Sel)) { const FFR& R = Rows[Sel]; const float Big = FMath::Min(DW * 0.42f, 130 * S);
		ShopIcon(R.Icon, DX + (DW - Big) * 0.5f, DY + 20 * S + FMath::Sin(Clock * 2.f) * 4 * S, Big, R.Tint); const float Ty = DY + 34 * S + Big;
		Txt(R.N, DX + DW * 0.5f, Ty, FM(), 1.15f, FLinearColor(1.f, 0.7f, 0.35f), 1); Wrap(R.Detail, DX + 18 * S, Ty + 34 * S, DW - 36 * S, FS(), 1.0f, CText, 20 * S);
		if (ForgeTab == 2 && Node) Wrap(P->WeaponSheet(), DX + 18 * S, DY + DH - 120 * S, DW - 36 * S, FS(), 0.8f, CDim, 16 * S, 0, 300);
		Box(DX + DW * 0.2f, DY + DH - 44 * S, DW * 0.6f, 32 * S, R.bLocked ? FLinearColor(0.1f, 0.08f, 0.07f, 0.9f) : FLinearColor(0.4f, 0.15f, 0.05f, 0.95f), R.bLocked ? CEdge : Ember);
		Txt(R.bLocked ? TEXT("non ancora") : FString::Printf(TEXT("%s  %s"), *K(TEXT("conferma")), ForgeTab == 0 ? TEXT("ripara") : ForgeTab == 1 ? TEXT("incastona") : TEXT("evolvi")), DX + DW * 0.5f, DY + DH - 37 * S, FS(), 1.05f, R.bLocked ? CDim : FLinearColor::White, 1); }
	// Brannock: barba rossa, elmo di ferro
	const float BY = PY + PH - 92 * S; Box(PX + 16 * S, BY, PW - 32 * S, 80 * S, Iron, CEdge);
	{ const float Fx = PX + 30 * S, Fy = BY + 8 * S, Fs = 64 * S; Box(Fx, Fy, Fs, Fs, FLinearColor(0.05f, 0.04f, 0.03f, 1), Ember);
	  Circle(Fx + Fs * 0.5f, Fy + Fs * 0.42f, Fs * 0.2f, FLinearColor(0.8f, 0.58f, 0.45f), 16); DrawRect(FLinearColor(0.4f, 0.4f, 0.44f), Fx + Fs * 0.28f, Fy + Fs * 0.16f, Fs * 0.44f, Fs * 0.14f);
	  Circle(Fx + Fs * 0.5f, Fy + Fs * 0.68f, Fs * 0.24f, FLinearColor(0.55f, 0.2f, 0.08f), 16); DrawRect(FLinearColor(0.55f, 0.2f, 0.08f), Fx + Fs * 0.3f, Fy + Fs * 0.55f, Fs * 0.4f, Fs * 0.42f);
	  for (int e = -1; e <= 1; e += 2) DrawRect(FLinearColor(0.1f, 0.07f, 0.05f), Fx + Fs * (0.5f + e * 0.08f) - 2 * S, Fy + Fs * 0.4f, 4 * S, 3 * S); }
	if (ForgeLine.IsEmpty()) { static const TCHAR* G[] = { TEXT("«Tocchi il ferro, paghi il ferro. Cosa vuoi?»"), TEXT("«Il fuoco è acceso. Il mio umore no. Sbrigati.»"), TEXT("«Fammi vedere la lama. ...Mh. Poteva andare peggio.»") }; ForgeLine = G[FMath::Abs((int32)GetTypeHash(GM->World.Day)) % 3]; }
	if (ForgeLine != LastForgeLine) { LastForgeLine = ForgeLine; GM->VoiceLine(TEXT("Brannock"), ForgeLine, false); }
	Txt(TEXT("Brannock"), PX + 108 * S, BY + 10 * S, FS(), 1.05f, FLinearColor(1.f, 0.7f, 0.35f)); Wrap(ForgeLine, PX + 108 * S, BY + 32 * S, PW - 150 * S, FS(), 1.0f, CText, 19 * S);
	Txt(TEXT("frecce: scegli  ·  sinistra/destra: scheda  ·  Invio: conferma  ·  Esc: esci"), PX + PW * 0.5f, PY + PH + 6 * S, FS(), 0.85f, CDim, 1);
	if (bGo && Rows.IsValidIndex(Sel)) { const FFR R = Rows[Sel];
		if (R.bLocked) ForgeLine = R.Act == 1 && P->WeaponWHP < 100.f ? TEXT("«Dieci monete. Non faccio credito, nemmeno ai bravi.»") : R.Act == 3 ? TEXT("«Non è pronta. Il ferro non mente: guarda le soglie.»") : TEXT("«Non c'è niente da fare, qui. Torna quando c'è.»");
		else if (R.Act == 1) { P->Monete -= 10; P->WeaponWHP = 100.f; GM->Msg(TEXT("Brannock ripara l'arma (−10 monete).")); ForgeLine = TEXT("«Ecco. Ora non romperla subito, che mi offendo.»"); }
		else if (R.Act == 2) { if (int32* V = GM->Materials.Find(R.Mat)) if (*V > 0) { FString Out; P->ApplyGem(R.Mat, Out); (*V)--; GM->Msg(TEXT("Brannock incastona: ") + Out); ForgeLine = TEXT("«Buon pezzo. Sento ancora il freddo di laggiù, dentro.»"); GM->NpcEvent(TEXT("brannoc"), TEXT("aiuto"), 0.1f, TEXT("gli hai portato materiali")); } }
		else if (R.Act == 3) { FString Out; if (P->TryEvolve(R.Idx, Out)) { int32 Left = 5; for (auto& Kv : GM->Materials) { const int32 Tk = FMath::Min(Kv.Value, Left); Kv.Value -= Tk; Left -= Tk; } GM->Msg(TEXT("Brannock: ") + Out); ForgeLine = TEXT("«...Bella. Non dirlo a nessuno, ma è bella.»"); GM->NpcEvent(TEXT("brannoc"), TEXT("aiuto"), 0.4f, TEXT("gli hai dato lavoro")); Sel = 0; } else ForgeLine = TEXT("«Il ferro non è d'accordo.» ") + Out; } }
	if (Back()) { GM->CloseMenu(); LastMenuKind = 0; ForgeLine.Empty(); }
}


// ---------------------------------------------------------------- ARGANO: scegli il piano (fino al più profondo che hai raggiunto)
void AGolaHUD::DrawArgano(float W, float H) {
	static const TCHAR* Bio[] = { TEXT("Cripte del Sale"), TEXT("Bosco Rovesciato"), TEXT("Lago delle Campane"), TEXT("Caldera"), TEXT("Mare Pensile"), TEXT("Selva di Pietra"), TEXT("Sole Nero"), TEXT("Tempo"), TEXT("Ventre"), TEXT("La Bocca") };
	const int32 Max = FMath::Clamp(GM->DeepestFloor, 1, 101); int32& F = GM->ArganoSel; F = FMath::Clamp(F, 1, Max);
	if (Left() || Down()) F = FMath::Max(1, F - 1); if (Right() || Up()) F = FMath::Min(Max, F + 1);
	if (JP({ EKeys::PageDown, EKeys::Gamepad_LeftShoulder })) F = FMath::Max(1, F - 10); if (JP({ EKeys::PageUp, EKeys::Gamepad_RightShoulder })) F = FMath::Min(Max, F + 10);
	if (JP({ EKeys::Home })) F = 1; if (JP({ EKeys::End })) F = Max;
	if (JP({ EKeys::M, EKeys::Tab, EKeys::Gamepad_FaceButton_Top })) { const int32 PM = GM->PianoMissione(F); if (PM) F = FMath::Clamp(PM, 1, Max); }   // scorciatoia: il piano della missione della Gilda
	DrawRect(FLinearColor(0, 0, 0, 0.6f), 0, 0, W, H);
	const float PW = FMath::Min(W * 0.7f, 760 * S), PH = 300 * S, PX = (W - PW) * 0.5f, PY = (H - PH) * 0.5f;
	Box(PX, PY, PW, PH, CPanel, CEdge);
	Txt(TEXT("L'ARGANO DELLA GOLA"), PX + PW * 0.5f, PY + 16 * S, FM(), 1.25f, CGold, 1);
	Txt(FString::Printf(TEXT("Piani conquistati: fino al %d"), Max), PX + PW * 0.5f, PY + 52 * S, FS(), 1.f, CDim, 1);
	// la corda: una barra con i piani, i boss segnati, il piano scelto in grande
	const float BX = PX + 40 * S, BW = PW - 80 * S, BY = PY + 150 * S;
    const float MzIntervalli = Max == 101 ? 100.f : 99.f;
	DrawRect(FLinearColor(1, 1, 1, 0.08f), BX, BY, BW, 6 * S); DrawRect(CGold, BX, BY, BW * (Max - 1) / MzIntervalli, 6 * S);
	for (int32 b = 10; b <= Max; b += 10) { const float X = BX + BW * (b - 1) / MzIntervalli; DrawRect(FLinearColor(0.9f, 0.2f, 0.15f), X - 2 * S, BY - 6 * S, 4 * S, 18 * S); }
	{ const float X = BX + BW * (F - 1) / MzIntervalli; FCanvasNGonItem Ar(FVector2D(X, BY - 16 * S), FVector2D(10 * S, 10 * S), 3, GWhiteTexture, FLinearColor::White); Canvas->DrawItem(Ar); }
	for (const FGolaQuest& Q : GM->Quests) if (!Q.Done() && Q.Type != 2) { const float X = BX + BW * (FMath::Clamp(Q.Floor, 1, 100) - 1) / MzIntervalli;   // SEGNALINI delle missioni della Gilda sulla corda
		DrawRect(FLinearColor(0.3f, 0.9f, 0.4f), X - 3 * S, BY + 10 * S, 6 * S, 14 * S); Txt(FString::Printf(TEXT("%d"), Q.Floor), X, BY + 26 * S, FS(), 0.85f, FLinearColor(0.3f, 0.9f, 0.4f), 1); }
	Txt(FString::Printf(TEXT("<  Piano %d  >"), F), PX + PW * 0.5f, PY + 86 * S, FL(), 0.9f, FLinearColor::White, 1);
	{ bool bQ = false; FString Tq; for (const FGolaQuest& Q : GM->Quests) if (!Q.Done() && Q.Type != 2 && Q.Floor == F) { bQ = true; Tq = Q.Title; break; }
	  if (bQ) Txt(TEXT("MISSIONE DELLA GILDA: ") + Tq, PX + PW * 0.5f, PY + 120 * S, FS(), 0.95f, FLinearColor(0.3f, 0.9f, 0.4f), 1);
	  else if (const int32 PM = GM->PianoMissione()) Txt(FString::Printf(TEXT("M / Tab: vai al piano della missione (%d)%s"), PM, PM > Max ? TEXT(" — più in basso dell'argano") : TEXT("")), PX + PW * 0.5f, PY + 120 * S, FS(), 0.95f, FLinearColor(0.3f, 0.9f, 0.4f), 1); }
	const bool bBoss = F % 10 == 0, bMini = F % 10 == 5;
	Txt(FString::Printf(TEXT("%s%s"), F == 101 ? TEXT("Il Fondo") : Bio[FMath::Clamp((F - 1) / 10, 0, 9)], bBoss ? TEXT("  ·  tana del padrone") : bMini ? TEXT("  ·  qui vaga un padrone minore") : TEXT("")), PX + PW * 0.5f, PY + 180 * S, FS(), 1.05f, bBoss ? FLinearColor(1.f, 0.4f, 0.3f) : CText, 1);
	Txt(TEXT("La Gilda ti cala fin dove sei già sceso. Più giù, la corda non arriva."), PX + PW * 0.5f, PY + 210 * S, FS(), 0.9f, CDim, 1);
	Txt(TEXT("sinistra/destra: piano  ·  PagSu/PagGiù: ±10  ·  Invio: scendi  ·  Esc: annulla"), PX + PW * 0.5f, PY + PH - 30 * S, FS(), 0.85f, CDim, 1);
	if (Confirm() || Click()) { GM->CloseMenu(); const int32 Av = AGolaGameMode::AvampostoDi(F);
		if (Av && GM->Flags.Contains(FString::Printf(TEXT("avamposto_%d"), Av))) { GM->Msg(TEXT("L'argano cigola. Ti cala all'avamposto.")); GM->EnterAvamposto(Av); return; }   // gli avamposti scoperti sono una fermata dell'argano
		GM->Msg(FString::Printf(TEXT("L'argano cigola. Scendi al piano %d."), F)); GM->EnterFloor(F);
        if (F == 1 && GM->CurrentFloor == 1 && GM->bArrivoVerificato) GolaPassoPiano(0, 1, TEXT("argano"));
        else GolaPassoInterrotto();
        return; }
	if (Back()) GM->CloseMenu();
}

// ---------------------------------------------------------------- MENU DI PROVA (F10)
FString GolaArenaNome(AGolaGameMode* GM, int32 I); int32 GolaArenaNumero(AGolaGameMode* GM); void GolaArenaAvvia(AGolaGameMode* GM, int32 I);   /* GolaArena.cpp */
static int32 GaMenuIdx = 0;
void AGolaHUD::DrawDebugMenu(float W, float H) {
	static const TCHAR* Bio[] = { TEXT("Saline"), TEXT("Bosco"), TEXT("Lago"), TEXT("Caldera"), TEXT("Mare"), TEXT("Pietra"), TEXT("Sole"), TEXT("Tempo"), TEXT("Ventre"), TEXT("Bocca") };
	TArray<FString> It = {
		FString::Printf(TEXT("Vai al piano  < %d >  (%s%s)"), DebugFloor, Bio[FMath::Clamp((DebugFloor - 1) / 10, 0, 9)], DebugFloor % 10 == 0 ? TEXT(", tana del boss") : TEXT("")),
		TEXT("Torna a Soglia (città)"), TEXT("Entra nella Gilda"), TEXT("Entra nella Fucina"), TEXT("Entra nella Locanda"), TEXT("Vai alla Stalla"),
		TEXT("+500 monete"), TEXT("Prendi la Chiave del Piano"), P->bGodMode ? TEXT("Invincibile: SÌ") : TEXT("Invincibile: no"),
		TEXT("Vita, stamina e sete al massimo"), TEXT("+1 livello (e punti)"), FString::Printf(TEXT("Classe: %s (cambia)"), P->Cls == EGolaClass::Spadaccino ? TEXT("Spadaccino") : P->Cls == EGolaClass::Scudiero ? TEXT("Scudiero") : P->Cls == EGolaClass::Arciere ? TEXT("Arciere") : TEXT("Pistolero")),
		TEXT("Fai apparire un nemico qui"), TEXT("Uccidi i nemici vicini"), TEXT("Ora del giorno +6"), TEXT("Avvia il collaudo automatico"),
		FString::Printf(TEXT("ARENA DEI PADRONI  < %s >"), *GolaArenaNome(GM, GaMenuIdx)), TEXT("Chiudi") };   /* (27 nov) combatti coi padroni uno dopo l'altro (GolaArena.cpp) */
	const int32 N = It.Num();
	DrawRect(FLinearColor(0, 0, 0, 0.55f), 0, 0, W, H);
	const float PW = 560 * S, RH = 30 * S, PH = 70 * S + N * RH + 40 * S, PX = (W - PW) * 0.5f, PY = (H - PH) * 0.5f;
	Box(PX, PY, PW, PH, CPanel, CEdge); Txt(TEXT("MENU DI PROVA"), PX + PW * 0.5f, PY + 14 * S, FM(), 1.25f, CGold, 1);
	Txt(TEXT("frecce: scegli   ·   sinistra/destra: cambia piano   ·   Invio: esegui   ·   F10/Esc: chiudi"), PX + PW * 0.5f, PY + PH - 28 * S, FS(), 0.85f, CDim, 1);
	if (Down()) DebugSel = (DebugSel + 1) % N; if (Up()) DebugSel = (DebugSel - 1 + N) % N;
	if (DebugSel == 0) { if (Left()) DebugFloor = FMath::Max(1, DebugFloor - 1); if (Right()) DebugFloor = FMath::Min(100, DebugFloor + 1);
		if (JP({ EKeys::PageUp })) DebugFloor = FMath::Max(1, DebugFloor - 10); if (JP({ EKeys::PageDown })) DebugFloor = FMath::Min(100, DebugFloor + 10); }
	if (DebugSel == 16) { const int32 MzNa = FMath::Max(1, GolaArenaNumero(GM)); if (Left()) GaMenuIdx = (GaMenuIdx - 1 + MzNa) % MzNa; if (Right()) GaMenuIdx = (GaMenuIdx + 1) % MzNa; }
	bool bGo = Confirm();
	for (int i = 0; i < N; i++) { const float Y = PY + 56 * S + i * RH; const bool bSel = i == DebugSel;
		if (bMouseMoved && In(PX + 16 * S, Y - 3 * S, PW - 32 * S, RH)) DebugSel = i; if (Click() && In(PX + 16 * S, Y - 3 * S, PW - 32 * S, RH)) { DebugSel = i; bGo = true; }
		if (bSel) DrawRect(FLinearColor(0.96f, 0.78f, 0.42f, 0.15f), PX + 16 * S, Y - 3 * S, PW - 32 * S, RH - 2);
		Txt(It[i], PX + 30 * S, Y + 2 * S, FS(), 1.05f, bSel ? FLinearColor::White : CText); }
	auto Close = [&]() { bDebugOpen = false; if (GM->bPaused) GM->TogglePause(); };
	auto Enter = [&](const TCHAR* Kind) { Close(); if (GM->CurrentFloor != 0) GM->EnterCity(); for (auto& I : GM->Interactables) if (I.Actor && I.Kind == FString(TEXT("door:")) + Kind) { FString L = I.Label; L.RemoveFromStart(TEXT("Entra — ")); GM->EnterInterior(Kind, L, I.Actor); return; } };
	if (bGo && DebugSel <= 16) GolaTracciaAiuto();
	if (bGo) switch (DebugSel) {
		case 0: Close(); GM->EnterFloor(DebugFloor); break;
		case 1: Close(); GM->EnterCity(); break;
		case 2: Enter(TEXT("guild")); break; case 3: Enter(TEXT("smith")); break; case 4: Enter(TEXT("inn")); break;
		case 5: Close(); if (GM->CurrentFloor != 0) GM->EnterCity(); if (GM->InInterior()) GM->ExitInterior(); for (auto& I : GM->Interactables) if (I.Actor && I.Kind == TEXT("stable")) { P->SetActorLocation(I.Actor->GetActorLocation() + FVector(0, -200, 60)); break; } break;
		case 6: P->Monete += 500; break;
		case 7: P->bHasFloorKey = true; break;
		case 8: P->bGodMode = !P->bGodMode; break;
		case 9: P->HP = P->MaxHP; P->Stamina = P->MaxStamina; P->Sete = 100.f; break;
		case 10: P->AddXP(FMath::Max(100, P->Level * 150)); break;
		case 11: P->SetClass((EGolaClass)(((int32)P->Cls + 1) % 4)); break;
		case 12: Close(); GM->SpawnMob(FMath::Max(1, GM->CurrentFloor), true); break;
		case 13: for (TActorIterator<AGolaFoe> F(GetWorld()); F; ++F) if (!F->bDead && FVector::Dist(F->GetActorLocation(), P->GetActorLocation()) < 2500.f) F->Hurt(99999.f, P); break;
		case 14: GM->World.Hour = FMath::Fmod(GM->World.Hour + 6.f, 24.f); break;
		case 15: Close(); P->StartSelfTest(); break;
		case 16: Close(); GolaArenaAvvia(GM, GaMenuIdx); break;
		default: Close(); break;
	}
	if (Back() || JP({ EKeys::F10 })) Close();
}

// ---------------------------------------------------------------- OBIETTIVO + SEGNALINO
// Lascia quattro righe tra la didascalia della minimappa e il comando d'interazione.
// 84 = margine superiore 26 + didascalie 36 + distacco 22. Raggio invariato a scala normale.
static float GolaHudRaggioMappa(float Altezza, float Scala) {
	return FMath::Clamp((Altezza * 0.66f - (84 + 4 * 16 + 3) * Scala) * 0.5f, 82 * Scala, 92 * Scala);
}

// Prepara le righe prima del disegno, così sfondo e messaggi successivi usano le stesse misure.
static TArray<FString> GolaHudRighe(const AHUD& Hud, const FString& Testo, UFont* Font, float Scala, float Limite) {
	TArray<FString> Righe;
	if (Testo.IsEmpty()) return Righe;
	auto Entra = [&](const FString& Riga) {
		float Larghezza = 0.f, Altezza = 0.f;
		Hud.GetTextSize(Riga, Larghezza, Altezza, Font, Scala);
		return Larghezza <= Limite;
	};
	if (Entra(Testo)) { Righe.Add(Testo); return Righe; }
	TArray<FString> Parole;
	Testo.ParseIntoArray(Parole, TEXT(" "), true);
	FString Riga;
	for (const FString& Parola : Parole) {
		if (!Riga.IsEmpty() && !Entra(Riga + TEXT(" ") + Parola)) {
			Righe.Add(MoveTemp(Riga));
			Riga.Reset();
		}
		if (!Riga.IsEmpty()) Riga += TEXT(" ");
		Riga += Parola;
	}
	if (!Riga.IsEmpty()) Righe.Add(MoveTemp(Riga));
	return Righe;
}

// Solo durante la richiesta di presa_00.png ... presa_19.png. I parametri restano attivi anche nelle Cripte.
static bool GolaHudFotoPresa() {
#if UE_BUILD_SHIPPING
	return false;
#else
	if (!FScreenshotRequest::IsScreenshotRequested()) return false;
	const TCHAR* MzArgs = FCommandLine::Get();
	if (!FParse::Param(MzArgs, TEXT("provaatelier")) || !FParse::Param(MzArgs, TEXT("provaprese"))
		|| !FParse::Param(MzArgs, TEXT("fotoprese"))) return false;
	const FString& MzFoto = FScreenshotRequest::GetFilename();
	const FString MzPrefisso = FPaths::ProjectSavedDir() / TEXT("Foto") / TEXT("presa_");
	const int32 MzIndice = MzPrefisso.Len();
	return MzFoto.Len() == MzIndice + 6 && MzFoto.StartsWith(MzPrefisso, ESearchCase::CaseSensitive)
		&& (MzFoto[MzIndice] == TEXT('0') || MzFoto[MzIndice] == TEXT('1')) && FChar::IsDigit(MzFoto[MzIndice + 1])
		&& MzFoto.EndsWith(TEXT(".png"), ESearchCase::CaseSensitive);
#endif
}

void AGolaHUD::DrawObjective(float W, float H) {
	FString T, Sub; FVector Where;
	if (GolaHudNinnaAlFondo(GM)) {
		const AGolaFoe* MzAbel = GM->FinAbel.Get();
		if (!MzAbel || MzAbel->bDead) return;
		T = TEXT("Affronta Abel");
		Where = FVector::ZeroVector;
	} else if (!GM->CurrentObjective(P, T, Where, Sub) || T.IsEmpty()) return;
	{ extern int32 GolaArenaFase(); if (GolaArenaFase() >= 2) return; }   /* (28 nov) nell arena dei padroni niente "trova la chiave" */
	// In fondo l'indicatore segue la visuale ma resta accanto al nome, fuori dai sottotitoli.
	if (GolaHudDuelloAbel(GM)) {
		int32 MzStatiAbel = 0;
		for (int32 MzJ = 0; MzJ < 6; ++MzJ) if (P->Stato[MzJ] >= 1.f) ++MzStatiAbel;
		const float MzYAbel = (144 + 28 * ((MzStatiAbel + 2) / 3)
			+ (GM->Flags.Contains(TEXT("succubi_stanco")) ? 36 : 0)) * S;
		const FVector MzDelta = Where - P->GetActorLocation();
		const bool bMzDirezione = !Where.IsZero() && MzDelta.Size2D() >= 300.f;
		if (bMzDirezione) T += FString::Printf(TEXT("    %.0f m"), MzDelta.Size2D() / 100.);
		const float MzL = FMath::Max(TxtW(T, FM(), 1.f) + (bMzDirezione ? 54 : 24) * S, TxtW(Sub, FS(), 1.f) + 24 * S);
		Box(18 * S, MzYAbel, MzL, (Sub.IsEmpty() ? 32 : 54) * S, CPanel, CEdge);
		if (!Sub.IsEmpty()) Txt(Sub, 30 * S, MzYAbel + 29 * S, FS(), 1.f, CText);
		Txt(T, 30 * S, MzYAbel + 5 * S, FM(), 1.f, CGold);
		if (bMzDirezione) {
			const double MzYaw = PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraRotation().Yaw : PC->GetControlRotation().Yaw;
			const float MzRad = FMath::DegreesToRadians(static_cast<float>(MzDelta.Rotation().Yaw - MzYaw));
			const float MzDX = FMath::Sin(MzRad), MzDY = -FMath::Cos(MzRad);
			const float MzCX = MzL - 2 * S, MzCY = MzYAbel + 16 * S;
			for (float MzCote : {-1.f, 1.f})
				DrawLine(MzCX + MzDX * 9 * S, MzCY + MzDY * 9 * S, MzCX - (MzDX * 6 + MzCote * MzDY * 7) * S,
					MzCY - (MzDY * 6 - MzCote * MzDX * 7) * S, CGold, 3 * S);
		}
		return;
	}
	int32 MzNSt = 0; for (int32 MzI = 0; MzI < 6; MzI++) if (P->Stato[MzI] >= 1.f) MzNSt++;   /* (29 nov) con le targhette degli stati l obiettivo scende: "Luccicanza +" ci finiva sopra */
	const float X = 22 * S, MzBaseY = ((GM->CurrentFloor > 0 ? 146 : 128) + (MzNSt > 0 ? 28 + 28 * ((MzNSt - 1) / 3) : 0)) * S;
	const float MzMaxW = W * 0.4f;
	const TArray<FString> MzTitolo = GolaHudRighe(*this, T, FM(), S, MzMaxW);
	const TArray<FString> MzDettaglio = GolaHudRighe(*this, Sub, FS(), 0.95f * S, MzMaxW);
	float MzTestoW = TxtW(TEXT("OBIETTIVO"), FS(), 0.9f);
	for (const FString& MzRiga : MzTitolo) MzTestoW = FMath::Max(MzTestoW, TxtW(MzRiga, FM(), 1.f));
	for (const FString& MzRiga : MzDettaglio) MzTestoW = FMath::Max(MzTestoW, TxtW(MzRiga, FS(), 0.95f));
	const float BW = MzTestoW + 36 * S;
	// Il passo deve contenere anche gli accenti e l'ombra di 1,5 px già usata da Txt.
	float MzCampioneW = 0.f, MzCampioneH = 0.f;
	GetTextSize(TEXT("Àgj"), MzCampioneW, MzCampioneH, FS(), 0.95f * S);
	const float MzPassoSub = FMath::Max(19 * S, MzCampioneH + 2.f);
	const float MzBoxH = (23 + 23 * MzTitolo.Num() + 19 * MzDettaglio.Num()) * S
		+ (MzPassoSub - 19 * S) * MzDettaglio.Num();
	// Con due file di stati recupera al massimo 12 unità dal margine sopra il pannello.
	const float Y = MzNSt > 3 ? FMath::Clamp(H - 205 * S - MzBoxH, MzBaseY - 12 * S, MzBaseY) : MzBaseY;
	DrawRect(FLinearColor(0, 0, 0, 0.55f), X - 8 * S, Y - 6 * S, BW, MzBoxH);
	DrawRect(CGold, X - 8 * S, Y - 6 * S, 3 * S, MzBoxH);
	Txt(TEXT("OBIETTIVO"), X + 4 * S, Y, FS(), 0.9f, CGold);
	float MzRigaY = Y + 17 * S;
	for (const FString& MzRiga : MzTitolo) { Txt(MzRiga, X + 4 * S, MzRigaY, FM(), 1.f, FLinearColor::White); MzRigaY += 21 * S; }
	for (const FString& MzRiga : MzDettaglio) { Txt(MzRiga, X + 4 * S, MzRigaY, FS(), 0.95f, CText); MzRigaY += MzPassoSub; }
	{ float QY = Y + MzBoxH; for (const FGolaQuest& Q : GM->Quests) { int32 H2 = Q.Have; if (Q.Type == 2) { int32 Tot = 0; for (auto& Kv : GM->Materials) Tot += Kv.Value; H2 = FMath::Min(Tot, Q.Need); }
		Txt(FString::Printf(TEXT("%s  %d/%d%s"), *Q.Title, FMath::Min(H2, Q.Need), Q.Need, H2 >= Q.Need ? TEXT("  — consegna alla Gilda") : TEXT("")), X + 4 * S, QY, FS(), 0.9f, H2 >= Q.Need ? CGold : FLinearColor(0.85f, 0.8f, 0.7f)); QY += 17 * S; }
	  { extern TArray<FString> GolaStorieObiettivi(AGolaGameMode*); for (const FString& MzLt : GolaStorieObiettivi(GM)) { Txt(MzLt, X + 4 * S, QY, FS(), 0.9f, FLinearColor(0.72f, 0.86f, 0.95f)); QY += 17 * S; } }   /* (21 nov) storie in corso */ }
	if (Where.IsZero() || GolaHudFotoPresa()) return;
	// segnalino nel mondo (o freccia sul bordo se è fuori dallo schermo)
	const FVector Pt = Where + FVector(0, 0, 230.f); const float Dist = FVector::Dist(Pt, P->GetActorLocation()) / 100.f;
	if (Dist < 3.f) return;
	FVector Sc = Canvas->Project(Pt);
	const FVector CamF = PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraRotation().Vector() : FVector::ForwardVector;
	const bool bBehind = FVector::DotProduct((Pt - (PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : P->GetActorLocation())).GetSafeNormal(), CamF) < 0.f;
	FVector2D Pos(Sc.X, Sc.Y); const float M = 50 * S;
	const bool bOff = bBehind || Pos.X < M || Pos.X > W - M || Pos.Y < M || Pos.Y > H - M;
	const float Pulse = 0.75f + 0.25f * FMath::Sin(Clock * 4.f);
	if (bOff) {
		FVector2D D = Pos - FVector2D(W * 0.5f, H * 0.5f); if (bBehind) D = -D; if (D.IsNearlyZero()) D = FVector2D(0, 1); D.Normalize();
		const float R = FMath::Min(W, H) * 0.42f; Pos = FVector2D(W * 0.5f, H * 0.5f) + D * R;
		// freccia: triangolo fatto di rettangoli che si stringono
		for (int i = 0; i < 9; i++) { const FVector2D C = Pos + D * (i * 2.5f * S); const float Hw = (9 - i) * 1.4f * S; DrawRect(FLinearColor(CGold.R, CGold.G, CGold.B, Pulse), C.X - Hw, C.Y - Hw, Hw * 2, Hw * 2); }
		Txt(FString::Printf(TEXT("%.0f m"), Dist), Pos.X - D.X * 26 * S, Pos.Y - D.Y * 26 * S - 8 * S, FS(), 1.f, CText, 1);
	} else {
		const float Sz = 9 * S;
		for (int i = 0; i < 6; i++) { const float Hw = Sz - i * 1.5f * S; DrawRect(FLinearColor(CGold.R, CGold.G, CGold.B, Pulse * (i == 0 ? 0.5f : 1.f)), Pos.X - Hw, Pos.Y - Hw + i * 0.f, Hw * 2, Hw * 2); }
		DrawRect(FLinearColor(0.1f, 0.07f, 0.02f), Pos.X - 3 * S, Pos.Y - 3 * S, 6 * S, 6 * S);
		Txt(FString::Printf(TEXT("%.0f m"), Dist), Pos.X, Pos.Y + 12 * S, FS(), 1.f, CText, 1);
	}
}

// ---------------------------------------------------------------- DIALOGO
void AGolaHUD::DrawDialogue(float W, float H) {
	const FGolaNode& Nd = GM->CurDlg.Nodes[GM->DlgNode];
	if (GM->DlgNode != LastDlgNode) { LastDlgNode = GM->DlgNode; P->DlgSel = 0; }
	if (Nd.Line != LastDlgLine) { LastDlgLine = Nd.Line; GM->VoiceLine(Nd.Speaker, Nd.Line, Nd.Speaker != TEXT("DECISIONE")); }   // doppiaggio provvisorio, una volta per battuta
	const int32 NC = Nd.Choices.Num();
	// Le raccolte hanno una sola scelta di chiusura. Mantieni le voci e gli a capo della scena.
	if (NC == 1 && (GM->CurDlg.Id == TEXT("pagina") || GM->CurDlg.Id == TEXT("ninna"))) {
		const FString MzFonte = GM->CurDlg.Id == TEXT("pagina") ? FString(TEXT("Diario del Lanternaio")) : Nd.Speaker;
		const float MzW = FMath::Min(W - 40 * S, 940 * S), MzX = (W - MzW) * 0.5f;
		TArray<FString> MzParagrafi, MzRighe;
		Nd.Line.ParseIntoArrayLines(MzParagrafi, true);
		for (const FString& MzPar : MzParagrafi) MzRighe.Append(GolaHudRighe(*this, MzPar, FS(), 1.15f * S, MzW - 56 * S));
		const float MzH = (104 + 24 * MzRighe.Num()) * S, MzY = H - MzH - 26 * S;
		if (Confirm() || Back() || (Click() && In(MzX, MzY + MzH - 50 * S, MzW, 50 * S))) {
			GM->Choose(0); P->DlgSel = 0; return;
		}
		Box(MzX, MzY, MzW, MzH, CPanel, CEdge);
		Txt(MzFonte, MzX + 28 * S, MzY + 15 * S, FM(), 1.15f, CGold);
		for (int32 MzI = 0; MzI < MzRighe.Num(); ++MzI) Txt(MzRighe[MzI], MzX + 28 * S, MzY + (48 + MzI * 24) * S, FS(), 1.15f, CText);
		Txt(P->bPad ? TEXT("A / B   Chiudi") : TEXT("Invio / Esc   Chiudi"), MzX + MzW - 28 * S, MzY + MzH - 36 * S, FS(), 1.f, CGold, 2);
		return;
	}
	if (NC > 0) { if (Down() || JP({ EKeys::Down, EKeys::S })) P->DlgSel = (P->DlgSel + 1) % NC; if (Up() || JP({ EKeys::Up, EKeys::W })) P->DlgSel = (P->DlgSel - 1 + NC) % NC; }
	if (JP({ EKeys::Enter })) { GM->Choose(NC > 0 ? FMath::Clamp(P->DlgSel, 0, NC - 1) : 0); P->DlgSel = 0; return; }
	const float PW = FMath::Min(W * 0.72f, 980 * S), PX = (W - PW) * 0.5f;
	float PH = (110 + FMath::Max(1, NC) * 28) * S;
	if (GM->CurDlg.Id == TEXT("fin_cuore") || GM->CurDlg.Id == TEXT("fin_epilogo")) {
		const int32 MzRigheFinali = GolaHudRighe(*this, Nd.Line, FS(), 1.2f * S, PW - 48 * S).Num();
		PH += FMath::Max(0, MzRigheFinali - 1) * 20 * S;
	}
	if (GM->CurDlg.Id == TEXT("fin_nerys_mappa")) {
		// Riserva le righe effettive prima di ridimensionare la carta. Wrap usa lo stesso passo.
		const int32 MzRigheVoce = GolaHudRighe(*this, Nd.Line, FS(), 1.2f * S, PW - 48 * S).Num();
		PH += FMath::Max(0, MzRigheVoce - 1) * 20 * S;
		const float MzSpazio = H - PH - 30 * S;
		if (MzSpazio > 8.f) {
			const float MzScala = FMath::Min3(W / 1060.f, FMath::Max(S, H / 600.f), (MzSpazio - 8.f) / 304.f);
			const float MzX = W - 316 * MzScala, MzY = 16 * MzScala;
			const FLinearColor MzPergamena(0.85f, 0.72f, 0.47f), MzInchiostro(0.024f, 0.018f, 0.014f);
			const FLinearColor MzSangue(0.29f, 0.016f, 0.016f), MzBronzo(0.35f, 0.19f, 0.074f);
			auto MzTratto = [&](float X1, float Y1, float X2, float Y2, FLinearColor Tinta, float Spessore) {
				DrawLine(MzX + X1 * MzScala, MzY + Y1 * MzScala, MzX + X2 * MzScala, MzY + Y2 * MzScala, Tinta, Spessore * MzScala);
			};
			auto MzDisco = [&](float X, float Y, float R, FLinearColor Tinta) {
				Circle(MzX + X * MzScala, MzY + Y * MzScala, R * MzScala, Tinta, R > 50.f ? 48 : 16);
			};
			auto MzNota = [&](const FString& Parola, float X, float Y, float Larg, FLinearColor Tinta) {
				float MzTW = 0.f, MzTH = 0.f;
				GetTextSize(Parola, MzTW, MzTH, FS(), 1.f);
				const float MzCorpo = FMath::Min3(1.25f, Larg / FMath::Max(1.f, MzTW), 21.f / FMath::Max(1.f, MzTH));
				DrawRect(MzPergamena, MzX + (X - Larg * 0.5f - 2) * MzScala, MzY + (Y - 11) * MzScala, (Larg + 4) * MzScala, 22 * MzScala);
				Txt(Parola, MzX + X * MzScala, MzY + (Y - MzTH * MzCorpo * 0.5f) * MzScala, FS(), MzCorpo * MzScala / S, Tinta, 1, false);
			};

			Box(MzX, MzY, 300 * MzScala, 284 * MzScala, MzInchiostro, CGold);
			Box(MzX + 4 * MzScala, MzY + 4 * MzScala, 292 * MzScala, 276 * MzScala, MzPergamena, MzBronzo);
			MzTratto(18, 21, 282, 21, MzBronzo, 1.5f);
			MzNota(TEXT("DENTRO VARN"), 150, 21, 132, MzInchiostro);
			MzNota(TEXT("Apri le due vene, poi vai al cuore."), 150, 265, 274, MzInchiostro);

			// FinaleDentro, raggio 2000. All'ingresso si guarda verso +Y, quindi a destra si trova -X.
			MzDisco(150, 139, 101, MzBronzo);
			MzDisco(150, 139, 98, MzPergamena);
			for (int32 MzK = 0; MzK < 16; ++MzK) {
				const float MzAng = MzK * PI / 8.f;
				MzDisco(150 - 95 * FMath::Cos(MzAng), 139 - 95 * FMath::Sin(MzAng), 2.5f, MzBronzo);
			}
			const float MzTuY = 139 + 690 * 0.05f, MzCuoreY = 139 - 900 * 0.05f;
			for (int32 MzV = 0; MzV < 3; ++MzV) {
				const float MzA = MzV / 3.f * 2.f * PI + 0.5f;
				const float MzVX = 150 - 65 * FMath::Cos(MzA), MzVY = 139 - 65 * FMath::Sin(MzA);
				if (MzV == 2) {
					MzTratto(MzVX - 7, MzVY - 7, MzVX + 7, MzVY + 7, MzInchiostro, 3.5f);
					MzTratto(MzVX + 7, MzVY - 7, MzVX - 7, MzVY + 7, MzInchiostro, 3.5f);
					MzNota(TEXT("Interrotta"), 214, MzVY, 98, MzInchiostro);
					continue;
				}
				MzTratto(MzVX, MzVY, 150, MzCuoreY, MzSangue, 2.5f);
				for (int32 MzJ = 2; MzJ <= 8; MzJ += 2) {
					MzDisco(150 + (MzVX - 150) * MzJ / 10, MzTuY + (MzVY - MzTuY) * MzJ / 10, 2, MzInchiostro);
				}
				MzDisco(MzVX, MzVY, 10, MzSangue);
				MzDisco(MzVX, MzVY, 6, MzPergamena);
				MzNota(TEXT("Apri"), MzVX < 150 ? 49 : 251, MzVY, 54, MzSangue);
			}
			MzDisco(145, MzCuoreY - 3, 6, MzSangue);
			MzDisco(155, MzCuoreY - 3, 6, MzSangue);
			for (int32 MzD = 0; MzD < 10; ++MzD) MzTratto(140 + MzD, MzCuoreY + MzD, 160 - MzD, MzCuoreY + MzD, MzSangue, 2.f);
			MzNota(TEXT("Cuore"), 150, 67, 68, MzSangue);
			MzTratto(150, MzTuY - 10, 150, MzTuY + 10, MzInchiostro, 3.5f);
			MzTratto(141, MzTuY, 150, MzTuY - 10, MzInchiostro, 3.5f);
			MzTratto(159, MzTuY, 150, MzTuY - 10, MzInchiostro, 3.5f);
			MzNota(TEXT("Tu"), 181, MzTuY, 32, MzInchiostro);
			MzNota(TEXT("Ingresso sud"), 150, 233, 124, MzInchiostro);
		}
	}
	const float PY = H - PH - 30 * S;
	Box(PX, PY, PW, PH, CPanel, CEdge);
	Txt(Nd.Speaker, PX + 24 * S, PY + 14 * S, FM(), 1.15f, CGold);
	const float LH = Wrap(Nd.Line, PX + 24 * S, PY + 44 * S, PW - 48 * S, FS(), 1.2f, CText, 20 * S);
	const float CY = PY + 52 * S + FMath::Max(LH, 20 * S);
	for (int i = 0; i < NC; i++) { const bool bSel = i == P->DlgSel; const float Y = CY + i * 28 * S;
		if (bSel) { DrawRect(FLinearColor(0.96f, 0.78f, 0.42f, 0.14f), PX + 18 * S, Y - 4 * S, PW - 36 * S, 26 * S); DrawRect(CGold, PX + 18 * S, Y - 4 * S, 3 * S, 26 * S); }
		Txt(FString::Printf(TEXT("%d.  %s"), i + 1, *Nd.Choices[i].Text), PX + 30 * S, Y, FS(), 1.15f, bSel ? FLinearColor::White : FLinearColor(0.75f, 0.8f, 0.9f)); }
	Txt(NC > 0 ? FString::Printf(TEXT("%s scegli    %s rispondi"), *K(TEXT("scegli")), *K(TEXT("usa"))) : FString::Printf(TEXT("%s continua"), *K(TEXT("usa"))), PX + PW - 20 * S, PY + PH - 24 * S, FS(), 1.f, CDim, 2);
}

// ---------------------------------------------------------------- ABILITÀ
void AGolaHUD::DrawSkills(float W, float H) {
	// ALBERO DELLE ABILITÀ PERSONALI alla Cyberpunk 2077, in chiave fantasy:
	// a sinistra i 5 attributi (Forza, Riflessi, Tempra, Arcano, Sangue freddo), al centro l'albero che sale dal sigillo dell'attributo
	// verso le fasce 4/9/15/20, con le linee che legano ogni perk al suo genitore; a destra la scheda del perk scelto.
	const EGolaTree T = P->CurrentTree(); const FString Attr = FGolaSkillDB::TreeAttr(T); const int32 AV = P->AttrValue(Attr);
	const FLinearColor TC = FGolaSkillDB::TreeColore(T);
	TArray<FGolaPerk> L = P->TreePerks(T);
	DrawRect(FLinearColor(0.01f, 0.01f, 0.02f, 0.82f), 0, 0, W, H);
	const float PX = W * 0.04f, PY = H * 0.07f, PW = W * 0.92f, PH = H * 0.84f;
	Box(PX, PY, PW, PH, FLinearColor(0.03f, 0.03f, 0.05f, 0.92f), FLinearColor(TC.R, TC.G, TC.B, 0.6f));
	DrawRect(FLinearColor(TC.R, TC.G, TC.B, 0.85f), PX, PY, PW, 3 * S);
	Txt(TEXT("ABILITÀ PERSONALI"), PX + 24 * S, PY + 14 * S, FM(), 1.25f, CGold);
	Txt(FString::Printf(TEXT("PUNTI ATTRIBUTO  %d        PUNTI ABILITÀ  %d"), P->FreePoints, P->PerkPoints), PX + PW - 24 * S, PY + 18 * S, FS(), 1.1f, FLinearColor::White, 2);
	// riempie un rombo (i nodi dell'albero) con righe orizzontali, poi il bordo
	auto Rombo = [&](float Cx, float Cy, float R, FLinearColor Fill, FLinearColor Edge, float Th) {
		if (Fill.A > 0.f) for (float d = -R; d <= R; d += 1.f) { const float Hw = R - FMath::Abs(d); DrawLine(Cx - Hw, Cy + d, Cx + Hw, Cy + d, Fill, 1.2f); }
		DrawLine(Cx, Cy - R, Cx + R, Cy, Edge, Th); DrawLine(Cx + R, Cy, Cx, Cy + R, Edge, Th); DrawLine(Cx, Cy + R, Cx - R, Cy, Edge, Th); DrawLine(Cx - R, Cy, Cx, Cy - R, Edge, Th); };
	auto Anello = [&](float Cx, float Cy, float R, FLinearColor C, float Th) { const int32 N = 40; for (int32 i = 0; i < N; i++) { const float A0 = 2.f * PI * i / N, A1 = 2.f * PI * (i + 1) / N; DrawLine(Cx + FMath::Cos(A0) * R, Cy + FMath::Sin(A0) * R, Cx + FMath::Cos(A1) * R, Cy + FMath::Sin(A1) * R, C, Th); } };
	const float Pulse = 0.55f + 0.45f * FMath::Sin(Clock * 5.f);
	// ---------- colonna sinistra: i 5 attributi ----------
	const float LX = PX + 20 * S, LY = PY + 64 * S, LW = PW * 0.2f;
	for (int32 i = 0; i < 5; i++) {
		const EGolaTree Ti = FGolaSkillDB::TreeByIdx(i); const FLinearColor Ci = FGolaSkillDB::TreeColore(Ti); const bool bCur = Ti == T;
		const int32 Vi = P->AttrValue(FGolaSkillDB::TreeAttr(Ti)); const float Y = LY + i * 74 * S;
		if (bCur) { DrawRect(FLinearColor(Ci.R, Ci.G, Ci.B, 0.16f), LX, Y, LW, 66 * S); DrawRect(Ci, LX, Y, 3 * S, 66 * S); }
		Anello(LX + 34 * S, Y + 33 * S, 24 * S, FLinearColor(Ci.R, Ci.G, Ci.B, bCur ? 1.f : 0.5f), bCur ? 3.f : 1.5f);
		Txt(FString::FromInt(Vi), LX + 34 * S, Y + 21 * S, FM(), 1.15f, bCur ? FLinearColor::White : CDim, 1);
		Txt(FGolaSkillDB::AttrNome(Ti), LX + 70 * S, Y + 12 * S, FS(), 1.15f, bCur ? Ci : CText);
		Txt(FGolaSkillDB::TreeName(Ti), LX + 70 * S, Y + 36 * S, FS(), 0.9f, CDim);
		if (bMouseMoved && In(LX, Y, LW, 66 * S) && Click() && !bCur) { P->SkillTreeIdx = i; P->SkillSel = 0; }
	}
	// ---------- centro: l'albero ----------
	const float TX = LX + LW + 40 * S, TW = PW * 0.46f, TY = PY + 70 * S, TH = PH - 150 * S;
	const float RowH = TH / 5.f;   // riga 0 = il sigillo dell'attributo (in basso), righe 1..4 = fasce
	auto RowY = [&](int32 Tier) { return TY + TH - RowH * (Tier + 0.5f); };
	// barra verticale dell'attributo con le soglie 4 / 9 / 15 / 20 (come in Cyberpunk)
	const float GX = TX - 14 * S, G0 = RowY(0), G1 = RowY(4);
	DrawRect(FLinearColor(0.15f, 0.15f, 0.18f, 1.f), GX - 2 * S, G1, 4 * S, G0 - G1);
	const float Fill = FMath::Clamp((float)AV / FGolaSkillDB::MaxAttr, 0.f, 1.f);
	auto GY = [&](int32 V) { return V <= 0 ? G0 : V <= 4 ? FMath::Lerp(G0, RowY(1), V / 4.f) : V <= 9 ? FMath::Lerp(RowY(1), RowY(2), (V - 4) / 5.f) : V <= 15 ? FMath::Lerp(RowY(2), RowY(3), (V - 9) / 6.f) : FMath::Lerp(RowY(3), RowY(4), (V - 15) / 5.f); };
	const float GF = GY(AV); DrawRect(TC, GX - 2 * S, GF, 4 * S, G0 - GF); (void)Fill;
	for (int32 t = 1; t <= 4; t++) { const int32 Rq = FGolaSkillDB::TierReq(t); const bool bOpen = AV >= Rq; const float Y = RowY(t);
		DrawRect(bOpen ? TC : FLinearColor(0.35f, 0.35f, 0.38f), GX - 8 * S, Y - 1 * S, 16 * S, 2 * S);
		Txt(FString::FromInt(Rq), GX - 14 * S, Y - 9 * S, FS(), 1.f, bOpen ? TC : CDim, 2);
		DrawRect(FLinearColor(1, 1, 1, 0.04f), TX, Y - RowH * 0.5f + 2 * S, TW, 1); }
	// posizioni dei nodi: ogni fascia distribuisce i suoi perk in larghezza
	TArray<FVector2D> Pos; Pos.SetNum(L.Num());
	for (int32 t = 1; t <= 4; t++) { TArray<int32> Ix; for (int32 i = 0; i < L.Num(); i++) if (L[i].Tier == t) Ix.Add(i);
		for (int32 k = 0; k < Ix.Num(); k++) Pos[Ix[k]] = FVector2D(TX + TW * (k + 1) / (Ix.Num() + 1), RowY(t)); }
	const FVector2D Root(TX + TW * 0.5f, RowY(0));
	// navigazione: su/giù cambia fascia (il nodo più vicino in orizzontale), sinistra/destra scorre nella fascia; -1 = sigillo dell'attributo
	int32& Sel = P->SkillSel; Sel = FMath::Clamp(Sel, -1, L.Num() - 1);
	auto TierOf = [&](int32 i) { return i < 0 ? 0 : L[i].Tier; };
	auto XOf = [&](int32 i) { return i < 0 ? Root.X : Pos[i].X; };
	auto Vert = [&](int32 Dv) { for (int32 t = TierOf(Sel) + Dv; t >= 0 && t <= 4; t += Dv) { if (t == 0) { Sel = -1; return; } int32 Best = -1; float Bd = 1e9f; for (int32 i = 0; i < L.Num(); i++) if (L[i].Tier == t && FMath::Abs(Pos[i].X - XOf(Sel)) < Bd) { Bd = FMath::Abs(Pos[i].X - XOf(Sel)); Best = i; } if (Best >= 0) { Sel = Best; return; } } };
	auto Oriz = [&](int32 Dv) { if (Sel < 0) return; int32 Best = -1; float Bd = 1e9f; for (int32 i = 0; i < L.Num(); i++) if (L[i].Tier == L[Sel].Tier && (Pos[i].X - Pos[Sel].X) * Dv > 1.f && FMath::Abs(Pos[i].X - Pos[Sel].X) < Bd) { Bd = FMath::Abs(Pos[i].X - Pos[Sel].X); Best = i; } if (Best >= 0) Sel = Best; };
	if (Up() || JP({ EKeys::Up })) Vert(+1); if (Down() || JP({ EKeys::Down })) Vert(-1);
	if (Left() || JP({ EKeys::Left })) Oriz(-1); if (Right() || JP({ EKeys::Right })) Oriz(+1);
	if (JP({ EKeys::Enter })) P->SkillsBuy(Sel);
	if (JP({ EKeys::Add, EKeys::Equals })) P->SpendAttr(P->SkillTreeIdx);
	// linee: dal sigillo ai perk senza genitore, e da ogni genitore ai suoi figli (accese se il genitore è preso)
	auto Linea = [&](FVector2D A, FVector2D B, bool bOn) { const FLinearColor C = bOn ? FLinearColor(TC.R, TC.G, TC.B, 0.95f) : FLinearColor(0.3f, 0.3f, 0.34f, 0.8f);
		const float My = (A.Y + B.Y) * 0.5f; DrawLine(A.X, A.Y, A.X, My, C, bOn ? 3.f : 2.f); DrawLine(A.X, My, B.X, My, C, bOn ? 3.f : 2.f); DrawLine(B.X, My, B.X, B.Y, C, bOn ? 3.f : 2.f); };
	for (int32 i = 0; i < L.Num(); i++) {
		int32 Pa = -1; for (int32 j = 0; j < L.Num(); j++) if (L[j].Id == L[i].Req) Pa = j;
		if (Pa >= 0) Linea(Pos[Pa], Pos[i], P->HasPerk(L[Pa].Id)); else Linea(Root, Pos[i], AV >= FGolaSkillDB::TierReq(L[i].Tier)); }
	// sigillo dell'attributo (radice): premi qui per spendere un punto attributo
	{ const bool bS = Sel == -1; const float R = 34 * S;
		for (float r = R - 3 * S; r > 0; r -= 2.f) Anello(Root.X, Root.Y, r, FLinearColor(TC.R * 0.18f, TC.G * 0.18f, TC.B * 0.18f, 1.f), 2.f);
		Anello(Root.X, Root.Y, R, bS ? FLinearColor(TC.R, TC.G, TC.B, Pulse) : TC, bS ? 4.f : 2.5f);
		if (bS) Anello(Root.X, Root.Y, R + 7 * S, FLinearColor(1, 1, 1, 0.5f * Pulse), 1.5f);
		Txt(FString::FromInt(AV), Root.X, Root.Y - 16 * S, FM(), 1.4f, FLinearColor::White, 1);
		Txt(FGolaSkillDB::AttrNome(T), Root.X + R + 14 * S, Root.Y - 10 * S, FS(), 1.05f, TC);
		if (P->FreePoints > 0 && AV < FGolaSkillDB::MaxAttr) Txt(TEXT("+"), Root.X - R - 14 * S, Root.Y - 14 * S, FM(), 1.3f, FLinearColor(1, 1, 1, Pulse), 2);
		if (bMouseMoved && In(Root.X - R, Root.Y - R, R * 2, R * 2)) { Sel = -1; if (Click()) P->SpendAttr(P->SkillTreeIdx); } }
	// nodi
	for (int32 i = 0; i < L.Num(); i++) {
		FString Why; const bool bOwn = P->HasPerk(L[i].Id); const bool bCan = !bOwn && P->CanBuyPerk(L[i].Id, Why); const bool bS = i == Sel; const bool bLeg = L[i].Tier >= 4;
		const float R = (bLeg ? 30.f : 22.f) * S;
		const FLinearColor Fl = bOwn ? FLinearColor(TC.R * 0.75f, TC.G * 0.75f, TC.B * 0.75f, 1.f) : bCan ? FLinearColor(TC.R * 0.22f, TC.G * 0.22f, TC.B * 0.22f, 1.f) : FLinearColor(0.07f, 0.07f, 0.09f, 1.f);
		const FLinearColor Ed = bOwn ? FLinearColor::White : bCan ? FLinearColor(TC.R, TC.G, TC.B, Pulse) : FLinearColor(0.32f, 0.32f, 0.36f);
		if (bS) Rombo(Pos[i].X, Pos[i].Y, R + 8 * S, FLinearColor(0, 0, 0, 0), FLinearColor(1, 1, 1, 0.4f + 0.5f * Pulse), 2.f);
		if (bLeg) Rombo(Pos[i].X, Pos[i].Y, R + 4 * S, FLinearColor(0, 0, 0, 0), FLinearColor(CGold.R, CGold.G, CGold.B, bOwn ? 1.f : 0.5f), 1.5f);
		Rombo(Pos[i].X, Pos[i].Y, R, Fl, Ed, bS ? 3.f : 2.f);
		Txt(L[i].Name.Left(1).ToUpper(), Pos[i].X, Pos[i].Y - 11 * S, FM(), bLeg ? 1.2f : 1.f, bOwn ? FLinearColor::Black : bCan ? FLinearColor::White : CDim, 1);
		Txt(L[i].Name, Pos[i].X, Pos[i].Y + R + 4 * S, FS(), 0.82f, bOwn ? TC : bCan ? CText : CDim, 1);
		if (bMouseMoved && In(Pos[i].X - R, Pos[i].Y - R, R * 2, R * 2)) { Sel = i; if (Click()) P->BuyPerk(L[i].Id); }
	}
	// ---------- destra: scheda ----------
	const float IX = TX + TW + 40 * S, IY = PY + 64 * S, IW = PX + PW - IX - 20 * S, IH = PH - 140 * S;
	Box(IX, IY, IW, IH, FLinearColor(0.05f, 0.05f, 0.07f, 0.95f), FLinearColor(TC.R, TC.G, TC.B, 0.35f));
	float y = IY + 16 * S;
	if (Sel < 0) {
		Txt(FGolaSkillDB::AttrNome(T), IX + 16 * S, y, FM(), 1.2f, TC); y += 34 * S;
		Txt(FString::Printf(TEXT("%d / %d"), AV, FGolaSkillDB::MaxAttr), IX + 16 * S, y, FM(), 1.f, FLinearColor::White); y += 32 * S;
		y += Wrap(FGolaSkillDB::AttrEffetto(T), IX + 16 * S, y, IW - 32 * S, FS(), 1.05f, CText, 20 * S) + 12 * S;
		y += Wrap(TEXT("Alzare l'attributo apre le fasce dell'albero: 4, 9, 15 e il perk leggendario a 20."), IX + 16 * S, y, IW - 32 * S, FS(), 0.95f, CDim, 19 * S) + 14 * S;
		Txt(P->FreePoints <= 0 ? TEXT("Nessun punto attributo") : AV >= FGolaSkillDB::MaxAttr ? TEXT("Al massimo") : *FString::Printf(TEXT("%s per alzarlo (+)"), *K(TEXT("usa"))), IX + 16 * S, y, FS(), 1.05f, P->FreePoints > 0 && AV < FGolaSkillDB::MaxAttr ? FLinearColor(0.5f, 1.f, 0.6f) : CDim);
	} else if (L.IsValidIndex(Sel)) {
		const FGolaPerk& Kp = L[Sel]; FString Why; const bool bOwn = P->HasPerk(Kp.Id); const bool bCan = !bOwn && P->CanBuyPerk(Kp.Id, Why);
		if (Kp.Tier >= 4) { Txt(TEXT("LEGGENDARIO"), IX + 16 * S, y, FS(), 0.9f, CGold); y += 20 * S; }
		y += Wrap(Kp.Name, IX + 16 * S, y, IW - 32 * S, FM(), 1.1f, TC, 30 * S) + 6 * S;
		Txt(FString::Printf(TEXT("Fascia %d  —  %s %d"), Kp.Tier, *FGolaSkillDB::AttrNome(T), FGolaSkillDB::TierReq(Kp.Tier)), IX + 16 * S, y, FS(), 0.95f, AV >= FGolaSkillDB::TierReq(Kp.Tier) ? CText : FLinearColor(1.f, 0.45f, 0.4f)); y += 22 * S;
		if (const FGolaPerk* Pa = FGolaSkillDB::Find(Kp.Req)) { Txt(FString::Printf(TEXT("Richiede: %s"), *Pa->Name), IX + 16 * S, y, FS(), 0.95f, P->HasPerk(Pa->Id) ? CText : FLinearColor(1.f, 0.45f, 0.4f)); y += 22 * S; }
		Txt(FString::Printf(TEXT("Costo: %d punt%s abilità"), Kp.Cost, Kp.Cost == 1 ? TEXT("o") : TEXT("i")), IX + 16 * S, y, FS(), 0.95f, CText); y += 30 * S;
		DrawRect(FLinearColor(TC.R, TC.G, TC.B, 0.3f), IX + 16 * S, y - 8 * S, IW - 32 * S, 1); 
		y += Wrap(Kp.Desc, IX + 16 * S, y, IW - 32 * S, FS(), 1.1f, FLinearColor::White, 21 * S) + 18 * S;
		Txt(bOwn ? TEXT("APPRESO") : bCan ? *FString::Printf(TEXT("%s per apprendere"), *K(TEXT("usa"))) : *FString::Printf(TEXT("Bloccato: %s"), *Why), IX + 16 * S, y, FS(), 1.05f, bOwn ? TC : bCan ? FLinearColor(0.5f, 1.f, 0.6f) : CDim);
	}
	Txt(FString::Printf(TEXT("%s muovi    %s cambia attributo    %s apprendi / alza    %s chiudi"), *K(TEXT("scegli")), *K(TEXT("schede")), *K(TEXT("usa")), *K(TEXT("abilita"))), PX + PW * 0.5f, PY + PH - 30 * S, FS(), 1.f, CDim, 1);
}

// ---------------------------------------------------------------- SUGGERIMENTI DEI PRIMI MINUTI
void AGolaHUD::TickTips(float Dt) {
	if (TipT > 0.f) { TipT -= Dt; if (TipT <= 0.f) TipCur.Empty(); return; }
	if (GolaHudDuelloAbel(GM)) return;
	if (GM->FinFase == 3 || GM->FinFase == 5) return;
	auto Tip = [&](const TCHAR* Id, const FString& T, float Dur = 7.f) { if (TipsDone.Contains(Id)) return false; TipsDone.Add(Id); TipCur = T; TipT = Dur; return true; };
	if (P->PlayT > 1.5f && Tip(TEXT("muovi"), FString::Printf(TEXT("%s per muoverti, %s per guardarti intorno."), *K(TEXT("muovi")), *K(TEXT("camera"))))) return;
	if (P->PlayT > 10.f && Tip(TEXT("obiettivo"), TEXT("Segui il segnalino dorato: ti porta all'obiettivo scritto in alto a sinistra."))) return;
	if (GM->FocusInteractable(P) && Tip(TEXT("usa"), FString::Printf(TEXT("Quando compare un nome in basso, premi %s per parlare o usare."), *K(TEXT("usa"))))) return;
	if (P->PlayT > 40.f && Tip(TEXT("comandi"), FString::Printf(TEXT("Tutti i comandi: %s, oppure nella pausa (%s)."), *K(TEXT("comandi")), *K(TEXT("pausa"))))) return;
	if (GM->CurrentFloor > 0) {
		if (Tip(TEXT("dungeon"), FString::Printf(TEXT("Sei nell'Abisso. %s per attaccare, %s per schivare."), *K(TEXT("attacca")), *K(TEXT("schiva"))), 8.f)) return;
		bool bFoeNear = false; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && FVector::Dist(It->GetActorLocation(), P->GetActorLocation()) < 1200.f) { bFoeNear = true; break; }
		if (bFoeNear && Tip(TEXT("parry"), P->Cls == EGolaClass::Scudiero ? FString::Printf(TEXT("Tieni premuto %s per alzare lo scudo. Gli attacchi rossi non si parano: allontanati."), *K(TEXT("para"))) : FString(TEXT("Attacca verso il nemico mentre ti colpisce per PARARE. Gli attacchi rossi non si parano: schiva.")), 9.f)) return;
		if (bFoeNear && P->PlayT > 90.f && P->Cls != EGolaClass::Arciere && P->Cls != EGolaClass::Pistolero && Tip(TEXT("schivata_perfetta"), FString::Printf(TEXT("Schiva (%s) proprio mentre il nemico colpisce: SCHIVATA PERFETTA, il colpo dopo è critico."), *K(TEXT("schiva"))), 8.f)) return;
		if (bFoeNear && P->PlayT > 150.f && P->Cls != EGolaClass::Arciere && P->Cls != EGolaClass::Pistolero && Tip(TEXT("affondo"), FString::Printf(TEXT("Attacca subito dopo una schivata: AFFONDO in avanti, più forte e più lungo. Tieni premuto %s per il fendente rotante."), *K(TEXT("attacca"))), 8.f)) return;
		if (P->Sete < 40.f && Tip(TEXT("sete"), FString::Printf(TEXT("Hai sete. Premi %s per bere l'Acqua benedetta."), *K(TEXT("acqua"))))) return;
		if (P->HP < P->MaxHP * 0.45f && Tip(TEXT("erba"), FString::Printf(TEXT("Sei ferito. Premi %s per usare un'erba curativa."), *K(TEXT("erba"))))) return;
	}
}

// ---------------------------------------------------------------- GIOCO
// ---------------------------------------------------------------- VISTA DEL PERSONAGGIO (20 nov, menu PERSONAGGIO alla Cyberpunk): la camera gira davanti al corpo vero
// con un passaggio morbido e due luci da studio (calda davanti, fredda dietro); alla chiusura tutto torna com'era.
static bool GVpAttiva = false; static float GVpYaw = 0.f, GVpMix = 0.f; static FRotator GVpRot0; static TWeakObjectPtr<APointLight> GVpLuci[2];
static void GolaVistaRuota(float Gradi) { GVpYaw += Gradi; }
bool GolaVistaAttiva() { return GVpAttiva; }   /* GolaCharacter.cpp: finché è aperta, la Tick non rimette la camera di gioco */
static void GolaVistaPersonaggio(AGolaCharacter* P, APlayerController* PC, bool bOn, float Dt) {
	if (!P || !PC || !P->Boom) return;
	if (P->bFirstPerson) bOn = false;
	if (bOn && !GVpAttiva) { GVpAttiva = true; GVpRot0 = PC->GetControlRotation(); GVpYaw = 0.f; GVpMix = 0.f;
		P->Boom->bEnableCameraLag = false; P->Boom->bDoCollisionTest = false;
		const FVector Pl[2] = { FVector(190.f, -120.f, 70.f), FVector(-130.f, 100.f, 120.f) }; const float Il[2] = { 700.f, 900.f }; const FLinearColor Cl[2] = { FLinearColor(1.f, 0.86f, 0.72f), FLinearColor(0.55f, 0.66f, 1.f) };
		for (int32 i = 0; i < 2; i++) { FActorSpawnParameters Sp; Sp.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			APointLight* Lt = P->GetWorld()->SpawnActor<APointLight>(P->GetActorLocation() + P->GetActorRotation().RotateVector(Pl[i]), FRotator::ZeroRotator, Sp); if (!Lt) continue;
			Lt->PointLightComponent->SetMobility(EComponentMobility::Movable); Lt->PointLightComponent->SetIntensity(Il[i]); Lt->PointLightComponent->SetLightColor(Cl[i]);
			Lt->PointLightComponent->SetAttenuationRadius(450.f); Lt->PointLightComponent->SetCastShadows(false);
			Lt->AttachToActor(P, FAttachmentTransformRules::KeepWorldTransform); GVpLuci[i] = Lt; } }
	if (!GVpAttiva) return;
	if (!bOn) { GVpAttiva = false; for (TWeakObjectPtr<APointLight>& Lw : GVpLuci) { if (Lw.IsValid()) Lw->Destroy(); Lw.Reset(); }
		P->Boom->TargetArmLength = P->bMounted ? 620.f : 420.f; P->Boom->SocketOffset = FVector(0, 60, 70); P->Boom->bEnableCameraLag = true; P->Boom->bDoCollisionTest = true;
		PC->SetControlRotation(GVpRot0); return; }
	GVpMix = FMath::Min(1.f, GVpMix + Dt / 0.4f); const float Al = FMath::InterpEaseInOut(0.f, 1.f, GVpMix, 2.f);
	P->Boom->TargetArmLength = FMath::Lerp(P->bMounted ? 620.f : 420.f, 250.f, Al); P->Boom->SocketOffset = FMath::Lerp(FVector(0, 60, 70), FVector(0, 0, 0), Al);
	const FRotator Dest(-4.f, P->GetActorRotation().Yaw + 180.f + GVpYaw, 0.f);
	PC->SetControlRotation(FMath::Lerp(GVpRot0, Dest, Al));
}

// Un solo candidato per mostro. La visuale può essere quella di una camera esterna.
struct FGolaHudMostro {
	AGolaFoe* Nemico;
	FVector Punto, Schermo;
	double DistanzaCamera2;
	bool Agganciato, Barra, Nome;
	const TCHAR* Segno;
};

static void GolaHudCandidati(UCanvas* Tela, AGolaCharacter* Giocatore, const FVector& Camera,
	float Larghezza, float Altezza, bool NelPiano, TArray<FGolaHudMostro, TInlineAllocator<24>>& Lista) {
	UWorld* Mondo = Giocatore->GetWorld();
	const FVector Origine = Giocatore->GetActorLocation();
	const float Ora = Mondo->GetTimeSeconds();
	const float Tolleranza = FMath::Clamp(2.f * Mondo->GetDeltaSeconds(), 0.15f, 0.5f);
	for (TActorIterator<AGolaFoe> It(Mondo); It; ++It) {
		AGolaFoe* Nemico = *It;
		if (Nemico->bDead || Nemico->IsHidden()) continue;
		const bool Agganciato = Giocatore->LockTarget.Get() == Nemico;
		const double D2 = FVector::DistSquared(Origine, Nemico->GetActorLocation());
		if (!Agganciato && (!NelPiano || Nemico->bBoss || D2 > 2200.f * 2200.f)) continue;
		const bool Allerta = Nemico->Aware == EGolaAware::Allerta;
		const bool Sospetto = Nemico->Aware == EGolaAware::Sospetto || Nemico->Aware == EGolaAware::Caccia;
		const TCHAR* Segno = NelPiano && !Nemico->bBoss && D2 <= 2200.f * 2200.f ? (Allerta ? TEXT("!") : Sospetto ? TEXT("?") : nullptr) : nullptr;
		const bool Barra = NelPiano && !Nemico->bBoss && Nemico->MaxHP > 0 && D2 <= 1600.f * 1600.f && (Nemico->HP < Nemico->MaxHP || Allerta);
		if (!Agganciato && !Barra && !Segno) continue;

		// Il corpo statico del ratto è molto più basso della capsula. L'anello a terra non conta.
		const UPrimitiveComponent* Corpo = Nemico->bRigged ? static_cast<UPrimitiveComponent*>(Nemico->GetMesh()) : Nemico->Body;
		if (!Corpo || !Corpo->IsVisible() || Corpo->bHiddenInGame) continue;
		const float Ultimo = Corpo->GetLastRenderTimeOnScreen();
		if (Ultimo < 0.f || Ora - Ultimo > Tolleranza) continue;
		const FVector Punto = Nemico->bRigged ? Nemico->GetActorLocation() : Corpo->Bounds.Origin;
		const FVector Schermo = Tela->Project(Punto);
		if (Schermo.Z <= 0 || Schermo.X < 0 || Schermo.X >= Larghezza || Schermo.Y < 0 || Schermo.Y >= Altezza) continue;
		Lista.Add(FGolaHudMostro{Nemico, Punto, Schermo, FVector::DistSquared(Camera, Punto),
			Agganciato, Barra, Barra && D2 < 900.f * 900.f, Segno});
	}
	Lista.Sort([](const FGolaHudMostro& A, const FGolaHudMostro& B) {
		if (A.Agganciato != B.Agganciato) return A.Agganciato;
		if (A.DistanzaCamera2 != B.DistanzaCamera2) return A.DistanzaCamera2 < B.DistanzaCamera2;
		return A.Nemico->GetUniqueID() < B.Nemico->GetUniqueID();
	});
}

// Msg condivide il registro con i passanti. Leggi solo la battuta del gesto attuale,
// anche se un'altra voce ha preso il posto di WorldMsg. Nessun testo nuovo o timer locale.
static FString GolaHudVoceVarn(const AGolaGameMode* Mondo, float Ora) {
	static const TCHAR* const Inizi[] = {
		TEXT("La mano del gigante"), TEXT("Il gigante spalanca"), TEXT("Abel lancia pugnali"),
		TEXT("Il gigante ti afferra"), TEXT("Una costola si stacca"), TEXT("Ti arrampichi sul braccio"), TEXT("L'occhio rosso")
	};
	const TCHAR* Inizio = nullptr;
	if (Mondo->QteOk >= Mondo->QteN) Inizio = TEXT("Affondi la lama nell'occhio");
	else if (Mondo->QteAttivo() && Mondo->QteOk >= 0 && Mondo->QteOk < int32(UE_ARRAY_COUNT(Inizi))) Inizio = Inizi[Mondo->QteOk];
	else if (Mondo->QteOk == 0 && Mondo->FinT < 8.5f) Inizio = TEXT("Il silenzio dura un respiro");
	if (!Inizio) {
		if (Mondo->WorldMsgT > 0.f && (Mondo->WorldMsg.StartsWith(TEXT("Troppo lento:")) ||
			Mondo->WorldMsg.StartsWith(TEXT("Sbagliato:")) || Mondo->WorldMsg.StartsWith(TEXT("Fatto! (")))) return Mondo->WorldMsg;
		return FString();
	}
	if (Mondo->WorldMsgT > 0.f && Mondo->WorldMsg.StartsWith(Inizio)) return Mondo->WorldMsg;
	for (int32 J = 0; J < Mondo->Log.Num(); ++J) {
		if (Mondo->LogT.IsValidIndex(J) && Ora - Mondo->LogT[J] <= Mondo->FinT + 0.1f &&
			Mondo->Log[J].StartsWith(Inizio)) return Mondo->Log[J];
	}
	return FString();
}

void AGolaHUD::DrawPlay(float W, float H) {
	// Il diario riusa la pausa. Uscendo si torna allo stesso punto, senza inoltrare i tasti al gioco.
	if (GM->MenuKind == 3) {
		const float MzScalaPrima = S;
		S = FMath::Min3(S, H / 570.f, W / 840.f);
		DrawRect(FLinearColor(0.012f, 0.01f, 0.012f, 0.93f), 0, 0, W, H);
		DrawGuildMenu(W, H);
		S = MzScalaPrima;
		if (GM->MenuKind == 0 && !bPauseOpen && GM->bPaused) GM->TogglePause();
		return;
	}
	if (GM->MenuKind == 0 && !bControls && !bDebugOpen && !P->bSkillsOpen && !GM->InDialogue()
		&& !GM->QteAttivo() && GM->CutLine < 0 && (!bPauseOpen || !bOptions)
		&& (JP({ EKeys::L }) || (bPauseOpen && JP({ EKeys::Gamepad_FaceButton_Top })))) {
		DiaryTab = AGolaGameMode::bLoreOn ? 0 : 1;
		GM->OpenMenu(3);
		if (!GM->bPaused) GM->TogglePause();
		return;
	}
	// pausa (funziona anche a gioco fermo)
	if (!bPauseOpen && !GM->InDialogue() && !P->bSkillsOpen && GM->MenuKind == 0 && !bDebugOpen && JP({ EKeys::Escape, EKeys::Gamepad_Special_Right })) { bPauseOpen = true; PauseSel = 0; bOptions = false; if (!GM->bPaused) GM->TogglePause(); return; }
	if (!bPauseOpen && JP({ EKeys::F1 })) bControls = !bControls;
	if (JP({ EKeys::F1, EKeys::F2, EKeys::F4, EKeys::F5 })) PC->ConsoleCommand(TEXT("viewmode lit"));   /* (19 nov) nel gioco avviato dall'editor F1-F5 restano i tasti di debug del motore (fil di ferro, senza luci...): la vista torna subito normale */
	if (bControls && !bPauseOpen && (Back() || JP({ EKeys::Gamepad_Special_Left }))) bControls = false;
	if (P->bSkillsOpen && Back()) P->SkillsPressed();
	TickTips(RealDt);
	if (GM->MenuKind == 15 && !bPauseOpen && !bDebugOpen) { GolaVistaPersonaggio(P, PC, true, RealDt); DrawGuildMenu(W, H); return; }   /* (20 nov) PERSONAGGIO a tutto schermo: barre, obiettivo e suggerimenti sotto si sovrapponevano */
	{ /* (20 nov) menu a tutto schermo: niente barre, minimappa e suggerimenti sotto; scala che entra nello schermo (a 900 px i pannelli uscivano di sopra e di sotto) */
	  const bool bPieno = (GM->MenuKind == 10 || GM->MenuKind == 13 || GM->MenuKind == 14 || GM->MenuKind == 16 || P->bSkillsOpen) && !bPauseOpen && !bDebugOpen && !GM->InDialogue();
	  if (bPieno) { GolaVistaPersonaggio(P, PC, false, RealDt); if (GM->MenuKind != 13) DrawRect(FLinearColor(0.012f, 0.01f, 0.012f, 0.93f), 0, 0, W, H);
		const float MzS0 = S; S = FMath::Min(S, H / 790.f); if (P->bSkillsOpen) DrawSkills(W, H); else DrawGuildMenu(W, H); S = MzS0; return; } }

	const bool bMzScena = GM->FinFase == 3 || GM->FinFase == 5 || (GM->FinFase == 4 && GM->InDialogue());
	if (GM->FinFase == 3 && GM->FinPasso != 8 && !GM->InDialogue() && !bPauseOpen && !GM->bPaused &&
		!bControls && !bDebugOpen && GM->MenuKind == 0 && !P->bSkillsOpen && P->HP > 0.f) {
		// Fascia sotto il volto. Il comando resta fermo anche quando la battuta va a capo.
		TGuardValue<float> MzScalaVarn(S, FMath::Min3(FMath::Max(S, H / 645.f), W / 970.f, H / 590.f));
		const float MzL = FMath::Min(W * 0.84f, 880 * S), MzX = (W - MzL) * 0.5f;
		const FString MzVoce = GolaHudVoceVarn(GM, GetWorld()->GetTimeSeconds());
		const auto MzRighe = GolaHudRighe(*this, MzVoce, FS(), 1.22f * S, MzL - 40 * S);
		bool bMzGesto = false;
		if (GM->QteAttivo() && !GolaHudNinnaAlFondo(GM))
			bMzGesto = GM->QteKind <= 2 && GM->QteOk >= 0 && GM->QteOk < GM->QteN && GM->QteT > 0.f && GM->QteMax > 0.f;
		const float MzAlto = (18 + 24 * MzRighe.Num() + (bMzGesto ? 56 : 0)) * S;
		const float MzY = H - 16 * S - MzAlto;
		if (bMzGesto || MzRighe.Num()) {
			Box(MzX, MzY, MzL, MzAlto, FLinearColor(0.012f, 0.014f, 0.017f, 0.92f), CEdge);
			for (int32 MzJ = 0; MzJ < MzRighe.Num(); ++MzJ)
				Txt(MzRighe[MzJ], W * 0.5f, MzY + (9 + MzJ * 24) * S, FS(), 1.22f, CText, 1);
		}
		if (bMzGesto) {
			const TCHAR* MzPad[] = { TEXT("ATTACCA!  [RT]"), TEXT("SCHIVA!  [B]"), TEXT("AFFERRA!  [A]") };
			const float MzFr = FMath::Clamp(GM->QteT / GM->QteMax, 0.f, 1.f);
			const float MzComandoY = H - 76 * S;
			Txt(P->bPad ? MzPad[GM->QteKind] : AGolaGameMode::QteTesto(GM->QteKind),
				MzX + 20 * S, MzComandoY, FM(), 1.35f, CGold);
			Txt(FString::Printf(TEXT("%d / %d     %.1f s"), GM->QteOk, GM->QteN, FMath::CeilToInt(GM->QteT * 10.f) / 10.),
				MzX + MzL - 20 * S, MzComandoY + 3 * S, FS(), 1.2f, FLinearColor::White, 2);
			DrawRect(FLinearColor(0.18f, 0.16f, 0.13f), MzX + 20 * S, H - 40 * S, MzL - 40 * S, 10 * S);
			DrawRect(MzFr < 0.25f ? FLinearColor(1.f, 0.22f, 0.09f) : CGold, MzX + 20 * S, H - 40 * S, (MzL - 40 * S) * MzFr, 10 * S);
		}
	}
	const bool bMzDuello = GolaHudDuelloAbel(GM);
	TGuardValue<float> MzScalaDuello(S, bMzDuello && !GM->InDialogue() && !bPauseOpen && GM->MenuKind == 0
		? FMath::Min3(S, W / 1080.f, H / 625.f) : S);
	// Nascondi solo il disegno ordinario. Dialoghi, pausa, menu e lettura dei comandi restano comuni.
	if (!bMzScena) {
	// vignette del Vuoto
	if (P->Vuoto >= 25) { const float A = FMath::Clamp((P->Vuoto - 25.f) / 75.f, 0.f, 0.8f); for (int i = 0; i < 8; i++) { const float T = (8 - i) / 8.f * A * 0.35f; const float B = (40 + A * 120) * S * i / 8.f; DrawRect(FLinearColor(0, 0, 0, T), 0, B, W, (40 + A * 120) * S / 8.f); DrawRect(FLinearColor(0, 0, 0, T), 0, H - B - (40 + A * 120) * S / 8.f, W, (40 + A * 120) * S / 8.f); } }
	// --- barre in alto a sinistra ---
	const float X = 22 * S, BW = 260 * S;
	const float Cap = (1.f - P->Lacer / 200.f) * (GM->Flags.Contains(TEXT("succubi_stanco")) ? 0.75f : 1.f);   // ferita del Grigiore e stanchezza del Velluto
	Bar(X, 22 * S, BW, 18 * S, P->HP / P->MaxHP, FLinearColor(0.72f, 0.1f, 0.08f), FString::Printf(TEXT("Vita  %d / %d"), (int)P->HP, (int)(P->MaxHP * Cap)), Cap);
	Bar(X, 44 * S, BW * 0.85f, 9 * S, P->Stamina / P->MaxStamina, FLinearColor(0.35f, 0.65f, 0.25f), TEXT(""));
	Txt(TEXT("Stamina"), X + BW * 0.85f + 8 * S, 41 * S, FS(), 0.85f, CDim);
	if (GM->CurrentFloor > 0) {
		Bar(X, 58 * S, BW * 0.85f, 9 * S, P->Sete / 100.f, P->Sete > 25 ? FLinearColor(0.25f, 0.5f, 0.85f) : FLinearColor(0.9f, 0.45f, 0.1f), TEXT(""));
		Txt(FString::Printf(TEXT("Sete  (acqua %d)"), P->AcquaBenedetta), X + BW * 0.85f + 8 * S, 55 * S, FS(), 0.85f, P->Sete > 25 ? CDim : FLinearColor(1.f, 0.6f, 0.2f));
		Bar(X, 72 * S, BW * 0.85f, 9 * S, P->Vuoto / 100.f, FLinearColor(0.45f, 0.15f, 0.6f), TEXT(""));
		Txt(FString::Printf(TEXT("Vuoto: %s"), *P->VuotoLevelName()), X + BW * 0.85f + 8 * S, 69 * S, FS(), 0.85f, CDim);
	}
	// (19 nov) FAME: si riempie attaccando, si spegne se scappi o resti in guardia (GolaFame.cpp)
	float MzFameY = 0.f;
	if (GM->CurrentFloor > 0) { extern float GolaFameVal(); extern float GolaFameLampo(); const float Fv = GolaFameVal(); const float Fl = GolaFameLampo();
		const FLinearColor Fc = Fv >= 75.f ? FLinearColor(0.95f, 0.15f, 0.1f) : FLinearColor(0.75f, 0.3f, 0.12f);
		Bar(X, 86 * S, BW * 0.85f, 9 * S, Fv / 100.f, Fl > 0.f ? FLinearColor(1.f, 0.85f, 0.4f) : Fc, TEXT(""));
		Txt(Fv >= 75.f ? TEXT("FAME — divora") : TEXT("Fame"), X + BW * 0.85f + 8 * S, 83 * S, FS(), 0.85f, Fv >= 75.f ? FLinearColor(1.f, 0.4f, 0.3f) : CDim);
		MzFameY = 14.f; }
	// STATI ALTERATI: una targhetta colorata per stato, con la barra che si svuota; se luce o buio ti combattono, bordo rosso che pulsa
	{ float SX = X, SY = ((GM->CurrentFloor > 0 ? 86.f : 58.f) + MzFameY + (GM->CurrentFloor > 0 ? 30.f : 0.f)) * S; const float Tw = 118.f * S, Th = 20.f * S; const float Tm = GetWorld()->GetRealTimeSeconds();
	  for (int32 i = 0; i < 6; i++) { const float V = P->Stato[i]; if (V < 1.f) continue; const FLinearColor C = AGolaCharacter::ColoreStato(i);
		const bool bNem = (i == 4 && P->LuceNemica()) || (i == 5 && P->BuioNemico()); const bool bAmico = (i == 4 && P->KarmaOra() >= 0.f) || (i == 5 && P->KarmaOra() <= 0.f);
		const float Pul = bNem ? 0.5f + 0.5f * FMath::Sin(Tm * 9.f) : 0.f;
		DrawRect(bNem ? FLinearColor(0.9f, 0.05f, 0.05f, 0.6f + 0.4f * Pul) : FLinearColor(0, 0, 0, 0.75f), SX - 2 * S, SY - 2 * S, Tw + 4 * S, Th + 4 * S);
		DrawRect(FLinearColor(C.R * 0.25f, C.G * 0.25f, C.B * 0.25f, 0.9f), SX, SY, Tw, Th); DrawRect(FLinearColor(C.R, C.G, C.B, 0.85f), SX, SY + Th - 4 * S, Tw * V / 100.f, 4 * S);
		FString L = AGolaCharacter::NomeStato(i); if (i == 2 && P->GeloBloccoT > 0.f) L = TEXT("CONGELATO"); if (i == 3 && P->ParalisiT > 0.f) L = TEXT("PARALIZZATO"); if (i >= 4) L += bAmico ? TEXT(" +") : TEXT(" −");
		Txt(L, SX + 6 * S, SY + 2 * S, FS(), 0.8f, FLinearColor(FMath::Min(1.f, C.R + 0.3f), FMath::Min(1.f, C.G + 0.3f), FMath::Min(1.f, C.B + 0.3f)));
		SX += Tw + 8 * S; if (SX > X + (bMzDuello ? 360 * S : BW * 1.9f)) { SX = X; SY += Th + 8 * S; } }
	  if (GM->Flags.Contains(TEXT("succubi_stanco"))) Txt(TEXT("Stanchezza del peccato: vita massima -25%"), X, SY + Th + 6 * S, FS(), 0.8f, FLinearColor(0.95f, 0.4f, 0.6f));
	  // bordo dello schermo del colore dello stato più forte; quando soffri, pulsa
	  int32 Top = -1; float TV = 15.f; for (int32 i = 0; i < 6; i++) if (P->Stato[i] > TV) { TV = P->Stato[i]; Top = i; }
	  if (Top >= 0) { const FLinearColor C = AGolaCharacter::ColoreStato(Top); const bool bSof = P->LuceNemica() || P->BuioNemico(); const float A0 = FMath::Clamp(TV / 100.f, 0.f, 1.f) * (bSof ? 0.35f + 0.2f * FMath::Sin(Tm * 7.f) : 0.22f);
		for (int i = 0; i < 6; i++) { const float T = (6 - i) / 6.f * A0; const float B = 70 * S * i / 6.f; DrawRect(FLinearColor(C.R, C.G, C.B, T * 0.5f), 0, B, W, 12 * S); DrawRect(FLinearColor(C.R, C.G, C.B, T * 0.5f), 0, H - B - 12 * S, W, 12 * S); DrawRect(FLinearColor(C.R, C.G, C.B, T * 0.5f), B, 0, 12 * S, H); DrawRect(FLinearColor(C.R, C.G, C.B, T * 0.5f), W - B - 12 * S, 0, 12 * S, H); } } }
	if (bMzDuello) {
		FString MzRisorse = FString::Printf(TEXT("Erbe %d"), P->Potions);
		if (P->Cls == EGolaClass::Pistolero) MzRisorse += FString::Printf(TEXT("   ·   colpi %d/%d%s"), P->Ammo, P->MaxAmmo, P->ReloadT > 0 ? TEXT(" (ricarica)") : TEXT(""));
		Txt(MzRisorse, X, 101 * S, FS(), 0.95f, CText);
	} else Txt(FString::Printf(TEXT("Livello %d   ·   rango %s   ·   %s   ·   erbe %d   ·   monete %d%s"), P->Level, *AGolaGameMode::RankName((int32)P->Rank), *(P->ArmaInMano() ? P->ArmaInMano()->Def : P->Weapon.Name), P->Potions, P->Monete, P->Cls == EGolaClass::Pistolero ? *FString::Printf(TEXT("   ·   colpi %d/%d%s"), P->Ammo, P->MaxAmmo, P->ReloadT > 0 ? TEXT(" (ricarica)") : TEXT("")) : TEXT("")), X, (GM->CurrentFloor > 0 ? 101 : 60) * S, FS(), 0.95f, CText);   /* (28 nov) sotto la barra della Fame (a 88 ci finiva sopra) */
	{ FString Doni; if (P->LacerLevel() >= 2) Doni += FString::Printf(TEXT("%s Passo Grigio %s   "), *K(TEXT("dono1")), P->DonoCd1 > 0 ? *FString::Printf(TEXT("%.0fs"), P->DonoCd1) : TEXT("pronto")); if (P->LacerLevel() >= 3) Doni += FString::Printf(TEXT("%s Mano di Cenere %s   "), *K(TEXT("dono2")), P->DonoCd2 > 0 ? *FString::Printf(TEXT("%.0fs"), P->DonoCd2) : TEXT("pronto")); if (P->LacerLevel() >= 5) Doni += FString::Printf(TEXT("%s Ultima Forma %s"), *K(TEXT("dono3")), P->DonoCd3 > 0 ? *FString::Printf(TEXT("%.0fs"), P->DonoCd3) : TEXT("pronto"));
	  if (!Doni.IsEmpty()) Txt(Doni, X, (GM->CurrentFloor > 0 ? 116 : 76) * S, FS(),
		bMzDuello ? 0.9f * FMath::Min(1.f, W * 0.45f / FMath::Max(1.f, TxtW(Doni, FS(), 0.9f))) : 0.9f, FLinearColor(0.75f, 0.7f, 0.8f)); }
	if (!GM->InDialogue() && !P->bSkillsOpen) DrawObjective(W, H);

	// Numeri dei danni
	{ const float Tn = GetWorld()->GetTimeSeconds(); for (int i = P->Pops.Num() - 1; i >= 0; i--) { const AGolaCharacter::FPop& Pp = P->Pops[i]; const float Age = Tn - Pp.T; if (Age > 1.1f || Age < 0.f) { P->Pops.RemoveAt(i); continue; }
		const FVector Sc = Canvas->Project(Pp.Loc + FVector(0, 0, Age * 90.f)); if (Sc.Z <= 0.f) continue; const float A = FMath::Clamp(1.3f - Age * 1.2f, 0.f, 1.f);
		if (Pp.bCoin) { Txt(FString::Printf(TEXT("+%.0f monete"), Pp.Amount), Sc.X, Sc.Y, FM(), 1.0f, FLinearColor(1.f, 0.82f, 0.25f, A), 1); continue; }
		FLinearColor Cc = Pp.bOnPlayer ? FLinearColor(1.f, 0.25f, 0.2f) : Pp.Elem >= 0 ? FGolaGear::ElemColore(Pp.Elem) : FLinearColor(1.f, 0.92f, 0.6f); Cc.A = A;   // colore dell'elemento principale
		Txt(Pp.bCrit ? FString::Printf(TEXT("%.0f!"), Pp.Amount) : FString::Printf(TEXT("%.0f"), Pp.Amount), Sc.X, Sc.Y, Pp.bCrit ? FL() : FM(), Pp.bOnPlayer ? 1.1f : Pp.bCrit ? 0.9f : 1.25f, Cc, 1); } }
	// barra del boss
	if ((!bMzDuello || !GM->InDialogue()) && !GM->BossBarName.IsEmpty()) { Txt(GM->BossBarName, W * 0.5f, H - 86 * S, FM(), 1.1f, CText, 1); Bar(W * 0.5f - 280 * S, H - 60 * S, 560 * S, 14 * S, GM->BossBarPct, FLinearColor(0.62f, 0.06f, 0.05f), TEXT(""));
	  if (GM->ActiveBoss) { extern float GolaPosturaFrazione(AGolaFoe* F); extern bool GolaPosturaRotta(AGolaFoe* F); const float MzPo = GolaPosturaRotta(GM->ActiveBoss) ? 1.f : GolaPosturaFrazione(GM->ActiveBoss);   /* (18 nov) la postura del padrone */
		if (MzPo > 0.01f) { const float MzW = 560 * S * MzPo; DrawRect(FLinearColor(0, 0, 0, 0.6f), W * 0.5f - 280 * S - 1, H - 42 * S - 1, 560 * S + 2, 6 * S + 2); DrawRect(GolaPosturaRotta(GM->ActiveBoss) ? FLinearColor::White : FMath::Lerp(FLinearColor(1.f, 0.75f, 0.2f), FLinearColor(1.f, 0.15f, 0.05f), MzPo * MzPo), W * 0.5f - MzW * 0.5f, H - 42 * S, MzW, 6 * S); }
		if (GolaPosturaRotta(GM->ActiveBoss)) Txt(TEXT("POSTURA ROTTA — ESECUZIONE"), W * 0.5f, H - 120 * S, FM(), 1.1f, FLinearColor(1.f, 0.85f, 0.3f), 1); } }

	// titolo del luogo
	const bool bMzFotoPresa = GolaHudFotoPresa();
	if (!bMzDuello && !bMzFotoPresa && GM->AreaT > 0.f) { const float A = FMath::Clamp(FMath::Min(GM->AreaT, 5.f - GM->AreaT) * 1.2f, 0.f, 1.f);
		Txt(GM->AreaTitle, W * 0.5f, H * 0.2f, FL(), 1.5f, FLinearColor(CGold.R, CGold.G, CGold.B, A), 1);
		DrawRect(FLinearColor(CGold.R, CGold.G, CGold.B, A * 0.6f), W * 0.5f - 120 * S, H * 0.2f + 64 * S, 240 * S, 1);
        float MzSottoY = H * .2f + 72 * S;
        for (const FString& MzTestoArea : GolaHudRighe(*this, GM->AreaSub, FM(), 1.05f * S, W * .76f))
        {
            Txt(MzTestoArea, W * .5f, MzSottoY, FM(), 1.05f, FLinearColor(CText.R, CText.G, CText.B, A), 1);
            MzSottoY += 28 * S;
        }
    }

	// minimappa: nei piani è ROTONDA e ruota con la visuale (riferimenti di Brendon in Eredità\Riferimenti_minimappa); la vecchia quadrata è in Git
	if (!bMzDuello && !GolaHudNinnaAlFondo(GM) && GM->CurrentFloor > 0 && GM->Seen.Num() == GM->MapN * GM->MapN) DrawMinimappaRotonda(W, H);

	// ora del giorno e stato (in basso a destra, piccolo)
	if (!bMzDuello) Txt(FString::Printf(TEXT("Giorno %d   %02d:%02d%s"), GM->World.Day, (int)GM->World.Hour, (int)(FMath::Fmod(GM->World.Hour, 1.f) * 60), GM->World.Wanted > 0 ? *FString::Printf(TEXT("   ·   RICERCATO (taglia %.0f)"), GM->World.Taglia) : TEXT("")), W - 20 * S, H - 26 * S, FS(), 0.9f, GM->World.Wanted > 0 ? FLinearColor(1.f, 0.35f, 0.25f) : CDim, 2);
	if (GM->bInPrison) Txt(FString::Printf(TEXT("IN CELLA — %.0f s"), GM->World.PrisonT), W * 0.5f, H * 0.42f, FM(), 1.4f, FLinearColor(0.9f, 0.5f, 0.3f), 1);
	TArray<FBox2D, TInlineAllocator<20>> MzOccupati;
	// Abel: una colonna a destra, dal racconto più vecchio alla battuta attuale.
	// Le righe di combattimento hanno precedenza sullo storico. Il registro e i timer restano del gioco.
	if (bMzDuello && !GM->InDialogue()) {
		const float MzLarg = W * 0.46f, MzSX = W - MzLarg - 32 * S;
		const float MzOra = GetWorld()->GetTimeSeconds();
		float MzAltezza = 16 * S;
		struct FBloccoAbel { TArray<FString> Righe; FLinearColor Tinta; float Scala; float Passo; };
		TArray<FBloccoAbel, TInlineAllocator<8>> MzBlocchi;
		int32 MzPrimaArea = 0;
		auto MzBlocco = [&](const FString& Testo, FLinearColor Tinta, float Scala, bool bStorico = false) {
			if (Testo.IsEmpty() || Tinta.A <= 0.f) return;
			auto MzRigheAbel = GolaHudRighe(*this, Testo, FS(), Scala * S, MzLarg);
			float MzTW = 0.f, MzTH = 0.f;
			GetTextSize(TEXT("Àgj"), MzTW, MzTH, FS(), Scala * S);
			const float MzPassoAbel = FMath::Max(20 * Scala * S, MzTH + 2.f);
			const float MzCosto = MzPassoAbel * MzRigheAbel.Num() + 5 * S;
			if (bStorico && MzAltezza + MzCosto > H * 0.45f) return;
			FBloccoAbel MzBloccoNuovo{MoveTemp(MzRigheAbel), Tinta, Scala, MzPassoAbel};
			if (bStorico) MzBlocchi.Insert(MoveTemp(MzBloccoNuovo), MzPrimaArea++);
			else MzBlocchi.Add(MoveTemp(MzBloccoNuovo));
			MzAltezza += MzCosto;
		};
		// In ordine inverso: prima si prenota il posto delle voci che non si possono perdere.
		if ((GM->FinFase != 4 || GM->FinPasso == 2) && GM->ShoutT > 0.f) MzBlocco(GM->ShoutMsg, FLinearColor(.8f,.8f,.9f,FMath::Min(1.f, GM->ShoutT)), 1.f);
		if ((GM->FinFase != 4 || GM->FinPasso == 2) && P->LastMsgT > 0.f) MzBlocco(P->LastMsg, FLinearColor(1.f,.82f,.45f,FMath::Min(1.f, P->LastMsgT)), 1.05f);
		if (GM->WorldMsgT > 0.f) MzBlocco(GM->WorldMsg, FLinearColor(1.f,.95f,.85f,FMath::Min(1.f, GM->WorldMsgT)), 1.15f);
		MzPrimaArea = MzBlocchi.Num();
		const float MzAreaA = FMath::Clamp(FMath::Min(GM->AreaT, 5.f - GM->AreaT) * 1.2f, 0.f, 1.f);
		if (MzAreaA > 0.f && (GM->FinFase != 4 || (GM->FinPasso == 0 && GM->FinSquarci < 3))) {
			MzBlocco(GM->AreaSub, FLinearColor(CText.R,CText.G,CText.B,MzAreaA), 1.f);
			MzBlocco(GM->AreaTitle, FLinearColor(CGold.R,CGold.G,CGold.B,MzAreaA), 1.2f);
		}
		int32 MzMostrati = 0;
		for (int32 MzJ = 0; GM->FinFase != 4 && MzJ < GM->Log.Num() && MzMostrati < 3; ++MzJ) {
			if (!GM->LogT.IsValidIndex(MzJ)) continue;
			const float MzEta = MzOra - GM->LogT[MzJ];
			if (MzEta >= 7.f || (GM->FinPasso == 0 && MzEta > GM->FinT + 0.1f)) continue;
			if (GM->WorldMsgT > 0.f && GM->Log[MzJ] == GM->WorldMsg) continue;
			MzBlocco(GM->Log[MzJ], FLinearColor(.85f,.83f,.78f,FMath::Min(1.f, 7.f - MzEta)), 1.05f, true);
			++MzMostrati;
		}
		if (MzBlocchi.Num()) {
			float MzSY = 24 * S;
			const float MzX0 = MzSX - 12 * S;
			MzOccupati.Emplace(FVector2D(MzX0, 14 * S), FVector2D(W - 20 * S, 14 * S + MzAltezza));
			Box(MzX0, 14 * S, MzLarg + 24 * S, MzAltezza, CPanel, CEdge);
			for (int32 MzJ = MzBlocchi.Num() - 1; MzJ >= 0; --MzJ) {
				const FBloccoAbel& MzB = MzBlocchi[MzJ];
				for (const FString& MzRigaAbel : MzB.Righe) {
					Txt(MzRigaAbel, MzSX, MzSY, FS(), MzB.Scala, MzB.Tinta);
					MzSY += MzB.Passo;
				}
				MzSY += 5 * S;
			}
		}
	}
	// Registro sotto la minimappa. Lascia libero il comando d'interazione anche prima che appaia.
	else if (!bMzDuello) {
		const float Tn = GetWorld()->GetTimeSeconds(), LX = W - 20 * S;
		float LY = GM->CurrentFloor > 0 ? 2 * GolaHudRaggioMappa(H, S) + 84 * S : (GM->InInterior() ? 24 : 222) * S;
		// Area, atto su due righe e salvataggio. Se lo spazio si riduce, conserva gli avvisi interi.
		const float MzFondoRegistro = H * 0.66f - 3 * S;
		const float MzPasso = FMath::Clamp((MzFondoRegistro - LY) / 4.f, 16 * S, 19 * S);
		const float MzScala = 0.95f * MzPasso / (19 * S);
		int32 Shown = 0;
		for (int32 i = 0; i < GM->Log.Num() && Shown < 3; ++i) {
			const float Age = GM->LogT.IsValidIndex(i) ? Tn - GM->LogT[i] : 99.f;
			if (Age > 7.f) continue;
			if (GM->WorldMsgT > 0.f && !GM->InDialogue() && GM->Log[i] == GM->WorldMsg) {
				extern int32 GolaArenaFase();
				if (GolaArenaFase() < 2) continue;
			}
			const auto MzRighe = GolaHudRighe(*this, GM->Log[i], FS(), MzScala * S, W * 0.4f);
			if (MzRighe.IsEmpty() || LY + MzRighe.Num() * MzPasso > MzFondoRegistro + 0.01f) continue;
			const float A = FMath::Clamp(7.f - Age, 0.f, 1.f);
			for (const FString& MzRiga : MzRighe) {
				MzOccupati.Emplace(FVector2D(LX - TxtW(MzRiga, FS(), MzScala), LY), FVector2D(LX, LY + MzPasso));
				Txt(MzRiga, LX, LY, FS(), MzScala, FLinearColor(0.85f, 0.83f, 0.78f, A), 2);
				LY += MzPasso;
			}
			++Shown;
		}
	}

	// prompt d'interazione (stabile: sempre lo stesso finché resti vicino)
	if (!GM->InDialogue() && !P->bSkillsOpen && !bPauseOpen) {
		FString Pr;
		if (GM->FinFase == 4) {
			if (GM->FinPasso == 0 && P->HP > 0.f && !GM->bPaused && GM->MenuKind == 0 &&
				!GM->Flags.Contains(TEXT("fin_bevi")) && !GM->Flags.Contains(TEXT("fin_brucia"))) {
				const FInteractable* MzI = GM->FocusInteractable(P);
				if (MzI && IsValid(MzI->Actor) && !MzI->Actor->IsHidden() &&
					((GM->FinSquarci < 3 && MzI->Kind == TEXT("fin_squarcia")) ||
					 (GM->FinSquarci == 3 && MzI->Kind == TEXT("fin_fuoco"))))
					Pr = FString::Printf(TEXT("%s  %s"), *K(TEXT("usa")), *MzI->Label);
			}
		} else if (AGolaChest* Ch = P->NearChest()) Pr = Ch->bBig ? FString::Printf(TEXT("%s apri la cassa    %s calciala    %s colpiscila"), *K(TEXT("usa")), *K(TEXT("schiva")), *K(TEXT("attacca"))) : FString::Printf(TEXT("%s apri il forziere"), *K(TEXT("usa")));
		else if (FInteractable* I = GM->FocusInteractable(P)) {
			if (I->Kind == TEXT("ninna:ceri")) {
				// Il testo inciso rimane sul cartello finché è a fuoco, indipendentemente dai messaggi a tempo.
				FString MzCartello, MzNome, MzIncisione;
				if (!bMzFotoPresa && I->Label.Split(TEXT("\n"), &MzCartello, &MzIncisione) && MzCartello.Split(TEXT(" — "), &MzNome, nullptr)) {
					const FString MzTitolo = FString::Printf(TEXT("%s  %s"), *K(TEXT("usa")), *MzNome);
					const float MzLimite = FMath::Min(600 * S, W * 0.58f - 40 * S);
					const auto MzRighe = GolaHudRighe(*this, MzIncisione, FS(), 1.15f * S, MzLimite);
					const float MzL = MzLimite + 40 * S, MzH = (42 + MzRighe.Num() * 23) * S;
					const float MzX = (W - MzL) * 0.5f, MzY = FMath::Min(H * 0.66f + 34 * S, H * 0.715f - 12 * S) - MzH;
					MzOccupati.Emplace(FVector2D(MzX, MzY), FVector2D(MzX + MzL, MzY + MzH));
					Box(MzX, MzY, MzL, MzH, CPanel, CEdge);
					Txt(MzTitolo, W * 0.5f, MzY + 7 * S, FM(), 1.f, CGold, 1);
					for (int32 MzI = 0; MzI < MzRighe.Num(); ++MzI)
						Txt(MzRighe[MzI], W * 0.5f, MzY + (32 + MzI * 23) * S, FS(), 1.15f, CText, 1);
				}
			} else Pr = FString::Printf(TEXT("%s  %s"), *K(TEXT("usa")), *I->Label);
		}
		if (!bMzFotoPresa && !Pr.IsEmpty()) { const float TW = TxtW(Pr, FM(), 1.f) + 40 * S;
			const float MzPrX = GM->FinFase == 4 ? 18 * S + TW * 0.5f : W * 0.5f;
			const float MzPrY = GM->FinFase == 4 ? H - 275 * S : H * 0.66f;
			MzOccupati.Emplace(FVector2D(MzPrX - TW * 0.5f, MzPrY), FVector2D(MzPrX + TW * 0.5f, MzPrY + 34 * S));
			Box(MzPrX - TW * 0.5f, MzPrY, TW, 34 * S, FLinearColor(0, 0, 0, 0.6f), CEdge);
			Txt(Pr, MzPrX, MzPrY + 7 * S, FM(), 1.f, FLinearColor::White, 1); }
	}
	// Una sola verifica per corpo, condivisa da segno, nome, vita, postura e aggancio.
	if (!bPauseOpen && !bDebugOpen && !GM->InDialogue() && GM->MenuKind == 0 &&
		(GM->CurrentFloor > 0 || P->LockTarget.IsValid())) {
		extern float GolaPosturaFrazione(AGolaFoe* F);
		extern bool GolaPosturaRotta(AGolaFoe* F);
		FVector MzCamera;
		FRotator MzVista;
		PC->GetPlayerViewPoint(MzCamera, MzVista);
		TArray<FGolaHudMostro, TInlineAllocator<24>> MzLista;
		GolaHudCandidati(Canvas, P, MzCamera, W, H, GM->CurrentFloor > 0, MzLista);
		// Riserva gli angoli dell'HUD e lo spazio dei sottotitoli. Nessun dato resta tra due fotogrammi.
		int32 MzStati = 0;
		for (int32 MzI = 0; MzI < 6; ++MzI) if (P->Stato[MzI] >= 1.f) ++MzStati;
		const float MzFineObiettivo = (230 + 28 * ((MzStati + 2) / 3) + 17 * GM->Quests.Num()) * S;
		MzOccupati.Emplace(FVector2D(0, 0), FVector2D(W * 0.4f + 52 * S, MzFineObiettivo));
		MzOccupati.Emplace(FVector2D(W - 232 * S, 0), FVector2D(W, 266 * S));
		MzOccupati.Emplace(FVector2D(0, H - 211 * S), FVector2D(245 * S, H));
		const float MzLimiteY = H * 0.70f;
		TArray<FVector2D, TInlineAllocator<8>> MzCentri;
		int32 MzRaggi = 0;
		for (const FGolaHudMostro& MzC : MzLista) {
			if (MzRaggi >= 12 || MzCentri.Num() >= 8) break;
			// Corpi allineati: quello già visibile davanti ha precedenza su quello dietro.
			const FVector2D MzCentro(MzC.Schermo.X, MzC.Schermo.Y);
			if (MzCentri.ContainsByPredicate([&](const FVector2D& MzAltro) {
				return (MzAltro - MzCentro).SizeSquared() < FMath::Square(16 * S);
			})) continue;
			AGolaFoe* MzF = MzC.Nemico;
			FCollisionQueryParams MzQuery(SCENE_QUERY_STAT(GolaHudMostri), false, P);
			MzQuery.AddIgnoredActor(MzF);
			++MzRaggi;
			if (GetWorld()->LineTraceTestByChannel(MzCamera, MzC.Punto, ECC_Visibility, MzQuery)) continue;

			const float MzCX = static_cast<float>(MzC.Schermo.X), MzCY = static_cast<float>(MzC.Schermo.Y);
			if (MzC.Agganciato) {
				const float MzR = 14 * S;
				const FBox2D MzMirino(FVector2D(MzCX - MzR, MzCY - MzR), FVector2D(MzCX + MzR, MzCY + MzR));
				if (!MzOccupati.ContainsByPredicate([&](const FBox2D& MzZona) { return MzZona.Intersect(MzMirino); })) {
					DrawRect(CGold, MzCX - MzR, MzCY - 1, 2 * MzR, 2);
					DrawRect(CGold, MzCX - 1, MzCY - MzR, 2, 2 * MzR);
					MzOccupati.Add(MzMirino);
				}
			}
			if (!MzC.Barra && !MzC.Segno) continue;
			const bool bMzRotta = MzC.Barra && GolaPosturaRotta(MzF);
			const float MzPostura = bMzRotta ? 1.f : MzC.Barra ? GolaPosturaFrazione(MzF) : 0.f;
			const float MzBarW = 70 * S;
			const float MzBarH = !MzC.Barra ? 0.f : (MzPostura > 0.02f ? 14 : 8) * S;
			const float MzNomeW = MzC.Nome ? TxtW(MzF->Def.Name, FS(), 0.85f) : 0.f;
			const float MzSegnoW = MzC.Segno ? 18 * S : 0.f;
			const float MzRigaH = (MzC.Segno ? 23 : MzC.Nome ? 18 : 0) * S;
			const float MzEsecH = bMzRotta ? 21 * S : 0.f;
			const float MzEsecW = bMzRotta ? TxtW(TEXT("ESECUZIONE"), FM(), 1.f) : 0.f;
			const float MzMezza = 0.5f * FMath::Max3(MzC.Barra ? MzBarW : 0.f, MzNomeW + MzSegnoW, MzEsecW) + 4 * S;
			const float MzAltezza = MzEsecH + MzRigaH + MzBarH + 8 * S;
			if (2 * MzMezza >= W || MzAltezza >= MzLimiteY) continue;
			const float MzSopra = MzF->bRigged ? MzF->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() * 1.15f
				: static_cast<float>(MzF->Body->Bounds.BoxExtent.Z) + 6.f;
			const FVector MzTesta = Canvas->Project(MzC.Punto + FVector(0, 0, MzSopra));
			const float MzAncora = MzTesta.Z > 0 ? FMath::Min(MzCY, static_cast<float>(MzTesta.Y)) : MzCY;
			const float MzFine = FMath::Min(MzAncora, MzCY - (MzC.Agganciato ? 18 : 4) * S);
			const float MzX = FMath::Clamp(MzCX, MzMezza, W - MzMezza);
			// Prova vicino alla testa, appena più in basso se sfiora un pannello, poi sopra il gruppo.
			// In primo piano, se la testa è fuori campo, usa lo spazio sotto il punto visibile.
			const float MzBase = FMath::Max(0.f, MzFine - MzAltezza);
			const float MzQuote[] = { MzBase, MzBase + 10 * S,
				MzFine < MzAltezza ? MzCY + 18 * S : MzBase - MzAltezza - 2 * S };
			for (float MzY : MzQuote) {
				if (MzY < 0.f || MzY + MzAltezza > MzLimiteY) continue;
				const FBox2D MzBox(FVector2D(MzX - MzMezza, MzY), FVector2D(MzX + MzMezza, MzY + MzAltezza));
				if (MzOccupati.ContainsByPredicate([&](const FBox2D& MzAltro) { return MzAltro.Intersect(MzBox); })) continue;
				MzOccupati.Add(MzBox);
				MzCentri.Add(MzCentro);
				const float MzTestoY = MzY + 4 * S + MzEsecH;
				if (bMzRotta && FMath::Fmod(GetWorld()->GetTimeSeconds(), 0.5f) < 0.33f)
					Txt(TEXT("ESECUZIONE"), MzX, MzY + 4 * S, FM(), 1.f, CGold, 1);
				if (MzC.Segno) Txt(MzC.Segno, MzX - MzNomeW * 0.5f, MzTestoY, FM(), 1.15f,
					MzF->Aware == EGolaAware::Allerta ? FLinearColor(1.f, 0.2f, 0.1f) : FLinearColor(1.f, 0.85f, 0.2f), 1);
				if (MzC.Nome) Txt(MzF->Def.Name, MzX + MzSegnoW * 0.5f, MzTestoY + (MzC.Segno ? 3 * S : 0.f), FS(), 0.85f, CText, 1);
				if (MzC.Barra) {
					const float MzBarX = MzX - MzBarW * 0.5f, MzBarY = MzTestoY + MzRigaH;
					DrawRect(FLinearColor(0, 0, 0, 0.65f), MzBarX - 1, MzBarY - 1, MzBarW + 2, MzBarH + 2);
					DrawRect(FLinearColor(0.75f, 0.12f, 0.08f), MzBarX, MzBarY, MzBarW * FMath::Clamp(MzF->HP / MzF->MaxHP, 0.f, 1.f), 7 * S);
					if (MzPostura > 0.02f) DrawRect(bMzRotta ? FLinearColor::White : CGold, MzBarX, MzBarY + 9 * S, MzBarW * MzPostura, 4 * S);
				}
				break;
			}
		}
	}

	// messaggi: sottotitolo in basso al centro
	if (!bMzDuello) {
		if (!bMzFotoPresa) { float Y = (!GM->BossBarName.IsEmpty() || P->LockTarget.IsValid()) ? H * 0.715f : H * 0.76f;   /* (1 dic) con la barra del nemico in basso i messaggi salgono: si sovrapponevano al suo nome */
		  extern int32 GolaArenaFase(); const bool bMzArena = GolaArenaFase() >= 2;
		  if (GM->WorldMsgT > 0 && !GM->InDialogue() && !bMzArena) { const float A = FMath::Clamp(GM->WorldMsgT, 0.f, 1.f); const float WW = FMath::Min(W * 0.5f, TxtW(GM->WorldMsg, FM(), 1.f) + 40 * S);
			DrawRect(FLinearColor(0, 0, 0, 0.5f * A), W * 0.5f - WW * 0.5f, Y - 6 * S, WW, 34 * S); const float MzHw = Wrap(GM->WorldMsg, W * 0.5f, Y, W * 0.48f, FM(), 1.f, FLinearColor(1.f, 0.95f, 0.85f, A), 24 * S, 1); Y += FMath::Max(40 * S, MzHw + 16 * S); }
		  if (!P->LastMsg.IsEmpty() && !GM->InDialogue()) { const float A = FMath::Clamp(P->LastMsgT, 0.f, 1.f); const float MzHm = Wrap(P->LastMsg, W * 0.5f, Y, W * 0.6f, FS(), 1.15f, FLinearColor(1.f, 0.82f, 0.45f, A), 20 * S, 1); Y += FMath::Max(26 * S, MzHm + 6 * S); }   /* (29 nov) su due righe si sovrapponeva alla battuta sotto */
		  if (GM->ShoutT > 0 && !GM->InDialogue()) Txt(GM->ShoutMsg, W * 0.5f, Y, FS(), 1.05f, FLinearColor(0.72f, 0.72f, 0.8f, FMath::Clamp(GM->ShoutT, 0.f, 1.f)), 1); }
	}
	// suggerimento
	if (!bMzDuello && !GolaHudNinnaAlFondo(GM) && !TipCur.IsEmpty() && !GM->InDialogue()) { const float A = FMath::Clamp(FMath::Min(TipT, 7.f - TipT) * 2.f, 0.f, 1.f); const float MzMax = W * 0.34f; const bool bMz2 = TxtW(TipCur, FS(), 1.1f) > MzMax;   /* (29 nov) i suggerimenti lunghi andavano a capo: arrivavano al centro e coprivano i messaggi */
		const float TW = bMz2 ? MzMax + 50 * S : TxtW(TipCur, FS(), 1.1f) + 50 * S, TH = bMz2 ? 62 * S : 40 * S, TY = H - 70 * S - TH;
		DrawRect(FLinearColor(0.05f, 0.04f, 0.02f, 0.75f * A), 22 * S, TY, TW, TH); DrawRect(FLinearColor(CGold.R, CGold.G, CGold.B, A), 22 * S, TY, 3 * S, TH);
		Txt(TEXT("SUGGERIMENTO"), 34 * S, TY + 4 * S, FS(), 0.8f, FLinearColor(CGold.R, CGold.G, CGold.B, A)); Wrap(TipCur, 34 * S, TY + 18 * S, MzMax, FS(), 1.1f, FLinearColor(1, 1, 1, A), 20 * S, 0); }
	Txt(FString::Printf(TEXT("%s comandi"), *K(TEXT("comandi"))), 22 * S, H - 26 * S, FS(), 0.9f, FLinearColor(0.5f, 0.5f, 0.5f));
	if (P->Familiar) Txt(P->Familiar->Describe(), 22 * S, H - 44 * S, FS(), 0.9f, FLinearColor(0.75f, 0.85f, 0.75f));
	// mirino in prima persona
	if (P->bFirstPerson) { DrawRect(FLinearColor::White, W / 2 - 1, H / 2 - 6, 2, 12); DrawRect(FLinearColor::White, W / 2 - 6, H / 2 - 1, 12, 2); }
	} // fine del disegno ordinario
	if (P->DeathFx > 0.f) { const float T = 4.f - P->DeathFx; const float A = FMath::Clamp(T < 3.f ? T * 1.5f : (4.f - T), 0.f, 1.f);
		DrawRect(FLinearColor(0.02f, 0.f, 0.f, 0.85f * A), 0, 0, W, H);
		Txt(TEXT("SEI CADUTO"), W * 0.5f, H * 0.38f, FL(), 2.2f, FLinearColor(0.75f, 0.08f, 0.06f, A), 1);
		Txt(FString::Printf(TEXT("Il Grigiore ti rimette in piedi. Ne porti il segno: %.0f%%"), P->Lacer), W * 0.5f, H * 0.38f + 80 * S, FM(), 1.1f, FLinearColor(CText.R, CText.G, CText.B, A), 1); }
	if (GM->InDialogue()) DrawDialogue(W, H); else LastDlgLine.Empty();
	if (P->bSkillsOpen) DrawSkills(W, H);
	GolaVistaPersonaggio(P, PC, GM->MenuKind == 15 && !bPauseOpen, RealDt);   /* PERSONAGGIO: la camera davanti al corpo */
	if (GM->MenuKind > 0) DrawGuildMenu(W, H);
	if (bPauseOpen) { if (!GM->bPaused) bPauseOpen = false; else DrawPause(W, H); }
	if (bDebugOpen) DrawDebugMenu(W, H);
	if (!bDebugOpen && !bPauseOpen && !GM->InDialogue() && JP({ EKeys::Tab, EKeys::MiddleMouseButton, EKeys::Gamepad_RightTrigger })) P->ToggleLock();   /* R2 aggancia, come in Revengeance */

	if (!bDebugOpen && !bPauseOpen && !GM->InDialogue() && GM->MenuKind == 0 && JP({ EKeys::I })) { OggSel = 0; GM->OpenMenu(14); }   // I: inventario
	if (!bDebugOpen && !bPauseOpen && !GM->InDialogue() && GM->MenuKind == 0 && JP({ EKeys::C, EKeys::Gamepad_Special_Left })) { EqSel = 0; EqCol = 0; EqListSel = 0; GM->OpenMenu(15); }   // C: personaggio ed equipaggiamento
	if (!bDebugOpen && !bPauseOpen && !GM->InDialogue() && GM->MenuKind == 0 && !P->bSkillsOpen) { if (JP({ EKeys::One, EKeys::Gamepad_DPad_Left })) P->UsaOggetto(P->Attivi[0]); if (JP({ EKeys::Two, EKeys::Gamepad_DPad_Up })) P->UsaOggetto(P->Attivi[1]); if (JP({ EKeys::Three, EKeys::Gamepad_DPad_Right })) P->UsaOggetto(P->Attivi[2]);   // ACTIVE ITEM
		// le tre caselle ACTIVE ITEM in basso a destra, col numero di pezzi e il tasto
		bool bAlmeno = false; for (const FString& Ai : P->Attivi) if (!Ai.IsEmpty()) bAlmeno = true;
		if (!bMzScena && bAlmeno) { const float Sz = 46 * S, Gx = W - 3 * (Sz + 8 * S) - 22 * S, Gy = H - Sz - 64 * S; static const TCHAR* Tk[3] = { TEXT("1 / ◄"), TEXT("2 / ▲"), TEXT("3 / ►") };
			for (int32 a = 0; a < 3; a++) { const FString& N = P->Attivi[a]; const int32 Q = N.IsEmpty() ? 0 : P->QuantiOggetti(N); const int32 C = AGolaCharacter::CuraDi(N);
				const FLinearColor Cc = C >= 0 ? AGolaCharacter::ColoreStato(C) : AGolaCharacter::EPolvere(N) ? FLinearColor(0.75f, 0.8f, 0.95f) : FLinearColor(0.45f, 0.85f, 0.4f);
				IconaDC(Q > 0 ? N : FString(), Cc, Gx + a * (Sz + 8 * S), Gy, Sz, false, Q > 0 ? Q : -1); Txt(Tk[a], Gx + a * (Sz + 8 * S) + Sz * 0.5f, Gy + Sz + 2 * S, FS(), 0.7f, CDim, 1); } } }
	if (!bDebugOpen && !bPauseOpen && !GM->InDialogue() && GM->MenuKind == 0 && JP({ EKeys::K })) { CieloAb = 0; CieloSel = 0; GM->OpenMenu(13); }   // abilità e talenti stile Skyrim
	if (!bDebugOpen && !bPauseOpen && !GM->InDialogue() && GM->MenuKind == 0 && JP({ EKeys::M })) { MappaZoom = 1.f; MappaPan = FVector2D::ZeroVector; GM->OpenMenu(16); }   // M: la mappa (città o piano)
	if (GM->MenuKind == 0) ManoDa = -1;   // la manina si svuota quando chiudi il negozio
	if (!bMzScena && GM->FinFase != 4 && GM->MenuKind == 0 && !bPauseOpen) MiniCitta(W, H);   // in città: minimappa ritagliata dalla foto dall'alto
	if (!bDebugOpen && !bPauseOpen && !GM->InDialogue() && GM->MenuKind == 0 && !P->bSkillsOpen) {   // MOSSA SPECIALE (X o L1+R1) e MODALITÀ (T o L3+R3)
		if (JP({ EKeys::X })) P->MossaSpeciale(); if (JP({ EKeys::T })) P->AttivaModalita();
		{ /* (29 nov) pad alla Revengeance: L1 da solo = mossa speciale (al rilascio, se non lo hai usato con Quadrato/Triangolo/Cerchio) */
		  static bool MzL1Giu = false; extern bool GolaL1ModificatoreUsato(); APlayerController* MzPc = GetOwningPlayerController(); const bool MzL1 = MzPc && MzPc->IsInputKeyDown(EKeys::Gamepad_LeftShoulder);
		  if (MzL1 && !MzL1Giu) GolaL1ModificatoreUsato(); if (!MzL1 && MzL1Giu && !GolaL1ModificatoreUsato()) P->MossaSpeciale(); MzL1Giu = MzL1; }
		if (!bMzScena) {
			const float MzBX = 24 * S, MzBW = 210 * S, MzBH = 9 * S, MzBY = H - 194 * S;   /* (28 nov) etichette SOPRA le barre: a destra finivano sotto il sottotitolo */   /* sopra il riquadro SUGGERIMENTO (prima ci finivano sopra) */
			const bool MzbPronta = P->BarraMossa >= 100.f; const float MzLamp = MzbPronta ? 0.6f + 0.4f * FMath::Abs(FMath::Sin(GetWorld()->GetRealTimeSeconds() * 4.f)) : 1.f;
			DrawRect(FLinearColor(0, 0, 0, 0.55f), MzBX - 2, MzBY - 2, MzBW + 4, MzBH + 4); DrawRect(FLinearColor(1.f, 0.55f, 0.15f, MzLamp), MzBX, MzBY, MzBW * P->BarraMossa / 100.f, MzBH);
			Txt(MzbPronta ? TEXT("MOSSA SPECIALE PRONTA  (X / L1)") : TEXT("Mossa speciale"), MzBX, MzBY - 15 * S, FS(), 0.75f, MzbPronta ? CGold : CDim);
			if (!bMzDuello || P->ModoAtt >= 0 || P->ModoScelto >= 0) {
			const float MzMY = MzBY + 28 * S; DrawRect(FLinearColor(0, 0, 0, 0.55f), MzBX - 2, MzMY - 2, MzBW + 4, MzBH + 4);
			if (P->ModoAtt >= 0) { const float MzFr = FMath::Clamp(P->ModoT / FMath::Max(0.1f, P->ModoDur), 0.f, 1.f); const bool MzbUlt = P->ModoT < 2.f && FMath::Frac(GetWorld()->GetRealTimeSeconds() * 3.f) < 0.5f;
				DrawRect(MzbUlt ? FLinearColor(1.f, 0.2f, 0.2f) : FLinearColor(0.75f, 0.3f, 1.f), MzBX, MzMY, MzBW * MzFr, MzBH);
				Txt(FString::Printf(TEXT("%s  %.0f s"), AGolaCharacter::NomeModo(P->ModoAtt), FMath::Max(0.f, P->ModoT)), MzBX, MzMY - 15 * S, FS(), 0.8f, FLinearColor(0.85f, 0.6f, 1.f)); }
			else { DrawRect(FLinearColor(0.55f, 0.3f, 0.85f, P->BarraModo >= 100.f ? MzLamp : 0.8f), MzBX, MzMY, MzBW * P->BarraModo / 100.f, MzBH);
				Txt(P->ModoScelto >= 0 ? FString::Printf(TEXT("Modalità: %s%s"), AGolaCharacter::NomeModo(P->ModoScelto), P->BarraModo >= 100.f ? TEXT("  (T / L3+R3)") : TEXT("")) : FString(TEXT("Modalità da sbloccare")), MzBX, MzMY - 15 * S, FS(), 0.75f, CDim); } }
		}
	}
	if (bDebugOpen) {}
	else if (!bPauseOpen && !GM->InDialogue() && JP({ EKeys::F10 })) { bDebugOpen = true; DebugSel = 0; DebugFloor = FMath::Max(1, GM->CurrentFloor); if (!GM->bPaused) GM->TogglePause(); }
}

// SCHEDA DEL PERSONAGGIO alla Dark Cloud: il ritratto è ripreso dal vivo e cambia con gli stati (veleno verde, fiamme, ghiaccio,
// scosse, luce, buio) e col karma (il volto diventa angelico o demoniaco); se luce o buio ti combattono il ritratto trema e si arrossa
void AGolaHUD::SchedaPersonaggioDC(float X, float Y, float W, float H) {
	if (!P) return; const float Tm = GetWorld()->GetRealTimeSeconds(); const float K = P->KarmaOra();
	PannelloDC(X, Y, W, H, FLinearColor(0.12f, 0.2f, 0.45f));
	// stato più forte: decide cornice e velatura del ritratto
	int32 Top = -1; float TV = 6.f; for (int32 i = 0; i < 6; i++) if (P->Stato[i] > TV) { TV = P->Stato[i]; Top = i; }
	const bool bSoffre = P->LuceNemica() || P->BuioNemico();
	const float RS = FMath::Min(W - 24 * S, H * 0.52f); float RX = X + (W - RS) * 0.5f, RY = Y + 16 * S;
	if (bSoffre || P->ParalisiT > 0.f || (Top == 3 && FMath::Fmod(Tm, 1.3f) < 0.12f)) { RX += FMath::FRandRange(-3.f, 3.f) * S; RY += FMath::FRandRange(-3.f, 3.f) * S; }   // trema
	const FLinearColor Cor = Top >= 0 ? AGolaCharacter::ColoreStato(Top) : (K >= 15.f ? FLinearColor(0.95f, 0.82f, 0.4f) : K <= -15.f ? FLinearColor(0.7f, 0.08f, 0.08f) : FLinearColor(0.75f, 0.7f, 0.6f));
	const float Pul = Top >= 0 ? 0.6f + 0.4f * FMath::Sin(Tm * (bSoffre ? 9.f : 4.f)) : 1.f;
	DrawRect(FLinearColor(Cor.R, Cor.G, Cor.B, Pul), RX - 4 * S, RY - 4 * S, RS + 8 * S, RS + 8 * S); DrawRect(FLinearColor(0.02f, 0.02f, 0.03f), RX, RY, RS, RS);
	if (UTextureRenderTarget2D* RT = P->Ritratto()) {
		FLinearColor Tinta = FLinearColor::White;
		if (Top == 0) Tinta = FLinearColor(0.75f, 1.f, 0.6f); else if (Top == 1) Tinta = FLinearColor(1.f, 0.8f, 0.6f); else if (Top == 2) Tinta = FLinearColor(0.7f, 0.88f, 1.f);
		else if (Top == 5) Tinta = FLinearColor(0.7f, 0.6f, 0.85f); if (bSoffre) Tinta = FLinearColor(1.f, 0.6f, 0.6f);
		DrawTexture(RT, RX, RY, RS, RS, 0, 0, 1, 1, Tinta, BLEND_Opaque); }
	// velature degli stati sopra il volto
	if (Top == 0) for (int32 b = 0; b < 5; b++) { const float Fy = FMath::Fmod(Tm * 0.35f + b * 0.21f, 1.f); DrawRect(FLinearColor(0.3f, 0.9f, 0.2f, 0.35f * (1.f - Fy)), RX + RS * (0.15f + 0.17f * b), RY + RS * (1.f - Fy), 7 * S, 7 * S); }   // bollicine di veleno
	if (Top == 1) DrawRect(FLinearColor(1.f, 0.4f, 0.05f, 0.12f + 0.08f * FMath::Sin(Tm * 13.f)), RX, RY + RS * 0.6f, RS, RS * 0.4f);   // fiamme dal basso
	if (Top == 2) { DrawRect(FLinearColor(0.75f, 0.92f, 1.f, P->GeloBloccoT > 0.f ? 0.45f : 0.18f), RX, RY, RS, RS); if (P->GeloBloccoT > 0.f) for (int32 c = 0; c < 4; c++) DrawLine(RX + RS * 0.5f, RY + RS * 0.5f, RX + RS * (c < 2 ? 0.05f : 0.95f), RY + RS * (c % 2 ? 0.1f : 0.9f), FLinearColor(1, 1, 1, 0.8f), 1.5f * S); }   // ghiaccio e crepe
	if (Top == 3 && FMath::Fmod(Tm, 0.9f) < 0.1f) { DrawLine(RX + RS * 0.2f, RY, RX + RS * 0.45f, RY + RS * 0.5f, FLinearColor(1.f, 0.95f, 0.3f), 3 * S); DrawLine(RX + RS * 0.45f, RY + RS * 0.5f, RX + RS * 0.3f, RY + RS, FLinearColor(1.f, 0.95f, 0.3f), 3 * S); }   // scossa
	if (Top == 4) DrawRect(FLinearColor(1.f, 0.97f, 0.8f, P->LuceNemica() ? 0.3f + 0.15f * FMath::Sin(Tm * 11.f) : 0.15f), RX, RY, RS, RS);
	if (Top == 5) DrawRect(FLinearColor(0.08f, 0.02f, 0.12f, P->BuioNemico() ? 0.45f + 0.15f * FMath::Sin(Tm * 9.f) : 0.3f), RX, RY + RS * 0.5f, RS, RS * 0.5f);
	if (bSoffre) Txt(P->LuceNemica() ? TEXT("LA LUCE TI RIFIUTA") : TEXT("IL BUIO TI STRINGE"), RX + RS * 0.5f, RY + RS - 22 * S, FS(), 0.85f, FLinearColor(1.f, 0.35f, 0.3f), 1);
	// nome, livello, rango
	float TY = RY + RS + 12 * S;
	Txt(P->Look.Nome, X + W * 0.5f, TY, FM(), 1.05f, FLinearColor::White, 1); TY += 24 * S;
	Txt(FString::Printf(TEXT("Livello %d   ·   rango %s"), P->Level, *AGolaGameMode::RankName((int32)P->Rank)), X + W * 0.5f, TY, FS(), 0.9f, CDim, 1); TY += 22 * S;
	// barre come in Dark Cloud: vita, stamina e arma (con l'usura)
	const float BX = X + 16 * S, BW2 = W - 32 * S; const float Cap = (1.f - P->Lacer / 200.f) * (GM && GM->Flags.Contains(TEXT("succubi_stanco")) ? 0.75f : 1.f);
	Bar(BX, TY, BW2, 14 * S, P->HP / FMath::Max(1.f, P->MaxHP), FLinearColor(0.72f, 0.1f, 0.08f), FString::Printf(TEXT("Vita %d/%d"), (int)P->HP, (int)(P->MaxHP * Cap)), Cap); TY += 20 * S;
	Bar(BX, TY, BW2, 8 * S, P->Stamina / FMath::Max(1.f, P->MaxStamina), FLinearColor(0.35f, 0.65f, 0.25f), TEXT("")); TY += 14 * S;
	if (FGolaArma* A = P->ArmaInMano()) { Txt(FString::Printf(TEXT("%s +%d"), *A->Def, A->Livello), BX, TY, FS(), 0.85f, CGold); TY += 18 * S;
		Bar(BX, TY, BW2, 6 * S, A->WHPMax > 0.f ? A->WHP / A->WHPMax : 0.f, FLinearColor(0.85f, 0.75f, 0.35f), TEXT("")); TY += 14 * S; }
	// karma: dal demone all'angelo, col volto che cambia
	{ const float KY = TY + 4 * S; DrawRect(FLinearColor(0.6f, 0.06f, 0.06f, 0.85f), BX, KY, BW2 * 0.5f, 8 * S); DrawRect(FLinearColor(0.95f, 0.82f, 0.4f, 0.85f), BX + BW2 * 0.5f, KY, BW2 * 0.5f, 8 * S);
	  const float Mx = BX + BW2 * (0.5f + 0.5f * FMath::Clamp(K / 100.f, -1.f, 1.f)); DrawRect(FLinearColor::White, Mx - 2 * S, KY - 3 * S, 4 * S, 14 * S);
	  const float A = FMath::Abs(K); const TCHAR* Kn = A < 15.f ? TEXT("Umano") : K > 0.f ? (A < 50.f ? TEXT("Toccato dalla luce") : A < 80.f ? TEXT("Quasi angelo") : TEXT("Angelo")) : (A < 50.f ? TEXT("Toccato dal buio") : A < 80.f ? TEXT("Quasi demone") : TEXT("Demone"));
	  Txt(FString::Printf(TEXT("Karma: %s"), Kn), X + W * 0.5f, KY + 12 * S, FS(), 0.85f, K >= 0.f ? FLinearColor(0.95f, 0.85f, 0.5f) : FLinearColor(0.95f, 0.35f, 0.3f), 1); TY = KY + 34 * S; }
	// stati attivi in piccolo
	{ float SX = BX; for (int32 i = 0; i < 6; i++) if (P->Stato[i] >= 1.f) { const FLinearColor C = AGolaCharacter::ColoreStato(i); const FString Ab = FString(AGolaCharacter::NomeStato(i)).Left(4);
		DrawRect(FLinearColor(C.R * 0.3f, C.G * 0.3f, C.B * 0.3f, 0.9f), SX, TY, 46 * S, 18 * S); DrawRect(C, SX, TY + 15 * S, 46 * S * P->Stato[i] / 100.f, 3 * S); Txt(Ab, SX + 23 * S, TY + 1 * S, FS(), 0.75f, FLinearColor::White, 1); SX += 50 * S; if (SX > X + W - 50 * S) { SX = BX; TY += 22 * S; } }
	  if (SX == BX && TY < Y + H - 24 * S) Txt(TEXT("In salute"), X + W * 0.5f, TY, FS(), 0.85f, CDim, 1); }
}

// MENU OGGETTI alla Dark Cloud: a sinistra la scheda col ritratto vivo, a destra ACTIVE ITEM (3 caselle, tasti 1-2-3),
// la griglia degli oggetti col contatore, la descrizione, il cestino. L1/R1 (Tab) passa al menu ARMI.
void AGolaHUD::DrawOggetti(float W, float H) {
	if (!P) return;
	DrawRect(FLinearColor(0, 0, 0, 0.6f), 0, 0, W, H);
	TArray<FString> Nomi; TArray<int32> Num; TArray<FLinearColor> Col;
	auto Add = [&](const FString& N) { const int32 Q = P->QuantiOggetti(N); if (Q <= 0) return; Nomi.Add(N); Num.Add(Q);
		const int32 C = AGolaCharacter::CuraDi(N); Col.Add(C >= 0 ? AGolaCharacter::ColoreStato(C) : AGolaCharacter::EPolvere(N) ? FLinearColor(0.75f, 0.8f, 0.95f) : N == TEXT("Erbe") ? FLinearColor(0.45f, 0.85f, 0.4f) : N == TEXT("Acqua benedetta") ? FLinearColor(0.5f, 0.75f, 1.f) : N.StartsWith(TEXT("Pesce")) ? FLinearColor(0.55f, 0.7f, 0.8f) : FLinearColor(0.78f, 0.7f, 0.55f)); };
	Add(TEXT("Erbe")); Add(TEXT("Acqua benedetta"));
	Add(GolaTam::Clessidra); Add(GolaTam::Ciondolo);
	for (const TCHAR* C : { TEXT("Polvere riparatrice"), TEXT("Polvere di potenziamento"), TEXT("Polvere d'ABS"), TEXT("Olio d'arma"), TEXT("Cote") }) Add(C);
	for (const TCHAR* C : { TEXT("Antidoto"), TEXT("Unguento di malva"), TEXT("Sale"), TEXT("Ambra isolante"), TEXT("Lacrima d'ombra"), TEXT("Candela benedetta") }) Add(C);
	{ TArray<FString> Ks; GM->Materials.GetKeys(Ks); Ks.Sort(); for (const FString& K : Ks) if (AGolaCharacter::CuraDi(K) < 0 && !AGolaCharacter::EPolvere(K)) Add(K); }
	// scheda del personaggio
	const float CW = 300 * S, CH = 590 * S, CX = FMath::Max(10 * S, W * 0.5f - 560 * S), CY = (H - CH) * 0.5f; SchedaPersonaggioDC(CX, CY, CW, CH);
	// pannello oggetti
	const float PX = CX + CW + 20 * S, PY = CY, PW = FMath::Min(W - PX - 10 * S, 760 * S), PH = CH;
	PannelloDC(PX, PY, PW, PH, FLinearColor(0.1f, 0.22f, 0.55f));
	Txt(TEXT("OGGETTI"), PX + 22 * S, PY + 14 * S, FM(), 1.3f, CGold); Txt(TEXT("L1 / R1 (Tab):  altre schede"), PX + PW - 22 * S, PY + 20 * S, FS(), 0.9f, CDim, 2);
	// ACTIVE ITEM
	const float AY = PY + 58 * S; Txt(TEXT("ACTIVE ITEM"), PX + 22 * S, AY, FS(), 0.95f, FLinearColor(0.6f, 0.9f, 1.f));
	for (int32 a = 0; a < 3; a++) { const float AX = PX + 150 * S + a * 80 * S; const FString& N = P->Attivi[a]; const int32 Q = N.IsEmpty() ? -1 : P->QuantiOggetti(N);
		const int32 C = AGolaCharacter::CuraDi(N); IconaDC(Q > 0 ? N : FString(), C >= 0 ? AGolaCharacter::ColoreStato(C) : FLinearColor(0.45f, 0.85f, 0.4f), AX, AY - 12 * S, 64 * S, OggAttSel == a, Q > 0 ? Q : -1);
		Txt(FString::Printf(TEXT("%d"), a + 1), AX + 4 * S, AY - 10 * S, FS(), 0.8f, CGold);
		if (In(AX, AY - 12 * S, 64 * S, 64 * S) && Click()) { if (OggSel >= 0 && Nomi.IsValidIndex(OggSel) && Nomi[OggSel] != GolaTam::Ciondolo) P->Attivi[a] = P->Attivi[a] == Nomi[OggSel] ? FString() : Nomi[OggSel]; } }
	// griglia
	const int32 Cols = 8, Rows = 4; const float GX = PX + 22 * S, GY = AY + 72 * S; bool bHov = false;
	if (Nomi.Num()) { if (Right()) OggSel = FMath::Min(Nomi.Num() - 1, OggSel + 1); if (Left()) OggSel = FMath::Max(0, OggSel - 1); if (Down()) OggSel = FMath::Min(Nomi.Num() - 1, OggSel + Cols); if (Up()) OggSel = FMath::Max(0, OggSel - Cols); }
	const int32 Hit = GrigliaDC(Nomi, Col, GX, GY, Cols, Rows, OggSel, true, bHov);
	for (int32 i = 0; i < Nomi.Num() && i < Cols * Rows; i++) Txt(FString::Printf(TEXT("%d"), Num[i]), GX + (i % Cols) * 72 * S + 58 * S, GY + (i / Cols) * 72 * S + 44 * S, FS(), 0.8f, FLinearColor::White, 2);
	Txt(FString::Printf(TEXT("%d / 70"), Nomi.Num()), PX + PW - 22 * S, GY - 22 * S, FS(), 0.9f, CDim, 2);
	// descrizione
	const float DY = GY + Rows * 72 * S + 6 * S; Box(PX + 22 * S, DY, PW - 130 * S, 70 * S, FLinearColor(0.02f, 0.03f, 0.08f, 0.85f), FLinearColor(0.5f, 0.7f, 1.f, 0.6f));
	if (Nomi.IsValidIndex(OggSel)) { Txt(Nomi[OggSel], PX + 34 * S, DY + 8 * S, FM(), 0.95f, CGold); Txt(AGolaCharacter::DescOggetto(Nomi[OggSel]), PX + 34 * S, DY + 36 * S, FS(), 0.9f, CText); }
	else Txt(TEXT("La borsa è vuota."), PX + 34 * S, DY + 24 * S, FS(), 0.95f, CDim);
	// cestino
	const float TX = PX + PW - 96 * S; ButtaT = FMath::Max(0.f, ButtaT - RealDt);
	Box(TX, DY, 74 * S, 70 * S, ButtaT > 0.f ? FLinearColor(0.5f, 0.05f, 0.05f, 0.9f) : FLinearColor(0.05f, 0.05f, 0.06f, 0.85f), FLinearColor(0.8f, 0.8f, 0.8f, 0.5f));
	DrawRect(FLinearColor(0.7f, 0.7f, 0.72f), TX + 22 * S, DY + 20 * S, 30 * S, 34 * S); DrawRect(FLinearColor(0.8f, 0.8f, 0.82f), TX + 16 * S, DY + 14 * S, 42 * S, 5 * S);
	Txt(ButtaT > 0.f ? TEXT("Di nuovo!") : TEXT("Cestino"), TX + 37 * S, DY + 56 * S, FS(), 0.7f, FLinearColor::White, 1);
	// comandi
	Txt(TEXT("Conferma: usa   ·   F / ◻: metti o togli da ACTIVE ITEM   ·   Canc / △: nel cestino (due volte)   ·   Indietro: chiudi"), PX + PW * 0.5f, PY + PH - 26 * S, FS(), 0.85f, CDim, 1);
	if (Nomi.IsValidIndex(OggSel)) { const FString N = Nomi[OggSel];
		if (Confirm() || Hit >= 0) P->UsaOggetto(N);
		if (N != GolaTam::Ciondolo && JP({ EKeys::F, EKeys::Gamepad_FaceButton_Left })) { int32 Gia = -1; for (int32 a = 0; a < 3; a++) if (P->Attivi[a] == N) Gia = a;
			if (Gia >= 0) P->Attivi[Gia].Empty(); else { int32 Lib = 0; for (int32 a = 2; a >= 0; a--) if (P->Attivi[a].IsEmpty()) Lib = a; P->Attivi[Lib] = N; } }
		const bool bTr = JP({ EKeys::Delete, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Top }) || (In(TX, DY, 74 * S, 70 * S) && Click());
		if (bTr && !GolaTam::Oggetto(N)) { if (ButtaT > 0.f && ButtaNome == N) { P->ButtaOggetto(N); ButtaT = 0.f; GM->Msg(FString::Printf(TEXT("Buttato: %s"), *N)); } else { ButtaT = 1.5f; ButtaNome = N; } } }
	BarraSchede(W, 14); if (SchedaInput(14)) return;
	if (Back()) GM->CloseMenu();
}

// ============================================================================================
//  7 NOVEMBRE — SCHEDE DEL MENU, EQUIPAGGIAMENTO, MAPPA (città e Gola), MANINA DEL NEGOZIO
//  Un solo menu a schede come negli RPG moderni (Black Myth: Wukong): ARMI · OGGETTI · EQUIPAGGIAMENTO · MAPPA,
//  L1/R1 (Tab) scorrono le schede. Dentro, lo stile resta quello di Dark Cloud: pannelli a colori, griglie, la manina.
// ============================================================================================
namespace { const int32 GSchede[4] = { 15, 10, 14, 16 }; const TCHAR* GSchedeN[4] = { TEXT("PERSONAGGIO"), TEXT("ARMI"), TEXT("INVENTARIO"), TEXT("MAPPA") }; const TCHAR* GSchedeK[4] = { TEXT("C"), TEXT(""), TEXT("I"), TEXT("M") };
	const float GCittaCX = 0.f, GCittaCY = 10500.f, GCittaW = 42000.f;   // la città vista dall'alto: centro sulla Gola, mura a 195 m
	const TCHAR* GPostoN[7] = { TEXT("Elmo"), TEXT("Corpo"), TEXT("Guanti"), TEXT("Stivali"), TEXT("Anello"), TEXT("Anello"), TEXT("Amuleto") }; }

bool AGolaHUD::SchedaInput(int32 Cur) {
	int32 I = 0; for (int32 k = 0; k < 4; k++) if (GSchede[k] == Cur) I = k;
	int32 D = 0; if (JP({ EKeys::Tab, EKeys::Gamepad_RightShoulder })) D = 1; if (JP({ EKeys::Gamepad_LeftShoulder })) D = -1;
	for (int32 k = 0; k < 4; k++) { const float Tw = 150 * S, X0 = (Canvas ? Canvas->ClipX : 1280.f) * 0.5f - 2 * Tw + k * Tw; if (Click() && In(X0, 10 * S, Tw - 6 * S, 30 * S) && k != I) { D = k - I; } }
	if (!D) return false;
	const int32 N = GSchede[(I + D + 4) % 4];
	if (N == 10) { ArmiSel = FMath::Max(0, P->ArmaSel); ArmiCol = 0; } if (N == 14) OggSel = 0; if (N == 15) { EqSel = 0; EqCol = 0; EqListSel = 0; } if (N == 16) { MappaZoom = 1.f; MappaPan = FVector2D::ZeroVector; }
	GM->OpenMenu(N); return true;
}
void AGolaHUD::BarraSchede(float W, int32 Cur) {   /* 20 nov: barra alla Cyberpunk, filo sottile, scheda attiva sottolineata in brace, tasto diretto accanto */
	const float Tw = 150 * S, X0 = W * 0.5f - 2 * Tw; const FLinearColor Br(0.95f, 0.32f, 0.16f);
	DrawRect(FLinearColor(0.62f, 0.5f, 0.32f, 0.3f), X0 - 50 * S, 44 * S, 4 * Tw + 100 * S, 1);
	for (int32 k = 0; k < 4; k++) { const bool b = GSchede[k] == Cur; const float X = X0 + k * Tw;
		if (b) { DrawRect(FLinearColor(Br.R, Br.G, Br.B, 0.14f), X, 10 * S, Tw - 6 * S, 34 * S); DrawRect(Br, X, 42 * S, Tw - 6 * S, 3 * S); }
		Txt(GSchedeN[k], X + (Tw - 6 * S) * 0.5f, 17 * S, FS(), 0.92f, b ? FLinearColor::White : CDim, 1);
		if (*GSchedeK[k] && P && !P->bPad) Txt(GSchedeK[k], X + Tw - 12 * S, 12 * S, FS(), 0.6f, b ? Br : CDim, 2, false); }
	const bool bPd = P && P->bPad; Txt(bPd ? TEXT("LB") : TEXT("Tab"), X0 - 40 * S, 17 * S, FS(), 0.8f, CDim, 1, false); Txt(bPd ? TEXT("RB") : TEXT(""), X0 + 4 * Tw + 34 * S, 17 * S, FS(), 0.8f, CDim, 1, false);
}

// ---------------------------------------------------------------- PERSONAGGIO (19 nov, alla Cyberpunk): il corpo vero al centro con luci da studio,
// gli slot ai due lati, il confronto coi pezzi della borsa e le resistenze in basso. Si apre con C (pad: View).
namespace {
	const FLinearColor CpBrace(0.95f, 0.32f, 0.16f), CpLinea(0.62f, 0.5f, 0.32f, 0.35f), CpFondo(0.015f, 0.014f, 0.016f, 0.82f);
	const int32 CpColSx[4] = { 0, 1, 2, 3 }, CpColDx[5] = { 7, 8, 4, 5, 6 };   // 0-6 posti dell'armatura, 7 arma, 8 mano sinistra
	FLinearColor CpRarita(int32 Prezzo) { return Prezzo <= 250 ? FLinearColor(0.72f, 0.7f, 0.66f) : Prezzo <= 700 ? FLinearColor(0.42f, 0.82f, 0.42f) : Prezzo <= 1500 ? FLinearColor(0.38f, 0.62f, 1.f) : Prezzo <= 3000 ? FLinearColor(0.78f, 0.46f, 1.f) : FLinearColor(1.f, 0.62f, 0.2f); }
	const TCHAR* CpRaritaN(int32 Prezzo) { return Prezzo <= 250 ? TEXT("comune") : Prezzo <= 700 ? TEXT("non comune") : Prezzo <= 1500 ? TEXT("raro") : Prezzo <= 3000 ? TEXT("epico") : TEXT("leggendario"); }
}
void AGolaHUD::DrawEquip(float W, float H) {
	if (!P) return;
	const bool PvEraLista = EqCol == 1; bool PvClickLista = false;
	// sfumature ai lati: il centro resta libero per il corpo vero (la camera la gira GolaVistaPersonaggio)
	{ const int32 Nb = 48; const float Ext = W * 0.4f; for (int32 b = 0; b < Nb; b++) { const float Fr = b / (float)Nb, A = 0.93f * FMath::Square(1.f - Fr); const float X0 = FMath::FloorToFloat(Ext * b / Nb), X1 = FMath::FloorToFloat(Ext * (b + 1) / Nb);
		DrawRect(FLinearColor(0.01f, 0.008f, 0.01f, A), X0, 0, X1 - X0, H); DrawRect(FLinearColor(0.01f, 0.008f, 0.01f, A), W - X1, 0, X1 - X0, H); } }
	for (int32 b = 0; b < 10; b++) { const float A = 0.55f * (1.f - b / 10.f); DrawRect(FLinearColor(0.01f, 0.008f, 0.01f, A), 0, H - (b + 1) * 16 * S, W, 16 * S); DrawRect(FLinearColor(0.01f, 0.008f, 0.01f, A * 0.8f), 0, b * 9 * S, W, 9 * S); }
	if (P->bFirstPerson) { /* in prima persona il corpo non si vede: ritratto al centro */ if (UTextureRenderTarget2D* RT = P->Ritratto()) { const float Rs = H * 0.42f; DrawTexture(RT, (W - Rs) * 0.5f, H * 0.22f, Rs, Rs, 0, 0, 1, 1, FLinearColor::White, BLEND_Opaque); } }
	BarraSchede(W, 15);
	if (SchedaInput(15)) return;
	auto Angoli = [&](float X, float Y, float Wd, float Ht, FLinearColor C, float L) { const float T = FMath::Max(1.f, 2 * S);
		DrawRect(C, X, Y, L, T); DrawRect(C, X, Y, T, L); DrawRect(C, X + Wd - L, Y, L, T); DrawRect(C, X + Wd - T, Y, T, L);
		DrawRect(C, X, Y + Ht - T, L, T); DrawRect(C, X, Y + Ht - L, T, L); DrawRect(C, X + Wd - L, Y + Ht - T, L, T); DrawRect(C, X + Wd - T, Y + Ht - L, T, L); };
	auto Pezzo = [&](int32 Posto) -> FGolaArmatura* { int32 Vis = 0; for (FGolaArmatura& A : P->Indossa) { const int32 Pa = (int32)A.Posto; const bool bAn = Pa == 4 || Pa == 5;
			if (Posto == 4 || Posto == 5) { if (bAn) { if (Vis == Posto - 4) return &A; Vis++; } } else if (Pa == Posto) return &A; } return nullptr; };
	auto Adatta = [&](const FGolaArmatura& A, int32 Posto) { const int32 Pa = (int32)A.Posto; return (Posto == 4 || Posto == 5) ? (Pa == 4 || Pa == 5) : Pa == Posto; };
	auto ResDi = [&](const FGolaArmatura& A, int32 E) { float R = A.Res[E]; for (const FGolaAccessorio& G : A.Slot) R += G.Res[E]; return R; };
	// icone a linee dei posti (sostituibili con PNG: se esiste Content_Raw\UI\posto_<n>.png si usa quella)
	auto IconaPosto = [&](int32 Posto, float Cx, float Cy, float R, FLinearColor C) {
		static const TCHAR* PvFile[9] = { TEXT("posto_elmo"), TEXT("posto_corpo"), TEXT("posto_guanti"), TEXT("posto_stivali"), TEXT("posto_anello"), TEXT("posto_anello"), TEXT("posto_amuleto"), TEXT("posto_arma"), TEXT("posto_mano") };
		if (UTexture2D* Tx = TexUI(PvFile[FMath::Clamp(Posto, 0, 8)])) { DrawTexture(Tx, Cx - R, Cy - R, 2 * R, 2 * R, 0, 0, 1, 1, C); return; }
		const float T = FMath::Max(1.5f, R * 0.12f); auto L = [&](float X0, float Y0, float X1, float Y1) { DrawLine(Cx + X0 * R, Cy + Y0 * R, Cx + X1 * R, Cy + Y1 * R, C, T); };
		switch (Posto) {
		case 0: L(-0.6f, 0.3f, -0.6f, -0.2f); L(-0.6f, -0.2f, -0.3f, -0.6f); L(-0.3f, -0.6f, 0.3f, -0.6f); L(0.3f, -0.6f, 0.6f, -0.2f); L(0.6f, -0.2f, 0.6f, 0.3f); L(-0.6f, 0.3f, 0.6f, 0.3f); L(0.f, -0.6f, 0.f, 0.55f); break;   // elmo col nasale
		case 1: L(-0.55f, -0.55f, 0.55f, -0.55f); L(-0.55f, -0.55f, -0.7f, 0.f); L(0.55f, -0.55f, 0.7f, 0.f); L(-0.45f, -0.3f, -0.4f, 0.65f); L(0.45f, -0.3f, 0.4f, 0.65f); L(-0.4f, 0.65f, 0.4f, 0.65f); L(-0.4f, 0.1f, 0.4f, 0.1f); break;   // corazza
		case 2: L(-0.4f, 0.6f, -0.4f, -0.1f); L(0.35f, 0.6f, 0.35f, -0.1f); L(-0.4f, 0.6f, 0.35f, 0.6f); for (int32 d = 0; d < 4; d++) { const float X = -0.32f + d * 0.21f; L(X, -0.1f, X, -0.62f + (d == 0 || d == 3 ? 0.15f : 0.f)); } L(0.35f, 0.15f, 0.65f, -0.2f); break;   // guanto
		case 3: L(-0.25f, -0.65f, -0.25f, 0.35f); L(0.2f, -0.65f, 0.2f, 0.1f); L(0.2f, 0.1f, 0.65f, 0.3f); L(0.65f, 0.3f, 0.65f, 0.6f); L(-0.25f, 0.6f, 0.65f, 0.6f); L(-0.25f, 0.35f, -0.25f, 0.6f); L(-0.25f, -0.65f, 0.2f, -0.65f); break;   // stivale
		case 4: case 5: Circle(Cx, Cy + R * 0.15f, R * 0.45f, C, 18); Circle(Cx, Cy + R * 0.15f, R * 0.3f, FLinearColor(0.02f, 0.02f, 0.02f, 1.f), 18); L(-0.15f, -0.45f, 0.f, -0.65f); L(0.f, -0.65f, 0.15f, -0.45f); L(-0.15f, -0.45f, 0.15f, -0.45f); break;   // anello
		case 6: L(-0.5f, -0.7f, 0.f, 0.05f); L(0.5f, -0.7f, 0.f, 0.05f); L(0.f, 0.05f, -0.3f, 0.35f); L(-0.3f, 0.35f, 0.f, 0.7f); L(0.f, 0.7f, 0.3f, 0.35f); L(0.3f, 0.35f, 0.f, 0.05f); break;   // amuleto
		case 7: L(-0.6f, 0.6f, 0.55f, -0.55f); L(-0.45f, 0.2f, -0.2f, 0.45f); L(-0.7f, 0.7f, -0.55f, 0.55f); L(0.55f, -0.55f, 0.65f, -0.65f); break;   // spada
		default: L(-0.5f, -0.6f, 0.5f, -0.6f); L(-0.5f, -0.6f, -0.5f, 0.05f); L(0.5f, -0.6f, 0.5f, 0.05f); L(-0.5f, 0.05f, 0.f, 0.7f); L(0.5f, 0.05f, 0.f, 0.7f); break;   // scudo
		} };
	// ---- intestazione a sinistra
	const float LX = 48 * S, LW = 340 * S, RXc = W - 48 * S - LW;
	DrawRect(CpBrace, LX, 62 * S, 34 * S, 2 * S); Txt(TEXT("PERSONAGGIO"), LX + 42 * S, 54 * S, FS(), 0.85f, CpBrace);
	Txt(P->Look.Nome.IsEmpty() ? FString(TEXT("Portatore")) : P->Look.Nome, LX, 70 * S, FM(), 1.7f, FLinearColor::White);
	Txt(FString::Printf(TEXT("LIVELLO %d   ·   RANGO %s   ·   %s"), P->Level, *AGolaGameMode::RankName((int32)P->Rank), *FString(FGolaNpcDB::SpecieName(P->Look.Specie))), LX, 114 * S, FS(), 0.82f, CDim);
	// ---- input: colonna, slot, lista
	TArray<int32> Lista; if (EqSel < 7) for (int32 i = 0; i < P->ArmatureBorsa.Num(); i++) if (Adatta(P->ArmatureBorsa[i], EqSel)) Lista.Add(i);
	auto Riga = [&](int32 Id, bool& bDx) -> int32 { for (int32 k = 0; k < 4; k++) if (CpColSx[k] == Id) { bDx = false; return k; } for (int32 k = 0; k < 5; k++) if (CpColDx[k] == Id) { bDx = true; return k; } bDx = false; return 0; };
	bool bPvDx = false; const int32 PvRiga = Riga(EqSel, bPvDx);
	auto ApriSlot = [&]() { if (EqSel >= 7) { ArmiSel = FMath::Max(0, P->ArmaSel); ArmiCol = 0; GM->OpenMenu(10); return true; } if (Lista.Num()) { EqCol = 1; EqListSel = 0; } else GM->Msg(TEXT("Nella borsa non hai altro per questo posto.")); return false; };
	if (EqCol == 0) {
		if (Down()) EqSel = bPvDx ? CpColDx[(PvRiga + 1) % 5] : CpColSx[(PvRiga + 1) % 4];
		if (Up()) EqSel = bPvDx ? CpColDx[(PvRiga + 4) % 5] : CpColSx[(PvRiga + 3) % 4];
		if (Right() && !bPvDx) EqSel = CpColDx[FMath::Min(PvRiga, 4)]; else if (Left() && bPvDx) EqSel = CpColSx[FMath::Min(PvRiga, 3)];
		if (Confirm() && ApriSlot()) return;
	} else {
		if (!Lista.Num() || (bPvDx ? Right() : Left())) EqCol = 0;
		else { if (Down()) EqListSel = (EqListSel + 1) % Lista.Num(); if (Up()) EqListSel = (EqListSel + Lista.Num() - 1) % Lista.Num(); }
	}
	EqListSel = FMath::Clamp(EqListSel, 0, FMath::Max(0, Lista.Num() - 1));
	// ---- slot: sinistra le armature, destra mani e gioielli
	const float SH = 58 * S, SG = 8 * S, SY0 = 168 * S;   /* sotto nome e livello, sopra la barra delle resistenze */
	FGolaArma* PvArma = P->ArmaInMano(); const FGolaArmaDef* PvDef = PvArma ? FGolaGear::Arma(PvArma->Def) : nullptr;
	auto Slot = [&](int32 Id, float X, float Y) {
		const bool bSel = Id == EqSel; const FGolaArmatura* A = Id < 7 ? Pezzo(Id) : nullptr;
		if (bMouseMoved && In(X, Y, LW, SH)) { EqSel = Id; EqCol = 0; }
		const bool bCliccato = Click() && In(X, Y, LW, SH);
		DrawRect(bSel ? FLinearColor(0.24f, 0.07f, 0.04f, 0.78f) : CpFondo, X, Y, LW, SH);
		DrawRect(bSel ? CpBrace : CpLinea, X, Y + SH - 1, LW, 1); if (bSel) { DrawRect(CpBrace, X, Y, 3 * S, SH); Angoli(X - 3 * S, Y - 3 * S, LW + 6 * S, SH + 6 * S, CpBrace, 10 * S); }
		FString Nome, Sotto, Destra; FLinearColor CR = CDim; int32 Gemme = -1, GemmeN = 0;
		static const TCHAR* PvPostoN[9] = { TEXT("ELMO"), TEXT("CORPO"), TEXT("GUANTI"), TEXT("STIVALI"), TEXT("ANELLO"), TEXT("ANELLO"), TEXT("AMULETO"), TEXT("MANO DESTRA"), TEXT("MANO SINISTRA") };
		if (A) { Nome = A->Miglioria > 0 ? FString::Printf(TEXT("%s +%d"), *A->Nome, A->Miglioria) : A->Nome; CR = CpRarita(A->Prezzo); Destra = FString::Printf(TEXT("%.0f"), A->DifesaTot()); Sotto = FString::Printf(TEXT("%s  ·  %s"), A->bPesante ? TEXT("pesante") : TEXT("leggera"), CpRaritaN(A->Prezzo)); Gemme = A->Slot.Num(); GemmeN = A->SlotN; }
		else if (Id == 7) { if (PvArma) { Nome = PvArma->Livello > 0 ? FString::Printf(TEXT("%s +%d"), *PvArma->Def, PvArma->Livello) : PvArma->Def; CR = CpRarita(PvDef ? PvDef->Prezzo : 300); Destra = FString::Printf(TEXT("%.0f"), PvArma->Totale().Attacco); Sotto = PvDef ? FString::Printf(TEXT("%s  ·  usura %.0f / %.0f"), FGolaGear::NomeTipo(PvDef->Tipo), PvArma->WHP, PvArma->WHPMax) : FString(); } else Nome = TEXT("mani nude"); }
		else if (Id == 8) { const bool bDue = PvDef && FGolaGear::DueMani(PvDef->Tipo); Nome = P->ManoSx == 3 ? TEXT("magia in due mani") : bDue ? TEXT("— arma a due mani —") : P->ManoSx == 1 ? TEXT("scudo") : P->ManoSx == 2 ? FString::Printf(TEXT("magia di %s"), FGolaGear::ElemNome(P->ElemMagia)) : TEXT("libera");
			if (P->ManoSx == 2 || P->ManoSx == 3) CR = FGolaGear::ElemColore(P->ElemMagia); Sotto = TEXT("Z: cambia in gioco dal menu armi"); }
		// icona
		const float Ic = SH - 14 * S; DrawRect(FLinearColor(0, 0, 0, 0.55f), X + 9 * S, Y + 7 * S, Ic, Ic); DrawRect(FLinearColor(CR.R, CR.G, CR.B, 0.9f), X + 9 * S, Y + 7 * S + Ic - 2 * S, Ic, 2 * S);
		IconaPosto(Id, X + 9 * S + Ic * 0.5f, Y + 7 * S + Ic * 0.5f, Ic * 0.36f, (A || Id >= 7) ? FLinearColor(CR.R, CR.G, CR.B, 1.f) : FLinearColor(0.35f, 0.33f, 0.3f));
		const float TX = X + Ic + 22 * S;
		Txt(PvPostoN[Id], TX, Y + 7 * S, FS(), 0.72f, bSel ? CpBrace : CDim, 0, false);
		Txt(Nome.IsEmpty() ? FString(TEXT("— vuoto —")) : Nome, TX, Y + 19 * S, FM(), 0.82f, Nome.IsEmpty() ? CDim : (bSel ? FLinearColor::White : CText));
		if (!Sotto.IsEmpty()) Txt(Sotto, TX, Y + 39 * S, FS(), 0.7f, CDim, 0, false);
		if (!Destra.IsEmpty()) { Txt(Destra, X + LW - 12 * S, Y + 12 * S, FM(), 1.f, CGold, 2); Txt(Id == 7 ? TEXT("ATT") : TEXT("DIF"), X + LW - 12 * S, Y + 37 * S, FS(), 0.66f, CDim, 2, false); }
		if (GemmeN > 0) for (int32 g = 0; g < GemmeN; g++) { const float Gx = X + LW - 70 * S - g * 13 * S, Gy = Y + 42 * S; const bool bPiena = g < Gemme; DrawRect(bPiena ? FLinearColor(0.5f, 0.85f, 1.f) : FLinearColor(0.3f, 0.3f, 0.32f), Gx, Gy, 8 * S, 8 * S); if (!bPiena) DrawRect(FLinearColor(0.03f, 0.03f, 0.04f), Gx + 2 * S, Gy + 2 * S, 4 * S, 4 * S); }
		if (bCliccato) { EqSel = Id; EqCol = 0; return ApriSlot(); }
		return false; };
	Txt(TEXT("ARMATURA"), LX, SY0 - 24 * S, FS(), 0.75f, CDim, 0, false); DrawRect(CpLinea, LX + 80 * S, SY0 - 15 * S, LW - 80 * S, 1);
	Txt(TEXT("MANI E GIOIELLI"), RXc, SY0 - 24 * S, FS(), 0.75f, CDim, 0, false); DrawRect(CpLinea, RXc + 128 * S, SY0 - 15 * S, LW - 128 * S, 1);
	for (int32 k = 0; k < 4; k++) if (Slot(CpColSx[k], LX, SY0 + k * (SH + SG))) return;
	for (int32 k = 0; k < 5; k++) if (Slot(CpColDx[k], RXc, SY0 + k * (SH + SG))) return;
	// ---- lista dei pezzi della borsa, verso il centro, col confronto
	const FGolaArmatura* Ora = EqSel < 7 ? Pezzo(EqSel) : nullptr; const FGolaArmatura* Prova = nullptr;
	if (EqCol == 1 && Lista.Num()) {
		const float BW = 330 * S, BX = bPvDx ? RXc - BW - 18 * S : LX + LW + 18 * S, BY = SY0, RH = 50 * S; const int32 Vis = FMath::Min(Lista.Num(), 8);
		const int32 Primo = FMath::Clamp(EqListSel - Vis + 1, 0, FMath::Max(0, Lista.Num() - Vis));
		DrawRect(FLinearColor(0.01f, 0.01f, 0.012f, 0.9f), BX, BY - 30 * S, BW, Vis * (RH + 4 * S) + 34 * S); Angoli(BX, BY - 30 * S, BW, Vis * (RH + 4 * S) + 34 * S, CpLinea, 12 * S);
		Txt(FString::Printf(TEXT("NELLA BORSA  ·  %d"), Lista.Num()), BX + 12 * S, BY - 24 * S, FS(), 0.75f, CpBrace, 0, false);
		for (int32 r = 0; r < Vis; r++) { const int32 k = Primo + r; const FGolaArmatura& A = P->ArmatureBorsa[Lista[k]]; const float Y = BY + r * (RH + 4 * S); const bool b = k == EqListSel;
			if (bMouseMoved && In(BX, Y, BW, RH)) EqListSel = k;
			DrawRect(b ? FLinearColor(0.24f, 0.07f, 0.04f, 0.85f) : FLinearColor(0.04f, 0.035f, 0.04f, 0.9f), BX + 6 * S, Y, BW - 12 * S, RH); const FLinearColor Cr = CpRarita(A.Prezzo); DrawRect(Cr, BX + 6 * S, Y, 3 * S, RH);
			Txt(A.Nome, BX + 18 * S, Y + 6 * S, FM(), 0.76f, b ? FLinearColor::White : CText); Txt(CpRaritaN(A.Prezzo), BX + 18 * S, Y + 30 * S, FS(), 0.68f, Cr, 0, false);
			const float Dd = A.DifesaTot() - (Ora ? Ora->DifesaTot() : 0.f);
			Txt(FString::Printf(TEXT("%.0f"), A.DifesaTot()), BX + BW - 64 * S, Y + 10 * S, FM(), 0.9f, CGold, 2);
			if (FMath::Abs(Dd) >= 0.5f) Txt(FString::Printf(TEXT("%s%.0f"), Dd > 0 ? TEXT("+") : TEXT(""), Dd), BX + BW - 16 * S, Y + 13 * S, FS(), 0.85f, Dd > 0 ? FLinearColor(0.45f, 0.95f, 0.45f) : FLinearColor(1.f, 0.38f, 0.32f), 2);
			if (b) Prova = &A;
			if (Click() && In(BX, Y, BW, RH)) { EqListSel = k; Prova = &A; PvClickLista = true; } }
	}
	// ---- in basso: difesa, vita e le otto resistenze (con l'anteprima del cambio)
	{ float Res[GOLA_NELEM]; float Dif = 0.f; for (int32 e = 0; e < GOLA_NELEM; e++) Res[e] = 0.f;
	  for (const FGolaArmatura& A : P->Indossa) { Dif += A.DifesaTot(); for (int32 e = 0; e < GOLA_NELEM; e++) Res[e] += ResDi(A, e); }
	  float ResP[GOLA_NELEM]; float DifP = Dif; for (int32 e = 0; e < GOLA_NELEM; e++) ResP[e] = Res[e];
	  if (Prova) { DifP += Prova->DifesaTot() - (Ora ? Ora->DifesaTot() : 0.f); for (int32 e = 0; e < GOLA_NELEM; e++) ResP[e] += ResDi(*Prova, e) - (Ora ? ResDi(*Ora, e) : 0.f); }
	  const float BW = FMath::Min(W - 2 * LX, 900 * S), BX = (W - BW) * 0.5f, BY = H - 132 * S;
	  DrawRect(CpLinea, BX, BY - 8 * S, BW, 1);
	  Txt(TEXT("DIFESA"), BX, BY, FS(), 0.72f, CDim, 0, false); Txt(FString::Printf(TEXT("%.0f"), Dif), BX, BY + 14 * S, FM(), 1.6f, CGold);
	  if (Prova && FMath::Abs(DifP - Dif) >= 0.5f) Txt(FString::Printf(TEXT("→ %.0f"), DifP), BX + 52 * S, BY + 22 * S, FM(), 0.85f, DifP > Dif ? FLinearColor(0.45f, 0.95f, 0.45f) : FLinearColor(1.f, 0.38f, 0.32f));
	  Txt(TEXT("VITA"), BX, BY + 52 * S, FS(), 0.72f, CDim, 0, false); Txt(FString::Printf(TEXT("%d / %d"), (int32)P->HP, (int32)P->MaxHP), BX + 40 * S, BY + 49 * S, FS(), 0.9f, CText);
	  const float EX = BX + 150 * S, EW = (BW - 150 * S) / GOLA_NELEM;
	  for (int32 e = 0; e < GOLA_NELEM; e++) { const float X = EX + e * EW; const FLinearColor Ce = FGolaGear::ElemColore(e);
		Txt(FString(FGolaGear::ElemNome(e)).ToUpper(), X + EW * 0.5f, BY, FS(), 0.66f, Ce, 1, false);
		const float Bh = 44 * S, By = BY + 18 * S, Bx = X + EW * 0.5f - 5 * S; DrawRect(FLinearColor(0.12f, 0.11f, 0.11f, 0.9f), Bx, By, 10 * S, Bh); DrawRect(FLinearColor(1, 1, 1, 0.25f), Bx - 3 * S, By + Bh * 0.5f, 16 * S, 1);
		auto Riemp = [&](float R, FLinearColor C) { const float Hh = FMath::Clamp(R, -0.5f, 0.75f) / 0.75f * Bh * 0.5f; if (Hh >= 0.f) DrawRect(C, Bx, By + Bh * 0.5f - Hh, 10 * S, Hh); else DrawRect(FLinearColor(0.9f, 0.2f, 0.15f), Bx, By + Bh * 0.5f, 10 * S, -Hh); };
		Riemp(Res[e], Ce); if (Prova && FMath::Abs(ResP[e] - Res[e]) > 0.01f) { Riemp(ResP[e], FLinearColor(1, 1, 1, 0.35f)); Txt(FString::Printf(TEXT("%+.0f%%"), (ResP[e] - Res[e]) * 100.f), X + EW * 0.5f, By + Bh + 2 * S, FS(), 0.66f, ResP[e] > Res[e] ? FLinearColor(0.45f, 0.95f, 0.45f) : FLinearColor(1.f, 0.38f, 0.32f), 1, false); }
		else Txt(FString::Printf(TEXT("%.0f%%"), Res[e] * 100.f), X + EW * 0.5f, By + Bh + 2 * S, FS(), 0.66f, FMath::Abs(Res[e]) < 0.01f ? CDim : CText, 1, false); }
	}
	// ---- descrizione del pezzo mostrato
	const FGolaArmatura* Mostra = Prova ? Prova : Ora;
	if (Mostra) { FString Gm; for (const FGolaAccessorio& G : Mostra->Slot) Gm += G.Nome + TEXT("  ");
		Txt(FString::Printf(TEXT("%s   ·   gemme: %s"), *Mostra->Nome, Gm.IsEmpty() ? TEXT("nessuna") : *Gm), W * 0.5f, H - 158 * S, FS(), 0.8f, CText, 1); }
	// ---- tasti, come piccole etichette
	{ struct FPvT { const TCHAR* Kb; const TCHAR* Pad; const TCHAR* Cosa; };
	  const FPvT Tt[] = { { TEXT("Invio"), TEXT("A"), EqCol ? TEXT("Indossa") : (EqSel >= 7 ? TEXT("Armi") : TEXT("Scegli")) }, { TEXT("R"), TEXT("Y"), TEXT("Togli") }, { TEXT("F"), TEXT("X"), TEXT("Gemma") }, { TEXT("Canc"), TEXT("LT"), TEXT("Togli gemma") }, { TEXT("Z / C"), TEXT("Lev. destra"), TEXT("Ruota") }, { TEXT("Tab"), TEXT("LB / RB"), TEXT("Schede") }, { TEXT("Esc"), TEXT("B"), EqCol ? TEXT("Indietro") : TEXT("Chiudi") } };
	  float Tot = 0.f; for (const FPvT& T : Tt) Tot += TxtW(P->bPad ? T.Pad : T.Kb, FS(), 0.72f) + TxtW(T.Cosa, FS(), 0.78f) + 40 * S;
	  float X = (W - Tot) * 0.5f; const float Y = H - 34 * S;
	  for (const FPvT& T : Tt) { const FString Kk = P->bPad ? T.Pad : T.Kb; const float Kw = TxtW(Kk, FS(), 0.72f) + 12 * S;
		DrawRect(FLinearColor(0.9f, 0.86f, 0.78f, 0.9f), X, Y, Kw, 20 * S); Txt(Kk, X + Kw * 0.5f, Y + 2 * S, FS(), 0.72f, FLinearColor(0.05f, 0.04f, 0.04f), 1, false);
		Txt(T.Cosa, X + Kw + 6 * S, Y + 1 * S, FS(), 0.78f, CText); X += Kw + TxtW(T.Cosa, FS(), 0.78f) + 28 * S; } }
	// ---- azioni
	auto Indossa = [&](int32 BorsaIdx) { FGolaArmatura Nuova = P->ArmatureBorsa[BorsaIdx]; P->ArmatureBorsa.RemoveAt(BorsaIdx);
		if (FGolaArmatura* Vecchia = Pezzo(EqSel)) { P->ArmatureBorsa.Add(*Vecchia); *Vecchia = Nuova; } else P->Indossa.Add(Nuova);
		GM->Msg(FString::Printf(TEXT("Indossi %s."), *Nuova.Nome)); GolaSfx2D(this, TEXT("Cassa"), 0.5f, 1.2f); EqCol = 0; };
	if (PvEraLista && EqCol == 1 && Lista.IsValidIndex(EqListSel) && Prova && (Confirm() || PvClickLista)) { Indossa(Lista[EqListSel]); return; }
	if (JP({ EKeys::R, EKeys::Gamepad_FaceButton_Top }) && EqCol == 0 && EqSel < 7) if (FGolaArmatura* A = Pezzo(EqSel)) {
		if (P->ArmatureBorsa.Num() >= 30) GM->Msg(TEXT("La borsa delle armature è piena."));
		else { const FString Nm = A->Nome; P->ArmatureBorsa.Add(*A); for (int32 i = 0; i < P->Indossa.Num(); i++) if (&P->Indossa[i] == A) { P->Indossa.RemoveAt(i); break; } GM->Msg(FString::Printf(TEXT("Togli %s."), *Nm)); } }
	if (JP({ EKeys::F, EKeys::Gamepad_FaceButton_Left }) && EqCol == 0 && EqSel < 7) if (FGolaArmatura* A = Pezzo(EqSel)) {
		int32 Gi = -1; for (int32 i = 0; i < P->Borsa.Num(); i++) if (P->Borsa[i].bDaArmatura) { Gi = i; break; }
		if (Gi < 0) GM->Msg(TEXT("Non hai gemme da armatura nella borsa (si comprano dai gioiellieri)."));
		else if (A->Slot.Num() >= A->SlotN) GM->Msg(FString::Printf(TEXT("%s non ha slot liberi."), *A->Nome));
		else { A->Slot.Add(P->Borsa[Gi]); GM->Msg(FString::Printf(TEXT("%s incastonata in %s."), *P->Borsa[Gi].Nome, *A->Nome)); P->Borsa.RemoveAt(Gi); GolaSfx2D(this, TEXT("Pozione"), 0.5f, 1.4f); } }
	if (JP({ EKeys::Delete, EKeys::Gamepad_LeftTrigger }) && EqCol == 0 && EqSel < 7) if (FGolaArmatura* A = Pezzo(EqSel)) if (A->Slot.Num()) { P->Borsa.Add(A->Slot.Last()); GM->Msg(FString::Printf(TEXT("%s torna nella borsa."), *A->Slot.Last().Nome)); A->Slot.Pop(); }
	// ruota la vista: Z / C, levetta destra o trascinando col tasto destro
	{ float Rx = PC->GetInputAnalogKeyState(EKeys::Gamepad_RightX) + (Held({ EKeys::C }) ? 1.f : 0.f) - (Held({ EKeys::Z }) ? 1.f : 0.f);
	  static float PvUltX = -1.f; if (Held({ EKeys::RightMouseButton })) { if (PvUltX >= 0.f) GolaVistaRuota((Mouse.X - PvUltX) * 0.4f); PvUltX = Mouse.X; } else PvUltX = -1.f;
	  if (FMath::Abs(Rx) > 0.2f) GolaVistaRuota(Rx * 110.f * RealDt); }
	if (Back()) { if (EqCol == 1) EqCol = 0; else GM->CloseMenu(); }
}

// ---------------------------------------------------------------- MAPPA
// Città: una foto dall'alto (colori veri, senza ombre) scattata quando entri a Soglia, con i luoghi segnati.
// Gola: la pianta del piano scoperta finora (nebbia dove non sei stato), scale, forzieri e nemici visti.
FVector2D AGolaHUD::MappaUV(const FVector& L) const { return FVector2D(0.5f + (L.X - GCittaCX) / GCittaW, 0.5f - (L.Y - GCittaCY) / GCittaW); }   /* nord (+Y) in alto: la foto si disegna capovolta in V */
void AGolaHUD::MappaCattura() {
	if (!GetWorld()) return;
	if (!MappaRT) { MappaRT = NewObject<UTextureRenderTarget2D>(this); MappaRT->RenderTargetFormat = RTF_RGBA8; MappaRT->ClearColor = FLinearColor(0.05f, 0.05f, 0.06f, 1.f); MappaRT->InitAutoFormat(2048, 2048); MappaRT->UpdateResourceImmediate(true); }
	if (!IsValid(MappaCap)) { FActorSpawnParameters Sp; Sp.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		MappaCap = GetWorld()->SpawnActor<ASceneCapture2D>(FVector(GCittaCX, GCittaCY, 20000.f), FRotator(-90.f, -90.f, 0.f), Sp); }   // guarda in giù: a destra l'asse X, in basso l'asse Y (come la pianta dell'Abisso)
	if (!IsValid(MappaCap)) return;
	USceneCaptureComponent2D* C = MappaCap->GetCaptureComponent2D(); MappaCap->SetActorLocationAndRotation(FVector(GCittaCX, GCittaCY, 20000.f), FRotator(-90.f, -90.f, 0.f));   /* prospettiva dritta in giù da 200 m: l'ortografica (anche da 60 m) usciva vuota, solo il terreno */
	C->ProjectionType = ECameraProjectionMode::Perspective; C->FOVAngle = 2.f * FMath::RadiansToDegrees(FMath::Atan((GCittaW * 0.5f) / 20000.f)); C->TextureTarget = MappaRT; C->CaptureSource = ESceneCaptureSource::SCS_FinalColorLDR;
	C->bCaptureEveryFrame = false; C->bCaptureOnMovement = false; C->ShowFlags.SetFog(false); C->ShowFlags.SetAtmosphere(false); C->ShowFlags.SetVolumetricFog(false); C->ShowFlags.SetParticles(false);
	if (P) C->HiddenActors.AddUnique(P);
	C->CaptureScene(); MappaEta = 0.f; MappaPiano = GM ? GM->CurrentFloor : 0;
}
void AGolaHUD::MiniCitta(float W, float H) {   // la minimappa di Soglia (in alto a destra), ritagliata dalla foto dall'alto
	if (!GM || !P || GM->CurrentFloor != 0 || GM->InInterior()) return;
	MappaEta += RealDt; if (MappaPiano != 0 || !MappaRT || MappaEta > 90.f) MappaCattura(); if (!MappaRT) return;
	const float Sz = 170 * S, MX = W - 20 * S - Sz, MY = 20 * S, Fin = 6500.f / GCittaW;   // 65 m attorno a te
	const FVector2D U = MappaUV(P->GetActorLocation());
	Box(MX - 6 * S, MY - 6 * S, Sz + 12 * S, Sz + 12 * S, FLinearColor(0, 0, 0, 0.55f), CEdge);
	DrawTexture(MappaRT, MX, MY, Sz, Sz, U.X - Fin * 0.5f, 1.f - (U.Y - Fin * 0.5f), Fin, -Fin, FLinearColor(0.85f, 0.82f, 0.78f, 1.f));
	for (const FInteractable& I : GM->Interactables) if (IsValid(I.Actor)) { const FVector2D V = (MappaUV(I.Actor->GetActorLocation()) - U) / Fin + FVector2D(0.5f, 0.5f); if (V.X < 0.f || V.Y < 0.f || V.X > 1.f || V.Y > 1.f) continue; DrawRect(CGold, MX + V.X * Sz - 2 * S, MY + V.Y * Sz - 2 * S, 5 * S, 5 * S); }
	const float Yaw = FMath::DegreesToRadians(P->GetActorRotation().Yaw); const FVector2D C(MX + Sz * 0.5f, MY + Sz * 0.5f), F(FMath::Cos(Yaw), -FMath::Sin(Yaw)), Rt(-F.Y, F.X);
	DrawLine(C.X + F.X * 7 * S, C.Y + F.Y * 7 * S, C.X - F.X * 5 * S + Rt.X * 5 * S, C.Y - F.Y * 5 * S + Rt.Y * 5 * S, FLinearColor::White, 2.f); DrawLine(C.X + F.X * 7 * S, C.Y + F.Y * 7 * S, C.X - F.X * 5 * S - Rt.X * 5 * S, C.Y - F.Y * 5 * S - Rt.Y * 5 * S, FLinearColor::White, 2.f);
	Txt(TEXT("Soglia   ·   M: mappa"), MX + Sz, MY + Sz + 10 * S, FS(), 0.9f, CDim, 2);
}
void AGolaHUD::DrawMappa(float W, float H) {
	if (!P || !GM) return;
	DrawRect(FLinearColor(0, 0, 0, 0.82f), 0, 0, W, H); BarraSchede(W, 16);
	if (SchedaInput(16)) return;
	if (JP({ EKeys::Add, EKeys::Equals, EKeys::MouseScrollUp, EKeys::Gamepad_RightTrigger })) MappaZoom = FMath::Min(6.f, MappaZoom * 1.4f);
	if (JP({ EKeys::Subtract, EKeys::Hyphen, EKeys::MouseScrollDown, EKeys::Gamepad_LeftTrigger })) MappaZoom = FMath::Max(1.f, MappaZoom / 1.4f);
	const float Pan = 0.08f / MappaZoom; if (Left()) MappaPan.X -= Pan; if (Right()) MappaPan.X += Pan; if (Up()) MappaPan.Y -= Pan; if (Down()) MappaPan.Y += Pan;
	if (JP({ EKeys::C, EKeys::Gamepad_FaceButton_Top })) { MappaPan = FVector2D::ZeroVector; }
	const float Sz = FMath::Min(W - 80 * S, H - 140 * S), MX = (W - Sz) * 0.5f, MY = 56 * S;
	Box(MX - 8 * S, MY - 8 * S, Sz + 16 * S, Sz + 16 * S, FLinearColor(0.08f, 0.07f, 0.06f, 1.f), CGold);
	if (GM->CurrentFloor == 0 && !GM->InInterior()) {   // SOGLIA
		MappaEta += RealDt; if (MappaPiano != 0 || !MappaRT || MappaEta > 30.f) MappaCattura();
		const float Fin = 1.f / MappaZoom; const FVector2D Up0 = MappaUV(P->GetActorLocation()); FVector2D C0 = (MappaZoom > 1.01f ? Up0 : FVector2D(0.5f, 0.5f)) + MappaPan;
		C0.X = FMath::Clamp(C0.X, Fin * 0.5f, 1.f - Fin * 0.5f); C0.Y = FMath::Clamp(C0.Y, Fin * 0.5f, 1.f - Fin * 0.5f);
		const FVector2D O = C0 - FVector2D(Fin * 0.5f, Fin * 0.5f);
		if (MappaRT) DrawTexture(MappaRT, MX, MY, Sz, Sz, O.X, 1.f - O.Y, Fin, -Fin, FLinearColor(0.9f, 0.86f, 0.8f, 1.f));
		auto Scr = [&](const FVector& L) { const FVector2D V = (MappaUV(L) - O) / Fin; return FVector2D(MX + V.X * Sz, MY + V.Y * Sz); };
		auto Dentro = [&](const FVector2D& V) { return V.X >= MX && V.Y >= MY && V.X <= MX + Sz && V.Y <= MY + Sz; };
		TSet<FString> Fatti; TArray<FBox2D> MzEtich; TArray<TPair<FVector2D, FString>> MzPunti;
		for (const FInteractable& I : GM->Interactables) { if (!IsValid(I.Actor) || I.Label.IsEmpty()) continue; FString Lb = I.Label; int32 Cut; if (Lb.FindChar(TEXT('—'), Cut)) Lb = Lb.Left(Cut).TrimEnd(); if (Fatti.Contains(Lb)) continue; Fatti.Add(Lb);
			const FVector2D V = Scr(I.Actor->GetActorLocation()); if (!Dentro(V)) continue;
			DrawRect(FLinearColor(0, 0, 0, 0.8f), V.X - 4 * S, V.Y - 4 * S, 9 * S, 9 * S); DrawRect(CGold, V.X - 3 * S, V.Y - 3 * S, 7 * S, 7 * S);
			MzPunti.Add({ V, Lb }); MzEtich.Add(FBox2D(V - FVector2D(4 * S, 4 * S), V + FVector2D(5 * S, 5 * S))); }   // prima TUTTI i punti: prima i quadratini disegnati dopo coprivano le etichette ("Tam", "Ent" mozzate)
		for (const TPair<FVector2D, FString>& MzP : MzPunti) { const FVector2D V = MzP.Key; FString Lb = MzP.Value;
			{ if (Lb.Len() > 34) { int32 Pt; if (Lb.FindChar(TEXT('.'), Pt)) Lb = Lb.Left(Pt); }   /* "La gogna. Qui si espone..." -> solo il nome */
			  const float Tw = TxtW(Lb, FS(), 0.72f), Th = 16 * S; float Lx = V.X + 8 * S; if (Lx + Tw > MX + Sz - 4 * S) Lx = V.X - 8 * S - Tw;   /* non esce dal riquadro */
			  const FBox2D Rq(FVector2D(Lx - 2 * S, V.Y - 9 * S), FVector2D(Lx + Tw + 2 * S, V.Y - 9 * S + Th)); bool bOcc = false; for (const FBox2D& Q : MzEtich) if (Q.Intersect(Rq)) { bOcc = true; break; }
			  if (!bOcc) { MzEtich.Add(Rq); Txt(Lb, Lx, V.Y - 8 * S, FS(), 0.72f, FLinearColor::White); } } }   /* le etichette che si accavallano restano solo il punto: avvicina lo zoom per leggerle */
		{ const FVector2D V = Scr(GM->GolaVoragine); if (Dentro(V)) Txt(TEXT("ABISSO"), V.X, V.Y - 10 * S, FM(), 1.1f, FLinearColor(0.9f, 0.3f, 0.25f), 1); }
		const FVector2D Pv = Scr(P->GetActorLocation()); const float Yaw = FMath::DegreesToRadians(P->GetActorRotation().Yaw); const FVector2D F(FMath::Cos(Yaw), -FMath::Sin(Yaw)), Rt(-F.Y, F.X);
		if (Dentro(Pv)) { for (float T = 1.f; T <= 3.f; T += 1.f) { DrawLine(Pv.X + F.X * 10 * S, Pv.Y + F.Y * 10 * S, Pv.X - F.X * 7 * S + Rt.X * 7 * S, Pv.Y - F.Y * 7 * S + Rt.Y * 7 * S, FLinearColor::White, T); DrawLine(Pv.X + F.X * 10 * S, Pv.Y + F.Y * 10 * S, Pv.X - F.X * 7 * S - Rt.X * 7 * S, Pv.Y - F.Y * 7 * S - Rt.Y * 7 * S, FLinearColor::White, T); } }
		Txt(TEXT("SOGLIA"), MX + 14 * S, MY + 10 * S, FL(), 1.0f, CGold);
	} else if (!GolaHudNinnaAlFondo(GM) && GM->CurrentFloor > 0 && GM->Seen.Num() == GM->MapN * GM->MapN) {   // LA GOLA: la pianta scoperta finora
		const int32 N = GM->MapN; const float Cs = Sz * MappaZoom / N; const float px = P->GetActorLocation().X / GM->Tile + N / 2, py = P->GetActorLocation().Y / GM->Tile + N / 2;
		FVector2D C0 = MappaZoom > 1.01f ? FVector2D(px, py) / N : FVector2D(0.5f, 0.5f); C0 += MappaPan; const float Fin = 1.f / MappaZoom; C0.X = FMath::Clamp(C0.X, Fin * 0.5f, 1.f - Fin * 0.5f); C0.Y = FMath::Clamp(C0.Y, Fin * 0.5f, 1.f - Fin * 0.5f);
		const float OX = MX - (C0.X - Fin * 0.5f) * N * Cs, OY = MY - (C0.Y - Fin * 0.5f) * N * Cs;
		// la CARTINA: pergamena disegnata a mano, col terreno del bioma, l'inchiostro sui bordi, la roccia tratteggiata e il baratro
		CartaT -= RealDt; CartaAggiorna();
		if (CartaTex) DrawTexture(CartaTex, MX, MY, Sz, Sz, C0.X - Fin * 0.5f, C0.Y - Fin * 0.5f, Fin, Fin, FLinearColor::White);
		auto Vis = [&](FIntPoint T) { return T.X >= 0 && T.Y >= 0 && T.X < N && T.Y < N && GM->Seen[T.Y * N + T.X]; };
		auto Tl = [&](const FVector& L) { return FIntPoint(FMath::RoundToInt(L.X / GM->Tile) + N / 2, FMath::RoundToInt(L.Y / GM->Tile) + N / 2); };
		auto Pt = [&](FIntPoint T, FVector2D& Out) { Out = FVector2D(OX + (T.X + 0.5f) * Cs, OY + (T.Y + 0.5f) * Cs); return Out.X > MX + 6 * S && Out.Y > MY + 6 * S && Out.X < MX + Sz - 6 * S && Out.Y < MY + Sz - 6 * S; };
		const float Rm = FMath::Clamp(5.5f * S * FMath::Sqrt(MappaZoom), 5.f * S, 12.f * S);   // raggio dei simboli: crescono un po' con lo zoom
		FVector2D Q; TArray<TPair<FVector2D, FString>> Nomi;
		// la TANA del padrone: il contorno dell'arena e le spade incrociate
		if (GM->CurrentFloor % 10 == 0) { const FIntRect Ar = GM->ArenaRect(); if (Vis(GM->Lair) && Pt(GM->Lair, Q)) {
			const float X0 = OX + Ar.Min.X * Cs, Y0 = OY + Ar.Min.Y * Cs, X1 = OX + Ar.Max.X * Cs, Y1 = OY + Ar.Max.Y * Cs; const FLinearColor Rc(0.55f, 0.08f, 0.06f, 0.9f);
			for (float Tk : { 3.f, 1.5f }) { DrawLine(X0, Y0, X1, Y0, Rc, Tk * S); DrawLine(X1, Y0, X1, Y1, Rc, Tk * S); DrawLine(X1, Y1, X0, Y1, Rc, Tk * S); DrawLine(X0, Y1, X0, Y0, Rc, Tk * S); }
			SimboloMappa(8, Q.X, Q.Y, Rm * 1.5f); Nomi.Add({ Q, TEXT("La tana del padrone") }); } }
		// i SEGRETI e i luoghi utili trovati: pagine del diario, altari, fonti, mappe, bivacchi, punti di raccolta
		for (const FInteractable& I : GM->Interactables) { if (!IsValid(I.Actor)) continue; const FIntPoint T = Tl(I.Actor->GetActorLocation()); if (!Vis(T) || !Pt(T, Q)) continue;
			const FString& K = I.Kind;
			if (K.StartsWith(TEXT("pagina")) || K.StartsWith(TEXT("lore")) || K.StartsWith(TEXT("segreto")) || K.StartsWith(TEXT("altare")) || K == TEXT("mappa_piano") || K == TEXT("indizio_chiave")) SimboloMappa(4, Q.X, Q.Y, Rm * 0.9f);
			else if (K == TEXT("fire")) SimboloMappa(9, Q.X, Q.Y, Rm * 0.9f);
			else if (K.StartsWith(TEXT("raccolta:")) && MappaZoom > 1.9f) SimboloMappa(10, Q.X, Q.Y, Rm * 0.55f); }
		for (TActorIterator<AGolaChest> Ch(GetWorld()); Ch; ++Ch) if (!Ch->bOpened) { const FIntPoint T = Tl(Ch->GetActorLocation()); if (Vis(T) && Pt(T, Q)) SimboloMappa(3, Q.X, Q.Y, Rm * (Ch->bBig ? 1.f : 0.8f)); }
		const bool bPietra = GM->CurrentFloor % 5 == 0 || GM->CurrentFloor == 1;
		if (bPietra && Vis(GM->StairsUp) && Pt(GM->StairsUp, Q)) { SimboloMappa(1, Q.X, Q.Y, Rm); Nomi.Add({ Q, TEXT("Pietra del Ritorno") }); }
		if (GM->CordaSuAttore.IsValid() && Vis(GM->CordaSu) && Pt(GM->CordaSu, Q)) { SimboloMappa(1, Q.X, Q.Y, Rm); Nomi.Add({ Q, TEXT("Corda di risalita") }); }
		if (Vis(GM->StairsDown) && Pt(GM->StairsDown, Q)) { SimboloMappa(2, Q.X, Q.Y, Rm * 1.15f, Clock); Nomi.Add({ Q, GM->CurrentFloor >= 91 ? TEXT("La Bocca") : TEXT("Uscita") }); }
		// i MOSTRI: i comuni sono puntini, i più forti hanno il loro teschio (élite arancio, capi viola, PADRONI rossi con la corona e il nome)
		for (TActorIterator<AGolaFoe> Fo(GetWorld()); Fo; ++Fo) if (!Fo->bDead && Fo->bHostile && !Fo->bPhantom) { const FIntPoint T = Tl(Fo->GetActorLocation()); if (!Vis(T) || !Pt(T, Q)) continue;
			if (Fo->bBoss) { SimboloMappa(5, Q.X, Q.Y, Rm * 1.45f, Clock); if (!Fo->BossName.IsEmpty()) Nomi.Add({ Q, Fo->BossName }); }
			else if (Fo->bMini) { SimboloMappa(6, Q.X, Q.Y, Rm * 1.15f); if (!Fo->BossName.IsEmpty()) Nomi.Add({ Q, Fo->BossName }); }
			else if (Fo->bElite || Fo->NemesisIdx >= 0) SimboloMappa(7, Q.X, Q.Y, Rm * 0.85f);
			else if (!GM->bMappaPiano || FVector::DistSquared2D(Fo->GetActorLocation(), P->GetActorLocation()) < 4000.f * 4000.f) SimboloMappa(11, Q.X, Q.Y, Rm * 0.6f); }
		// i nomi (padroni, tana, uscita) con un cartiglio, senza accavallarsi
		{ TArray<FBox2D> Occ; Occ.Add(FBox2D(FVector2D(MX + 10 * S, MY + 8 * S), FVector2D(MX + 280 * S, MY + 52 * S))); Occ.Add(FBox2D(FVector2D(MX + Sz - 80 * S, MY), FVector2D(MX + Sz, MY + 80 * S)));   // il cartiglio del titolo e la rosa dei venti
		  for (const TPair<FVector2D, FString>& Nm : Nomi) { const float Tw = TxtW(Nm.Value, FS(), 0.75f); float Lx = Nm.Key.X + Rm + 6 * S; if (Lx + Tw > MX + Sz - 6 * S) Lx = Nm.Key.X - Rm - 6 * S - Tw;
			const FBox2D Rq(FVector2D(Lx - 4 * S, Nm.Key.Y - 10 * S), FVector2D(Lx + Tw + 4 * S, Nm.Key.Y + 9 * S)); bool bO = false; for (const FBox2D& Oq : Occ) if (Oq.Intersect(Rq)) { bO = true; break; } if (bO) continue; Occ.Add(Rq);
			DrawRect(FLinearColor(0.93f, 0.86f, 0.68f, 0.92f), Rq.Min.X, Rq.Min.Y, Rq.Max.X - Rq.Min.X, Rq.Max.Y - Rq.Min.Y); DrawRect(FLinearColor(0.3f, 0.2f, 0.1f, 0.9f), Rq.Min.X, Rq.Max.Y - 1.5f * S, Rq.Max.X - Rq.Min.X, 1.5f * S);
			Txt(Nm.Value, Lx, Nm.Key.Y - 9 * S, FS(), 0.75f, FLinearColor(0.2f, 0.1f, 0.05f), 0, false); } }
		// tu: la freccia d'inchiostro rosso
		{ const FVector2D Pc(OX + px * Cs, OY + py * Cs); const float Yw = FMath::DegreesToRadians(P->GetActorRotation().Yaw); const FVector2D Fv(FMath::Cos(Yw), FMath::Sin(Yw)), Rv(-Fv.Y, Fv.X); const float Ra = Rm * 1.3f;
		  const FVector2D A0 = Pc + Fv * Ra, A1 = Pc - Fv * Ra * 0.7f + Rv * Ra * 0.7f, A2 = Pc - Fv * Ra * 0.7f - Rv * Ra * 0.7f, A3 = Pc - Fv * Ra * 0.25f;
		  for (float Tk : { 5.f, 2.5f }) { const FLinearColor Ac = Tk > 3.f ? FLinearColor(0.95f, 0.9f, 0.75f) : FLinearColor(0.7f, 0.05f, 0.03f); DrawLine(A0.X, A0.Y, A1.X, A1.Y, Ac, Tk * S); DrawLine(A1.X, A1.Y, A3.X, A3.Y, Ac, Tk * S); DrawLine(A3.X, A3.Y, A2.X, A2.Y, Ac, Tk * S); DrawLine(A2.X, A2.Y, A0.X, A0.Y, Ac, Tk * S); } }
		// titolo a mano, rosa dei venti
		static const TCHAR* BioN[] = { TEXT("Le Cripte di Sale"), TEXT("Il Bosco Rovesciato"), TEXT("Il Lago degli Annegati"), TEXT("La Caldera Bianca"), TEXT("Il Mare Sepolto"), TEXT("La Pietra che Respira"), TEXT("Il Sole Nero"), TEXT("Il Tempo Rotto"), TEXT("Il Ventre"), TEXT("La Bocca") };
		const int32 BiM = FMath::Clamp((GM->CurrentFloor - 1) / 10, 0, 9);
		DrawRect(FLinearColor(0.93f, 0.86f, 0.68f, 0.9f), MX + 10 * S, MY + 8 * S, 270 * S, 44 * S); DrawRect(FLinearColor(0.35f, 0.22f, 0.1f, 1.f), MX + 10 * S, MY + 50 * S, 270 * S, 2 * S);
		Txt(FString::Printf(TEXT("PIANO %d"), GM->CurrentFloor), MX + 18 * S, MY + 8 * S, FM(), 1.f, FLinearColor(0.35f, 0.08f, 0.04f), 0, false);
		Txt(BioN[BiM], MX + 18 * S, MY + 31 * S, FS(), 0.8f, FLinearColor(0.25f, 0.15f, 0.08f), 0, false);
		{ const float Rx = MX + Sz - 46 * S, Ry = MY + 46 * S, Rr = 30 * S; const FLinearColor Ink(0.3f, 0.18f, 0.08f, 0.9f);   // rosa dei venti: il nord è in alto
		  Circle(Rx, Ry, Rr + 2 * S, FLinearColor(0.93f, 0.86f, 0.68f, 0.85f), 28); for (int32 k = 0; k < 8; k++) { const float A = k * PI / 4.f - PI * 0.5f; const float L = (k % 2 == 0) ? Rr : Rr * 0.55f; DrawLine(Rx, Ry, Rx + FMath::Cos(A) * L, Ry + FMath::Sin(A) * L, k == 0 ? FLinearColor(0.65f, 0.06f, 0.04f) : Ink, (k % 2 == 0 ? 2.5f : 1.2f) * S); }
		  Txt(TEXT("N"), Rx, Ry - Rr - 18 * S, FS(), 0.8f, FLinearColor(0.65f, 0.06f, 0.04f), 1, false); }
		// LEGENDA: si apre e si chiude (L / L3)
		if (JP({ EKeys::L, EKeys::Gamepad_LeftThumbstick })) bLegenda = !bLegenda;
		if (bLegenda) { static const TCHAR* Voci[] = { TEXT("Tu"), TEXT("Corda di risalita / Pietra"), TEXT("Uscita (porta o corda)"), TEXT("Forziere"), TEXT("Segreto / pagina / indizio"), TEXT("PADRONE (il più forte)"), TEXT("Capo del blocco"), TEXT("Élite o Nemesi"), TEXT("Tana del padrone"), TEXT("Bivacco"), TEXT("Punto di raccolta (zoom)"), TEXT("Mostro visto") };
			static const int32 Tipi[] = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11 };
			const float Lw = 290 * S, Lh = (36 + 12 * 24) * S, Lx = MX + Sz - Lw - 12 * S, Ly = MY + Sz - Lh - 12 * S;
			DrawRect(FLinearColor(0.15f, 0.1f, 0.05f, 0.6f), Lx + 4 * S, Ly + 5 * S, Lw, Lh); DrawRect(FLinearColor(0.93f, 0.86f, 0.68f, 0.97f), Lx, Ly, Lw, Lh); DrawRect(FLinearColor(0.35f, 0.22f, 0.1f, 1.f), Lx, Ly, Lw, 2 * S); DrawRect(FLinearColor(0.35f, 0.22f, 0.1f, 1.f), Lx, Ly + Lh - 2 * S, Lw, 2 * S);
			Txt(TEXT("LEGENDA"), Lx + Lw * 0.5f, Ly + 6 * S, FS(), 0.9f, FLinearColor(0.35f, 0.08f, 0.04f), 1, false);
			for (int32 i = 0; i < 12; i++) { const float Yy = Ly + (40 + i * 24) * S; const float Ix = Lx + 24 * S;
				if (Tipi[i] == 0) { const FVector2D Pc(Ix, Yy); for (float Tk : { 5.f, 2.5f }) { const FLinearColor Ac = Tk > 3.f ? FLinearColor(0.95f, 0.9f, 0.75f) : FLinearColor(0.7f, 0.05f, 0.03f); DrawLine(Pc.X, Pc.Y - 8 * S, Pc.X - 6 * S, Pc.Y + 6 * S, Ac, Tk * S); DrawLine(Pc.X, Pc.Y - 8 * S, Pc.X + 6 * S, Pc.Y + 6 * S, Ac, Tk * S); } }
				else if (Tipi[i] == 11) { Circle(Ix, Yy, 3.6f * S, FLinearColor(0.15f, 0.03f, 0.02f), 10); Circle(Ix, Yy, 2.6f * S, FLinearColor(0.75f, 0.12f, 0.08f), 10); }
				else SimboloMappa(Tipi[i], Ix, Yy, (Tipi[i] == 5 ? 9.f : 7.5f) * S);
				Txt(Voci[i], Lx + 46 * S, Yy - 9 * S, FS(), 0.78f, FLinearColor(0.2f, 0.12f, 0.06f), 0, false); } }
		else Txt(TEXT("L / L3: legenda"), MX + Sz - 10 * S, MY + Sz - 28 * S, FS(), 0.8f, FLinearColor(0.25f, 0.15f, 0.08f), 2, false);
	} else Txt(TEXT("Qui dentro non serve la mappa."), W * 0.5f, H * 0.5f, FM(), 1.1f, CDim, 1);
	Txt(TEXT("Rotella / + − / L2 R2: zoom   ·   frecce: sposta   ·   △ / C: torna su di te   ·   L1 R1: schede   ·   Indietro: chiudi"), W * 0.5f, H - 30 * S, FS(), 0.85f, CDim, 1);
	if (Back() || JP({ EKeys::M })) GM->CloseMenu();
}

// ---------------------------------------------------------------- MANINA (Dark Cloud): prende un oggetto e lo porta dall'altra parte
FVector2D AGolaHUD::CellaDC(float X, float Y, int32 Cols, int32 Rows, int32 N, int32 Sel) const {
	const float Sz = 64 * S, Gp = 8 * S; const int32 Per = Cols * Rows; Sel = FMath::Clamp(Sel, 0, FMath::Max(0, N - 1));
	const int32 First = N > Per ? FMath::Clamp((Sel / Cols - Rows + 1) * Cols, 0, ((N - 1) / Cols - Rows + 1) * Cols) : 0; const int32 k = Sel - First;
	return FVector2D(X + (k % Cols) * (Sz + Gp), Y + (k / Cols) * (Sz + Gp));
}
UTexture2D* AGolaHUD::TexUI(const FString& Nome) {
	if (UTexture2D** Tr = UITex.Find(Nome)) return *Tr; if (UITexMancanti.Contains(Nome)) return nullptr;
	const FString Path = FPaths::ProjectDir() / TEXT("Content_Raw/UI") / (Nome + TEXT(".png"));
	const FString Abs = FPaths::ConvertRelativePathToFull(Path);
	UTexture2D* Tx = FPaths::FileExists(Abs) ? FImageUtils::ImportFileAsTexture2D(Abs) : nullptr;
	if (!Tx) { TArray<uint8> Raw; if (FFileHelper::LoadFileToArray(Raw, *Abs)) Tx = FImageUtils::ImportBufferAsTexture2D(Raw); }   // seconda via: dal buffer
	UE_LOG(LogTemp, Warning, TEXT("[UI] %s: %s (%s)"), *Nome, Tx ? TEXT("caricata") : TEXT("NON caricata"), *Abs);
	if (!Tx) { UITexMancanti.Add(Nome); return nullptr; }
	Tx->Filter = TF_Trilinear; Tx->AddToRoot(); UITex.Add(Nome, Tx); return Tx;
}
void AGolaHUD::Manina(float X, float Y, bool bPresa, float Sz) {
	const float Bob = bPresa ? 0.f : 3.f * FMath::Sin(GetWorld()->GetRealTimeSeconds() * 6.f) * S; const float U = Sz / 64.f;
	if (UTexture2D* Mt = TexUI(bPresa ? TEXT("manina_presa") : TEXT("manina_punta"))) {   // la manina vera (guanto bianco alla Dark Cloud, resa in Blender): la punta del dito sulla casella
		ManinaPunta = FVector2D(15.f / 256.f, 105.f / 256.f);   // la punta dell'indice nel PNG reso in Blender (Content_Raw/UI/manina_punta.txt)
		const float Lato = Sz * 1.7f; const float Tx0 = X + Sz * 0.45f - Lato * ManinaPunta.X, Ty0 = Y + Sz * 0.5f + Bob - Lato * ManinaPunta.Y;
		DrawTexture(Mt, Tx0 + 3.f * S, Ty0 + 4.f * S, Lato, Lato, 0, 0, 1, 1, FLinearColor(0, 0, 0, 0.35f), BLEND_Translucent);   // ombra
		DrawTexture(Mt, Tx0, Ty0, Lato, Lato, 0, 0, 1, 1, FLinearColor::White, BLEND_Translucent); return; }
	const float HX = X + Sz * 0.55f, HY = Y + Sz * 0.5f + Bob;   // la mano guanto bianco col bordo nero, l'indice che punta alla casella
	auto R = [&](float x, float y, float w, float h) { DrawRect(FLinearColor(0, 0, 0, 1), HX + (x - 1.5f) * U, HY + (y - 1.5f) * U, (w + 3.f) * U, (h + 3.f) * U); };
	auto Wt = [&](float x, float y, float w, float h) { DrawRect(FLinearColor(1, 1, 1, 1), HX + x * U, HY + y * U, w * U, h * U); };
	if (bPresa) { R(0, 4, 26, 20); R(2, 0, 6, 6); R(9, -1, 6, 7); R(16, 0, 6, 6); Wt(0, 4, 26, 20); Wt(2, 0, 6, 6); Wt(9, -1, 6, 7); Wt(16, 0, 6, 6); }   // pugno chiuso: tiene l'oggetto
	else { R(-14, -6, 18, 7); R(2, -4, 22, 22); R(22, 2, 7, 12); Wt(-14, -6, 18, 7); Wt(2, -4, 22, 22); Wt(22, 2, 7, 12); DrawRect(FLinearColor(0.75f, 0.75f, 0.8f), HX + 6 * U, HY + 4 * U, 16 * U, 2 * U); DrawRect(FLinearColor(0.75f, 0.75f, 0.8f), HX + 6 * U, HY + 10 * U, 16 * U, 2 * U); }
}

// ============================================================================
//  MINIMAPPA ROTONDA (riferimenti di Brendon, 8 nov: "Remnants Minimap" ed Elder Scrolls Online)
//  Disco che RUOTA con la visuale (la tua freccia resta ferma, puntata in alto), stile pergamena e inchiostro,
//  punti cardinali sul bordo che girano con la mappa, cornice diversa per ogni bioma, nome della zona sotto.
//  La texture si ridisegna già ruotata e ritagliata a cerchio pixel per pixel (Canvas non sa ritagliare).
// ============================================================================
// colori del terreno e della roccia per bioma (minimappa e cartina) e rumore "pittorico" ancorato al mondo
static const FLinearColor GolaTerraBio[10] = { FLinearColor(0.88f, 0.84f, 0.74f), FLinearColor(0.62f, 0.68f, 0.45f), FLinearColor(0.62f, 0.7f, 0.72f), FLinearColor(0.92f, 0.93f, 0.95f), FLinearColor(0.58f, 0.7f, 0.76f),
	FLinearColor(0.66f, 0.68f, 0.58f), FLinearColor(0.95f, 0.88f, 0.6f), FLinearColor(0.74f, 0.7f, 0.64f), FLinearColor(0.82f, 0.55f, 0.52f), FLinearColor(0.62f, 0.5f, 0.58f) };
static const FLinearColor GolaRocciaBio[10] = { FLinearColor(0.62f, 0.56f, 0.46f), FLinearColor(0.38f, 0.32f, 0.2f), FLinearColor(0.36f, 0.42f, 0.44f), FLinearColor(0.55f, 0.36f, 0.25f), FLinearColor(0.34f, 0.4f, 0.42f),
	FLinearColor(0.42f, 0.42f, 0.36f), FLinearColor(0.12f, 0.1f, 0.1f), FLinearColor(0.48f, 0.44f, 0.4f), FLinearColor(0.45f, 0.18f, 0.18f), FLinearColor(0.25f, 0.16f, 0.22f) };
static float GolaHashM(int32 X, int32 Y) { uint32 H = (uint32)(X * 374761393 + Y * 668265263); H = (H ^ (H >> 13)) * 1274126177u; return ((H ^ (H >> 16)) & 1023) / 1023.f; }
static float GolaRumM(float X, float Y) { const int32 X0 = FMath::FloorToInt(X), Y0 = FMath::FloorToInt(Y); const float Ax = FMath::SmoothStep(0.f, 1.f, X - X0), Ay = FMath::SmoothStep(0.f, 1.f, Y - Y0);
	return FMath::Lerp(FMath::Lerp(GolaHashM(X0, Y0), GolaHashM(X0 + 1, Y0), Ax), FMath::Lerp(GolaHashM(X0, Y0 + 1), GolaHashM(X0 + 1, Y0 + 1), Ax), Ay); }
static float GolaPittura(float X, float Y) { return GolaRumM(X * 0.35f, Y * 0.35f) * 0.5f + GolaRumM(X * 1.1f, Y * 1.1f) * 0.3f + GolaRumM(X * 3.3f, Y * 3.3f) * 0.2f; }   // pennellate a tre scale

// (12 nov, ottimizzazione) il rumore delle pennellate si calcola UNA volta per piano (3 campioni per casella), non 16000 volte ogni 0,08 s
static int32 GMiniPiano = -999; static TArray<float> GMiniPt, GMiniCh, GMiniEr; static constexpr int32 GMiniK = 3;
// nemici e casse per la minimappa: cercati due volte al secondo, non a ogni fotogramma
static TArray<TWeakObjectPtr<AGolaFoe>> GMiniFoes; static TArray<TWeakObjectPtr<AGolaChest>> GMiniChests; static double GMiniListeT = 0.0;
void AGolaHUD::DrawMinimappaRotonda(float W, float H) {
	if (!GM || !P) return; const int32 N = GM->MapN; if (GM->Seen.Num() != N * N || GM->Map.Num() != N * N) return;
	const int32 NK = N * GMiniK;
	if (GMiniPiano != GM->CurrentFloor || GMiniPt.Num() != NK * NK) { GMiniPiano = GM->CurrentFloor; GMiniPt.SetNumUninitialized(NK * NK); GMiniCh.SetNumUninitialized(NK * NK); GMiniEr.SetNumUninitialized(NK * NK);
		for (int32 y = 0; y < NK; y++) for (int32 x = 0; x < NK; x++) { const float Wx = (x + 0.5f) / GMiniK, Wy = (y + 0.5f) / GMiniK; const int32 K = y * NK + x;
			GMiniPt[K] = GolaPittura(Wx, Wy); GMiniCh[K] = GolaRumM(Wx * 1.6f, Wy * 1.6f); GMiniEr[K] = GolaRumM(Wx * 2.5f, Wy * 2.5f); } }
	auto Camp = [&](const TArray<float>& A, float Wx, float Wy) { return A[FMath::Clamp(FMath::FloorToInt(Wy * GMiniK), 0, NK - 1) * NK + FMath::Clamp(FMath::FloorToInt(Wx * GMiniK), 0, NK - 1)]; };
	if (FPlatformTime::Seconds() >= GMiniListeT) { GMiniListeT = FPlatformTime::Seconds() + 0.5; GMiniFoes.Reset(); GMiniChests.Reset();
		for (TActorIterator<AGolaFoe> F(GetWorld()); F; ++F) GMiniFoes.Add(*F); for (TActorIterator<AGolaChest> C(GetWorld()); C; ++C) GMiniChests.Add(*C); }
	const int32 T = 128; const float VR = 24.f;   // lato della texture, raggio visto in caselle
	const float Rad = GolaHudRaggioMappa(H, S), Cx = W - 26.f * S - Rad, Cy = 26.f * S + Rad;
	APlayerController* PCm = GetOwningPlayerController(); const float Yaw = PCm ? PCm->GetControlRotation().Yaw : P->GetActorRotation().Yaw;
	const float Ya = FMath::DegreesToRadians(Yaw); const FVector2D Fw(FMath::Cos(Ya), FMath::Sin(Ya)), Rt(-FMath::Sin(Ya), FMath::Cos(Ya));
	const FVector PL = P->GetActorLocation(); const float Pfx = PL.X / GM->Tile + N / 2, Pfy = PL.Y / GM->Tile + N / 2;   // posizione in caselle (con la frazione: scorre liscia)
	if (!RotTex) { RotTex = UTexture2D::CreateTransient(T, T, PF_B8G8R8A8); if (RotTex) { RotTex->Filter = TF_Bilinear; RotTex->SRGB = true; RotTex->UpdateResource(); } }
	RotT -= RealDt;
	if (RotTex && (RotT <= 0.f || FMath::Abs(FMath::FindDeltaAngleDegrees(RotYaw, Yaw)) > 2.5f)) { RotT = 0.15f; RotYaw = Yaw;
		FTexture2DMipMap& Mip = RotTex->GetPlatformData()->Mips[0]; FColor* Px = static_cast<FColor*>(Mip.BulkData.Lock(LOCK_READ_WRITE));
		if (Px) { auto Cella = [&](int32 X, int32 Y) -> int32 { if (X < 0 || Y < 0 || X >= N || Y >= N) return -1; const int32 K = Y * N + X; if (GM->VoidMap.Num() == N * N && GM->VoidMap[K]) return GM->Seen[K] ? 3 : 0; return GM->Seen[K] ? (GM->Map[K] != 0 ? 2 : 1) : 0; };   // 3 baratro, 2 calpestabile visto, 1 muro visto, 0 ignoto
			for (int32 y = 0; y < T; y++) for (int32 x = 0; x < T; x++) {
				const float U = (x + 0.5f) / T * 2.f - 1.f, V = (y + 0.5f) / T * 2.f - 1.f; const float R2 = U * U + V * V; FColor& O = Px[y * T + x];
				if (R2 > 1.f) { O = FColor(0, 0, 0, 0); continue; }   // fuori dal disco: trasparente
				const float Ox = (Fw.X * -V + Rt.X * U) * VR, Oy = (Fw.Y * -V + Rt.Y * U) * VR;   // in alto = dove guardi
				const int32 Tx = FMath::FloorToInt(Pfx + Ox + 0.5f), Ty = FMath::FloorToInt(Pfy + Oy + 0.5f); const int32 C = Cella(Tx, Ty);
				FLinearColor L; const float Wx = Pfx + Ox, Wy = Pfy + Oy; const float Pt = Camp(GMiniPt, Wx, Wy);   // pennellate ancorate al mondo: girano con la mappa
				const int32 BiP = FMath::Clamp((GM->CurrentFloor - 1) / 10, 0, 9);
				if (C == 2) { const bool bBordo = Cella(Tx + 1, Ty) == 1 || Cella(Tx - 1, Ty) == 1 || Cella(Tx, Ty + 1) == 1 || Cella(Tx, Ty - 1) == 1;
					L = GolaTerraBio[BiP] * (0.78f + 0.32f * Pt); if (bBordo) L *= 0.72f;   // il sentiero dipinto, più scuro dove tocca la roccia
					if (BiP == 1 && Camp(GMiniEr, Wx, Wy) > 0.82f) L = FLinearColor(0.2f, 0.28f, 0.12f); }   // ciuffi d'erba nel Bosco
				else if (C == 1) { L = GolaRocciaBio[BiP] * (0.55f + 0.45f * Pt); const float Ch = Camp(GMiniCh, Wx, Wy); if (Ch > 0.62f) L *= 0.7f; }   // roccia a macchie (come chiome viste dall'alto)
				else if (C == 3) { L = GolaRocciaBio[BiP] * (0.3f + 0.2f * Pt); if (FMath::Frac((Wx + Wy) * 1.5f) < 0.3f) L *= 0.6f; }   // l'affaccio sul baratro: dirupo tratteggiato
				else L = FLinearColor(0.16f, 0.12f, 0.08f) * (0.8f + 0.4f * Pt);   // non esplorato: buio dipinto
				const float Vig = FMath::Clamp(1.15f - R2 * 0.45f, 0.f, 1.f); L *= Vig;   // vignettatura verso il bordo
				O = L.ToFColor(true); O.A = 245; } }
		Mip.BulkData.Unlock(); RotTex->UpdateResource(); }
	// cornice: colori per bioma (Cripte, Bosco, Lago, Caldera, Mare, Pietra, Sole Nero, Tempo, Ventre, Bocca) — una per zona, come nel riferimento
	static const FLinearColor Cornici[10][2] = { { FLinearColor(0.78f, 0.75f, 0.68f), FLinearColor(0.35f, 0.33f, 0.3f) }, { FLinearColor(0.35f, 0.42f, 0.22f), FLinearColor(0.18f, 0.12f, 0.07f) },
		{ FLinearColor(0.3f, 0.6f, 0.75f), FLinearColor(0.08f, 0.14f, 0.2f) }, { FLinearColor(0.95f, 0.42f, 0.15f), FLinearColor(0.85f, 0.88f, 0.92f) }, { FLinearColor(0.15f, 0.45f, 0.5f), FLinearColor(0.6f, 0.5f, 0.3f) },
		{ FLinearColor(0.45f, 0.43f, 0.4f), FLinearColor(0.2f, 0.19f, 0.18f) }, { FLinearColor(0.9f, 0.7f, 0.25f), FLinearColor(0.05f, 0.04f, 0.06f) }, { FLinearColor(0.72f, 0.6f, 0.35f), FLinearColor(0.25f, 0.18f, 0.1f) },
		{ FLinearColor(0.6f, 0.12f, 0.15f), FLinearColor(0.25f, 0.05f, 0.06f) }, { FLinearColor(0.12f, 0.1f, 0.12f), FLinearColor(0.55f, 0.05f, 0.1f) } };
	const int32 Bi = FMath::Clamp((GM->CurrentFloor - 1) / 10, 0, 9); const FLinearColor Cf = Cornici[Bi][0], Cs = Cornici[Bi][1];
	Circle(Cx + 3 * S, Cy + 5 * S, Rad + 14 * S, FLinearColor(0, 0, 0, 0.45f), 48);   // ombra
	Circle(Cx, Cy, Rad + 13 * S, Cs, 48); Circle(Cx, Cy, Rad + 10 * S, Cf, 48); Circle(Cx, Cy, Rad + 3 * S, Cs, 48);   // anelli della cornice
	if (RotTex) DrawTexture(RotTex, Cx - Rad, Cy - Rad, 2 * Rad, 2 * Rad, 0.f, 0.f, 1.f, 1.f, FLinearColor::White, BLEND_Translucent);
	for (int32 k = 0; k < 24; k++) { const float A = k * 2.f * PI / 24.f; const float R0 = Rad + 4 * S, R1 = Rad + (k % 6 == 0 ? 11.f : 8.f) * S;   // tacche sulla cornice
		DrawLine(Cx + FMath::Cos(A) * R0, Cy + FMath::Sin(A) * R0, Cx + FMath::Cos(A) * R1, Cy + FMath::Sin(A) * R1, Cs, k % 6 == 0 ? 2.f * S : 1.f * S); }
	// dove sta una cosa del mondo sul disco (null se fuori)
	auto SuDisco = [&](const FVector& L, FVector2D& Out, bool bBloccaAlBordo) { const float Dx = L.X / GM->Tile + N / 2 - Pfx, Dy = L.Y / GM->Tile + N / 2 - Pfy;
		float U = (Dx * Rt.X + Dy * Rt.Y) / VR, V = -(Dx * Fw.X + Dy * Fw.Y) / VR; const float Lg = FMath::Sqrt(U * U + V * V);
		if (Lg > 0.9f) { if (!bBloccaAlBordo) return false; U *= 0.9f / Lg; V *= 0.9f / Lg; } Out = FVector2D(Cx + U * Rad, Cy + V * Rad); return true; };
	auto Visto = [&](const FVector& L) { const int32 X = FMath::RoundToInt(L.X / GM->Tile) + N / 2, Y = FMath::RoundToInt(L.Y / GM->Tile) + N / 2; return X >= 0 && Y >= 0 && X < N && Y < N && GM->Seen[Y * N + X]; };
	FVector2D Q;
	for (const TWeakObjectPtr<AGolaChest>& Cw : GMiniChests) if (AGolaChest* C = Cw.Get()) if (!C->bOpened && Visto(C->GetActorLocation()) && SuDisco(C->GetActorLocation(), Q, false)) SimboloMappa(3, Q.X, Q.Y, (C->bBig ? 5.5f : 4.5f) * S);
	for (const TWeakObjectPtr<AGolaFoe>& Fw2 : GMiniFoes) if (AGolaFoe* F = Fw2.Get()) if (!F->bDead && F->bHostile && Visto(F->GetActorLocation()) && SuDisco(F->GetActorLocation(), Q, false)) { const bool bB = F->bBoss || F->bMini;
		if (!bB && GM->bMappaPiano && FVector::DistSquared2D(F->GetActorLocation(), PL) > 4000.f * 4000.f) continue;   // la mappa del piano mostra padroni e casse, non ogni mostro
		if (bB) SimboloMappa(F->bBoss ? 5 : 6, Q.X, Q.Y, (F->bBoss ? 6.5f : 5.5f) * S, Clock);   // il teschio del padrone (con la corona) o del capo
		else if (F->bElite) SimboloMappa(7, Q.X, Q.Y, 4.5f * S);
		else SimboloMappa(11, Q.X, Q.Y, 3.6f * S); }
	for (int32 s = 0; s < 2; s++) { const bool bPiet = GM->CurrentFloor % 5 == 0 || GM->CurrentFloor == 1; if (s == 1 && !bPiet && !GM->CordaSuAttore.IsValid()) continue;
		const FIntPoint St = s == 0 ? GM->StairsDown : (bPiet ? GM->StairsUp : GM->CordaSu); if (!GM->Seen.IsValidIndex(St.Y * N + St.X) || !GM->Seen[St.Y * N + St.X]) continue;
		if (SuDisco(GM->TileToWorld(St), Q, s == 0)) SimboloMappa(s == 0 ? 2 : 1, Q.X, Q.Y, 6.f * S, Clock); }   // l'uscita già vista resta sul bordo, come una bussola
	// le ORME DEL PORTATORE: per due minuti un segnalino dorato indica chi ha la chiave (sul bordo se è lontano)
	if (GM->KeyHintT > 0.f) { GM->KeyHintT -= RealDt; for (TActorIterator<AGolaFoe> F(GetWorld()); F; ++F) if (F->bCarriesKey && !F->bDead && SuDisco(F->GetActorLocation(), Q, true)) {
		const float Pu = 1.f + 0.25f * FMath::Sin(Clock * 6.f); Circle(Q.X, Q.Y, 7.f * S * Pu, FLinearColor(0.15f, 0.1f, 0.02f), 12); Circle(Q.X, Q.Y, 5.f * S * Pu, FLinearColor(1.f, 0.8f, 0.25f), 12); break; } }
	// punti cardinali che girano con la mappa (nord = -Y, come la mappa della città)
	static const TCHAR* Card[4] = { TEXT("N"), TEXT("E"), TEXT("S"), TEXT("O") }; static const FVector2D CardDir[4] = { FVector2D(0, -1), FVector2D(1, 0), FVector2D(0, 1), FVector2D(-1, 0) };
	for (int32 c = 0; c < 4; c++) { const float U = CardDir[c].X * Rt.X + CardDir[c].Y * Rt.Y, V = -(CardDir[c].X * Fw.X + CardDir[c].Y * Fw.Y); const float Lg = FMath::Max(0.001f, FMath::Sqrt(U * U + V * V));
		const float Bx = Cx + U / Lg * (Rad + 6 * S), By = Cy + V / Lg * (Rad + 6 * S); Circle(Bx, By, 9 * S, Cs, 14); Circle(Bx, By, 7.5f * S, c == 0 ? FLinearColor(0.6f, 0.1f, 0.08f) : FLinearColor(0.12f, 0.1f, 0.08f), 14);
		Txt(Card[c], Bx, By - 8 * S, FS(), 0.8f, FLinearColor(0.95f, 0.9f, 0.8f), 1); }
	// la tua freccia, ferma al centro e puntata in alto
	if (UTexture2D* Cu = TexUI(TEXT("Mappa/cursore"))) { const float Lt = 26.f * S; DrawTexture(Cu, Cx - Lt * 0.5f, Cy - Lt * 0.5f, Lt, Lt, 0, 0, 1, 1, FLinearColor::White, BLEND_Translucent); }
	else { const FVector2D A0(Cx, Cy - 9 * S), A1(Cx - 6 * S, Cy + 6 * S), A2(Cx + 6 * S, Cy + 6 * S), A3(Cx, Cy + 2 * S);
	  for (float Tk : { 4.f, 2.f }) { const FLinearColor Ac = Tk > 3.f ? FLinearColor(0.15f, 0.1f, 0.05f) : FLinearColor(1.f, 0.85f, 0.4f); DrawLine(A0.X, A0.Y, A1.X, A1.Y, Ac, Tk * S); DrawLine(A1.X, A1.Y, A3.X, A3.Y, Ac, Tk * S); DrawLine(A3.X, A3.Y, A2.X, A2.Y, Ac, Tk * S); DrawLine(A2.X, A2.Y, A0.X, A0.Y, Ac, Tk * S); } }
	// sotto: nome della zona, piano e chiave
	static const TCHAR* Bio[] = { TEXT("Le Cripte di Sale"), TEXT("Il Bosco Rovesciato"), TEXT("Il Lago degli Annegati"), TEXT("La Caldera Bianca"), TEXT("Il Mare Sepolto"), TEXT("La Pietra che Respira"), TEXT("Il Sole Nero"), TEXT("Il Tempo Rotto"), TEXT("Il Ventre"), TEXT("La Bocca") };
	Txt(Bio[Bi], Cx, Cy + Rad + 16 * S, FS(), 0.95f, FLinearColor(0.95f, 0.88f, 0.7f), 1);
	Txt(FString::Printf(TEXT("Piano %d   ·   chiave: %s"), GM->CurrentFloor, P->bHasFloorKey ? TEXT("sì") : TEXT("no")), Cx, Cy + Rad + 36 * S, FS(), 0.85f, P->bHasFloorKey ? CGold : CDim, 1);
}
// LA CARTINA DEL PIANO: 4 pixel per casella, bordi morbidi (campo interpolato), terreno e roccia col carattere del bioma,
// inchiostro sui contorni, tratteggio sulla roccia, il baratro con i cerchi che scendono, la carta macchiata e bruciata ai bordi
void AGolaHUD::CartaAggiorna() {
	if (!GM) return; const int32 N = GM->MapN; if (GM->Seen.Num() != N * N || GM->Map.Num() != N * N) return;
	int32 Visti = 0; for (uint8 Sv : GM->Seen) Visti += Sv ? 1 : 0;
	if (CartaTex && CartaPiano == GM->CurrentFloor && (Visti == CartaVisti || CartaT > 0.f)) return;
	CartaT = 0.4f; CartaVisti = Visti; CartaPiano = GM->CurrentFloor;
	const int32 Kp = 4, T = N * Kp;
	if (!CartaTex) { CartaTex = UTexture2D::CreateTransient(T, T, PF_B8G8R8A8); if (!CartaTex) return; CartaTex->Filter = TF_Bilinear; CartaTex->SRGB = true; CartaTex->UpdateResource(); }
	const int32 Bi = FMath::Clamp((GM->CurrentFloor - 1) / 10, 0, 9);
	// per bioma: terreno, roccia, tocco speciale (0 niente, 1 alberelli, 2 onde, 3 neve, 4 crepe, 5 venature di carne)
	static const FLinearColor Terra[10] = { FLinearColor(0.88f, 0.84f, 0.74f), FLinearColor(0.62f, 0.68f, 0.45f), FLinearColor(0.62f, 0.7f, 0.72f), FLinearColor(0.92f, 0.93f, 0.95f), FLinearColor(0.58f, 0.7f, 0.76f),
		FLinearColor(0.66f, 0.68f, 0.58f), FLinearColor(0.95f, 0.88f, 0.6f), FLinearColor(0.74f, 0.7f, 0.64f), FLinearColor(0.82f, 0.55f, 0.52f), FLinearColor(0.62f, 0.5f, 0.58f) };
	static const FLinearColor Roccia[10] = { FLinearColor(0.62f, 0.56f, 0.46f), FLinearColor(0.38f, 0.32f, 0.2f), FLinearColor(0.36f, 0.42f, 0.44f), FLinearColor(0.55f, 0.36f, 0.25f), FLinearColor(0.34f, 0.4f, 0.42f),
		FLinearColor(0.42f, 0.42f, 0.36f), FLinearColor(0.12f, 0.1f, 0.1f), FLinearColor(0.48f, 0.44f, 0.4f), FLinearColor(0.45f, 0.18f, 0.18f), FLinearColor(0.25f, 0.16f, 0.22f) };
	static const int32 Tocco[10] = { 0, 1, 2, 3, 2, 4, 4, 4, 5, 5 };
	const FLinearColor Carta(0.86f, 0.78f, 0.6f), Ink(0.22f, 0.13f, 0.07f);
	auto Cam = [&](int32 X, int32 Y) -> float { if (X < 0 || Y < 0 || X >= N || Y >= N) return 0.f; const int32 Kk = Y * N + X; return (GM->Seen[Kk] && GM->Map[Kk] != 0) ? 1.f : 0.f; };
	auto Vuo = [&](int32 X, int32 Y) -> float { if (X < 0 || Y < 0 || X >= N || Y >= N || GM->VoidMap.Num() != N * N) return 0.f; const int32 Kk = Y * N + X; return (GM->Seen[Kk] && GM->VoidMap[Kk]) ? 1.f : 0.f; };
	auto Nota = [&](int32 X, int32 Y) -> float { if (X < 0 || Y < 0 || X >= N || Y >= N) return 0.f; return GM->Seen[Y * N + X] ? 1.f : 0.f; };
	auto Bil = [&](auto&& Fn, float Fx, float Fy) { const int32 X0 = FMath::FloorToInt(Fx), Y0 = FMath::FloorToInt(Fy); const float Ax = Fx - X0, Ay = Fy - Y0;
		return FMath::Lerp(FMath::Lerp(Fn(X0, Y0), Fn(X0 + 1, Y0), Ax), FMath::Lerp(Fn(X0, Y0 + 1), Fn(X0 + 1, Y0 + 1), Ax), Ay); };
	auto Hash = [](int32 X, int32 Y) { uint32 H = (uint32)(X * 374761393 + Y * 668265263); H = (H ^ (H >> 13)) * 1274126177u; return ((H ^ (H >> 16)) & 1023) / 1023.f; };
	auto Rumore = [&](float X, float Y) { const int32 X0 = FMath::FloorToInt(X), Y0 = FMath::FloorToInt(Y); const float Ax = X - X0, Ay = Y - Y0;
		return FMath::Lerp(FMath::Lerp(Hash(X0, Y0), Hash(X0 + 1, Y0), Ax), FMath::Lerp(Hash(X0, Y0 + 1), Hash(X0 + 1, Y0 + 1), Ax), Ay); };
	FTexture2DMipMap& Mip = CartaTex->GetPlatformData()->Mips[0]; FColor* Px = static_cast<FColor*>(Mip.BulkData.Lock(LOCK_READ_WRITE)); if (!Px) return;
	for (int32 y = 0; y < T; y++) for (int32 x = 0; x < T; x++) {
		const float Fx = (x + 0.5f) / Kp - 0.5f, Fy = (y + 0.5f) / Kp - 0.5f;   // centro casella = intero
		const float Fibra = Rumore(x * 0.11f, y * 0.11f) * 0.6f + Rumore(x * 0.03f, y * 0.03f) * 0.4f;   // macchie e fibre della carta
		FLinearColor L = Carta * (0.88f + 0.18f * Fibra);
		const float Kn = Bil(Nota, Fx, Fy), Kw = Bil(Cam, Fx, Fy), Kv = Bil(Vuo, Fx, Fy);
		if (Kn > 0.25f) {
			if (Kv > 0.5f) {   // l'affaccio sul baratro: un dirupo disegnato a penna (tratteggio fitto incrociato), non un buco nero
				L = FMath::Lerp(L, Roccia[Bi] * 0.55f, 0.7f); if (((x + y) % 3) == 0 || ((x - y + 3000) % 3) == 0) L *= 0.55f;
				if (FMath::Abs(Kv - 0.5f) < 0.13f) L = Ink; }
			else if (Kw > 0.5f) {   // il terreno percorribile
				L = FMath::Lerp(L, Terra[Bi], 0.75f) * (0.92f + 0.12f * Rumore(x * 0.25f, y * 0.25f));
				const int32 Tc = Tocco[Bi]; const float Hh = Hash(x / 3, y / 3);
				if (Tc == 1 && Hh > 0.985f) L = FLinearColor(0.2f, 0.32f, 0.12f);                       // alberelli
				else if (Tc == 2 && FMath::Abs(FMath::Sin(x * 0.5f + FMath::Sin(y * 0.2f) * 2.f)) < 0.06f && Hh > 0.6f) L *= 0.82f;   // onde
				else if (Tc == 3 && Hh > 0.97f) L = FLinearColor::White;                                  // neve
				else if (Tc == 4 && Rumore(x * 0.08f, y * 0.08f) > 0.48f && Rumore(x * 0.08f, y * 0.08f) < 0.5f) L *= 0.7f;   // crepe
				else if (Tc == 5 && FMath::Abs(Rumore(x * 0.05f, y * 0.05f) - 0.5f) < 0.012f) L = FLinearColor(0.55f, 0.1f, 0.12f);   // vene
				if (FMath::Abs(Kw - 0.5f) < 0.13f) L = Ink; }   // l'inchiostro del contorno
			else {   // la roccia: tratteggio a penna, più fitto vicino ai corridoi
				L = FMath::Lerp(L, Roccia[Bi], 0.55f); const bool bTr = ((x + y) % 5) == 0; if (bTr && Kw > 0.02f) L *= 0.62f; else if (bTr) L *= 0.85f;
				if (FMath::Abs(Kw - 0.5f) < 0.13f) L = Ink; }
			if (Kn < 0.6f) L = FMath::Lerp(Carta * (0.88f + 0.18f * Fibra), L, (Kn - 0.25f) / 0.35f);   // il noto sfuma nel bianco
		}
		// LA PARETE DELLA GOLA: il piano è un grande cerchio; fuori, la roccia del pozzo disegnata scura, con un anello d'inchiostro
		if (GM->CurrentFloor != 69) { const float Rg = N * 0.5f - 3.f; const float Dc = FMath::Sqrt(FMath::Square(Fx + 0.5f - N * 0.5f) + FMath::Square(Fy + 0.5f - N * 0.5f));
			if (Dc > Rg + 0.6f) { L = FMath::Lerp(Carta * 0.55f, Roccia[Bi] * 0.45f, 0.5f) * (0.85f + 0.2f * Fibra); if (((x + 2 * y) % 7) == 0) L *= 0.75f; }
			if (FMath::Abs(Dc - (Rg + 0.6f)) < 0.35f) L = Ink; }
		// i bordi della carta: bruciacchiati
		const float Bx = FMath::Min(x, T - 1 - x) / (float)T, By = FMath::Min(y, T - 1 - y) / (float)T; const float Bd = FMath::Min(Bx, By) + Rumore(x * 0.05f, y * 0.05f) * 0.02f;
		if (Bd < 0.035f) L *= FMath::Clamp(Bd / 0.035f, 0.25f, 1.f) * 0.8f;
		FColor& O = Px[y * T + x]; O = L.ToFColor(true); O.A = 255; }
	Mip.BulkData.Unlock(); CartaTex->UpdateResource();
}
// i simboli della mappa, disegnati come timbri d'inchiostro: 1 ingresso, 2 uscita, 3 forziere, 4 segreto, 5 padrone, 6 capo, 7 élite, 8 tana, 9 bivacco, 10 raccolta
void AGolaHUD::SimboloMappa(int32 Tipo, float X, float Y, float R, float Pulse) {
	{ static const TCHAR* NomiIc[] = { TEXT(""), TEXT("ingresso"), TEXT("uscita"), TEXT("forziere"), TEXT("segreto"), TEXT("padrone"), TEXT("teschio"), TEXT("teschio"), TEXT("tana"), TEXT("bivacco"), TEXT("raccolta"), TEXT("nemico") };
	  if (Tipo > 0 && Tipo <= 11) if (UTexture2D* Ic = TexUI(FString(TEXT("Mappa/")) + NomiIc[Tipo])) {   // pittogrammi resi in Blender (Content_Raw/UI/Mappa)
		if (Tipo == 5) Circle(X, Y, R * (1.25f + 0.1f * FMath::Sin(Pulse * 5.f)) + 2.f * S, FLinearColor(0.85f, 0.1f, 0.05f, 0.3f), 22);   // il padrone pulsa
		if (Tipo == 2) Circle(X, Y, R * (1.1f + 0.12f * FMath::Sin(Pulse * 4.f)) + 3.f * S, FLinearColor(0.7f, 0.15f, 0.08f, 0.3f), 20);
		const FLinearColor Tn = Tipo == 6 ? FLinearColor(0.85f, 0.7f, 1.f) : Tipo == 7 ? FLinearColor(1.f, 0.8f, 0.55f) : FLinearColor::White;   // capo violaceo, élite arancio
		const float Lt = R * 2.6f; DrawTexture(Ic, X - Lt * 0.5f, Y - Lt * 0.5f, Lt, Lt, 0, 0, 1, 1, Tn, BLEND_Translucent); return; } }
	const FLinearColor Ombra(0.12f, 0.07f, 0.03f, 0.85f), Crema(0.95f, 0.9f, 0.76f);
	auto Disco = [&](FLinearColor Fondo) { Circle(X + 1.5f * S, Y + 2.f * S, R + 2.f * S, FLinearColor(0, 0, 0, 0.35f), 20); Circle(X, Y, R + 1.6f * S, Ombra, 20); Circle(X, Y, R, Fondo, 20); Circle(X, Y, R * 0.78f, Fondo * 1.12f, 20); };
	switch (Tipo) {
	case 1: Disco(FLinearColor(0.2f, 0.5f, 0.25f)); DrawLine(X, Y - R * 0.55f, X, Y + R * 0.5f, Crema, 2.f * S); DrawLine(X, Y - R * 0.55f, X - R * 0.4f, Y - R * 0.1f, Crema, 2.f * S); DrawLine(X, Y - R * 0.55f, X + R * 0.4f, Y - R * 0.1f, Crema, 2.f * S); break;
	case 2: { const float Pu = 1.f + 0.12f * FMath::Sin(Pulse * 4.f); const float Rr = R * Pu; Circle(X, Y, Rr + 4.f * S, FLinearColor(0.7f, 0.15f, 0.08f, 0.35f), 20);
		Circle(X + 1.5f * S, Y + 2.f * S, Rr + 2.f * S, FLinearColor(0, 0, 0, 0.35f), 20); Circle(X, Y, Rr + 1.6f * S, Ombra, 20); Circle(X, Y, Rr, FLinearColor(0.62f, 0.12f, 0.06f), 20); Circle(X, Y, Rr * 0.62f, FLinearColor(0.08f, 0.04f, 0.03f), 16);   // il buco nella roccia
		for (int32 k = 0; k < 3; k++) { const float Yy = Y - Rr * 0.3f + k * Rr * 0.28f, Hw = Rr * (0.42f - k * 0.1f); DrawLine(X - Hw, Yy, X + Hw, Yy, Crema, 1.5f * S); } break; }   // gli scalini che scendono
	case 3: Disco(FLinearColor(0.75f, 0.55f, 0.15f)); DrawRect(FLinearColor(0.35f, 0.2f, 0.08f), X - R * 0.5f, Y - R * 0.3f, R, R * 0.65f); DrawRect(FLinearColor(1.f, 0.85f, 0.35f), X - R * 0.5f, Y - R * 0.3f, R, R * 0.14f); DrawRect(FLinearColor(1.f, 0.85f, 0.35f), X - R * 0.08f, Y - R * 0.1f, R * 0.16f, R * 0.2f); break;
	case 4: { Disco(FLinearColor(0.25f, 0.3f, 0.55f)); for (int32 k = 0; k < 4; k++) { const float A = k * PI * 0.5f + PI * 0.25f; DrawLine(X, Y, X + FMath::Cos(A) * R * 0.65f, Y + FMath::Sin(A) * R * 0.65f, Crema, 1.5f * S); }
		for (int32 k = 0; k < 4; k++) { const float A = k * PI * 0.5f; DrawLine(X, Y, X + FMath::Cos(A) * R * 0.4f, Y + FMath::Sin(A) * R * 0.4f, Crema, 1.f * S); } break; }   // stella
	case 5: case 6: case 7: {   // il teschio: padrone rosso con corona (pulsa), capo viola, élite arancio
		const FLinearColor Fo = Tipo == 5 ? FLinearColor(0.6f, 0.05f, 0.04f) : Tipo == 6 ? FLinearColor(0.42f, 0.12f, 0.5f) : FLinearColor(0.8f, 0.42f, 0.08f);
		if (Tipo == 5) Circle(X, Y, R * (1.25f + 0.1f * FMath::Sin(Pulse * 5.f)) + 2.f * S, FLinearColor(0.85f, 0.1f, 0.05f, 0.3f), 22);
		Disco(Fo); const FLinearColor Os(0.94f, 0.9f, 0.8f);
		Circle(X, Y - R * 0.1f, R * 0.5f, Os, 14); DrawRect(Os, X - R * 0.28f, Y + R * 0.2f, R * 0.56f, R * 0.3f);   // cranio e mascella
		Circle(X - R * 0.2f, Y - R * 0.1f, R * 0.14f, FLinearColor(0.05f, 0.02f, 0.02f), 8); Circle(X + R * 0.2f, Y - R * 0.1f, R * 0.14f, FLinearColor(0.05f, 0.02f, 0.02f), 8);
		DrawLine(X - R * 0.1f, Y + R * 0.22f, X - R * 0.1f, Y + R * 0.48f, Fo, 1.f * S); DrawLine(X + R * 0.1f, Y + R * 0.22f, X + R * 0.1f, Y + R * 0.48f, Fo, 1.f * S);
		if (Tipo == 5) { const FLinearColor Or(1.f, 0.8f, 0.25f); const float Cy = Y - R * 1.15f;   // la corona
			DrawRect(Or, X - R * 0.5f, Cy + R * 0.15f, R, R * 0.18f); for (int32 k = -1; k <= 1; k++) { DrawLine(X + k * R * 0.4f, Cy + R * 0.18f, X + k * R * 0.4f, Cy - R * 0.2f, Or, 2.f * S); Circle(X + k * R * 0.4f, Cy - R * 0.22f, R * 0.08f, Or, 6); } }
		break; }
	case 8: { Disco(FLinearColor(0.3f, 0.06f, 0.05f)); const FLinearColor Lm(0.9f, 0.88f, 0.82f), Ma(0.75f, 0.55f, 0.2f);   // spade incrociate
		DrawLine(X - R * 0.55f, Y - R * 0.55f, X + R * 0.5f, Y + R * 0.5f, Lm, 2.f * S); DrawLine(X + R * 0.55f, Y - R * 0.55f, X - R * 0.5f, Y + R * 0.5f, Lm, 2.f * S);
		DrawLine(X + R * 0.25f, Y + R * 0.45f, X + R * 0.45f, Y + R * 0.25f, Ma, 2.f * S); DrawLine(X - R * 0.25f, Y + R * 0.45f, X - R * 0.45f, Y + R * 0.25f, Ma, 2.f * S); break; }
	case 9: Disco(FLinearColor(0.35f, 0.2f, 0.1f)); Circle(X, Y + R * 0.1f, R * 0.38f, FLinearColor(1.f, 0.55f, 0.15f), 10); Circle(X, Y - R * 0.12f, R * 0.22f, FLinearColor(1.f, 0.85f, 0.4f), 8); break;
	case 10: Circle(X, Y, R + 1.f * S, Ombra, 10); Circle(X, Y, R, FLinearColor(0.35f, 0.6f, 0.3f), 10); break;
	case 11: Circle(X, Y, R * 0.42f + 1.f * S, FLinearColor(0.15f, 0.03f, 0.02f), 10); Circle(X, Y, R * 0.42f, FLinearColor(0.75f, 0.12f, 0.08f), 10); break;   // nemico (ripiego)
	default: break; }
}
