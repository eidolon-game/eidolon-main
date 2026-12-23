"""Verify pinned public source blobs. No Unreal invocation or import."""
import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
import struct
import subprocess
import wave

ROOT = Path(__file__).resolve().parents[2]
SWORD = "c29429362a13ff53b868429ceea04cbe0a30da2d"
JUMP = "2ad887bb0bdf1381e02682185f36e83bc6752758"
AUDIO = "643abaf041ee120336fbdf90a75607d6006f8965"
ARMED = "a60d0f991c8039e4d8a960cde1314e60955c62fc"
TRIALS = {
    "Dodge": (240, 241, "c5b161e2a2dbcbe00b28250a9fb537bb19313081bdaf7c3364f0df6f7812a2f8"),
    "Hit": (240, 273, "f6e4d50b191f96d6b60307e2baf35deb8f0a330d4520d6dd75a257105d64ddb9"),
    "Light": (120, 55, "1e38cfb9e4a3ed9bdc4557d5d772deaf9044dcc517538d6995a27b170af088fe"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def blob(commit, path, digest):
    data = subprocess.check_output(["git", "--no-replace-objects", "cat-file", "blob",
                                    commit + ":ContentSource/" + path], cwd=ROOT)
    require(sha256(data).hexdigest() == digest, path + " checksum")
    return data


def glb(data):
    magic, version, size, length, kind = struct.unpack_from("<4sIIII", data)
    require((magic, version, size, kind) == (b"glTF", 2, len(data), 0x4e4f534a), "GLB")
    return json.loads(data[20:20 + length])


def floats(data, doc, index, kind, count):
    """Tightly packed float accessors in the pinned #151 and #208 exports."""
    accessor = doc["accessors"][index]
    view = doc["bufferViews"][accessor["bufferView"]]
    require(accessor["componentType"] == 5126 and accessor["type"] == kind
            and accessor["count"] == count and "sparse" not in accessor
            and view["buffer"] == 0 and "byteStride" not in view, kind)
    offset = accessor.get("byteOffset", 0)
    start = 28 + struct.unpack_from("<I", data, 12)[0] + view.get("byteOffset", 0) + offset
    length = count * 4 * (16 if kind == "MAT4" else 1)
    require(start + length <= len(data) and offset + length <= view["byteLength"], kind)
    return data[start:start + length]


def armed_trials(jump):
    reference = glb(jump)
    skin, = reference["skins"]
    bind = floats(jump, reference, skin["inverseBindMatrices"], "MAT4", 17)
    joints = {reference["nodes"][i]["name"]: i for i in skin["joints"]}
    expected = {(i, "rotation") for bone, i in joints.items() if bone != "Root"}
    expected.add((joints["Pelvis"], "translation"))
    for role, (hz, count, digest) in TRIALS.items():
        name = "A_Kael_" + role
        data = blob(ARMED, "KaelContinuity/Armed/" + name + ".glb", digest)
        doc = glb(data)
        require(doc["nodes"] == reference["nodes"] and doc["skins"] == reference["skins"]
                and floats(data, doc, skin["inverseBindMatrices"], "MAT4", 17) == bind, name + " bind")
        clip, = doc["animations"]
        tracks = [(c["target"]["node"], c["target"]["path"]) for c in clip["channels"]]
        require(clip["name"] == name and len(tracks) == 17 and set(tracks) == expected, name + " tracks")
        for channel in clip["channels"]:
            sampler = clip["samplers"][channel["sampler"]]
            times = floats(data, doc, sampler["input"], "SCALAR", count)
            require(doc["accessors"][sampler["output"]]["count"] == count and
                    all(abs(t - i / hz) < 1e-6 for i, (t,) in enumerate(struct.iter_unpack("<f", times))),
                    name + " timing")
        yield name + ".glb", data


def sources(armed=False):
    sword = blob(SWORD, "ReviewRecruitSword/ValdrisRecruitSword.glb",
                 "0a13146b06a84069ce42aa4d5371b2740f8ae306d8cd7c79fe63809997804dff")
    doc = glb(sword)
    grip, = [node for node in doc["nodes"] if node["name"] == "Grip core"]
    require(len(doc["meshes"]) == 12 and len(doc["materials"]) == 4 and len(doc["images"]) == 12
            and abs(grip["translation"][1] - .015) < .00001 and not doc.get("animations"), "sword")
    jump = blob(JUMP, "KaelJump/A_Kael_Jump.glb",
                "0b07061c3b97fed3d272fc934865d4d318bc7fab1ae236d3fa70a09b21615b27")
    doc = glb(jump)
    action, = doc["animations"]
    require(action["name"] == "A_Kael_Jump" and len(action["channels"]) == 17, "jump")
    for channel in action["channels"]:
        target = channel["target"]
        bone = doc["nodes"][target["node"]]["name"]
        require(bone != "Root" and (target["path"] == "rotation"
                or (target["path"] == "translation" and bone == "Pelvis")), "jump root")
    assets = {"ValdrisRecruitSword.glb": sword, "A_Kael_Jump.glb": jump}
    manifest = json.loads(blob(AUDIO, "FirstDescentAudio/manifest.json",
        "adebb7d587930b796895dd2efabe2a1a36131df3b4a029f1bc2c0abf648baa4f"))
    header = (ROOT / "Source/Eidolon/Private/Audio/EidolonMinuteAudio.h").read_bytes()
    require(sha256(header.replace(b"\r\n", b"\n")).hexdigest()
            == "bb51177254405e97fae454938512596a5db2b4ee4e312e66a3390af01066500d", "audio rules")
    for cue in manifest["cues"]:
        name = cue["file"]
        require(name == cue["id"] + ".wav" and name == Path(name).name
                and cue["id"].encode() in header, name)
        data = blob(AUDIO, "FirstDescentAudio/" + name, cue["sha256"])
        with wave.open(io.BytesIO(data)) as wav:
            require(wav.getparams()[:4] == (1, 2, 48000, cue["frames"]), name)
        assets[name] = data
    require(len(assets) == 13, "source count")
    if armed:
        assets.update(armed_trials(jump))
    return assets


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--armed", action="store_true", help="include three #208 action-only import trials")
    parser.add_argument("--out", type=Path, help="new directory outside checkout")
    args = parser.parse_args()
    files = sources(args.armed)
    if args.out:
        dest = args.out.resolve()
        require(dest != ROOT and ROOT not in dest.parents, "use an external directory")
        dest.mkdir(exist_ok=False)
        for name, data in files.items():
            with (dest / name).open("xb") as stream:
                stream.write(data)
    for name, data in files.items():
        print(sha256(data).hexdigest(), name)
    print("Source only. UE import, grip, step positions and gameplay still require Windows.")
