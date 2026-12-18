#pragma once
#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "InputCoreTypes.h"
#include "GolaHUD.generated.h"

class AGolaCharacter; class AGolaGameMode; class UFont;

// Tutta l'interfaccia è disegnata qui (Canvas): menù del titolo, introduzione, creatore, HUD di gioco,
// dialoghi, pausa, comandi. Il HUD legge anche i tasti dei menù (frecce, Invio, Esc, mouse e controller),
// così i menù funzionano anche a gioco in pausa e senza i comandi di gioco attivi.
UCLASS()
class LAGOLA_API AGolaHUD : public AHUD {
	GENERATED_BODY()

	FString TrascinaFd;   // il cursore dell'editor del corpo preso col mouse (resta agganciato finché il tasto è giù)
public:
	virtual void DrawHUD() override;
private:
	// --- disegno ---
	float S = 1.f;   // scala dell'interfaccia (720p = 1)
	void Txt(const FString& T, float X, float Y, UFont* F, float Sc, FLinearColor C, int32 Align = 0, bool bShadow = true);
	float TxtW(const FString& T, UFont* F, float Sc);
	void Box(float X, float Y, float W, float H, FLinearColor Fill, FLinearColor Edge = FLinearColor(0,0,0,0));
	void Bar(float X, float Y, float W, float H, float Pct, FLinearColor C, const FString& Label, float Cap = 1.f);
	float Wrap(const FString& T, float X, float Y, float MaxW, UFont* F, float Sc, FLinearColor C, float LineH, int32 Align = 0, int32 MaxChars = -1);
	FString K(const TCHAR* Act) const;   // etichetta del tasto per l'azione, per tastiera o controller
	UFont* FS() const; UFont* FM() const; UFont* FL() const;

	// --- input dei menù ---
	UPROPERTY() APlayerController* PC = nullptr;
	UPROPERTY() AGolaCharacter* P = nullptr;
	UPROPERTY() AGolaGameMode* GM = nullptr;
	bool JP(std::initializer_list<FKey> Keys) const;
	bool Held(std::initializer_list<FKey> Keys) const;
	int32 Dir[4] = {0,0,0,0}; float RepT[4] = {0,0,0,0};   // su, giù, sinistra, destra con ripetizione
	void PollDirs(float Dt, bool bWASD);
	bool Up() const { return Dir[0] > 0; } bool Down() const { return Dir[1] > 0; } bool Left() const { return Dir[2] > 0; } bool Right() const { return Dir[3] > 0; }
	bool Confirm() const; bool Back() const; bool Click() const;
	FVector2D Mouse = FVector2D::ZeroVector, LastMouse = FVector2D::ZeroVector; bool bMouseMoved = false;
	bool In(float X, float Y, float W, float H) const { return Mouse.X >= X && Mouse.X <= X + W && Mouse.Y >= Y && Mouse.Y <= Y + H; }
	void DetectDevice();
	double LastReal = 0.0; float RealDt = 0.016f; float Clock = 0.f;

	// --- menu stile Dark Cloud: pannelli arrotondati a colori, griglie di icone, box di descrizione ---
	void PannelloDC(float X, float Y, float W, float H, FLinearColor Base);
	void IconaDC(const FString& Nome, FLinearColor Col, float X, float Y, float Sz, bool bSel, int32 Num = -1);
	bool IconaVera(const FString& Nome, FLinearColor Col, float Cx, float Cy, float R);   // sagoma disegnata per tipo di oggetto (armi, armature, gemme, cure...)
	void DrawMinimappaRotonda(float W, float H);   // minimappa rotonda che ruota con la visuale, cornice per bioma (riferimenti di Brendon)
	UPROPERTY() class UTexture2D* RotTex = nullptr; float RotT = 0.f, RotYaw = -999.f;
	int32 GrigliaDC(const TArray<FString>& Nomi, const TArray<FLinearColor>& Col, float X, float Y, int32 Cols, int32 Rows, int32& Sel, bool bAttiva, bool& bHover);
	void SchedaPersonaggioDC(float X, float Y, float W, float H);
	void DrawOggetti(float W, float H); int32 OggSel = 0, OggAttSel = -1; float ButtaT = 0.f; FString ButtaNome;   // menu OGGETTI alla Dark Cloud   // scheda alla Dark Cloud: ritratto vivo che cambia con stati e karma
	int32 NegozioPan = 0;   // 0 = merce del negozio (sinistra), 1 = la tua borsa (destra)
	// --- 7 novembre: schede del menu (ARMI · OGGETTI · EQUIPAGGIAMENTO · MAPPA), mappa di città e Gola, manina del negozio ---
	bool SchedaInput(int32 Cur); void BarraSchede(float W, int32 Cur);
	void DrawEquip(float W, float H); int32 EqSel = 0, EqCol = 0, EqListSel = 0;
	void DrawMappa(float W, float H); void MappaCattura(); UPROPERTY() class UTextureRenderTarget2D* MappaRT = nullptr; UPROPERTY() class ASceneCapture2D* MappaCap = nullptr;
	float MappaEta = 999.f; int32 MappaPiano = -999; float MappaZoom = 1.f; FVector2D MappaPan = FVector2D::ZeroVector;
	// LA CARTINA DEL PIANO (8 nov): pergamena disegnata col colore e la forma del bioma, legenda a richiesta, simboli veri
	UPROPERTY() class UTexture2D* CartaTex = nullptr; int32 CartaVisti = -1, CartaPiano = -1; float CartaT = 0.f; bool bLegenda = false;
	void CartaAggiorna(); void SimboloMappa(int32 Tipo, float X, float Y, float R, float Pulse = 0.f);
	FVector2D MappaUV(const FVector& L) const; void MiniCitta(float W, float H);
	void Manina(float X, float Y, bool bPresa, float Sz);
	UPROPERTY() TMap<FString, class UTexture2D*> UITex; TSet<FString> UITexMancanti;   // PNG resi in Blender (Content_Raw/UI): manina, gemme, sfere
	class UTexture2D* TexUI(const FString& Nome); FVector2D ManinaPunta = FVector2D(0.06f, 0.5f);   // dove sta la punta dell'indice nel PNG (0..1)
	int32 ManoDa = -1, ManoIdx = -1; FString ManoNome; FLinearColor ManoCol = FLinearColor::White;
	FVector2D CellaDC(float X, float Y, int32 Cols, int32 Rows, int32 N, int32 Sel) const;
	// --- schermate ---
	int32 TitleSel = 0; bool bControls = false; bool bOptions = false; int32 OptSel = 0; void DrawOptions(float W, float H); float FadeIn = 0.f;
	int32 IntroPage = 0; float IntroT = 0.f;
	bool bPauseOpen = false; int32 PauseSel = 0;
	bool bDebugOpen = false; int32 DebugSel = 0; int32 DebugFloor = 1;   // menu di prova (F10): salta nelle aree e prova le funzioni
	void DrawDebugMenu(float W, float H);
	void DrawGuildMenu(float W, float H);
	void DrawShop(float W, float H);
	void DrawForge(float W, float H);
	void DrawArgano(float W, float H); void DrawCucina(float W, float H); void DrawPesca(float W, float H); void DrawTaverna(float W, float H); void DrawArmi(float W, float H); void DrawNegozio(float W, float H); void DrawBaule(float W, float H); int32 BauleCol = 0; void DrawCielo(float W, float H); int32 CieloAb = 0, CieloSel = 0, LivSel = 0;
	int32 ArmiSel = 0, ArmiCol = 0, BorsaSel = 0;   // menu armi Dark Cloud
	UPROPERTY() class UTexture2D* MiniTex = nullptr; int32 MiniN = 0; float MiniT = 0.f;   // minimappa come texture
   // l'Argano della Gola: scendi a un piano già conquistato   // fucina di Brannock: ripara, incastona, evolvi (stesso stile della bottega)
	int32 DiaryTab = 1;   // 0 pagine del diario (spente per ora), 1 bestiario
	int32 ForgeTab = 0; FString ForgeLine, LastForgeLine;   // bottega dell'erborista, stile Dark Cloud rimodernato
	void Circle(float X, float Y, float R, FLinearColor C, int32 Sides = 24);
	void ShopIcon(int32 Kind, float X, float Y, float Sz, FLinearColor Tint);
	int32 ShopTab = 0; float ShopOpenT = 0.f, ShopBuyT = 0.f, CoinPulse = 0.f, ShopLineT = 0.f; int32 LastCoins = -1, LastMenuKind = 0; FString ShopLine, LastShopLine;
	int32 LastDlgNode = -2; FString LastDlgLine;
	TSet<FString> TipsDone; FString TipCur; float TipT = 0.f;
	void DrawTitle(float W, float H);
	void DrawIntro(float W, float H);
	void DrawCreator(float W, float H);
	void DrawPlay(float W, float H);
	void DrawPause(float W, float H);
	void DrawControls(float W, float H);
	void DrawObjective(float W, float H);
	void DrawDialogue(float W, float H);
	void DrawSkills(float W, float H);
	void TickTips(float Dt);
};
