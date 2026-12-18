# Experiment Summary – SkillSpark AI (Phase 4B Corrected)

This summary presents **only actual recorded metadata and validator `v1.1.0` structural/compliance results** across all 8 logged experiments (`EXP-001`–`EXP-008`). Reporting capitalization (`Low`, `ChatGPT`, `Paid`) is normalized below without modifying historical `Experiment_Log.csv` entries (`LOw`, `Chatgpt`, `paid`). **No semantic accuracy scores have been calculated yet.**

---

## 1. Master Experiment Summary Table

| Experiment ID | Platform | Exact Model | Reasoning Effort | Access Tier | Prompt Version | Execution Time (s) | Questions Received | JSON Validity | Schema Validity (`v1.1.0`) | Prompt Compliance (`v1.1.0`) | Inclusion Status |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **EXP-001** | Gemini | Hydrogen | Low | Free | V1 | 46.85 | 30 / 30 | True | True | True | **Included** (Primary Free-Tier) |
| **EXP-002** | Gemini | Hydrogen | Low | Free | V2 | 42.84 | 30 / 30 | True | True *(False in v1.0.0)* | True | **Included** (Primary Free-Tier; Revalidated `v1.1.0`) |
| **EXP-003** | Gemini | Hydrogen | Low | Free | V3 | 34.14 | 30 / 30 | True | True | False *(6 V3 issues)* | **Excluded** (Duplicate of EXP-002; replaced by EXP-004) |
| **EXP-004** | Gemini | Hydrogen | Low *(LOw in log)* | Free | V3 | 34.14 *(flagged)* | 30 / 30 | True | True | True | **Included** (Primary Free-Tier V3 replacement; timing flagged) |
| **EXP-005** | ChatGPT | Astra | High | Paid | V1 | 176.40 *(UI: 20s)* | 30 / 30 | True | True | True | **Included** (Supplementary Paid-Tier) |
| **EXP-006** | ChatGPT *(Chatgpt in log)* | Astra | High | Paid *(paid in log)* | V2 | 145.90 *(UI: 21s)* | 30 / 30 | True | True | True | **Included** (Supplementary Paid-Tier) |
| **EXP-007** | ChatGPT | Astra | High | Paid | V3 | 177.63 | 30 / 30 | True | True | True | **Excluded** (Duplicate of EXP-006; replaced by EXP-008) |
| **EXP-008** | ChatGPT | Astra | High | Paid | V3 | 177.63 *(flagged; UI: 23s)* | 30 / 30 | True | True | True | **Included** (Supplementary Paid-Tier V3 replacement) |

---

## 2. Final Active Comparison Matrix (`Response_Audit.csv`)

- **Total Logged Experiments:** 8 (`EXP-001`–`EXP-008`)
- **Excluded Duplicate Experiments (Preserved in Archive):** 2 (`EXP-003` duplicating `EXP-002`; `EXP-007` duplicating `EXP-006`)
- **Final Included Experiments:** **6**
  - **Primary Free-Tier (`Gemini Hydrogen Low`):** `EXP-001` (`V1`), `EXP-002` (`V2`), `EXP-004` (`V3`)
  - **Supplementary Paid-Tier (`ChatGPT Astra High`):** `EXP-005` (`V1`), `EXP-006` (`V2`), `EXP-008` (`V3`)
- **Active Consolidated Answer Records:** **180** (`6 × 30` unique `(Experiment_ID, Question_ID)` pairs)
- **Historical Audit Backup:** [Response_Audit_Backup_Before_EXP008_Correction.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Response_Audit_Backup_Before_EXP008_Correction.csv) preserves the pre-correction 180-row audit (which held `EXP-007`).
- **Independent Review Status:** All 180 active rows currently have blank `Independent_Verdict`, `Reviewer_Comments`, `Final_Corrected_Answer`, and `Score` fields.

---

## 3. Verified Provenance & Remaining Timing/Evidence Flags

1. **`EXP-008` Provenance Confirmed:** `EXP-008_Reasoning_V3_Run02_raw.txt` (`SHA-256: aee29a03...`) matches the recovered `Incoming_Response.txt` payload and `Screenshot 2026-12-14 at 4.08.50 AM.png` (`GPT-6.3 Astra High`, `"Pasted text(9).txt"`, `"Worked for 23s"`), differing from `EXP-006`/`EXP-007` (`SHA-256: b961c9a1...`) across 20 of 30 `raw_answer` items and the Statistics summary.
2. **Timings Flagged for Confirmation (Unmodified in `Experiment_Log.csv`):**
   - `EXP-004`: `34.14s` matches excluded `EXP-003`.
   - `EXP-008`: `177.63s` was carried over from `EXP-007` (when the original `4:08:50 AM` run completed; UI thinking timer was `23s`).
3. **Candidate Hallucination (`HAL-001`):** `EXP-002` `Q03` introduced `"which divides by n - 1 rather than N"`, logged for human review in [Hallucination_Log.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Hallucination_Log.csv).
