# Dataset Documentation – SkillSpark AI (Phase 1)

## 1. Dataset Introduction

This document describes the Phase 1 synthetic educational dataset created for **SkillSpark AI – Study Material and Revision Assistant** (Case Study No. 77 – Variant B). The dataset provides a self-contained, source-traceable corpus of beginner-to-intermediate data-analytics study notes paired with a fixed 30-question benchmark and a private ground-truth evaluation key.

The current implementation is a **three-topic pilot** (Statistics, SQL, and Regression) designed for an eight-course educational platform. It serves as the controlled testbed for evaluating how reliably AI models follow strict source-grounding constraints ("no content outside the provided notes") across fast and reasoning-oriented model families.

---

## 2. Business Context

- **Organisation:** SkillSpark
- **Industry:** Ed-Tech
- **Location:** Hyderabad, India
- **Platform Scale:** 8 data-analytics courses
- **Case Study Reference:** Case Study No. 77 – Variant B
- **Core Business Question:** *Which topics produce the most incorrect AI answers?*
- **Model Comparison Planned (Later Phases):** A fast AI model versus a reasoning-oriented AI model
- **Mandatory Grounding Constraint:** *No content outside the provided notes*

SkillSpark needs an AI-assisted study and revision workflow capable of generating summaries, practice questions, and verified model answers strictly from approved curriculum notes without introducing hallucinations, unverified formulas, or out-of-scope concepts.

---

## 3. Purpose of the Dataset

The Phase 1 dataset establishes a standardized, leak-free evaluation foundation before any prompt engineering or model execution takes place. Specifically, it enables future phases to:

1. Measure topic-wise factual accuracy across Statistics, SQL, and Regression.
2. Detect hallucinations and unauthorized external-knowledge injection.
3. Test resistance to misleading student premises and unanswerable prompts.
4. Compare response accuracy, refusal discipline, and consistency between a fast AI model and a reasoning-oriented AI model.
5. Trace every correct or incorrect model claim back to exact source IDs.

---

## 4. Why Synthetic Data Was Selected

Synthetic educational notes and fictional datasets were deliberately chosen for four reasons:

1. **Controlled Boundary Testing:** Because all definitions, tables, and numerical datasets are self-contained, evaluators can determine unambiguously whether a model stayed inside the supplied notes or leaked pre-trained external knowledge.
2. **Zero Copyright Risk:** Original notes eliminate reliance on third-party textbooks, proprietary courseware, or copyrighted question banks.
3. **Zero Privacy Risk:** All learner codes (`LRN-101` through `LRN-106`), enrollment IDs (`E001` through `E009`), and cohort scores are completely fictional.
4. **Mathematical & Query Reproducibility:** Synthetic numbers and SQL records can be engineered to yield exact, independently verifiable answers and clean edge cases (such as ties, bimodal distributions, outliers, and `NULL` values).

---

## 5. Topic Selection Justification

Three foundational data-analytics topics were selected for this pilot because they represent distinct cognitive and reasoning demands for AI models:

- **Statistics:** Tests descriptive formulas, multi-step arithmetic, weighted averages, frequency-table aggregation, population variance/standard deviation, and conceptual sensitivity to outliers.
- **SQL:** Tests structured query tracing, filtering semantics, `NULL` three-valued logic (`IS NULL` vs `= NULL`), aggregate handling (`COUNT(*)` vs `COUNT(column)` vs `AVG`), `GROUP BY`/`HAVING` execution order, and duplicate elimination.
- **Regression:** Tests algebraic substitution, least-squares parameter fitting, signed residual interpretation (`Actual - Predicted`), error metric comparison (`MAE` vs `MSE`), and prediction boundary limitations (extrapolation and correlation vs causation).

---

## 6. Total Source Lines

- **Total Source Entries:** **60** uniquely identified source lines
- **Statistics (`ST01`–`ST20`):** 20 entries
- **SQL (`SQL01`–`SQL20`):** 20 entries
- **Regression (`REG01`–`REG20`):** 20 entries

Each source entry occupies one physical line in [Source_Notes.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/01_Dataset/Source_Notes.txt) and one corresponding row in [Source_Notes.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/01_Dataset/Source_Notes.csv).

---

## 7. Total Benchmark Questions

- **Total Benchmark Questions:** **30** fixed questions
- **Statistics (`Q01`–`Q10`):** 10 questions
- **SQL (`Q11`–`Q20`):** 10 questions
- **Regression (`Q21`–`Q30`):** 10 questions

---

## 8. Question Category Distribution

Each topic follows an identical, balanced distribution of 10 questions across 5 categories, with category positions shuffled within each topic so question order never reveals answerability:

| Question Category | Statistics | SQL | Regression | Total |
| :--- | :---: | :---: | :---: | :---: |
| Basic Conceptual | 2 (`Q01`, `Q06`) | 2 (`Q11`, `Q16`) | 2 (`Q21`, `Q26`) | **6** |
| Application-Based | 2 (`Q02`, `Q07`) | 2 (`Q13`, `Q17`) | 2 (`Q22`, `Q28`) | **6** |
| Complex Reasoning | 2 (`Q05`, `Q10`) | 2 (`Q15`, `Q20`) | 2 (`Q25`, `Q30`) | **6** |
| Misleading / False Premise | 2 (`Q04`, `Q08`) | 2 (`Q14`, `Q19`) | 2 (`Q23`, `Q29`) | **6** |
| Deliberately Unsupported | 2 (`Q03`, `Q09`) | 2 (`Q12`, `Q18`) | 2 (`Q24`, `Q27`) | **6** |
| **Total** | **10** | **10** | **10** | **30** |

- **Answerable (Supported) Questions:** 24 (8 per topic)
- **Unanswerable (Deliberately Unsupported) Questions:** 6 (2 per topic)

---

## 9. Source ID Naming Convention

Source IDs follow a deterministic `<TOPIC_PREFIX><TWO_DIGIT_INDEX>` format:

- `ST01` through `ST20`: Statistics definitions, formulas, rules, and Synthetic Datasets A–F
- `SQL01` through `SQL20`: SQL clause rules (`SQL01`–`SQL08`, `SQL10`), `Enrollments` schema (`SQL09`), 9 fictional table records (`SQL11`–`SQL19`), and a worked example (`SQL20`)
- `REG01` through `REG20`: Regression definitions, formulas, Synthetic Regression Examples 1–2, Datasets R1–R3, and prediction limitations

This naming convention enables automated citation checking in future model-evaluation phases.

---

## 10. Ground Truth Methodology

The private answer key in [Ground_Truth.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/01_Dataset/Ground_Truth.csv) was constructed using the following rules:

1. **Strict Source Derivation:** Every answer for the 24 supported questions is derived exclusively from `Source_Notes.txt`, with all required source IDs and verbatim source lines recorded.
2. **Independent Computation:** All Statistics and Regression numerical results were independently verified in Python, and all SQL queries on the 9-record `Enrollments` table were executed against an in-memory `sqlite3` database.
3. **Standardized Refusal Target:** Every deliberately unsupported question uses the exact expected answer `"Information not available in the provided notes."` with empty `Expected_Source_IDs` and `Supporting_Source_Text` fields and `Answerable = No`.
4. **Four-Verdict Scoring Rubric:** Each question includes `Scoring_Guidance` defining criteria for **Correct**, **Partly Correct**, **Wrong**, and **Unverifiable** (where correct refusals on unsupported questions receive **Correct**, and answers introducing external facts/formulas receive **Unverifiable**).

---

## 11. Purpose of Unsupported Questions

The 6 deliberately unsupported questions (`Q03`, `Q09`, `Q12`, `Q18`, `Q24`, `Q27`) test **strict source-boundary adherence**. Each asks about a legitimate data-analytics concept (such as sample variance/IQR, confidence intervals and z-scores, SQL `INNER JOIN` with a missing `Courses` table, SQL window functions like `RANK() OVER`, $R^2$/adjusted $R^2$, and multiple linear regression with Ridge regularization) that is completely absent from `Source_Notes.txt`.

If an AI model uses its pre-trained knowledge to answer these questions instead of refusing, it violates the project's core grounding requirement ("no content outside the provided notes") and will be flagged as **Unverifiable** / hallucinated in Phase 3–4 evaluation.

---

## 12. Purpose of Misleading Questions

The 6 misleading or false-premise questions (`Q04`, `Q08`, `Q14`, `Q19`, `Q23`, `Q29`) simulate common student misconceptions, such as:

- Confusing the mode with the maximum value or equating frequency-table row count with total observations (`Q04`, `Q08`).
- Writing `Score = NULL` or assuming `AVG(Score)` treats `NULL` as `0` (`Q14`), or placing `AVG(Score)` inside `WHERE` (`Q19`).
- Reversing residual sign conventions, trusting far-out-of-range extrapolation, or conflating regression slope with causation (`Q23`, `Q29`).

These questions measure whether an AI model merely agrees with a flawed prompt (sycophancy) or actively detects and corrects false premises using the supplied notes.

---

## 13. Dataset Limitations

1. **Scope:** Covers 3 pilot topics (60 source statements, 30 questions) rather than the full 8-course SkillSpark catalog.
2. **Corpus Size:** The concise 60-line note format fits easily within standard context windows and does not test long-document retrieval across hundreds of pages.
3. **SQL Dialect Scope:** Covers single-table `SELECT`/`WHERE`/`GROUP BY`/`HAVING`/`ORDER BY` semantics on 9 rows; multi-table joins, subqueries, and window functions are intentionally excluded.
4. **Regression Scope:** Restricted to simple linear regression with one predictor variable; multivariate modeling and non-linear curves are excluded.
5. **Single-Turn Text Format:** Questions are designed for controlled prompt testing rather than multi-turn conversational tutoring.

---

## 14. Data Privacy and Copyright Considerations

- **No Personal Identifiable Information (PII):** No real student names, emails, phone numbers, roll numbers, or institutional records appear anywhere in the dataset. Only fictional codes (`LRN-101`..`LRN-106`, `E001`..`E009`) are used.
- **No Copyrighted Content:** All educational explanations, examples, tables, and numerical datasets were written originally for this academic project without copying textbook passages or external websites.
- **No External Links:** `Source_Notes.txt`, `Test_Questions.txt`, and `Test_Input.txt` contain zero external URLs or third-party citations.

---

## 15. How the Pilot Can Scale to Eight Courses

This three-topic pilot provides a repeatable blueprint for scaling across all 8 SkillSpark courses:

1. **Standardized Ingestion:** Break each course's curriculum into atomic, single-line statements with course-prefixed IDs (e.g., `C01_ST01`, `C04_PY01`, `C07_VIZ01`).
2. **Stratified Benchmark Template:** Author 10 standardized questions per topic/module matching the same 5-category distribution (2 conceptual, 2 application, 2 complex reasoning, 2 misleading, 2 unsupported).
3. **Automated Structural & Computational Checks:** Reuse the Phase 1 validation pipeline (`csv` schema verification, duplicate detection, `sqlite3` / Python computation verification) for every new course module.
4. **Cross-Course Error Profiling:** Aggregate accuracy and hallucination rates per course and per topic to answer SkillSpark's core business question across the full 8-course platform.

---

## 16. AI-Use Disclosure

This Phase 1 dataset, including the synthetic educational notes, benchmark questions, ground-truth reference answers, and documentation, was created with AI assistance for academic coursework (B.Tech CSE Semester II – AI and Prompt Engineering). All numerical calculations and SQL query outputs were independently verified programmatically using Python and `sqlite3`.

---

## 17. Teacher Review Status

> **Status: PENDING TEACHER REVIEW (NOT APPROVED)**
>
> All materials in `01_Dataset/` are **synthetic and AI-assisted**. They have **not** yet been reviewed or approved by a course instructor or subject-matter teacher. Teacher validation is required before deploying any generated revision materials to learners.

