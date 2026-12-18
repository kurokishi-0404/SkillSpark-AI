#!/usr/bin/env python3
"""Record a manually collected AI model response for SkillSpark AI.

Reads raw text from 03_Model_Outputs/Incoming_Response.txt, saves an exact
raw backup, validates JSON/schema via validate_response.py, saves parsed JSON
without overwriting existing files, and appends metadata to Experiment_Log.csv.
"""

import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

# Resolve paths relative to this script so it works from any working directory
TOOLS_DIR = Path(__file__).resolve().parent
DEFAULT_ROOT = TOOLS_DIR.parents[1]
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from validate_response import print_validation_summary, validate_raw_text  # noqa: E402

LOG_HEADERS = [
    "Experiment_ID",
    "Timestamp",
    "Platform",
    "Exact_Model_Name",
    "Reasoning_Effort",
    "Access_Tier",
    "Model_Category",
    "Prompt_Version",
    "Run_Number",
    "Experiment_Type",
    "Execution_Time_Seconds",
    "Expected_Questions",
    "Received_Questions",
    "Missing_Questions",
    "Duplicate_Questions",
    "JSON_Valid",
    "Schema_Valid",
    "Response_Complete",
    "Raw_Response_File",
    "Parsed_Response_File",
    "Screenshot_File",
    "Notes",
]


def compute_sha256(text: str) -> str:
    """Compute SHA-256 hex digest of stripped response text for duplicate detection."""
    return hashlib.sha256(text.strip().encode("utf-8")).hexdigest()


def find_duplicate_raw_responses(raw_text: str, root: Path) -> tuple:
    """Return (sha256_hex, list_of_matching_relative_paths) in Raw_Responses/."""
    digest = compute_sha256(raw_text)
    raw_dir = root / "03_Model_Outputs" / "Raw_Responses"
    matches = []
    if raw_dir.is_dir():
        for p in sorted(raw_dir.glob("*.txt")):
            if compute_sha256(p.read_text(encoding="utf-8")) == digest:
                matches.append(str(p.relative_to(root)))
    return digest, matches


def unique_path(directory: Path, stem: str, suffix: str) -> Path:
    """Return a non-colliding file path by appending _2, _3, ... if needed."""
    directory.mkdir(parents=True, exist_ok=True)
    candidate = directory / f"{stem}{suffix}"
    counter = 2
    while candidate.exists():
        candidate = directory / f"{stem}_{counter}{suffix}"
        counter += 1
    return candidate


def next_experiment_id(log_csv: Path) -> str:
    """Generate the next unique EXP-NNN identifier from Experiment_Log.csv."""
    existing = set()
    if log_csv.is_file():
        with log_csv.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                if row.get("Experiment_ID"):
                    existing.add(row["Experiment_ID"].strip())
    idx = 1
    while f"EXP-{idx:03d}" in existing:
        idx += 1
    return f"EXP-{idx:03d}"


def build_base_name(model_category: str, prompt_version: str, experiment_type: str, run_number: int) -> str:
    """Build standard filename stem (e.g., Fast_V1_Run01 or Reliability_Run01)."""
    if experiment_type == "Reliability":
        return f"Reliability_Run{run_number:02d}"
    return f"{model_category}_{prompt_version}_Run{run_number:02d}"


def validate_execution_time(value_str: str) -> float:
    """Parse and validate a positive numeric execution time in seconds."""
    try:
        seconds = float(str(value_str).strip())
    except ValueError as exc:
        raise ValueError("Execution time must be a valid number in seconds.") from exc
    if seconds <= 0:
        raise ValueError("Execution time must be greater than 0 seconds.")
    return round(seconds, 2)


def record_experiment(
    platform: str,
    exact_model_name: str,
    reasoning_effort: str,
    access_tier: str,
    model_category: str,
    prompt_version: str,
    experiment_type: str,
    run_number: int,
    execution_time_seconds: float,
    screenshot_file: str = "",
    notes: str = "",
    root: Path = DEFAULT_ROOT,
    allow_duplicate: bool = False,
) -> dict:
    """Validate, archive, and log one experiment from Incoming_Response.txt."""
    incoming_path = root / "03_Model_Outputs" / "Incoming_Response.txt"
    if not incoming_path.is_file():
        raise FileNotFoundError(f"Incoming response file not found: {incoming_path}")

    raw_text = incoming_path.read_text(encoding="utf-8")
    if not raw_text.strip():
        raise ValueError(
            "Incoming_Response.txt is empty. Paste the AI response and save the file first."
        )

    digest, dup_matches = find_duplicate_raw_responses(raw_text, root)
    if dup_matches and not allow_duplicate:
        raise ValueError(
            f"Duplicate SHA-256 ({digest[:12]}...) matches existing raw file(s): "
            f"{', '.join(dup_matches)}. Use allow_duplicate=True only for legitimate "
            "identical AI responses during reliability testing."
        )

    # Validate metadata options
    model_category = model_category.strip().capitalize()
    if model_category not in ("Fast", "Reasoning"):
        raise ValueError("Model_Category must be 'Fast' or 'Reasoning'.")

    prompt_version = prompt_version.strip().upper()
    if prompt_version not in ("V1", "V2", "V3"):
        raise ValueError("Prompt_Version must be 'V1', 'V2', or 'V3'.")

    experiment_type = experiment_type.strip().capitalize()
    if experiment_type not in ("Comparison", "Reliability"):
        raise ValueError("Experiment_Type must be 'Comparison' or 'Reliability'.")

    if int(run_number) < 1:
        raise ValueError("Run_Number must be at least 1.")
    run_number = int(run_number)

    exec_seconds = validate_execution_time(str(execution_time_seconds))

    # Generate ID, timestamp, and non-colliding raw archive path FIRST
    log_csv = root / "04_Evaluation" / "Experiment_Log.csv"
    exp_id = next_experiment_id(log_csv)
    timestamp = datetime.now().isoformat(timespec="seconds")
    base_name = build_base_name(model_category, prompt_version, experiment_type, run_number)

    raw_dir = root / "03_Model_Outputs" / "Raw_Responses"
    raw_file = unique_path(raw_dir, f"{exp_id}_{base_name}_raw", ".txt")
    raw_file.write_text(raw_text, encoding="utf-8")

    # Validate raw text (note: Incoming_Response.txt is intentionally NOT cleared)
    report = validate_raw_text(
        raw_text,
        prompt_version=prompt_version,
        mode="TEST",
        root=root,
    )

    note_parts = [notes.strip()] if notes and notes.strip() else []
    if dup_matches and allow_duplicate:
        note_parts.append(
            f"Explicit duplicate override (SHA-256 {digest[:12]}... matches {', '.join(dup_matches)})."
        )
    if report["code_fence_removed"]:
        note_parts.append("Markdown code fences stripped before JSON parsing.")
    if report.get("compliance_issues"):
        note_parts.append(f"Prompt compliance issues ({len(report['compliance_issues'])}); review required.")
    elif report.get("flagged_for_review"):
        note_parts.append(f"Empty/refusal citations flagged for review ({len(report['flagged_for_review'])} items).")

    parsed_file_rel = ""
    if report["json_valid"] and report["parsed_data"] is not None:
        if report["schema_valid"] and report["response_complete"]:
            if experiment_type == "Reliability":
                target_dir = root / "03_Model_Outputs" / "Reliability_Runs"
            elif model_category == "Fast":
                target_dir = root / "03_Model_Outputs" / "Fast_Model"
            else:
                target_dir = root / "03_Model_Outputs" / "Reasoning_Model"
        else:
            # Valid JSON but incomplete/schema issues -> place in Failed_Runs to protect clean folders
            target_dir = root / "03_Model_Outputs" / "Failed_Runs"
            note_parts.append("JSON parsed but failed schema/completeness check; saved in Failed_Runs.")

        parsed_file = unique_path(target_dir, base_name, ".json")
        parsed_file.write_text(
            json.dumps(report["parsed_data"], indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        parsed_file_rel = str(parsed_file.relative_to(root))
    else:
        # Invalid JSON -> save failed copy in Failed_Runs without deleting Raw_Responses copy
        failed_dir = root / "03_Model_Outputs" / "Failed_Runs"
        failed_file = unique_path(failed_dir, f"{exp_id}_{base_name}_FAILED", ".txt")
        failed_file.write_text(raw_text, encoding="utf-8")
        note_parts.append(
            f"JSON parsing failed ({report['structural_errors'][0] if report['structural_errors'] else 'error'}); "
            f"preserved in {failed_file.relative_to(root)}."
        )

    # Append row to Experiment_Log.csv (create header if missing)
    log_csv.parent.mkdir(parents=True, exist_ok=True)
    write_header = not log_csv.is_file() or log_csv.stat().st_size == 0
    row_data = {
        "Experiment_ID": exp_id,
        "Timestamp": timestamp,
        "Platform": platform.strip(),
        "Exact_Model_Name": exact_model_name.strip(),
        "Reasoning_Effort": reasoning_effort.strip(),
        "Access_Tier": access_tier.strip(),
        "Model_Category": model_category,
        "Prompt_Version": prompt_version,
        "Run_Number": run_number,
        "Experiment_Type": experiment_type,
        "Execution_Time_Seconds": exec_seconds,
        "Expected_Questions": report["expected_questions"],
        "Received_Questions": report["received_questions"],
        "Missing_Questions": "; ".join(report["missing_questions"]),
        "Duplicate_Questions": "; ".join(report["duplicate_questions"]),
        "JSON_Valid": report["json_valid"],
        "Schema_Valid": report["schema_valid"],
        "Response_Complete": report["response_complete"],
        "Raw_Response_File": str(raw_file.relative_to(root)),
        "Parsed_Response_File": parsed_file_rel,
        "Screenshot_File": screenshot_file.strip(),
        "Notes": " | ".join(note_parts),
    }

    with log_csv.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=LOG_HEADERS)
        if write_header:
            writer.writeheader()
        writer.writerow(row_data)

    return {"log_row": row_data, "validation_report": report}


def prompt_non_empty(label: str) -> str:
    while True:
        val = input(f"{label}: ").strip()
        if val:
            return val
        print("  Value cannot be empty. Please try again.")


def prompt_choice(label: str, options: list) -> str:
    opts_display = "/".join(options)
    lookup = {o.lower(): o for o in options}
    while True:
        val = input(f"{label} ({opts_display}): ").strip().lower()
        if val in lookup:
            return lookup[val]
        print(f"  Invalid choice. Enter one of: {opts_display}")


def interactive_main(root: Path = DEFAULT_ROOT):
    print("=== SkillSpark AI – Record Experiment Run ===")
    incoming_path = root / "03_Model_Outputs" / "Incoming_Response.txt"
    if not incoming_path.is_file() or not incoming_path.read_text(encoding="utf-8").strip():
        print(f"ERROR: {incoming_path} is empty or missing.")
        print("Paste the complete AI response into Incoming_Response.txt, save it, and re-run.")
        sys.exit(1)

    raw_text = incoming_path.read_text(encoding="utf-8")
    digest, dup_matches = find_duplicate_raw_responses(raw_text, root)
    allow_dup = False
    print(f"Incoming SHA-256 : {digest}")
    if dup_matches:
        print("\nWARNING: Incoming_Response.txt is identical to existing raw response(s):")
        for m in dup_matches:
            print(f"  - {m}")
        print("Did you forget to paste or save the new AI response into Incoming_Response.txt?")
        confirm = input(
            "Proceed anyway? (Type 'yes' ONLY for a legitimate identical reliability run): "
        ).strip().lower()
        if confirm != "yes":
            print("Recording cancelled. Update and save Incoming_Response.txt, then re-run.")
            sys.exit(1)
        allow_dup = True

    platform = prompt_non_empty("1. Platform name (e.g., ChatGPT, Gemini)")
    exact_model = prompt_non_empty("2. Exact AI model name")
    reasoning_effort = prompt_non_empty("3. Reasoning effort or mode (e.g., Default, Thinking)")
    access_tier = prompt_non_empty("4. Access tier (e.g., Free)")
    model_cat = prompt_choice("5. Model category", ["Fast", "Reasoning"])
    prompt_ver = prompt_choice("6. Prompt version", ["V1", "V2", "V3"])
    exp_type = prompt_choice("7. Experiment type", ["Comparison", "Reliability"])

    while True:
        run_str = input("8. Run number (e.g., 1): ").strip()
        if run_str.isdigit() and int(run_str) >= 1:
            run_num = int(run_str)
            break
        print("  Enter a positive integer (1, 2, 3, ...).")

    while True:
        time_str = input("9. Execution time in seconds (e.g., 18.4): ").strip()
        try:
            exec_time = validate_execution_time(time_str)
            break
        except ValueError as err:
            print(f"  {err}")

    screenshot = input("10. Screenshot filename (optional, press Enter to skip): ").strip()
    notes = input("11. Additional notes (optional, press Enter to skip): ").strip()

    result = record_experiment(
        platform=platform,
        exact_model_name=exact_model,
        reasoning_effort=reasoning_effort,
        access_tier=access_tier,
        model_category=model_cat,
        prompt_version=prompt_ver,
        experiment_type=exp_type,
        run_number=run_num,
        execution_time_seconds=exec_time,
        screenshot_file=screenshot,
        notes=notes,
        root=root,
        allow_duplicate=allow_dup,
    )

    row = result["log_row"]
    report = result["validation_report"]
    print("\n--- Run Recorded ---")
    print(f"Experiment ID  : {row['Experiment_ID']}")
    print(f"Raw Archived   : {row['Raw_Response_File']}")
    print(f"Parsed Saved   : {row['Parsed_Response_File'] or '(Not saved - invalid JSON)'}")
    print(f"Logged To      : 04_Evaluation/Experiment_Log.csv")
    print()
    print_validation_summary(report)
    print("\nReminder: Incoming_Response.txt was preserved untouched (not auto-cleared).")


def main():
    parser = argparse.ArgumentParser(description="Record an AI experiment run from Incoming_Response.txt.")
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="Optional project root override.")
    args = parser.parse_args()
    interactive_main(root=Path(args.root))


if __name__ == "__main__":
    main()

