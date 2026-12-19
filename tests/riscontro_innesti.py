"""Eseguire con python -B tests/riscontro_innesti.py -v.

Il confronto riguarda la copia attuale. Non certifica il tree storico della consegna 08.
Solo il test Python esegue la pipeline, in modalità di validazione senza Unreal.
I test sul sorgente non eseguono C++, PowerShell, salvataggi o cottura.
"""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import re
import runpy
import sys
import unittest
from unittest.mock import patch

from test_chapter_four_handoff import body

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "create_authored_campaign_maps.py"
SRC = ROOT / "Source/Eidolon"
ROUTE = SRC / "Quest/Route"


def cpp(path):
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", path.read_text(encoding="utf-8"), flags=re.S)


class CollegamentiSorgente(unittest.TestCase):
    def in_ordine(self, sorgente, *passaggi):
        resto = " ".join(sorgente.split())
        for passaggio in passaggi:
            _, separatore, resto = resto.partition(passaggio)
            self.assertTrue(separatore, f"Passaggio assente o fuori ordine: {passaggio}")

    def test_sottosistema_e_ripristino_dello_stato(self):
        header = cpp(SRC / "EidolonCampaignSubsystem.h")
        self.in_ordine(header, "Checkpoint ReadRouteCheckpoint() const;", "private:",
                       "friend class FEidolonCampaignRoutePort;", "TObjectPtr<UEidolonCampaignSave> State;")
        port = cpp(ROUTE / "EidolonCampaignRoutePort.h")
        self.in_ordine(body(port, "Atomic", "    "), "!IsInGameThread()",
                       "!Campaign.IsValidCheckpoint(Campaign.State.Get())", "Original(Campaign.State.Get())",
                       "Campaign.State = DuplicateObject<UEidolonCampaignSave>(Original.Get(), &Campaign)",
                       "if (Campaign.State && Apply() && CanResume() && Persist()) return true;",
                       "Campaign.State = Original.Get();", "return false;")
        self.assertIn("return Campaign.SaveCampaign();", body(port, "Persist", "    "))
        self.assertIn("return WriteCheckpoint(State);", body(cpp(SRC / "EidolonCampaignSubsystem.cpp"),
                                                            "SaveCampaign", prefix="UEidolonCampaignSubsystem::"))

    def test_configurazione_arena_e_incontro_campagna(self):
        header = cpp(SRC / "EidolonArenaEnemy.h")
        self.in_ordine(header, "bool bCreditObjective = true);", "FOnArenaEnemyDefeated OnEncounterDefeated;",
                       "private:", "bool bAutoCreditObjective = true;")
        enemy = cpp(SRC / "EidolonArenaEnemy.cpp")
        self.assertIn("bAutoCreditObjective = bCreditObjective;",
                      body(enemy, "Configure", prefix="AEidolonArenaEnemy::"))
        mode = cpp(ROUTE / "EidolonCampaignRouteGameMode.cpp")
        self.in_ordine(body(mode, "Spawn", prefix="AEidolonCampaignRouteGameMode::"),
                       "if (!Opponent.IsValid())", "return;", "Encounter = Step;",
                       "Opponent->Configure(", "Step.Ordinal, false);",
                       "Opponent->OnEncounterDefeated.AddUObject(this, &AEidolonCampaignRouteGameMode::OnDefeated);")

    def test_credito_solo_dopo_conferma(self):
        damage = body(cpp(SRC / "EidolonArenaEnemy.cpp"), "TakeDamage", prefix="AEidolonArenaEnemy::")
        self.in_ordine(damage, "if (Amount <= 0.f || Health <= 0.f) return 0.f;", "Health -= Applied;",
                       "if (Health <= 0.f)", "if (bAutoCreditObjective) OnLethalDamage();",
                       "OnEncounterDefeated.Broadcast(*this);", "Destroy();")
        self.assertEqual(damage.count("OnLethalDamage("), 1)
        self.assertEqual(damage.count("OnEncounterDefeated.Broadcast("), 1)
        mode = cpp(ROUTE / "EidolonCampaignRouteGameMode.cpp")
        self.in_ordine(body(mode, "OnDefeated", prefix="AEidolonCampaignRouteGameMode::"),
                       "!EidolonRoute::ConfirmDefeat(Opponent.Get(), &Enemy,",
                       "Enemy.GetWorld() == GetWorld(), Enemy.HasAuthority(), Enemy.GetHealth())) return;",
                       "Opponent.Reset();", "bRetryDefeat = true;", "SaveStep(Encounter);")
        self.in_ordine(body(mode, "SaveStep", prefix="AEidolonCampaignRouteGameMode::"),
                       "FEidolonCampaignRoutePort Port(*Subsystem);", "if (!EidolonRoute::Commit(Port,",
                       "return;", "bRetryDefeat = false;")
        self.assertNotIn("RecordObjective(", mode)

    def test_ripresa_a_valdris_senza_rientro_circolare(self):
        mode = cpp(ROUTE / "EidolonCampaignRouteGameMode.cpp")
        self.in_ordine(body(mode, "ResumeMap", prefix="AEidolonCampaignRouteGameMode::"),
                       'if (!FParse::Param(FCommandLine::Get(), TEXT("EidolonAuthoredCampaign"))) return {};',
                       "if (!Port.CanResume()) return {};", "EidolonRoute::Destination(Port)")
        valdris = cpp(SRC / "World/EidolonValdrisPrologueGameMode.cpp")
        self.in_ordine(body(valdris, "StartPlay", prefix="AEidolonValdrisPrologueGameMode::"),
                       "AEidolonCampaignRouteGameMode::ResumeMap(*Campaign)",
                       "if (!ResumeDestination.IsEmpty() && ResumeDestination != PrologueMap.ToString())",
                       "if (FPackageName::DoesPackageExist(ResumeDestination))",
                       "UGameplayStatics::OpenLevel(this, FName(*ResumeDestination));",
                       "else PromptOverride", "return;", "Campaign->HasPendingFirstDescentSurfaceReturn()")

    def test_manifesto_passato_al_comando_windows(self):
        ps = (ROOT / "scripts/Package-Windows.ps1").read_text(encoding="utf-8-sig")
        ps = re.sub(r"(?m)^\s*#.*$", "", ps)
        self.in_ordine(ps, "if ($Campaign) { $MapScript = Join-Path $PSScriptRoot 'create_authored_campaign_maps.py'",
                       '"-script=$MapScript"', "if ($LASTEXITCODE -ne 0) { throw",
                       "$Manifest = & (Join-Path $PSScriptRoot 'build/Test-CampaignCook.ps1')",
                       "-ManifestPath $ManifestPath -FullRoute", "$StartupMap = $Manifest.startup_map",
                       "$MapArgument = '-map=/Game/LaGola/Maps/Gola+' + ($Manifest.maps -join '+')",
                       "} elseif ($Arena)", "& $UAT BuildCookRun", "-cook $MapArgument",
                       "if ($Campaign)", '"LaGola.exe $StartupMap -EidolonAuthoredCampaign"',
                       "Start-Process -FilePath $Exe -ArgumentList @($StartupMap, '-EidolonAuthoredCampaign')")


class ValidazionePython(unittest.TestCase):
    def test_ingresso_reale_esegue_entrambi_i_generatori_estesi(self):
        # Osserva le chiamate effettive del programma principale senza simulare gli esiti.
        esegui = runpy.run_path
        chiamate = []

        def registra(path, **kwargs):
            self.assertIn("--validate", sys.argv[1:])
            risultato = esegui(path, **kwargs)
            if kwargs.get("run_name") == "__main__":
                chiamate.append((Path(path).name, risultato.get("PACKAGES", ())))
            return risultato

        with patch.object(sys, "path", sys.path[:]), patch.object(sys, "argv", [str(SCRIPT), "--validate"]), \
                patch.object(runpy, "run_path", registra), redirect_stdout(StringIO()):
            entrata = esegui(str(SCRIPT), run_name="__main__")
        self.assertEqual([nome for nome, _ in chiamate],
                         [nome for nome, _ in entrata["GENERATORS"]] +
                         ["create_route_abyss.py", "create_route_chapters.py"])
        self.assertEqual(len(chiamate), 24)
        self.assertEqual([len(pacchetti) for _, pacchetti in chiamate[-2:]], [79, 123])


if __name__ == "__main__":
    unittest.main()
