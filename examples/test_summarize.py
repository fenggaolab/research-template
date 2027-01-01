"""Regression tests for examples/summarize.py (INV-S06-29)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "summarize.py"
TOY_CSV = Path(__file__).resolve().parent / "toy.csv"


class SummarizeTest(unittest.TestCase):
    def test_toy_csv_outputs_valid_json(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--input", str(TOY_CSV)],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout, parse_constant=self._reject_constant)
        self.assertEqual(payload, {"count": 4, "mean": 2.5})

    def test_non_finite_values_are_rejected(self) -> None:
        for bad_value in ("nan", "inf", "-inf"):
            with self.subTest(bad_value=bad_value), tempfile.NamedTemporaryFile(
                mode="w", suffix=".csv", encoding="utf-8", delete=False
            ) as tmp:
                tmp.write(f"sample_id,value\nbad,{bad_value}\n")
                tmp_path = Path(tmp.name)
            try:
                proc = subprocess.run(
                    [sys.executable, str(SCRIPT), "--input", str(tmp_path)],
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(proc.returncode, 0)
                self.assertEqual(proc.stdout, "")
                self.assertIn("finite", proc.stderr)
            finally:
                tmp_path.unlink(missing_ok=True)

    @staticmethod
    def _reject_constant(token: str) -> None:
        raise ValueError(f"non-RFC8259 constant emitted: {token}")


if __name__ == "__main__":
    unittest.main()
