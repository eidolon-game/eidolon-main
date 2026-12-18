from pathlib import Path
from types import SimpleNamespace
import importlib.util
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "scripts" / "checkpoint_review.py"
SPEC = importlib.util.spec_from_file_location("checkpoint_review", SOURCE)
review = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review)


def sample(x=0, z=0):
    return SimpleNamespace(
        min=SimpleNamespace(x=x-37.04, y=-41.76, z=z),
        max=SimpleNamespace(x=x+37.04, y=35.21, z=z+108.48),
    )


class CheckpointReview(unittest.TestCase):
    def test_pivot_and_corridor(self):
        dims, margin = review.check_bounds(sample())
        self.assertAlmostEqual(dims[-1], 108.48)
        self.assertGreater(margin, 38)
        with self.assertRaises(ValueError):
            review.check_bounds(sample(z=10))
        with self.assertRaises(ValueError):
            review.check_bounds(sample(x=100))
        with self.assertRaises(ValueError):
            review.check_bounds(sample(x=float("nan")))

    def test_pairs_have_distinct_hashes(self):
        self.assertEqual(set(review.HASHES), {"base", "R12"})
        seen = set()
        for pair in review.HASHES.values():
            self.assertEqual(set(pair), {"fbx", "glb"})
            for digest in pair.values():
                self.assertRegex(digest, r"^[0-9a-f]{64}$")
                self.assertNotIn(digest, seen)
                seen.add(digest)


if __name__ == "__main__":
    unittest.main()
