#!/usr/bin/env python3
"""Simplified recording utility for SkillSpark AI 10-run reliability testing.

Auto-populates fixed configuration (Gemini Hydrogen Low, Free, Fast, V3,
Reliability), detects the next run number, checks Incoming_Response.txt for
staleness and SHA-256 duplicates, validates with validator v1.1.0, and logs to
both Experiment_Log.csv and Reliability_Log.csv without altering comparison runs.
"""

import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
DEFAULT_ROOT = TOOLS_DIR.parents[1]
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from record_run import (  # noqa: E402
    find_duplicate_raw_responses,
    record_experiment,
    validate_execution_time,
)
from validate_response import print_validation_summary  # noqa: E402

RELIABILITY_DEFAULTS = {
    "Platform": "Gemini",
    "Model": "Hydrogen",
    "Reasoning_Effort": "Low",
    "Access_Tier": "Free",
    "Model_Category": "Fast",
    "Prompt_Version": "V3",
    "Experiment_Type": "Reliability",
}

RELIABILITY_LOG_HEADERS = [
    "Experiment_ID",
    "Run_Number",
    "Timestamp",
    "Platform",
    "Model",
    "Reasoning_Effort",
    "Prompt_Version",
    "Execution_Time",
    "Questions_Received",
    "JSON_Valid",
    "Schema_Valid",
    "Prompt_Compliant",
    "Duplicate_Response",
    "Fresh_Execution_Confirmed",
    "Semantic_Review_Status",
    "Raw_Response_Path",
    "Parsed_Response_Path",
    "Notes",
]


def next_reliability_run_number(root: Path = DEFAULT_ROOT) -> int:
    """Detect the next available reliability run number (1..10+)."""
    used = set()
    rel_csv = root / "04_Evaluation" / "Reliability_Log.csv"
    if rel_csv.is_file():
        with rel_csv.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                rn = row.get("Run_Number", "").strip()
                if rn.isdigit():
                    used.add(int(rn))

    exp_csv = root / "04_Evaluation" / "Experiment_Log.csv"
    if exp_csv.is_file():
        with exp_csv.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                if row.get("Experiment_Type", "").strip().lower() == "reliability":
                    rn = row.get("Run_Number", "").strip()
                    if rn.isdigit():
                        used.add(int(rn))

    return (max(used) + 1) if used else 1


def latest_recorded_timestamp(root: Path = DEFAULT_ROOT):
    """Return the most recent ISO timestamp across Experiment_Log.csv and Reliability_Log.csv."""
    timestamps = []
    for rel_path in ("04_Evaluation/Experiment_Log.csv", "04_Evaluation/Reliability_Log.csv"):
        p = root / rel_path
        if p.is_file():
            with p.open("r", encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f):
                    ts = row.get("Timestamp", "").strip()
                    if ts:
                        try:
                            timestamps.append(datetime.fromisoformat(ts))
                        except ValueError:
                            pass
    return max(timestamps) if timestamps else None


def check_incoming_staleness(root: Path = DEFAULT_ROOT) -> tuple:
    """Check whether Incoming_Response.txt has not been modified since the last recording.

    Returns (is_stale: bool, incoming_mtime: datetime, last_recorded_dt: datetime | None).
    """
    incoming_path = root / "03_Model_Outputs" / "Incoming_Response.txt"
    if not incoming_path.is_file():
        raise FileNotFoundError(f"Incoming response file not found: {incoming_path}")
    mtime_dt = datetime.fromtimestamp(incoming_path.stat().st_mtime)
    last_dt = latest_recorded_timestamp(root)
    is_stale = bool(last_dt is not None and mtime_dt <= last_dt)
    return is_stale, mtime_dt, last_dt


def record_reliability_run(
    execution_time_seconds: float,
    screenshot_file: str = "",
    notes: str = "",
    fresh_execution_confirmed: bool = False,
    allow_duplicate: bool = False,
    allow_stale: bool = False,
    access_tier: str = RELIABILITY_DEFAULTS["Access_Tier"],
    root: Path = DEFAULT_ROOT,
) -> dict:
    """Validate, archive, and log one reliability run to Experiment_Log & Reliability_Log."""
    if not fresh_execution_confirmed:
        raise ValueError("Fresh execution confirmation is required before recording a reliability run.")

    incoming_path = root / "03_Model_Outputs" / "Incoming_Response.txt"
    if not incoming_path.is_file():
        raise FileNotFoundError(f"Incoming response file not found: {incoming_path}")

    raw_text = incoming_path.read_text(encoding="utf-8")
    if not raw_text.strip():
        raise ValueError("Incoming_Response.txt is empty. Paste the AI response and save first.")

    is_stale, mtime_dt, last_dt = check_incoming_staleness(root)
    if is_stale and not allow_stale:
        raise ValueError(
            f"Incoming_Response.txt (modified {mtime_dt.isoformat(timespec='seconds')}) "
            f"has not been updated since the previous recording ({last_dt.isoformat(timespec='seconds')}). "
            "Save the new response first or pass allow_stale=True."
        )

    digest, dup_matches = find_duplicate_raw_responses(raw_text, root)
    is_duplicate = len(dup_matches) > 0
    run_number = next_reliability_run_number(root)

    # Reuse record_experiment from record_run.py to archive raw text, validate, save JSON/failed, and log EXP-ID
    rec = record_experiment(
        platform=RELIABILITY_DEFAULTS["Platform"],
        exact_model_name=RELIABILITY_DEFAULTS["Model"],
        reasoning_effort=RELIABILITY_DEFAULTS["Reasoning_Effort"],
        access_tier=access_tier,
        model_category=RELIABILITY_DEFAULTS["Model_Category"],
        prompt_version=RELIABILITY_DEFAULTS["Prompt_Version"],
        experiment_type=RELIABILITY_DEFAULTS["Experiment_Type"],
        run_number=run_number,
        execution_time_seconds=execution_time_seconds,
        screenshot_file=screenshot_file,
        notes=notes,
        root=root,
        allow_duplicate=allow_duplicate,
    )

    exp_row = rec["log_row"]
    report = rec["validation_report"]

    if not report["json_valid"]:
        sem_status = "Failed Attempt (Invalid JSON)"
    elif not report["response_complete"]:
        sem_status = "Failed Attempt (Incomplete Response)"
    else:
        sem_status = "Pending Semantic Evaluation"

    rel_csv = root / "04_Evaluation" / "Reliability_Log.csv"
    rel_csv.parent.mkdir(parents=True, exist_ok=True)
    write_header = not rel_csv.is_file() or rel_csv.stat().st_size == 0

    rel_row = {
        "Experiment_ID": exp_row["Experiment_ID"],
        "Run_Number": run_number,
        "Timestamp": exp_row["Timestamp"],
        "Platform": RELIABILITY_DEFAULTS["Platform"],
        "Model": RELIABILITY_DEFAULTS["Model"],
        "Reasoning_Effort": RELIABILITY_DEFAULTS["Reasoning_Effort"],
        "Prompt_Version": RELIABILITY_DEFAULTS["Prompt_Version"],
        "Execution_Time": exp_row["Execution_Time_Seconds"],
        "Questions_Received": exp_row["Received_Questions"],
        "JSON_Valid": report["json_valid"],
        "Schema_Valid": report["schema_valid"],
        "Prompt_Compliant": report["prompt_compliant"],
        "Duplicate_Response": is_duplicate,
        "Fresh_Execution_Confirmed": fresh_execution_confirmed,
        "Semantic_Review_Status": sem_status,
        "Raw_Response_Path": exp_row["Raw_Response_File"],
        "Parsed_Response_Path": exp_row["Parsed_Response_File"],
        "Notes": exp_row["Notes"],
    }

    with rel_csv.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=RELIABILITY_LOG_HEADERS)
        if write_header:
            writer.writeheader()
        writer.writerow(rel_row)

    return {"reliability_row": rel_row, "experiment_row": exp_row, "validation_report": report, "sha256": digest}


def interactive_main(root: Path = DEFAULT_ROOT, access_tier: str = RELIABILITY_DEFAULTS["Access_Tier"]):
    print("=== SkillSpark AI – Record Reliability Run ===")
    run_num = next_reliability_run_number(root)
    print(
        f"Auto-Config : {RELIABILITY_DEFAULTS['Platform']} {RELIABILITY_DEFAULTS['Model']} "
        f"({RELIABILITY_DEFAULTS['Reasoning_Effort']}, {RELIABILITY_DEFAULTS['Access_Tier']}) | "
        f"{RELIABILITY_DEFAULTS['Prompt_Version']} | Reliability Run #{run_num}"
    )
    if run_num > 10:
        print(f"NOTE: 10 planned reliability runs already logged; recording additional Run #{run_num}.")

    incoming_path = root / "03_Model_Outputs" / "Incoming_Response.txt"
    if not incoming_path.is_file() or not incoming_path.read_text(encoding="utf-8").strip():
        print(f"ERROR: {incoming_path} is empty or missing.")
        print("Paste the new Gemini Hydrogen V3 response, press Cmd+S, and re-run.")
        sys.exit(1)

    # Check staleness
    is_stale, mtime_dt, last_dt = check_incoming_staleness(root)
    allow_stale = False
    if is_stale:
        print(
            f"\nWARNING: Incoming_Response.txt (modified {mtime_dt.isoformat(timespec='seconds')}) "
            f"is NOT newer than the previous recording ({last_dt.isoformat(timespec='seconds')})."
        )
        print("Did you forget to paste the new response and press Cmd+S?")
        ans = input("Proceed anyway? [yes/no]: ").strip().lower()
        if ans != "yes":
            print("Cancelled. Save the new response in Incoming_Response.txt and re-run.")
            sys.exit(1)
        allow_stale = True

    # Check SHA-256 duplicates
    raw_text = incoming_path.read_text(encoding="utf-8")
    digest, dup_matches = find_duplicate_raw_responses(raw_text, root)
    allow_dup = False
    print(f"Incoming SHA-256 : {digest}")
    if dup_matches:
        print("\nWARNING: Incoming_Response.txt matches existing raw response(s):")
        for m in dup_matches:
            print(f"  - {m}")
        ans = input(
            "Is this a genuine repeated identical AI output? Confirm to proceed [yes/no]: "
        ).strip().lower()
        if ans != "yes":
            print("Cancelled. Update and save Incoming_Response.txt before re-running.")
            sys.exit(1)
        allow_dup = True

    # Ask only the 4 required inputs
    while True:
        time_str = input("1. Execution time in seconds (e.g., 38.5): ").strip()
        try:
            exec_time = validate_execution_time(time_str)
            break
        except ValueError as err:
            print(f"  {err}")

    screenshot = input("2. Screenshot filename (optional, press Enter to skip): ").strip()
    notes = input("3. Additional notes (optional, press Enter to skip): ").strip()
    fresh_ans = input("4. Confirm this is a fresh Gemini Hydrogen Low V3 execution [yes/no]: ").strip().lower()
    if fresh_ans != "yes":
        print("Cancelled: Fresh execution confirmation ('yes') is required.")
        sys.exit(1)

    res = record_reliability_run(
        execution_time_seconds=exec_time,
        screenshot_file=screenshot,
        notes=notes,
        fresh_execution_confirmed=True,
        allow_duplicate=allow_dup,
        allow_stale=allow_stale,
        access_tier=access_tier,
        root=root,
    )

    rrow = res["reliability_row"]
    print("\n--- Reliability Run Recorded ---")
    print(f"Experiment ID  : {rrow['Experiment_ID']} (Reliability Run #{rrow['Run_Number']})")
    print(f"Raw Archived   : {rrow['Raw_Response_Path']}")
    print(f"Parsed Saved   : {rrow['Parsed_Response_Path'] or '(Not saved - invalid JSON)'}")
    print(f"Semantic Status: {rrow['Semantic_Review_Status']}")
    print("Logged To      : 04_Evaluation/Experiment_Log.csv & 04_Evaluation/Reliability_Log.csv")
    print()
    print_validation_summary(res["validation_report"])
    print("\nReminder: Incoming_Response.txt was preserved untouched (not auto-cleared).")


def main():
    parser = argparse.ArgumentParser(description="Record a SkillSpark AI reliability run.")
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="Optional project root override.")
    parser.add_argument(
        "--access-tier",
        default=RELIABILITY_DEFAULTS["Access_Tier"],
        help="Optional access tier override (default: Free; e.g., Plus if run on Plus tier).",
    )
    args = parser.parse_args()
    interactive_main(root=Path(args.root), access_tier=args.access_tier)


if __name__ == "__main__":
    main()

