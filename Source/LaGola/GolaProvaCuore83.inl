// Solo nel collaudo isolato. I passaggi forzati e i colpi assistiti escludono una partita ordinaria.
struct FGolaProvaCuore83
{
	TSet<FString> Memoria;
	TArray<FGolaNpcState> Persone;
	FGolaWorldState Stato;
	int32 Profondita = 0, Tagli = 0;
	bool Invulnerabile = false, Mappa = false, Rifiuto = false, Foto = false, Bevi = false;
	float Da = 0.f;
	FString Errore;

	void Inizia(AGolaGameMode* GM, AGolaCharacter* P)
	{
		Memoria = GM->Flags;
		Persone = GM->Npcs;
		Stato = GM->World;
		Profondita = GM->DeepestFloor;
		Invulnerabile = P->bGodMode;
		P->bGodMode = true;
		Errore.Reset();
		Da = 0.f;
		Tagli = 0;
		const TCHAR* Riga = FCommandLine::Get();
		Foto = FParse::Param(Riga, TEXT("fotovarn"));
		Mappa = FParse::Param(Riga, TEXT("provamappa"));
		Rifiuto = FParse::Param(Riga, TEXT("rifiutamappa"));
		Bevi = FParse::Param(Riga, TEXT("provabevi"));
		if (Mappa && Rifiuto) { Errore = TEXT("Scelte mappa incompatibili"); return; }
		for (auto It = GM->Flags.CreateIterator(); It; ++It)
			if (It->StartsWith(TEXT("fin_")) || It->StartsWith(TEXT("esito_")) || It->StartsWith(TEXT("nerys_")) ||
				*It == TEXT("fam_strage_a") || *It == TEXT("fam_strage_b") ||
				*It == TEXT("finale_fatto") || *It == TEXT("zero_mira") || *It == TEXT("mira_morta") ||
				*It == TEXT("mira_pugnalata") || *It == TEXT("ninna_nyx") || *It == TEXT("ninna_erebo")) It.RemoveCurrent();
		GM->World.Onore = Bevi ? -25.f : 25.f;
		GM->World.AsseGola = 0.f;
		if (Mappa || Rifiuto)
		{
			GM->Flags.Add(TEXT("nerys_libera"));
			for (auto& Persona : GM->Npcs) if (Persona.Id == TEXT("nerys")) Persona.bAlive = true;
		}
		GM->CloseMenu();
		GM->EnterFloor(101);
		UE_LOG(LogTemp, Display, TEXT("[CUORE83] assistita=1 mappa=%d rifiuto=%d bevi=%d"), Mappa, Rifiuto, Bevi);
	}

	void Chiudi(AGolaGameMode* GM, AGolaCharacter* P)
	{
		GM->DlgNode = -1;
		GM->FinaleChiudi();
		if (GM->InInterior()) GM->ExitInterior();
		GM->Flags = MoveTemp(Memoria);
		GM->Npcs = MoveTemp(Persone);
		GM->World = Stato;
		GM->DeepestFloor = Profondita;
		GM->EnterCity();
		P->bGodMode = Invulnerabile;
	}

	bool Usa(AGolaGameMode* GM, AGolaCharacter* P, bool Cuore)
	{
		const FString Chiave = Cuore ? TEXT("fin_fuoco") : TEXT("fin_squarcia");
		AActor* Punto = nullptr;
		for (const auto& Voce : GM->Interactables)
			if (Voce.Kind == Chiave && IsValid(Voce.Actor) && !Voce.Actor->IsHidden()) { Punto = Voce.Actor; break; }
		if (!Punto) return false;
		const FVector Pos = Punto->GetActorLocation();
		const FVector Scarto = Cuore ? FVector(0.,-285.,-80.) : -Punto->GetActorForwardVector().GetSafeNormal2D() * 175.;
		if (!P->SetActorLocation(Pos + Scarto, false, nullptr, ETeleportType::TeleportPhysics)) return false;
		if (AController* Controllo = P->GetController()) Controllo->SetControlRotation((-Scarto).GetSafeNormal2D().Rotation());
		const FInteractable* Presa = GM->FocusInteractable(P);
		if (!Presa || Presa->Actor != Punto || Presa->Kind != Chiave) return false;
		const int32 Prima = GM->FinSquarci;
		GM->Interact(P);
		UE_LOG(LogTemp, Display, TEXT("[CUORE83] azione=%s distanza=%.1f prima=%d dopo=%d"),
			*Chiave, FVector::Dist2D(Pos,P->GetActorLocation()), Prima, GM->FinSquarci);
		if (Cuore) return GM->InDialogue() && GM->CurDlg.Id == TEXT("fin_cuore");
		return GM->FinSquarci == Prima+1 && Punto->IsHidden() && !Punto->GetActorEnableCollision();
	}

	bool Avanzamento(AGolaGameMode* GM, AGolaCharacter* P, int32& Fase, float Ora, TFunctionRef<void(AGolaFoe*, float)> Colpisci)
	{
		if (!Errore.IsEmpty()) return false;
		auto Avanti = [&](int32 Parte) { Fase = Parte; Da = Ora; };
		const float Attesa = Ora - Da;
        extern bool GolaFotoVarnRichiesta(AGolaGameMode*, int32);
        auto MzScatto = [&](int32 Indice, const TCHAR* Motivo)
        {
            if (!Foto || GolaFotoVarnRichiesta(GM, Indice)) return true;
            if (Attesa > 12.f) Errore = Motivo;
            return false;
        };
		switch (Fase)
		{
		case 1:
			if (Ora >= 1.5f && GM->FinT >= 1.25f && GM->CurrentFloor == 101 && GM->FinFase == 1 && GM->FinAbel.IsValid())
			{
				if (!MzScatto(0, TEXT("Abel e culla non inquadrati a dissolvenza conclusa"))) break;
                GM->FinAbel->HP = GM->FinAbel->MaxHP * .3f;
				Avanti(2);
			}
			break;
		case 2:
			if (GM->FinFase == 2 && GM->CurrentFloor == 0)
			{
				GM->FinServiTot = FMath::Min(GM->FinServiTot, 6);
				Avanti(3);
			}
			break;
		case 3:
			if (GM->FinFase == 3 && GM->FinUccisi > 0) { Avanti(4); break; }
			if (GM->FinFase == 2 && Attesa >= 1.f)
            {
                if (GM->FinServi.IsEmpty() && GM->FinUccisi == 0)
                {
                    if (Attesa > 15.f) Errore = TEXT("Nessun Servo comparso a Soglia");
                    break;
                }
                if (!MzScatto(1, TEXT("Prima ondata non inquadrata"))) break;
                for (const auto& Servo : GM->FinServi)
					if (AGolaFoe* F = Servo.Get(); F && !F->bDead) Colpisci(F, 1.e7f);
            }
			break;
		case 4:
			if (GM->FinFase == 3 && GM->QteAttivo() && GM->QteT > 0.f &&
				GM->QteMax - GM->QteT >= (Foto ? .70f : .30f)) GM->QtePremi(GM->QteKind, P);
			if (GM->InDialogue() && GM->CurDlg.Id == TEXT("fin_nerys_mappa"))
			{
				if (!Mappa && !Rifiuto) Errore = TEXT("Mappa non prevista");
				else Avanti(5);
			}
			else if (GM->FinFase == 4)
			{
				if (Mappa || Rifiuto) Errore = TEXT("Dialogo di Nerys assente");
				else Avanti(6);
			}
			break;
		case 5:
			if (Attesa >= .70f)
			{
				if (!GM->InDialogue() || GM->CurDlg.Id != TEXT("fin_nerys_mappa")) { Errore = TEXT("Nerys interrotta"); break; }
				GM->Choose(Mappa ? 0 : 1);
				UE_LOG(LogTemp, Display, TEXT("[CUORE83] nerys=%s"), Mappa ? TEXT("accettata") : TEXT("rifiutata"));
				Avanti(6);
			}
			break;
		case 6:
			if (GM->FinFase == 4 && Attesa >= 1.6f && GM->FinT >= 1.25f)
			{
				if (!MzScatto(13, TEXT("Camera del cuore non inquadrata"))) break;
                if (GM->QteN != 7 || GM->QteOk != 7 || GM->FinSquarci != int32(Mappa) ||
					GM->Flags.Contains(TEXT("nerys_mappa")) != Mappa) Errore = TEXT("Ingresso incoerente");
				else Avanti(7);
			}
			break;
		case 7:
			if (Attesa >= .65f)
			{
				if (Tagli < 3-int32(Mappa))
				{
					if (!Usa(GM, P, false)) Errore = TEXT("Vena non raggiunta");
					else { ++Tagli; Da = Ora; }
				}
				else if (GM->FinSquarci != 3 || !Usa(GM, P, true)) Errore = TEXT("Cuore non raggiunto");
				else Avanti(8);
			}
			break;
		case 8:
			if (Attesa >= .85f)
			{
				if (!GM->InDialogue() || GM->CurDlg.Id != TEXT("fin_cuore")) { Errore = TEXT("Scelta assente"); break; }
				GM->Choose(Bevi ? 1 : 0);
				if (!GM->Flags.Contains(Bevi ? TEXT("fin_bevi") : TEXT("fin_brucia")) ||
					GM->Flags.Contains(Bevi ? TEXT("fin_brucia") : TEXT("fin_bevi"))) Errore = TEXT("Scelta non registrata");
				else Avanti(9);
			}
			break;
		case 9:
			if (GM->FinFase == 4 && GM->FinPasso == 2 && GM->FinAbel.IsValid() && !GM->FinAbel->bDead) Avanti(10);
			break;
		case 10:
			if (Attesa >= 1.f && GM->FinAbel.IsValid())
			{
				Colpisci(GM->FinAbel.Get(), 1.e8f);
				Avanti(11);
			}
			break;
		case 11:
			return Attesa >= 1.f && GM->FinFase == 5 && GM->Flags.Contains(TEXT("finale_fatto")) &&
				GM->Flags.Contains(Bevi ? TEXT("esito_tredicesimo") : TEXT("esito_promessa"));
		}
		return false;
	}
};
