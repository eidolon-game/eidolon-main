#pragma once
#include "CoreMinimal.h"
#include "GolaMounts.h"
#include "GolaGear.h"
#include "GameFramework/GameModeBase.h"
#include "GolaTypes.h"
#include "GolaDialogue.h"
#include "GolaNPC.h"
#include "GolaWorld.h"
#include "GolaGameMode.generated.h"

class AGolaCharacter; class AGolaFoe; class AGolaProjectile; class UInstancedStaticMeshComponent; class AActor; class UAudioComponent;
float GolaRilievoQuota(float X, float Y); float GolaRilievoSoffitto(float X, float Y); float GolaRilievoAmpiezza(); void GolaRilievoImposta(float Amp, int32 Seme, float MezzoLato);   /* GolaPavimento.cpp */

USTRUCT()
struct FBossBrain {
	GENERATED_BODY()
	int32 Index = -1;          // into Bosses
	int32 Floor = 10;          // current floor
	int32 LairFloor = 10;
	float Restless = 0, Evo = 0, TravelT = 0, RoamT = 0, CheckT = 20;
	int32 Dest = -1; bool bTraveling = false, bRoaming = false, bEvolved = false, bAlive = true;
	// --- regole di Brendon (8 nov): segue solo dopo tante uccisioni, 2 comparse al sesto piano, 3 evoluzioni (1 in giro, 2 nella tana) ---
	int32 KillsBlock = 0;                 // nemici uccisi nel suo blocco
	int32 Sesto = 0;                      // comparse al sesto piano del blocco già fatte (0..2); la prima è fissa: la prima volta che ci arrivi
	bool bCaccia = false;                 // la caccia (dopo la soglia) è in corso: finita, torna nella tana e ci resta
	bool bInTana = false;                 // tornato nella tana dopo la caccia: non vaga più
	bool bEvoMostri = false, bEvoMinerali = false;   // evoluzioni nella tana (bEvolved = quella in giro)
	float Mangiati = 0.f, Minerali = 0.f; int32 Cristalli = 3, Umani = 0, ElemMin = -1;
	bool bVagante = false;                /* (13 nov, Brendon) non sei riuscito a sconfiggerlo: vaga GIA' EVOLUTO in un piano a caso del suo blocco, estratto a ogni ingresso nel dungeon. 2 fasi: la forma evoluta, poi l'Ascesa (forma nuova) */
	int32 StadioVisto = 0;                // (dal 13 nov non decide più la fase 1: resta per il salvataggio)
	int32 Stadio() const { return (bEvolved ? 1 : 0) + (bEvoMostri ? 1 : 0) + (bEvoMinerali ? 1 : 0); }
	int32 BlockMin() const { return LairFloor - 9; } int32 BlockMax() const { return LairFloor; } int32 SestoPiano() const { return LairFloor - 4; }
};

// missione della bacheca della Gilda
USTRUCT()
struct FGolaQuest {
	GENERATED_BODY()
	int32 Type = 0;        // 0 taglia (N mostri dal piano X), 1 caccia (N di una specie), 2 recupero (N materiali), 3 discesa (raggiungi il piano X), 4 esame di promozione, 5 taglia su un padrone già ucciso (lo fa tornare)
	int32 Rank = 0;        // rango minimo per accettarla (EGuildRank)
	int32 Floor = 1, Need = 1, Have = 0, Pay = 0, Pts = 0;
	FString Target, Title, Giver;
	int32 Story = -1;     // indice nella tabella delle storie (GolaQuests.cpp): premessa alla bacheca, epilogo alla consegna
	bool bValeSuccubi = true;   // conta per togliere la stanchezza del Velluto solo se era a zero quando ci sei andato
	bool Done() const { return Have >= Need; }
};

USTRUCT()
struct FGolaCoin {
	GENERATED_BODY()
	TWeakObjectPtr<AActor> A; int32 Amount = 1; float T = 0.f;
};

USTRUCT()
struct FInteractable {
	GENERATED_BODY()
	UPROPERTY() AActor* Actor = nullptr;
	FString Kind;   // "stairs_down","stairs_up","fire","smith","guild","shop","stable","portal","npc_sela","npc_ghorza","innkeeper","return"
	FString Label;
};

// cittadino della folla di Soglia (non riflesso)
// abitante della città grande (simulato anche senza corpo) e corpo riciclato che lo rappresenta quando è vicino
struct FGolaCrowdAgent { FString Name, Role; bool bPrecise = false, bFemale = false, bDead = false, bInside = false, bMoving = false; FVector Home = FVector::ZeroVector, Work = FVector::ZeroVector, Pos = FVector::ZeroVector, Goal = FVector::ZeroVector, Jit = FVector::ZeroVector;
	TArray<TPair<float, FString>> Sched; float HP = 40.f, FleeT = 0.f, HitCd = 0.f; int32 Body = -1; uint8 Look = 0; uint32 Seed = 7; bool bArmed = false; bool bOccluded = false;
	float Speed = 120.f, WanderT = 0.f; uint32 Seed0 = 7; bool bDevoto = false; bool bNoFesta = false; uint8 Indole = 0; TArray<TPair<float, FString>> Festa; };   // Indole: 0 scappa, 1 reagisce a pugni, 2 avventuriero di spada, 3 mago, 4 arciere
struct FGolaRissa { TWeakObjectPtr<class AGolaFoe> F; int32 Ai = -1; float T = 0.f; bool bCalice = false; };   // abitante che ha reagito (pugni, spada, magia, arco)
struct FGolaVoceNegozio { int32 Tipo; FString Nome; int32 Prezzo; };   // negozio: Tipo 0 arma, 1 armatura, 2 accessorio
struct FGolaCultist { TWeakObjectPtr<AActor> A; FString Anim; FVector Flee = FVector::ZeroVector; };   // incappucciato della setta
struct FGolaCrowdBody { TWeakObjectPtr<AActor> A; FString Asset, Anim; int32 Agent = -1; TWeakObjectPtr<AActor> Spada; };   // Spada: la spada di legno delle reclute in allenamento
struct FGolaCitizen { TWeakObjectPtr<AActor> A; FString Asset; FVector Goal = FVector::ZeroVector; float WaitT = 0.f; FString Anim; bool bFleeing = false; float GreetCd = 0.f; };
// trappola del dungeon (non riflessa): piastra con punte che salgono, o lama a pendolo
struct FGolaTrap { TWeakObjectPtr<AActor> Plate, Blade; FVector Loc = FVector::ZeroVector; int32 Kind = 0; float T = 0.f, Cd = 0.f, Phase = 0.f, Yaw = 0.f; };
// piccola fauna del dungeon (non riflessa): pipistrelli, lucciole, braci volanti
struct FGolaCritter { TWeakObjectPtr<AActor> A; FVector Home = FVector::ZeroVector, Vel = FVector::ZeroVector; int32 Kind = 0, Colony = 0; float Phase = 0.f, ScareT = 0.f; };
// effetto visivo attivo (non riflesso: vive solo in memoria)
struct FGolaVfx { TWeakObjectPtr<AActor> A; float T = 0.f, Life = 0.5f, S0 = 1.f, S1 = 1.3f; float SpinYaw = 0.f; TWeakObjectPtr<AActor> Follow; FVector Off = FVector::ZeroVector; };

UCLASS()
class LAGOLA_API AGolaGameMode : public AGameModeBase {
	GENERATED_BODY()
public:
	AGolaGameMode();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;

	UPROPERTY(BlueprintReadOnly) int32 CurrentFloor = 0;      // 0 = città Soglia
	UPROPERTY(BlueprintReadOnly) int32 Checkpoint = 1;
	UPROPERTY(BlueprintReadOnly) int32 DeepestFloor = 0;
	int32 ArganoSel = 0; bool bLairOpen = false; int32 IntroFloor = -1; float HuntHintT = 20.f; bool bHuntNear = false; float HeartT = 0.f;
	// caccia al padrone errante: tempi del ruggito (range casuali, in secondi) e distanza del "respiro" ravvicinato (in metri)
	float HuntFirstMin = 90.f, HuntFirstMax = 180.f, HuntMin = 120.f, HuntMax = 300.f, HuntNearM = 25.f, HuntNearResetM = 45.f;   // HuntNearResetM = da qui parte il battito, sempre più rapido fino a 8 m
	void BossIntroTick(class AGolaCharacter* P); static FString BossEpithet(const FString& N);   // tana del boss aperta con la Chiave del Piano; piano scelto all'Argano (menu 6)
	UPROPERTY(BlueprintReadOnly) FString WorldMsg; float WorldMsgT = 0;
	UPROPERTY(BlueprintReadOnly) FString ShoutMsg; float ShoutT = 0;
	UPROPERTY(BlueprintReadOnly) FString BossBarName; float BossBarPct = 0;
	UPROPERTY(BlueprintReadOnly) bool bPaused = false;
	UPROPERTY(BlueprintReadOnly) TArray<FString> Log;
	// dialogue & story
	FGolaDialogue CurDlg; int32 DlgNode = -1; TSet<FString> Flags; TMap<FString, int32> Rep;
	bool InDialogue() const { return DlgNode >= 0; }
	FString CompassReading() const;
	void StartDialogue(const FString& Id); void Choose(int32 Idx);
	int32 SaleCollected = 0; bool bExamActive = false;

	// ---------- MONDO VIVO ----------
	UPROPERTY(BlueprintReadOnly) FGolaWorldState World;
	UPROPERTY(BlueprintReadOnly) TArray<FGolaNpcState> Npcs;
	FString DlgNpc;                                              // NPC con cui stai parlando (id)
	FGolaWorldView View() const;                                 // ciò che gli NPC vedono del mondo
	FGolaNpcState* NpcById(const FString& Id) { for (auto& N : Npcs) if (N.Id == Id) return &N; return nullptr; }
	void NpcEvent(const FString& Id, const FString& Kind, float Val, const FString& Detail);
	void SpreadRumor(const FString& Origin, const FString& Rumor);  // lungo la rete sociale
	void SlowWorldTick();                                        // ogni 10 s: NPC, voci, Vigilanza, città
	void AddCrime(const FString& Kind, int32 Severity, bool bWitnessed, const FVector& Where);
	void AddOnore(float D, const FString& Why); void AddGola(float D, const FString& Why);
	void GuardReached(class AGolaFoe* Guard);                   // una guardia ti ha raggiunto
	void GoToPrison(); void TalkToNpc(const FString& Id); void OpenDecision(const FString& Id);
	FVector PlaceLoc(const FString& Place) const;                // posizione in città di un luogo della routine
	UPROPERTY() TMap<FString, AActor*> NpcActors;                // id -> figura in città
	UPROPERTY() TMap<FString, AActor*> NpcRigs;                  // id -> corpo riggato (Blender) attaccato alla figura
	TMap<FString, FString> NpcAnim;                              // id -> animazione corrente
	void NpcPlay(const FString& Id, const FString& Act);
	UPROPERTY() TArray<AGolaFoe*> Guards;
	bool bInPrison = false; float GuardSpawnT = 0;
	void BuildNpcFigures(); void UpdateNpcFigures();
	UFUNCTION(BlueprintCallable) void SaveGame(const FString& Why); UFUNCTION(BlueprintCallable) bool LoadGame();
	static const TCHAR* SaveSlot();
	FIntRect ArenaRect() const; static bool ArenaFloor(int32 Blk, int32 dx, int32 dy);   // arena fissa del boss (stessa per tutti)
	// BESTIARIO: ogni specie uccisa entra nel diario con famiglia, trucco da leggere, debolezza e una frase sentita
	TMap<FString, int32> BestiaryKills; TMap<FString, FString> BestiaryInfo; TMap<FString, FString> BestiaryCombos; void NoteCombo(const FString& Boss, const FString& Combo);   // combo viste, separate da ';'   // Info = "famiglia|frase"
	FString BestiaryEntry(const FString& Name) const;   // i test automatici salvano su uno slot a parte: non toccano mai la partita vera
	void FinishQuestFor(const FString& NpcId, const FString& Detail, int32 Honor);

	TArray<FGolaMobDef> Mobs; TArray<FGolaBossDef> Bosses; TArray<FBossBrain> Brains;
	TMap<FString, int32> Materials; // dungeon drops
	float TimeOnFloor = 0, SpawnT = 0, FlowT = 0;
	int32 Kills = 0; bool bKeyOnMob = false;
	bool bMappaPiano = false; float KeyHintT = 0.f;   // mappa del piano trovata (mostra tutto); indizio sul portachiavi (segnalino sul bordo della minimappa)
	void PianoMappaEIndizi();                         // la mappa del piano e le orme del portatore, in due aree a caso
	// ---- ECOLOGIA DEL PIANO: equilibrio prede/predatori, vegetazione, funghi ----
	TMap<int32, int32> KillsByTier;       // tier -> uccisi su questo piano (dal giocatore o da altri mostri)
	float EcoT = 0; float FungoT = 0;
	float PreyBoost() const { const int32 Pred = KillsByTier.FindRef(3) + KillsByTier.FindRef(4), Prey = KillsByTier.FindRef(1) + KillsByTier.FindRef(2); return FMath::Clamp(1.f + (Pred - Prey) * 0.15f, 0.4f, 2.5f); }  // uccidi predatori -> più prede, e viceversa
	void EcologyTick(float Dt, AGolaCharacter* P);
	// porta d'uscita del piano: con la chiave, Interagisci la apre (le ante scendono nel pavimento, 1,4 s) e poi si scende
	TWeakObjectPtr<AActor> ExitLeaf; FVector ExitLeaf0 = FVector::ZeroVector; float PortaApreT = 0.f; int32 PortaDest = 0; static constexpr float PortaDurata = 1.4f;
	int32 BoccaStart = 91; float BoccaDescent = 0; int32 BoccaTarget = 0;  // LA BOCCA: ultimi 10 piani (91-100), il fondo è il Giardino del Patto

	// world
	UPROPERTY() TArray<AActor*> FloorActors;
	UPROPERTY() TArray<FInteractable> Interactables;
	UPROPERTY() AGolaFoe* ActiveBoss = nullptr;
	TArray<uint8> Map; TArray<uint8> Seen; int32 MapN = 157; float Tile = 260.f;   // 157x157: 6 volte l'area di prima (64x64)
	TArray<uint8> VoidMap; FIntPoint PitC = FIntPoint(78, 78); int32 PitR = 0;   // ANELLO SUL VUOTO (8 nov): il baratro della Gola al centro di ogni piano (1 = vuoto)
	bool IsVoid(FIntPoint T) const { return VoidMap.Num() == MapN * MapN && T.X >= 0 && T.Y >= 0 && T.X < MapN && T.Y < MapN && VoidMap[T.Y * MapN + T.X] != 0; }
	TArray<FBox2D> BuchiVuoto;   // gli affacci sul baratro (in caselle: min incluso, max escluso)
	void ChiamaRinforzi(class AGolaFoe* Chi); int32 RinforziPiano = -1;
	// IL RITO (Brendon, 8 nov): il prete benedice, il pentacolo del Mercato Nero maledice. 50% del prezzo + metà vita per un piano (a scelta) del bioma in cui sei
	void RitiCostruisci(); void RitoApri(bool bBenedici); bool RitoScelta(const FString& F); int32 RitoPianoPenale = -1; float RitoVitaSalvata = 0.f;   // l'ultimo rimasto torna con 3-5 compagni (che non richiamano a loro volta)
	FIntPoint CordaSu = FIntPoint(-1, -1); bool bScendiCorda = false; TWeakObjectPtr<AActor> CordaSuAttore; void CordaSuCala(); bool bPortaAperta = false; void PortaApertaECorda();   // la corda di risalita (da cercare) e se in questo bioma si scende con la corda
	TArray<AActor*> LastraConBuco(float Z, float SzZ, FLinearColor C, bool bCollisione, bool bBaratro = true, bool bNicchie = false);   // lastra/soffitto su tutto il piano tranne il quadrato del baratro (e le nicchie delle scale)
	// PORTE NELLA PARETE (8 nov): l'uscita è un buco nella roccia con la scala che scende; l'ingresso è addossato a un muro
	FIntPoint NicchiaUscita = FIntPoint(-1, -1), NicchiaDir = FIntPoint(0, 1); FIntPoint IngressoDir = FIntPoint(0, 1);
	bool IsNicchia(FIntPoint T) const { return T == NicchiaUscita; }
	FIntPoint CasellaAlMuro(FIntPoint Pref, int32 Raggio, bool bNicchia, FIntPoint& OutDir) const;
	void CostruisciNicchia(int32 F, FLinearColor Wall);
	void RevealAround(const FVector& Loc);
	FIntPoint StairsDown, StairsUp, Lair;

	void EnterCity(); void EnterFloor(int32 F); void ClearFloor();
	// interni degli edifici: E alla porta -> stanza illuminata col bancone del servizio; E alla porta interna -> fuori
	UPROPERTY() TArray<AActor*> InteriorActors; FVector InteriorReturn = FVector::ZeroVector; FString InteriorKind; bool InInterior() const { return !InteriorKind.IsEmpty(); }
	void EnterInterior(const FString& Kind, const FString& Label, AActor* Door); void ExitInterior();
	float SunT = 0.f, BarkT = 12.f;
	int32 BountyNeed = 0, BountyHave = 0, BountyFloor = 1, BountyPay = 0, BountyPts = 0; FString BountyText;   // taglia della bacheca
	int32 LorePageCount() const; FString LorePage(int32 I) const; static constexpr bool bLoreOn = true;
	// --- GILDA: bacheca con missioni per rango, esami di promozione; NEGOZIO dell'erborista ---
	float FadeNeroT = 0.f, FadeNeroDur = 1.f; FString FadeNeroTesto; void FadeNero(float Secs, const FString& Testo) { FadeNeroT = FadeNeroDur = FMath::Max(0.5f, Secs); FadeNeroTesto = Testo; }   // dissolvenza in nero disegnata dal HUD
	int32 CannaLv() const;   // 0 senza canna (allo stagno non si pesca), 1 salice, 2 frassino, 3 osso di drago
	void PeccatoGiorno(); bool MoglieInteract(int32 Body, class AGolaCharacter* P); void MoglieInterno(const FVector& O, float W, float D); void MoglieCasa(const FString& K, class AGolaCharacter* P); double MoglieInvitoT = -100.0;   // la moglie che cerca il marito   // le succubi della Casa del Peccato: ogni notte qualcuno ci va da solo e non torna; nessuno ne parla
	void BuildVelluto(const TArray<FIntRect>& Rooms); void BordelloEntra(class AGolaCharacter* P, int32 Scelta = -1); void CortigianeInterno(const FVector& O, float W, float D); static FString CortigianaNome(int32 i); void SuccubiPiano(int32 F); void SuccubiLibera(const FString& Come);
	bool bVellutoGuerra = false; bool bVellutoVinto = false; void VellutoGuerra(); void VellutoArresa(class AGolaFoe* F); void VellutoOffri(class AGolaFoe* F); void VellutoRifiuto(class AGolaFoe* F); void VellutoAccetta(class AGolaFoe* F); bool VellutoBloccato();
	TArray<FGolaQuest> Board, Quests; int32 BoardDay = -1, BoardWhere = 0; static constexpr int32 MaxQuests = 3;   // BoardWhere: 0 Soglia, 1..4 sede della Gilda dell'avamposto
	int32 MenuKind = 0, MenuSel = 0;   // 0 nessuno, 1 bacheca, 2 negozio
	void OpenMenu(int32 Kind); void CloseMenu() { MenuKind = 0; }
	int32 PianoMissione(int32 Dopo = 0) const;   // il piano a cui ti manda la prossima missione della Gilda (0 = nessuna); Dopo = cerca dopo questo piano
	void RefreshBoard(AGolaCharacter* P); FGolaQuest MakeQuest(int32 Rank, AGolaCharacter* P); FGolaQuest MakeExam(AGolaCharacter* P);
	bool AcceptQuest(int32 BoardIdx, FString& Why); bool TurnIn(int32 QuestIdx, FString& Why);
	void QuestKill(AGolaFoe* F); void QuestFloor(int32 F);
	int32 ShopPrice(int32 Base, AGolaCharacter* P) const;   // sconto del 5% per rango
	FString SerializeQuests() const; void LoadQuests(const FString& S);
	FString QuestStory(const FGolaQuest& Q, bool bOutro) const;   // la piccola storia dietro ogni missione
	static FString RankName(int32 R) { static const TCHAR* N[] = { TEXT("F"), TEXT("E"), TEXT("D"), TEXT("C"), TEXT("B"), TEXT("A"), TEXT("S") }; return N[FMath::Clamp(R, 0, 6)]; }
	static int32 RankPoints(int32 R) { static const int32 T[] = { 0, 100, 300, 700, 1500, 3000, 6000 }; return T[FMath::Clamp(R, 0, 6)]; }
	TWeakObjectPtr<AActor> KeyDrop; void DropKey(const FVector& At);   // chiave caduta dal mostro che la portava
	TArray<FGolaCoin> Coins; void DropCoins(const FVector& At, int32 Amount); void CoinsTick(float Dt, AGolaCharacter* P);
	void BuildFloorGeometry(int32 F); void BuildCity();
	void SpawnMob(int32 F, bool bNearPlayer); void SpawnBossActor(int32 BrainIdx);
	void Interact(AGolaCharacter* P); void TogglePause();
	void OnKill(AGolaFoe* F); void OnFoeDied(AGolaFoe* F); void OnPlayerDied(AGolaCharacter* P);
	void SpawnProjectile(AGolaFoe* From, const FGolaAttackDef& A);
	void Shout(AGolaFoe* F, const FString& S);
	void Msg(const FString& S);
	// DOPPIAGGIO PROVVISORIO (Piper, voci AI): ogni battuta tra «» (o l'intera riga di un dialogo) ha un WAV
	// in /Game/LaGola/Audio/Voci/V_<fnv>_F|M. Voce e tono scelti dal nome di chi parla.
	void VoiceLine(const FString& Speaker, const FString& Text, bool bWhole);
	static uint32 VoiceHash(const FString& T);
	UPROPERTY() UAudioComponent* VoiceAC = nullptr; FString LastVoiced;
	TArray<float> LogT;                                          // quando è arrivata ogni riga del registro (il HUD le fa sparire)
	FString AreaTitle, AreaSub; float AreaT = 0.f; void ShowArea(const FString& Title, const FString& Sub);
	TWeakObjectPtr<AActor> FocusActor; FInteractable* FocusInteractable(AGolaCharacter* P);
	bool CurrentObjective(AGolaCharacter* P, FString& Text, FVector& Where, FString& Sub);
	// colori leggibili per i modelli con materiali piatti/scuri: sceglie il colore dal nome dello slot (pelle, cuoio, acciaio, stoffa...)
	static void TintByName(class UMeshComponent* K, UMaterialInterface* Base, uint32 Seed, FLinearColor Cloth);
	// materiale con texture incollata al modello (M_GolaSkin); se manca torna al colore piatto di Base
	static class UMaterialInstanceDynamic* SkinMID(class UMeshComponent* K, UMaterialInterface* Base, const TCHAR* Tex, FLinearColor C, float Tiling = 3.f);
	static const TCHAR* TexForSlot(const FString& LowerName, float& Tiling);
	static bool MatColor(UMaterialInterface* M, FLinearColor& Out);
	// creature riggate: ogni slot prende la trama giusta tenendo il colore di Blender (o la tinta del nemico)
	static void TexturizeCreature(class UMeshComponent* K, UMaterialInterface* Base, FLinearColor Tint, bool bColoriPropri = false);   // bColoriPropri: tiene i colori del modello (abiti e capelli del Velluto)
	void WorldTick(float Dt, AGolaCharacter* P);
	void AddEvo(int32 Brain, float Pts);
	// padroni (regole dell'8 nov, GolaBossVita.cpp)
	float MediaMostri = 200.f; int32 MediaN = 0;              // mostri per piano, in media: la soglia della caccia è 12 piani di mostri
	int32 SogliaCaccia() const { return FMath::RoundToInt(MediaMostri * 12.f); }
	void BossEvolviTana(int32 B, bool bMinerali);              // evoluzione nella tana (mostri divorati o cristalli di minerale)
	void BossApplicaStadi(class AGolaFoe* Foe, int32 B);       // al momento della comparsa: aspetto, nome e forza dello stadio raggiunto
	void BossMangiaUmano(class AGolaFoe* Boss);                // un padrone divora un umano: sale il suo Vuoto
	void BossSestoPiano(int32 F);                              // arrivi al sesto piano del blocco: comparsa fissa (la prima) o casuale (la seconda)
	void BossTanaCristalli(int32 F);                           // cristalli di minerale magico nella tana (raccoglili prima di lui)
	FString BossTitolo(int32 B) const;                         // "l'Ingordo", "di Brace"... da aggiungere al nome
	static int32 BossElemMinerale(int32 B);                    // l'elemento dei cristalli di quella tana (mai Sacro né Vuoto)
	TArray<int32> BossForme(int32 B) const;                   // evoluzioni pronte in ordine: 1 in giro, 2 mostri, 3 minerali
	bool BossFineBarra(class AGolaFoe* F);                    /* barra 1 a zero: con un'evoluzione (requisito esistenziale, o vagante) cutscene e fase 2 -> true; altrimenti muore -> false */
	bool bRimescolaVaganti = true;                            /* a ogni ingresso nel dungeon i padroni vaganti cambiano piano (dentro il loro blocco) */ void RimescolaVaganti(); void BossSconfittaTua(class AGolaCharacter* P);
	void BossMetaBarra(class AGolaFoe* F);                    // metà della barra 2: la fase 3, se c'è un'altra evoluzione pronta
	void BossTrasforma(class AGolaFoe* F, int32 Forma, bool bVitaPiena);   // la cutscene: rallentatore, invulnerabile, colonna d'ombra, nome nuovo
	void BossFinisciEvoluzione(class AGolaFoe* F);            // fine della cutscene (anche per saltarla nel collaudo)
	// bassifondi: tossici di cenere, Lenzo, medici della peste (GolaBassifondi.cpp)
	TArray<TWeakObjectPtr<AActor>> Tossici; TWeakObjectPtr<AActor> LenzoA; FVector BassiC = FVector::ZeroVector; TWeakObjectPtr<class AGolaFoe> MedicoGola;
	void BassifondiCostruisci(); void TossiciCostruisci(); void OspedaleCostruisci(); void BassifondiRifaiLenzo();
	void TossicoParla(int32 i); bool TossicoScelta(const FString& Flag); void MedicoCitta(class AGolaCharacter* P); void MedicoGolaSpawn(int32 F);
	void MedicoVesti(class USkeletalMeshComponent* K, uint32 Seme);
	AActor* FiguraCitta(const FString& Asset, const FVector& L, float Yaw, const TCHAR* Anim, bool bLoop, FLinearColor Col, uint32 Seme);
	FIntRect BraceRoom;
	// ---- VFX dei poteri: mesh emissive di Blender (Content_Raw/VFX) che crescono, ruotano e svaniscono ----
	TArray<FGolaVfx> Vfx;
	AActor* SpawnVFX(const TCHAR* Name, const FVector& Loc, const FRotator& Rot, float S0 = 1.f, float S1 = 1.3f, float Life = 0.5f, float SpinYaw = 0.f, AActor* Follow = nullptr);
	void VfxTick(float Dt);
	// ---- FOLLA DI SOGLIA (GolaAI.cpp): cittadini che passeggiano, chiacchierano, scappano se snudi la spada, ti evitano se sei grigio ----
	TArray<FGolaCitizen> Citizens; float CrowdMsgT = 0.f;
	// città grande (GolaCity.cpp)
	TArray<FGolaCrowdAgent> Crowd; TArray<FGolaCrowdBody> CrowdPool; float CityViolenceT = 0.f, GuardWakeT = 0.f;
	int32 ScippiVisti = 0; bool bScippoMio = false; int32 ThiefAgent = -1, ThiefLoot = 0, AmbushSteals = 0; float ThiefT = 0.f, PickT = 300.f, AmbushT = 60.f, LastPlayerHP = -1.f; TArray<TWeakObjectPtr<class AGolaFoe>> Ambushers;
	// fogne (GolaSewers.cpp): mappa fissa, tombini, ratti del sale, prime missioni
	int32 SewerQuest = 0, SewerRats = 0, SewerRatsNeed = 12; float RatNightT = 60.f;
	void BuildTombini(); FVector TombinoCitta(int32 i) const; void EnterSewers(int32 Pozzo); void SpawnSaltRat(const FVector& At, bool bKing);
	void SewerFoeDied(class AGolaFoe* F); void SewerQuestTalk(class AGolaCharacter* P); void SewerNightTick(float Dt, class AGolaCharacter* P);
	// la setta: due incappucciati che parlano in strada e scappano se ti avvicini (GolaCity.cpp)
	TArray<FGolaCultist> Cult; float CultT = 240.f, CultLife = 0.f; bool bCultFleeing = false; void CultTick(float Dt, class AGolaCharacter* P);
	// famiglia (GolaFamily.cpp): degrado col karma negativo, scomparse col karma positivo
	float FamDegrado = 0.f; int32 FamPath = 0, FamPositive = 0, FamPosDay = 0; bool DaysAwayToday = false;
	TMap<FString, float> FamLegame; void FamTalk(const FString& Who); void FamChoose(const FString& F);
	int32 MiraChieste = 0, VisitaGiorno = 5;   // VisitaGiorno = piano-traguardo della prossima visita obbligata
	void CuocaInizia();
	int32 CuocaFase = 0, CuocaPunti = 0, CuocaPassi = 0; float CuocaT = 0.f, CuocaAgo = 0.f, CuocaFuoco = 0.f, CuocaInZona = 0.f; int32 CuocaAttesa = 0;   // minigioco della zuppa (menu 7)
	void CuocaFine();
	// pesca stile Dark Cloud (GolaFishing.cpp), menu 8. PescaFase: -1 cartello, 0 scelta esca, 1 attesa, 2 recupero, 3 esito, 4 scambio PP, 5 registro, 6 compra esche
	int32 PescaFase = -1, PescaSel = 0, PescaEsca = 0, PescaPesce = 0, PescaFinte = 0, PescaEsito = 0; float PescaT = 0.f, PescaProssimo = 0.f, PescaFinestra = 0.5f, PescaFinta = 0.f, PescaCm = 0.f;
	int32 PescaLuogo = 0, PescaDir = 1, PescaSchivati = 0; float PescaDirT = 0.f, PescaX = 0.f, PescaSaltoT = 0.f, PescaAvvisoT = 0.f, PescaProssimoSalto = 5.f, PescaVerdeT = 0.f, PescaLottaT = 0.f, PescaStanco = 0.f, PescaStancoT = 0.f; bool bPescaRilasciabile = false; void PescaRilascia();   // lotta: il pesce tira di lato, salta, la zona verde
	bool PescaMorso = false; float PescaTensione = 0.f, PescaDist = 1.f, PescaStrappo = 0.f, PescaColpo = 0.f, PescaZero = 0.f; FString PescaUltimo;
	int32 PuntiPesca = 0, ReStagno = 0; TMap<FString, int32> Esche; TMap<FString, FString> RegistroPesca;   // registro: "quanti|record cm"
	void PescaApri(); bool PescaLancia(int32 Esca); void PescaTick(float Dt, bool bPremuto, bool bTieni, int32 Sterzo = 0); void PescaPreso(); bool PescaScambia(int32 i, class AGolaCharacter* P); void PescaCompraEsca(int32 i, class AGolaCharacter* P);
	FString PescaRegistroRiga(int32 i) const; float PescaForza() const;
	// taverna del Mulo Zoppo (GolaTavern.cpp), menu 9: alcol e piatti delle creature della Gola, effetti a tempo
	int32 CiboEffetto = -1; float CiboT = 0.f, Ebbrezza = 0.f; FString CiboNome;
	void TavernaApri(); bool TavernaOrdina(int32 i, class AGolaCharacter* P); void CiboTick(float Dt, class AGolaCharacter* P); float CiboMulDanno() const;
	static int32 TavernaNum(); FString TavernaRiga(int32 i) const; static FString TavernaDesc(int32 i);
	// negozi stile Dark Cloud (GolaShops.cpp), menu 11: Compra / Vendi
	// baule di casa (menu 12): deposito di armi e accessori, come il magazzino di Dark Cloud
	TArray<FGolaArma> BauleArmi; TArray<FGolaAccessorio> BauleAcc; int32 BauleTab = 0;
	// avamposti ai piani 20,5 · 40,5 · 60,5 · 80,5 (GolaOutpost.cpp)
	// setta della terza campana (GolaCult.cpp): campana d'ossidiana, base al piano 50, covo sotto il cimitero, evocazione di Nyx al piano 75
	TArray<TWeakObjectPtr<class AGolaFoe>> SettaFoes; bool SettaPrendi(class AGolaCharacter* P); void SettaPiano(int32 F); FGolaMobDef SettaMob(int32 Tipo) const; void EnterSetta(int32 Q);
	void SettaTick(float Dt, class AGolaCharacter* P); static FString SettaIndizio(int32 i); void SettaCitta();
	int32 CutLine = -1; float CutT = 0.f; FVector CutCentro = FVector::ZeroVector; TArray<TWeakObjectPtr<AActor>> CutFigure; void CutsceneEvocazione(); void CutsceneTick(float Dt, class AGolaCharacter* P); static const TCHAR* CutTesto(int32 L); void SpawnNyx();
	// CULLING: tutto il piano è costruito, ma si accende solo quello vicino (luci) — i mostri lontani dormono (GolaFoe)
	// SOGLIA GRIGIA: la Gola ha divorato la luce della città. Per strada tutto è quasi in bianco e nero, tranne il sangue e il protagonista (se ha karma negativo diventa grigio anche lui).
	// Dentro gli edifici, negli avamposti e nel dungeon i colori sono normali. Filtro M_PP_Soglia (stencil 1 = resta a colori).
	// esecuzioni in piazza col karma negativo (GolaCity.cpp)
	float EsecT = 300.f, EsecFase = 0.f; int32 EsecPasso = 0, EsecSeme = 0; FVector EsecPos = FVector::ZeroVector; TWeakObjectPtr<AActor> EsecPalo, EsecVittima; TArray<TWeakObjectPtr<AActor>> EsecAttori; void EsecuzioneTick(float Dt, class AGolaCharacter* P);
	// borgo e culto della Fiamma (GolaBorgo.cpp)
	const FVector GolaVoragine = FVector(0.f, 10500.f, 0.f); const float GolaRaggio = 6000.f; const float SogliaMura = 19500.f;   // la Gola al CENTRO di Soglia (120 m), le mura rotonde a 195 m
	FVector BorgoLuogo(const FString& Kind) const;
	TArray<FVector> PiazzePos, Edicole, BottegaPos, CampiPos, OrtiPos, FarmHomes, ServiziPos; TArray<FString> PiazzeNomi; TArray<TPair<FVector, FString>> PrivateHomes;
	void BuildBorgo(TSet<FIntPoint>& Used, TFunctionRef<void(FVector, FVector, const TCHAR*, const TCHAR*, FLinearColor)> House); bool BorgoPlace(const FString& Kind, FVector& Out) const;
	int32 FedeLastBell = -1; float ProcS = 0.f; TArray<TWeakObjectPtr<AActor>> Processione; void FedeTick(float Dt, class AGolaCharacter* P); bool FedeInteract(const FString& K, class AGolaCharacter* P);
	int32 EsecPiazza = 0; int32 PiazzaQui = -1;
	TWeakObjectPtr<class AGolaFoe> CoppiaErebo, CoppiaNyx; bool bCoppiaLutto = false; void CoppiaInizia(class AGolaFoe* Erebo, const FVector& At); void GolaMoodRefresh(); void SpawnRahu(); TWeakObjectPtr<class AGolaFoe> RahuF; bool bRahuEclissi = false; void CoppiaTick(float Dt, class AGolaCharacter* P); class AGolaFoe* SpawnNyxAt(const FVector& At, int32 Piano);
	// IL FINALE (GolaFinale.cpp): piano 101 con Abel, il villaggio dei servi, il gigante a tasti a tempo, dentro il gigante, Abel muore
	int32 FinFase = 0, FinPasso = 0, FinUccisi = 0, FinServiTot = 0, FinUltimoAvviso = -1, FinSquarci = 0; float FinT = 0.f, FinOndaT = 0.f, FinCadeT = 0.f; bool bFinMira = false; FVector FinIsaiaPos = FVector::ZeroVector;
	TWeakObjectPtr<class AGolaFoe> FinAbel; TWeakObjectPtr<AActor> FinMiraA; TArray<TWeakObjectPtr<class AGolaFoe>> FinServi; TArray<TWeakObjectPtr<AActor>> FinGigante; TArray<FVector> FinGiganteOff;
	int32 QteKind = -1, QteOk = 0, QteN = 7; float QteT = 0.f, QteMax = 1.f; bool QteAttivo() const { return QteKind >= 0; } static const TCHAR* QteTesto(int32 K) { return K == 0 ? TEXT("ATTACCA!  (clic sinistro)") : K == 1 ? TEXT("SCHIVA!  (spazio)") : TEXT("AFFERRA!  (E)"); }
	FVector AppoggioScelto = FVector::ZeroVector;
    bool bArrivoVerificato = false;
	int32 TracciaDa = 0; // positivo per uscita giocata, negativo per discesa da avamposto
	TWeakObjectPtr<class AGolaFoe> FinDuelloMira;
	bool ZeroInvito(const FString& K); void ZeroScegli(int32 Idx);
	void FinaleScegli(int32 Idx); void FinaleRiprendi(); void FinaleGigante(); void FinaleChiudi();
	void EnterFinale(); void FinaleTick(float Dt, class AGolaCharacter* P); void QtePremi(int32 K, class AGolaCharacter* P); void FinaleDentro(class AGolaCharacter* P); bool FinaleInteract(const FString& K, class AGolaCharacter* P); void FinaleFine(class AGolaCharacter* P); class AGolaFoe* FinaleAbel(const FVector& At, bool bUltimo);
	TArray<FGolaRissa> Risse; void RissaSpawn(int32 Ai, class AGolaCharacter* P); void RissaTick(float Dt, class AGolaCharacter* P);
	TArray<uint8> ZoneMap; TArray<FIntRect> ZoneRects; int32 ZonaAttuale = 0; FString NomeZona(int32 Z) const;   // aree numerate stile Monster Hunter
	bool bSogliaGrigia = false; void FiltroSoglia(class AGolaCharacter* P); UPROPERTY() class UMaterialInterface* PPSoglia = nullptr;
	TArray<TWeakObjectPtr<class APointLight>> FloorLights; float LuciT = 0.f; void LuciTick(float Dt, class AGolaCharacter* P);
	int32 AvampostoN = 0; void EnterAvamposto(int32 N); static int32 AvampostoDi(int32 PianoDopo); FString AvampostoVoce(int32 k) const; void AvampostoRipara(class AGolaCharacter* P);
	TArray<FGolaVoceNegozio> NegozioVoci; FString NegozioKind; int32 NegozioTab = 0;
	void NegozioApri(const FString& Kind); bool NegozioCompra(int32 i, class AGolaCharacter* P); bool NegozioVendi(const FString& Id, class AGolaCharacter* P);
	TArray<FString> NegozioVendibili(class AGolaCharacter* P) const; int32 NegozioPrezzoVendita(class AGolaCharacter* P, const FString& Id) const; FString NegozioNomeVendibile(class AGolaCharacter* P, const FString& Id) const;
	static int32 PescaNumEsche(); static FString PescaEscaNome(int32 i); static int32 PescaEscaPrezzo(int32 i); static int32 PescaNumPesci(); static FString PescaPesceNome(int32 i); static int32 PescaNumPremi(); static FString PescaPremioNome(int32 i); static int32 PescaPremioCosto(int32 i);
	float MiraLegame = 10.f; TMap<FString, int32> MiraFatte; TArray<int32> MiraPick; int32 MiraCarte = 7, MiraPunti = 0, MiraMano = 0;
	void MiraOpen(); void MiraChoose(const FString& Flag); void MiraNode(const FString& Line, const TArray<struct FGolaChoice>& C); FString MiraUltimeParole() const;
	int32 FamStage() const; void FamilyDay(); FString FamilyLine(const FString& Who) const; bool FamilyPresent(const FString& Who) const;
	float MountFearCd = 0.f, MountBiteCd = 0.f; void MountTick(float Dt, class AGolaCharacter* P);
	void ThiefTick(float Dt, class AGolaCharacter* P); bool TryCatchThief(int32 Body, class AGolaCharacter* P); static constexpr int32 CrowdPoolN = 70; float CrowdAssignT = 0.f; int32 CrowdFrame = 0; bool bMenuLeggero = false; int32 CrowdRayCursor = 0; float CrowdMid = 8000.f, CrowdFar = 15000.f; TWeakObjectPtr<class UHierarchicalInstancedStaticMeshComponent> CrowdImpostors;
	TMap<FString, FVector> CityDoors; TArray<FVector> CityHomes;
	void BuildCityDistricts(TFunctionRef<void(FVector, FVector, const TCHAR*, const TCHAR*, FLinearColor)> House); void BuildCrowd(); void CrowdTick(float Dt, class AGolaCharacter* P);
	void CrowdHurt(int32 Agent, float Dmg, class AGolaCharacter* P); FString CrowdTalk(int32 Body) const; FVector CityPlace(const FString& Kind) const;
	int32 PrincipeFloor = -1; void PrincipeSpawn(int32 F); void PrincipeMorto(class AGolaCharacter* P);
	int32 CityChaos = 0;   // 0 normale, 1 tensione (dopo il massacro), 2 RIVOLTA dei bassifondi: re ucciso, regina prigioniera del Re dei Banditi, città in mano ai banditi
	void ChaosStep();
	int32 RattiGiornoFatto = -1; FString RattoLabel(int32 i) const; void RattiScommessa(int32 Ratto, int32 Puntata, class AGolaCharacter* P);
	TArray<FGolaCavalcatura> Stalla; TArray<FGolaPuledro> Puledri; int32 StallaSel = -1, StallaBox = 4, CorsaGiorno = -1; void ScuderiaAzione(const FString& A, class AGolaCharacter* P); void ScuderiaGiorno();
	static int32 BabaCount(); static FString BabaLabel(int32 i); static FLinearColor BabaColor(int32 i); void BabaBuy(int32 i, class AGolaCharacter* P);
	FString CrowdWhere(const FGolaCrowdAgent& A, float H, float* NextH = nullptr, FString* NextPlace = nullptr) const;
	void BuildCitizens(); void CitizensTick(float Dt, AGolaCharacter* P); void CitizenPlay(FGolaCitizen& C, const TCHAR* Act);
	// ---- FAUNA (GolaAI.cpp): stormi di pipistrelli che si alzano e tradiscono la tua posizione, lucciole, braci della Selva ----
	void NemesisOnPlayerDied(AGolaCharacter* P); void SpawnNemeses(int32 F); void NemesisTick(float Dt, AGolaCharacter* P); void NemesisOnFoeDied(AGolaFoe* F);
	TWeakObjectPtr<AGolaFoe> NemesisFoe; bool bNemesisBar = false;
	// audio d'ambiente: un loop per bioma (2D) + la Selva di Brace che crepita (3D). Vedi GolaAudio.h
	UPROPERTY() UAudioComponent* Ambient = nullptr; UPROPERTY() UAudioComponent* AmbientBrace = nullptr;
	void StartAmbient(const FString& Kit, const FVector* BraceLoc);
	TArray<FGolaTrap> Traps; void BuildTraps(int32 F, const TArray<FIntRect>& Rooms); void TrapTick(float Dt, AGolaCharacter* P);   // i mostri stupidi ci finiscono dentro, i furbi no
	TArray<FGolaCritter> Critters; TSet<int32> ColoniesAlarmed; void BuildFauna(int32 F); void FaunaTick(float Dt, AGolaCharacter* P);
	// ---- LA GOLA RESPIRA (GolaAI.cpp): regista dell'intensità, rumori, eventi del bioma, pericoli ambientali ----
	UPROPERTY(BlueprintReadOnly) float Tension = 0.f;           // 0 calma .. 1 picco
	UPROPERTY(BlueprintReadOnly) int32 DirPhase = 0;            // 0 quiete, 1 crescita, 2 picco, 3 respiro
	float DirT = 0.f, CalmT = 0.f, BiomeEventT = 70.f, NoiseT = 0.f, RecentDmg = 0.f, PrevPlayerHP = -1.f, DarkT = 0.f, BraceSayT = 0.f; int32 PrevAmmo = -1;
	void MakeNoise(const FVector& Where, float Radius, bool bPlayer);
	void NoiseTick(float Dt, AGolaCharacter* P);
	void DirectorTick(float Dt, AGolaCharacter* P);
	void BiomeEvent(AGolaCharacter* P);
	void HazardTick(float Dt, AGolaCharacter* P);
	bool InBrace(const FVector& L) const { if (BraceRoom.Area() <= 0) return false; const int32 x = FMath::RoundToInt(L.X / Tile) + MapN / 2, y = FMath::RoundToInt(L.Y / Tile) + MapN / 2; return x >= BraceRoom.Min.X && x < BraceRoom.Max.X && y >= BraceRoom.Min.Y && y < BraceRoom.Max.Y; }                                          // stanza della Selva di Brace sul piano corrente (vuota se assente)
	FVector TileToWorld(FIntPoint T, float Z = 0) const { const float Wx = (T.X - MapN / 2) * Tile, Wy = (T.Y - MapN / 2) * Tile; return FVector(Wx, Wy, Z + GolaRilievoQuota(Wx, Wy)); }   /* (14 nov) i piani non sono piu piatti: la quota del terreno (GolaPavimento.cpp) */
	bool IsWalkableWorld(const FVector& L) const { return Map.Num() == MapN * MapN && Walk(FIntPoint(FMath::RoundToInt(L.X / Tile) + MapN / 2, FMath::RoundToInt(L.Y / Tile) + MapN / 2)); }
	bool Walk(FIntPoint T) const { return T.X >= 0 && T.Y >= 0 && T.X < MapN && T.Y < MapN && Map.IsValidIndex(T.Y * MapN + T.X) && Map[T.Y * MapN + T.X] != 0; }
	FIntPoint RandomWalkable() const;
	int32 MajorBrainOf(int32 F) const; int32 MiniBrainOf(int32 F) const;
	EGuildRank RankFor(int32 Points) const; int32 RankMaxFloor(EGuildRank R) const;
	void CheckRank(AGolaCharacter* P);

	// placeholder assets
	UPROPERTY() UStaticMesh* CubeMesh; UPROPERTY() UStaticMesh* CylMesh; UPROPERTY() UStaticMesh* SphereMesh; UPROPERTY() UStaticMesh* PlaneMesh;
	UPROPERTY() UMaterialInterface* BaseMat;
	AActor* Prop(UStaticMesh* M, FVector Loc, FVector Scale, FLinearColor Col, bool bCollide = true, bool bPhysics = false, const FString& Tag = "");
	UMaterialInterface* TexMatFor(UObject* Outer, FLinearColor Col, const FVector& Sc, int32 Forza = 0);   // texture vera per cubi e cilindri (nullptr = resta il colore liscio)
	void BuildDB();
};
