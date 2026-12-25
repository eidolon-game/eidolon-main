"""Rasterize surface IDs on the skinned frame in the same projection as #228."""

import hashlib
import json
import struct
import sys
from pathlib import Path

import moderngl as gl
import numpy as np

HERE = Path(__file__).resolve().parent
MASTER = HERE.parent / "FirstDescentRig/SK_CrawlerStrike.glb"
CRAWLER = "2e2797dae94128322983dc80d521dd7b7c753be0776cc9fa2ddc1b5513e0a64f"
KAEL = "0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f"
CONVERSION = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
VS = """#version 330
uniform mat4 bones[39],vp;
in vec3 pos;
in vec4 j,w;
in float label;
flat out float surface;
void main(){
 mat4 transform=w.x*bones[int(j.x)]+w.y*bones[int(j.y)]+w.z*bones[int(j.z)]+w.w*bones[int(j.w)];
 gl_Position=vp*transform*vec4(pos,1.);
 surface=label;
}"""
FS = """#version 330
flat in float surface;
out float value;
void main(){value=surface/255.;}"""


def geometry(path, kael, names):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == (KAEL if kael else CRAWLER)
    n = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20 : 20 + n])
    buf = memoryview(raw)[28 + n :]
    joints = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    order = [list(names).index(name) for name in joints]

    def data(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        start = v.get("byteOffset", 0)
        assert not a.get("byteOffset") and "byteStride" not in v
        return np.frombuffer(
            buf[start : start + v["byteLength"]],
            {5126: "f", 5121: "B", 5123: "H", 5125: "I"}[a["componentType"]],
        ).reshape(a["count"], -1)

    verts = []
    ix = []
    offset = 0
    for mesh in doc["meshes"]:
        for pr in mesh["primitives"]:
            pos, j, w = (
                data(pr["attributes"][k]) for k in ("POSITION", "JOINTS_0", "WEIGHTS_0")
            )
            tri = data(pr["indices"]).reshape(-1, 3).astype("i")
            if kael:
                regions = np.full(len(j), 7)
            else:
                dom = j[np.arange(len(j)), np.argmax(w, axis=1)]
                codes = [
                    3
                    if name == "head"
                    else 4
                    if name.startswith("jaw_")
                    else 6
                    if name == "root"
                    else 5
                    for name in joints
                ]
                regions = np.array(codes)[dom]
                material = doc["materials"][pr["material"]]["name"]
                if material == "Exposed throat":
                    regions[:] = 1
                elif material == "Worn tooth enamel":
                    regions[:] = 2
                assert np.ptp(regions[tri], axis=1).max() == 0
            verts.append(
                np.column_stack(
                    (pos, j.astype("f") + (22 if kael else 0), w, regions)
                ).astype("f")
            )
            ix.append(tri + offset)
            offset += len(pos)
    return np.vstack(verts), np.vstack(ix), order


def view(shoulder, travel):
    eye = np.array([shoulder / 100, travel - 6.34, 1.56])
    back = np.array([0.0, -3.5, 0.72])
    back /= np.linalg.norm(back)
    right = np.cross([0, 0, 1], back)
    right /= np.linalg.norm(right)
    m = np.eye(4)
    m[:3, :3] = [right, np.cross(back, right), back]
    m[:3, 3] = -m[:3, :3] @ eye
    proj = np.array(
        [[1, 0, 0, 0], [0, 16 / 9, 0, 0], [0, 0, -1.002, -0.1001], [0, 0, -1, 0]]
    )
    return proj @ m


def matrix(m):
    return m.swapaxes(-2, -1).astype("f").tobytes()


class Mask:
    def __init__(self, work, poses):
        self.poses = poses
        ctx = gl.create_standalone_context(backend="egl")
        ctx.enable(gl.DEPTH_TEST)
        self.ctx = ctx
        self.program = ctx.program(vertex_shader=VS, fragment_shader=FS)
        self.target = ctx.framebuffer(
            [ctx.texture((960, 540), 1)], ctx.depth_renderbuffer((960, 540))
        )
        self.target.use()

        def setup(path, player):
            v, i, order = geometry(path, player, poses["Knames" if player else "names"])
            return ctx.vertex_array(
                self.program,
                [(ctx.buffer(v), "3f 4f 4f f", "pos", "j", "w", "label")],
                ctx.buffer(i),
            ), order

        self.crawler, self.corder = setup(MASTER, False)
        self.body, self.korder = setup(work.parent / "Kael.glb", True)

    def draw(self, c, f, shoulder=45, player=True):
        d = self.poses["track"][f]
        actor = np.diag([-1.0, -1.0, 1.0, 1.0])
        actor[1, 3] = d - 2.84
        self.program["bones"].write(
            matrix(
                np.concatenate(
                    (c[self.corder], actor @ self.poses["K"][f, self.korder])
                )
                @ CONVERSION
            )
        )
        self.program["vp"].write(matrix(view(shoulder, d)))
        self.target.clear(depth=1.0)
        self.crawler.render()

        def read():
            return np.frombuffer(
                self.target.read(components=1, alignment=1), dtype="B"
            ).reshape(540, 960)[::-1]

        alone = read()
        if player:
            self.body.render()
        return alone, read() if player else None


def counts(a):
    n = np.bincount(a.ravel(), minlength=8)
    return [int(n[1:5].sum()), int(n[1]), int(n[2]), int(n[1:7].sum())]


def measure(work):
    poses = dict(np.load(work / "poses.npz"))
    mask = Mask(work, poses)
    result = {
        "source_sha256": hashlib.sha256(
            (HERE / "Warning.blend").read_bytes()
        ).hexdigest(),
        "raster": [960, 540],
        "horizontal_fov_deg": 90,
        "hz": 60,
        "metrics": ["bite_zone", "exposed_throat", "enamel", "whole_creature"],
        "sum_interval": "[64,97)",
        "shoulder_cm": {},
    }
    assert (
        result["source_sha256"]
        == json.loads((HERE / "proof/checks.json").read_text())["source_sha256"]
    )
    for shoulder in [45, 0, 60, 100]:
        case = {"frames": {}}
        result["shoulder_cm"][shoulder] = case
        for f in range(64, 98):
            rows = {}
            for mode in "AB":
                alone, coupled = mask.draw(poses[mode][f], f, shoulder)
                rows[mode] = {"alone": counts(alone), "with_kael": counts(coupled)}
                assert np.all(np.array(rows[mode]["alone"]) >= rows[mode]["with_kael"])
            case["frames"][f] = rows
        before = np.array(
            [
                [rows[m]["with_kael"] for rows in list(case["frames"].values())[:-1]]
                for m in "AB"
            ]
        )
        a, b = before
        case["visible_sum"] = {
            m: values.sum(0).tolist() for m, values in zip("AB", before)
        }
        case["frames_B_more"] = (b > a).sum(0).tolist()
        case["frames_B_less"] = (b < a).sum(0).tolist()
        case["throat_gain_frames"] = (64 + np.flatnonzero(b[:, 1] > a[:, 1])).tolist()
        case["throat_loss_frames"] = (64 + np.flatnonzero(b[:, 1] < a[:, 1])).tolist()
        print(shoulder, case["visible_sum"], case["frames"][85], flush=True)
    (HERE / "proof/visibility.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    measure(Path(sys.argv[1]).resolve())
