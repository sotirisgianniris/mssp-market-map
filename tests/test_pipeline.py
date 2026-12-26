"""Offline checks for the MSSP sample pipeline. Run: python3 -m unittest discover -s tests -v"""
import csv
import shutil
import subprocess
import sys
import unittest

try:
    import jsonschema  # noqa: F401
    HAVE_JSONSCHEMA = True
except ImportError:
    HAVE_JSONSCHEMA = False
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable


def run(*args):
    return subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True)


class SamplePipeline(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(ROOT / "output", ignore_errors=True)
        (ROOT / "output").mkdir()
        shutil.copytree(ROOT / "data" / "sample" / "raw", ROOT / "output" / "raw")

    def test_merge_dedupes_by_domain_and_tracks_sources(self):
        result = run("scrapers/merge.py")
        self.assertEqual(result.returncode, 0, result.stderr)
        with (ROOT / "output" / "mssp_directories.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 8)
        domains = [r["company_domain"] for r in rows if r["company_domain"]]
        self.assertEqual(len(domains), len(set(domains)))
        contoso = next(r for r in rows if r["company_domain"] == "contoso-sec.example.com")
        self.assertEqual(contoso["source"], "globalmspdirectory.com; msspproviders.io")

    @unittest.skipUnless(HAVE_JSONSCHEMA, "pip install jsonschema")
    def test_classification_outputs_validate(self):
        result = run("rubric/classification/validate_output.py", "data/sample/classification-outputs.jsonl")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("6/6 valid", result.stdout)

    @unittest.skipUnless(HAVE_JSONSCHEMA, "pip install jsonschema")
    def test_committee_outputs_validate(self):
        result = run("rubric/buying-committee/validate_personas.py", "data/sample/committee-outputs.jsonl")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    @unittest.skipUnless(HAVE_JSONSCHEMA, "pip install jsonschema")
    def test_normalize_clay_export(self):
        result = run("rubric/classification/normalize_output.py", "data/sample/clay-export-sample.csv", "-o", "output/normalized.csv")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        summary = run("pipeline/summarize_results.py", "output/normalized.csv")
        self.assertEqual(summary.returncode, 0, summary.stderr)
        self.assertIn("qualified (is_mssp)  : 3", summary.stdout)


if __name__ == "__main__":
    unittest.main()
