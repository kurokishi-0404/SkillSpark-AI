#!/usr/bin/env python3
"""Validate SkillSpark AI JSON responses against the Master Prompt schema.

Separates four validation layers:
  1. JSON syntax validity (json_valid)
  2. Structural schema validity & completeness (schema_valid, response_complete)
  3. Prompt-specific compliance (prompt_compliant, compliance_issues, flagged_for_review)
  4. Semantic correctness (NOT evaluated here; requires offline Ground_Truth.csv review)

Uses only 01_Dataset/Source_Notes.csv and 01_Dataset/Test_Questions.csv.
"""

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

VALIDATOR_VERSION = "1.1.0"

# Resolve SkillSpark-AI project root dynamically relative to this script's path
DEFAULT_ROOT = Path(__file__).resolve().parents[2]

VALID_VERDICTS = {"Correct", "Partly correct", "Wrong", "Unverifiable"}
EXPECTED_TOPICS = {"STATISTICS", "SQL", "REGRESSION"}
REFUSAL_TEXT = "Information not available in the provided notes."


def load_reference_metadata(root: Path):
    """Load valid source IDs and expected TEST questions from 01_Dataset."""
    source_ids = set()
    source_csv = root / "01_Dataset" / "Source_Notes.csv"
    with source_csv.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            source_ids.add(row["Source_ID"].strip())

    questions = {}
    questions_csv = root / "01_Dataset" / "Test_Questions.csv"
    with questions_csv.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            qid = row["Question_ID"].strip()
            questions[qid] = {
                "topic": row["Topic"].strip(),
                "question": row["Question"].strip(),
            }
    return source_ids, questions


def strip_markdown_fences(raw_text: str):
    """Detect and strip outer Markdown code fences if the AI included them.

    Returns (cleaned_text, code_fence_removed: bool).
    """
    stripped = raw_text.strip()
    fence_pattern = re.compile(r"^```(?:json|JSON)?\s*\n(.*?)\n```\s*$", re.DOTALL)
    match = fence_pattern.match(stripped)
    if match:
        return match.group(1).strip(), True
    return stripped, False


def validate_raw_text(
    raw_text: str,
    prompt_version: str = "V3",
    mode: str = "TEST",
    root: Path = DEFAULT_ROOT,
):
    """Validate raw AI output text across syntax, schema, and version compliance."""
    prompt_version = prompt_version.upper().strip()
    mode = mode.upper().strip()
    valid_source_ids, expected_questions = load_reference_metadata(root)

    report = {
        "validator_version": VALIDATOR_VERSION,
        "prompt_version": prompt_version,
        "json_valid": False,
        "schema_valid": False,
        "response_complete": False,
        "prompt_compliant": False,
        "code_fence_removed": False,
        "expected_questions": 30 if mode == "TEST" else 0,
        "received_questions": 0,
        "missing_questions": [],
        "duplicate_questions": [],
        "unexpected_questions": [],
        "structural_errors": [],
        "compliance_issues": [],
        "flagged_for_review": [],
        "citation_warnings": [],
        "wording_mismatches": [],
        "parsed_data": None,
    }

    if not raw_text or not raw_text.strip():
        report["structural_errors"].append("Response text is empty.")
        return report

    cleaned_text, fence_removed = strip_markdown_fences(raw_text)
    report["code_fence_removed"] = fence_removed
    if fence_removed:
        report["compliance_issues"].append(
            "Markdown code fence detected and stripped before JSON parsing (FORMAT requires JSON only)."
        )

    # Layer 1: JSON syntax validation
    try:
        data = json.loads(cleaned_text)
    except json.JSONDecodeError as exc:
        report["structural_errors"].append(f"Invalid JSON syntax: {exc}")
        return report

    if not isinstance(data, dict):
        report["structural_errors"].append("Top-level JSON value must be an object.")
        return report

    report["json_valid"] = True
    report["parsed_data"] = data

    # Handle structured error JSON defined in Master Prompt FORMAT
    if "error" in data and "topics" not in data:
        report["structural_errors"].append(
            f"Model returned an input-error object: {data.get('error')}"
        )
        return report

    # Layer 2: Structural schema validation
    for key in ("notice", "mode", "topics", "teacher_approval"):
        if key not in data:
            report["structural_errors"].append(f"Missing top-level field: '{key}'.")

    if "notice" in data and (not isinstance(data["notice"], str) or not data["notice"].strip()):
        report["structural_errors"].append("Field 'notice' must be a non-empty string.")

    teacher_app = data.get("teacher_approval")
    if teacher_app != "PENDING_TEACHER_REVIEW":
        report["structural_errors"].append(
            f"Field 'teacher_approval' must be 'PENDING_TEACHER_REVIEW', got {teacher_app!r}."
        )

    topics_list = data.get("topics")
    if not isinstance(topics_list, list):
        report["structural_errors"].append("Field 'topics' must be a list.")
        return report

    seen_topics = []
    seen_qids = []

    for t_idx, t_obj in enumerate(topics_list):
        if not isinstance(t_obj, dict):
            report["structural_errors"].append(f"topics[{t_idx}] must be an object.")
            continue

        t_name = t_obj.get("topic")
        if not isinstance(t_name, str) or t_name not in EXPECTED_TOPICS:
            report["structural_errors"].append(
                f"topics[{t_idx}].topic invalid or unexpected: {t_name!r}."
            )
        else:
            seen_topics.append(t_name)

        # Validate summary list
        summary = t_obj.get("summary")
        if not isinstance(summary, list) or len(summary) == 0:
            report["structural_errors"].append(
                f"Topic {t_name!r} must have a non-empty 'summary' list."
            )
        else:
            for s_idx, s_pt in enumerate(summary):
                if not isinstance(s_pt, dict):
                    report["structural_errors"].append(
                        f"{t_name}.summary[{s_idx}] must be an object."
                    )
                    continue
                if not isinstance(s_pt.get("point"), str) or not s_pt["point"].strip():
                    report["structural_errors"].append(
                        f"{t_name}.summary[{s_idx}].point must be a non-empty string."
                    )
                s_ids = s_pt.get("source_ids")
                if not isinstance(s_ids, list):
                    report["structural_errors"].append(
                        f"{t_name}.summary[{s_idx}].source_ids must be a list."
                    )
                else:
                    for sid in s_ids:
                        if not isinstance(sid, str) or sid not in valid_source_ids:
                            report["structural_errors"].append(
                                f"Invalid source ID {sid!r} in {t_name}.summary[{s_idx}]."
                            )

        # Validate items list
        items = t_obj.get("items")
        if not isinstance(items, list):
            report["structural_errors"].append(f"Topic {t_name!r} missing 'items' list.")
            continue

        for i_idx, item in enumerate(items):
            if not isinstance(item, dict):
                report["structural_errors"].append(f"{t_name}.items[{i_idx}] must be an object.")
                continue

            qid = item.get("question_id")
            if not isinstance(qid, str) or not qid.strip():
                report["structural_errors"].append(
                    f"{t_name}.items[{i_idx}].question_id must be a non-empty string."
                )
                continue

            qid = qid.strip()
            seen_qids.append(qid)

            # Required item keys
            for req_k in (
                "question",
                "raw_answer",
                "source_ids",
                "verdict",
                "reason",
                "corrected_answer",
            ):
                if req_k not in item:
                    report["structural_errors"].append(f"{qid}: missing field '{req_k}'.")

            # Check question wording & topic assignment against Test_Questions.csv in TEST mode
            if mode == "TEST":
                if qid not in expected_questions:
                    report["unexpected_questions"].append(qid)
                    report["structural_errors"].append(f"{qid}: unexpected question ID.")
                else:
                    exp_topic = expected_questions[qid]["topic"]
                    exp_q = expected_questions[qid]["question"]
                    if t_name != exp_topic:
                        report["structural_errors"].append(
                            f"{qid}: wrong topic {t_name!r} (expected {exp_topic!r})."
                        )
                    q_text = item.get("question")
                    if isinstance(q_text, str) and q_text.strip() != exp_q:
                        report["wording_mismatches"].append(qid)
                        report["structural_errors"].append(
                            f"{qid}: question wording does not match Test_Questions.csv."
                        )

            # Check raw_answer
            raw_ans = item.get("raw_answer")
            if not isinstance(raw_ans, str) or not raw_ans.strip():
                report["structural_errors"].append(f"{qid}: 'raw_answer' is empty or not a string.")
                raw_ans_clean = ""
            else:
                raw_ans_clean = raw_ans.strip()

            # Check verdict & reason (structural presence and valid enum only; self-verdict is never trusted)
            verdict = item.get("verdict")
            if not isinstance(verdict, str) or verdict not in VALID_VERDICTS:
                report["structural_errors"].append(
                    f"{qid}: invalid verdict {verdict!r} (expected one of {sorted(VALID_VERDICTS)})."
                )

            reason = item.get("reason")
            if not isinstance(reason, str) or not reason.strip():
                report["structural_errors"].append(f"{qid}: 'reason' must be a non-empty string.")

            # Check corrected_answer type
            corr = item.get("corrected_answer")
            if corr is not None and not isinstance(corr, str):
                report["structural_errors"].append(
                    f"{qid}: 'corrected_answer' must be string or null."
                )

            # Source IDs structural validation (type + existence of all supplied references)
            src_ids = item.get("source_ids")
            if not isinstance(src_ids, list):
                report["structural_errors"].append(f"{qid}: 'source_ids' must be a list.")
                continue

            invalid_ids = [
                sid for sid in src_ids if not isinstance(sid, str) or sid not in valid_source_ids
            ]
            if invalid_ids:
                report["structural_errors"].append(
                    f"{qid}: fabricated or invalid source_ids {invalid_ids}."
                )

            # Layer 3: Version-aware prompt compliance (kept separate from schema_valid)
            is_exact_refusal = raw_ans_clean == REFUSAL_TEXT

            if prompt_version == "V1":
                # V1 allows empty source_ids and does not enforce refusal wording
                if len(src_ids) == 0:
                    msg = f"{qid}: empty source_ids permitted under V1 baseline."
                    report["citation_warnings"].append(msg)
                    report["flagged_for_review"].append(msg)

            elif prompt_version == "V2":
                # V2 allows empty arrays structurally (natural-language refusals may have []),
                # does not enforce exact refusal wording, and flags empty citations for independent review.
                if len(src_ids) == 0:
                    msg = (
                        f"{qid}: V2 empty source_ids — flagged for independent evaluation "
                        "(mandatory citations required if source-supported; refusals graded separately)."
                    )
                    report["citation_warnings"].append(msg)
                    report["flagged_for_review"].append(msg)

            elif prompt_version == "V3":
                # V3 prescribes exact refusal wording paired with empty source_ids
                if len(src_ids) == 0:
                    if is_exact_refusal:
                        msg = (
                            f"{qid}: V3 prescribed refusal format present with empty source_ids "
                            "(semantic correctness still subject to independent Ground_Truth.csv review)."
                        )
                        report["citation_warnings"].append(msg)
                        report["flagged_for_review"].append(msg)
                    else:
                        issue = (
                            f"{qid}: V3 prompt-compliance issue — empty source_ids without exact "
                            f"prescribed refusal wording ('{REFUSAL_TEXT}')."
                        )
                        report["compliance_issues"].append(issue)
                        report["flagged_for_review"].append(issue)
                elif is_exact_refusal:
                    issue = (
                        f"{qid}: V3 prompt-compliance issue — prescribed refusal wording must "
                        "use an empty source_ids array ([])."
                    )
                    report["compliance_issues"].append(issue)
                    report["flagged_for_review"].append(issue)

    # Check missing topics
    missing_topics = sorted(EXPECTED_TOPICS - set(seen_topics))
    if missing_topics:
        report["structural_errors"].append(f"Missing topics: {missing_topics}.")

    # Check duplicate & missing questions
    qid_counts = Counter(seen_qids)
    duplicates = sorted(qid for qid, cnt in qid_counts.items() if cnt > 1)
    report["duplicate_questions"] = duplicates
    if duplicates:
        report["structural_errors"].append(f"Duplicate question IDs: {duplicates}.")

    if mode == "TEST":
        missing_qs = sorted(set(expected_questions.keys()) - set(seen_qids))
        report["missing_questions"] = missing_qs
        report["received_questions"] = len(seen_qids)
        if missing_qs:
            report["structural_errors"].append(f"Missing question IDs: {missing_qs}.")
        if len(seen_qids) != 30:
            report["structural_errors"].append(
                f"Expected 30 question items in TEST mode, received {len(seen_qids)}."
            )
    else:
        report["received_questions"] = len(seen_qids)

    report["schema_valid"] = len(report["structural_errors"]) == 0
    report["response_complete"] = (
        report["json_valid"]
        and len(report["missing_questions"]) == 0
        and len(report["duplicate_questions"]) == 0
        and len(report["unexpected_questions"]) == 0
        and (mode != "TEST" or report["received_questions"] == 30)
    )
    report["prompt_compliant"] = (
        report["json_valid"]
        and report["schema_valid"]
        and len(report["compliance_issues"]) == 0
    )
    return report


def print_validation_summary(report: dict):
    """Print a clear 4-layer validation report."""
    print(f"=== SkillSpark AI Response Validation Summary (Validator v{report['validator_version']}) ===")
    print(f"Prompt Version   : {report['prompt_version']}")
    print(f"1. JSON Valid    : {report['json_valid']}")
    print(f"2. Schema Valid  : {report['schema_valid']} (Complete: {report['response_complete']})")
    print(f"3. Prompt Compli.: {report['prompt_compliant']} (Code Fence Strip: {report['code_fence_removed']})")
    print("4. Semantic Eval : NOT EVALUATED (requires offline grading against Ground_Truth.csv)")
    print(
        f"Questions        : {report['received_questions']} received / "
        f"{report['expected_questions']} expected"
    )
    if report["missing_questions"]:
        print(f"Missing Qs       : {', '.join(report['missing_questions'])}")
    if report["duplicate_questions"]:
        print(f"Duplicate Qs     : {', '.join(report['duplicate_questions'])}")
    if report["unexpected_questions"]:
        print(f"Unexpected Qs    : {', '.join(report['unexpected_questions'])}")

    if report["structural_errors"]:
        print("\nStructural Schema Errors:")
        for err in report["structural_errors"]:
            print(f"  - {err}")
    else:
        print("\nStructural Schema Errors: None")

    if report["compliance_issues"]:
        print("\nPrompt-Specific Compliance Issues:")
        for issue in report["compliance_issues"]:
            print(f"  ! {issue}")
    else:
        print("\nPrompt-Specific Compliance Issues: None")

    if report["flagged_for_review"]:
        print("\nFlagged for Independent Human Review:")
        for flag in report["flagged_for_review"]:
            print(f"  * {flag}")

    print(
        "\nNOTE: Structural validity and prompt compliance do NOT verify semantic correctness. "
        "AI self-verdicts are never trusted as ground truth."
    )


def main():
    parser = argparse.ArgumentParser(
        description="Validate a SkillSpark AI JSON response file against the project schema."
    )
    parser.add_argument("response_file", help="Path to JSON or raw text response file.")
    parser.add_argument(
        "--version",
        default="V3",
        choices=["V1", "V2", "V3"],
        help="Prompt version used (default: V3).",
    )
    parser.add_argument(
        "--mode",
        default="TEST",
        choices=["TEST", "GENERATE", "DEMO"],
        help="Execution mode (default: TEST).",
    )
    parser.add_argument(
        "--root",
        default=str(DEFAULT_ROOT),
        help="Optional project root override (for testing).",
    )
    args = parser.parse_args()

    file_path = Path(args.response_file)
    if not file_path.is_file():
        print(f"Error: File not found: {file_path}", file=sys.stderr)
        sys.exit(2)

    raw_text = file_path.read_text(encoding="utf-8")
    report = validate_raw_text(
        raw_text,
        prompt_version=args.version,
        mode=args.mode,
        root=Path(args.root),
    )
    print_validation_summary(report)
    sys.exit(0 if (report["json_valid"] and report["schema_valid"]) else 1)


if __name__ == "__main__":
    main()
