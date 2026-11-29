"""Check the IFC model against column_check/column_check.ids.

Needs the extra package ifctester:  python -m pip install ifctester
Run from the A4 folder:             python check_ids.py
"""
from pathlib import Path

import ifcopenshell
import ifctester.ids
import ifctester.reporter

from settings import MODEL_PATH

HERE = Path(__file__).resolve().parent


def main():
    model_path = Path(MODEL_PATH)
    if not model_path.is_absolute():
        model_path = HERE / model_path
    if not model_path.is_file():
        raise FileNotFoundError(f"IFC file not found: {model_path}")
    model = ifcopenshell.open(str(model_path))
    specs = ifctester.ids.open(str(HERE / "column_check" / "column_check.ids"))
    specs.validate(model)
    ifctester.reporter.Console(specs).report()


if __name__ == "__main__":
    main()
