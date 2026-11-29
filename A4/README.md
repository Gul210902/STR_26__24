# A4 Tool: Column check against the structural report

Group 24, focus area Structural Analysis, course 41934 Advanced BIM (DTU).
Gulshan Kumar (s252589) and Aida Amirbabaei (s216201).

The runner structure is adapted from the course "Week 11 IFC starter".
Our own work is in `column_check/`. It adapts the A3 tutorial
(`../A3/tutorial_A3.ipynb`) into a callable Python tool using the same report
inputs and similar simplified column calculations. The numerical results must
be compared with the A3 notebook before claiming identical outputs.

## About the tool

### The claim we check
The structural report of team 26-08 (`26-08-D-STR`, Sec. 5.5, Table 6) lists every existing
concrete column of Building 308 with its size, length and reinforcement, before and after
concrete jacketing. The report uses these values to decide which columns can carry the two
new floors.

Our tool answers two questions:

1. **Does the IFC model agree with Table 6?** Size and length of each existing column.
   This check uses only the model and the report.
2. **What is the axial utilization of each column?** A demonstration with assumed loads and
   material values, as in A3. Every result is labelled `DEMO ONLY - NOT VERIFIED`.

### Where we found the problem
In the structural report, Sec. 5.5 "Existing columns" and Table 6 (PDF page 20). This is the
use case from A2: checking the axial capacity of the existing columns for a vertical extension.

### What the tool does
It follows our tool diagram from A2e and the steps of the A3 tutorial:

| Step | What happens | Function in `column_check/src/main.py` |
|---|---|---|
| 1 | The IFC model is opened | `runall.py` (course starter) |
| 2 | All 644 `IfcColumn` objects are read and sorted: existing concrete, jacket, glulam | `extract_columns` |
| 3 | **Claim check:** existing columns compared with Table 6 | `check_claims` |
| 4 | Proposed section of each physical column: Table 6 after jacketing for concrete, IFC profile for glulam. Jackets are not counted as extra columns | `proposed_members` |
| 5 | DEMO floor region per storey, loads given to the nearest column, passed down storey by storey | `create_synthetic_floor_panels`, `allocate_panels`, `carry_down` |
| 6 | Axial resistance: concrete `fcd*(Ac - As) + fyd*As`, glulam `A*fc0k*kmod/gamma_M` | `calculate_utilization` |
| 7 | Utilization = `N_Ed / N_Rd` | `calculate_utilization` |
| 8 | Result file with a status for every column | `analyse` |

The tool never changes the IFC model and never writes into the data folder.

### Input files (`column_check/data/`)
| File | Content | Source |
|---|---|---|
| `report_table6_columns_full.csv` | Size, length and rebars before and after jacketing | Report Table 6 (same file as A3) |
| `report_load_cases.csv` | Characteristic loads from the report | Report Sec. 3 (same file as A3) |
| `assumptions_DEMO.csv` | Material values, partial factors, densities | DEMO assumptions, basis per line (same file as A3) |
| `demo_floor_loads_DEMO.csv` | Structural and imposed floor load, snow on the top storey | The values that the A3 notebook writes in its code, moved to a file |

### How to run it
1. Use a compatible Python version and install the dependencies: `python -m pip install -r requirements.txt`.
2. Put the model `26-08-STR.ifc` in this folder (do not upload it to GitHub), or anywhere else.
3. Open `settings.py` and set the model path, for example `MODEL_PATH = r"26-08-STR.ifc"`.
4. Open a terminal in the `A4` folder and run: `python runall.py` (runs **only** `column_check`).
5. Open the newly generated `column_check/results/run-.../result.json`.

The IFC model is **not included** in the GitHub submission. The model stays on the
user's computer and `settings.py` must point to its actual filename or path.
For example, `python runall.py "D:/DTU/A4/26-08-STR.ifc"` overrides the setting.
Do not commit private IFC models, generated Python caches or virtual environments.

Tests: `python -m unittest discover -s tests` (includes column analysis and runner tests).

### What the result contains
- `model`: number of columns by kind.
- `claim_check`: for every mark in Table 6 the size and length in the report and in the model,
  with the status `Match`, `Partly`, `Mismatch`, `Cannot check` or `Not in model`.
- `capacity_check`: method, assumptions used, summary, and for every physical column its section,
  loads, resistance, design load, utilization, status and which values were assumed.

### Previously recorded result for the model 26-08-STR.ifc
Claim check (model and report only):
- 644 columns: 194 existing concrete, 164 jacket objects, 286 glulam.
- Size: 22 of 27 marks agree with Table 6. **S103, S113, S114 and S203 do not agree.**
  S202 agrees partly (4 of its 21 columns are modelled as 40 x 200 mm).
- Length: 23 of 27 marks agree. S101, S104, S202 and S204 agree partly.
- S112 and 240x240 are in the model but not in Table 6.

Capacity check (DEMO, previously recorded run):
- 480 physical columns calculated (194 concrete, 286 glulam).
- 54 demo ratios are above 1.0 (53 glulam, 1 concrete); the largest is 18.7.
  These high values come from the synthetic floor regions: a column at the edge of a region
  receives a large area. They show the method, not the real building.
- 4 columns use a demo section and demo rebars (S112 and 240x240, not in Table 6).

### Limits
- The capacity part is a demonstration: synthetic floor regions, assumed loads and material
  values, one assumed load combination. Not an EC2/EC5 verification.
- No slenderness, no eccentricity, no beams, walls or slab load paths.
- Reinforcement is not stored in the IFC model, so it is taken from Table 6.
- Column kinds are recognised from the Revit family name.

These are observations recorded in the supplied project README; after changes,
run the tool locally to reproduce and verify them before publishing new results.
Generated `result.json` files are intentionally not included in this source-only
GitHub package; the runner writes a fresh result after successful execution.

## Advanced Building Design

**Which stage?** Stage D, when the report and the model are checked against each other before
hand-in. It can also help in stage C, when column sizes are chosen.

**Which subjects might use it?** Structure (column design), and the project manager or
architect who needs to know which columns grow because of a jacket.

**What information must be in the model?**
- `IfcColumn` elements with a name in the form `Family:Mark:ID`.
- The quantity set `Qto_ColumnBaseQuantities` with `CrossSectionArea` and `Length`.
- A column type with a rectangular profile (`IfcRectangleProfileDef`).
- Each column placed in an `IfcBuildingStorey`, with an object placement.

## IDS
`column_check/column_check.ids` checks that the model contains this information.
Run it with `python check_ids.py` (needs `python -m pip install ifctester`).
