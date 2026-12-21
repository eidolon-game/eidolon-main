"""Exercise the minute's runtime adapter without linking Unreal.

The compiled test substitutes input samples and a slot identity. Physics,
spawning, world lifecycle and the actual command line parser still need UE.
"""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_chapter_four_handoff import body

SRC = Path(__file__).resolve().parents[1] / "Source/Eidolon"
MODE = (SRC / "EidolonAbyssFloorGameMode.cpp").read_text(encoding="utf-8")
CAMPAIGN = (SRC / "EidolonCampaignSubsystem.cpp").read_text(encoding="utf-8")
PROBE = (SRC / "World/EidolonCampaignProbe.h").read_text(encoding="utf-8")


def mode_method(name):
    return body(MODE, name, prefix="AEidolonAbyssFloorGameMode::")


STUBS = r"""
#include "Quest/EidolonMinuteRules.h"
#include <cassert>
#include <optional>
#include <string>
#include <vector>
#define UE_BUILD_DEVELOPMENT 1
#define TEXT(S) S
using FString = std::string;
namespace EidolonCampaignProbe {
    struct Session { bool Requested, bMinute; FString Slot; };
    Session Probe{};
    const Session& Get() { return Probe; }
}
struct UEidolonCampaignSubsystem {
    static bool UsesAuthoredCampaignSlot() { return true; }
};
struct FVector {
    double X=0, Y=0, Z=0;
    double Size2D() const { return std::hypot(X, Y); }
};
struct AEidolonCharacter {
    FVector Position{100.,500.,98.}, Velocity{};
    bool Air=false, Dodge=false;
    FVector GetActorLocation() const { return Position; }
    FVector GetVelocity() const { return Velocity; }
    bool IsDodging() const { return Dodge; }
    bool IsMovingOnGround() const { return !Air; }
    bool IsFalling() const { return Air; }
    const auto* GetCharacterMovement() const { return this; }
};
template<class T> T* Cast(T* P) { return P; }
struct UGameplayStatics {
    template<class T> static AEidolonCharacter* GetPlayerCharacter(T* Mode, int) { return &Mode->Player; }
};
struct Super { static void Tick(float) {} };
struct AEidolonAbyssFloorGameMode {
    struct : std::optional<EidolonMinute::Run> {
        bool IsSet() const { return has_value(); }
    } Minute;
    struct { bool IsValid() const { return true; } } Gate;
    bool bSawJump=false, bSawLanding=false, bSawDodge=false, Ticking=true;
    std::vector<std::string> Events;
    AEidolonCharacter Player;
    bool IsActivePlayer(const AEidolonCharacter* P) const { return P == &Player; }
    void LogMinute(const char* Event, const AEidolonCharacter&) { Events.emplace_back(Event); }
    void SetActorTickEnabled(bool Enabled) { Ticking=Enabled; }
    void Tick(float);
};
"""

EXERCISE = r"""
int main() {
    using EidolonCampaignProbe::Probe;
    Probe={false,false,""};
    assert(CampaignSlot()=="EidolonAuthoredCampaign01");
    Probe={true,false,"EidolonQA_profile"};
    assert(CampaignSlot()=="EidolonQA_profile");
    Probe.bMinute=true;
    assert(CampaignSlot().empty());
    Probe.Slot.clear();
    assert(CampaignSlot().empty());

    using EidolonMinute::Phase;
    for (bool jumped : {false,true}) for (bool dodged : {false,true}) {
        AEidolonAbyssFloorGameMode Mode;
        auto& P=Mode.Player;
        Mode.Tick(.1f);
        assert(Mode.Events.empty());
        Mode.Minute.emplace();
        auto& Run=*Mode.Minute;
        auto advance=[&](int count,double speed) {
            P.Velocity.X=speed;
            while (count-- > 0) { P.Position.X+=speed*.1; Mode.Tick(.1f); }
        };
        advance(1,0.);
        advance(7,200.);
        if (jumped) {
            P.Air=true; P.Velocity.Z=400.; advance(1,0.);
            P.Air=false; P.Velocity.Z=0.; advance(1,0.);
        }
        advance(11,200.);
        if (dodged) {
            P.Air=true; P.Dodge=true; P.Velocity.Z=100.; advance(2,850.);
            P.Air=false; P.Dodge=false; P.Velocity.Z=0.;
            advance(1,100.);
        } else advance(9,200.);
        advance(23,200.);
        advance(1,0.);
        if (!jumped || !dodged) {
            advance(160,0.);
            assert(Run.GetPhase()==Phase::Camera && !Run.CanSpawn({1100,500,0,true}));
            continue;
        }
        assert(Run.GetPhase()==Phase::Movement);
        advance(50,100.);
        advance(99,0.);
        assert(Run.GetPhase()==Phase::Movement);
        advance(1,0.);
        assert(Run.GetPhase()==Phase::Ready);
        assert(Run.CanSpawn(MinuteSample(P)) && Run.Spawned(12));
        assert(!Run.Defeated(13) && Run.Defeated(12));
        advance(26,200.);
        assert(Run.GetPhase()==Phase::Complete && !Mode.Ticking);
        assert((Mode.Events==std::vector<std::string>{"entry","jump","land","checkpoint",
            "dodge","movement","ready","exit"}));
    }
}
"""


class Minute(unittest.TestCase):
    def test_tick_and_slot(self):
        source = (STUBS + body(CAMPAIGN, "CampaignSlot", "    ")
                  + body(MODE, "MinuteSample", "    ") + mode_method("Tick") + EXERCISE)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "adapter.cpp"
            path.write_text(source, encoding="utf-8")
            exe = path.with_suffix(".exe" if os.name == "nt" else "")
            subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-Wall", "-Wextra",
                            "-Werror", "-pedantic", "-I", SRC, path, "-o", exe], check=True)
            subprocess.run([exe], cwd=tmp, check=True)

    def test_activation_and_restart(self):
        self.assertIn('TEXT("-EidolonQA="), Route) && Route == TEXT("Minuto")', PROBE)
        self.assertIn("Result.Requested = Result.bMinute ||", PROBE)
        start = mode_method("StartPlay").split("if (Probe.bMinute)", 1)[1]
        checks, rest = start.split("Minute.Emplace();", 1)
        for guard in ("Probe.Slot.IsEmpty()", "DoesSaveGameExist(Probe.Slot, 0)",
                      "CurrentChapter().Id != 1", "GetFirstDescentCursor() != 0",
                      "!CrawlerTemplate.IsValid()", "bFloorBound = false;", "return;"):
            self.assertIn(guard, checks)
        self.assertLess(rest.index("if (Minute.IsSet()) return;"), rest.index("ArriveAtFloor("))
        restart = mode_method("ReloadCheckpoint").split("if (auto* Campaign", 1)[0]
        self.assertIn("if (Minute.IsSet()) UGameplayStatics::OpenLevel", restart)
        self.assertNotIn("LoadCampaign", restart)

    def test_one_physical_spawn_no_campaign_credit(self):
        request = mode_method("Interact").split("if (Minute.IsSet())", 1)[1].split("#endif", 1)[0]
        self.assertIn("if (Minute->CanSpawn(MinuteSample(*Player)))", request)
        self.assertEqual(request.count("SpawnNextCrawler();"), 1)
        self.assertNotIn("SpawnNextCrawler", mode_method("Tick"))
        spawn = mode_method("SpawnNextCrawler")
        self.assertIn("DontSpawnIfColliding", spawn)
        self.assertIn("Minute->Spawned(ActiveCrawler->GetUniqueID())", spawn)
        self.assertIn("bCreditObjective = false;", spawn)
        self.assertIn('Configure(TEXT("first_descent_crawler"), 1, bCreditObjective)', spawn)
        minute, campaign = mode_method("ConfirmCrawlerDefeat").split("#endif", 1)
        for token in ("ActiveCrawler.Get() == &Crawler", "Crawler.GetHealth() == 0.f",
                      "Minute->Defeated(Crawler.GetUniqueID())", "SetGateOpen(true)", "return;"):
            self.assertIn(token, minute)
        self.assertNotIn("CommitStep(", minute)
        self.assertNotIn("SpawnNextCrawler(", minute)
        self.assertIn("DefeatedCrawlers == CrawlerCount", campaign)
        self.assertIn("CommitStep(*Campaign, EncounterStep)", campaign)
        self.assertIn("SpawnNextCrawler();", campaign)


if __name__ == "__main__":
    unittest.main()
