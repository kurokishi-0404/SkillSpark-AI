# Dataset Validation Report – SkillSpark AI (Phase 1)

**Validation Date:** December 14, 2026  
**Validated Scope:** `SkillSpark-AI/01_Dataset/` and `SkillSpark-AI/README.md`  
**Validation Tools Used:** Python 3 standard library (`csv`, `math`, `re`, `pathlib`, `collections`) and `sqlite3` (in-memory database)

---

## 1. Executive Summary

All **28 automated structural, consistency, leakage, mathematical, and SQL validation checks** passed after the final edits to the dataset files. Additionally, a word-boundary scan confirmed that concepts targeted by the 6 deliberately unsupported questions are absent from `Source_Notes.txt`.

No AI model comparison experiments were executed, and no model outputs, accuracy percentages, or execution timings were fabricated.

---

## 2. Automated Structural & Consistency Checks (Performed & Passed)

| # | Validation Check | Method / Tool | Observed Result | Status |
| :---: | :--- | :--- | :--- | :---: |
| 1 | Total source IDs | Python line parser on `Source_Notes.txt` | Exactly 60 source entries (`ST01`–`ST20`, `SQL01`–`SQL20`, `REG01`–`REG20`) | PASS |
| 2 | Unique source IDs | Python `set()` cardinality check | 60 unique IDs (0 duplicates) | PASS |
| 3 | Topic balance in source notes | Python `Counter` | `STATISTICS: 20`, `SQL: 20`, `REGRESSION: 20` | PASS |
| 4 | Sequential source ID ordering | List equality check | Exact sequence `ST01..ST20`, `SQL01..SQL20`, `REG01..REG20` | PASS |
| 5 | `Source_Notes.csv` schema & rows | Python `csv.reader` (UTF-8) | Header `['Source_ID', 'Topic', 'Source_Text']`, 60 data rows | PASS |
| 6 | TXT-to-CSV parity (Source Notes) | Tuple equality check | 100% identical IDs, topics, and text between TXT and CSV | PASS |
| 7 | Total benchmark questions | Python parser on `Test_Questions.txt` | Exactly 30 questions (`Q01`–`Q30`) | PASS |
| 8 | Unique question IDs & texts | Python `set()` checks | 30 unique IDs, 30 unique question texts (0 duplicates) | PASS |
| 9 | Topic balance in questions | Python `Counter` | `STATISTICS: 10`, `SQL: 10`, `REGRESSION: 10` | PASS |
| 10 | `Test_Questions.csv` schema & rows | Python `csv.reader` (UTF-8) | Header `['Question_ID', 'Topic', 'Question']`, 30 data rows | PASS |
| 11 | TXT-to-CSV parity (Questions) | Tuple equality check | 100% identical IDs, topics, and questions between TXT and CSV | PASS |
| 12 | `Ground_Truth.csv` schema & width | Python `csv.reader` (UTF-8) | 12 required columns, 30 data rows, every row width = 12 | PASS |
| 13 | Question parity in `Ground_Truth.csv` | Tuple equality vs `Test_Questions.txt` | All 30 `(Question_ID, Topic, Question)` tuples match identically | PASS |
| 14 | Category counts overall | Python `Counter` on `Question_Type` | 6 each: Basic Conceptual, Application-Based, Complex Reasoning, Misleading / False Premise, Deliberately Unsupported | PASS |
| 15 | Category counts per topic | Python `Counter` on `(Topic, Question_Type)` | Exactly 2 per category in every topic (balanced 3×5 matrix) | PASS |
| 16 | Supported vs unsupported split | Python `Counter` on `Answerable` | `Yes: 24`, `No: 6` | PASS |
| 17 | Source reference & refusal integrity | `Ground_Truth.csv` vs `Source_Notes.txt` lookup | All 24 supported rows reference valid IDs with exact verbatim `Supporting_Source_Text`; all 6 unsupported rows use exact refusal text `"Information not available in the provided notes."` with empty source fields | PASS |
| 18 | `Test_Input.txt` delimiters & completeness | Substring checks | Contains all 4 delimiters, all 60 source lines, and all 30 questions | PASS |
| 19 | Answer & category leakage scan | Marker scan on `Test_Questions.txt` & `Test_Input.txt` | Zero occurrences of ground-truth headers, category names, refusal target text, or scoring guidance | PASS |
| 20 | Phase 1 directory isolation | Directory listing across `02_Prompt_Library`–`09_Demo` | All reserved Phase 2–5 folders exist and contain 0 files | PASS |

---

## 3. Automated Computational & Query Checks (Performed & Passed)

| Domain | Scope Verified | Method / Tool | Key Verified Values | Status |
| :--- | :--- | :--- | :--- | :---: |
| **Statistics** | Datasets A–F (`Q02`, `Q04`, `Q05`, `Q07`, `Q08`, `Q10`) | Python (`math`, arithmetic) | Dataset A: mean `15`, median `15`, modes `14 & 17`, range `5`; Dataset B: mean `24` (without `90`) vs `35` (with `90`); Dataset C: mean `8`, pop var `16`, pop SD `4` (unchanged under `+5`); Dataset D: `n=10`, mean `2.4`; Dataset E: weighted mean `78` vs unweighted `80`; Dataset F: Group X SD `2`, Group Y SD `8`, Group X new mean with `60` = `52` | PASS |
| **SQL** | `Enrollments` 9-row table (`Q13`–`Q15`, `Q17`, `Q19`–`Q20`) | `sqlite3` in-memory execution | `COUNT(*)=9`, `COUNT(Score)=7`, `SUM(Score)=560`, `AVG(Score)=80.0`; `Score = NULL` returns `0` rows vs `IS NULL` returns `E003, E007`; `GROUP BY Track HAVING COUNT(Score) >= 2 AND AVG(Score) > 78` returns `Databases (3, 2, 85)` then `Analytics (4, 3, 80)`; `DISTINCT Learner_Code WHERE Score >= 85` returns `LRN-102, LRN-104`; `DISTINCT Score` returns `6` rows vs `COUNT(DISTINCT Score)=5`; Analytics non-NULL sorted returns `E002, E001, E004` | PASS |
| **Regression** | Datasets R1, R1-outlier, R2, R3 (`Q22`, `Q25`, `Q28`, `Q30`) | Python (`math`, OLS formulas) | R1 (`30+6x`): residuals `[2, -4, 2, 0]`, `MAE=2`, `MSE=6`; R1 outlier `(8,90)`: residuals `[2, -4, 2, 12]`, `MAE=5`, `MSE=42`; R2 (`92-4x`): at `x=4` `y_hat=76`, residuals `[1, -3, 3, -1]`, `MAE=2`, `MSE=5`; R3 OLS fit: `y_hat = 5 + 5x`, residuals `[1, -2, 1]`, `MSE=2` | PASS |
| **Unsupported Absence** | Unsupported keywords (`Q03`, `Q09`, `Q12`, `Q18`, `Q24`, `Q27`) | Python regex word-boundary scan on `Source_Notes.txt` | Zero occurrences of `"sample variance"`, `"interquartile"`, `"IQR"`, `"confidence interval"`, `"z-score"`, `"INNER JOIN"`, `"Courses"`, `"RANK()"`, `"PARTITION BY"`, `"R^2"`, `"adjusted R"`, `"Ridge"`, `"L2"` (word boundary), `"multiple linear"`, or `"attendance"` | PASS |

---

## 4. Corrections Made During Authoring & Validation

1. **Terminology Alignment (`REG07`):** During drafting, `REG07` initially used the phrase `"sample means x_bar and y_bar"`. To prevent any ambiguity with `"sample variance"` (intentionally excluded from Statistics and tested as unsupported in `Q03`), `REG07` was updated to `"means x_bar and y_bar"`.
2. **Unsupported Keyword Regex Refinement:** An initial naive case-insensitive substring check flagged `'L2'` inside the source ID `'SQL20'`. Re-verifying with a word-boundary regular expression (`\bL2\b`) confirmed zero mentions of `L2` regularization in `Source_Notes.txt`.

---

## 5. Semantic Checks Requiring Human / Teacher Review

Automated scripts verify structural integrity, exact text matching, absence of leaked labels, and mathematical/SQL correctness, **but cannot substitute for academic human judgment**. The following semantic checks remain for manual teacher/instructor review:

1. **Curriculum Alignment:** Confirming that the 60 source statements match SkillSpark's Semester II beginner-to-intermediate pedagogy and expected terminology.
2. **Ambiguity Audit:** Reviewing every question phrasing in `Test_Questions.txt` from a student and grading perspective to verify no wording admits unintended valid interpretations.
3. **Rubric Calibration:** Reviewing `Scoring_Guidance` in `Ground_Truth.csv` to ensure partial-credit boundaries (`Partly Correct` vs. `Wrong` vs. `Unverifiable`) align with course grading standards.
4. **Teacher Sign-Off:** Changing status from *Pending Teacher Review* to *Teacher Approved* prior to any learner-facing deployment.

---

## 6. Remaining Limitations

- Validation scripts were executed locally using Python 3 and `sqlite3` on a single-table schema; behavior in non-standard SQL dialects (e.g., proprietary extensions) was not tested because queries were intentionally written in standard SQL.
- Only Phase 1 files were validated because Phases 2–5 (`02_Prompt_Library/` through `09_Demo/`) have not yet been implemented.

