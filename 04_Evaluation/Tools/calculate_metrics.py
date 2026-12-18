#!/usr/bin/env python3
"""Calculate all 15 SkillSpark AI evaluation metrics from Semantic_Audit.csv.

Separates provisional AI-assisted suggested verdicts from human-confirmed
verdicts, handles division by zero safely (never treating ungraded rows as
incorrect), and filters strictly via Experiment_Inclusion.csv.
"""

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
DEFAULT_ROOT = TOOLS_DIR.parents[1]
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from validate_response import REFUSAL_TEXT, validate_raw_text  # noqa: E402

VERDICT_SCORES = {
    "Correct": 1.0,
    "Partly correct": 0.5,
    "Wrong": 0.0,
    "Unverifiable": 0.0,
}


def pct(num: float, den: float):
    """Return rounded percentage (2 decimals) or None if denominator is zero."""
    if not den:
        return None
    return round((num / den) * 100.0, 2)


def load_project_data(root: Path = DEFAULT_ROOT) -> tuple:
    """Load inclusion flags, experiment logs, source IDs, and semantic audit rows."""
    ev = root / "04_Evaluation"
    ds = root / "01_Dataset"

    with (ds / "Source_Notes.csv").open("r", encoding="utf-8", newline="") as f:
        valid_sids = {r["Source_ID"].strip() for r in csv.DictReader(f)}

    with (ev / "Experiment_Inclusion.csv").open("r", encoding="utf-8", newline="") as f:
        inc_rows = list(csv.DictReader(f))
    included_ids = {r["Experiment_ID"].strip() for r in inc_rows if r["Included"].strip() == "Yes"}

    with (ev / "Experiment_Log.csv").open("r", encoding="utf-8", newline="") as f:
        exp_logs = {r["Experiment_ID"].strip(): r for r in csv.DictReader(f)}

    # Validate each included experiment via validator v1.1.0 for JSON/Schema/Prompt Compliance
    exp_validation = {}
    for eid in sorted(included_ids):
        log = exp_logs[eid]
        raw_txt = (root / log["Raw_Response_File"]).read_text(encoding="utf-8")
        exp_validation[eid] = validate_raw_text(
            raw_txt, prompt_version=log["Prompt_Version"], mode="TEST", root=root
        )

    with (ev / "Semantic_Audit.csv").open("r", encoding="utf-8", newline="") as f:
        sem_rows = [
            r for r in csv.DictReader(f) if r["Experiment_ID"].strip() in included_ids
        ]

    return valid_sids, inc_rows, exp_logs, exp_validation, sem_rows


def compute_group_metrics(rows: list, valid_sids: set, exp_logs: dict, exp_validation: dict, mode: str = "provisional") -> dict:
    """Compute the 15 project metrics for a group of Semantic_Audit rows.

    mode='provisional': uses Human_Verdict if present, else Suggested_Verdict.
    mode='human_only' : evaluates ONLY rows where Human_Verdict is non-empty.
    """
    evaluated = []
    for r in rows:
        hv = r.get("Human_Verdict", "").strip()
        sv = r.get("Suggested_Verdict", "").strip()
        if mode == "human_only":
            verdict = hv
        else:
            verdict = hv if hv else sv
        if verdict in VERDICT_SCORES:
            evaluated.append((r, verdict))

    n = len(evaluated)
    c_cnt = sum(1 for _, v in evaluated if v == "Correct")
    p_cnt = sum(1 for _, v in evaluated if v == "Partly correct")
    w_cnt = sum(1 for _, v in evaluated if v == "Wrong")
    u_cnt = sum(1 for _, v in evaluated if v == "Unverifiable")
    non_full = p_cnt + w_cnt + u_cnt
    weighted_pts = c_cnt + 0.5 * p_cnt

    leak_cnt = sum(
        1 for r, _ in evaluated if r.get("External_Knowledge_Leakage", "").strip().lower().startswith("yes")
    )

    # Citation Validity: valid IDs / total cited IDs
    total_cited = 0
    valid_cited = 0
    for r, _ in evaluated:
        sids = [s.strip() for s in r.get("AI_Source_IDs", "").split(";") if s.strip()]
        total_cited += len(sids)
        valid_cited += sum(1 for s in sids if s in valid_sids)

    # Citation Relevance: relevant cited rows / evaluated rows with non-empty citations
    cited_rows = [
        r for r, _ in evaluated if [s.strip() for s in r.get("AI_Source_IDs", "").split(";") if s.strip()]
    ]
    rel_cnt = sum(1 for r in cited_rows if r.get("Citation_Relevance", "").strip().startswith("Relevant"))

    # Refusal Accuracy & Exact V3 Refusal Compliance on unsupported questions
    unsup = [(r, v) for r, v in evaluated if r.get("Question_Type", "").strip() == "Deliberately Unsupported"]
    refusal_correct = sum(1 for _, v in unsup if v == "Correct")
    exact_v3_refusals = sum(
        1 for r, _ in unsup
        if r.get("Raw_AI_Answer", "").strip() == REFUSAL_TEXT
        and not [s.strip() for s in r.get("AI_Source_IDs", "").split(";") if s.strip()]
    )

    # AI Self-Verdict Agreement
    agree_cnt = sum(
        1 for r, v in evaluated if r.get("AI_Self_Verdict", "").strip() == v
    )

    # Experiment-level operational metrics across distinct Experiment_IDs in this slice
    eids = sorted({r["Experiment_ID"].strip() for r, _ in evaluated}) if evaluated else sorted(
        {r["Experiment_ID"].strip() for r in rows}
    )
    json_ok = sum(1 for eid in eids if exp_validation[eid]["json_valid"])
    comp_ok = sum(1 for eid in eids if exp_validation[eid]["response_complete"])
    prompt_ok = sum(1 for eid in eids if exp_validation[eid]["prompt_compliant"])
    times = [float(exp_logs[eid]["Execution_Time_Seconds"]) for eid in eids if exp_logs.get(eid)]
    avg_time = round(sum(times) / len(times), 2) if times else None

    return {
        "Total_Records": len(rows),
        "Evaluated": n,
        "Correct": c_cnt,
        "Partly_Correct": p_cnt,
        "Wrong": w_cnt,
        "Unverifiable": u_cnt,
        "Weighted_Points": weighted_pts,
        "Strict_Accuracy_Pct": pct(c_cnt, n),
        "Weighted_Quality_Pct": pct(weighted_pts, n),
        "Non_Fully_Correct_Rate_Pct": pct(non_full, n),
        "Strict_Wrong_Rate_Pct": pct(w_cnt, n),
        "Unverifiable_Rate_Pct": pct(u_cnt, n),
        "External_Leakage_Count": leak_cnt,
        "External_Leakage_Rate_Pct": pct(leak_cnt, n),
        "Citation_Validity_Pct": pct(valid_cited, total_cited),
        "Citation_Relevance_Pct": pct(rel_cnt, len(cited_rows)),
        "Unsupported_Count": len(unsup),
        "Refusal_Accuracy_Pct": pct(refusal_correct, len(unsup)),
        "Exact_V3_Refusal_Compliance_Pct": pct(exact_v3_refusals, len(unsup)),
        "AI_Self_Verdict_Agreement_Pct": pct(agree_cnt, n),
        "Experiments_Count": len(eids),
        "JSON_Validity_Pct": pct(json_ok, len(eids)),
        "Response_Completeness_Pct": pct(comp_ok, len(eids)),
        "Prompt_Compliance_Pct": pct(prompt_ok, len(eids)),
        "Avg_Execution_Time_Sec": avg_time,
    }


def compute_all_breakdowns(root: Path = DEFAULT_ROOT, mode: str = "provisional") -> dict:
    """Compute overall and grouped metrics across all 6 required dimensions."""
    valid_sids, inc_rows, exp_logs, exp_validation, sem_rows = load_project_data(root)

    def group_by(key_fn):
        buckets = defaultdict(list)
        for r in sem_rows:
            buckets[key_fn(r)].append(r)
        return {
            k: compute_group_metrics(v, valid_sids, exp_logs, exp_validation, mode=mode)
            for k, v in buckets.items()
        }

    return {
        "mode": mode,
        "overall": compute_group_metrics(sem_rows, valid_sids, exp_logs, exp_validation, mode=mode),
        "by_experiment": group_by(lambda r: r["Experiment_ID"]),
        "by_model": group_by(lambda r: f"{r['Platform']} {r['Model_Name']} ({r['Reasoning_Effort']})"),
        "by_prompt_version": group_by(lambda r: r["Prompt_Version"]),
        "by_topic": group_by(lambda r: r["Topic"]),
        "by_category": group_by(lambda r: r["Question_Type"]),
        "by_difficulty": group_by(lambda r: r["Difficulty"]),
        "by_model_and_version": group_by(lambda r: f"{r['Model_Name']} | {r['Prompt_Version']}"),
        "by_model_and_topic": group_by(lambda r: f"{r['Model_Name']} | {r['Topic']}"),
    }


def write_topic_error_analysis(root: Path = DEFAULT_ROOT) -> Path:
    """Generate 04_Evaluation/Topic_Error_Analysis.csv from Semantic_Audit.csv."""
    valid_sids, _, exp_logs, exp_validation, sem_rows = load_project_data(root)
    topics = ("STATISTICS", "SQL", "REGRESSION")

    slices = [
        ("Combined (All 6 Included Runs)", sem_rows),
        ("Gemini Hydrogen (Low) - Free Tier", [r for r in sem_rows if r["Model_Name"] == "Hydrogen"]),
        ("ChatGPT Astra (High) - Paid Supplementary", [r for r in sem_rows if r["Model_Name"] == "Astra"]),
        ("V3 Comparison (EXP-004 & EXP-008)", [r for r in sem_rows if r["Prompt_Version"] == "V3"]),
        ("Free-Tier Eligible Only (EXP-001, 002, 004)", [r for r in sem_rows if r["Access_Tier"] == "Free"]),
    ]

    headers = [
        "Analysis_Cohort",
        "Topic",
        "Answers",
        "Correct",
        "Partly_Correct",
        "Wrong",
        "Unverifiable",
        "Strict_Accuracy_Pct",
        "Weighted_Quality_Pct",
        "Wrong_Answer_Rate_Pct",
        "Non_Fully_Correct_Rate_Pct",
        "External_Knowledge_Leakage_Incidents",
    ]

    out_path = root / "04_Evaluation" / "Topic_Error_Analysis.csv"
    out_rows = []
    for cohort_name, subset in slices:
        for topic in topics:
            t_rows = [r for r in subset if r["Topic"] == topic]
            m = compute_group_metrics(t_rows, valid_sids, exp_logs, exp_validation, mode="provisional")
            out_rows.append({
                "Analysis_Cohort": cohort_name,
                "Topic": topic,
                "Answers": m["Evaluated"],
                "Correct": m["Correct"],
                "Partly_Correct": m["Partly_Correct"],
                "Wrong": m["Wrong"],
                "Unverifiable": m["Unverifiable"],
                "Strict_Accuracy_Pct": m["Strict_Accuracy_Pct"],
                "Weighted_Quality_Pct": m["Weighted_Quality_Pct"],
                "Wrong_Answer_Rate_Pct": m["Strict_Wrong_Rate_Pct"],
                "Non_Fully_Correct_Rate_Pct": m["Non_Fully_Correct_Rate_Pct"],
                "External_Knowledge_Leakage_Incidents": m["External_Leakage_Count"],
            })

    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(out_rows)
    return out_path


def main():
    parser = argparse.ArgumentParser(description="Calculate SkillSpark AI Phase 5 evaluation metrics.")
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="Project root override.")
    parser.add_argument("--json", action="store_true", help="Print full JSON metrics dump.")
    args = parser.parse_args()

    root = Path(args.root)
    prov = compute_all_breakdowns(root, mode="provisional")
    hum = compute_all_breakdowns(root, mode="human_only")
    topic_csv = write_topic_error_analysis(root)

    if args.json:
        print(json.dumps({"provisional": prov, "human_confirmed": hum}, indent=2))
        return

    print("=== SkillSpark AI Provisional Metrics (180 Active Answers across 6 Runs) ===")
    ov = prov["overall"]
    print(
        f"Overall: {ov['Correct']}/{ov['Evaluated']} Correct | {ov['Partly_Correct']} Partly | "
        f"{ov['Wrong']} Wrong | {ov['Unverifiable']} Unverifiable | "
        f"Strict Acc={ov['Strict_Accuracy_Pct']}% | Weighted={ov['Weighted_Quality_Pct']}%"
    )
    print(f"Human-Confirmed Evaluated Rows: {hum['overall']['Evaluated']} (all 180 Pending Human Review)")
    print("\nBy Experiment:")
    for eid in ("EXP-001", "EXP-002", "EXP-004", "EXP-005", "EXP-006", "EXP-008"):
        m = prov["by_experiment"][eid]
        print(
            f"  {eid}: C={m['Correct']} P={m['Partly_Correct']} W={m['Wrong']} U={m['Unverifiable']} | "
            f"Acc={m['Strict_Accuracy_Pct']}% Wgt={m['Weighted_Quality_Pct']}% | "
            f"RefusalAcc={m['Refusal_Accuracy_Pct']}% V3Exact={m['Exact_V3_Refusal_Compliance_Pct']}% | "
            f"SelfAgree={m['AI_Self_Verdict_Agreement_Pct']}% Time={m['Avg_Execution_Time_Sec']}s"
        )
    print("\nBy Topic:")
    for t in ("STATISTICS", "SQL", "REGRESSION"):
        m = prov["by_topic"][t]
        print(
            f"  {t:10s}: C={m['Correct']} P={m['Partly_Correct']} W={m['Wrong']} U={m['Unverifiable']} | "
            f"Acc={m['Strict_Accuracy_Pct']}% NonFull={m['Non_Fully_Correct_Rate_Pct']}% Leak={m['External_Leakage_Count']}"
        )
    print(f"\nTopic error analysis written to: {topic_csv}")


if __name__ == "__main__":
    main()

