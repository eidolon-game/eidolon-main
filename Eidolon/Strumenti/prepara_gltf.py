"""Raccoglie i modelli statici in gruppi con materiali condivisi, senza cambiare le sorgenti."""
import base64
import hashlib
import json
from pathlib import Path
import re
import struct
from urllib.parse import unquote


def nome(src):
    return re.sub("[^A-Za-z0-9_]", "_", re.sub(r"^\d+_", "", src.stem))


def prepara(group, files, root, save):
    directory = save / group
    directory.mkdir(parents=True, exist_ok=True)
    root = root.resolve()
    data = {k: [] for k in ("nodes", "meshes", "materials", "images", "textures", "samplers", "bufferViews", "accessors")}
    data.update(asset={"version": "2.0"}, scene=0, scenes=[{"nodes": []}])
    seen, images, extensions, binary = {}, {}, set(), bytearray()

    def unique(table, item):
        key = (table, json.dumps(item, sort_keys=True))
        if key not in seen:
            seen[key] = len(data[table])
            data[table].append(item)
        return seen[key]

    for src in files:
        if src.suffix == ".glb":
            content = src.read_bytes()
            n = struct.unpack_from("<I", content, 12)[0]
            doc = json.loads(content[20:20+n])
            embedded = content[28+n:]
        else:
            doc = json.loads(src.read_text(encoding="utf-8-sig"))
        label = "SM_" + nome(src)
        if any(n["name"].casefold() == label.casefold() for n in data["nodes"]):
            raise ValueError(f"{label} duplicato")
        nodes = [n for n in doc["nodes"] if "mesh" in n]
        if (doc.get("skins") or doc.get("animations") or any(
                set(n) & {"translation", "scale", "rotation", "matrix", "skin"} and
                "KHR_lights_punctual" not in n.get("extensions", {}) for n in doc["nodes"])):
            raise ValueError(f"{src} richiede la gerarchia originale")
        extensions.update(set(doc.get("extensionsUsed", [])) - {"KHR_lights_punctual"})

        def local(uri):
            path = (src.parent / unquote(uri)).resolve()
            path.relative_to(root)
            return path

        offsets = []
        for buffer in doc["buffers"]:
            uri = buffer.get("uri")
            blob = embedded[:buffer["byteLength"]] if uri is None else base64.b64decode(uri.split(",", 1)[1]) if uri.startswith("data:") else local(uri).read_bytes()
            if len(blob) != buffer["byteLength"]:
                raise ValueError(f"Buffer incompleto {src}")
            binary.extend(b"\0" * (-len(binary) % 4))
            offsets.append(len(binary))
            binary.extend(blob)
        vbase, abase = len(data["bufferViews"]), len(data["accessors"])
        for view in doc["bufferViews"]:
            view["byteOffset"] = offsets[view["buffer"]] + view.get("byteOffset", 0)
            view["buffer"] = 0
            data["bufferViews"].append(view)
        for accessor in doc["accessors"]:
            if "sparse" in accessor:
                raise ValueError(f"Accessor sparse in {src}")
            accessor["bufferView"] += vbase
            data["accessors"].append(accessor)
        imap = []
        for im in doc.get("images", []):
            if "bufferView" in im:
                view = data["bufferViews"][im["bufferView"] + vbase]
                start = view["byteOffset"]
                raw = binary[start:start+view["byteLength"]]
                stem = "T_" + hashlib.sha256(raw).hexdigest()[:20]
                target = directory / (stem + (".png" if im["mimeType"] == "image/png" else ".jpg"))
                target.write_bytes(raw)
                imap.append(unique("images", {"name": stem, "uri": target.name}))
                continue
            path = local(im["uri"])
            if path not in images:
                raw = path.read_bytes()
                stem = "T_" + hashlib.sha256(raw).hexdigest()[:20]
                target = directory / (stem + path.suffix.lower())
                if not target.exists():
                    target.write_bytes(raw)
                images[path] = unique("images", {"name": stem, "uri": target.name})
            imap.append(images[path])
        tmap = []
        for tex in doc.get("textures", []):
            tex["source"] = imap[tex["source"]]
            if "sampler" in tex:
                tex["sampler"] = unique("samplers", doc["samplers"][tex["sampler"]])
            tmap.append(unique("textures", tex))

        def remap(obj):
            for key, value in obj.items():
                if key.endswith("Texture") and isinstance(value, dict) and "index" in value:
                    value["index"] = tmap[value["index"]]
                elif isinstance(value, dict):
                    remap(value)

        mmap = []
        for mat in doc["materials"]:
            remap(mat)
            mat.pop("name", None)
            mat["name"] = "MI_" + hashlib.sha256(json.dumps(mat, sort_keys=True).encode()).hexdigest()[:16]
            mmap.append(unique("materials", mat))
        pieces = []
        for node in nodes:
            for prim in doc["meshes"][node["mesh"]]["primitives"]:
                prim["attributes"] = {k: i + abase for k, i in prim["attributes"].items()}
                if "indices" in prim:
                    prim["indices"] += abase
                prim["material"] = mmap[prim["material"]]
                pieces.append(prim)
        if not pieces:
            raise ValueError(f"Geometria assente {src}")
        data["scenes"][0]["nodes"].append(len(data["nodes"]))
        data["nodes"].append({"name": label, "mesh": len(data["meshes"])})
        data["meshes"].append({"name": label, "primitives": pieces})
    if extensions:
        data["extensionsUsed"] = sorted(extensions)
    path = directory / (group + ".gltf")
    path.with_suffix(".bin").write_bytes(binary)
    data["buffers"] = [{"uri": group + ".bin", "byteLength": len(binary)}]
    path.write_text(json.dumps({k: v for k, v in data.items() if v != []}, separators=(",", ":")), encoding="utf-8")
    return path, len(data["images"]), len(data["materials"])
