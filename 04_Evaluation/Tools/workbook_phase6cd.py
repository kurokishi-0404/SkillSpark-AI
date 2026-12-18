#!/usr/bin/env python3
"""Phase 6C/6D extension adding sheets 15-22 and Dashboard Sections B-D to SkillSpark_Evaluation.xlsx."""

import csv
from pathlib import Path

from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

NAVY = "1B365D"
TEAL = "0F6E6E"
SUB_BG = "E8EEF5"
ZEBRA = "F7F9FC"
WHITE = "FFFFFF"
BORDER_C = "CBD5E1"

FILL_NAVY = PatternFill("solid", fgColor=NAVY)
FILL_TEAL = PatternFill("solid", fgColor=TEAL)
FILL_SUB = PatternFill("solid", fgColor=SUB_BG)
FILL_ZEBRA = PatternFill("solid", fgColor=ZEBRA)
FILL_WHITE = PatternFill("solid", fgColor=WHITE)

FONT_TITLE = Font(name="Calibri", size=14, bold=True, color=WHITE)
FONT_SUB = Font(name="Calibri", size=10, italic=True, color=NAVY)
FONT_SECTION = Font(name="Calibri", size=11, bold=True, color=NAVY)
FONT_HEADER = Font(name="Calibri", size=10, bold=True, color=WHITE)
FONT_BODY = Font(name="Calibri", size=10, color="1E293B")
FONT_BOLD = Font(name="Calibri", size=10, bold=True, color="1E293B")
FONT_LINK = Font(name="Calibri", size=10, bold=True, underline="single", color="0369A1")

THIN = Side(border_style="thin", color=BORDER_C)
CELL_BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def _banner(ws, title: str, subtitle: str, max_col: int) -> None:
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


def _table_header(ws, row_idx: int, num_cols: int, fill=FILL_NAVY) -> None:
    ws.row_dimensions[row_idx].height = 24
    for c in range(1, num_cols + 1):
        cell = ws.cell(row_idx, c)
        cell.fill = fill
        cell.font = FONT_HEADER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = CELL_BORDER


def _verdict_cf(ws, cell_range: str) -> None:
    rules = [
        ('"Correct"', "DCFCE7", "166534"),
        ('"Partly correct"', "FEF3C7", "92400E"),
        ('"Wrong"', "FEE2E2", "991B1B"),
        ('"Unverifiable"', "F3E8FF", "6B21A8"),
        ('"Pending Human Review"', "FFEDD5", "9A3412"),
    ]
    for f_str, bg, fg in rules:
        ws.conditional_formatting.add(
            cell_range,
            CellIsRule(
                operator="equal",
                formula=[f_str],
                fill=PatternFill("solid", fgColor=bg),
                font=Font(name="Calibri", size=10, bold=True, color=fg),
            ),
        )


def _read_csv(path: Path):
    if not path.is_file():
        return [], []
    with path.open("r", encoding="utf-8", newline="") as f:
        r = csv.reader(f)
        hdrs = next(r, [])
        rows = list(r)
    return hdrs, rows


def _read_dicts(path: Path):
    if not path.is_file():
        return []
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _simple_sheet(wb, title: str, headers: list, rows: list, widths: list, wrap_cols=None, freeze: str = "A2"):
    ws = wb.create_sheet(title)
    ws.views.sheetView[0].showGridLines = True
    wrap_cols = set(wrap_cols or [])
    ws.append(headers)
    _table_header(ws, 1, len(headers))
    for r_i, row in enumerate(rows, start=2):
        ws.append(row)
        fill = FILL_ZEBRA if r_i % 2 == 0 else FILL_WHITE
        for c_i in range(1, len(headers) + 1):
            c = ws.cell(r_i, c_i)
            c.font = FONT_BODY
            c.fill = fill
            c.border = CELL_BORDER
            c.alignment = Alignment(vertical="top", horizontal="left", wrap_text=(c_i in wrap_cols))
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    if freeze:
        ws.freeze_panes = freeze
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{max(1, len(rows) + 1)}"
    return ws


def add_phase6cd_sheets_and_dashboard(wb, root: Path, ws_dash) -> None:
    """Append sheets 15-22 and add Dashboard Sections B-D + native Excel charts."""
    ev = root / "04_Evaluation"

    # ------------------------------------------------------------------
    # 15_Reliability_Audit (300 Paid Reliability Rows + Effective Formula)
    # ------------------------------------------------------------------
    ra_hdrs, ra_rows = _read_csv(ev / "Reliability_Audit.csv")
    if ra_hdrs:
        ext_hdrs = ra_hdrs + ["Effective_Verdict", "Effective_Score"]
        ext_rows = []
        for idx, r in enumerate(ra_rows, start=2):
            ext_rows.append(
                r
                + [
                    f'=IF(K{idx}<>"",K{idx},I{idx})',
                    f'=IF(M{idx}<>"",M{idx},IF(K{idx}<>"",IF(K{idx}="Correct",1,IF(K{idx}="Partly correct",0.5,0)),L{idx}))',
                ]
            )
        ws15 = _simple_sheet(
            wb,
            "15_Reliability_Audit",
            ext_hdrs,
            ext_rows,
            [13, 10, 10, 14, 48, 48, 22, 16, 17, 48, 16, 14, 13, 18, 20, 22, 22, 20, 17, 15],
            wrap_cols={5, 6, 10},
        )
        last15 = max(2, len(ext_rows) + 1)
        _verdict_cf(ws15, f"I2:I{last15}")
        _verdict_cf(ws15, f"S2:S{last15}")
        _verdict_cf(ws15, f"R2:R{last15}")
        dv15 = DataValidation(type="list", formula1='"Correct,Partly correct,Wrong,Unverifiable"', allow_blank=True)
        ws15.add_data_validation(dv15)
        dv15.add(f"K2:K{last15}")

    # ------------------------------------------------------------------
    # 16_Question_Consistency (30 Questions × 10 Paid Runs)
    # ------------------------------------------------------------------
    qc_hdrs, qc_rows = _read_csv(ev / "Question_Consistency.csv")
    if qc_hdrs:
        ws16 = _simple_sheet(
            wb,
            "16_Question_Consistency",
            qc_hdrs,
            qc_rows,
            [12, 14, 48, 12, 13, 14, 12, 14, 15, 16, 18, 18, 16, 14, 16, 44],
            wrap_cols={3, 16},
        )
        for r_i in range(2, len(qc_rows) + 2):
            for c_i in (4, 5, 6, 7, 8, 10, 11, 15):
                ws16.cell(r_i, c_i).value = int(float(ws16.cell(r_i, c_i).value)) if str(ws16.cell(r_i, c_i).value).strip() else 0
                ws16.cell(r_i, c_i).alignment = Alignment(horizontal="center", vertical="top")
            for c_i in (9, 12, 13):
                val = float(ws16.cell(r_i, c_i).value) / 100.0
                c = ws16.cell(r_i, c_i, val)
                c.number_format = "0.0%"
                c.alignment = Alignment(horizontal="center", vertical="top")
        ch_qc = BarChart()
        ch_qc.type = "col"
        ch_qc.title = "Exact Text Agreement vs. Correctness Consistency (Q01-Q30)"
        ch_qc.y_axis.title = "Percentage"
        ch_qc.y_axis.scaling.min = 0.0
        ch_qc.y_axis.scaling.max = 1.05
        ch_qc.add_data(Reference(ws16, min_col=9, min_row=1, max_row=len(qc_rows) + 1), titles_from_data=True)
        ch_qc.add_data(Reference(ws16, min_col=12, min_row=1, max_row=len(qc_rows) + 1), titles_from_data=True)
        ch_qc.set_categories(Reference(ws16, min_col=1, min_row=2, max_row=len(qc_rows) + 1))
        ch_qc.width = 24
        ch_qc.height = 10
        ws16.add_chart(ch_qc, "B34")

    # ------------------------------------------------------------------
    # 17_Reliability_Errors (Paid Reliability + Free-Tier Error Logs)
    # ------------------------------------------------------------------
    ws17 = wb.create_sheet("17_Reliability_Errors")
    ws17.views.sheetView[0].showGridLines = True
    _banner(
        ws17,
        "Reliability & Free-Tier Error, Leakage, and Self-Verification Log",
        "Zero external hallucinations in 300 Paid Reliability rows (8 AI self-verdict mismatches); Free-Tier log covers 180 Comparison + 30 Reliability Run 1 answers.",
        13,
    )
    rel_err_h, rel_err_r = _read_csv(ev / "Reliability_Error_Log.csv")
    free_err_h, free_err_r = _read_csv(ev / "Free_Tier_Error_Log.csv")

    ws17.cell(4, 1, "Section 1: Supplementary Paid Reliability Errors (EXP-009 to EXP-018)").font = FONT_SECTION
    r_cur = 5
    if rel_err_h:
        for c_i, h in enumerate(rel_err_h, start=1):
            ws17.cell(r_cur, c_i, h)
        _table_header(ws17, r_cur, len(rel_err_h))
        r_cur += 1
        for row in rel_err_r:
            for c_i, val in enumerate(row, start=1):
                c = ws17.cell(r_cur, c_i, val)
                c.font = FONT_BODY
                c.border = CELL_BORDER
                c.alignment = Alignment(vertical="top", wrap_text=(c_i in {9, 10}))
            r_cur += 1

    r_cur += 1
    ws17.cell(r_cur, 1, "Section 2: Verified Free-Tier Error & Self-Verification Log (EXP-019 to EXP-025)").font = FONT_SECTION
    r_cur += 1
    if free_err_h:
        for c_i, h in enumerate(free_err_h, start=1):
            ws17.cell(r_cur, c_i, h)
        _table_header(ws17, r_cur, len(free_err_h), FILL_TEAL)
        r_cur += 1
        for row in free_err_r:
            for c_i, val in enumerate(row, start=1):
                c = ws17.cell(r_cur, c_i, val)
                c.font = FONT_BODY
                c.border = CELL_BORDER
                c.alignment = Alignment(vertical="top", wrap_text=(c_i in {12}))
            r_cur += 1
    for i, w in enumerate([15, 14, 18, 12, 22, 12, 11, 14, 34, 16, 16, 52, 20], start=1):
        ws17.column_dimensions[get_column_letter(i)].width = w
    ws17.freeze_panes = "A6"

    # ------------------------------------------------------------------
    # 20_Free_Audit (Unified Free Comparison + Free Reliability Audit)
    # ------------------------------------------------------------------
    fc_rows = _read_dicts(ev / "Free_Tier_Response_Audit.csv")
    fr_rows = _read_dicts(ev / "Free_Tier_Reliability_Audit.csv")
    fa_hdrs = [
        "Cohort", "Experiment_ID", "Platform", "Model_Name", "Reasoning_Effort",
        "Access_Tier", "Prompt_Version", "Run_Number", "Question_ID", "Topic",
        "Question_Type", "Difficulty", "Raw_AI_Answer", "Expected_Answer",
        "AI_Source_IDs", "AI_Self_Verdict", "Suggested_Verdict", "Evaluation_Reason",
        "Suggested_Score", "Citation_Validity", "External_Knowledge_Leakage",
        "Refusal_Compliance", "Human_Verdict", "Final_Score", "Review_Status",
        "Effective_Verdict", "Effective_Score",
    ]
    fa_out = []
    idx_f = 2
    for d in fc_rows:
        fa_out.append([
            "Free_Comparison", d["Experiment_ID"], d["Platform"], d["Model_Name"], d["Reasoning_Effort"],
            d["Access_Tier"], d["Prompt_Version"], 1, d["Question_ID"], d["Topic"],
            d["Question_Type"], d["Difficulty"], d["Raw_AI_Answer"], d["Expected_Answer"],
            d["AI_Source_IDs"], d["AI_Self_Verdict"], d["Suggested_Verdict"], d["Evaluation_Reason"],
            float(d["Suggested_Score"]), d["Citation_Validity"], d["External_Knowledge_Leakage"],
            d["Refusal_Compliance"], d["Human_Verdict"], d["Final_Score"], d["Review_Status"],
            f'=IF(W{idx_f}<>"",W{idx_f},Q{idx_f})',
            f'=IF(X{idx_f}<>"",X{idx_f},IF(W{idx_f}<>"",IF(W{idx_f}="Correct",1,IF(W{idx_f}="Partly correct",0.5,0)),S{idx_f}))',
        ])
        idx_f += 1
    fr_log_map = {r["Experiment_ID"]: r for r in _read_dicts(ev / "Free_Tier_Reliability_Log.csv")}
    for d in fr_rows:
        lr = fr_log_map.get(d["Experiment_ID"], {})
        fa_out.append([
            "Free_Reliability", d["Experiment_ID"], lr.get("Platform", "ChatGPT"), lr.get("Model", "ChatGPT Free (Think)"),
            lr.get("Reasoning_Effort", "Think ON"), "Free", "V3", int(d["Run_Number"]), d["Question_ID"], d["Topic"],
            "", "", d["Raw_Answer"], d["Expected_Answer"],
            d["Source_IDs"], d["AI_Self_Verdict"], d["Suggested_Verdict"], d["Evaluation_Reason"],
            float(d["Suggested_Score"]), d["Citation_Validity"], d["External_Knowledge_Leakage"],
            d["Refusal_Compliance"], d["Human_Verdict"], d["Final_Score"], d["Review_Status"],
            f'=IF(W{idx_f}<>"",W{idx_f},Q{idx_f})',
            f'=IF(X{idx_f}<>"",X{idx_f},IF(W{idx_f}<>"",IF(W{idx_f}="Correct",1,IF(W{idx_f}="Partly correct",0.5,0)),S{idx_f}))',
        ])
        idx_f += 1

    ws20 = _simple_sheet(
        wb,
        "20_Free_Audit",
        fa_hdrs,
        fa_out,
        [18, 13, 10, 20, 13, 10, 12, 10, 11, 13, 18, 11, 48, 44, 20, 15, 17, 46, 13, 18, 22, 22, 15, 12, 20, 16, 14],
        wrap_cols={13, 14, 18},
    )
    last20 = max(2, len(fa_out) + 1)
    _verdict_cf(ws20, f"Q2:Q{last20}")
    _verdict_cf(ws20, f"Z2:Z{last20}")
    _verdict_cf(ws20, f"Y2:Y{last20}")
    dv20 = DataValidation(type="list", formula1='"Correct,Partly correct,Wrong,Unverifiable"', allow_blank=True)
    ws20.add_data_validation(dv20)
    dv20.add(f"W2:W{last20}")

    # ------------------------------------------------------------------
    # 18_Free_Comparison (6 Verified Free Runs = 180 Answers)
    # ------------------------------------------------------------------
    ws18 = wb.create_sheet("18_Free_Comparison")
    ws18.views.sheetView[0].showGridLines = True
    _banner(
        ws18,
        "Verified Free-Tier Comparison (EXP-019 to EXP-024 — 180 Answers)",
        "Gemini Free (Auto) vs. ChatGPT Free (Think ON) across V1, V2, and V3. Formula-linked to '20_Free_Audit'. Pending human confirmation.",
        14,
    )
    fc_logs = _read_dicts(ev / "Free_Tier_Experiment_Log.csv")
    fc_hdrs18 = [
        "Experiment_ID", "Platform", "Model", "Effort", "Tier", "Version",
        "Evaluated", "Correct", "Partly_Correct", "Wrong", "Unverifiable",
        "Strict_Accuracy", "Weighted_Quality", "Exec_Time_Sec",
    ]
    ws18.append([])
    ws18.append(fc_hdrs18)
    _table_header(ws18, 4, 14)
    for r_i, lr in enumerate(fc_logs, start=5):
        vals = [
            lr["Experiment_ID"], lr["Platform"], lr["Exact_Model_Name"], lr["Reasoning_Effort"], "Free", lr["Prompt_Version"],
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$B$2:$B${last20},A{r_i})',
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$B$2:$B${last20},A{r_i},\'20_Free_Audit\'!$Z$2:$Z${last20},"Correct")',
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$B$2:$B${last20},A{r_i},\'20_Free_Audit\'!$Z$2:$Z${last20},"Partly correct")',
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$B$2:$B${last20},A{r_i},\'20_Free_Audit\'!$Z$2:$Z${last20},"Wrong")',
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$B$2:$B${last20},A{r_i},\'20_Free_Audit\'!$Z$2:$Z${last20},"Unverifiable")',
            f'=IF(G{r_i}=0,0,H{r_i}/G{r_i})',
            f'=IF(G{r_i}=0,0,SUMIFS(\'20_Free_Audit\'!$AA$2:$AA${last20},\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$B$2:$B${last20},A{r_i})/G{r_i})',
            float(lr["Execution_Time_Seconds"]),
        ]
        for c_i, v in enumerate(vals, start=1):
            c = ws18.cell(r_i, c_i, v)
            c.font = FONT_BODY
            c.border = CELL_BORDER
            c.fill = FILL_ZEBRA if r_i % 2 == 0 else FILL_WHITE
            c.alignment = Alignment(horizontal="center" if c_i >= 5 else "left", vertical="center")
            if c_i in {12, 13}:
                c.number_format = "0.00%"
            elif c_i == 14:
                c.number_format = "0.00"

    # Model summary (Rows 13-14)
    ws18.cell(12, 1, "Verified Free-Tier Model Summary (90 Answers Each)").font = FONT_SECTION
    ms_hdrs18 = ["Configuration", "Model_Key", "Evaluated", "Correct", "Partly", "Wrong", "Unverifiable", "Strict_Accuracy", "Weighted_Quality", "Leakage", "Avg_Time_Sec"]
    for c_i, h in enumerate(ms_hdrs18, start=1):
        ws18.cell(13, c_i, h)
    _table_header(ws18, 13, 11, FILL_TEAL)
    for r_i, (lbl, mkey, rng) in enumerate([
        ("Gemini Free (Auto) — Fast", "Auto", "N5:N7"),
        ("ChatGPT Free (Think ON) — Reasoning (Selected Winner)", "ChatGPT Free (Think)", "N8:N10"),
    ], start=14):
        vals = [
            lbl, mkey,
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$D$2:$D${last20},B{r_i})',
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$D$2:$D${last20},B{r_i},\'20_Free_Audit\'!$Z$2:$Z${last20},"Correct")',
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$D$2:$D${last20},B{r_i},\'20_Free_Audit\'!$Z$2:$Z${last20},"Partly correct")',
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$D$2:$D${last20},B{r_i},\'20_Free_Audit\'!$Z$2:$Z${last20},"Wrong")',
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$D$2:$D${last20},B{r_i},\'20_Free_Audit\'!$Z$2:$Z${last20},"Unverifiable")',
            f'=IF(C{r_i}=0,0,D{r_i}/C{r_i})',
            f'=IF(C{r_i}=0,0,SUMIFS(\'20_Free_Audit\'!$AA$2:$AA${last20},\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$D$2:$D${last20},B{r_i})/C{r_i})',
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$D$2:$D${last20},B{r_i},\'20_Free_Audit\'!$U$2:$U${last20},"Yes*")',
            f'=AVERAGE({rng})',
        ]
        for c_i, v in enumerate(vals, start=1):
            c = ws18.cell(r_i, c_i, v)
            c.font = FONT_BOLD if c_i == 1 else FONT_BODY
            c.border = CELL_BORDER
            c.alignment = Alignment(horizontal="center" if c_i >= 3 else "left", vertical="center")
            if c_i in {8, 9}:
                c.number_format = "0.00%"
            elif c_i == 11:
                c.number_format = "0.00"

    # Topic summary in 18_Free_Comparison (Rows 18-21)
    ws18.cell(17, 1, "Verified Free-Tier Topic Analysis (180 Comparison Answers)").font = FONT_SECTION
    tp_hdrs18 = ["Topic", "Answers", "Correct", "Partly", "Wrong", "Unverifiable", "Strict_Accuracy", "Weighted_Quality", "Non_Full_Rate", "Ext_Leakage"]
    for c_i, h in enumerate(tp_hdrs18, start=1):
        ws18.cell(18, c_i, h)
    _table_header(ws18, 18, 10)
    for r_i, tname in enumerate(["STATISTICS", "SQL", "REGRESSION"], start=19):
        vals = [
            tname,
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$J$2:$J${last20},A{r_i})',
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$J$2:$J${last20},A{r_i},\'20_Free_Audit\'!$Z$2:$Z${last20},"Correct")',
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$J$2:$J${last20},A{r_i},\'20_Free_Audit\'!$Z$2:$Z${last20},"Partly correct")',
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$J$2:$J${last20},A{r_i},\'20_Free_Audit\'!$Z$2:$Z${last20},"Wrong")',
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$J$2:$J${last20},A{r_i},\'20_Free_Audit\'!$Z$2:$Z${last20},"Unverifiable")',
            f'=IF(B{r_i}=0,0,C{r_i}/B{r_i})',
            f'=IF(B{r_i}=0,0,SUMIFS(\'20_Free_Audit\'!$AA$2:$AA${last20},\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$J$2:$J${last20},A{r_i})/B{r_i})',
            f'=IF(B{r_i}=0,0,(D{r_i}+E{r_i}+F{r_i})/B{r_i})',
            f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Comparison",\'20_Free_Audit\'!$J$2:$J${last20},A{r_i},\'20_Free_Audit\'!$U$2:$U${last20},"Yes*")',
        ]
        for c_i, v in enumerate(vals, start=1):
            c = ws18.cell(r_i, c_i, v)
            c.font = FONT_BOLD if c_i == 1 else FONT_BODY
            c.border = CELL_BORDER
            c.alignment = Alignment(horizontal="center" if c_i >= 2 else "left", vertical="center")
            if c_i in {7, 8, 9}:
                c.number_format = "0.00%"

    for i, w in enumerate([16, 12, 22, 12, 10, 10, 12, 11, 14, 10, 13, 15, 15, 15], start=1):
        ws18.column_dimensions[get_column_letter(i)].width = w
    ch18 = BarChart()
    ch18.type = "col"
    ch18.title = "Verified Free-Tier Runs: Strict Accuracy & Weighted Quality"
    ch18.y_axis.scaling.min = 0.80
    ch18.y_axis.scaling.max = 1.0
    ch18.add_data(Reference(ws18, min_col=12, max_col=13, min_row=4, max_row=10), titles_from_data=True)
    ch18.set_categories(Reference(ws18, min_col=1, min_row=5, max_row=10))
    ch18.width = 16
    ch18.height = 9
    ws18.add_chart(ch18, "A24")

    # ------------------------------------------------------------------
    # 19_Free_Reliability (10 Slots: Run 1 EXP-025 Completed, Runs 2-10 Unexecuted)
    # ------------------------------------------------------------------
    ws19 = wb.create_sheet("19_Free_Reliability")
    ws19.views.sheetView[0].showGridLines = True
    _banner(
        ws19,
        "Verified Free-Tier Reliability Log (ChatGPT Free Think ON × Test_V3)",
        "1 of 10 planned runs completed (EXP-025, 83.33s, 28/30 Correct, 1 Partly correct, 1 Wrong); Runs 2-10 left unexecuted per user stop directive.",
        13,
    )
    fr_logs = {int(r["Run_Number"]): r for r in _read_dicts(ev / "Free_Tier_Reliability_Log.csv")}
    fr_hdrs = [
        "Run_Number", "Experiment_ID", "Model", "Access_Tier", "Evaluated", "Correct",
        "Partly_Correct", "Wrong", "Unverifiable", "Strict_Accuracy", "Weighted_Quality",
        "Exec_Time_Sec", "Execution_Status",
    ]
    ws19.append([])
    ws19.append(fr_hdrs)
    _table_header(ws19, 4, 13)
    for rnum in range(1, 11):
        r_i = rnum + 4
        lr = fr_logs.get(rnum)
        if lr:
            eid = lr["Experiment_ID"]
            vals = [
                rnum, eid, lr["Model"], "Free",
                f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Reliability",\'20_Free_Audit\'!$B$2:$B${last20},B{r_i})',
                f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Reliability",\'20_Free_Audit\'!$B$2:$B${last20},B{r_i},\'20_Free_Audit\'!$Z$2:$Z${last20},"Correct")',
                f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Reliability",\'20_Free_Audit\'!$B$2:$B${last20},B{r_i},\'20_Free_Audit\'!$Z$2:$Z${last20},"Partly correct")',
                f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Reliability",\'20_Free_Audit\'!$B$2:$B${last20},B{r_i},\'20_Free_Audit\'!$Z$2:$Z${last20},"Wrong")',
                f'=COUNTIFS(\'20_Free_Audit\'!$A$2:$A${last20},"Free_Reliability",\'20_Free_Audit\'!$B$2:$B${last20},B{r_i},\'20_Free_Audit\'!$Z$2:$Z${last20},"Unverifiable")',
                f'=IF(E{r_i}=0,"",F{r_i}/E{r_i})',
                f'=IF(E{r_i}=0,"",SUMIFS(\'20_Free_Audit\'!$AA$2:$AA${last20},\'20_Free_Audit\'!$A$2:$A${last20},"Free_Reliability",\'20_Free_Audit\'!$B$2:$B${last20},B{r_i})/E{r_i})',
                float(lr["Execution_Time"]),
                lr["Semantic_Review_Status"],
            ]
        else:
            vals = [rnum, "", "ChatGPT Free (Think)", "Free", "", "", "", "", "", "", "", "", "Unexecuted (Halted per User Stop Directive)"]
        for c_i, v in enumerate(vals, start=1):
            c = ws19.cell(r_i, c_i, v)
            c.font = FONT_BODY
            c.border = CELL_BORDER
            c.fill = FILL_ZEBRA if r_i % 2 == 0 else FILL_WHITE
            c.alignment = Alignment(horizontal="center" if c_i not in {3, 13} else "left", vertical="center")
            if c_i in {10, 11}:
                c.number_format = "0.00%"
            elif c_i == 12:
                c.number_format = "0.00"

    ws19.cell(16, 1, "Completed Free-Tier Reliability Summary (Active Runs Only)").font = FONT_SECTION
    sum19 = [
        ("Completed Runs / 10 Planned", '=COUNT(E5:E14)&" / 10"', "@"),
        ("Mean Strict Accuracy (Completed)", '=IF(COUNT(J5:J14)=0,"Pending",AVERAGE(J5:J14))', "0.00%"),
        ("Mean Weighted Quality (Completed)", '=IF(COUNT(K5:K14)=0,"Pending",AVERAGE(K5:K14))', "0.00%"),
        ("Mean Execution Time (s)", '=IF(COUNT(L5:L14)=0,"Pending",AVERAGE(L5:L14))', "0.00"),
    ]
    for off, (lbl, form, nfmt) in enumerate(sum19, start=17):
        ws19.cell(off, 1, lbl).font = FONT_BOLD
        ws19.cell(off, 1).border = CELL_BORDER
        cv = ws19.cell(off, 2, form)
        cv.font = FONT_BOLD
        cv.border = CELL_BORDER
        cv.number_format = nfmt
    for i, w in enumerate([13, 14, 22, 12, 11, 10, 14, 10, 13, 15, 16, 14, 38], start=1):
        ws19.column_dimensions[get_column_letter(i)].width = w

    # ------------------------------------------------------------------
    # 21_Access_Tier_Audit
    # ------------------------------------------------------------------
    at_hdrs = ["Experiment_Scope", "Recorded_Model", "UI_Observed_Model", "Recorded_Tier", "Verified_Tier", "Compliance_Status", "Screenshot_Evidence"]
    at_rows = [
        ["EXP-001 (V1)", "Gemini Hydrogen Low", "4 Hydrogen (Everyday help) Low [Plus]", "Free", "Verified Paid", "Supplementary Only (Reclassified)", "Screenshot 2026-12-14 at 1.38.36 AM.png"],
        ["EXP-002 (V2)", "Gemini Hydrogen Low", "4 Hydrogen Low [Plus]", "Free", "Verified Paid", "Supplementary Only (Reclassified)", "Screenshot 2026-12-14 at 1.50.34 AM.png"],
        ["EXP-003 (Excluded Dup)", "Gemini Hydrogen Low", "4 Hydrogen Low [Plus]", "Free", "Verified Paid", "Excluded Duplicate (Supplementary)", "Screenshot 2026-12-14 at 2.12.00 AM.png"],
        ["EXP-004 (V3)", "Gemini Hydrogen Low", "Output screen not captured; same session", "Free", "Unverified", "Supplementary Only (Unverified Tier)", "No dedicated response screenshot"],
        ["EXP-005..008 (V1-V3)", "ChatGPT Astra High", "GPT-6.3 Astra High [Plus]", "Paid", "Verified Paid", "Supplementary Only (Disclosed)", "Screenshot 2.39.04 / 3.02.05 / 4.08.50 AM.png"],
        ["EXP-009..018 (10 Rel.)", "Gemini 4 Hydrogen Low", "4 Hydrogen Low [Plus]", "Plus", "Verified Paid", "Supplementary Only (Honest Plus Log)", "Reliability_Run01.png .. Reliability_Run10.png"],
        ["EXP-019..021 (V1-V3)", "Gemini Free Auto", "Auto (Upgrade top-right)", "Free", "Verified Free", "Fully Compliant Free Tier", "Free_Comparison_Gemini_Auto_V1..V3.png"],
        ["EXP-022..024 (V1-V3)", "ChatGPT Free (Think)", "ChatGPT Free + Think ON + Upgrade", "Free", "Verified Free", "Fully Compliant Free Tier", "Free_Comparison_ChatGPT_Think_V1..V3.png"],
        ["EXP-025 (Free Rel. #1)", "ChatGPT Free (Think)", "ChatGPT Free + Think ON + Upgrade", "Free", "Verified Free", "Compliant Free Tier (Runs 2-10 Stopped)", "Free_Reliability_Run01.png"],
        ["Dev & Evaluation AI", "Antigravity / Browser MCP", "Claude / Gemini Coding & Chrome DevTools", "Workspace Tool", "AI-Assisted Tool", "Disclosed in Phase 6CD Reports", "Conversation & validation logs"],
    ]
    _simple_sheet(wb, "21_Access_Tier_Audit", at_hdrs, at_rows, [22, 22, 34, 15, 16, 34, 42], wrap_cols={3, 6, 7})

    # ------------------------------------------------------------------
    # 22_Final_Comparison (All Cohorts + Business Question Topic Matrix)
    # ------------------------------------------------------------------
    ws22 = wb.create_sheet("22_Final_Comparison")
    ws22.views.sheetView[0].showGridLines = True
    _banner(
        ws22,
        "Final Cross-Cohort Comparison & Business Question Synthesis (Case Study 77B)",
        "Paid Supplementary evidence is kept strictly separate from Verified Free-Tier evidence. Free-Tier Reliability reflects 1 completed run before stop directive.",
        10,
    )
    ws22.cell(4, 1, "Table 1: Cross-Cohort Performance Summary (Formula-Linked)").font = FONT_SECTION
    c1_hdrs = ["Experimental_Cohort", "Access_Classification", "Evaluated_Answers", "Correct", "Partly_Correct", "Wrong", "Unverifiable", "Strict_Accuracy", "Weighted_Quality", "Mean_Time_Sec"]
    for c_i, h in enumerate(c1_hdrs, start=1):
        ws22.cell(5, c_i, h)
    _table_header(ws22, 5, 10)

    cohorts22 = [
        ("Cohort 1: Initial Comparison (EXP-001..008)", "Paid / Unverified Supp.", "='01_Dashboard'!C6", "='01_Dashboard'!B12", "='01_Dashboard'!B13", "='01_Dashboard'!B14", "='01_Dashboard'!B15", "='01_Dashboard'!G6", "='01_Dashboard'!I6", "=AVERAGE('06_Model_Comparison'!O5:O6,'06_Model_Comparison'!O8:O9)"),
        ("Cohort 2: Paid Reliability (EXP-009..018)", "Verified Paid (Plus)", "=SUM('10_Reliability'!C5:C14)", "=SUM('10_Reliability'!D5:D14)", "=SUM('10_Reliability'!E5:E14)", "=SUM('10_Reliability'!F5:F14)", "=SUM('10_Reliability'!G5:G14)", "=IF(C7=0,0,D7/C7)", "=IF(C7=0,0,(D7+0.5*E7)/C7)", "='10_Reliability'!B21"),
        ("Cohort 3: Free Comparison (EXP-019..024)", "Verified Free Primary", "=SUM('18_Free_Comparison'!G5:G10)", "=SUM('18_Free_Comparison'!H5:H10)", "=SUM('18_Free_Comparison'!I5:I10)", "=SUM('18_Free_Comparison'!J5:J10)", "=SUM('18_Free_Comparison'!K5:K10)", "=IF(C8=0,0,D8/C8)", "=IF(C8=0,0,(D8+0.5*E8)/C8)", "=AVERAGE('18_Free_Comparison'!N5:N10)"),
        ("Cohort 4: Free Reliability Run 1 (EXP-025)", "Verified Free Primary (1/10)", "=SUM('19_Free_Reliability'!E5:E14)", "=SUM('19_Free_Reliability'!F5:F14)", "=SUM('19_Free_Reliability'!G5:G14)", "=SUM('19_Free_Reliability'!H5:H14)", "=SUM('19_Free_Reliability'!I5:I14)", "=IF(C9=0,0,D9/C9)", "=IF(C9=0,0,(D9+0.5*E9)/C9)", "='19_Free_Reliability'!B20"),
    ]
    for offset, row in enumerate(cohorts22, start=6):
        fixed_row = list(row)
        if offset == 7:  # Cohort 2 row index fix
            fixed_row[7] = "=IF(C7=0,0,D7/C7)"
            fixed_row[8] = "=IF(C7=0,0,(D7+0.5*E7)/C7)"
        elif offset == 8:
            fixed_row[7] = "=IF(C8=0,0,D8/C8)"
            fixed_row[8] = "=IF(C8=0,0,(D8+0.5*E8)/C8)"
        elif offset == 9:
            fixed_row[7] = "=IF(C9=0,0,D9/C9)"
            fixed_row[8] = "=IF(C9=0,0,(D9+0.5*E9)/C9)"
        for c_i, v in enumerate(fixed_row, start=1):
            c = ws22.cell(offset, c_i, v)
            c.font = FONT_BOLD if c_i == 1 else FONT_BODY
            c.border = CELL_BORDER
            c.alignment = Alignment(horizontal="center" if c_i >= 3 else "left", vertical="center")
            if c_i in {8, 9}:
                c.number_format = "0.00%"
            elif c_i == 10:
                c.number_format = "0.00"

    ws22.cell(12, 1, "Table 2: Business Question — Topic Non-Fully-Correct Rate (%) Across Cohorts").font = FONT_SECTION
    t2_hdrs = ["Topic", "Paid_Comp_NonFull_Rate", "Paid_Rel_NonFull_Rate", "Free_Comp_NonFull_Rate", "Free_Rel_NonFull_Rate"]
    for c_i, h in enumerate(t2_hdrs, start=1):
        ws22.cell(13, c_i, h)
    _table_header(ws22, 13, 5, FILL_TEAL)
    for idx_t, (tname, row7, row18) in enumerate([("STATISTICS", 5, 19), ("SQL", 6, 20), ("REGRESSION", 7, 21)], start=14):
        vals = [
            tname,
            f"='07_Topic_Analysis'!K{row7}",
            "=COUNTIFS('15_Reliability_Audit'!$D$2:$D$301,A" + str(idx_t) + ",'15_Reliability_Audit'!$S$2:$S$301,\"<>Correct\")/COUNTIF('15_Reliability_Audit'!$D$2:$D$301,A" + str(idx_t) + ")",
            f"='18_Free_Comparison'!I{row18}",
            f"=COUNTIFS('20_Free_Audit'!$A$2:$A${last20},\"Free_Reliability\",'20_Free_Audit'!$J$2:$J${last20},A{idx_t},'20_Free_Audit'!$Z$2:$Z${last20},\"<>Correct\")/COUNTIFS('20_Free_Audit'!$A$2:$A${last20},\"Free_Reliability\",'20_Free_Audit'!$J$2:$J${last20},A{idx_t})",
        ]
        for c_i, v in enumerate(vals, start=1):
            c = ws22.cell(idx_t, c_i, v)
            c.font = FONT_BOLD if c_i == 1 else FONT_BODY
            c.border = CELL_BORDER
            c.alignment = Alignment(horizontal="center" if c_i >= 2 else "left", vertical="center")
            if c_i >= 2:
                c.number_format = "0.00%"

    for i, w in enumerate([36, 26, 16, 12, 14, 12, 13, 15, 15, 14], start=1):
        ws22.column_dimensions[get_column_letter(i)].width = w

    ch22_1 = BarChart()
    ch22_1.type = "col"
    ch22_1.title = "Strict Accuracy & Weighted Quality by Cohort"
    ch22_1.y_axis.scaling.min = 0.85
    ch22_1.y_axis.scaling.max = 1.0
    ch22_1.add_data(Reference(ws22, min_col=8, max_col=9, min_row=5, max_row=9), titles_from_data=True)
    ch22_1.set_categories(Reference(ws22, min_col=1, min_row=6, max_row=9))
    ch22_1.width = 16
    ch22_1.height = 9
    ws22.add_chart(ch22_1, "A19")

    ch22_2 = BarChart()
    ch22_2.type = "col"
    ch22_2.title = "Topic Non-Fully-Correct Rate (%) Across Cohorts"
    ch22_2.add_data(Reference(ws22, min_col=2, max_col=5, min_row=13, max_row=16), titles_from_data=True)
    ch22_2.set_categories(Reference(ws22, min_col=1, min_row=14, max_row=16))
    ch22_2.width = 16
    ch22_2.height = 9
    ws22.add_chart(ch22_2, "F19")

    # ------------------------------------------------------------------
    # Expand 01_Dashboard (Sections B, C, D + Cross-Cohort Charts 8 & 9)
    # ------------------------------------------------------------------
    ws_dash.cell(82, 1, "SECTION B–D SUMMARY: PAID RELIABILITY, VERIFIED FREE COMPARISON & FREE RELIABILITY").font = FONT_SECTION
    sum_hdrs = ["Section / Cohort", "Evaluated", "Correct", "Partly", "Wrong", "Unverifiable", "Strict_Accuracy", "Weighted_Quality", "Mean_Time_Sec", "Navigation"]
    for c_i, h in enumerate(sum_hdrs, start=1):
        ws_dash.cell(83, c_i, h)
    _table_header(ws_dash, 83, 10, FILL_TEAL)

    dash_sec = [
        ("Section B: Supplementary Paid Reliability (EXP-009..018)", "='22_Final_Comparison'!C7", "='22_Final_Comparison'!D7", "='22_Final_Comparison'!E7", "='22_Final_Comparison'!F7", "='22_Final_Comparison'!G7", "='22_Final_Comparison'!H7", "='22_Final_Comparison'!I7", "='22_Final_Comparison'!J7", "10_Reliability"),
        ("Section C: Verified Free Comparison (EXP-019..024)", "='22_Final_Comparison'!C8", "='22_Final_Comparison'!D8", "='22_Final_Comparison'!E8", "='22_Final_Comparison'!F8", "='22_Final_Comparison'!G8", "='22_Final_Comparison'!H8", "='22_Final_Comparison'!I8", "='22_Final_Comparison'!J8", "18_Free_Comparison"),
        ("Section D: Verified Free Reliability Run 1 (EXP-025)", "='22_Final_Comparison'!C9", "='22_Final_Comparison'!D9", "='22_Final_Comparison'!E9", "='22_Final_Comparison'!F9", "='22_Final_Comparison'!G9", "='22_Final_Comparison'!H9", "='22_Final_Comparison'!I9", "='22_Final_Comparison'!J9", "19_Free_Reliability"),
    ]
    for r_i, row in enumerate(dash_sec, start=84):
        for c_i, v in enumerate(row, start=1):
            c = ws_dash.cell(r_i, c_i, v if c_i < 10 else f"Go to {v}")
            c.font = FONT_LINK if c_i == 10 else (FONT_BOLD if c_i == 1 else FONT_BODY)
            c.border = CELL_BORDER
            c.alignment = Alignment(horizontal="center" if c_i >= 2 else "left", vertical="center")
            if c_i == 10:
                c.hyperlink = f"#'{v}'!A1"
            elif c_i in {7, 8}:
                c.number_format = "0.00%"
            elif c_i == 9:
                c.number_format = "0.00"

    ch8 = BarChart()
    ch8.type = "col"
    ch8.title = "8. Verified Free-Tier Models: Strict & Weighted Quality"
    ch8.y_axis.scaling.min = 0.85
    ch8.y_axis.scaling.max = 1.0
    ch8.add_data(Reference(ws18, min_col=8, max_col=9, min_row=13, max_row=15), titles_from_data=True)
    ch8.set_categories(Reference(ws18, min_col=1, min_row=14, max_row=15))
    ch8.width = 16
    ch8.height = 9
    ws_dash.add_chart(ch8, "D88")

    ch9 = BarChart()
    ch9.type = "col"
    ch9.title = "9. Cross-Cohort Topic Non-Fully-Correct Rate (%)"
    ch9.add_data(Reference(ws22, min_col=2, max_col=5, min_row=13, max_row=16), titles_from_data=True)
    ch9.set_categories(Reference(ws22, min_col=1, min_row=14, max_row=16))
    ch9.width = 16
    ch9.height = 9
    ws_dash.add_chart(ch9, "K88")

    # Sort worksheets cleanly 01..22
    wb._sheets.sort(key=lambda s: int(s.title.split("_")[0]))
