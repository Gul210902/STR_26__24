# Changelog

## 2026-11-29

- Prepared the A4 submission for Group 24 using only `column_check`.
- Removed the unrelated course example and its dependent tests.
- Updated `runall.py` to register only the group analysis.
- Added `tests/test_runner.py` for result saving and runner behaviour.
- Removed generated result folders, IFC file and Python caches from the
  shareable source archive; results are produced locally at runtime.
- Updated setup instructions and clarified that the demo axial ratios do not
  constitute a verified structural assessment.
- Kept the structural analysis equations and report-checking method unchanged.

## 2026-11-18

- Implemented `column_check` to compare existing concrete-column size and
  length against structural report 26-08-D-STR, Table 6.
- Added demonstration axial utilization calculations, based on the A3 tutorial.
- Added input CSV files, the IDS specification and `check_ids.py`.
- Added `tests/test_column_check.py`.

## Course template acknowledgement

Runner structure adapted from the DTU 41934 Week 11 IFC starter by
Tim McGinley: https://github.com/timmcginley/node-comply-template
