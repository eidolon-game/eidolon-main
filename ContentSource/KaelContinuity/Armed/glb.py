"""One fixed-root action for the 17-joint #151 interface. QA skin is never the character."""

import struct, json, hashlib
import numpy as np
from scipy.spatial.transform import Rotation

JUMP = "0b07061c3b97fed3d272fc934865d4d318bc7fab1ae236d3fa70a09b21615b27"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    data = path.read_bytes()
    tag, version, length, n, kind = struct.unpack_from("<4sIII4s", data)
    assert tag == b"glTF" and version == 2 and length == len(data) and kind == b"JSON"
    doc = json.loads(data[20 : 20 + n])
    size, fmt = struct.unpack_from("<I4s", data, 20 + n)
    assert fmt == b"BIN\0" and size == len(data) - 28 - n
    return doc, data[28 + n :]


def values(d, buf, index):
    acc = d["accessors"][index]
    view = d["bufferViews"][acc["bufferView"]]
    return np.frombuffer(
        buf,
        dtype={5126: "<f4", 5123: "<u2"}[acc["componentType"]],
        count=acc["count"] * {"MAT4": 16, "SCALAR": 1, "VEC4": 4, "VEC3": 3}[acc["type"]],
        offset=view.get("byteOffset", 0) + acc.get("byteOffset", 0),
    ).reshape(acc["count"], -1)


def emit(template, output, mats, hz):
    assert digest(template) == JUMP
    doc, raw = load(template)
    (act,) = doc["animations"]
    act["name"] = output.stem
    doc["asset"]["generator"] = "Eidolon / Prima Discesa / prova armata 01"
    binary = bytearray(raw[: doc["bufferViews"][5]["byteOffset"]])

    def put(index, data):
        acc = doc["accessors"][index]
        view = doc["bufferViews"][acc["bufferView"]]
        t = np.asarray(data, "<f")
        assert np.isfinite(t).all()
        view.update(byteOffset=len(binary), byteLength=t.nbytes)
        acc["count"] = len(t)
        if "min" in acc:
            acc.update(min=[float(t.min())], max=[float(t.max())])
        binary.extend(t.tobytes())

    put(5, np.arange(len(mats["Root"])) / hz)
    parent = {c: i for i, n in enumerate(doc["nodes"]) for c in n.get("children", [])}
    for ch in act["channels"]:
        data = ch["target"]
        j = data["node"]
        n = doc["nodes"][j]["name"]
        a = mats[n]
        p = mats[doc["nodes"][parent[j]]["name"]]
        local = np.linalg.inv(p) @ a
        if data["path"] == "translation":
            assert n == "Pelvis"
            result = local[:, :3, 3]
        else:
            assert data["path"] == "rotation" and n != "Root"
            result = Rotation.from_matrix(local[:, :3, :3]).as_quat()
            dot = (result[1:] * result[:-1]).sum(1)
            result[1:] *= np.cumprod(np.where(dot < 0, -1.0, 1.0))[:, None]
        put(act["samplers"][ch["sampler"]]["output"], result)
    doc["buffers"][0]["byteLength"] = len(binary)
    meta = json.dumps(doc, separators=(",", ":"), allow_nan=False).encode()
    meta += b" " * (-len(meta) % 4)
    output.write_bytes(
        struct.pack("<4sIII4s", b"glTF", 2, 28 + len(meta) + len(binary), len(meta), b"JSON")
        + meta
        + struct.pack("<I4s", len(binary), b"BIN\0")
        + binary
    )
    audit(template, output, len(mats["Root"]), hz)


def audit(template, path, count, hz):
    d, b = load(path)
    ref, base = load(template)
    assert digest(template) == JUMP
    for field in ("nodes", "scenes", "skins", "meshes"):
        assert d[field] == ref[field]
    assert b[: d["bufferViews"][5]["byteOffset"]] == base[: ref["bufferViews"][5]["byteOffset"]]
    (act,) = d["animations"]
    assert act["name"] == path.stem and act["channels"] == ref["animations"][0]["channels"]
    assert act["samplers"] == ref["animations"][0]["samplers"]
    err = 0.0
    for ch in act["channels"]:
        t = ch["target"]
        assert t["node"] not in [16, 17, 18]
        samp = act["samplers"][ch["sampler"]]
        at = values(d, b, samp["input"])[:, 0]
        assert len(at) == count and np.allclose(at, np.arange(count) / hz, atol=1.0e-7, rtol=0.0)
        x = values(d, b, samp["output"])
        assert len(x) == count and np.isfinite(x).all()
        if t["path"] == "rotation":
            assert ((x[:-1] * x[1:]).sum(1) > 0).all()
            err = max(err, float(abs(np.linalg.norm(x, axis=1) - 1.0).max()))
    assert err < 2e-6
    return dict(
        sha256=digest(path),
        name=act["name"],
        hz=hz,
        samples=count,
        seconds=float(at[-1]),
        channels=len(act["channels"]),
        quaternion_error=err,
        bind_and_hierarchy_identical=True,
    )
