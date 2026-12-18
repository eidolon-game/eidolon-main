#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GolaTypes.h"
#include "GolaSkills.h"
#include "GolaAppearance.h"
#include "GolaWeapons.h"
#include "GolaGear.h"
#include "GolaPerks.h"
#include "GolaCharacter.generated.h"

class USpringArmComponent; class UCameraComponent; class UInputMappingContext; class UInputAction;
class AGolaFoe; class UPhysicsHandleComponent; class UStaticMeshComponent;

UCLASS()
class LAGOLA_API AGolaCharacter : public ACharacter {
	GENERATED_BODY()
public:
	AGolaCharacter();
	virtual void Tick(float Dt) override;
	virtual void SetupPlayerInputComponent(UInputComponent* PIC) override;
	virtual void BeginPlay() override;

	// ---------- Components ----------
	UPROPERTY(VisibleAnywhere) USpringArmComponent* Boom;
	UPROPERTY(VisibleAnywhere) UCameraComponent* Cam;
	UPROPERTY(VisibleAnywhere) UCameraComponent* FPCam;
	UPROPERTY(VisibleAnywhere) UStaticMeshComponent* WeaponMesh;
	UPROPERTY(VisibleAnywhere) UStaticMeshComponent* ShieldMesh;
	UPROPERTY(VisibleAnywhere) UPhysicsHandleComponent* Grab;

	// ---------- Input ----------
	UPROPERTY(EditAnywhere, Category="Input") UInputMappingContext* IMC;
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Move;
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Look;
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Attack;
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Block;
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Roll;
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Interact;
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_View;
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Grab;
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Throw;
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Class1;
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Class2;
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Class3;
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Class4;
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Dono1; // Shift: Passo Grigio
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Dono2; // F: Mano di Cenere
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Dono3; // G: Ultima Forma
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Pause;

	// ---------- Stats ----------
	UPROPERTY(BlueprintReadOnly) EGolaClass Cls = EGolaClass::Spadaccino;
	UPROPERTY(BlueprintReadOnly) float HP = 100, MaxHP = 100, Stamina = 100, MaxStamina = 100;
	UPROPERTY(BlueprintReadOnly) int32 Level = 1, XP = 0;
	UPROPERTY(BlueprintReadOnly) int32 StatVita = 3, StatStamina = 3, StatForza = 3, StatDestrezza = 3, StatSpirito = 3, FreePoints = 2;   // si parte da 3 in tutto (come in Cyberpunk) e 2 punti liberi
	UPROPERTY(BlueprintReadOnly) float Vuoto = 0;          // 0..100, scende solo al fuoco
	UPROPERTY(BlueprintReadOnly) float Lacer = 0;          // 0..100, non scende mai
	UPROPERTY(BlueprintReadOnly) EGuildRank Rank = EGuildRank::F;
	UPROPERTY(BlueprintReadOnly) int32 GuildPoints = 0;
	UPROPERTY(BlueprintReadOnly) bool bFirstPerson = false;
	UPROPERTY(BlueprintReadOnly) FString LastMsg;
	UPROPERTY(BlueprintReadOnly) bool bHasFloorKey = false;
	UPROPERTY(BlueprintReadOnly) int32 Potions = 2;
	UPROPERTY(BlueprintReadOnly) int32 Monete = 0;
	bool bGodMode = false;
	float LastSwingAt = -10.f, SwingGap = 10.f;
	float RollStartAt = -10.f, LastRollEnd = -10.f, PerfectDodgeCd = 0.f, SwingMul = 1.f, SwingRangeAdd = 0.f; bool bCritNext = false;   // schivata perfetta, affondo dopo la capriola   // anti-spam della parata: chi martella il tasto non para
	float MeleeHoldT = -1.f; void ChargedSpin();   // tieni premuto l'attacco: dopo 0,7 s fendente rotante caricato
	TWeakObjectPtr<AGolaFoe> LockTarget; void ToggleLock();   // aggancio del bersaglio (Tab / rotellina): la camera segue il nemico
	float ShakeT = 0.f, ShakeDur = 0.1f, ShakeAmp = 0.f; void Kick(float Amp, float Dur) { if (Amp >= ShakeAmp * (ShakeT / FMath::Max(ShakeDur, 0.01f))) { ShakeAmp = Amp; ShakeDur = Dur; ShakeT = Dur; } }   // scossa della camera sui colpi                                   // menu di prova: nessun danno          // lasciate dai nemici: servono per comprare cavalcature e servizi
	UPROPERTY(BlueprintReadOnly) int32 MountsOwned = 0;     // bit 0 cavallo, 1 cervo, 2 cinghiale
	static int32 MountPrice(int32 K) { return K == 1 ? 180 : K == 2 ? 140 : 60; }
	bool OwnsMount(int32 K) const { return (MountsOwned >> K) & 1; }
	bool CanCallMount(FString& Why) const;
	UPROPERTY(BlueprintReadOnly) bool bHasCompass = false; float CompassT = 0;
	UPROPERTY() class AGolaFamiliar* Familiar = nullptr;
	UFUNCTION(BlueprintCallable) void SetFamiliar(uint8 Kind);
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Compass;
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Potion;
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Drink;   // J: Acqua benedetta
	UPROPERTY(EditAnywhere, Category="Input") UInputAction* IA_Skills;  // K: alberi delle abilità

	// ---------- SETE (stile Dark Cloud) ----------
	// Scende solo nel dungeon. A 0 la vita cola via. Si ripristina con l'ACQUA BENEDETTA (casse, erborista, fonti nel dungeon).
	UPROPERTY(BlueprintReadOnly) float Sete = 100.f;
	UPROPERTY(BlueprintReadOnly) int32 AcquaBenedetta = 3;
	UFUNCTION(BlueprintCallable) void Drink();
	void SeteTick(float Dt);

	// ---------- ASPETTO / CREATORE ----------
	UPROPERTY(BlueprintReadOnly) FGolaAppearance Look;
	UPROPERTY(BlueprintReadOnly) bool bCreatorOpen = false;  // aperto dal menù (Nuova partita) o dallo specchio in città
	// ---------- STATO DELL'INTERFACCIA: titolo -> introduzione -> creatore -> gioco ----------
	UPROPERTY(BlueprintReadOnly) int32 UIState = 0;           // 0 titolo, 1 introduzione, 2 creatore, 3 gioco
	UPROPERTY(BlueprintReadOnly) bool bPad = false;           // ultimo dispositivo usato: controller (true) o tastiera/mouse
	float PlayT = 0.f;                                        // secondi di gioco dall'inizio (per i suggerimenti dei primi minuti)
	float LastMsgT = 0.f;                                     // il messaggio al centro sparisce da solo
	int32 CreatorTab = 0, CreatorRow = 0; bool bCreatorFromMirror = false;
	int32 DlgSel = 0, SkillSel = 0; int32 TracerCount = 0; float DeathFx = 0.f;
	struct FPop { FVector Loc; float Amount; float T; bool bOnPlayer; bool bCoin = false; int32 Elem = -1; bool bCrit = false; }; TArray<FPop> Pops; int32 PopElem = -1; bool bPopCrit = false;   // numeri dei danni che salgono e svaniscono                                         // scelta evidenziata nei dialoghi
	void EnterMenuCamera(int32 State);                        // inquadrature di titolo/creatore
	void StartPlay();                                         // chiude i menù, attiva i comandi di gioco
	void OpenCreator(bool bFromMirror);
	bool bBodyHidden = false; void SetBodyHidden(bool bHide);
	bool bOnStage = false; FVector PreStageLoc = FVector::ZeroVector; UPROPERTY() TArray<AActor*> StageActors; void EnterCreatorStage(bool bEnter);
	void CloseCreator(bool bConfirm);
	// ---------- COLLAUDO (console: gola.Collaudo) ----------
	int32 PhotoStep = -1; float PhotoT = 0.f; bool bPhotoPrepared = false; UPROPERTY() class ACameraActor* PhotoCam = nullptr; void StartPhotoTour(); void PhotoTick(float Dt);
	int32 TestStep = -1; float TestT = 0.f; TArray<FString> TestLog; void TestTick(float Dt); void StartSelfTest();
	float PartitaT = -1.f; void PartitaTick(float Dt);   // -partita: un "giocatore automatico" gioca 3 minuti e annota dove si blocca
	UPROPERTY(BlueprintReadOnly) int32 CreatorIdx = 0;
	void CreatorKey(int32 K);  // 0 meno, 1 più, 2 casuale, 3 conferma
	void ApplyLook();
	// ---- CORPO VERO (GolaPlayerBody.cpp): SK_Gola_Corpo di Blender con 46 morph pilotate dal creatore, capelli/barba/corna sull'osso della testa, animazioni per stato ----
	UPROPERTY(VisibleAnywhere) UStaticMeshComponent* HairMesh = nullptr;
	UPROPERTY(VisibleAnywhere) UStaticMeshComponent* BeardMesh = nullptr;
	UPROPERTY(VisibleAnywhere) UStaticMeshComponent* HornMesh = nullptr;
	UPROPERTY() TArray<UStaticMeshComponent*> IrisParts;   // iride + pupilla di ciascun occhio (dischi davanti al bulbo)
	void ApplyIris();
	UPROPERTY(VisibleAnywhere) USkeletalMeshComponent* GearMesh = nullptr;   // set della classe (SK_Gola_Set_*), segue lo scheletro e le morph del corpo
	void ApplyClassGear();
	bool bGolaBody = false; FString PlayerAnimCur; float PlayerAnimLock = 0.f; int32 LastCombo = -1;
	void SetupGolaBody(); void ApplyMorphs(); void ApplyHeadParts(); void UpdatePlayerAnim(float Dt); void PlayerAnim(const TCHAR* Act, bool bLoop, float Lock = 0.f);

	// ---------- ALBERI DELLE ABILITÀ ----------
	UPROPERTY(BlueprintReadOnly) TSet<FString> Perks;
	UPROPERTY(BlueprintReadOnly) int32 PerkPoints = 0;
	UPROPERTY(BlueprintReadOnly) bool bSkillsOpen = false;
	UPROPERTY(BlueprintReadOnly) int32 SkillTreeIdx = 0;   // 0..4: Forza, Riflessi, Tempra, Arcano, Sangue freddo
	float ArmaVivaT = 0.f;
	bool bSecondLifeUsed = false;
	UFUNCTION(BlueprintCallable) bool HasPerk(const FString& Id) const { return Perks.Contains(Id); }
	UFUNCTION(BlueprintCallable) int32 AttrValue(const FString& Attr) const;
	UFUNCTION(BlueprintCallable) bool CanBuyPerk(const FString& Id, FString& Why) const;
	UFUNCTION(BlueprintCallable) bool BuyPerk(const FString& Id);
	UFUNCTION(BlueprintCallable) EGolaTree CurrentTree() const;
	TArray<FGolaPerk> TreePerks(EGolaTree T) const;
	void SkillsPressed(); void SkillsBuy(int32 Idx); void SkillsCycle(int32 Dir); bool SpendAttr(int32 TreeIdx);

	// ---------- Combat state ----------
	bool bBlocking = false, bRolling = false, bAttacking = false, bStaggered = false, bAvatar = false;
	float RollT = 0, AttackT = 0, StaggerT = 0, AvatarT = 0, BlockRaisedAt = -1, PerfectGuardWindow = 0.15f;
	float AttackCd = 0, DonoCd1 = 0, DonoCd2 = 0, DonoCd3 = 0, IFrames = 0;
	int32 Combo = 0;
	float UndergroundTime = 0, WhisperT = 0;
	FVector2D MoveInput;

	// weapon
	// armi stile Dark Cloud (GolaGear): inventario e arma impugnata. Se ce n'è una, il danno usa il nuovo sistema.
	UPROPERTY() TArray<FGolaArma> Armi; UPROPERTY() int32 ArmaSel = -1;
	UPROPERTY() FGolaPersonaggio Pg;   // abilità stile Skyrim: salgono usandole (GolaPerks)
	void UsaAbilita(EGolaAbilita A, float Quanto); EGolaAbilita AbilitaArma() const;
	UPROPERTY() TArray<FGolaAccessorio> Borsa;   // accessori/gemme/sfere non ancora incastonati
	UPROPERTY() TArray<FGolaArmatura> Indossa;   // armature indossate (una per posto)
	UPROPERTY() TArray<FGolaArmatura> ArmatureBorsa;   // armature tolte o comprate da cambiare (menu EQUIPAGGIAMENTO)
	float FuriaT = 0.f;   // furia (dopo la morte di Mira): danni raddoppiati, nessun dolore
	float DifesaArmature() const; uint32 AbilArmature() const; bool bUltimoRespiroUsato = false; float RegenAcc = 0.f;
	FGolaArma* ArmaInMano() { return Armi.IsValidIndex(ArmaSel) ? &Armi[ArmaSel] : nullptr; }
	UPROPERTY(BlueprintReadOnly) FGolaWeaponDef Weapon;
	// ---- ARMA STILE DARK CLOUD: statistiche che crescono, gemme, evoluzione a rami ----
	UPROPERTY(BlueprintReadOnly) FGolaWeaponStats WStats;
	UFUNCTION(BlueprintCallable) void EquipWeapon(const FString& Name);
	UFUNCTION(BlueprintCallable) bool TryEvolve(int32 BranchIdx, FString& Out);       // alla fucina
	UFUNCTION(BlueprintCallable) bool ApplyGem(const FString& Material, FString& Out); // +6 alla statistica della gemma
	FString WeaponSheet() const;                                                        // testo per il HUD/fucina
	UPROPERTY(BlueprintReadOnly) int32 WeaponLevel = 1, WeaponABS = 0;
	UPROPERTY(BlueprintReadOnly) float WeaponWHP = 100;
	int32 Ammo = 6, MaxAmmo = 6; float ReloadT = 0; float BowCharge = 0; bool bBowCharging = false;
	// ---- MANI (7 novembre): l'arma decide se l'altra mano è libera. 0 vuota, 1 scudo, 2 magia, 3 magia in entrambe le mani (senza arma) ----
	UPROPERTY() uint8 ManoSx = 0; UPROPERTY() int32 ElemMagia = 0;
	bool bColpoMagico = false; int32 ElemColpoMagico = 0; float MagiaPotenza = 0.f; bool ArmaADueMani(); void CicloManoSx(); void CicloElemMagia(); FString DescMani(); void LanciaMagia(bool bForte); float MagiaCd = 0.f;
	// ---- MOSSA SPECIALE (L1+R1 / X) e MODALITÀ (L3+R3 / T), legate all'arma e agli alberi delle abilità ----
	float BarraMossa = 0.f, BarraModo = 0.f, ModoT = 0.f, ModoDur = 0.f; int32 ModoAtt = -1; int32 ModoScelto = -1; TArray<float> ModoCd; uint32 ModoVuln = 0; bool bModoRespiro = false;
	void MossaSpeciale(); void AttivaModalita(); void CicloModalita(); void FineModalita(); TArray<int32> ModalitaSbloccate(); static const TCHAR* NomeModo(int32 M); static FString DescModo(int32 M);
	void ModoTick(float Dt); float ModoMulDanno() const; float ModoMulSubito() const; bool bInFurtiva() const { return ModoAtt == 3; } int32 ElemPatto() const;
	int32 ChordPend = 0; float ChordT = 0.f; bool bChordRun = false; bool ChordGate(int32 Id);

	// ---------- API ----------
	UFUNCTION(BlueprintCallable) void SetClass(EGolaClass C);
	UFUNCTION(BlueprintCallable) void ToggleView();
	UFUNCTION(BlueprintCallable) void ToggleMount();
	UPROPERTY(BlueprintReadOnly) bool bMounted = false; float TrampleCd = 0;
	UPROPERTY(VisibleAnywhere) UStaticMeshComponent* MountMesh;
	UPROPERTY(VisibleAnywhere) USkeletalMeshComponent* MountRig;
	UPROPERTY(VisibleAnywhere) class UPointLightComponent* PlayerAura;   // "aura": luce del colore della classe, viola con la Lacerazione, rossa quando stai morendo
	float AuraPh = 0.f; void AuraTick(float Dt);   // cavallo riggato di Blender (se importato), altrimenti MountMesh statica
	bool bMountRigged = false; FString MountAnimCur; void SetupMountRig(); void UpdateMountAnim();
	int32 MountKind = 0;   // 0 cavallo, 1 cervo bianco (veloce), 2 cinghiale da guerra (lento, travolge forte): E alla stalla per cambiarla
	void SwitchMount(); const TCHAR* MountAsset() const; float MountSpeed() const;
	UFUNCTION(BlueprintCallable) void AddXP(int32 Amount);
	UFUNCTION(BlueprintCallable) void AddVuoto(float Amount);
	UFUNCTION(BlueprintCallable) void RestAtFire();
	UFUNCTION(BlueprintCallable) float DamageMul() const;
	UFUNCTION(BlueprintCallable) void Say(const FString& S);
	UFUNCTION(BlueprintCallable) int32 LacerLevel() const; // 0..5 doni
	UFUNCTION(BlueprintCallable) FString VuotoLevelName() const;

	class AGolaChest* NearChest() const;   // pubblica: la usa anche il HUD
	/** Called by foes. Returns true if damage went through. Implements MGR parry, shield, roll. */
	bool ReceiveHit(AGolaFoe* From, const FGolaAttackDef& Atk, const FVector& FromLoc);
	float StepT = 0.f;   // passi: timer tra un suono e l'altro
	TWeakObjectPtr<class AGolaFoe> LastHitBy; float LastHitTime = -100.f;   // per la Nemesi: chi ti ha colpito per ultimo (e quando)
	void OnKilledFoe(AGolaFoe* F);
	void Die();

protected:
	void Move(const struct FInputActionValue& V); void LookInput(const FInputActionValue& V);   // rinominata: "Look" è già il membro FGolaAppearance
	void AttackPressed(); void AttackReleased(); struct FGolaBersaglio BersaglioDi(const class AGolaFoe* F); void AdeguaStileAllArma();
public:
	// STATI ALTERATI: 0 Veleno, 1 Bruciatura, 2 Congelamento, 3 Paralisi, 4 Luccicanza, 5 Disperazione (0..100)
	float Stato[6] = {0,0,0,0,0,0}; float GeloBloccoT = 0.f, ParalisiT = 0.f, SoffreT = 0.f, StatiVfxT = 0.f, BuioCheckT = 0.f, VoltoT = 0.f; bool bAlBuio = false; float VoltoKarma = -999.f;
	void StatiTick(float Dt); void AccumulaStato(int32 I, float Q); float KarmaOra() const;
	float StatiMulDanno() const; float StatiMulDifesa() const; float StatiMulVel() const;
	bool LuceNemica() const { return Stato[4] > 1.f && KarmaOra() < 0.f; } bool BuioNemico() const { return Stato[5] > 1.f && KarmaOra() > 0.f; }
	static const TCHAR* NomeStato(int32 I); static FLinearColor ColoreStato(int32 I); void AggiornaVolto();
	UPROPERTY() class USceneCaptureComponent2D* RitrattoCap = nullptr;
	UPROPERTY() class UTextureRenderTarget2D* RitrattoRT = nullptr;
	double RitrattoUltimo = 0.0;
	class UTextureRenderTarget2D* Ritratto();
	float OlioT = 0.f, CoteT = 0.f;   // sostanze sull'arma: olio (non si consuma), cote (più taglio)
	static bool EPolvere(const FString& N);
	FString Attivi[3];   // ACTIVE ITEM alla Dark Cloud: tre oggetti a portata di mano (tasti 1, 2, 3)
	bool UsaOggetto(const FString& Nome); int32 QuantiOggetti(const FString& Nome) const; bool ButtaOggetto(const FString& Nome); static FString DescOggetto(const FString& Nome); static int32 CuraDi(const FString& Nome);   // il volto del personaggio, ripreso dal vivo (luce piatta, come un'illustrazione)
protected:
	void BlockPressed(); void BlockReleased();
	void RollPressed(); void InteractPressed(); void GrabPressed(); void ThrowPressed();
	void Dono1(); void Dono2(); void Dono3(); void PausePressed(); void PotionPressed(); void CompassPressed();
	void DoSwing(); void DoShoot(); void DealDamage(AGolaFoe* F, float Dmg, bool bPerfect);
	bool TryParry(AGolaFoe* From, const FGolaAttackDef& Atk, const FVector& FromLoc, bool& bPerfect);
	void Riposte(AGolaFoe* F);
	void VuotoTick(float Dt);
	void ApplyLacerCap();
	void UpdateGrab(float Dt);
	TArray<AGolaFoe*> FoesInCone(float Range, float HalfAngleDeg) const;
	UPROPERTY() class UPrimitiveComponent* Held = nullptr;
	float HeldDist = 200.f;
};
