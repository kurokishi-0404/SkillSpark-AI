# SkillSpark AI — 5-Minute Live Viva Demonstration Guide

**Project:** SkillSpark AI – Study Material and Revision Assistant (Case Study No. 77 – Variant B)  
**Student:** Sumit Shingole | **Programme:** B.Tech CSE 2025–2029 (Semester II – AI & Prompt Engineering)  
**Workspace Root:** `/Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI`  
**Status:** Pending Teacher Review (`PENDING_TEACHER_REVIEW`)

---

## 1. Pre-Demo Pre-Flight Checklist (2 Minutes Before Viva)

1. Confirm Terminal working directory is inside the project root:
   ```bash
   cd /Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI
   ```
2. Have the following three items open on separate desktop tabs/windows for instant switching:
   - [`07_Documentation/SkillSpark_Presentation.pptx`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/07_Documentation/SkillSpark_Presentation.pptx)
   - [`04_Evaluation/SkillSpark_Evaluation.xlsx`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/SkillSpark_Evaluation.xlsx) (`01_Dashboard` & `22_Final_Comparison` tabs)
   - [`06_Revision_Pack/SkillSpark_Revision_Pack.pdf`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/06_Revision_Pack/SkillSpark_Revision_Pack.pdf)
3. Verify offline Python checks respond instantaneously:
   ```bash
   python3 04_Evaluation/Tools/validate_response.py --version V3 --mode TEST 03_Model_Outputs/Free_Tier_Comparison/EXP-024_Free_ChatGPT_V3_Run01.json
   ```

---

## 2. Timed 5-Minute Examination Walkthrough

### Minute 0:00–1:00 — Problem Canvas, Dataset & Negative Constraint
- Open `07_Documentation/SkillSpark_Final_Report.pdf` (Page 1) or Slides 2–3.
- State the **Case Study (77B)**, **Business Question** (*Which topics produce the most incorrect AI answers?*), and **Special Constraint** (*NO CONTENT OUTSIDE THE PROVIDED NOTES*).
- Show [`01_Dataset/Source_Notes.txt`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/01_Dataset/Source_Notes.txt) (`60` atomic IDs: `ST01–ST20`, `SQL01–SQL20`, `REG01–REG20`) and explain how [`01_Dataset/Ground_Truth.csv`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/01_Dataset/Ground_Truth.csv) stays completely isolated from LLMs.

### Minute 1:00–2:15 — Prompt Library (`Demo_V3.txt`) & Live Execution Option
- Open [`02_Prompt_Library/Ready_To_Run/Demo_V3.txt`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Demo_V3.txt) (6-question subset: 2 per topic with strict V3 refusal constraint `"Information not available in the provided notes."`).
- **If live internet & Free-tier browser quota are active:**
  1. Copy `Demo_V3.txt` completely:
     ```bash
     pbcopy < 02_Prompt_Library/Ready_To_Run/Demo_V3.txt
     ```
  2. Open a fresh conversation on ChatGPT Free (`Think ON`) or Gemini Free (`Auto`).
  3. Paste `Demo_V3.txt`, start stopwatch on submit, wait for complete JSON output, copy response.
  4. Validate locally via CLI without touching archived files (`Incoming_Response.txt` preview check):
     ```bash
     pbpaste > /tmp/viva_live_demo.json
     python3 04_Evaluation/Tools/validate_response.py --version V3 --mode DEMO /tmp/viva_live_demo.json
     ```
- **Offline Fallback Procedure (Recommended if Wi-Fi fails or ChatGPT Free rate-limits):**
  Run deterministic validation on preserved Free-tier responses and compare `v1.0.0`-style historical evidence vs. `v1.1.0`:
  ```bash
  # Validate genuine ChatGPT Free Think V3 (EXP-024)
  python3 04_Evaluation/Tools/validate_response.py --version V3 --mode TEST 03_Model_Outputs/Free_Tier_Comparison/EXP-024_Free_ChatGPT_V3_Run01.json

  # Validate genuine Gemini Free Auto V3 (EXP-021)
  python3 04_Evaluation/Tools/validate_response.py --version V3 --mode TEST 03_Model_Outputs/Free_Tier_Comparison/EXP-021_Free_Gemini_V3_Run01.json

  # Inspect preserved historical Failed_Runs artifact from EXP-002 (revalidated under v1.1.0)
  python3 04_Evaluation/Tools/validate_response.py --version V2 --mode TEST 03_Model_Outputs/Failed_Runs/Fast_V2_Run01.json
  ```

### Minute 2:15–3:30 — Deterministic Verification (`sqlite3` + Python) & Metrics
- Demonstrate why AI self-verdicts cannot be trusted blindly (run exact `sqlite3` check on `Q13`/`Q15` where Free LLMs miscounted `Enrollments`):
  ```bash
  python3 -c "
  import sqlite3
  con = sqlite3.connect(':memory:')
  con.execute('CREATE TABLE Enrollments(Enrollment_ID TEXT, Learner_Code TEXT, Course_Code TEXT, Track TEXT, Score INTEGER)')
  rows = [
      ('E001','LRN-101','DA-1','Analytics',80), ('E002','LRN-102','DA-1','Analytics',90),
      ('E003','LRN-101','DA-2','Analytics',None), ('E004','LRN-103','DA-2','Analytics',70),
      ('E005','LRN-104','DB-1','Databases',85), ('E006','LRN-102','DB-1','Databases',85),
      ('E007','LRN-105','DB-2','Databases',None), ('E008','LRN-106','ML-1','Modeling',60),
      ('E009','LRN-104','ML-1','Modeling',90)
  ]
  con.executemany('INSERT INTO Enrollments VALUES (?,?,?,?,?)', rows)
  print('Q13 Overall:', con.execute('SELECT COUNT(*), COUNT(Score), SUM(Score), AVG(Score) FROM Enrollments').fetchone())
  print('Q15 GroupBy:', con.execute('SELECT Track, COUNT(*) AS Total_Rows, COUNT(Score) AS Graded_Rows, AVG(Score) FROM Enrollments GROUP BY Track').fetchall())
  "
  ```
- Show deterministic Cohort 1 metric computation and Excel Dashboard:
  ```bash
  python3 04_Evaluation/Tools/calculate_metrics.py
  ```

### Minute 3:30–4:30 — Results, Topic Error Answer & Reliability Honesty
- Switch to `SkillSpark_Evaluation.xlsx` (`22_Final_Comparison` & `01_Dashboard`):
  - Highlight the **690 reconciled observations** and clear separation between **Verified Free (`EXP-019–025`)** and **Paid Supplementary (`EXP-001–018`)**.
  - State the answer to the **Business Question**: **Statistics** caused the highest overall non-fully-correct rate (`8.33%` Free Comparison, `6.67%` Paid Comparison — driven by `Q03` `n-1` leakage and `Q01` missing ascending-sort rules), while **SQL** caused every strictly `Wrong` output on the Free tier (`Q13` `SUM=570`, `Q15` `Databases=2 vs 3`).
  - Point out honestly that Free Reliability stopped at **Run #1 (`EXP-025`)** while Paid Reliability ran all **10/10 runs (`300/300` Correct, `33.33%` exact-text agreement)**.

### Minute 4:30–5:00 — Revision Pack & Responsible AI Gate
- Show `06_Revision_Pack/SkillSpark_Revision_Pack.pdf` (30 source-grounded Qs `RS01–RR10`, 6 unsupported traps excluded) and `Revision_Verification.xlsx` (`Teacher_Approval = PENDING_TEACHER_REVIEW`).
- Finish on the **GO / NO-GO** governance gate: **GO** for academic demonstration; **NO-GO** for classroom distribution until teacher approval.

---

## 3. Troubleshooting Quick Fixes During Viva

| Symptom | Cause | Safe Fix |
| :--- | :--- | :--- |
| `validate_response.py` returns Exit 1 on live paste | Model wrapped JSON in ```json fences or missed a field | Inspect `/tmp/viva_live_demo.json`; never alter preserved files in `03_Model_Outputs/` |
| Free ChatGPT hits `Think` cap | Daily Free-tier reasoning quota reached | Use Offline Fallback JSON files (`EXP-024`, `EXP-025`) immediately |
| Excel shows formula text or stale cache | LibreOffice/macOS preview didn't recalc | Open in Microsoft Excel / LibreOffice Calc; all values also exist in CSVs |
