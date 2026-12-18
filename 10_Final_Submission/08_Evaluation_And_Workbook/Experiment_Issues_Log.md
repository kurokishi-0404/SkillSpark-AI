# Experiment Issues Log – SkillSpark AI (Phase 4B)

This log records every technical, procedural, and data-integrity issue identified across Phase 4A–4B experimental evidence. No historical logs or AI-generated files were deleted or overwritten.

---

## Issue 1: EXP-002 Validator False Rejection (`v1.0.0`)
- **Observation:** `EXP-002` (`Gemini Hydrogen`, `Low`, `V2`, `42.84s`) produced valid, complete `30/30` JSON, yet `validate_response.py` `v1.0.0` marked `Schema_Valid = False` because `Q03`, `Q09`, `Q12`, `Q18`, `Q24`, and `Q27` used natural-language refusals with `"source_ids": []`. As a result, `record_run.py` placed `Fast_V2_Run01.json` in `03_Model_Outputs/Failed_Runs/`.
- **Impact:** Falsely treated a valid `V2` run as failed because `v1.0.0` enforced the `V3`-only refusal string `"Information not available in the provided notes."` on `V2`.

## Issue 2: Validator Correction (`v1.0.0` → `v1.1.0`) & Revalidation
- **Resolution:** Updated `validate_response.py` to `v1.1.0`, cleanly separating JSON syntax, structural schema validity, version-aware prompt compliance, and offline semantic grading. Under `v1.1.0`, `V2` permits `[]` structurally while flagging empty citations for independent review, and `V3` tracks non-standard refusal wording under `compliance_issues`.
- **Revalidation:** Recorded in [Revalidation_Log.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Revalidation_Log.csv) and [Validator_Improvement_Log.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Validator_Improvement_Log.md). `EXP-002` passes `Schema_Valid = True` (`30/30`) and remains eligible for evaluation while preserving `Failed_Runs/Fast_V2_Run01.json`.

## Issue 3: EXP-003 Accidental Duplicate Recording
- **Observation:** `EXP-003` (`2026-12-14T02:16:33`, logged as `V3`, `34.14s`) contains the exact byte-for-byte payload of `EXP-002` (`SHA-256: c0d3622c12b339fe4c94c891f295f59500a677db9f3c3fd822565fee4b600b6f`, `30/30` identical `raw_answer` entries).
- **Cause:** Because `record_run.py` intentionally does not auto-clear `Incoming_Response.txt`, the prior `V2` response was still in `Incoming_Response.txt` when `EXP-003` was recorded.
- **Handling:** Preserved `EXP-003` raw/parsed/log artifacts untouched; marked `Included = No` in `Experiment_Inclusion.csv` (`Replacement_Experiment = EXP-004`) and excluded from `Response_Audit.csv`.

## Issue 4: EXP-004 Replacement Experiment Discrepancies
- **Observation:** `EXP-004` (`2026-12-14T02:22:21`, `V3`, Run `2`) contains a genuinely distinct `V3` JSON response (`SHA-256: ccde8beb7e64d7a11950b5619cb71b5a55e877ac8b02b381963fafbd5c750e9a`) using the exact `V3` refusal wording on `Q03`, `Q09`, `Q12`, `Q18`, `Q24`, and `Q27`.
- **Discrepancies Flagged:**
  1. `Execution_Time_Seconds` is `34.14`—identical to excluded `EXP-003`. Flagged as `Flagged for confirmation` in `Experiment_Inclusion.csv` without editing `Experiment_Log.csv`.
  2. `Reasoning_Effort` was entered as `"LOw"` (capitalization typo).
  3. `Screenshot_File` is blank in `Experiment_Log.csv`.

## Issue 5: HAL-001 Candidate External Knowledge Leakage (`EXP-002`, `Q03`)
- **Observation:** In `EXP-002` `Q03`, `Gemini Hydrogen` stated: *"The supplied source notes do not define or provide formulas for sample variance (which divides by n - 1 rather than N) or interquartile range (IQR)."*
- **Evidence:** `Source_Notes.txt` defines only population variance (`ST07`) and uses `n - 1` solely in `ST19` for removing an item from a mean; sample variance and its `n - 1` denominator are absent. Logged in [Hallucination_Log.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Hallucination_Log.csv) as `HAL-001` (`Pending Human Review`).

## Issue 6: Missing Screenshot References in `Experiment_Log.csv` & Missing EXP-004 Output Screenshot
- **Observation:** `Experiment_Log.csv` records `Screenshot_File` only for `EXP-001` (`1.38.36 AM.png`) and `EXP-002` (`1.50.34 AM.png`), leaving `Screenshot_File` blank for `EXP-003` through `EXP-007`.
- **Actual Files in `08_Screenshots/`:** Four additional screenshots exist in `08_Screenshots/`:
  - `Screenshot 2026-12-14 at 2.12.00 AM.png` (Gemini `Hydrogen` `Low` prompt setup prior to `EXP-003`/`EXP-004`)
  - `Screenshot 2026-12-14 at 2.39.04 AM.png` (ChatGPT `GPT-6.3 Astra High` `V1` output matching `EXP-005`)
  - `Screenshot 2026-12-14 at 3.02.05 AM.png` (ChatGPT `GPT-6.3 Astra High` output matching `EXP-006`)
  - `Screenshot 2026-12-14 at 4.08.50 AM.png` (ChatGPT `GPT-6.3 Astra High` V3 output matching **recovered `EXP-008`**, previously stuck in `Incoming_Response.txt`)
- **Gap:** No output screenshot exists specifically for `EXP-004` (`02:22:21`).

## Issue 7: Paid-Tier Reasoning Experiments vs. Free-Tier Assignment Constraint
- **Observation:** `EXP-005`, `EXP-006`, and `EXP-007` ran on `ChatGPT` `Astra High` (`Paid`/`paid` tier, ChatGPT Plus) because high-effort reasoning models required paid access.
- **Handling:** Flagged `Free_Tier_Eligible = No (Supplementary Evidence)` in `Experiment_Inclusion.csv` so final reports distinguish free-tier primary runs from paid-tier supplementary comparison runs.

## Issue 8: EXP-007 Duplicate Payload, EXP-008 Recovery & Preventive Safeguards
1. **Duplicate Raw Payload Between `EXP-006` and `EXP-007` + Recovery as `EXP-008`:**
   - `EXP-006_Reasoning_V2_Run01_raw.txt` (`03:02:39`, `29049` bytes, `SHA-256: b961c9a1...`) and `EXP-007_Reasoning_V3_Run01_raw.txt` (`04:09:00`, `29049` bytes, `SHA-256: b961c9a1...`) are **byte-for-byte identical**.
   - Meanwhile, the genuine `4:08:50 AM` `GPT-6.3 Astra High` V3 response (`Screenshot 2026-12-14 at 4.08.50 AM.png`) was saved into `Incoming_Response.txt` at `04:12:42` and subsequently recorded at `04:22:57` as **`EXP-008`** (`Reasoning_V3_Run02.json`, `SHA-256: aee29a03...`), which differs from `EXP-006`/`EXP-007` across 20/30 `raw_answer` entries and its topic summaries.
   - **Resolution:** All `EXP-007` artifacts remain preserved in `Experiment_Log.csv`, `Raw_Responses/`, `Reasoning_Model/`, and [Response_Audit_Backup_Before_EXP008_Correction.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Response_Audit_Backup_Before_EXP008_Correction.csv). `EXP-007` is marked `Included = No` (`Replacement_Experiment = EXP-008`) in `Experiment_Inclusion.csv`, and `Response_Audit.csv` was regenerated with `EXP-008` (180 active rows).
2. **`EXP-006` (`V2`) Refusal Wording Note:** `EXP-006` (logged as `V2`) outputs the exact string `"Information not available in the provided notes."` on `Q03`, `Q09`, `Q12`, `Q18`, `Q24`, and `Q27`.
3. **Preventive Enhancement in `record_run.py`:** Added SHA-256 duplicate detection (`compute_sha256` & `find_duplicate_raw_responses`) to `04_Evaluation/Tools/record_run.py` so future runs warn loudly before recording a duplicate response, while allowing explicit confirmation (`allow_duplicate=True`) for legitimate identical AI outputs during reliability testing.
4. **Metadata Capitalization Inconsistencies:** `Experiment_Log.csv` contains `"LOw"` (`EXP-004`), `"Chatgpt"` and `"paid"` (`EXP-006`), plus a blank line between header and `EXP-001`. Reporting tables normalize these to `Low`, `ChatGPT`, and `Paid` without altering historical logs.
5. **Total Timing vs. UI Thinking Counter & `EXP-008` Timing Flag:** ChatGPT UI displays thinking duration (`20s`, `21s`, `23s`), whereas `Execution_Time_Seconds` (`176.4s`, `145.9s`, `177.63s`) captures end-to-end latency. `EXP-008` carries `177.63s` from `EXP-007` (flagged for confirmation alongside `EXP-004`'s `34.14s`).

