"""Column check for group 24 (Structural Analysis), course 41934.

A4 tool built on our A3 tutorial (tutorial_A3.ipynb). It uses the same input
files, the same classification of columns and a comparable simplified method.
The full IFC results should be compared with the A3 notebook when testing.

What it does (tool diagram from A2e):
  1. read the IFC model                   4. axial resistance
  2. extract the columns                  5. utilization = design load / resistance
  3. loads (DEMO floor regions)           6. result with a status for every column

Added in A4, the claim check: the existing concrete columns in the model are
compared with Table 6 of the structural report 26-08-D-STR (size and length).
The claim check uses only the IFC model and the report.

The capacity part is a DEMONSTRATION, adapted from A3: the floor regions, the
structural and imposed floor loads, several material values and the load
combination are assumptions, listed with their basis in ../data. Every
utilization result is labelled "DEMO ONLY - NOT VERIFIED".
"""
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

DEMO_STATUS = "DEMO ONLY - NOT VERIFIED"
DEMO_LIMITATION = (
    "DEMO ONLY with synthetic floor regions, assumed strengths and dimension fallbacks; "
    "not an EC2/EC5 verified ratio. Beams, walls, slab connectivity, bending, buckling "
    "and construction stages are not solved.")


# ---------------------------------------------------------------- input files

def read_inputs(data_dir):
    """The four input files in column_check/data."""
    data_dir = Path(data_dir)
    table6 = pd.read_csv(data_dir / "report_table6_columns_full.csv", encoding="utf-8-sig")
    table6["Mark"] = table6["Mark"].astype(str)
    if table6["Mark"].duplicated().any():
        raise ValueError("Table 6 has duplicate marks")
    report_actions = pd.read_csv(data_dir / "report_load_cases.csv", encoding="utf-8-sig")
    assumptions = read_parameter_file(data_dir / "assumptions_DEMO.csv", text_keys={"glulam_strength_class"})
    floor_loads = read_parameter_file(data_dir / "demo_floor_loads_DEMO.csv")
    return table6, report_actions, assumptions, floor_loads


def read_parameter_file(path, text_keys=()):
    """Parameter,Value,... -> {parameter: float, or '' when empty}."""
    table = pd.read_csv(path, keep_default_na=False, encoding="utf-8-sig", dtype=str)
    values = {}
    for row in table.itertuples(index=False):
        text = row.Value.strip()
        values[row.Parameter] = text if (row.Parameter in text_keys or not text) else float(text)
    return values


def report_value(report_actions, load_case):
    """A characteristic value from report_load_cases.csv."""
    row = report_actions[report_actions["Load_case"] == load_case]
    if row.empty:
        raise ValueError(f"{load_case} is missing in report_load_cases.csv")
    return float(row["Characteristic_value"].iloc[0])


def steel_area(rebars):
    """'4ø16' -> total steel area in mm2, NaN if the text cannot be read."""
    matches = re.findall(r"(\d+)\s*[øØϕφ]\s*(\d+(?:\.\d+)?)", str(rebars))
    return sum(int(n) * math.pi * float(d) ** 2 / 4 for n, d in matches) if matches else np.nan


# ------------------------------------------------------- steps 1 and 2: model

def profile_dims_m(element, scale):
    """Width and height of the rectangle profile of the column type, in metres."""
    import ifcopenshell.util.element as element_util
    column_type = element_util.get_type(element)
    for rep in (column_type.RepresentationMaps or []) if column_type is not None else []:
        for item in rep.MappedRepresentation.Items:
            if item.is_a("IfcExtrudedAreaSolid") and item.SweptArea.is_a("IfcRectangleProfileDef"):
                profile = item.SweptArea
                return float(profile.XDim) * scale, float(profile.YDim) * scale
    return np.nan, np.nan


def classify(family):
    if "Jacketing" in family:
        return "jacket_object_not_column"
    if family.startswith("M_Concrete"):
        return "retained_RC"
    if "Glulam" in family or "Timber" in family:
        return "new_timber"
    return "unclassified"


def extract_columns(model):
    """Every IfcColumn with mark, kind, storey, position, profile, length and area."""
    import ifcopenshell.util.element as eu
    import ifcopenshell.util.placement as placement
    import ifcopenshell.util.unit as uu

    columns = model.by_type("IfcColumn")
    if not columns:
        return pd.DataFrame()
    scale = uu.calculate_unit_scale(model)
    rows = []
    for column in columns:
        name = column.Name or ""
        parts = name.split(":")
        family = parts[0]
        storey = eu.get_container(column, ifc_class="IfcBuildingStorey")
        if column.ObjectPlacement:
            xyz = placement.get_local_placement(column.ObjectPlacement)[:3, 3] * scale
        else:
            xyz = [np.nan] * 3
        b, h = profile_dims_m(column, scale)
        quantities = eu.get_psets(column, qtos_only=True).get("Qto_ColumnBaseQuantities", {})
        length = quantities.get("Length")
        rows.append(dict(
            GlobalId=column.GlobalId, Name=name, Mark=parts[1] if len(parts) > 1 else "",
            Family=family, Kind=classify(family), Storey=storey.Name if storey else "",
            X_m=float(xyz[0]), Y_m=float(xyz[1]), Z_m=float(xyz[2]),
            IFC_b_mm=b * 1000, IFC_h_mm=h * 1000,
            Length_m=float(length) * scale if length is not None else np.nan,
            IFC_Quantity_Area_m2=quantities.get("CrossSectionArea", np.nan),
        ))
    frame = pd.DataFrame(rows)
    if frame["GlobalId"].duplicated().any():
        raise ValueError("Duplicate IFC GlobalIds")
    return frame


# ------------------------------------------------ claim check against Table 6

def check_claims(all_columns, table6):
    """Compare the existing concrete columns in the model with Table 6 (existing state)."""
    existing = all_columns[all_columns["Kind"] == "retained_RC"].copy()
    existing["b_mm"] = existing[["IFC_b_mm", "IFC_h_mm"]].min(axis=1).round()
    existing["h_mm"] = existing[["IFC_b_mm", "IFC_h_mm"]].max(axis=1).round()
    # The profile is trusted only if width x height agrees with the IFC area (1 %).
    area = existing["IFC_Quantity_Area_m2"]
    existing["Geometry_ok"] = (
        existing["b_mm"].notna() & area.gt(0)
        & ((existing["b_mm"] * existing["h_mm"] / 1e6 - area).abs() <= 0.01 * area))

    def status(values, claim):
        if not values:
            return "Cannot check"
        hits = [value == claim for value in values]
        return "Match" if all(hits) else "Partly" if any(hits) else "Mismatch"

    marks = []
    for row in table6.itertuples(index=False):
        found = existing[existing["Mark"] == row.Mark]
        trusted = found[found["Geometry_ok"]]
        sizes = sorted({(int(b), int(h)) for b, h in zip(trusted["b_mm"], trusted["h_mm"])})
        lengths = sorted({round(float(x), 3) for x in found["Length_m"].dropna()})
        claim_size = tuple(sorted([int(row.Existing_b_mm), int(row.Existing_h_mm)]))
        # The report gives the length with 2 decimals, so the model is rounded the same way.
        size_status = "Not in model" if found.empty else status(sizes, claim_size)
        length_status = "Not in model" if found.empty else status(
            [round(x, 2) for x in lengths], round(float(row.Length_m), 2))
        marks.append({
            "Mark": row.Mark,
            "Columns_in_model": int(len(found)),
            "Report_size_mm": list(claim_size),
            "Model_sizes_mm": [list(size) for size in sizes],
            "Size_status": size_status,
            "Report_length_m": float(row.Length_m),
            "Model_lengths_m": lengths,
            "Length_status": length_status,
        })

    def marks_with(key, value):
        return [m["Mark"] for m in marks if m[key] == value]

    return {
        "claim": "Structural report 26-08-D-STR, Table 6: size and length of the existing columns",
        "summary": {
            "marks_in_report": len(marks),
            "size_match": len(marks_with("Size_status", "Match")),
            "size_mismatch": marks_with("Size_status", "Mismatch"),
            "size_partly": marks_with("Size_status", "Partly"),
            "size_cannot_check": marks_with("Size_status", "Cannot check"),
            "length_match": len(marks_with("Length_status", "Match")),
            "length_mismatch": marks_with("Length_status", "Mismatch"),
            "length_partly": marks_with("Length_status", "Partly"),
            "length_cannot_check": marks_with("Length_status", "Cannot check"),
            "report_marks_not_in_model": marks_with("Size_status", "Not in model"),
            "model_marks_not_in_report": sorted(
                set(existing["Mark"].astype(str)) - set(table6["Mark"])),
            "columns_with_unreliable_geometry": int((~existing["Geometry_ok"]).sum()),
        },
        "marks": marks,
    }


# ------------------------------------------- step 2: proposed sections (as A3)

def proposed_members(all_columns, table6):
    """Physical columns with their proposed section (A3 Step 2).

    Retained RC columns use the proposed section and rebars after jacketing from
    Table 6 (original + jacket as one section). Jacket objects are not counted as
    columns. Glulam columns use the IFC profile. Missing values get the DEMO
    fallbacks of A3 and are flagged.
    """
    tab = table6.rename(columns={"Length_m": "Report_Length_m"})
    frame = all_columns[all_columns["Kind"] != "jacket_object_not_column"].copy()
    frame = frame.merge(tab, on="Mark", how="left", validate="many_to_one")
    frame["Length_m"] = pd.to_numeric(frame["Length_m"], errors="coerce")
    frame["Report_Length_m"] = pd.to_numeric(frame["Report_Length_m"], errors="coerce")
    rc = frame["Kind"].eq("retained_RC")
    # Report length is used only for retained RC columns without an IFC length.
    frame.loc[rc, "Length_m"] = frame.loc[rc, "Length_m"].fillna(frame.loc[rc, "Report_Length_m"])
    frame["b_mm"] = np.where(rc, frame["Proposed_b_mm"], frame["IFC_b_mm"])
    frame["h_mm"] = np.where(rc, frame["Proposed_h_mm"], frame["IFC_h_mm"])
    frame["Rebars"] = np.where(rc, frame["Proposed_Rebars"], "")
    frame["As_mm2"] = frame["Rebars"].map(steel_area)
    frame["Area_mm2"] = frame["b_mm"] * frame["h_mm"]
    frame["Data_quality"] = np.where(
        (frame["Area_mm2"] > 0) & np.isfinite(frame["Area_mm2"]), "section_present", "MISSING_SECTION")
    frame["Length_quality"] = np.where(
        frame["Length_m"].notna() & (frame["Length_m"] > 0), "length_present", "MISSING_LENGTH")
    frame.loc[rc & frame["Proposed_b_mm"].isna(), "Data_quality"] = "NO_REPORT_MATCH"
    # DEMO fallbacks, the same as A3. Never claimed to come from the IFC or the report.
    frame["Demo_assumed_section"] = frame["Area_mm2"].isna() | (frame["Area_mm2"] <= 0)
    frame.loc[frame["Demo_assumed_section"] & frame["b_mm"].isna(), "b_mm"] = 200.0
    frame.loc[frame["Demo_assumed_section"] & frame["h_mm"].isna(), "h_mm"] = 200.0
    frame["Area_mm2"] = frame["b_mm"] * frame["h_mm"]
    frame["Demo_assumed_rebars"] = rc & frame["As_mm2"].isna()
    frame.loc[frame["Demo_assumed_rebars"], "Rebars"] = "4ø16"
    frame.loc[frame["Demo_assumed_rebars"], "As_mm2"] = steel_area("4ø16")
    frame["Demo_assumed_length"] = frame["Length_m"].isna() | (frame["Length_m"] <= 0)
    frame["Length_m"] = frame["Length_m"].mask(frame["Length_m"] <= 0)
    frame["Length_m"] = (frame["Length_m"]
                         .fillna(frame.groupby("Storey")["Length_m"].transform("median"))
                         .fillna(3.5))
    frame["Data_quality"] = np.where(frame["Demo_assumed_section"], "DEMO_DIMENSION_FALLBACK", frame["Data_quality"])
    frame["Length_quality"] = np.where(frame["Demo_assumed_length"], "DEMO_LENGTH_FALLBACK", frame["Length_quality"])
    return frame


# ------------------------------------------------ step 3: DEMO floor regions

def create_synthetic_floor_panels(members, report_actions, floor_loads):
    """One invented rectangular floor region per column storey (A3 Step 3).

    The non-structural build-up is the report value; the region and the other
    loads are DEMO assumptions from demo_floor_loads_DEMO.csv.
    """
    nonstructural = report_value(report_actions, "new_floor_nonstructural")
    rows = []
    ordered = members.groupby("Storey")["Z_m"].median().sort_values().index.tolist()
    top = ordered[-1] if ordered else None
    for storey in ordered:
        s = members[(members["Storey"] == storey) & members["X_m"].notna() & members["Y_m"].notna()]
        if s.empty:
            continue
        xmin, xmax = s["X_m"].min() - 1.0, s["X_m"].max() + 1.0
        ymin, ymax = s["Y_m"].min() - 1.0, s["Y_m"].max() + 1.0
        if xmax - xmin < 4.0:
            xmin -= 2.0
            xmax += 2.0
        if ymax - ymin < 4.0:
            ymin -= 2.0
            ymax += 2.0
        rows.append(dict(
            Panel_ID=f"DEMO_{storey}", Support_storey=storey,
            X_min_m=round(xmin, 3), X_max_m=round(xmax, 3),
            Y_min_m=round(ymin, 3), Y_max_m=round(ymax, 3),
            Nonstructural_Gk_kN_m2=nonstructural,
            Structural_Gk_kN_m2=floor_loads["structural_Gk"],
            Imposed_Qk_kN_m2=floor_loads["imposed_Qk"],
            Snow_Sk_kN_m2=floor_loads["snow_on_top_storey_Sk"] if storey == top else 0.0,
        ))
    return pd.DataFrame(rows)


def allocate_panels(members, panels, samples_per_axis=25):
    """Give each floor region to the nearest column on its storey (A3 Step 4)."""
    loads = members[["GlobalId", "Storey"]].copy()
    for key in ["Panel_Gk_kN", "Panel_Qk_kN", "Panel_Sk_kN"]:
        loads[key] = 0.0
    for p in panels.itertuples(index=False):
        eligible = members[(members["Storey"] == p.Support_storey)
                           & members["X_m"].notna() & members["Y_m"].notna()]
        if eligible.empty:
            raise ValueError(f"No columns on panel support storey {p.Support_storey} ({p.Panel_ID})")
        area = (p.X_max_m - p.X_min_m) * (p.Y_max_m - p.Y_min_m)
        xs = p.X_min_m + (np.arange(samples_per_axis) + .5) / samples_per_axis * (p.X_max_m - p.X_min_m)
        ys = p.Y_min_m + (np.arange(samples_per_axis) + .5) / samples_per_axis * (p.Y_max_m - p.Y_min_m)
        xx, yy = np.meshgrid(xs, ys)
        points = np.c_[xx.ravel(), yy.ravel()]
        centers = eligible[["X_m", "Y_m"]].to_numpy()
        closest = []
        for block in np.array_split(points, max(1, int(math.ceil(len(points) / 250)))):
            distances = ((block[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2)
            closest.extend(np.argmin(distances, axis=1).tolist())
        counts = np.bincount(closest, minlength=len(eligible))
        g = float(p.Nonstructural_Gk_kN_m2) + float(p.Structural_Gk_kN_m2)
        for j, count in enumerate(counts):
            if not count:
                continue
            gid = eligible.iloc[j]["GlobalId"]
            share = count / len(closest) * area
            ix = loads.index[loads["GlobalId"] == gid][0]
            loads.at[ix, "Panel_Gk_kN"] += share * g
            loads.at[ix, "Panel_Qk_kN"] += share * float(p.Imposed_Qk_kN_m2)
            loads.at[ix, "Panel_Sk_kN"] += share * float(p.Snow_Sk_kN_m2)
    return loads


def carry_down(members, local, a):
    """Add self-weight and pass loads to the nearest column one storey below (A3 Step 4)."""
    d = members.merge(local.drop(columns="Storey"), on="GlobalId", validate="one_to_one")
    density = np.where(d["Kind"].eq("retained_RC"),
                       float(a["concrete_density_kN_m3"]), float(a["timber_density_kN_m3"]))
    d["Column_selfweight_Gk_kN"] = (pd.to_numeric(d["Area_mm2"], errors="coerce") / 1e6
                                    * pd.to_numeric(d["Length_m"], errors="coerce") * density)
    d["Selfweight_status"] = np.where(d["Column_selfweight_Gk_kN"].notna(), "ESTIMATED", "MISSING_SECTION_OR_LENGTH")
    d["Local_Gk_kN"] = d["Panel_Gk_kN"] + d["Column_selfweight_Gk_kN"]
    d["Local_Qk_kN"] = d["Panel_Qk_kN"]
    d["Local_Sk_kN"] = d["Panel_Sk_kN"]
    for typ in ("G", "Q", "S"):
        d[f"Cumulative_{typ}k_kN"] = d[f"Local_{typ}k_kN"].fillna(0)
    names = d.groupby("Storey")["Z_m"].median().sort_values(ascending=False).index.tolist()
    unresolved = 0
    for i in range(len(names) - 1):
        upper = d[(d["Storey"] == names[i]) & d["X_m"].notna() & d["Y_m"].notna()]
        lower = d[(d["Storey"] == names[i + 1]) & d["X_m"].notna() & d["Y_m"].notna()]
        if lower.empty:
            continue
        lower_xy = lower[["X_m", "Y_m"]].to_numpy()
        for row in upper.itertuples():
            dist = np.linalg.norm(lower_xy - np.array([row.X_m, row.Y_m]), axis=1)
            j = int(np.argmin(dist))
            if dist[j] > float(a["transfer_max_horizontal_m"]):
                unresolved += 1
                continue
            target = lower.index[j]
            for typ in ("G", "Q", "S"):
                d.at[target, f"Cumulative_{typ}k_kN"] += d.at[row.Index, f"Cumulative_{typ}k_kN"]
    d["Unresolved_transfer_count"] = unresolved
    return d


# ------------------------------------------- steps 4 to 6: utilization (as A3)

def calculate_utilization(members, has_panels, a):
    """Axial resistance, DEMO design load and utilization for every physical column (A3 Step 5)."""
    d = members.copy()
    rc = d["Kind"].eq("retained_RC")
    timber = d["Kind"].eq("new_timber")
    d["N_resistance_axial_estimate_kN"] = np.nan
    d["N_Ed_axial_estimate_kN"] = np.nan
    d["Utilization_ratio"] = np.nan
    d["Assessment_status"] = DEMO_STATUS
    d["Missing_data"] = ""

    missing_rc = [k for k in ("fck_existing_MPa", "fck_jacket_MPa", "fyk_existing_MPa", "fyk_jacket_MPa")
                  if a.get(k, "") == ""]
    missing_timber = a.get("glulam_fc0k_MPa", "") == ""

    if not missing_rc:
        # The weaker of the old and the jacket concrete and steel governs.
        fcd = float(a["alpha_cc"]) * min(float(a["fck_existing_MPa"]), float(a["fck_jacket_MPa"])) / float(a["gamma_c"])
        fyd = min(float(a["fyk_existing_MPa"]), float(a["fyk_jacket_MPa"])) / float(a["gamma_s"])
        ok = rc & d["Area_mm2"].gt(0) & d["As_mm2"].ge(0)
        d.loc[ok, "N_resistance_axial_estimate_kN"] = (
            fcd * (d.loc[ok, "Area_mm2"] - d.loc[ok, "As_mm2"]) + fyd * d.loc[ok, "As_mm2"]) / 1000
    if not missing_timber:
        ok = timber & d["Area_mm2"].gt(0)
        d.loc[ok, "N_resistance_axial_estimate_kN"] = (
            d.loc[ok, "Area_mm2"] * float(a["glulam_fc0k_MPa"])
            * float(a["kmod_timber"]) / float(a["gamma_M_timber"]) / 1000)

    for idx, row in d.iterrows():
        missing = []
        if not has_panels:
            missing.append("floor loading regions / load paths")
        if pd.isna(row["Area_mm2"]) or row["Area_mm2"] <= 0:
            missing.append("proposed section dimensions")
        if pd.isna(row["Length_m"]) or row["Length_m"] <= 0:
            missing.append("column length")
        if row["Kind"] == "retained_RC":
            if pd.isna(row["As_mm2"]):
                missing.append("proposed reinforcement")
            if missing_rc:
                missing.append("RC material strengths: " + ", ".join(missing_rc))
        elif row["Kind"] == "new_timber":
            if missing_timber:
                missing.append("glulam compression strength")
        else:
            missing.append("unclassified physical-column type")
        if row["Selfweight_status"] != "ESTIMATED":
            missing.append("self-weight inputs")
        if row["Unresolved_transfer_count"] > 0:
            missing.append("unresolved vertical load path")
        if missing:
            d.at[idx, "Assessment_status"] = "DEMO DATA MISSING"
            d.at[idx, "Missing_data"] = "; ".join(missing)
            continue
        g, q, s = (row[f"Cumulative_{x}k_kN"] for x in ("G", "Q", "S"))
        capacity = row["N_resistance_axial_estimate_kN"]
        if not all(np.isfinite([g, q, s, capacity])) or capacity <= 0:
            d.at[idx, "Missing_data"] = "design actions or axial resistance"
            continue
        # DEMONSTRATION combination only, NOT the report's nine combinations.
        ed = max(float(a["gamma_G"]) * g + float(a["gamma_Q"]) * q
                 + float(a["gamma_S"]) * float(a["psi0_snow"]) * s,
                 float(a["gamma_G"]) * g + float(a["gamma_S"]) * s)
        d.at[idx, "N_Ed_axial_estimate_kN"] = ed
        d.at[idx, "Utilization_ratio"] = ed / capacity
        d.at[idx, "Missing_data"] = ("Full design verification: governing report load combinations, "
                                     "bending, stability, composite details")
    return d


# ---------------------------------------------------------------- the result

def clean(value):
    """Turn numpy and NaN values into plain JSON values."""
    if isinstance(value, (np.bool_, bool)):
        return bool(value)
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, (float, np.floating)):
        return None if not np.isfinite(value) else round(float(value), 4)
    return value


RESULT_COLUMNS = ["GlobalId", "Mark", "Storey", "Kind", "b_mm", "h_mm", "Length_m", "Rebars", "As_mm2",
                  "Cumulative_Gk_kN", "Cumulative_Qk_kN", "Cumulative_Sk_kN",
                  "N_Ed_axial_estimate_kN", "N_resistance_axial_estimate_kN", "Utilization_ratio",
                  "Assessment_status", "Demo_assumed_section", "Demo_assumed_rebars",
                  "Demo_assumed_length", "Missing_data"]


def capacity_summary(result, assumptions, floor_loads, report_actions):
    ratios = result["Utilization_ratio"]
    above = result[ratios > 1.0]
    return {
        "mode": DEMO_STATUS,
        "limitation": DEMO_LIMITATION,
        "method": "RC: N_Rd = fcd*(Ac - As) + fyd*As on the proposed (jacketed) section from Table 6. "
                  "Glulam: N_Rd = A*fc0k*kmod/gamma_M. N_Ed from one DEMO ULS combination.",
        "physical_columns": int(len(result)),
        "by_kind": {k: int(v) for k, v in result["Kind"].value_counts().items()},
        "calculated": int(ratios.notna().sum()),
        "status_count": {k: int(v) for k, v in result["Assessment_status"].value_counts().items()},
        "demo_ratio_above_1": {k: int(v) for k, v in above["Kind"].value_counts().items()},
        "max_demo_ratio": clean(ratios.max()),
        "columns_with_demo_section": int(result["Demo_assumed_section"].sum()),
        "columns_with_demo_rebars": int(result["Demo_assumed_rebars"].sum()),
        "columns_with_demo_length": int(result["Demo_assumed_length"].sum()),
        "report_values_used": {
            "new_floor_nonstructural_kN_m2": report_value(report_actions, "new_floor_nonstructural"),
        },
        "demo_assumptions_used": {**{k: clean(v) for k, v in assumptions.items()},
                                  **{k: clean(v) for k, v in floor_loads.items()}},
    }


def analyse(model, data_dir=None):
    """Run the claim check and the DEMO capacity check on an opened IFC model."""
    table6, report_actions, assumptions, floor_loads = read_inputs(data_dir or DATA_DIR)
    all_columns = extract_columns(model)
    model_info = {"schema": model.schema, "columns_total": int(len(all_columns))}
    if all_columns.empty:
        return {"model": model_info, "claim_check": None, "capacity_check": None}
    model_info["by_kind"] = {k: int(v) for k, v in all_columns["Kind"].value_counts().items()}

    members = proposed_members(all_columns, table6)
    panels = create_synthetic_floor_panels(members, report_actions, floor_loads)
    local = allocate_panels(members, panels)
    loaded = carry_down(members, local, assumptions)
    result = calculate_utilization(loaded, not panels.empty, assumptions)

    columns = [{key: clean(value) for key, value in row.items()}
               for row in result[RESULT_COLUMNS].to_dict(orient="records")]
    summary = capacity_summary(result, assumptions, floor_loads, report_actions)
    summary["columns"] = columns
    return {
        "model": model_info,
        "claim_check": check_claims(all_columns, table6),
        "capacity_check": summary,
    }
