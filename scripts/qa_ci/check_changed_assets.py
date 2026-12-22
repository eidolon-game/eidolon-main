"""Verify changed ContentSource manifests and pointers without Unreal or LFS downloads."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

HEX = re.compile(r"[0-9a-fA-F]{64}\Z")
COMMIT = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?\Z")
MANIFESTS = {"manifest.json", "SHA256SUMS"}
POINTER = b"version https://git-lfs.github.com/spec/v1"
BINARY_EXTENSIONS = {".glb", ".gltf", ".fbx", ".blend", ".wav", ".ogg", ".png", ".jpg",
                     ".jpeg", ".tga", ".exr", ".webp", ".uasset", ".umap"}


def git(root, *args, data=None):
    return subprocess.run(
        ("git", *args), cwd=root, input=data, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, check=True
    ).stdout


def git_paths(raw):
    return {PurePosixPath(p.decode("utf-8")) for p in raw.split(b"\0") if p}


def relative_path(name):
    if not isinstance(name, str) or not name or "\\" in name or "\x00" in name:
        raise ValueError(f"Invalid manifest path: {name!r}")
    path = PurePosixPath(name)
    if path.is_absolute() or path == PurePosixPath(".") or ".." in path.parts:
        raise ValueError(f"Path outside the asset directory: {name!r}")
    return path


def json_no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key!r}")
        result[key] = value
    return result


def json_hash_entries(value):
    """Recognize the two file/hash layouts used in source manifests."""
    if isinstance(value, dict):
        digest = value.get("sha256")
        if "file" in value and "sha256" in value and not isinstance(digest, dict):
            yield value["file"], digest
        elif isinstance(digest, dict):
            for name, item in digest.items():
                yield name, item
        for key, item in value.items():
            if key != "sha256":
                yield from json_hash_entries(item)
    elif isinstance(value, list):
        for item in value:
            yield from json_hash_entries(item)


def read_entries(path):
    if path.name == "manifest.json":
        result = json.loads(path.read_text(encoding="utf-8"),
                            object_pairs_hook=json_no_duplicate_keys,
                            parse_constant=lambda x: (_ for _ in ()).throw(ValueError(f"Invalid JSON value: {x}")))
        if not isinstance(result, (dict, list)):
            raise ValueError("Manifest must contain a JSON object or array")
        return list(json_hash_entries(result))
    entries = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"([0-9a-fA-F]{64}) [ *](.+)", line)
        if not match:
            raise ValueError("Invalid SHA256SUMS line")
        entries.append((match[2], match[1]))
    if not entries:
        raise ValueError("Empty SHA256SUMS")
    return entries


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def lfs_oid(path):
    """Return canonical object hash. This intentionally does NOT fetch the object."""
    if path.stat().st_size > 1024:
        raise ValueError("Expected a small canonical LFS pointer")
    raw = path.read_bytes()
    try:
        subprocess.run(["git", "lfs", "pointer", "--check", "--strict", "--stdin"],
                       input=raw, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    except subprocess.CalledProcessError:
        raise ValueError("Invalid or noncanonical Git LFS pointer") from None
    match = re.search(rb"(?m)^oid sha256:([0-9A-Fa-f]{64})$", raw)
    if not match:
        raise ValueError("Missing SHA-256 object ID in LFS pointer")
    return match[1].decode("ascii").lower()


class Audit:
    def __init__(self, root, tracked, is_lfs):
        self.root = root.resolve()
        self.tracked = tracked
        self.is_lfs = is_lfs
        self.hashes = {}
        self.pointer_count = 0
        self.declarations = {}
        self.checked_manifests = 0
        self.untagged_binaries = []
        self.errors = []

    def path(self, rel):
        if rel not in self.tracked:
            raise ValueError(f"Missing tracked file: {str(rel)!r}")
        path = self.root.joinpath(*rel.parts)
        if path.resolve() != path or not path.is_file():
            raise ValueError(f"Not a regular in-tree file: {str(rel)!r}")
        return path

    def fingerprint(self, rel):
        if rel in self.hashes:
            return self.hashes[rel]
        path = self.path(rel)
        if not path.stat().st_size:
            raise ValueError(f"Empty asset or checksum target: {str(rel)!r}")
        with path.open("rb") as stream:
            prefix = stream.read(len(POINTER))
        if self.is_lfs(rel) or prefix == POINTER:
            digest = lfs_oid(path)
            self.pointer_count += 1
        else:
            digest = sha(path)
        self.hashes[rel] = digest
        return digest

    def check_manifest(self, manifest):
        path = self.path(manifest)
        entries = read_entries(path)
        local = set()
        for name, expected in entries:
            rel = manifest.parent / relative_path(name)
            if rel in local:
                raise ValueError(f"Duplicate digest entry for {str(rel)!r}")
            local.add(rel)
            if not isinstance(expected, str) or not HEX.fullmatch(expected):
                raise ValueError(f"Invalid SHA-256 for {str(rel)!r}")
            expected = expected.lower()
            if rel in self.declarations and self.declarations[rel] != expected:
                raise ValueError(f"Conflicting declarations for {str(rel)!r}")
            actual = self.fingerprint(rel)
            if actual != expected:
                raise ValueError(f"SHA-256 mismatch for {str(rel)!r}: expected {expected}, got {actual}")
            self.declarations[rel] = expected
        self.checked_manifests += 1

    def run(self, changed):
        # If any member of a kit changes (including deletion), verify manifests
        # on its existing ancestor directories. Unchanged kits are excluded.
        ancestors = {parent for rel in changed for parent in rel.parents}
        manifests = {p for p in self.tracked if p.parent in ancestors and p.name in MANIFESTS}
        for manifest in sorted(manifests):
            try:
                self.check_manifest(manifest)
            except (OSError, ValueError, UnicodeError) as error:
                self.errors.append(f"{str(manifest)!r}: {error}")
        for rel in sorted(changed & self.tracked):
            try:
                path = self.path(rel)
                with path.open("rb") as stream:
                    pointer_prefix = stream.read(len(POINTER)) == POINTER
                if rel.suffix.lower() in BINARY_EXTENSIONS or self.is_lfs(rel) or pointer_prefix:
                    self.fingerprint(rel)
                    if rel not in self.declarations:
                        self.untagged_binaries.append(rel)
            except (OSError, ValueError) as error:
                self.errors.append(str(error))
        return not self.errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, help="Full Git commit ID of the PR base.")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    if not COMMIT.fullmatch(args.base):
        parser.error("--base requires a complete lower-case Git commit SHA")
    try:
        git(root, "cat-file", "-e", args.base + "^{commit}")
        changed = git_paths(git(root, "diff", "--no-renames", "--name-only", "-z",
                                args.base, "HEAD", "--", "ContentSource"))
        tracked = git_paths(git(root, "ls-files", "-z", "--", "ContentSource"))

        def is_lfs(rel):
            parts = git(root, "check-attr", "--cached", "-z", "filter", "--", str(rel)).split(b"\0")
            return len(parts) == 4 and parts[2] == b"lfs"

        audit = Audit(root, tracked, is_lfs)
        passed = audit.run(changed)
    except (OSError, subprocess.CalledProcessError, UnicodeError) as error:
        print(f"FAIL: Git or source inspection: {error}")
        return 1
    print(f"Changed paths: {len(changed)}; manifests checked: {audit.checked_manifests}; "
          f"verified digest declarations: {len(audit.declarations)}; "
          f"canonical LFS pointers: {audit.pointer_count}")
    print(f"Changed binary/pointer sources without a recognized digest declaration: {len(audit.untagged_binaries)}")
    for rel in audit.untagged_binaries:
        print(f"  no checksum declaration recognized: {str(rel)!r}")
    for error in audit.errors:
        print(f"FAIL: {error}")
    print("Remote LFS object availability and Unreal compile/import/play/resume/package: NOT RUN")
    if not changed:
        print("No changes to ContentSource; no asset kit required inspection.")
    print("PASS: applicable integrity checks" if passed else "FAIL: asset integrity")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
