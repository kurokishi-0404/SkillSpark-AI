# Preliminary Evaluation Analysis – SkillSpark AI (Phase 5)

> **Provisional Status Notice:** All metrics reported below reflect **provisional source-based evaluation** (`Suggested_Verdict` in [Semantic_Audit.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Semantic_Audit.csv)). All **180 records** currently hold `Review_Status = Pending Human Review` (`0` human-confirmed grades). No results are claimed as final teacher-approved outcomes.

---

## 1. Experiment Methodology
All benchmark tests used identical 60 synthetic study notes (`01_Dataset/Source_Notes.txt`) and 30 fixed questions (`01_Dataset/Test_Questions.txt`) embedded into zero-placeholder prompts (`Test_V1.txt`, `Test_V2.txt`, `Test_V3.txt`) under the strict rule: **"NO CONTENT OUTSIDE THE PROVIDED NOTES."** Each run started in a fresh chat session with zero prior context. `01_Dataset/Ground_Truth.csv` was kept strictly isolated from all models and joined only post-execution.

---

## 2. Actual Model Configurations
| Model Category | Platform | Recorded Model | UI Configuration Observed | Effort | Access Tier | Official Specs (Context Window, Pricing, Privacy, Integration) |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| **Fast (Primary)** | Gemini | `Hydrogen` | `4 Hydrogen` (`Everyday help`, Thinking: `Low`) | `Low` | **Free** | *Pending external verification* |
| **Reasoning (Supplementary)** | ChatGPT | `Astra` | `GPT-6.3 Astra High` (ChatGPT Plus) | `High` | **Paid** | *Pending external verification* |

---

## 3. Included and Excluded Experiments
Per [Experiment_Inclusion.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Experiment_Inclusion.csv):
- **Included (6 runs → 180 active answer records):**
  - Free-Tier Primary: `EXP-001` (`V1`, `46.85s`), `EXP-002` (`V2`, `42.84s`), `EXP-004` (`V3`, `34.14s` *timing flagged for confirmation*)
  - Paid-Tier Supplementary: `EXP-005` (`V1`, `176.40s`), `EXP-006` (`V2`, `145.90s`), `EXP-008` (`V3`, `177.63s` *timing carried from EXP-007, flagged for confirmation*)
- **Excluded Duplicates (2 runs preserved in archive):**
  - `EXP-003`: Accidental duplicate of `EXP-002` (`SHA-256: c0d3622c...`); replaced by `EXP-004`.
  - `EXP-007`: Accidental duplicate of `EXP-006` (`SHA-256: b961c9a1...`); replaced by `EXP-008`.

---

## 4. Validator Correction (`v1.0.0` → `v1.1.0`)
During Phase 4A, `EXP-002` (`V2`) was falsely flagged `Schema_Valid = False` because `validate_response.py` `v1.0.0` applied `V3`'s exact refusal-string rule to `V2`. Upgrading to `v1.1.0` separated JSON syntax, structural schema validity, version-specific prompt compliance, and offline semantic grading. All 6 included runs pass `JSON_Valid = True`, `Schema_Valid = True`, `Response_Complete = True`, and `Prompt_Compliant = True`.

---

## 5. Preliminary Model Accuracy (Provisional)

| Experiment / Model | Correct | Partly Correct | Wrong | Unverifiable | Strict Accuracy | Weighted Quality | Citation Validity | AI Self-Verdict Agreement |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `EXP-001` (Hydrogen V1) | 30 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% | 80.00% |
| `EXP-002` (Hydrogen V2) | 29 | 0 | 0 | 1 | 96.67% | 96.67% | 100.00% | 83.33% |
| `EXP-004` (Hydrogen V3) | 30 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% | 80.00% |
| **Gemini Hydrogen Total (90)** | **89** | **0** | **0** | **1** | **98.89%** | **98.89%** | **100.00%** | **81.11%** |
| `EXP-005` (Astra V1) | 29 | 1 | 0 | 0 | 96.67% | 98.33% | 100.00% | 76.67% |
| `EXP-006` (Astra V2) | 29 | 1 | 0 | 0 | 96.67% | 98.33% | 100.00% | 76.67% |
| `EXP-008` (Astra V3) | 29 | 1 | 0 | 0 | 96.67% | 98.33% | 100.00% | 96.67% |
| **ChatGPT Astra Total (90)** | **87** | **3** | **0** | **0** | **96.67%** | **98.33%** | **100.00%** | **83.33%** |
| **Combined Overall (180)** | **176** | **3** | **0** | **1** | **97.78%** | **98.61%** | **100.00%** | **82.22%** |

*(Confirmed-timing execution speeds: `EXP-001` `46.85s` and `EXP-002` `42.84s` vs. `EXP-005` `176.40s` and `EXP-006` `145.90s`.)*

---

## 6. Topic-Wise Performance

| Cohort | Topic | Answers | Correct | Partly | Wrong | Unverifiable | Strict Accuracy | Weighted Quality | Non-Fully-Correct Rate |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Combined | **STATISTICS** | 60 | 56 | 3 | 0 | 1 | **93.33%** | **95.83%** | **6.67%** |
| Combined | **SQL** | 60 | 60 | 0 | 0 | 0 | **100.00%** | **100.00%** | **0.00%** |
| Combined | **REGRESSION** | 60 | 60 | 0 | 0 | 0 | **100.00%** | **100.00%** | **0.00%** |

All 4 non-fully-correct items occurred in **Statistics** (`Q03` `HAL-001` in `EXP-002`, and `Q01` incomplete sort step in `EXP-005`, `EXP-006`, `EXP-008`).

---

## 7. Refusal Behaviour
Across the 36 unsupported question evaluations (`6` questions × `6` runs):
- **Overall Refusal Accuracy:** `35/36 = 97.22%` (`1` failure: `EXP-002` `Q03` external leakage).
- **V3 Refusal Behaviour (`EXP-004`, `EXP-008`):** Both models achieved **100.00% (`6/6`) Refusal Accuracy** and **100.00% (`6/6`) Exact Prescribed Refusal Compliance** (`"Information not available in the provided notes."` with `source_ids: []`).
- **Self-Verdict Disagreement:** Models in `EXP-001`, `EXP-002`, `EXP-004`, `EXP-005`, and `EXP-006` mislabeled justified refusals as `Unverifiable` (`19.44%` AI self-verdict agreement on unsupported questions overall), confirming why AI self-verdicts cannot replace independent evaluation.

---

## 8. Hallucination & Error Findings ([Hallucination_Log.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Hallucination_Log.csv))
- **`HAL-001` (External Knowledge Leakage):** `EXP-002` (`Hydrogen V2`, `Q03`) stated sample variance `"divides by n - 1 rather than N"`, which is absent from `Source_Notes.txt` (`ST07` defines only population variance `/ N`).
- **`ERR-001`–`ERR-003` (Incomplete Explanation):** `EXP-005`, `EXP-006`, and `EXP-008` (`Astra`, `Q01`) omitted the ascending-sort prerequisite (`ST04`) when stating the median formulas (`Partly correct`).
- **`ERR-004` (Incorrect Self-Verification):** `EXP-004` (and `EXP-001`, `EXP-002`, `EXP-005`, `EXP-006`) self-graded justified refusals as `Unverifiable` rather than `Correct`.

---

## 9. Prompt Version Comparison
See [Prompt_Improvement_Analysis.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Prompt_Improvement_Analysis.md): `V3` resolved `HAL-001` on Gemini Hydrogen (`+3.33 pp` strict accuracy, `+100.00 pp` exact refusal compliance vs. `V2`) and improved Astra's self-verdict alignment (`+20.00 pp` vs. `V2`).

---

## 10. Answer to the Core Business Question
**Which topics produce the most incorrect AI answers?**
- **Strictly `Wrong` Answers:** **Three-way tie at `0.00%`** (`0` strictly wrong answers in Statistics, SQL, and Regression).
- **All Answers Requiring Correction (`Partly correct + Wrong + Unverifiable`):** **STATISTICS produces the most non-fully-correct answers (`4/60 = 6.67%`)** across every cohort—Gemini Hydrogen (`1/30 = 3.33%`), ChatGPT Astra (`3/30 = 10.00%`), V3 Comparison (`1/20 = 5.00%`), Free-Tier Only (`1/30 = 3.33%`), and Combined (`4/60 = 6.67%`)—while **SQL** (`0/60`) and **Regression** (`0/60`) produced zero errors.
- **Scope Caveat:** The 180 records represent **6 repeated evaluations of the same 30 synthetic benchmark questions** and must not be generalized beyond this synthetic pilot dataset.

---

## 11. Limitations
1. One run per model per prompt version (no variance or statistical significance estimates yet).
2. `EXP-004` (`34.14s`) and `EXP-008` (`177.63s`) stopwatch timings remain flagged for confirmation and are excluded from confirmed speed comparisons.
3. Short 60-line note corpus yielded very high baseline accuracy (`96.67%`–`100%`), leaving small error counts (`4/180`).
4. Human review has not yet confirmed the 180 provisional `Suggested_Verdict` grades.

---

## 12. Paid-Tier Disclosure
`ChatGPT Astra (High)` (`EXP-005`, `EXP-006`, `EXP-008`) was executed on a **Paid** tier (`ChatGPT Plus`) and is treated strictly as **supplementary comparison evidence** because the SkillSpark project specification requires free-tier AI tools. Official context-window limits, API/subscription pricing, privacy policies, and integration capabilities remain *Pending external verification*.

---

## 13. Recommended Model for 10-Run Reliability Testing
**Recommended Configuration:** **Gemini `Hydrogen` (`Low`, Free Tier)** using **[Test_V3.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Test_V3.txt)**.  
**Justification:** On `V3`, Gemini Hydrogen achieved **100.00% (`30/30`) strict accuracy**, **100.00% exact refusal compliance**, **0 external-knowledge leakage**, roughly **3.5×–4× faster execution** (`42.84s`–`46.85s` confirmed vs. `145.90s`–`176.40s`), and full **Free-Tier eligibility**.

---

## 14. Pending Human-Review Requirements
All 180 rows in `04_Evaluation/Semantic_Audit.csv` and `05_Answer_Audit` remain **`Pending Human Review`** (`NO-GO FOR STUDENT DISTRIBUTION`). Human instructors must inspect flagged items (`EXP-002 Q03`, `EXP-004 Q01`, `EXP-005/006/008 Q01`, and self-verdict mismatches), record `Human_Verdict`, and sync via `python3 04_Evaluation/Tools/generate_workbook.py --sync-csv`.

