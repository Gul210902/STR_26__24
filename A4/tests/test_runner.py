"""Tests for the Group 24 standalone runner."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import ifcopenshell

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import runall
from column_check.src.main import analyse


class ColumnRunnerTests(unittest.TestCase):
    def test_only_our_group_analysis_is_registered(self):
        self.assertEqual(list(runall.ANALYSES), ["column_check"])
        self.assertIs(runall.ANALYSES["column_check"], analyse)

    def test_result_json_is_written_without_overwriting(self):
        model = ifcopenshell.file(schema="IFC4")
        with tempfile.TemporaryDirectory() as directory:
            for _ in range(2):
                runall.run_analyses(model, directory)
            outputs = sorted(Path(directory).glob("column_check/run-*/result.json"))
            self.assertEqual(len(outputs), 2)
            for output in outputs:
                parsed = json.loads(output.read_text(encoding="utf-8"))
                self.assertEqual(parsed["model"]["columns_total"], 0)
                self.assertIsNone(parsed["capacity_check"])

    def test_runner_does_not_change_source_model(self):
        model = ifcopenshell.file(schema="IFC4")
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "fixture.ifc"
            model.write(str(source))
            original = source.read_bytes()
            runall.run_analyses(ifcopenshell.open(str(source)), Path(directory) / "outputs")
            self.assertEqual(source.read_bytes(), original)

    def test_serialization_rejects_nonfinite_values(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                runall.save_result({"bad": float("nan")}, directory)


if __name__ == "__main__":
    unittest.main()
