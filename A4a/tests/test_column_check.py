"""Tests for the column check.

The numbers in these tests are artificial and chosen so the result can be
checked by hand. They are not design values and are never used by the tool.
"""
import math
import sys
import tempfile
import unittest
from pathlib import Path

import ifcopenshell
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from column_check.src.main import (
    CALC_COL, CAPT_REF, CHEK_CLAIM, CHEK_COL, DATA_DIR, allocate_panels, analyse, classify,
    read_parameter_file, steel_area,
)

TABLE6 = pd.DataFrame({
    "Mark": ["S1", "S2", "S3"], "Length_m": [3.0, 3.0, 3.0],
    "Existing_b_mm": [200, 200, 200], "Existing_h_mm": [300, 200, 400],
})


def ifc_column(mark, b, h, area=None, kind="retained_RC", length=3.0):
    return {"GlobalId": f"{mark}-{b}-{h}", "Mark": mark, "Kind": kind, "Storey": "E00",
            "IFC_b_mm": b, "IFC_h_mm": h, "Length_m": length,
            "IFC_Quantity_Area_m2": b * h / 1e6 if area is None else area}


ASSUMED = {"fck_existing_MPa": 10.0, "fck_jacket_MPa": 20.0, "fyk_existing_MPa": 100.0,
           "fyk_jacket_MPa": 200.0, "alpha_cc": 1.0, "gamma_c": 1.0, "gamma_s": 1.0,
           "glulam_fc0k_MPa": 10.0, "kmod_timber": 1.0, "gamma_M_timber": 1.0,
           "gamma_G": 1.0, "gamma_Q": 1.0, "gamma_S": 1.0, "psi0_snow": 0.5}


def member(kind, area, steel, g, q, s, rebars="4ø10"):
    return {"GlobalId": kind, "Kind": kind, "Area_mm2": area, "As_mm2": steel, "Length_m": 3.0,
            "Rebars": rebars, "Selfweight_status": "ESTIMATED", "Unresolved_transfer_count": 0,
            "Cumulative_Gk_kN": g, "Cumulative_Qk_kN": q, "Cumulative_Sk_kN": s}


class ColumnCheckTests(unittest.TestCase):
    def test_steel_area_and_classification(self):
        self.assertAlmostEqual(steel_area("4ø16"), 4 * math.pi * 16 ** 2 / 4)
        self.assertTrue(np.isnan(steel_area("Unchanged")))
        self.assertEqual(classify("Concrete-Rectangular-Column-Jacketing"), "jacket_object_not_column")
        self.assertEqual(classify("M_Concrete-Rectangular-Column"), "retained_RC")
        self.assertEqual(classify("Glulam-Square-Column-GL30h"), "new_timber")

    def test_claim_check_finds_match_mismatch_and_missing(self):
        columns = pd.DataFrame([ifc_column("S1", 300, 200), ifc_column("S2", 200, 250),
                                ifc_column("S9", 200, 200), ifc_column("S1", 10, 90, area=0.02)])
        result = CHEK_CLAIM(columns, TABLE6)
        status = {m["Mark"]: m["Size_status"] for m in result["marks"]}
        self.assertEqual(status, {"S1": "Match", "S2": "Mismatch", "S3": "Not in model"})
        self.assertEqual(result["summary"]["model_marks_not_in_report"], ["S9"])
        self.assertEqual(result["summary"]["columns_with_unreliable_geometry"], 1)

    def test_utilization_by_hand(self):
        # RC: fcd = min(10, 20) = 10 MPa, fyd = min(100, 200) = 100 MPa
        #     N_Rd = (10 * (60000 - 1000) + 100 * 1000) / 1000 = 690 kN
        #     N_Ed = max(100 + 50 + 0.5 * 20, 100 + 20) = 160 kN -> 0.232
        # Timber: N_Rd = 40000 * 10 / 1000 = 400 kN; N_Ed = 600 kN -> 1.5
        frame = pd.DataFrame([member("retained_RC", 60000.0, 1000.0, 100.0, 50.0, 20.0),
                              member("new_timber", 40000.0, np.nan, 500.0, 100.0, 0.0, rebars="")])
        result = CHEK_COL(CALC_COL(frame, True, ASSUMED)).set_index("GlobalId")
        self.assertAlmostEqual(result.loc["retained_RC", "N_resistance_axial_estimate_kN"], 690.0)
        self.assertAlmostEqual(result.loc["retained_RC", "N_Ed_axial_estimate_kN"], 160.0)
        self.assertAlmostEqual(result.loc["retained_RC", "Utilization_ratio"], 160 / 690)
        self.assertAlmostEqual(result.loc["new_timber", "Utilization_ratio"], 1.5)
        self.assertTrue((result["Assessment_status"] == "DEMO ONLY - NOT VERIFIED").all())
        self.assertEqual(result.loc["retained_RC", "Check_result"], "Ratio <= 1.0 (demo)")
        self.assertEqual(result.loc["new_timber", "Check_result"], "Ratio > 1.0 (demo)")

    def test_missing_strength_is_never_replaced(self):
        frame = pd.DataFrame([member("retained_RC", 60000.0, 1000.0, 100.0, 50.0, 20.0)])
        result = CHEK_COL(CALC_COL(frame, True, {**ASSUMED, "fyk_jacket_MPa": ""}))
        self.assertTrue(np.isnan(result.loc[0, "Utilization_ratio"]))
        self.assertEqual(result.loc[0, "Assessment_status"], "DEMO DATA MISSING")
        self.assertIn("fyk_jacket_MPa", result.loc[0, "Missing_data"])
        self.assertEqual(result.loc[0, "Check_result"], "Not calculated")

    def test_panel_load_is_shared_without_loss(self):
        members = pd.DataFrame({"GlobalId": ["a", "b"], "Storey": ["E00", "E00"],
                                "X_m": [0.0, 10.0], "Y_m": [0.0, 0.0]})
        panels = pd.DataFrame([{"Panel_ID": "P", "Support_storey": "E00", "X_min_m": -1.0, "X_max_m": 11.0,
                                "Y_min_m": -2.0, "Y_max_m": 2.0, "Nonstructural_Gk_kN_m2": 0.5,
                                "Structural_Gk_kN_m2": 0.5, "Imposed_Qk_kN_m2": 2.0, "Snow_Sk_kN_m2": 0.0}])
        loads = allocate_panels(members, panels)
        self.assertAlmostEqual(loads["Panel_Gk_kN"].sum(), 12 * 4 * 1.0)
        self.assertAlmostEqual(loads["Panel_Qk_kN"].sum(), 12 * 4 * 2.0)
        # The middle row of sample points is equally far from both and goes to the first column.
        self.assertAlmostEqual(loads.loc[0, "Panel_Gk_kN"], 13 / 25 * 48)
        self.assertAlmostEqual(loads.loc[1, "Panel_Gk_kN"], 12 / 25 * 48)

    def test_input_files_are_read(self):
        table6, actions, assumptions, floor_loads = CAPT_REF(DATA_DIR)
        self.assertEqual(len(table6), 27)
        self.assertIn("new_floor_nonstructural", set(actions["Load_case"]))
        self.assertEqual(assumptions["glulam_strength_class"], "GL30h")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "p.csv"
            path.write_text("Parameter,Value,Basis\na,1.5,x\nb,,MISSING\n", encoding="utf-8")
            self.assertEqual(read_parameter_file(path), {"a": 1.5, "b": ""})

    def test_model_without_columns_gives_an_empty_result(self):
        result = analyse(ifcopenshell.file(schema="IFC4"))
        self.assertEqual(result["model"]["columns_total"], 0)
        self.assertIsNone(result["capacity_check"])


if __name__ == "__main__":
    unittest.main()
