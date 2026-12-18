# Final Model Recommendation & Synthesis Report – SkillSpark AI (Case Study 77B)

**Project:** SkillSpark AI – Study Material and Revision Assistant (`Case Study 77 – Variant B`, Ed-Tech, Hyderabad, 8 courses)  
**Pilot Dataset:** 60 synthetic source notes (`ST01`–`ST20`, `SQL01`–`SQL20`, `REG01`–`REG20`) & 30 fixed benchmark questions (`Q01`–`Q30`)  
**Special Constraint:** `NO CONTENT OUTSIDE THE PROVIDED NOTES.`  
**Governance Status:** **Pending Independent Human & Teacher Approval** (`PENDING_TEACHER_REVIEW`; NO-GO for direct student distribution without teacher sign-off).

---

## 1. Complete Experimental Ledger & Cohort Separation

To preserve strict academic honesty regarding access tiers, **Paid (`Plus`) Supplementary** evidence and **Verified Free-Tier Primary** evidence are reported side-by-side without ever relabeling paid experiments as free:

| Cohort | Exp. IDs | Models & Tiers | Runs / Answers | Strict Acc. | Weighted Qual. | Wrong | Unverifiable / Leakage | Mean Time (s) |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Initial Comparison (Supp.)** | `EXP-001, 002, 004, 005, 006, 008` *(excl. `003, 007`)* | `Gemini 4 Hydrogen Low` (`Plus`/`Unverified`) & `ChatGPT GPT-6.3 Astra High` (`Plus`) | `6` / `180` | **97.78%** | **98.61%** | `0` | `1` (`HAL-001` in `EXP-002`) | `44.85s` / `161.15s` *(confirmed subset)* |
| **2. Paid Reliability Suite (Supp.)** | `EXP-009`–`EXP-018` | `Gemini 4 Hydrogen Low` (`Plus`) × `Test_V3` | `10` / `300` | **100.00%** | **100.00%** | `0` | `0` | `33.16s` (`SD = 2.56s`) |
| **3. Verified Free Comparison** | `EXP-019`–`EXP-024` | `Gemini Free (Auto)` vs `ChatGPT Free (Think ON)` (`Verified Free`) | `6` / `180` | **95.00%** | **96.94%** | `1` | `1` (`EXP-019 Q03`) | `18.34s` / `64.07s` |
| **4. Verified Free Reliability** | `EXP-025` *(Runs 2–10 halted)* | `ChatGPT Free (Think ON)` × `Test_V3` (`Verified Free`) | `1 / 10` / `30` | **93.33%** | **95.00%** | `1` (`Q15`) | `0` | `83.33s` |

---

## 2. Answer to Business Question: *Which topics produce the most incorrect AI answers?*

1. **Strictly Wrong Answers (`Score = 0`, excluding Unverifiable):**
   - **Verified Free Comparison (`180` rows):** **SQL** (`1` Wrong = `1.67%`: `EXP-020` `Q13` miscalculated `SUM(Score) = 570` / `AVG = 81.43` instead of `560 / 80`) > `STATISTICS` (`0` Wrong, `1` Unverifiable) = `REGRESSION` (`0` Wrong).
   - **Verified Free Reliability Run #1 (`30` rows):** **SQL** (`1` Wrong = `10.00%`: `EXP-025` `Q15` miscounted `Databases Total_Rows` as `2` instead of `3`) > `STATISTICS` (`0` Wrong, `1` Partly) = `REGRESSION` (`0` Wrong).
   - **Paid Comparison & Paid Reliability (`480` rows total):** `0` Strictly Wrong answers across all three topics (3-way tie at `0.00%`).
2. **All Answers Requiring Correction (Non-Fully-Correct = Partly Correct + Wrong + Unverifiable):**
   - **Cohort 1 (Paid Comparison):** **STATISTICS** (`4/60 = 6.67%`) > `SQL` (`0%`) = `REGRESSION` (`0%`).
   - **Cohort 2 (Paid Reliability):** 3-way tie at `0.00%` (`100/100` each).
   - **Cohort 3 (Verified Free Comparison):** **STATISTICS** (`5/60 = 8.33%`, incl. `1` leakage on `Q03`) > **SQL** (`4/60 = 6.67%`, all on `Gemini Free Auto` `V1/V2` aggregation counts) > **REGRESSION** (`0/60 = 0.00%`).
   - **Cohort 4 (Verified Free Reliability Run #1):** `STATISTICS` (`1/10 = 10.00%`, `Q01` sorting omission) tied with `SQL` (`1/10 = 10.00%`, `Q15` `COUNT(*)` error) > `REGRESSION` (`0/10 = 0.00%`).
3. **Combined Operational Conclusion:** **Statistics** is consistently the highest-risk topic across both paid and free comparison cohorts for **strictly incomplete/ungrounded responses** (external sample-variance formula `n - 1` leakage and omitted sorting rules), while **Free-Tier SQL aggregations** involving `NULL` rows (`Q13`, `Q14`, `Q15`, `Q20`) are the leading source of **arithmetic/counting Wrong answers** on un-think/free tiers. **Regression** achieved `100.00%` (`0` errors) across all `230` evaluated answers across all four cohorts.

---

## 3. Fast vs. Reasoning Comparison & Prompt Iteration Findings

- **Prompt Versioning Impact (`V1` Baseline → `V2` Citations → `V3` Explicit Refusal):**
  - On `Gemini Free Auto`, `V1 → V2` actually dropped strict accuracy from `93.33%` to `86.67%` (`-6.67 pp`) due to SQL calculation noise (`Q13/Q14/Q20`) and `Q04` omission, before `V3` lifted strict accuracy to **`100.00%`** (`+13.33 pp` vs V2, `16.42s`) with `0` leakage and `6/6` exact refusals.
  - On `ChatGPT Free (Think ON)`, `V3` improved execution speed (`80.20s` → `58.50s` → `53.50s`), eliminated `V1` duplicate JSON keys, and lifted exact V3 refusal compliance cleanly to `6/6` (`100%`) while holding `96.67%` strict / `98.33%` weighted across V1–V3 (`Q01` omission only).
- **Recommended Deployment Workflow for SkillSpark (`8` Courses):**
  1. **For Strictly Academic Free-Tier Compliance:** Deploy **`ChatGPT Free (Think ON)` + `Test_V3`** when **lowest hallucination & zero arithmetic error rate across V1–V3** is prioritised (`96.67%` strict, `98.33%` weighted, `0` leakage in Comparison; note `Q15` SQL counting slip in Reliability #1), **OR** **`Gemini Free (Auto)` + `Test_V3`** when **speed** (`16.42s`) is prioritised (`100%` on single `V3` run, though less stable on earlier `V1/V2` runs) — **ALWAYS paired with `validate_response.py` (v1.1.0), deterministic Python/`sqlite3` verification (`Q01`–`Q30` checks), and mandatory human teacher sign-off**.
  2. **If Paid Institutional Upgrade (`Plus`) is Permitted:** `Gemini 4 Hydrogen (Low) + Test_V3` delivered `100.00%` across `10/10` independent runs (`300/300` answers, `33.16s` mean, `0` hallucinations), cutting latency ~5× vs `ChatGPT GPT-6.3 Astra High`.
  3. **Safety Gate:** Because AI models self-labeled valid V3 refusals as `"Unverifiable"` in 8/10 paid reliability runs and in `ChatGPT Free V3`, AI self-verdicts must never auto-approve educational material.

---

## 4. Limitations, 8-Course Scalability & AI Tool Disclosures

- **Scope & Sample Limits:** Results reflect repeated testing of one `30`-question synthetic pilot (`Statistics`, `SQL`, `Regression`); `1` run per comparison cell (`V1–V3`) and `1/10` Free-tier reliability runs (`EXP-025`) cannot support statistical significance tests across Free-tier variance. `EXP-004` (`34.14s`) and `EXP-008` (`177.63s`) timings remain flagged as copied from duplicate recordings. All human/teacher approval fields remain `Pending Human Review`.
- **Scaling to 8 Courses:** The modular prompt suite (`02_Prompt_Library/`), deterministic `sqlite3`/Python verification layer, `validate_response.py`, and 22-sheet `SkillSpark_Evaluation.xlsx` scale cleanly across 8 SkillSpark courses without website or paid API infrastructure, provided course authors supply verified atomic `Source_Notes.txt` IDs before AI generation.
- **Complete AI Tool Disclosure:** Study notes, Python utilities (`validate_response.py`, `record_run.py`, `extract_responses.py`, `calculate_metrics.py`, `analyse_reliability.py`, `generate_workbook.py`, `workbook_phase6cd.py`), Chrome DevTools browser automation, and markdown/workbook synthesis were assisted by Antigravity AI engineering agents, while raw benchmark model outputs were collected directly from live `gemini.google.com` and `chatgpt.com` sessions and audited deterministically.

