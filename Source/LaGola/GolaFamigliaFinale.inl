// Le identità sono quelle scelte all'inizio. Nessun nuovo sorteggio al rientro.
extern AActor* GolaGenitoreScena(AGolaGameMode*, const FVector&, bool, bool, bool);
extern void GolaGenitoreCade(AGolaGameMode*);
extern float GolaTerrenoAltezza(float X, float Y);
extern void GolaVarchiServi(AGolaGameMode*, AGolaCharacter*, int32, bool, TArray<FTransform>&);

extern void GolaRiscontroServo(AGolaFoe*, const FTransform&, bool);

namespace GolaFamigliaFinale
{
	enum class EGenitore : uint8 { Assente, Isaia, Eva };

	static bool Strage(const AGolaGameMode* GM)
	{
		return GM->Flags.Contains(TEXT("fam_strage_a")) || GM->Flags.Contains(TEXT("fam_strage_b"));
	}

	static EGenitore Vivo(const AGolaGameMode* GM)
	{
		const bool Padre = GM->Flags.Contains(TEXT("fam_dubbio_papa"));
		const bool Madre = GM->Flags.Contains(TEXT("fam_dubbio_mamma"));
		if (!GM->Flags.Contains(TEXT("fam_indagine")) || Padre == Madre) return EGenitore::Assente;
		const bool Isaia = Strage(GM) ? Padre : Madre;
		if (Isaia && GM->Flags.Contains(TEXT("fam_morto_papa"))) return EGenitore::Assente;
		if (!Isaia && (GM->Flags.Contains(TEXT("fam_morta_mamma")) || GM->Flags.Contains(TEXT("fam_morto_mamma"))))
			return EGenitore::Assente;
		return Isaia ? EGenitore::Isaia : EGenitore::Eva;
	}

	static EGenitore Rialzato(const AGolaGameMode* GM)
	{
		if (!Strage(GM) || GM->Flags.Contains(TEXT("fin_alleanza")) || GM->Flags.Contains(TEXT("fam_servi")) ||
			!GM->Flags.Contains(TEXT("fin_genitore_ferito"))) return EGenitore::Assente;
		const EGenitore AlFondo = Vivo(GM);
		if (AlFondo == EGenitore::Isaia && GM->Flags.Contains(TEXT("fam_morta_mamma"))) return EGenitore::Eva;
		if (AlFondo == EGenitore::Eva && GM->Flags.Contains(TEXT("fam_morto_papa"))) return EGenitore::Isaia;
		return EGenitore::Assente;
	}

	// Dopo BeginPlay il Servo ha gia' il corpo e le animazioni. Ripristina
	// solo l'aspetto domestico della prima vittima, lasciando intatta la capsula.
	static void AspettoRialzato(AGolaFoe* Servo, EGenitore Chi)
	{
		if (Chi == EGenitore::Assente || !IsValid(Servo)) return;
		USkeletalMeshComponent* Figura = Servo->GetMesh();
		const UCapsuleComponent* Capsula = Servo->GetCapsuleComponent();
		const USkeletalMesh* Corpo = IsValid(Figura) ? Figura->GetSkeletalMeshAsset() : nullptr;
		const TCHAR* Atteso = Chi == EGenitore::Isaia
			? TEXT("/Game/LaGola/Creatures/Cittadino_1/SK_Cittadino_1.SK_Cittadino_1")
			: TEXT("/Game/LaGola/Creatures/Cittadino_2/SK_Cittadino_2.SK_Cittadino_2");
		if (!Servo->bRigged || !IsValid(Capsula) || !IsValid(Corpo) || Corpo->GetPathName() != Atteso)
		{
			UE_LOG(LogTemp, Warning, TEXT("[GENITORE_ASPETTO] modello diverso per %s, atteso %s, trovato %s"),
				*Servo->GetName(), Atteso, *GetPathNameSafe(Corpo));
			return;
		}

		const FBoxSphereBounds Limiti = Corpo->GetImportedBounds();
		const double Altezza = 2. * Limiti.BoxExtent.Z;
		const double Scala = Altezza >= 1. && Altezza <= 2.5 ? 100. : 1.;
		// Stessa base dei piedi di GolaGroundRig, qui relativa alla capsula.
		FVector Posizione = Figura->GetRelativeLocation();
		Posizione.Z = -Capsula->GetUnscaledCapsuleHalfHeight() - (Limiti.Origin.Z - Limiti.BoxExtent.Z) * Scala;
		Figura->SetRelativeScale3D(FVector(Scala));
		Figura->SetRelativeLocation(Posizione);
		Figura->EmptyOverrideMaterials();
		UE_LOG(LogTemp, Display, TEXT("[GENITORE_ASPETTO] id=%s corpo=%s altezza_cm=%.2f materiali=%d"),
			*Servo->GetName(), *Corpo->GetName(), Altezza * Scala, Figura->GetNumMaterials());
	}

	static void Fondo(AGolaGameMode* GM, const FVector& Punto)
	{
		const EGenitore Chi = Vivo(GM);
		if (!Strage(GM) || Chi == EGenitore::Assente || GM->Flags.Contains(TEXT("fin_villaggio"))) return;
		GolaGenitoreScena(GM, Punto, Chi == EGenitore::Isaia, true, true);
		if (GM->Flags.Contains(TEXT("fin_genitore_ferito"))) return;
		GM->Flags.Add(TEXT("fin_genitore_ferito"));
		GM->Msg(Chi == EGenitore::Isaia
			? TEXT("Abel ferisce Isaia davanti alla culla. «Hai voluto guardare nella culla, fratello. Adesso guarda questo.»")
			: TEXT("Abel ferisce Eva davanti alla culla. «Hai voluto guardare nella culla, fratello. Adesso guarda questo.»"));
	}

	static void Addio(AGolaGameMode* GM, const FVector& Punto, bool bSonno)
	{
		const EGenitore Chi = Vivo(GM);
		if (!Strage(GM) || !GM->Flags.Contains(TEXT("fin_genitore_ferito")) || Chi == EGenitore::Assente) return;
		const bool Isaia = Chi == EGenitore::Isaia;
		if (!bSonno) GolaGenitoreScena(GM, Punto, Isaia, true, true);
		GolaGenitoreCade(GM);
		GM->Flags.Add(Isaia ? TEXT("fam_morto_papa") : TEXT("fam_morta_mamma"));
		if (!Isaia) GM->Flags.Add(TEXT("fam_morto_mamma"));
		GM->Flags.Add(TEXT("fin_addio_genitore"));
		GM->Flags.Remove(TEXT("fam_sparito_papa"));
		GM->Flags.Remove(TEXT("fam_sparita_mamma"));
	}

	// Restituisce true finché la scena deve trattenere la transizione verso Varn.
	static bool Casa(AGolaGameMode* GM, AGolaCharacter* P, int32 Restano, bool& bRinforzo)
	{
		bRinforzo = false;
		if (GM->Flags.Contains(TEXT("fin_alleanza")) || P->TestStep == 83 ||
			(GM->FinUccisi < FMath::Max(1, GM->FinServiTot / 3) && GM->FinPasso == 0)) return false;
		const EGenitore Chi = Vivo(GM);
		if (Chi == EGenitore::Assente) return false;
		if (Strage(GM)) return false;
		if (GM->Flags.Contains(TEXT("isaia_sacrificio")) || GM->Flags.Contains(TEXT("eva_salva"))) return false;
		const bool Isaia = Chi == EGenitore::Isaia;
		if (GM->FinPasso == 0)
		{
			GM->FinPasso = 1;
			GM->FinT = 0.f;
			GM->FinIsaiaPos = GM->CityPlace(Isaia ? TEXT("casa_mia") : TEXT("temple"));
			FVector Luogo = GM->FinIsaiaPos;
			Luogo.Z = GolaTerrenoAltezza(Luogo.X, Luogo.Y);
			GolaGenitoreScena(GM, Luogo, Isaia, false, false);
			GM->Msg(Isaia ? TEXT("Isaia tiene la porta di casa da solo. Corri!") :
				TEXT("Eva è fuggita verso il Tempio. Raggiungila sui gradini."));
			bRinforzo = Isaia;
			return true;
		}
		if (GM->FinPasso != 1) return false;
		const bool Vicino = FVector::Dist2D(P->GetActorLocation(), GM->FinIsaiaPos) < 500.f;
		if (!Vicino && (!Isaia || GM->FinT < 14.f)) return true;
		GM->FinPasso = 2;
		if (Isaia)
		{
			GolaGenitoreCade(GM);
			GM->Flags.Add(TEXT("isaia_sacrificio"));
			GM->Flags.Add(TEXT("fam_morto_papa"));
			GM->Msg(TEXT("Isaia si accascia sulla soglia. «Lei l'aveva capito per prima. Io non le ho creduto in tempo.»"));
		}
		else
		{
			GM->Flags.Add(TEXT("eva_salva"));
			GM->Msg(TEXT("Eva ti stringe la mano. «Tuo padre lo diceva da mesi. Io gli ridevo dietro.»"));
		}
		return Restano > 0;
	}
}
