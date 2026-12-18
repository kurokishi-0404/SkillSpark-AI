#!/usr/bin/env python3
"""Consolidate saved SkillSpark AI responses into 04_Evaluation/Response_Audit.csv.

Joins post-execution ground truth from 01_Dataset/Ground_Truth.csv by Question_ID,
keeps manual review columns blank for newly extracted rows, preserves any
existing human evaluation entries, and prevents duplicate records.
"""

import argparse
import csv
import json
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[2]

AUDIT_HEADERS = [
    "Experiment_ID",
    "Model_Name",
    "Model_Category",
    "Reasoning_Effort",
    "Prompt_Version",
    "Run_Number",
    "Question_ID",
    "Topic",
    "Question_Type",
    "Difficulty",
    "Question",
    "Expected_Answer",
    "Raw_AI_Answer",
    "Expected_Source_IDs",
    "AI_Source_IDs",
    "AI_Self_Verdict",
    "AI_Verification_Reason",
    "AI_Corrected_Answer",
    "Independent_Verdict",
    "Reviewer_Comments",
    "Final_Corrected_Answer",
    "Score",
]


def load_ground_truth(root: Path) -> dict:
    """Load private Ground_Truth.csv keyed by Question_ID (post-execution only)."""
    gt_path = root / "01_Dataset" / "Ground_Truth.csv"
    gt = {}
    with gt_path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            gt[row["Question_ID"].strip()] = row
    return gt


def load_existing_audit_rows(audit_csv: Path) -> tuple:
    """Load existing Response_Audit.csv rows and track (Experiment_ID, Question_ID) keys."""
    rows = []
    seen_keys = set()
    if audit_csv.is_file() and audit_csv.stat().st_size > 0:
        with audit_csv.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                key = (row.get("Experiment_ID", "").strip(), row.get("Question_ID", "").strip())
                if key not in seen_keys:
                    seen_keys.add(key)
                    rows.append(row)
    return rows, seen_keys


def load_inclusion_flags(root: Path) -> dict:
    """Load Included ('Yes'/'No') flags from Experiment_Inclusion.csv if present."""
    inc_path = root / "04_Evaluation" / "Experiment_Inclusion.csv"
    if not inc_path.is_file():
        return {}
    flags = {}
    with inc_path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            eid = row.get("Experiment_ID", "").strip()
            if eid:
                flags[eid] = row.get("Included", "").strip().lower()
    return flags


def extract_all_responses(root: Path = DEFAULT_ROOT) -> dict:
    """Extract all included parsed responses listed in Experiment_Log.csv into Response_Audit.csv."""
    log_csv = root / "04_Evaluation" / "Experiment_Log.csv"
    audit_csv = root / "04_Evaluation" / "Response_Audit.csv"

    if not log_csv.is_file():
        raise FileNotFoundError(f"Experiment log not found: {log_csv}")

    gt = load_ground_truth(root)
    inclusion_flags = load_inclusion_flags(root)
    raw_existing_rows, _ = load_existing_audit_rows(audit_csv)
    # Retain only rows belonging to included experiments (or all if no inclusion table exists)
    existing_rows = []
    seen_keys = set()
    for r in raw_existing_rows:
        eid = r.get("Experiment_ID", "").strip()
        if inclusion_flags and inclusion_flags.get(eid, "no") != "yes":
            continue
        key = (eid, r.get("Question_ID", "").strip())
        if key not in seen_keys:
            seen_keys.add(key)
            if r.get("Reasoning_Effort"):
                r["Reasoning_Effort"] = r["Reasoning_Effort"].strip().capitalize()
            if r.get("Model_Category"):
                r["Model_Category"] = r["Model_Category"].strip().capitalize()
            existing_rows.append(r)
    added_count = 0
    skipped_existing = 0
    skipped_unparsed = 0
    skipped_excluded = 0

    with log_csv.open("r", encoding="utf-8", newline="") as f:
        log_rows = list(csv.DictReader(f))

    new_rows = []
    for exp in log_rows:
        exp_id = exp.get("Experiment_ID", "").strip()
        if inclusion_flags and inclusion_flags.get(exp_id, "no") != "yes":
            skipped_excluded += 1
            continue
        parsed_rel = exp.get("Parsed_Response_File", "").strip()
        if not parsed_rel:
            skipped_unparsed += 1
            continue

        parsed_path = root / parsed_rel
        if not parsed_path.is_file():
            skipped_unparsed += 1
            continue

        data = json.loads(parsed_path.read_text(encoding="utf-8"))
        topics = data.get("topics", [])
        if not isinstance(topics, list):
            continue

        for t_obj in topics:
            if not isinstance(t_obj, dict):
                continue
            items = t_obj.get("items", [])
            if not isinstance(items, list):
                continue

            for item in items:
                if not isinstance(item, dict):
                    continue
                qid = str(item.get("question_id", "")).strip()
                if not qid:
                    continue

                key = (exp_id, qid)
                if key in seen_keys:
                    # Preserve already-extracted & potentially manually reviewed rows untouched
                    skipped_existing += 1
                    continue

                seen_keys.add(key)
                gt_row = gt.get(qid, {})
                ai_sids = item.get("source_ids", [])
                if isinstance(ai_sids, list):
                    ai_sids_str = "; ".join(str(s).strip() for s in ai_sids)
                else:
                    ai_sids_str = str(ai_sids)

                corr_val = item.get("corrected_answer")
                corr_str = "" if corr_val is None else str(corr_val)

                new_rows.append({
                    "Experiment_ID": exp_id,
                    "Model_Name": exp.get("Exact_Model_Name", "").strip(),
                    "Model_Category": exp.get("Model_Category", "").strip().capitalize(),
                    "Reasoning_Effort": exp.get("Reasoning_Effort", "").strip().capitalize(),
                    "Prompt_Version": exp.get("Prompt_Version", "").strip().upper(),
                    "Run_Number": exp.get("Run_Number", "").strip(),
                    "Question_ID": qid,
                    "Topic": gt_row.get("Topic", t_obj.get("topic", "")),
                    "Question_Type": gt_row.get("Question_Type", ""),
                    "Difficulty": gt_row.get("Difficulty", ""),
                    "Question": gt_row.get("Question", str(item.get("question", ""))),
                    "Expected_Answer": gt_row.get("Expected_Answer", ""),
                    "Raw_AI_Answer": str(item.get("raw_answer", "")),
                    "Expected_Source_IDs": gt_row.get("Expected_Source_IDs", ""),
                    "AI_Source_IDs": ai_sids_str,
                    "AI_Self_Verdict": str(item.get("verdict", "")),
                    "AI_Verification_Reason": str(item.get("reason", "")),
                    "AI_Corrected_Answer": corr_str,
                    # Always leave independent human evaluation columns blank for new rows
                    "Independent_Verdict": "",
                    "Reviewer_Comments": "",
                    "Final_Corrected_Answer": "",
                    "Score": "",
                })
                added_count += 1

    # Write combined existing (preserved) + new rows
    all_rows = existing_rows + new_rows
    audit_csv.parent.mkdir(parents=True, exist_ok=True)
    with audit_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=AUDIT_HEADERS)
        writer.writeheader()
        writer.writerows(all_rows)

    return {
        "added_rows": added_count,
        "preserved_existing_rows": skipped_existing,
        "skipped_excluded_experiments": skipped_excluded,
        "skipped_unparsed_experiments": skipped_unparsed,
        "total_audit_rows": len(all_rows),
    }


def main():
    parser = argparse.ArgumentParser(
        description="Extract saved experiment JSON outputs into 04_Evaluation/Response_Audit.csv."
    )
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="Optional project root override.")
    args = parser.parse_args()

    stats = extract_all_responses(root=Path(args.root))
    print("=== SkillSpark AI – Response Extraction Summary ===")
    print(f"Newly Extracted Rows     : {stats['added_rows']}")
    print(f"Preserved Existing Rows  : {stats['preserved_existing_rows']}")
    print(f"Skipped Excluded Runs    : {stats['skipped_excluded_experiments']}")
    print(f"Skipped Unparsed Runs    : {stats['skipped_unparsed_experiments']}")
    print(f"Total Rows in Audit CSV  : {stats['total_audit_rows']}")


if __name__ == "__main__":
    main()

