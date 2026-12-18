#!/usr/bin/env python3
"""Analyse collected SkillSpark AI 10-run reliability experiments.

Computes per-run and aggregate reliability metrics safely for 0 to 10+ runs,
distinguishing semantic correctness consistency from exact text reproduction
and provisional suggested verdicts from human-confirmed verdicts. Never treats
unperformed runs as zero or AI self-verdicts as ground truth.
"""

import argparse
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
DEFAULT_ROOT = TOOLS_DIR.parents[1]
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from validate_response import REFUSAL_TEXT  # noqa: E402

VERDICT_SCORES = {
    "Correct": 1.0,
    "Partly correct": 0.5,
    "Wrong": 0.0,
    "Unverifiable": 0.0,
}

REL_AUDIT_HEADERS = [
    "Experiment_ID",
    "Run_Number",
    "Question_ID",
    "Topic",
    "Raw_Answer",
    "Expected_Answer",
    "Source_IDs",
    "AI_Self_Verdict",
    "Suggested_Verdict",
    "Evaluation_Reason",
    "Human_Verdict",
    "Suggested_Score",
    "Final_Score",
    "Citation_Validity",
    "Citation_Relevance",
    "Refusal_Compliance",
    "External_Knowledge_Leakage",
    "Review_Status",
]


def pct(num: float, den: float):
    if not den:
        return None
    return round((num / den) * 100.0, 2)


def sample_stdev(values: list):
    """Return sample standard deviation (ddof=1) when len(values) >= 2, else None."""
    if len(values) < 2:
        return None
    mean_v = sum(values) / len(values)
    var = sum((v - mean_v) ** 2 for v in values) / (len(values) - 1)
    return round(math.sqrt(var), 2)


def extract_reliability_to_audit(root: Path = DEFAULT_ROOT) -> dict:
    """Consolidate parsed Reliability_Log.csv runs into Reliability_Audit.csv (leaving Suggested/Human blank until graded)."""
    ev = root / "04_Evaluation"
    rel_log = ev / "Reliability_Log.csv"
    rel_audit = ev / "Reliability_Audit.csv"
    gt_path = root / "01_Dataset" / "Ground_Truth.csv"

    with gt_path.open("r", encoding="utf-8", newline="") as f:
        gt = {r["Question_ID"].strip(): r for r in csv.DictReader(f)}

    log_rows = []
    if rel_log.is_file():
        with rel_log.open("r", encoding="utf-8", newline="") as f:
            log_rows = list(csv.DictReader(f))

    existing = []
    seen = set()
    if rel_audit.is_file() and rel_audit.stat().st_size > 0:
        with rel_audit.open("r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                key = (r.get("Experiment_ID", "").strip(), r.get("Question_ID", "").strip())
                if key not in seen:
                    seen.add(key)
                    existing.append(r)

    added = 0
    skipped_unparsed = 0
    new_rows = []
    for exp in log_rows:
        eid = exp.get("Experiment_ID", "").strip()
        run_num = exp.get("Run_Number", "").strip()
        parsed_rel = exp.get("Parsed_Response_Path", "").strip()
        if not parsed_rel:
            skipped_unparsed += 1
            continue
        parsed_path = root / parsed_rel
        if not parsed_path.is_file():
            skipped_unparsed += 1
            continue

        data = json.loads(parsed_path.read_text(encoding="utf-8"))
        for t_obj in data.get("topics", []):
            for item in t_obj.get("items", []):
                qid = str(item.get("question_id", "")).strip()
                if not qid or (eid, qid) in seen:
                    continue
                seen.add((eid, qid))
                g = gt.get(qid, {})
                sids = item.get("source_ids", [])
                sids_str = "; ".join(str(s).strip() for s in sids) if isinstance(sids, list) else str(sids)
                raw_ans = str(item.get("raw_answer", ""))
                ref_comp = "Not Applicable"
                if g.get("Question_Type") == "Deliberately Unsupported":
                    is_exact = raw_ans.strip() == REFUSAL_TEXT and not (isinstance(sids, list) and len(sids) > 0)
                    ref_comp = "Compliant (Exact V3 Refusal)" if is_exact else "Non-Compliant (Missing Exact V3 Refusal)"

                new_rows.append({
                    "Experiment_ID": eid,
                    "Run_Number": run_num,
                    "Question_ID": qid,
                    "Topic": g.get("Topic", t_obj.get("topic", "")),
                    "Raw_Answer": raw_ans,
                    "Expected_Answer": g.get("Expected_Answer", ""),
                    "Source_IDs": sids_str,
                    "AI_Self_Verdict": str(item.get("verdict", "")),
                    "Suggested_Verdict": "",
                    "Evaluation_Reason": "",
                    "Human_Verdict": "",
                    "Suggested_Score": "",
                    "Final_Score": "",
                    "Citation_Validity": "",
                    "Citation_Relevance": "",
                    "Refusal_Compliance": ref_comp,
                    "External_Knowledge_Leakage": "",
                    "Review_Status": "Pending Semantic Evaluation",
                })
                added += 1

    all_rows = existing + new_rows
    with rel_audit.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=REL_AUDIT_HEADERS, extrasaction="ignore")
        w.writeheader()
        w.writerows(all_rows)

    return {"added": added, "preserved": len(existing), "skipped_unparsed": skipped_unparsed, "total": len(all_rows)}


def compute_reliability_metrics(root: Path = DEFAULT_ROOT, mode: str = "provisional") -> dict:
    """Compute operational and semantic reliability metrics from Reliability_Log & Reliability_Audit.

    mode='provisional': uses Human_Verdict if present, else Suggested_Verdict (never AI_Self_Verdict).
    mode='human_only' : uses ONLY Human_Verdict.
    """
    ev = root / "04_Evaluation"
    gt_path = root / "01_Dataset" / "Ground_Truth.csv"
    rel_log_path = ev / "Reliability_Log.csv"
    rel_audit_path = ev / "Reliability_Audit.csv"

    with gt_path.open("r", encoding="utf-8", newline="") as f:
        gt = {r["Question_ID"].strip(): r for r in csv.DictReader(f)}

    log_rows = []
    if rel_log_path.is_file():
        with rel_log_path.open("r", encoding="utf-8", newline="") as f:
            log_rows = list(csv.DictReader(f))

    audit_rows = []
    if rel_audit_path.is_file():
        with rel_audit_path.open("r", encoding="utf-8", newline="") as f:
            audit_rows = list(csv.DictReader(f))

    total_logged = len(log_rows)
    if total_logged == 0:
        return {
            "mode": mode,
            "planned_runs": 10,
            "completed_runs": 0,
            "evaluated_semantic_runs": 0,
            "json_validity_rate_pct": None,
            "schema_compliance_rate_pct": None,
            "complete_response_rate_pct": None,
            "mean_execution_time_sec": None,
            "min_execution_time_sec": None,
            "max_execution_time_sec": None,
            "mean_accuracy_pct": None,
            "min_accuracy_pct": None,
            "max_accuracy_pct": None,
            "sample_stdev_accuracy_pct": None,
            "exact_refusal_compliance_pct": None,
            "repeated_hallucination_count": 0,
            "per_run": [],
            "by_topic": {},
            "by_question": {},
        }

    # Operational metrics across logged reliability runs
    json_ok = sum(1 for r in log_rows if r.get("JSON_Valid", "").strip().lower() == "true")
    schema_ok = sum(1 for r in log_rows if r.get("Schema_Valid", "").strip().lower() == "true")
    complete_ok = sum(1 for r in log_rows if r.get("Questions_Received", "").strip() == "30")

    exec_times = []
    for r in log_rows:
        try:
            exec_times.append(float(r["Execution_Time"]))
        except (KeyError, ValueError, TypeError):
            pass

    # Group audit rows by Experiment_ID
    audit_by_exp = defaultdict(list)
    for ar in audit_rows:
        audit_by_exp[ar["Experiment_ID"].strip()].append(ar)

    per_run = []
    run_accuracies = []
    all_eval_items = []

    for lr in log_rows:
        eid = lr["Experiment_ID"].strip()
        items = audit_by_exp.get(eid, [])
        eval_pairs = []
        for it in items:
            hv = it.get("Human_Verdict", "").strip()
            sv = it.get("Suggested_Verdict", "").strip()
            v = hv if mode == "human_only" else (hv if hv else sv)
            if v in VERDICT_SCORES:
                eval_pairs.append((it, v))

        n_eval = len(eval_pairs)
        c_cnt = sum(1 for _, v in eval_pairs if v == "Correct")
        p_cnt = sum(1 for _, v in eval_pairs if v == "Partly correct")
        w_cnt = sum(1 for _, v in eval_pairs if v == "Wrong")
        u_cnt = sum(1 for _, v in eval_pairs if v == "Unverifiable")
        acc = pct(c_cnt, n_eval)
        wgt = pct(c_cnt + 0.5 * p_cnt, n_eval)
        if acc is not None:
            run_accuracies.append(acc)
        all_eval_items.extend(eval_pairs)

        per_run.append({
            "Experiment_ID": eid,
            "Run_Number": int(lr["Run_Number"]) if lr["Run_Number"].isdigit() else lr["Run_Number"],
            "Execution_Time_Sec": float(lr["Execution_Time"]) if lr.get("Execution_Time") else None,
            "JSON_Valid": lr.get("JSON_Valid") == "True",
            "Schema_Valid": lr.get("Schema_Valid") == "True",
            "Questions_Received": int(lr["Questions_Received"]) if lr.get("Questions_Received", "").isdigit() else 0,
            "Evaluated_Items": n_eval,
            "Correct": c_cnt,
            "Partly_Correct": p_cnt,
            "Wrong": w_cnt,
            "Unverifiable": u_cnt,
            "Accuracy_Pct": acc,
            "Weighted_Quality_Pct": wgt,
        })

    # Exact refusal compliance across all audit items for unsupported questions
    unsup_rows = [
        ar for ar in audit_rows if gt.get(ar.get("Question_ID", "").strip(), {}).get("Question_Type") == "Deliberately Unsupported"
    ]
    exact_ref_ok = sum(
        1 for ar in unsup_rows
        if ar.get("Raw_Answer", "").strip() == REFUSAL_TEXT
        and not [s.strip() for s in ar.get("Source_IDs", "").split(";") if s.strip()]
    )

    # Repeated hallucination frequency
    leak_count = sum(
        1 for ar, _ in all_eval_items if ar.get("External_Knowledge_Leakage", "").strip().lower().startswith("yes")
    )

    # Topic-wise reliability
    by_topic = {}
    for topic in ("STATISTICS", "SQL", "REGRESSION"):
        t_eval = [(ar, v) for ar, v in all_eval_items if ar.get("Topic") == topic]
        tn = len(t_eval)
        tc = sum(1 for _, v in t_eval if v == "Correct")
        tp = sum(1 for _, v in t_eval if v == "Partly correct")
        t_leak = sum(1 for ar, _ in t_eval if ar.get("External_Knowledge_Leakage", "").strip().lower().startswith("yes"))
        by_topic[topic] = {
            "Evaluated": tn,
            "Correct": tc,
            "Partly_Correct": tp,
            "Wrong": sum(1 for _, v in t_eval if v == "Wrong"),
            "Unverifiable": sum(1 for _, v in t_eval if v == "Unverifiable"),
            "Strict_Accuracy_Pct": pct(tc, tn),
            "Weighted_Quality_Pct": pct(tc + 0.5 * tp, tn),
            "External_Leakage_Count": t_leak,
        }

    # Question-wise correctness consistency vs exact raw-answer agreement
    by_q_raw = defaultdict(list)
    by_q_verdicts = defaultdict(list)
    for ar in audit_rows:
        qid = ar.get("Question_ID", "").strip()
        if qid:
            by_q_raw[qid].append(ar.get("Raw_Answer", "").strip())
    for ar, v in all_eval_items:
        by_q_verdicts[ar.get("Question_ID", "").strip()].append(v)

    by_question = {}
    for qid in sorted(gt.keys()):
        raws = by_q_raw.get(qid, [])
        verdicts = by_q_verdicts.get(qid, [])
        exact_agree_pct = None
        if raws:
            top_raw_cnt = Counter(raws).most_common(1)[0][1]
            exact_agree_pct = pct(top_raw_cnt, len(raws))

        corr_cons_pct = None
        verdict_agree_pct = None
        if verdicts:
            corr_cons_pct = pct(sum(1 for v in verdicts if v == "Correct"), len(verdicts))
            top_v_cnt = Counter(verdicts).most_common(1)[0][1]
            verdict_agree_pct = pct(top_v_cnt, len(verdicts))

        by_question[qid] = {
            "Raw_Responses_Count": len(raws),
            "Exact_Raw_Answer_Agreement_Pct": exact_agree_pct,
            "Evaluated_Count": len(verdicts),
            "Correctness_Consistency_Pct": corr_cons_pct,
            "Verdict_Agreement_Pct": verdict_agree_pct,
        }

    return {
        "mode": mode,
        "planned_runs": 10,
        "completed_runs": total_logged,
        "evaluated_semantic_runs": len(run_accuracies),
        "json_validity_rate_pct": pct(json_ok, total_logged),
        "schema_compliance_rate_pct": pct(schema_ok, total_logged),
        "complete_response_rate_pct": pct(complete_ok, total_logged),
        "mean_execution_time_sec": round(sum(exec_times) / len(exec_times), 2) if exec_times else None,
        "min_execution_time_sec": min(exec_times) if exec_times else None,
        "max_execution_time_sec": max(exec_times) if exec_times else None,
        "mean_accuracy_pct": round(sum(run_accuracies) / len(run_accuracies), 2) if run_accuracies else None,
        "min_accuracy_pct": min(run_accuracies) if run_accuracies else None,
        "max_accuracy_pct": max(run_accuracies) if run_accuracies else None,
        "sample_stdev_accuracy_pct": sample_stdev(run_accuracies),
        "exact_refusal_compliance_pct": pct(exact_ref_ok, len(unsup_rows)),
        "repeated_hallucination_count": leak_count,
        "per_run": per_run,
        "by_topic": by_topic,
        "by_question": by_question,
    }


def main():
    parser = argparse.ArgumentParser(description="Analyse SkillSpark AI reliability runs.")
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="Project root override.")
    parser.add_argument(
        "--extract",
        action="store_true",
        help="Consolidate parsed Reliability_Log runs into Reliability_Audit.csv before analysing.",
    )
    parser.add_argument("--json", action="store_true", help="Print JSON summary.")
    args = parser.parse_args()
    root = Path(args.root)

    if args.extract:
        ext = extract_reliability_to_audit(root)
        print(f"Reliability Audit Extraction: +{ext['added']} new, {ext['preserved']} preserved, {ext['total']} total.")

    prov = compute_reliability_metrics(root, mode="provisional")
    hum = compute_reliability_metrics(root, mode="human_only")

    if args.json:
        print(json.dumps({"provisional": prov, "human_confirmed": hum}, indent=2))
        return

    print("=== SkillSpark AI Reliability Analysis ===")
    print(f"Planned Runs          : {prov['planned_runs']}")
    print(f"Completed Logged Runs : {prov['completed_runs']}")
    if prov["completed_runs"] == 0:
        print("Status                : No reliability runs collected yet. Unperformed metrics remain pending.")
        return

    print(f"JSON Validity Rate    : {prov['json_validity_rate_pct']}%")
    print(f"Schema Compliance     : {prov['schema_compliance_rate_pct']}%")
    print(f"Complete Response Rate: {prov['complete_response_rate_pct']}%")
    print(
        f"Execution Time (s)    : mean={prov['mean_execution_time_sec']}s "
        f"(min={prov['min_execution_time_sec']}s, max={prov['max_execution_time_sec']}s)"
    )
    print(
        f"Provisional Accuracy  : mean={prov['mean_accuracy_pct']}% "
        f"(min={prov['min_accuracy_pct']}%, max={prov['max_accuracy_pct']}%, "
        f"sample SD={prov['sample_stdev_accuracy_pct']}%)"
    )
    print(
        f"Human-Confirmed Runs  : {hum['evaluated_semantic_runs']} evaluated "
        f"(mean={hum['mean_accuracy_pct']}%)"
    )
    print(f"Exact Refusal Compl.  : {prov['exact_refusal_compliance_pct']}%")
    print(f"Repeated Leakage Cnt  : {prov['repeated_hallucination_count']}")


if __name__ == "__main__":
    main()

