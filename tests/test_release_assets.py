import base64
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ReleaseAssetsTests(unittest.TestCase):
    def test_public_replay_matches_embedded_integrity_and_reference_window(self):
        dashboard = ROOT / "dashboard"
        data = (dashboard / "replay.json").read_bytes()
        integrity = "sha256-" + base64.b64encode(hashlib.sha256(data).digest()).decode()
        self.assertIn(integrity, (dashboard / "app.js").read_text(encoding="utf-8"))
        self.assertLess(len(data), 100_000)
        payload = json.loads(data)
        audit = json.loads((ROOT / "reports/audit.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["source_sha256"], audit["sha256"])
        self.assertEqual(len(payload["rows"]), 545)
        times = [r["timestamp"] for r in payload["rows"]]
        self.assertEqual(times, sorted(set(times)))
        self.assertGreaterEqual(times[0], "2020-02-01 01:00:00")
        self.assertLess(times[-1], "2020-02-01 02:30:00")

    def test_pbip_resources_match_desktop_verified_artifact(self):
        evidence = json.loads((ROOT / "reports/pbip-verification.json").read_text(encoding="utf-8"))
        for path, expected in evidence["project_files"].items():
            with self.subTest(path=path):
                data = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
                self.assertEqual(hashlib.sha256(data).hexdigest(), expected)

        entry = ROOT / evidence["artifact"]
        pointer = json.loads(entry.read_text(encoding="utf-8"))
        report = entry.parent / pointer["artifacts"][0]["report"]["path"]
        binding = json.loads((report / "definition.pbir").read_text(encoding="utf-8"))
        model = report / binding["datasetReference"]["byPath"]["path"]
        self.assertTrue((model / "definition/model.tmdl").is_file())


if __name__ == "__main__":
    unittest.main()
