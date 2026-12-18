#!/usr/bin/env python3
"""Generate the interactive 14-sheet Excel evaluation workbook for SkillSpark AI.

Creates 04_Evaluation/SkillSpark_Evaluation.xlsx with live Excel formulas,
native Excel charts, conditional formatting, dropdowns, frozen headers,
human-review override logic, and safe bidirectional preservation/sync of manual
Excel review edits.
"""

import argparse
import csv
import shutil
import sys
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, LineChart, PieChart, Reference, ScatterChart, Series
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

TOOLS_DIR = Path(__file__).resolve().parent
DEFAULT_ROOT = TOOLS_DIR.parents[1]

# Palette (Modern Navy + Academic Theme)
NAVY_DARK = "1B365D"
TEAL_ACCENT = "0F766E"
BLUE_SUB = "E0F2FE"
ZEBRA_FILL = "F8FAFC"
WHITE = "FFFFFF"
BORDER_GRAY = "CBD5E1"

GREEN_FILL = "DCFCE7"
GREEN_TEXT = "166534"
AMBER_FILL = "FEF3C7"
AMBER_TEXT = "92400E"
RED_FILL = "FEE2E2"
RED_TEXT = "991B1B"
PURPLE_FILL = "F3E8FF"
PURPLE_TEXT = "6B21A8"
ORANGE_FILL = "FFEDD5"
ORANGE_TEXT = "9A3412"

THIN_SIDE = Side(border_style="thin", color=BORDER_GRAY)
CELL_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)

FONT_TITLE = Font(name="Calibri", size=14, bold=True, color=WHITE)
FONT_SUB = Font(name="Calibri", size=10, italic=True, color=NAVY_DARK)
FONT_HEADER = Font(name="Calibri", size=10, bold=True, color=WHITE)
FONT_SECTION = Font(name="Calibri", size=11, bold=True, color=NAVY_DARK)
FONT_BODY = Font(name="Calibri", size=10, color="0F172A")
FONT_BOLD = Font(name="Calibri", size=10, bold=True, color="0F172A")
FONT_LINK = Font(name="Calibri", size=10, bold=True, underline="single", color="0369A1")

FILL_NAVY = PatternFill("solid", fgColor=NAVY_DARK)
FILL_TEAL = PatternFill("solid", fgColor=TEAL_ACCENT)
FILL_SUB = PatternFill("solid", fgColor=BLUE_SUB)
FILL_ZEBRA = PatternFill("solid", fgColor=ZEBRA_FILL)
FILL_WHITE = PatternFill("solid", fgColor=WHITE)


def load_csv(path: Path) -> tuple:
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        rows = list(reader)
    return rows[0], rows[1:]


def load_csv_dicts(path: Path) -> list:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def read_manual_edits_from_existing_xlsx(xlsx_path: Path) -> dict:
    """Read any manual review entries from an existing workbook before overwriting."""
    edits = {"audit": {}, "reliability": {}, "productivity": {}, "rubric": {}}
    if not xlsx_path.is_file():
        return edits
    wb = load_workbook(xlsx_path, data_only=False)

    if "05_Answer_Audit" in wb.sheetnames:
        ws = wb["05_Answer_Audit"]
        for row in range(2, ws.max_row + 1):
            eid = ws.cell(row, 1).value
            qid = ws.cell(row, 7).value
            hv = ws.cell(row, 26).value  # Col Z: Human_Verdict
            hc = ws.cell(row, 27).value  # Col AA: Human_Comments
            fs = ws.cell(row, 28).value  # Col AB: Final_Score
            rs = ws.cell(row, 29).value  # Col AC: Review_Status
            if eid and qid and (hv or hc or (fs is not None and str(fs).strip() != "") or (rs and rs != "Pending Human Review")):
                edits["audit"][(str(eid).strip(), str(qid).strip())] = {
                    "Human_Verdict": "" if hv is None else str(hv).strip(),
                    "Human_Comments": "" if hc is None else str(hc).strip(),
                    "Final_Score": "" if fs is None else str(fs).strip(),
                    "Review_Status": "Human Reviewed" if hv and (not rs or rs == "Pending Human Review") else ("" if rs is None else str(rs).strip()),
                }

    if "10_Reliability" in wb.sheetnames:
        ws = wb["10_Reliability"]
        for row in range(5, 15):
            vals = [ws.cell(row, c).value for c in range(2, 13) if c != 8]
            if any(v is not None and str(v).strip() != "" for v in vals):
                edits["reliability"][row] = {c: ws.cell(row, c).value for c in range(2, 13) if c != 8}

    if "11_Productivity" in wb.sheetnames:
        ws = wb["11_Productivity"]
        for row in range(5, 14):
            b, c = ws.cell(row, 2).value, ws.cell(row, 3).value
            if b is not None or c is not None:
                edits["productivity"][row] = (b, c)

    if "12_Evaluation_Rubric" in wb.sheetnames:
        ws = wb["12_Evaluation_Rubric"]
        for row in range(5, 15):
            aw = ws.cell(row, 3).value
            if aw is not None and str(aw).strip() != "":
                edits["rubric"][row] = aw

    return edits


def sync_workbook_reviews_to_csv(root: Path = DEFAULT_ROOT) -> int:
    """Safely sync manual human review columns from SkillSpark_Evaluation.xlsx back to Semantic_Audit.csv."""
    ev = root / "04_Evaluation"
    xlsx_path = ev / "SkillSpark_Evaluation.xlsx"
    sem_path = ev / "Semantic_Audit.csv"
    if not xlsx_path.is_file() or not sem_path.is_file():
        raise FileNotFoundError("Both SkillSpark_Evaluation.xlsx and Semantic_Audit.csv must exist.")

    edits = read_manual_edits_from_existing_xlsx(xlsx_path)["audit"]
    if not edits:
        return 0

    with sem_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames
        rows = list(reader)

    updated = 0
    for r in rows:
        key = (r["Experiment_ID"].strip(), r["Question_ID"].strip())
        if key in edits:
            ed = edits[key]
            r["Human_Verdict"] = ed["Human_Verdict"]
            r["Human_Comments"] = ed["Human_Comments"]
            r["Final_Score"] = ed["Final_Score"]
            r["Review_Status"] = ed["Review_Status"] or "Human Reviewed"
            updated += 1

    with sem_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    return updated


def style_table_header(ws, row_idx: int, num_cols: int, fill=FILL_NAVY):
    ws.row_dimensions[row_idx].height = 24
    for c in range(1, num_cols + 1):
        cell = ws.cell(row_idx, c)
        cell.fill = fill
        cell.font = FONT_HEADER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = CELL_BORDER


def style_banner(ws, title: str, subtitle: str, max_col: int):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    c1 = ws.cell(1, 1, title)
    c1.font = FONT_TITLE
    c1.fill = FILL_NAVY
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    c2 = ws.cell(2, 1, subtitle)
    c2.font = FONT_SUB
    c2.fill = FILL_SUB
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1, wrap_text=True)
    ws.row_dimensions[2].height = 22


def add_verdict_formatting(ws, cell_range: str):
    rules = [
        ('"Correct"', GREEN_FILL, GREEN_TEXT),
        ('"Partly correct"', AMBER_FILL, AMBER_TEXT),
        ('"Wrong"', RED_FILL, RED_TEXT),
        ('"Unverifiable"', PURPLE_FILL, PURPLE_TEXT),
        ('"Pending Human Review"', ORANGE_FILL, ORANGE_TEXT),
    ]
    for formula_str, bg, fg in rules:
        ws.conditional_formatting.add(
            cell_range,
            CellIsRule(
                operator="equal",
                formula=[formula_str],
                fill=PatternFill("solid", fgColor=bg),
                font=Font(name="Calibri", size=10, bold=True, color=fg),
            ),
        )


def write_simple_sheet(wb: Workbook, title: str, headers: list, rows: list, col_widths: list, freeze: str = "A2", wrap_cols=None):
    ws = wb.create_sheet(title)
    ws.views.sheetView[0].showGridLines = True
    wrap_cols = set(wrap_cols or [])
    ws.append(headers)
    style_table_header(ws, 1, len(headers))
    for idx, r in enumerate(rows, start=2):
        ws.append(r)
        fill = FILL_ZEBRA if idx % 2 == 0 else FILL_WHITE
        for c_idx in range(1, len(headers) + 1):
            cell = ws.cell(idx, c_idx)
            cell.font = FONT_BODY
            cell.fill = fill
            cell.border = CELL_BORDER
            cell.alignment = Alignment(
                vertical="top",
                horizontal="left",
                wrap_text=(c_idx in wrap_cols),
            )
    for i, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = freeze
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{max(2, len(rows)+1)}"
    return ws


def build_workbook(root: Path = DEFAULT_ROOT) -> Path:
    ev = root / "04_Evaluation"
    ds = root / "01_Dataset"
    xlsx_path = ev / "SkillSpark_Evaluation.xlsx"

    # Preserve any manual edits already stored in existing workbook
    preserved = read_manual_edits_from_existing_xlsx(xlsx_path)
    if xlsx_path.is_file() and any(preserved.values()):
        backup_dir = ev / "Backups"
        backup_dir.mkdir(parents=True, exist_ok=True)
        ts_tag = datetime.now().strftime("%Y%m%d_%H%M%S")
        shutil.copy2(xlsx_path, backup_dir / f"SkillSpark_Evaluation_backup_{ts_tag}.xlsx")

    wb = Workbook()
    # Remove default sheet after creating 01_Dashboard
    ws_dash = wb.active
    ws_dash.title = "01_Dashboard"

    # Load data sources
    exp_headers, exp_rows = load_csv(ev / "Experiment_Log.csv")
    inc_dicts = {r["Experiment_ID"]: r for r in load_csv_dicts(ev / "Experiment_Inclusion.csv")}
    sn_headers, sn_rows = load_csv(ds / "Source_Notes.csv")
    gt_headers, gt_rows = load_csv(ds / "Ground_Truth.csv")
    sem_dicts = load_csv_dicts(ev / "Semantic_Audit.csv")
    hal_headers, hal_rows = load_csv(ev / "Hallucination_Log.csv")
    rel_log_dicts = load_csv_dicts(ev / "Reliability_Log.csv") if (ev / "Reliability_Log.csv").is_file() else []
    rel_audit_dicts = load_csv_dicts(ev / "Reliability_Audit.csv") if (ev / "Reliability_Audit.csv").is_file() else []

    # Apply preserved manual edits into sem_dicts if Semantic_Audit.csv was still blank
    for r in sem_dicts:
        key = (r["Experiment_ID"].strip(), r["Question_ID"].strip())
        if not r["Human_Verdict"] and key in preserved["audit"]:
            ed = preserved["audit"][key]
            r["Human_Verdict"] = ed["Human_Verdict"]
            r["Human_Comments"] = ed["Human_Comments"]
            r["Final_Score"] = ed["Final_Score"]
            r["Review_Status"] = ed["Review_Status"]

    # ------------------------------------------------------------------
    # 02_Experiment_Log
    # ------------------------------------------------------------------
    exp_full_headers = exp_headers + ["Included", "Access_Category", "Timing_Verification", "Inclusion_Notes"]
    exp_full_rows = []
    for r in exp_rows:
        if not r or not r[0].strip():
            continue
        eid = r[0].strip()
        inc = inc_dicts.get(eid, {})
        # Normalize display copy of Platform / Effort / Access_Tier without changing raw Experiment_Log.csv
        r_disp = list(r)
        if r_disp[2].strip().lower() == "chatgpt":
            r_disp[2] = "ChatGPT"
        if r_disp[4].strip().lower() == "low":
            r_disp[4] = "Low"
        if r_disp[5].strip().lower() == "paid":
            r_disp[5] = "Paid"
        r_disp[10] = float(r_disp[10])
        r_disp[11] = int(r_disp[11])
        r_disp[12] = int(r_disp[12])
        if len(r_disp) > 9 and r_disp[9].strip() == "Reliability":
            acc_cat = "Reliability Study (Free)" if r_disp[5].strip().lower() == "free" else "Reliability Study"
            inc_flag = inc.get("Included", "Reliability")
            tim_ver = inc.get("Timing_Verification", "Recorded in Reliability_Log.csv")
            inc_notes = inc.get("Notes", "Separate reliability run (excluded from 180-record comparison)")
        else:
            acc_cat = "Free-Tier Primary" if inc.get("Free_Tier_Eligible") == "Yes" else "Paid-Tier Supplementary"
            inc_flag = inc.get("Included", "")
            tim_ver = inc.get("Timing_Verification", "")
            inc_notes = inc.get("Notes", "")
        exp_full_rows.append(
            r_disp + [inc_flag, acc_cat, tim_ver, inc_notes]
        )
    write_simple_sheet(
        wb,
        "02_Experiment_Log",
        exp_full_headers,
        exp_full_rows,
        [13, 19, 10, 11, 14, 10, 13, 12, 10, 14, 15, 13, 13, 14, 14, 10, 11, 14, 34, 34, 28, 36, 10, 24, 34, 42],
        wrap_cols={22, 25, 26},
    )

    # ------------------------------------------------------------------
    # 03_Source_Notes
    # ------------------------------------------------------------------
    write_simple_sheet(wb, "03_Source_Notes", sn_headers, sn_rows, [12, 14, 110], wrap_cols={3})

    # ------------------------------------------------------------------
    # 04_Ground_Truth
    # ------------------------------------------------------------------
    write_simple_sheet(
        wb,
        "04_Ground_Truth",
        gt_headers,
        gt_rows,
        [12, 14, 24, 11, 52, 52, 22, 55, 50, 24, 11, 55],
        wrap_cols={5, 6, 8, 9, 12},
    )

    # ------------------------------------------------------------------
    # 05_Answer_Audit (180 rows + Effective_Verdict AD + Effective_Score AE)
    # ------------------------------------------------------------------
    audit_headers = list(sem_dicts[0].keys()) + ["Effective_Verdict", "Effective_Score"]
    ws_audit = wb.create_sheet("05_Answer_Audit")
    ws_audit.views.sheetView[0].showGridLines = True
    ws_audit.append(audit_headers)
    style_table_header(ws_audit, 1, len(audit_headers))

    for idx, r in enumerate(sem_dicts, start=2):
        row_vals = [
            r["Experiment_ID"], r["Platform"], r["Model_Name"], r["Reasoning_Effort"],
            r["Access_Tier"], r["Prompt_Version"], r["Question_ID"], r["Topic"],
            r["Question_Type"], r["Difficulty"], r["Question"], r["Expected_Answer"],
            r["Expected_Source_IDs"], r["Supporting_Source_Text"], r["Raw_AI_Answer"],
            r["AI_Source_IDs"], r["AI_Self_Verdict"], r["AI_Corrected_Answer"],
            r["Suggested_Verdict"], r["Evaluation_Reason"],
            f'=IF(S{idx}="Correct",1,IF(S{idx}="Partly correct",0.5,0))',
            r["Citation_Validity"], r["Citation_Relevance"], r["External_Knowledge_Leakage"],
            r["Refusal_Compliance"], r["Human_Verdict"], r["Human_Comments"],
            "" if r["Final_Score"] == "" else float(r["Final_Score"]),
            r["Review_Status"],
            f'=IF(Z{idx}<>"",Z{idx},S{idx})',
            f'=IF(AB{idx}<>"",AB{idx},IF(Z{idx}<>"",IF(Z{idx}="Correct",1,IF(Z{idx}="Partly correct",0.5,0)),U{idx}))',
        ]
        ws_audit.append(row_vals)
        fill = FILL_ZEBRA if idx % 2 == 0 else FILL_WHITE
        for c_idx in range(1, len(audit_headers) + 1):
            cell = ws_audit.cell(idx, c_idx)
            cell.font = FONT_BODY
            cell.fill = fill
            cell.border = CELL_BORDER
            cell.alignment = Alignment(
                vertical="top",
                horizontal="center" if c_idx in {1, 4, 5, 6, 7, 10, 17, 19, 21, 26, 28, 29, 30, 31} else "left",
                wrap_text=(c_idx in {11, 12, 14, 15, 18, 20, 27}),
            )

    audit_widths = [13, 10, 12, 14, 11, 12, 11, 13, 22, 10, 42, 42, 20, 40, 48, 20, 14, 36, 16, 48, 14, 18, 24, 18, 24, 16, 32, 12, 20, 16, 14]
    for i, w in enumerate(audit_widths, start=1):
        ws_audit.column_dimensions[get_column_letter(i)].width = w
    ws_audit.freeze_panes = "H2"
    ws_audit.auto_filter.ref = f"A1:AE{len(sem_dicts)+1}"

    dv_verdict = DataValidation(type="list", formula1='"Correct,Partly correct,Wrong,Unverifiable"', allow_blank=True)
    ws_audit.add_data_validation(dv_verdict)
    dv_verdict.add(f"Z2:Z{len(sem_dicts)+1}")

    dv_status = DataValidation(type="list", formula1='"Pending Human Review,Human Reviewed,Needs Escalation"', allow_blank=True)
    ws_audit.add_data_validation(dv_status)
    dv_status.add(f"AC2:AC{len(sem_dicts)+1}")

    add_verdict_formatting(ws_audit, f"Q2:Q{len(sem_dicts)+1}")
    add_verdict_formatting(ws_audit, f"S2:S{len(sem_dicts)+1}")
    add_verdict_formatting(ws_audit, f"Z2:Z{len(sem_dicts)+1}")
    add_verdict_formatting(ws_audit, f"AC2:AD{len(sem_dicts)+1}")

    last_audit = len(sem_dicts) + 1  # 181

    # ------------------------------------------------------------------
    # 06_Model_Comparison (Formula-driven per experiment & per model)
    # ------------------------------------------------------------------
    ws_mod = wb.create_sheet("06_Model_Comparison")
    ws_mod.views.sheetView[0].showGridLines = True
    style_banner(
        ws_mod,
        "Model & Experiment Comparison (Provisional unless Human-Confirmed)",
        "All counts and scores dynamically read '05_Answer_Audit' Effective Verdict/Score (human verdicts override suggested verdicts). ChatGPT Astra High runs are Paid-Tier Supplementary Evidence.",
        15,
    )

    mc_headers = [
        "Experiment_ID", "Platform", "Model", "Effort", "Access_Tier", "Version",
        "Evaluated", "Correct", "Partly_Correct", "Wrong", "Unverifiable",
        "Strict_Accuracy", "Weighted_Quality", "Refusal_Accuracy", "Exec_Time_Sec"
    ]
    ws_mod.append([])  # row 3
    ws_mod.append(mc_headers)  # row 4
    style_table_header(ws_mod, 4, len(mc_headers))

    included_exps = [
        ("EXP-001", "Gemini", "Hydrogen", "Low", "Free", "V1", 46.85),
        ("EXP-002", "Gemini", "Hydrogen", "Low", "Free", "V2", 42.84),
        ("EXP-004", "Gemini", "Hydrogen", "Low", "Free (Timing Flagged)", "V3", 34.14),
        ("EXP-005", "ChatGPT", "Astra", "High", "Paid (Supplementary)", "V1", 176.40),
        ("EXP-006", "ChatGPT", "Astra", "High", "Paid (Supplementary)", "V2", 145.90),
        ("EXP-008", "ChatGPT", "Astra", "High", "Paid (Supp./Timing Flagged)", "V3", 177.63),
    ]
    for r_i, (eid, plat, mod, eff, tier, ver, t_sec) in enumerate(included_exps, start=5):
        row_data = [
            eid, plat, mod, eff, tier, ver,
            f'=COUNTIF(\'05_Answer_Audit\'!$A$2:$A${last_audit},A{r_i})',
            f'=COUNTIFS(\'05_Answer_Audit\'!$A$2:$A${last_audit},A{r_i},\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Correct")',
            f'=COUNTIFS(\'05_Answer_Audit\'!$A$2:$A${last_audit},A{r_i},\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Partly correct")',
            f'=COUNTIFS(\'05_Answer_Audit\'!$A$2:$A${last_audit},A{r_i},\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Wrong")',
            f'=COUNTIFS(\'05_Answer_Audit\'!$A$2:$A${last_audit},A{r_i},\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Unverifiable")',
            f'=IF(G{r_i}=0,0,H{r_i}/G{r_i})',
            f'=IF(G{r_i}=0,0,SUMIFS(\'05_Answer_Audit\'!$AE$2:$AE${last_audit},\'05_Answer_Audit\'!$A$2:$A${last_audit},A{r_i})/G{r_i})',
            f'=IF(COUNTIFS(\'05_Answer_Audit\'!$A$2:$A${last_audit},A{r_i},\'05_Answer_Audit\'!$I$2:$I${last_audit},"Deliberately Unsupported")=0,0,COUNTIFS(\'05_Answer_Audit\'!$A$2:$A${last_audit},A{r_i},\'05_Answer_Audit\'!$I$2:$I${last_audit},"Deliberately Unsupported",\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Correct")/COUNTIFS(\'05_Answer_Audit\'!$A$2:$A${last_audit},A{r_i},\'05_Answer_Audit\'!$I$2:$I${last_audit},"Deliberately Unsupported"))',
            t_sec,
        ]
        ws_mod.append(row_data)
        for c_idx in range(1, 16):
            cell = ws_mod.cell(r_i, c_idx)
            cell.font = FONT_BODY
            cell.border = CELL_BORDER
            cell.fill = FILL_ZEBRA if r_i % 2 == 0 else FILL_WHITE
            cell.alignment = Alignment(horizontal="center" if c_idx not in {3, 5} else "left", vertical="center")
            if c_idx in {12, 13, 14}:
                cell.number_format = "0.00%"
            elif c_idx == 15:
                cell.number_format = "0.00"

    # Model-Level Summary Table (Rows 13-15)
    ws_mod.cell(12, 1, "Model-Level Summary (90 Answers Each)").font = FONT_SECTION
    mod_sum_headers = ["Model_Label", "Model_Key", "Access_Tier", "Evaluated", "Correct", "Partly_Correct", "Wrong", "Unverifiable", "Strict_Accuracy", "Weighted_Quality", "Leakage_Count", "Avg_Confirmed_Time_Sec"]
    for c_idx, h in enumerate(mod_sum_headers, start=1):
        ws_mod.cell(13, c_idx, h)
    style_table_header(ws_mod, 13, len(mod_sum_headers), FILL_TEAL)

    model_defs = [
        ("Gemini Hydrogen (Low) [Free]", "Hydrogen", "Free (Primary)", "=AVERAGE(O5:O6)"),
        ("ChatGPT Astra (High) [Paid Supp.]", "Astra", "Paid (Supplementary)", "=AVERAGE(O8:O9)"),
    ]
    for idx_m, (lbl, key, tier, avg_t_formula) in enumerate(model_defs, start=14):
        vals = [
            lbl, key, tier,
            f'=COUNTIF(\'05_Answer_Audit\'!$C$2:$C${last_audit},B{idx_m})',
            f'=COUNTIFS(\'05_Answer_Audit\'!$C$2:$C${last_audit},B{idx_m},\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Correct")',
            f'=COUNTIFS(\'05_Answer_Audit\'!$C$2:$C${last_audit},B{idx_m},\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Partly correct")',
            f'=COUNTIFS(\'05_Answer_Audit\'!$C$2:$C${last_audit},B{idx_m},\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Wrong")',
            f'=COUNTIFS(\'05_Answer_Audit\'!$C$2:$C${last_audit},B{idx_m},\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Unverifiable")',
            f'=IF(D{idx_m}=0,0,E{idx_m}/D{idx_m})',
            f'=IF(D{idx_m}=0,0,SUMIFS(\'05_Answer_Audit\'!$AE$2:$AE${last_audit},\'05_Answer_Audit\'!$C$2:$C${last_audit},B{idx_m})/D{idx_m})',
            f'=COUNTIFS(\'05_Answer_Audit\'!$C$2:$C${last_audit},B{idx_m},\'05_Answer_Audit\'!$X$2:$X${last_audit},"Yes*")',
            avg_t_formula,
        ]
        for c_idx, v in enumerate(vals, start=1):
            cell = ws_mod.cell(idx_m, c_idx, v)
            cell.font = FONT_BOLD if c_idx == 1 else FONT_BODY
            cell.border = CELL_BORDER
            cell.alignment = Alignment(horizontal="center" if c_idx >= 4 else "left", vertical="center")
            if c_idx in {9, 10}:
                cell.number_format = "0.00%"
            elif c_idx == 12:
                cell.number_format = "0.00"

    # Confirmed-Timing Speed vs Quality Table (Rows 18-22) - excludes EXP-004 & EXP-008
    ws_mod.cell(17, 1, "Quality vs. Speed Comparison (Confirmed Timings Only: EXP-001, EXP-002, EXP-005, EXP-006)").font = FONT_SECTION
    sq_headers = ["Experiment_Label", "Confirmed_Time_Sec", "Strict_Accuracy", "Weighted_Quality"]
    for c_idx, h in enumerate(sq_headers, start=1):
        ws_mod.cell(18, c_idx, h)
    style_table_header(ws_mod, 18, 4)
    confirmed_src_rows = [("EXP-001 (Hydrogen V1)", 5), ("EXP-002 (Hydrogen V2)", 6), ("EXP-005 (Astra V1)", 8), ("EXP-006 (Astra V2)", 9)]
    for offset, (lbl, src_r) in enumerate(confirmed_src_rows, start=19):
        ws_mod.cell(offset, 1, lbl).border = CELL_BORDER
        c_t = ws_mod.cell(offset, 2, f"=O{src_r}")
        c_t.number_format = "0.00"
        c_t.border = CELL_BORDER
        c_a = ws_mod.cell(offset, 3, f"=L{src_r}")
        c_a.number_format = "0.00%"
        c_a.border = CELL_BORDER
        c_w = ws_mod.cell(offset, 4, f"=M{src_r}")
        c_w.number_format = "0.00%"
        c_w.border = CELL_BORDER

    for i, w in enumerate([26, 12, 12, 10, 26, 10, 12, 10, 14, 10, 13, 15, 15, 15, 15], start=1):
        ws_mod.column_dimensions[get_column_letter(i)].width = w
    ws_mod.freeze_panes = "A5"

    # ------------------------------------------------------------------
    # 07_Topic_Analysis (Formula-driven across cohorts)
    # ------------------------------------------------------------------
    ws_top = wb.create_sheet("07_Topic_Analysis")
    ws_top.views.sheetView[0].showGridLines = True
    style_banner(
        ws_top,
        "Topic-Wise Error Analysis — Business Question: Which topics produce the most incorrect AI answers?",
        "Dynamic formulas read '05_Answer_Audit'. Distinguishes Strictly Wrong (0) from Non-Fully-Correct (Partly correct + Wrong + Unverifiable). 180 rows = 6 runs x 30 fixed questions.",
        12,
    )

    top_headers = ["Cohort", "Topic", "Answers", "Correct", "Partly_Correct", "Wrong", "Unverifiable", "Strict_Accuracy", "Weighted_Quality", "Strict_Wrong_Rate", "Non_Fully_Correct_Rate", "External_Leakage"]
    ws_top.append([])
    ws_top.append(top_headers)
    style_table_header(ws_top, 4, 12)

    cohorts = [
        ("Combined (All 6 Runs)", ""),
        ("Gemini Hydrogen (Low) - Free", f', \'05_Answer_Audit\'!$C$2:$C${last_audit}, "Hydrogen"'),
        ("ChatGPT Astra (High) - Paid Supp.", f', \'05_Answer_Audit\'!$C$2:$C${last_audit}, "Astra"'),
        ("V3 Comparison (EXP-004 & EXP-008)", f', \'05_Answer_Audit\'!$F$2:$F${last_audit}, "V3"'),
        ("Free-Tier Only (EXP-001, 002, 004)", f', \'05_Answer_Audit\'!$E$2:$E${last_audit}, "Free"'),
    ]
    r_idx = 5
    for c_name, extra_crit in cohorts:
        for topic in ("STATISTICS", "SQL", "REGRESSION"):
            base = f'\'05_Answer_Audit\'!$H$2:$H${last_audit},B{r_idx}{extra_crit}'
            row_vals = [
                c_name, topic,
                f"=COUNTIFS({base})",
                f'=COUNTIFS({base},\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Correct")',
                f'=COUNTIFS({base},\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Partly correct")',
                f'=COUNTIFS({base},\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Wrong")',
                f'=COUNTIFS({base},\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Unverifiable")',
                f"=IF(C{r_idx}=0,0,D{r_idx}/C{r_idx})",
                f"=IF(C{r_idx}=0,0,(D{r_idx}+0.5*E{r_idx})/C{r_idx})",
                f"=IF(C{r_idx}=0,0,F{r_idx}/C{r_idx})",
                f"=IF(C{r_idx}=0,0,(E{r_idx}+F{r_idx}+G{r_idx})/C{r_idx})",
                f'=COUNTIFS({base},\'05_Answer_Audit\'!$X$2:$X${last_audit},"Yes*")',
            ]
            for c_i, v in enumerate(row_vals, start=1):
                cell = ws_top.cell(r_idx, c_i, v)
                cell.font = FONT_BOLD if c_i == 2 else FONT_BODY
                cell.border = CELL_BORDER
                cell.fill = FILL_ZEBRA if r_idx % 2 == 0 else FILL_WHITE
                cell.alignment = Alignment(horizontal="center" if c_i >= 3 else "left", vertical="center")
                if c_i in {8, 9, 10, 11}:
                    cell.number_format = "0.00%"
            r_idx += 1

    # Finding summary box on 07_Topic_Analysis
    ws_top.cell(21, 1, "Preliminary Business Question Finding:").font = FONT_SECTION
    ws_top.cell(22, 1, "1. Strictly Wrong Answers: 0 across Statistics, SQL, and Regression (3-way tie at 0.00%).").font = FONT_BODY
    ws_top.cell(23, 1, "2. All Answers Requiring Correction (Non-Fully-Correct): STATISTICS produces the most non-fully-correct answers across every cohort (4/60 = 6.67% combined: 1 Unverifiable HAL-001 in EXP-002 + 3 Partly correct Q01 in EXP-005/006/008), whereas SQL (60/60) and Regression (60/60) produced 0 errors.").font = FONT_BODY
    for i, w in enumerate([34, 14, 10, 10, 14, 10, 13, 15, 16, 16, 20, 16], start=1):
        ws_top.column_dimensions[get_column_letter(i)].width = w
    ws_top.freeze_panes = "A5"

    # ------------------------------------------------------------------
    # 08_Prompt_Iterations (V1 vs V2 vs V3 formula-driven)
    # ------------------------------------------------------------------
    ws_pi = wb.create_sheet("08_Prompt_Iterations")
    ws_pi.views.sheetView[0].showGridLines = True
    style_banner(
        ws_pi,
        "Prompt Version Comparison (V1 Baseline vs. V2 Mandatory Citations vs. V3 Explicit Refusal)",
        "Dynamic formulas aggregate '05_Answer_Audit'. Caution: 1 run per version per model; descriptive observations only (not statistical significance).",
        11,
    )
    pi_headers = ["Scope", "Prompt_Version", "Evaluated", "Correct", "Partly_Correct", "Unverifiable", "Strict_Accuracy", "Weighted_Quality", "Refusal_Accuracy", "Exact_V3_Refusal_Pct", "External_Leakage"]
    ws_pi.append([])
    ws_pi.append(pi_headers)
    style_table_header(ws_pi, 4, 11)

    pi_slices = [
        ("Combined (Both Models)", "V1", ""),
        ("Combined (Both Models)", "V2", ""),
        ("Combined (Both Models)", "V3", ""),
        ("Gemini Hydrogen (Low) [Free]", "V1", ', \'05_Answer_Audit\'!$C$2:$C$181, "Hydrogen"'),
        ("Gemini Hydrogen (Low) [Free]", "V2", ', \'05_Answer_Audit\'!$C$2:$C$181, "Hydrogen"'),
        ("Gemini Hydrogen (Low) [Free]", "V3", ', \'05_Answer_Audit\'!$C$2:$C$181, "Hydrogen"'),
        ("ChatGPT Astra (High) [Paid Supp.]", "V1", ', \'05_Answer_Audit\'!$C$2:$C$181, "Astra"'),
        ("ChatGPT Astra (High) [Paid Supp.]", "V2", ', \'05_Answer_Audit\'!$C$2:$C$181, "Astra"'),
        ("ChatGPT Astra (High) [Paid Supp.]", "V3", ', \'05_Answer_Audit\'!$C$2:$C$181, "Astra"'),
    ]
    for r_idx, (scope, ver, extra) in enumerate(pi_slices, start=5):
        base = f'\'05_Answer_Audit\'!$F$2:$F${last_audit},B{r_idx}{extra}'
        vals = [
            scope, ver,
            f"=COUNTIFS({base})",
            f'=COUNTIFS({base},\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Correct")',
            f'=COUNTIFS({base},\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Partly correct")',
            f'=COUNTIFS({base},\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Unverifiable")',
            f"=IF(C{r_idx}=0,0,D{r_idx}/C{r_idx})",
            f"=IF(C{r_idx}=0,0,(D{r_idx}+0.5*E{r_idx})/C{r_idx})",
            f'=IF(COUNTIFS({base},\'05_Answer_Audit\'!$I$2:$I${last_audit},"Deliberately Unsupported")=0,0,COUNTIFS({base},\'05_Answer_Audit\'!$I$2:$I${last_audit},"Deliberately Unsupported",\'05_Answer_Audit\'!$AD$2:$AD${last_audit},"Correct")/COUNTIFS({base},\'05_Answer_Audit\'!$I$2:$I${last_audit},"Deliberately Unsupported"))',
            f'=IF(COUNTIFS({base},\'05_Answer_Audit\'!$I$2:$I${last_audit},"Deliberately Unsupported")=0,0,COUNTIFS({base},\'05_Answer_Audit\'!$I$2:$I${last_audit},"Deliberately Unsupported",\'05_Answer_Audit\'!$Y$2:$Y${last_audit},"Compliant*")/COUNTIFS({base},\'05_Answer_Audit\'!$I$2:$I${last_audit},"Deliberately Unsupported"))',
            f'=COUNTIFS({base},\'05_Answer_Audit\'!$X$2:$X${last_audit},"Yes*")',
        ]
        for c_i, v in enumerate(vals, start=1):
            cell = ws_pi.cell(r_idx, c_i, v)
            cell.font = FONT_BOLD if c_i == 2 else FONT_BODY
            cell.border = CELL_BORDER
            cell.fill = FILL_ZEBRA if r_idx % 2 == 0 else FILL_WHITE
            cell.alignment = Alignment(horizontal="center" if c_i >= 2 else "left", vertical="center")
            if c_i in {7, 8, 9, 10}:
                cell.number_format = "0.00%"
    for i, w in enumerate([32, 15, 11, 10, 14, 13, 15, 16, 16, 20, 16], start=1):
        ws_pi.column_dimensions[get_column_letter(i)].width = w
    ws_pi.freeze_panes = "A5"

    # ------------------------------------------------------------------
    # 09_Hallucination_Log
    # ------------------------------------------------------------------
    write_simple_sheet(
        wb,
        "09_Hallucination_Log",
        hal_headers,
        hal_rows,
        [10, 13, 22, 14, 16, 16, 46, 24, 34, 48, 44, 44, 20],
        wrap_cols={7, 9, 10, 11, 12},
    )

    # ------------------------------------------------------------------
    # 10_Reliability (10 run slots + live stats formulas + charts)
    # ------------------------------------------------------------------
    # Index authentic reliability logs (preferring complete valid runs if retries exist for same run#)
    rel_runs_by_num = {}
    for rr in rel_log_dicts:
        try:
            r_num = int(str(rr.get("Run_Number", "")).strip())
        except ValueError:
            continue
        prev_entry = rel_runs_by_num.get(r_num)
        is_valid = rr.get("JSON_Valid") == "True" and rr.get("Schema_Valid") == "True"
        if prev_entry is None or is_valid:
            rel_runs_by_num[r_num] = rr

    rel_verdicts_by_exp = {}
    for ra in rel_audit_dicts:
        eid = ra.get("Experiment_ID", "").strip()
        eff_v = (ra.get("Human_Verdict") or ra.get("Suggested_Verdict") or "").strip()
        if eid and eff_v:
            rel_verdicts_by_exp.setdefault(eid, []).append(eff_v)

    completed_rel_count = len([k for k in rel_runs_by_num if 1 <= k <= 10])
    rel_banner_title = (
        "Reliability Test Tracking Template (10 Future Executions — Unperformed)"
        if completed_rel_count == 0
        else f"Reliability Test Tracking ({completed_rel_count} of 10 Runs Recorded)"
    )

    ws_rel = wb.create_sheet("10_Reliability")
    ws_rel.views.sheetView[0].showGridLines = True
    style_banner(
        ws_rel,
        rel_banner_title,
        "Unperformed runs remain blank until authentic executions are recorded via record_reliability.py. Formulas activate automatically when runs and evaluations exist.",
        12,
    )
    rel_headers = ["Run Number", "Model", "Prompt Version", "Correct", "Partly Correct", "Wrong", "Unverifiable", "Accuracy", "Execution Time (s)", "JSON Validity", "Response Completeness", "Notes"]
    ws_rel.append([])
    ws_rel.append(rel_headers)
    style_table_header(ws_rel, 4, 12)

    for run_i in range(1, 11):
        r_idx = 4 + run_i  # rows 5..14
        prev_r = preserved["reliability"].get(r_idx, {})
        rr = rel_runs_by_num.get(run_i)
        ws_rel.cell(r_idx, 1, run_i)
        if rr is not None:
            eid = rr.get("Experiment_ID", "").strip()
            verdicts = rel_verdicts_by_exp.get(eid, [])
            if verdicts:
                c_cnt = verdicts.count("Correct")
                p_cnt = verdicts.count("Partly correct")
                w_cnt = verdicts.count("Wrong")
                u_cnt = verdicts.count("Unverifiable")
            else:
                c_cnt = prev_r.get(4, None)
                p_cnt = prev_r.get(5, None)
                w_cnt = prev_r.get(6, None)
                u_cnt = prev_r.get(7, None)
            try:
                t_val = float(rr["Execution_Time"]) if str(rr.get("Execution_Time", "")).strip() != "" else None
            except ValueError:
                t_val = None
            q_rec = rr.get("Questions_Received", "")
            comp_str = f"{q_rec}/30" if str(q_rec).strip() != "" else ""
            note_bits = [eid]
            if rr.get("Duplicate_Response") == "True":
                note_bits.append("Duplicate confirmed")
            if rr.get("Notes", "").strip():
                note_bits.append(rr["Notes"].strip())
            row_map = {
                2: f"{rr.get('Platform', '')} {rr.get('Model', '')} ({rr.get('Reasoning_Effort', '')})".strip(),
                3: rr.get("Prompt_Version", ""),
                4: c_cnt,
                5: p_cnt,
                6: w_cnt,
                7: u_cnt,
                9: t_val,
                10: rr.get("JSON_Valid", ""),
                11: comp_str,
                12: " | ".join(b for b in note_bits if b),
            }
            for col_i, val in row_map.items():
                ws_rel.cell(r_idx, col_i, val)
        else:
            for col_i in (2, 3, 4, 5, 6, 7, 9, 10, 11, 12):
                ws_rel.cell(r_idx, col_i, prev_r.get(col_i, None))
        c_acc = ws_rel.cell(r_idx, 8, f'=IF(COUNTA(D{r_idx}:G{r_idx})=0,"",IF(SUM(D{r_idx}:G{r_idx})=0,"",D{r_idx}/SUM(D{r_idx}:G{r_idx})))')
        c_acc.number_format = "0.00%"
        for c_i in range(1, 13):
            cell = ws_rel.cell(r_idx, c_i)
            cell.font = FONT_BODY
            cell.border = CELL_BORDER
            cell.fill = FILL_ZEBRA if r_idx % 2 == 0 else FILL_WHITE
            cell.alignment = Alignment(horizontal="center" if c_i <= 11 else "left", vertical="center")

    rel_stats = [
        ("Average Accuracy", '=IFERROR(AVERAGE(H5:H14),"")', "0.00%"),
        ("Minimum Accuracy", '=IFERROR(MIN(H5:H14),"")', "0.00%"),
        ("Maximum Accuracy", '=IFERROR(MAX(H5:H14),"")', "0.00%"),
        ("Standard Deviation (Accuracy)", '=IFERROR(STDEV.S(H5:H14),"")', "0.00%"),
        ("Average Execution Time (s)", '=IFERROR(AVERAGE(I5:I14),"")', "0.00"),
        ("Reliability Consistency (1 - SD)", '=IFERROR(1-STDEV.S(H5:H14),"")', "0.00%"),
        ("Completed Runs (of 10)", '=COUNTA(B5:B14)', "0"),
        ("Completion Progress (%)", '=B23/10', "0.0%"),
    ]
    ws_rel.cell(16, 1, "Reliability Summary Statistics & Completion Progress (Auto-Calculated)").font = FONT_SECTION
    for offset, (lbl, formula, num_fmt) in enumerate(rel_stats, start=17):
        ws_rel.cell(offset, 1, lbl).font = FONT_BOLD
        ws_rel.cell(offset, 1).border = CELL_BORDER
        c_val = ws_rel.cell(offset, 2, formula)
        c_val.font = FONT_BOLD
        c_val.border = CELL_BORDER
        c_val.number_format = num_fmt

    for i, w in enumerate([13, 24, 14, 10, 14, 10, 13, 13, 18, 13, 21, 36], start=1):
        ws_rel.column_dimensions[get_column_letter(i)].width = w
    ws_rel.freeze_panes = "A5"

    # Reliability Charts (dynamically linked to rows 5..14; blank when unperformed)
    ch_rel_acc = LineChart()
    ch_rel_acc.title = "Strict Accuracy by Reliability Run"
    ch_rel_acc.y_axis.title = "Accuracy"
    ch_rel_acc.x_axis.title = "Run Number"
    ch_rel_acc.y_axis.scaling.min = 0.0
    ch_rel_acc.y_axis.scaling.max = 1.0
    ch_rel_acc.add_data(Reference(ws_rel, min_col=8, min_row=4, max_row=14), titles_from_data=True)
    ch_rel_acc.set_categories(Reference(ws_rel, min_col=1, min_row=5, max_row=14))
    ch_rel_acc.legend = None
    ch_rel_acc.width = 15
    ch_rel_acc.height = 8
    ws_rel.add_chart(ch_rel_acc, "N4")

    ch_rel_time = BarChart()
    ch_rel_time.type = "col"
    ch_rel_time.title = "Execution Time (s) by Reliability Run"
    ch_rel_time.y_axis.title = "Seconds"
    ch_rel_time.x_axis.title = "Run Number"
    ch_rel_time.add_data(Reference(ws_rel, min_col=9, min_row=4, max_row=14), titles_from_data=True)
    ch_rel_time.set_categories(Reference(ws_rel, min_col=1, min_row=5, max_row=14))
    ch_rel_time.legend = None
    ch_rel_time.width = 15
    ch_rel_time.height = 8
    ws_rel.add_chart(ch_rel_time, "N21")

    # ------------------------------------------------------------------
    # 11_Productivity (Manual vs AI-assisted blank template + formulas)
    # ------------------------------------------------------------------
    ws_prod = wb.create_sheet("11_Productivity")
    ws_prod.views.sheetView[0].showGridLines = True
    style_banner(
        ws_prod,
        "Productivity Analysis — Manual vs. AI-Assisted Preparation (Unmeasured)",
        "Do not fabricate timings. Enter measured minutes once workflow preparation trials are timed. Formula: Time Saved (%) = (Manual - AI) / Manual.",
        5,
    )
    prod_headers = ["Preparation Task", "Manual Time (min)", "AI-Assisted Time (min)", "Time Saved (%)", "Notes"]
    ws_prod.append([])
    ws_prod.append(prod_headers)
    style_table_header(ws_prod, 4, 5)

    tasks = ["Reading", "Summarisation", "Question generation", "Answer preparation", "Verification", "Correction", "Final formatting"]
    for idx_t, t_name in enumerate(tasks, start=5):
        prev_b, prev_c = preserved["productivity"].get(idx_t, (None, None))
        ws_prod.cell(idx_t, 1, t_name)
        ws_prod.cell(idx_t, 2, prev_b)
        ws_prod.cell(idx_t, 3, prev_c)
        c_sav = ws_prod.cell(idx_t, 4, f'=IF(OR(B{idx_t}="",C{idx_t}="",B{idx_t}=0),"",(B{idx_t}-C{idx_t})/B{idx_t})')
        c_sav.number_format = "0.0%"
        ws_prod.cell(idx_t, 5, "Pending measurement")
        for c_i in range(1, 6):
            cell = ws_prod.cell(idx_t, c_i)
            cell.font = FONT_BODY
            cell.border = CELL_BORDER
            cell.fill = FILL_ZEBRA if idx_t % 2 == 0 else FILL_WHITE
            cell.alignment = Alignment(horizontal="center" if c_i in {2, 3, 4} else "left", vertical="center")

    # Row 12: Total preparation time; Row 13: Quality score
    ws_prod.cell(12, 1, "Total preparation time").font = FONT_BOLD
    ws_prod.cell(12, 2, '=IF(COUNT(B5:B11)=0,"",SUM(B5:B11))').font = FONT_BOLD
    ws_prod.cell(12, 3, '=IF(COUNT(C5:C11)=0,"",SUM(C5:C11))').font = FONT_BOLD
    c_tot_sav = ws_prod.cell(12, 4, '=IF(OR(B12="",C12="",B12=0),"",(B12-C12)/B12)')
    c_tot_sav.font = FONT_BOLD
    c_tot_sav.number_format = "0.0%"
    ws_prod.cell(12, 5, "Proposed target: >= 50% time reduction").font = FONT_BODY

    prev_q_b, prev_q_c = preserved["productivity"].get(13, (None, None))
    ws_prod.cell(13, 1, "Quality score (out of 100)").font = FONT_BOLD
    ws_prod.cell(13, 2, prev_q_b)
    ws_prod.cell(13, 3, prev_q_c)
    ws_prod.cell(13, 4, '=IF(OR(B13="",C13="",B13=0),"",(C13-B13)/B13)').number_format = "0.0%"
    ws_prod.cell(13, 5, "Pending independent quality comparison")
    for r_i in (12, 13):
        for c_i in range(1, 6):
            ws_prod.cell(r_i, c_i).border = CELL_BORDER
            ws_prod.cell(r_i, c_i).alignment = Alignment(horizontal="center" if c_i in {2, 3, 4} else "left", vertical="center")
    for i, w in enumerate([26, 20, 22, 16, 40], start=1):
        ws_prod.column_dimensions[get_column_letter(i)].width = w
    ws_prod.freeze_panes = "A5"

    # ------------------------------------------------------------------
    # 12_Evaluation_Rubric (Proposed 100-Mark Self-Assessment Framework)
    # ------------------------------------------------------------------
    ws_rub = wb.create_sheet("12_Evaluation_Rubric")
    ws_rub.views.sheetView[0].showGridLines = True
    style_banner(
        ws_rub,
        "Proposed 100-Mark Evaluation Rubric (Provisional Self-Assessment vs. Pending Faculty Grading)",
        "Faculty 'Awarded Marks' (Col C) remain blank intentionally until examiner review. Col D shows transparent provisional self-scores (83.5/100) with explicit deductions.",
        7,
    )
    rub_headers = [
        "Criterion",
        "Maximum Marks",
        "Awarded Marks",
        "Provisional Self-Score",
        "Evidence",
        "Justification",
        "Pending Improvements & Deduction Rationale",
    ]
    ws_rub.append([])
    ws_rub.append(rub_headers)
    style_table_header(ws_rub, 4, 7)

    rubric_items = [
        ("Problem understanding", 10, 9.0, "05_Workflow/Problem_Canvas.md; 07_Documentation/01_Problem_Canvas_and_Workflow.pdf", "Clear 6-element canvas, 8-course scale, and core business question.", "(-1.0) Confirm 8-course scaling assumptions empirically beyond 3-topic pilot."),
        ("Workflow design", 10, 9.0, "05_Workflow/Workflow_Map.mmd/.svg/.png; Evaluation_Workflow.mmd/.svg/.png; Interface_Contracts.md", "Four-stage workflow with validation gates, max-2 retry cap, local SVG/PNG exports, and 4 HITL checkpoints.", "(-1.0) Minor manual layout adjustments required across multi-stage documentation."),
        ("Prompt engineering", 15, 13.5, "02_Prompt_Library/Individual_Prompts & Master_Prompts V1-V3; 07_Documentation/02_Prompt_Library.pdf", "Six building blocks, single-variable V1/V2/V3 versioning, 100% V3 exact refusals, plus TEST/GENERATE/DEMO runners.", "(-1.5) ChatGPT V1 raw JSON duplicate keys (6 occurrences) & V2 HAL-001 explanation leakage."),
        ("Source grounding", 15, 13.0, "01_Dataset/Source_Notes.txt; Ground_Truth.csv; 04_Evaluation/Semantic_Audit.csv & Free_Tier_Response_Audit.csv", "60 synthetic atomic notes, 100% valid cited IDs across cohorts, and isolated Ground_Truth.csv.", "(-2.0) Q01 recurring ascending-sort omissions & pending formal faculty approval."),
        ("Accuracy", 15, 13.0, "04_Evaluation/Semantic_Audit.csv; Free_Tier_Response_Audit.csv; calculate_metrics.py", "690 active records verified deterministically with Python/sqlite3 across Free & Paid tiers.", "(-2.0) Occasional Free SQL arithmetic/NULL bugs (Q13, Q15) & provisional status pending human sign-off."),
        ("Reliability", 10, 6.5, "04_Evaluation/Reliability_Results.csv; Free_Tier_Reliability_Results.csv; record_run.py", "Full 10-run Paid Reliability completed (300 obs., 100% accuracy); SHA-256 duplicate guard added.", "(-3.5) Verified Free Reliability stopped after Run #1 (EXP-025) due to execution halt directive."),
        ("Model comparison", 10, 8.0, "07_Documentation/03_Model_Comparison.pdf; Free_Tier_Model_Selection.md; Experiment_Summary.md", "Prioritises Verified Free (Gemini Auto vs ChatGPT Think) while separating Paid Supplementary cohorts.", "(-2.0) Official provider context/pricing/privacy specs pending; EXP-004 & EXP-008 timings flagged."),
        ("Responsible AI", 5, 4.5, "05_Workflow/Human_Oversight.md; 07_Documentation/05_Responsible_AI_Review.pdf; 08_Screenshots/Sanitised_For_Submission/", "All 25 screenshots masked for PII, GO/NO-GO gates explicit, zero fabricated approvals.", "(-0.5) Classroom deployment awaits physical Checkpoint 4 teacher signature."),
        ("Productivity and improvement", 5, 2.5, "04_Evaluation/Prompt_Improvement_Analysis.md; 11_Productivity; 07_Documentation/06_Productivity_and_Reflection.pdf", "Measured AI runtimes & live Excel formulas integrated alongside reproducible 3-question benchmark.", "(-2.5) Actual manual baseline instructor preparation minutes remain unmeasured."),
        ("Documentation and demonstration", 5, 4.5, "06_Revision_Pack/; 07_Documentation/; 09_Demo/; SkillSpark_Evaluation.xlsx", "30-Q Revision Pack (DOCX/PDF/XLSX), 6 doc PDFs, 3-p Final Report, 12-slide PPTX & ZIP ready.", "(-0.5) Final live viva execution & examiner rubric grading pending."),
    ]
    for idx_r, (crit, mx, self_s, evid, just, pend) in enumerate(rubric_items, start=5):
        ws_rub.cell(idx_r, 1, crit)
        ws_rub.cell(idx_r, 2, mx)
        ws_rub.cell(idx_r, 3, preserved["rubric"].get(idx_r, None))
        ws_rub.cell(idx_r, 4, self_s)
        ws_rub.cell(idx_r, 5, evid)
        ws_rub.cell(idx_r, 6, just)
        ws_rub.cell(idx_r, 7, pend)
        for c_i in range(1, 8):
            cell = ws_rub.cell(idx_r, c_i)
            cell.font = FONT_BODY
            cell.border = CELL_BORDER
            cell.fill = FILL_ZEBRA if idx_r % 2 == 0 else FILL_WHITE
            if c_i == 4:
                cell.number_format = "0.0"
            cell.alignment = Alignment(horizontal="center" if c_i in {2, 3, 4} else "left", vertical="top", wrap_text=(c_i >= 5))

    ws_rub.cell(15, 1, "TOTAL").font = FONT_BOLD
    ws_rub.cell(15, 2, "=SUM(B5:B14)").font = FONT_BOLD
    ws_rub.cell(15, 3, '=IF(COUNT(C5:C14)=0,"Pending",SUM(C5:C14))').font = FONT_BOLD
    ws_rub.cell(15, 4, "=SUM(D5:D14)").font = FONT_BOLD
    ws_rub.cell(15, 4).number_format = "0.0"
    ws_rub.cell(15, 5, "100-Mark Rubric Framework (Provisional Self-Score = 83.5/100; Faculty Grading Pending)").font = FONT_BODY
    for c_i in range(1, 8):
        ws_rub.cell(15, c_i).border = CELL_BORDER
        ws_rub.cell(15, c_i).alignment = Alignment(horizontal="center" if c_i in {2, 3, 4} else "left", vertical="center")
    for i, w in enumerate([28, 14, 15, 20, 38, 44, 44], start=1):
        ws_rub.column_dimensions[get_column_letter(i)].width = w
    ws_rub.freeze_panes = "A5"

    # ------------------------------------------------------------------
    # 13_Human_Review (Workflow status, flagged items & CSV sync guide)
    # ------------------------------------------------------------------
    ws_hr = wb.create_sheet("13_Human_Review")
    ws_hr.views.sheetView[0].showGridLines = True
    style_banner(
        ws_hr,
        "Human-in-the-Loop Review Tracker & Workbook Synchronization Guide",
        "All 180 records default to 'Pending Human Review'. Enter Human_Verdict (Col Z) & Review_Status (Col AC) in '05_Answer_Audit'.",
        6,
    )
    ws_hr.cell(4, 1, "Review Progress Summary").font = FONT_SECTION
    hr_sum = [
        ("Total Answer Records", f"=COUNTA('05_Answer_Audit'!A2:A{last_audit})"),
        ("Pending Human Review", f"=COUNTIF('05_Answer_Audit'!AC2:AC{last_audit},\"Pending Human Review\")"),
        ("Human Verdict Entered", f"=COUNTIF('05_Answer_Audit'!Z2:Z{last_audit},\"<>\")"),
        ("Human-Confirmed Completion (%)", f"=COUNTIF('05_Answer_Audit'!Z2:Z{last_audit},\"<>\")/COUNTA('05_Answer_Audit'!A2:A{last_audit})"),
    ]
    for r_i, (lbl, form) in enumerate(hr_sum, start=5):
        ws_hr.cell(r_i, 1, lbl).font = FONT_BOLD
        ws_hr.cell(r_i, 1).border = CELL_BORDER
        c_v = ws_hr.cell(r_i, 2, form)
        c_v.font = FONT_BOLD
        c_v.border = CELL_BORDER
        if "%" in lbl:
            c_v.number_format = "0.00%"

    ws_hr.cell(10, 1, "Priority Items Flagged for Human Confirmation").font = FONT_SECTION
    flag_headers = ["Experiment_ID", "Question_ID", "Suggested_Verdict", "Flagged_Issue", "Reviewer_Action_Required", "Sync_Command"]
    for c_i, h in enumerate(flag_headers, start=1):
        ws_hr.cell(11, c_i, h)
    style_table_header(ws_hr, 11, 6, FILL_TEAL)
    flagged_rows = [
        ("EXP-002", "Q03", "Unverifiable", "HAL-001: external claim '(which divides by n - 1 rather than N)'", "Confirm Unverifiable vs. Partly correct under strict grounding.", "python3 04_Evaluation/Tools/generate_workbook.py --sync-csv"),
        ("EXP-004", "Q01", "Correct", "Mentions 'sorted dataset' without explicit word 'ascending'.", "Confirm full credit (Correct) or partial credit (Partly correct).", "python3 04_Evaluation/Tools/generate_workbook.py --sync-csv"),
        ("EXP-005 / 006 / 008", "Q01", "Partly correct", "Omits sorting step entirely in median rule (ST04).", "Confirm Partly correct per Q01 Scoring_Guidance.", "python3 04_Evaluation/Tools/generate_workbook.py --sync-csv"),
        ("EXP-001, 002, 004, 005, 006", "Unsupported Qs", "Correct (except EXP-002 Q03)", "AI_Self_Verdict was 'Unverifiable' instead of 'Correct' on justified refusals.", "Confirm independent Correct verdict for justified refusals.", "python3 04_Evaluation/Tools/generate_workbook.py --sync-csv"),
    ]
    for r_i, fr in enumerate(flagged_rows, start=12):
        for c_i, val in enumerate(fr, start=1):
            cell = ws_hr.cell(r_i, c_i, val)
            cell.font = FONT_BODY
            cell.border = CELL_BORDER
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    ws_hr.cell(17, 1, "Safe Sync Workflow (Excel -> Semantic_Audit.csv):").font = FONT_SECTION
    ws_hr.cell(18, 1, "1. Review answers in '05_Answer_Audit' using Col Z (Human_Verdict dropdown), Col AA (Human_Comments), Col AB (Final_Score), and Col AC (Review_Status).").font = FONT_BODY
    ws_hr.cell(19, 1, "2. Save SkillSpark_Evaluation.xlsx and run: python3 04_Evaluation/Tools/generate_workbook.py --sync-csv").font = FONT_BODY
    ws_hr.cell(20, 1, "3. Re-running generate_workbook.py automatically preserves existing Excel human edits and syncs Semantic_Audit.csv cleanly.").font = FONT_BODY
    for i, w in enumerate([28, 18, 26, 48, 48, 52], start=1):
        ws_hr.column_dimensions[get_column_letter(i)].width = w

    # ------------------------------------------------------------------
    # 14_Data_Dictionary
    # ------------------------------------------------------------------
    dd_headers = ["Worksheet / File", "Field / Metric Name", "Type / Formula", "Definition"]
    dd_rows = [
        ["05_Answer_Audit", "Suggested_Verdict", "Enum (Correct | Partly correct | Wrong | Unverifiable)", "Provisional source-based verdict assigned during Phase 5 automated/analytical audit."],
        ["05_Answer_Audit", "Suggested_Score", "Formula (=IF(S2=\"Correct\",1,...))", "Provisional numeric score: Correct=1, Partly correct=0.5, Wrong=0, Unverifiable=0."],
        ["05_Answer_Audit", "Human_Verdict", "Editable Dropdown", "Independent human reviewer verdict; blank until reviewed."],
        ["05_Answer_Audit", "Effective_Verdict (Col AD)", "Formula (=IF(Z2<>\"\",Z2,S2))", "Active reporting verdict; Human_Verdict overrides Suggested_Verdict automatically."],
        ["05_Answer_Audit", "Effective_Score (Col AE)", "Formula", "Active reporting score; Final_Score or Human_Verdict overrides Suggested_Score."],
        ["01_Dashboard / Metrics", "Strict Accuracy (%)", "Correct / Evaluated * 100", "Percentage of evaluated answers earning full credit (score = 1)."],
        ["01_Dashboard / Metrics", "Weighted Quality (%)", "(Correct + 0.5*Partly) / Evaluated * 100", "Quality score granting half credit (0.5) to Partly correct answers."],
        ["01_Dashboard / Metrics", "Non-Fully-Correct Rate (%)", "(Partly + Wrong + Unverifiable) / Evaluated * 100", "Percentage of answers requiring correction or failing strict grounding."],
        ["01_Dashboard / Metrics", "Refusal Accuracy (%)", "Correct Refusals / Unsupported Qs * 100", "Accuracy across Q03, Q09, Q12, Q18, Q24, Q27 (leakage-free refusals)."],
        ["01_Dashboard / Metrics", "Exact V3 Refusal Compliance (%)", "Exact Prescribed Refusals / Unsupported Qs * 100", "Percentage returning exact 'Information not available in the provided notes.' with []."],
    ]
    write_simple_sheet(wb, "14_Data_Dictionary", dd_headers, dd_rows, [24, 28, 34, 72], wrap_cols={4})

    # ------------------------------------------------------------------
    # 01_Dashboard (KPIs, summary tables, navigation links & 7 charts)
    # ------------------------------------------------------------------
    ws_dash.views.sheetView[0].showGridLines = True
    style_banner(
        ws_dash,
        "SkillSpark AI – Evaluation Dashboard (Case Study No. 77 – Variant B)",
        "PROVISIONAL AI-ASSISTED METRICS (Pending Human Review in 05_Answer_Audit). Free-Tier Primary: Gemini Hydrogen | Paid-Tier Supplementary: ChatGPT Astra.",
        14,
    )

    # Quick Navigation Row (Row 3)
    nav_links = [
        ("02_Experiment_Log", 1), ("05_Answer_Audit", 3), ("06_Model_Comparison", 5),
        ("07_Topic_Analysis", 7), ("08_Prompt_Iterations", 9), ("09_Hallucination_Log", 11),
        ("13_Human_Review", 13),
    ]
    for sheet_target, col_start in nav_links:
        ws_dash.merge_cells(start_row=3, start_column=col_start, end_row=3, end_column=col_start + 1)
        c_nav = ws_dash.cell(3, col_start, f"Go to {sheet_target}")
        c_nav.hyperlink = f"#'{sheet_target}'!A1"
        c_nav.font = FONT_LINK
        c_nav.alignment = Alignment(horizontal="center", vertical="center")
        c_nav.fill = FILL_ZEBRA
    ws_dash.row_dimensions[3].height = 20

    # KPI Cards (Rows 5-8)
    ws_dash.cell(4, 1, "Key Performance Indicators (Provisional — Formula Linked)").font = FONT_SECTION
    kpis = [
        ("Included Experiments", "=COUNTIF('02_Experiment_Log'!W2:W9,\"Yes\")", "0", 1),
        ("Total Answer Records", f"=COUNTA('05_Answer_Audit'!A2:A{last_audit})", "0", 3),
        ("Unique Questions", "=COUNTA('04_Ground_Truth'!A2:A31)", "0", 5),
        ("Strict Accuracy", f"=COUNTIF('05_Answer_Audit'!AD2:AD{last_audit},\"Correct\")/COUNTA('05_Answer_Audit'!A2:A{last_audit})", "0.00%", 7),
        ("Weighted Quality", f"=SUM('05_Answer_Audit'!AE2:AE{last_audit})/COUNTA('05_Answer_Audit'!A2:A{last_audit})", "0.00%", 9),
        ("Hallucination / Leakage", f"=COUNTIF('05_Answer_Audit'!X2:X{last_audit},\"Yes*\")", "0", 11),
        ("Correct Answers", f"=COUNTIF('05_Answer_Audit'!AD2:AD{last_audit},\"Correct\")", "0", 13),
    ]
    kpis_row2 = [
        ("Partly Correct", f"=COUNTIF('05_Answer_Audit'!AD2:AD{last_audit},\"Partly correct\")", "0", 1),
        ("Wrong Answers", f"=COUNTIF('05_Answer_Audit'!AD2:AD{last_audit},\"Wrong\")", "0", 3),
        ("Unverifiable Answers", f"=COUNTIF('05_Answer_Audit'!AD2:AD{last_audit},\"Unverifiable\")", "0", 5),
        ("Human-Review Completion", f"=COUNTIF('05_Answer_Audit'!Z2:Z{last_audit},\"<>\")/COUNTA('05_Answer_Audit'!A2:A{last_audit})", "0.00%", 7),
        ("Primary Free-Tier Acc.", "=SUM('07_Topic_Analysis'!D17:D19)/SUM('07_Topic_Analysis'!C17:C19)", "0.00%", 9),
        ("Statistics Non-Full Rate", "='07_Topic_Analysis'!K5", "0.00%", 11),
        ("SQL & Reg Error Rate", "=('07_Topic_Analysis'!E6+'07_Topic_Analysis'!F6+'07_Topic_Analysis'!G6+'07_Topic_Analysis'!E7+'07_Topic_Analysis'!F7+'07_Topic_Analysis'!G7)/('07_Topic_Analysis'!C6+'07_Topic_Analysis'!C7)", "0.00%", 13),
    ]

    def place_kpi_row(row_lbl: int, row_val: int, items: list):
        ws_dash.row_dimensions[row_lbl].height = 20
        ws_dash.row_dimensions[row_val].height = 26
        for title_k, form_k, fmt_k, col_s in items:
            ws_dash.merge_cells(start_row=row_lbl, start_column=col_s, end_row=row_lbl, end_column=col_s + 1)
            ws_dash.merge_cells(start_row=row_val, start_column=col_s, end_row=row_val, end_column=col_s + 1)
            cl = ws_dash.cell(row_lbl, col_s, title_k)
            cl.font = FONT_HEADER
            cl.fill = FILL_TEAL
            cl.alignment = Alignment(horizontal="center", vertical="center")
            cv = ws_dash.cell(row_val, col_s, form_k)
            cv.font = Font(name="Calibri", size=14, bold=True, color=NAVY_DARK)
            cv.fill = FILL_SUB
            cv.alignment = Alignment(horizontal="center", vertical="center")
            cv.number_format = fmt_k
            for cc in (col_s, col_s + 1):
                ws_dash.cell(row_lbl, cc).border = CELL_BORDER
                ws_dash.cell(row_val, cc).border = CELL_BORDER

    place_kpi_row(5, 6, kpis)
    place_kpi_row(7, 8, kpis_row2)

    # Compact Chart Data Block on 01_Dashboard (Rows 10-15) for Verdict Distribution
    ws_dash.cell(10, 1, "Verdict Distribution Summary (All 180 Active Answers)").font = FONT_SECTION
    ws_dash.cell(11, 1, "Verdict")
    ws_dash.cell(11, 2, "Count")
    style_table_header(ws_dash, 11, 2)
    for idx_v, v_lbl in enumerate(("Correct", "Partly correct", "Wrong", "Unverifiable"), start=12):
        ws_dash.cell(idx_v, 1, v_lbl).border = CELL_BORDER
        c_cnt = ws_dash.cell(idx_v, 2, f'=COUNTIF(\'05_Answer_Audit\'!$AD$2:$AD${last_audit},A{idx_v})')
        c_cnt.border = CELL_BORDER
        c_cnt.alignment = Alignment(horizontal="center")

    # 7 Native Excel Charts cleanly spaced in 2 columns (Cols D..I and J..O? Actually Rows 17..72)
    # Chart 1: Model-wise accuracy comparison (from 06_Model_Comparison!A13:A15 & I13:J15)
    ch1 = BarChart()
    ch1.type = "col"
    ch1.title = "1. Model-Wise Accuracy Comparison (Provisional)"
    ch1.y_axis.title = "Percentage"
    ch1.y_axis.scaling.min = 0.85
    ch1.y_axis.scaling.max = 1.0
    data1 = Reference(ws_mod, min_col=9, max_col=10, min_row=13, max_row=15)
    cats1 = Reference(ws_mod, min_col=1, min_row=14, max_row=15)
    ch1.add_data(data1, titles_from_data=True)
    ch1.set_categories(cats1)
    ch1.width = 16
    ch1.height = 9
    ws_dash.add_chart(ch1, "D10")

    # Chart 2: Topic-wise error comparison (Combined rows 5-7 of 07_Topic_Analysis)
    ch2 = BarChart()
    ch2.type = "col"
    ch2.title = "2. Topic-Wise Non-Fully-Correct Rate (%)"
    ch2.y_axis.title = "Error / Non-Full Rate"
    data2 = Reference(ws_top, min_col=10, max_col=11, min_row=4, max_row=7)
    cats2 = Reference(ws_top, min_col=2, min_row=5, max_row=7)
    ch2.add_data(data2, titles_from_data=True)
    ch2.set_categories(cats2)
    ch2.width = 16
    ch2.height = 9
    ws_dash.add_chart(ch2, "K10")

    # Chart 3: V1 vs V2 vs V3 accuracy (Combined rows 5-7 of 08_Prompt_Iterations)
    ch3 = BarChart()
    ch3.type = "col"
    ch3.title = "3. Prompt Version Comparison: V1 vs. V2 vs. V3"
    ch3.y_axis.scaling.min = 0.90
    ch3.y_axis.scaling.max = 1.0
    data3 = Reference(ws_pi, min_col=7, max_col=8, min_row=4, max_row=7)
    cats3 = Reference(ws_pi, min_col=2, min_row=5, max_row=7)
    ch3.add_data(data3, titles_from_data=True)
    ch3.set_categories(cats3)
    ch3.width = 16
    ch3.height = 9
    ws_dash.add_chart(ch3, "D28")

    # Chart 4: Verdict distribution (from 01_Dashboard A11:B15)
    ch4 = PieChart()
    ch4.title = "4. Overall Verdict Distribution (180 Answers)"
    data4 = Reference(ws_dash, min_col=2, min_row=11, max_row=15)
    cats4 = Reference(ws_dash, min_col=1, min_row=12, max_row=15)
    ch4.add_data(data4, titles_from_data=True)
    ch4.set_categories(cats4)
    ch4.width = 14
    ch4.height = 9
    ws_dash.add_chart(ch4, "K28")

    # Chart 5: Execution time comparison (All 6 included runs, flagged timings labeled)
    ch5 = BarChart()
    ch5.type = "col"
    ch5.title = "5. Execution Time (s) — EXP-004 & EXP-008 Flagged"
    ch5.y_axis.title = "Seconds"
    data5 = Reference(ws_mod, min_col=15, min_row=4, max_row=10)
    cats5 = Reference(ws_mod, min_col=1, min_row=5, max_row=10)
    ch5.add_data(data5, titles_from_data=True)
    ch5.set_categories(cats5)
    ch5.width = 16
    ch5.height = 9
    ws_dash.add_chart(ch5, "D46")

    # Chart 6: Refusal performance (08_Prompt_Iterations combined rows 5-7: Refusal_Accuracy & Exact_V3_Refusal_Pct)
    ch6 = BarChart()
    ch6.type = "col"
    ch6.title = "6. Refusal Accuracy vs. Exact V3 Compliance"
    data6 = Reference(ws_pi, min_col=9, max_col=10, min_row=4, max_row=7)
    cats6 = Reference(ws_pi, min_col=2, min_row=5, max_row=7)
    ch6.add_data(data6, titles_from_data=True)
    ch6.set_categories(cats6)
    ch6.width = 16
    ch6.height = 9
    ws_dash.add_chart(ch6, "K46")

    # Chart 7: Quality vs Speed Scatter (Confirmed Timings Only: 06_Model_Comparison rows 18-22)
    ch7 = ScatterChart()
    ch7.title = "7. Quality vs. Speed (Confirmed Timings Only)"
    ch7.x_axis.title = "Confirmed Execution Time (s)"
    ch7.y_axis.title = "Weighted Quality"
    ch7.y_axis.scaling.min = 0.90
    ch7.y_axis.scaling.max = 1.0
    xvals = Reference(ws_mod, min_col=2, min_row=19, max_row=22)
    yvals = Reference(ws_mod, min_col=4, min_row=18, max_row=22)
    series7 = Series(yvals, xvals, title_from_data=True)
    series7.marker.symbol = "circle"
    series7.marker.size = 9
    series7.graphicalProperties.line.noFill = True
    ch7.series.append(series7)
    ch7.width = 16
    ch7.height = 9
    ws_dash.add_chart(ch7, "D64")

    for i in range(1, 16):
        ws_dash.column_dimensions[get_column_letter(i)].width = 15

    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from workbook_phase6cd import add_phase6cd_sheets_and_dashboard
    add_phase6cd_sheets_and_dashboard(wb, root, ws_dash)

    wb.save(xlsx_path)
    return xlsx_path


def main():
    parser = argparse.ArgumentParser(description="Generate or sync SkillSpark_Evaluation.xlsx.")
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="Project root override.")
    parser.add_argument(
        "--sync-csv",
        action="store_true",
        help="Sync manual Excel reviews from SkillSpark_Evaluation.xlsx back to Semantic_Audit.csv before regenerating.",
    )
    args = parser.parse_args()
    root = Path(args.root)

    if args.sync_csv:
        synced = sync_workbook_reviews_to_csv(root)
        print(f"Synced {synced} manually reviewed row(s) back into Semantic_Audit.csv.")

    out_xlsx = build_workbook(root)
    print(f"Generated 22-sheet workbook: {out_xlsx}")


if __name__ == "__main__":
    main()
