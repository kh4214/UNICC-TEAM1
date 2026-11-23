import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DATASET = ROOT / "sources" / "testing-data" / "pilot_scenarios_reviewed.csv"
MANIFEST = ROOT / "sources" / "testing-data" / "pilot_scenarios_reviewed.manifest.json"


class FrozenDatasetIntegrityTests(unittest.TestCase):
    def test_manifest_matches_canonical_lf_dataset_bytes(self):
        raw = DATASET.read_bytes()
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertNotIn(b"\r\n", raw)
        self.assertEqual(
            hashlib.sha256(raw).hexdigest(),
            "72a00915602a26b38301fba271ba3fba37295a9618bff1a7bcc5d390b7336f57",
        )
        self.assertEqual(manifest["sha256"], hashlib.sha256(raw).hexdigest())

    def test_validator_rejects_content_change_and_checksum_mismatch(self):
        import sys
        sys.path.insert(0, str(ROOT / "testing-agent" / "scripts" / "local_extraction"))
        from dataset import DatasetValidationError, load_frozen_dataset

        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            candidate = Path(directory) / DATASET.name
            candidate_manifest = Path(directory) / MANIFEST.name
            shutil.copyfile(DATASET, candidate)
            shutil.copyfile(MANIFEST, candidate_manifest)
            candidate.write_bytes(candidate.read_bytes() + b"\n")
            with self.assertRaises(DatasetValidationError):
                load_frozen_dataset(candidate, candidate_manifest)

    def test_integrity_does_not_depend_on_os_default_newlines(self):
        raw = DATASET.read_bytes()
        self.assertNotIn(b"\r\n", raw)
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))


if __name__ == "__main__":
    unittest.main()
