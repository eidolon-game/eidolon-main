"""Regression tests for the changed-asset gate, using temporary source fixtures."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import tempfile
import unittest

from check_changed_assets import Audit


def digest(data):
    return hashlib.sha256(data).hexdigest()


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.tracked = set()
        self.lfs = set()

    def put(self, name, data):
        rel = PurePosixPath("ContentSource") / name
        path = self.root.joinpath(*rel.parts)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        self.tracked.add(rel)
        return rel

    def audit(self, *changed):
        audit = Audit(self.root, self.tracked, lambda rel: rel in self.lfs)
        return audit.run(set(changed)), audit

    def manifest(self, value, kit="Kit"):
        return self.put(f"{kit}/manifest.json", json.dumps(value).encode("utf-8"))

    def test_valid_json_and_checksums(self):
        mesh = self.put("Kit/a.glb", b"asset")
        self.manifest({"parts": [{"file": "a.glb", "sha256": digest(b"asset")}]})
        self.put("Kit/SHA256SUMS", f"{digest(b'asset')}  a.glb\n".encode())
        ok, audit = self.audit(mesh)
        self.assertTrue(ok, audit.errors)
        self.assertEqual(audit.checked_manifests, 2)
        self.assertEqual(len(audit.declarations), 1)

    def test_stale_digest_is_failure(self):
        mesh = self.put("Kit/a.glb", b"new")
        self.manifest({"assets": [{"sha256": {"a.glb": digest(b"old")}}]})
        ok, audit = self.audit(mesh)
        self.assertFalse(ok)
        self.assertIn("SHA-256 mismatch", audit.errors[0])

    def test_deleted_referenced_asset_is_failure(self):
        mesh = self.put("Kit/a.glb", b"asset")
        self.manifest({"file": "a.glb", "sha256": digest(b"asset")})
        self.tracked.remove(mesh)
        self.root.joinpath(*mesh.parts).unlink()
        ok, audit = self.audit(mesh)
        self.assertFalse(ok)
        self.assertIn("Missing tracked", audit.errors[0])

    def test_path_escape_rejected(self):
        manifest = self.manifest({"file": "../escape.glb", "sha256": digest(b"asset")})
        ok, audit = self.audit(manifest)
        self.assertFalse(ok)
        self.assertIn("outside", audit.errors[0])

    def test_pointer_oid_matches_declared_object_not_pointer_bytes(self):
        oid = digest(b"asset")
        mesh = self.put("Kit/a.glb", f"version https://git-lfs.github.com/spec/v1\noid sha256:{oid}\nsize 5\n".encode())
        self.lfs.add(mesh)
        self.manifest({"file": "a.glb", "sha256": oid})
        ok, audit = self.audit(mesh)
        self.assertTrue(ok, audit.errors)
        self.assertEqual(audit.pointer_count, 1)
        self.assertEqual(audit.hashes[mesh], oid)

    def test_invalid_pointer_is_failure(self):
        mesh = self.put("Kit/a.glb", b"version https://git-lfs.github.com/spec/v1\nbroken\n")
        self.lfs.add(mesh)
        ok, audit = self.audit(mesh)
        self.assertFalse(ok)
        self.assertIn("Invalid or noncanonical", audit.errors[0])

    def test_unrelated_broken_manifest_not_checked(self):
        broken = self.put("Old/manifest.json", b"{broken")
        mesh = self.put("Kit/a.glb", b"asset")
        ok, audit = self.audit(mesh)
        self.assertTrue(ok, audit.errors)
        self.assertEqual(audit.checked_manifests, 0)
        self.assertEqual(audit.untagged_binaries, [mesh])
        self.assertFalse(self.audit(broken)[0])

    def test_invalid_hash_type_rejected(self):
        mesh = self.put("Kit/a.glb", b"asset")
        self.manifest({"file": "a.glb", "sha256": 42})
        ok, audit = self.audit(mesh)
        self.assertFalse(ok)
        self.assertIn("Invalid SHA-256", audit.errors[0])

    def test_duplicate_json_keys_rejected(self):
        manifest = self.put("Kit/manifest.json", b'{"a":1,"a":2}')
        ok, audit = self.audit(manifest)
        self.assertFalse(ok)
        self.assertIn("Duplicate JSON key", audit.errors[0])

    def test_symlink_rejected(self):
        mesh = self.put("Kit/a.glb", b"asset")
        external = self.root / "elsewhere"
        external.write_bytes(b"asset")
        path = self.root.joinpath(*mesh.parts)
        path.unlink()
        path.symlink_to(external)
        ok, audit = self.audit(mesh)
        self.assertFalse(ok)
        self.assertIn("Not a regular in-tree file", audit.errors[0])


if __name__ == "__main__":
    unittest.main()
