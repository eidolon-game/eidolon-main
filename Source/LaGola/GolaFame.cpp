// LA FAME (19 nov) — risorsa propria della Gola (Docs\COMBATTIMENTO.md). Brendon: "come Metal Gear Rising, dinamico, servono skill, non l'ennesimo souls-like".
// Si riempie SOLO combattendo all'attacco: colpi a segno, parry, schivate perfette, esecuzioni. Si svuota se smetti di colpire o resti chiuso in guardia.
// Cosa dà:
//  - più Fame = colpi più forti (fino a +25%) e, sopra 75, ogni colpo ti ridà un filo di vita: chi gioca bene si cura attaccando;
//  - l'ESECUZIONE "divora": ridà il 12% della vita (6% sui padroni, che non devono diventare una flebo) e +25 Fame;
//  - la puoi spendere: mossa speciale (60) se la barra della mossa non è piena, rampino quando le cariche sono finite (25).
// Modulo a parte, senza campi negli header.
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"

namespace {
float GfmVal = 0.f;          // 0..100
float GfmSenzaColpi = 0.f;   // secondi dall'ultimo gesto aggressivo
float GfmLampo = 0.f;        // per il HUD: la barra lampeggia quando sale molto
}

float GolaFameVal() { return GfmVal; }
float GolaFameLampo() { return GfmLampo; }
void GolaFamePulisci() { GfmVal = 0.f; GfmSenzaColpi = 0.f; GfmLampo = 0.f; }

void GolaFameAggiungi(float Q)
{
	if (Q <= 0.f) return;
	GfmVal = FMath::Min(100.f, GfmVal + Q); GfmSenzaColpi = 0.f;
	if (Q >= 8.f) GfmLampo = 0.5f;
}

bool GolaFameSpendi(float Q)
{
	if (GfmVal < Q) return false;
	GfmVal -= Q; GfmLampo = 0.3f; return true;
}

// moltiplicatore del danno del giocatore
float GolaFameMulDanno() { return 1.f + GfmVal / 400.f; }

// vita restituita da un colpo (sopra 75 di Fame)
float GolaFameRisucchio(float Dmg) { return GfmVal >= 75.f ? Dmg * 0.03f : 0.f; }

// l'esecuzione divora
void GolaFameDivora(AGolaCharacter* P, AGolaFoe* F)
{
	if (!P || !F) return;
	const bool bGrosso = F->bBoss || F->bMini;
	P->HP = FMath::Min(P->MaxHP, P->HP + P->MaxHP * (bGrosso ? 0.06f : 0.12f));
	GolaFameAggiungi(25.f);
	P->Say(TEXT("DIVORI — la Fame ti ridà le forze"));
}

void GolaFameTick(AGolaCharacter* P, float Dt)
{
	if (GfmLampo > 0.f) GfmLampo -= Dt;
	if (!P) return;
	GfmSenzaColpi += Dt;
	float Cala = 0.f;
	if (GfmSenzaColpi > 6.f) Cala += 4.f;          // smetti di attaccare: la Fame si spegne
	if (P->bBlocking) Cala += 3.f;                  // chiuso in guardia: la Fame non perdona
	if (Cala > 0.f) GfmVal = FMath::Max(0.f, GfmVal - Cala * Dt);
}
