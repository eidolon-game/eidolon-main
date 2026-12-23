"""Compile the grip guard and footstep path from #250 against a small fake mesh."""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest

SRC = Path(__file__).resolve().parents[2] / "Source/Eidolon"
COMPONENT = SRC / "Private/FirstDescentScene/FirstDescentSceneComponent.cpp"

STUBS = r"""
#include "Private/Audio/EidolonMinuteAudio.h"
#include <cassert>
#include <map>
#include <string>
#include <vector>
#define TEXT(value) value
#define UE_LOG(...) ((void)0)
using FName = std::string;
using int32 = int;
constexpr int INDEX_NONE = -1;
namespace Sfx = EidolonMinuteAudio;
namespace FMath { using std::abs; double Abs(double x) { return abs(x); } }
enum class EBoneSpaces { WorldSpace };
struct FVector { double X, Y, Z; };
struct Sword {
    FVector BoxExtent{0,0,51.1};
    const Sword& GetBounds() const { return *this; }
};
struct MeshStub {
    std::map<FName,FVector> Bones;
    FName Parent = "Hand_R";
    bool HasSocket = true;
    int GetBoneIndex(FName n) const { return Bones.count(n) ? 2 : INDEX_NONE; }
    bool DoesSocketExist(FName n) const {
        return n=="RecruitGrip_R" ? HasSocket : true; // even missing feet have decoy sockets
    }
    FName GetSocketBoneName(FName n) const { assert(n=="RecruitGrip_R"); return Parent; }
    FVector GetComponentLocation() const { return {0,0,100}; }
    FVector GetBoneLocation(FName n, EBoneSpaces space) const {
        assert(space==EBoneSpaces::WorldSpace);
        return Bones.at(n);
    }
    MeshStub* GetMesh() { return this; }
};

// Names
bool eligible(MeshStub* Body, bool Mesh, Sword* Model) {
    // GripGuard
        return true;
    return false;
}

struct UFirstDescentSceneComponent {
    MeshStub Pawn;
    MeshStub* Hero = &Pawn;
    bool bFootLow[2]{}, bDiagnose = false;
    unsigned StepId = 0;
    Sfx::Room Audio{1,1};
    std::vector<FVector> Sources;
    std::vector<Sfx::Point> Points;

    void Footfalls(bool Walking);
    void Emit(const Sfx::Result& Result, const FVector* StepPosition = nullptr) {
        for (unsigned i=0; i<Result.Count; ++i) {
            const auto Cue = Result.Plays[i];
            assert(Cue.Clip==Sfx::Sound::Step);
            FVector At{};
            // FootSource
            Points.push_back(Cue.At);
            Sources.push_back(At);
        }
    }
};
// Footfalls

int main() {
    UFirstDescentSceneComponent scene;
    auto& body = scene.Pawn;
    Sword blade;
    for (bool hand : {false,true}) for (bool socket : {false,true})
        for (auto parent : {"Hand_R","Hand.R","Hand_L","Root",""}) {
            body.Bones = {{"Hand.R",{}},{"Root",{}},{"Hand_L",{}}};
            if (hand) body.Bones["Hand_R"]={};
            body.HasSocket=socket;
            body.Parent=parent;
            assert(eligible(&body,true,&blade)==(hand && socket && body.Parent=="Hand_R"));
        }
    body.Parent="Hand_R";
    assert(!eligible(&body,false,&blade) && !eligible(&body,true,nullptr));
    blade.BoxExtent.Z=30.;
    assert(!eligible(&body,true,&blade));

    // Dotted joints and same-named sockets must not trigger a fallback.
    body.Bones = {{"Foot.L",{0,0,100}},{"Foot.R",{0,0,100}}};
    scene.Footfalls(true);
    assert(scene.Sources.empty());
    body.Bones["Foot_L"]={1,-22,110};
    scene.Footfalls(true);
    scene.Footfalls(true);
    assert(scene.Sources.size()==1 && scene.Points[0]==Sfx::Point::LeftFoot);
    assert(scene.Sources[0].X==1 && scene.Sources[0].Y==-22 && scene.Sources[0].Z==110);

    body.Bones["Foot_R"]={2,25,109};
    body.Bones["Foot_L"].Z=114;
    scene.Footfalls(true);
    body.Bones["Foot_L"].Z=110;
    scene.Footfalls(true);
    assert(scene.Sources.size()==2 && scene.Points[1]==Sfx::Point::RightFoot);
    assert(scene.Sources[1].X==2 && scene.Sources[1].Y==25 && scene.Sources[1].Z==109);
    body.Bones["Foot_L"].Z=115;
    scene.Footfalls(true);
    body.Bones["Foot_L"]={3,-28,108};
    scene.Footfalls(true);
    assert(scene.Sources.size()==3 && scene.Sources[2].X==3 && scene.Sources[2].Y==-28);
    body.Bones["Foot_R"].Z=118;
    scene.Footfalls(true);
    body.Bones["Foot_R"].Z=109;
    scene.Footfalls(false);
    scene.Footfalls(true);
    scene.Emit(scene.Audio.Step({1,1,100},Sfx::Point::LeftFoot,true,false));
    assert(scene.Sources.size()==3);
}
"""


class Rig(unittest.TestCase):
    def test_imported_bones(self):
        cpp = COMPONENT.read_text(encoding="utf-8")

        def section(start, end):
            first = cpp.index(start)
            return cpp[first:cpp.index(end, first)]

        program = (STUBS.replace("// Names", section("const FName Grip(", "void ReportBone("))
                   .replace("// GripGuard", section("if (Mesh && Model", "\n    {"))
                   .replace("// FootSource", section("if (Cue.At == Sfx::Point::LeftFoot", "auto* Playing ="))
                   .replace("// Footfalls", section("void UFirstDescentSceneComponent::Footfalls(",
                                                   "void UFirstDescentSceneComponent::Opened(")))
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "rig.cpp"
            src.write_text(program, encoding="utf-8")
            exe = src.with_suffix(".exe" if os.name == "nt" else "")
            subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-Wall", "-Wextra", "-Werror",
                            "-pedantic", "-I", SRC, src, "-o", exe], cwd=tmp, check=True)
            subprocess.run([exe], cwd=tmp, check=True)


if __name__ == "__main__":
    unittest.main()
