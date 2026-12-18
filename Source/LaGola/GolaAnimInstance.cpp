#include "GolaAnimInstance.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "AnimationRuntime.h"
#include "Components/SkeletalMeshComponent.h"

void UGolaAnimInstance::Gioca(UAnimSequence* S, bool bLoop, float Fusione, bool bAllineaPasso) {
	if (!S) return;
	FGolaAnimStrato N; N.Seq = S; N.bLoop = bLoop; N.Fusione = FMath::Max(0.f, Fusione); N.Peso = N.Fusione <= 0.f || Strati.Num() == 0 ? 1.f : 0.f;
	if (bAllineaPasso && Strati.Num() && Strati.Last().Seq && Strati.Last().bLoop) {   // stessa fase del passo: il piede giusto resta a terra nel cambio
		const float L0 = Strati.Last().Seq->GetPlayLength(), L1 = S->GetPlayLength(); if (L0 > 0.01f && L1 > 0.01f) N.T = FMath::Fmod(Strati.Last().T / L0, 1.f) * L1; }
	Strati.Add(N);
	while (Strati.Num() > 4) Strati.RemoveAt(0);   // più di quattro dissolvenze insieme non servono
}
float UGolaAnimInstance::Lunghezza() const { return Strati.Num() && Strati.Last().Seq ? Strati.Last().Seq->GetPlayLength() : 0.f; }
void UGolaAnimInstance::NativeUpdateAnimation(float Dt) {
	Super::NativeUpdateAnimation(Dt);
	for (FGolaAnimStrato& Sx : Strati) {
		if (!Sx.Seq) continue; const float L = Sx.Seq->GetPlayLength();
		Sx.T += Dt * Sx.Rate;
		if (Sx.bLoop && L > 0.01f) { Sx.T = FMath::Fmod(Sx.T, L); if (Sx.T < 0.f) Sx.T += L; } else Sx.T = FMath::Clamp(Sx.T, 0.f, L);
	}
	if (Strati.Num()) { FGolaAnimStrato& Ul = Strati.Last(); if (Ul.Peso < 1.f) Ul.Peso = Ul.Fusione > 0.f ? FMath::Min(1.f, Ul.Peso + Dt / Ul.Fusione) : 1.f;
		if (Ul.Peso >= 1.f && Strati.Num() > 1) Strati.RemoveAt(0, Strati.Num() - 1); }   // a dissolvenza finita restano solo le pose che servono
	// gli strati intermedi seguono: se il nuovo arriva prima che il vecchio sia entrato del tutto, il vecchio resta col peso che aveva
}

void FGolaAnimProxy::PreUpdate(UAnimInstance* I, float Dt) {
	FAnimInstanceProxy::PreUpdate(I, Dt);
	if (const UGolaAnimInstance* G = Cast<UGolaAnimInstance>(I)) { Strati = G->Strati; bFissaBacino = G->bFissaBacino; if (const USkeletalMeshComponent* Sm = G->GetSkelMeshComponent()) if (Sm->GetSkinnedAsset() && (Sm->GetSkinnedAsset()->GetName().StartsWith(TEXT("SKM_Body")) || Sm->GetSkinnedAsset()->GetName().StartsWith(TEXT("SK_Umano_")))) bFissaBacino = true; }   /* (21 nov) anche i cittadini MakeHuman con le animazioni Mixamo riadattate */   /* il corpo MetaHuman anche se l istanza viene ricreata */
}
bool FGolaAnimProxy::Evaluate(FPoseContext& Output) {
	int32 Primo = -1; for (int32 i = 0; i < Strati.Num(); i++) if (Strati[i].Seq) { Primo = i; break; }
	if (Primo < 0) { Output.ResetToRefPose(); return true; }
	/* (28 nov) RADICE IN SCALA DIVERSA: le clip di Aurora riadattate hanno la radice a 1 e le ossa in cm, il corpo ha la radice a ~100 e le ossa in m.
	   Forzare solo la scala faceva esplodere il corpo (testa a 80 m); lasciarla lo rimpiccioliva (2 cm, invisibile). Ogni clip, prima della fusione,
	   riporta le traslazioni delle ossa figlie nel rapporto delle due scale e prende la scala della radice del modello. */
	auto Normalizza = [&](FPoseContext& Dove) { if (bFissaBacino || Dove.Pose.GetNumBones() < 2) return; const FCompactPoseBoneIndex Ci(0); FTransform Tb = Dove.Pose[Ci];
		const float Sa = Tb.GetScale3D().X, Sr = Dove.Pose.GetRefPose(Ci).GetScale3D().X; if (Sr <= KINDA_SMALL_NUMBER || Sa <= KINDA_SMALL_NUMBER || FMath::Abs(Sa / Sr - 1.f) < 0.05f) return;
		const float K = Sa / Sr; for (int32 Bi = 1; Bi < Dove.Pose.GetNumBones(); Bi++) { const FCompactPoseBoneIndex Cb(Bi); FTransform Tc = Dove.Pose[Cb]; const float Lr = Dove.Pose.GetRefPose(Cb).GetTranslation().Size(), La = Tc.GetTranslation().Size(); if (La > 10.f * FMath::Max(Lr, 0.001f)) { Tc.SetTranslation(Tc.GetTranslation() * K); Dove.Pose[Cb] = Tc; } }   /* solo le ossa in cm (il bacino): le altre sono gia in m come il modello, scalarle faceva collassare il corpo in una palla */
		Tb.SetScale3D(Dove.Pose.GetRefPose(Ci).GetScale3D()); Dove.Pose[Ci] = Tb; };
	auto Valuta = [&](const FGolaAnimStrato& Sx, FPoseContext& Dove) { FAnimationPoseData Pd(Dove); Sx.Seq->GetAnimationPose(Pd, FAnimExtractContext((double)Sx.T, false, FDeltaTimeRecord(), Sx.bLoop)); Normalizza(Dove); };
	Valuta(Strati[Primo], Output);
	for (int32 i = Primo + 1; i < Strati.Num(); i++) { const FGolaAnimStrato& Sx = Strati[i]; if (!Sx.Seq) continue;
		if (Sx.Peso >= 0.999f) { Valuta(Sx, Output); continue; }
		if (Sx.Peso <= 0.001f) continue;
		FPoseContext Nuova(Output); Valuta(Sx, Nuova);
		FAnimationPoseData A(Output); const FAnimationPoseData B(Nuova);
		FAnimationRuntime::BlendTwoPosesTogetherInPlace(A, B, 1.f - FMath::SmoothStep(0.f, 1.f, Sx.Peso)); }
	if (bFissaBacino) for (int32 Bi = 0; Bi < FMath::Min(2, Output.Pose.GetNumBones()); Bi++) { const FCompactPoseBoneIndex Ci(Bi); FTransform Tb = Output.Pose[Ci]; Tb.SetTranslation(Output.Pose.GetRefPose(Ci).GetTranslation()); Tb.SetScale3D(Output.Pose.GetRefPose(Ci).GetScale3D()); Output.Pose[Ci] = Tb; }   /* (21 nov) anche la scala: i MakeHuman hanno la radice x100 (FBX in metri), le animazioni riadattate la riportavano a 1 = omino di 1,5 cm, invisibile */
	return true;
}

void GolaAnimGioca(USkeletalMeshComponent* M, UAnimSequence* S, bool bLoop, float Fusione, bool bAllineaPasso) {
	if (!M || !S) return;
	if (UGolaAnimInstance* G = Cast<UGolaAnimInstance>(M->GetAnimInstance())) { G->Gioca(S, bLoop, Fusione, bAllineaPasso); return; }
	M->PlayAnimation(S, bLoop); M->SetPlayRate(1.f);
}
void GolaAnimRate(USkeletalMeshComponent* M, float R) {
	if (!M) return;
	if (UGolaAnimInstance* G = Cast<UGolaAnimInstance>(M->GetAnimInstance())) { G->Velocita(R); return; }
	M->SetPlayRate(R);
}
float GolaAnimLunghezza(USkeletalMeshComponent* M) {
	if (!M) return 0.f;
	if (UGolaAnimInstance* G = Cast<UGolaAnimInstance>(M->GetAnimInstance())) return G->Lunghezza();
	if (UAnimSingleNodeInstance* Si = M->GetSingleNodeInstance()) return Si->GetLength();
	return 0.f;
}
