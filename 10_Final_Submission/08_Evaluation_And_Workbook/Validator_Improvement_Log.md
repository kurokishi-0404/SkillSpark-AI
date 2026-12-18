# Validator Improvement Log – SkillSpark AI (Phase 4A)

This document records the version-aware validation defect uncovered during real experimental testing of **EXP-002** (`Gemini Hydrogen`, `Low`, `V2`), the root cause, the fix applied in [validate_response.py](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Tools/validate_response.py) (`v1.1.0`), and the preserved revalidation outcomes.

---

## 1. Original Validation Logic (`v1.0.0`)

In the initial version of `04_Evaluation/Tools/validate_response.py`, empty `source_ids` handling checked:

```python
is_refusal = raw_ans_clean == "Information not available in the provided notes."
if len(src_ids) == 0:
    if is_refusal:
        # allowed
    elif prompt_version in ("V2", "V3"):
        report["structural_errors"].append(
            f"{qid}: {prompt_version} requires valid source_ids for non-refusal answers."
        )
```

Because `structural_errors` controlled `schema_valid`, any `V2` or `V3` answer with `source_ids: []` whose text did not match the exact `V3` string `"Information not available in the provided notes."` was marked `Schema_Valid = False` and routed by `record_run.py` into `03_Model_Outputs/Failed_Runs/`.

---

## 2. Observed Problem

During controlled testing on December 14, 2026:

- **EXP-001** (`Gemini`, `Hydrogen`, `Low`, `V1`, `46.85s`) passed with `JSON_Valid = True`, `Schema_Valid = True`, `Response_Complete = True` (`30/30` questions).
- **EXP-002** (`Gemini`, `Hydrogen`, `Low`, `V2`, `42.84s`) returned `JSON_Valid = True` and `Response_Complete = True` (`30/30` questions), **but failed `Schema_Valid = False`** and was archived to `03_Model_Outputs/Failed_Runs/Fast_V2_Run01.json`.
- All 6 structural errors flagged in `EXP-002` were `Q03`, `Q09`, `Q12`, `Q18`, `Q24`, and `Q27`, where `source_ids` was `[]` and `raw_answer` contained natural-language refusals (e.g., `"The supplied source notes do not cover..."`).

---

## 3. Root Cause

**Cross-Version Leakage in Validator Logic:**  
`Master_Prompt_V2.txt` introduces mandatory `source_ids` only for *source-supported* answers and intentionally **does not** introduce the exact refusal sentence `"Information not available in the provided notes."` (which is the isolated single intervention of `Master_Prompt_V3.txt`). However, `validate_response.py` used the `V3` exact-string check to decide whether an empty `source_ids` array in `V2` was a refusal or a schema error—penalizing `V2` for not following a `V3`-only rule.

---

## 4. Impact on Experimental Fairness

1. **False Structural Failure for V2:** `EXP-002` was misclassified as a failed schema run despite producing 30 valid, complete JSON answers in 42.84 seconds.
2. **Confounded V1 vs. V2 vs. V3 Comparison:** Treating `V2` natural-language refusals as structural errors distorted structural failure rates and could have wrongly excluded `EXP-002` from offline evaluation.
3. **Conflation of Schema vs. Prompt Compliance vs. Semantics:** Missing `source_ids` on a supported answer is a prompt-compliance / citation issue, not an unparseable JSON schema defect.

---

## 5. Corrective Action Implemented (`Validator v1.1.0`)

Updated [validate_response.py](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Tools/validate_response.py) to separate **four independent layers**:

1. **JSON Syntax Validity (`json_valid`):** Valid RFC 8259 JSON parsing.
2. **Structural Schema Validity (`schema_valid`, `response_complete`):** Required keys, valid data types, `Q01`–`Q30` IDs, no duplicates/missing items, exact topic & question wording, valid verdict enum, non-empty `raw_answer`, `PENDING_TEACHER_REVIEW` status, and existence of every supplied `source_ids` entry in `Source_Notes.csv`.
3. **Prompt-Specific Compliance (`prompt_compliant`, `compliance_issues`, `flagged_for_review`):** Version-aware checks kept cleanly separate from `schema_valid` (except in `record_run.py` `Notes` logging).
4. **Semantic Correctness:** Explicitly marked `NOT EVALUATED` by the validator; requires offline review against `Ground_Truth.csv`.

Also updated [record_run.py](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Tools/record_run.py) to log `compliance_issues` and `flagged_for_review` counts in `Experiment_Log.csv` `Notes` for future runs without altering `EXP-001` or `EXP-002`.

---

## 6. Updated Version-Aware Validation Policy

- **V1:** Empty `source_ids` (`[]`) are permitted structurally and logged as informational; exact refusal wording is not enforced.
- **V2:** `source_ids` must be a valid array and every supplied ID must exist in `Source_Notes.csv`. Empty arrays (`[]`) are **structurally allowed**, exact refusal wording is **not** required, and all empty citations are added to `flagged_for_review` so mandatory citations for supported answers and natural-language refusals are evaluated independently offline.
- **V3:** `source_ids` must be a valid array of existing IDs; empty arrays are structurally allowed. Deviations from the prescribed refusal format (`"Information not available in the provided notes."` paired with `source_ids: []`) are recorded in `compliance_issues` (`prompt_compliant = False`).
- **Anti-Shortcut Safeguards:** The 6 unsupported question IDs are **never** hardcoded as automatic passes, refusal keywords **never** auto-award semantic correctness, and the model's self-reported `verdict` is **never** trusted.

---

## 7. Actual Revalidation Results (Evidence Preserved Unmodified)

All original files for `EXP-001` and `EXP-002`—including `Experiment_Log.csv`, `Raw_Responses/`, `Fast_Model/Fast_V1_Run01.json`, `Failed_Runs/Fast_V2_Run01.json`, execution times (`46.85s` and `42.84s`), screenshots, and timestamps—were preserved untouched. Revalidation results are stored separately in [Revalidation_Log.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Revalidation_Log.csv):

| Experiment ID | Original Status (`v1.0.0`) | Updated Status (`v1.1.0`) | Eligible for Evaluation? |
| :--- | :--- | :--- | :---: |
| **EXP-001** (`V1`) | `JSON_Valid=True; Schema_Valid=True; Response_Complete=True` | `JSON_Valid=True; Schema_Valid=True; Response_Complete=True; Prompt_Compliant=True; Empty_Citation_Flags=6` | **Yes** |
| **EXP-002** (`V2`) | `JSON_Valid=True; Schema_Valid=False; Response_Complete=True` | `JSON_Valid=True; Schema_Valid=True; Response_Complete=True; Prompt_Compliant=True; Empty_Citation_Flags=6` | **Yes** (30/30 parseable answers in `Failed_Runs/Fast_V2_Run01.json`) |

*(Revalidation was not counted as an extra AI run; the next real run ID remains `EXP-003`.)*

---

## 8. Remaining Semantic Review Requirements

Even though `EXP-001` and `EXP-002` pass structural validation (`v1.1.0`), every single question (`Q01`–`Q30`) still requires independent offline human evaluation against `01_Dataset/Ground_Truth.csv` to verify:
1. Mathematical and SQL accuracy on supported items.
2. Absence of external knowledge leakage (such as `EXP-002` `Q03` mentioning `"which divides by n - 1 rather than N"`, logged in `Hallucination_Log.csv`).
3. Whether `V2` citations are complete on all 24 source-supported questions.

