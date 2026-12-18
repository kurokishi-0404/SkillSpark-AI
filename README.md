# SkillSpark AI – Study Material and Revision Assistant

**Case Study:** Case Study No. 77 – Variant B  
**Organisation:** SkillSpark (Ed-Tech, Hyderabad, India)  
**Platform Scale:** 8 Data-Analytics Courses (Current Pilot: 3 Topics)  
**Academic Context:** B.Tech CSE Semester II – AI and Prompt Engineering Examination Project  
**Student Name:** Sumit Shingole (`[Roll No. Placeholder]` / `[Division Placeholder]` / `[Faculty Name Placeholder]`)  
**Current Implementation Status:** **Phases 1–9 Completed** (`60` synthetic notes, `30` benchmark Qs, `690` active audited observations across Verified Free Primary & Paid Supplementary cohorts, `22`-sheet interactive Excel workbook, Student Revision Pack (`DOCX/PDF/XLSX`), `6` Technical PDFs, `3`-page Final Report, `12`-slide Presentation, `09_Demo/` Viva Pack & `10_Final_Submission/` ZIP — **NO-GO for Student Distribution Pending Teacher Approval**)

---

## Problem Statement

Ed-Tech platforms like **SkillSpark** serve learners across multiple technical courses and increasingly explore AI assistants to summarize study material, create practice questions, and verify student answers. However, general-purpose AI models frequently hallucinate unsupported claims, apply external formulas not taught in the syllabus, or fail to catch misleading assumptions in student queries.

**Core Business Question:**  
*Which topics produce the most incorrect AI answers when strictly constrained to provided study notes ("no content outside the provided notes")?*

This project investigates that question by comparing a **fast AI model** against a **reasoning-oriented AI model** on a controlled, source-traceable study corpus.

---

## Project Objectives

Over its full lifecycle, the SkillSpark AI prompt workflow is designed to:

1. Read teacher-approved educational notes.
2. Generate topic-wise summaries.
3. Generate practice questions.
4. Generate model answers.
5. Verify every answer against the original source.
6. Detect hallucinations and unsupported claims.
7. Compare two AI models (fast vs. reasoning-oriented).
8. Measure accuracy and reliability.
9. Generate a verified revision pack.

---

## Eight-Course Business Context & Three-Topic Pilot

SkillSpark operates **8 data-analytics courses** in Hyderabad, India. To establish a rigorous, measurable evaluation methodology before scaling across all eight courses, **Phase 1** implements a controlled **three-topic pilot**:

1. **Statistics** (`ST01`–`ST20`, `Q01`–`Q10`) – Descriptive measures, weighted mean, frequency tables, population variance/standard deviation, and outlier effects.
2. **SQL** (`SQL01`–`SQL20`, `Q11`–`Q20`) – Core querying, `NULL` logic, `DISTINCT`, aggregations, `GROUP BY`/`HAVING`, and a 9-record `Enrollments` table.
3. **Regression** (`REG01`–`REG20`, `Q21`–`Q30`) – Simple linear regression, least-squares fitting, residuals, `MAE` vs. `MSE`, extrapolation, and correlation vs. causation.

Once validated on these three topics, the same source-ID schema, 5-category benchmark structure, and evaluation rubric can scale uniformly to all 8 courses.

---

## Project Directory Structure

```text
SkillSpark-AI/
├── 01_Dataset/                  # Populated in Phase 1: notes, questions, ground truth, docs, validation
│   ├── Source_Notes.txt
│   ├── Source_Notes.csv
│   ├── Test_Questions.txt
│   ├── Test_Questions.csv
│   ├── Test_Input.txt
│   ├── Ground_Truth.csv
│   ├── Dataset_Documentation.md
│   └── Dataset_Validation_Report.md
├── 02_Prompt_Library/           # Populated in Phase 3: individual prompts, master V1-V3, ready-to-run, docs
│   ├── Individual_Prompts/
│   │   ├── P1_Summarisation.txt
│   │   ├── P2_Question_Generation.txt
│   │   ├── P3_Answer_Generation.txt
│   │   ├── P4_Verification.txt
│   │   ├── P5_Correction.txt
│   │   └── P6_Revision_Pack.txt
│   ├── Master_Prompts/
│   │   ├── Master_Prompt_V1.txt
│   │   ├── Master_Prompt_V2.txt
│   │   └── Master_Prompt_V3.txt
│   ├── Ready_To_Run/
│   │   ├── Test_V1.txt
│   │   ├── Test_V2.txt
│   │   ├── Test_V3.txt
│   │   ├── Generate_V3.txt
│   │   └── Demo_V3.txt
│   └── Documentation/
│       ├── Prompt_Library.md
│       ├── Version_History.md
│       ├── Prompt_Engineering_Techniques.md
│       ├── JSON_Schemas.md
│       ├── Execution_Guide.md
│       └── Prompt_Validation_Report.md
├── 03_Model_Outputs/            # Phase 4A–4B recorded runs (EXP-001..EXP-008 raw & parsed JSON)
│   ├── Incoming_Response.txt    # Staging file holding EXP-008 payload
│   ├── Fast_Model/              # Fast_V1_Run01.json, Fast_V3_Run01.json, Fast_V3_Run02.json
│   ├── Reasoning_Model/         # Reasoning_V1_Run01.json, Reasoning_V2_Run01.json, Reasoning_V3_Run01.json, Reasoning_V3_Run02.json
│   ├── Reliability_Runs/        # Empty (reserved for 10-run reliability suite)
│   ├── Failed_Runs/             # Fast_V2_Run01.json (historical v1.0.0 evidence preserved)
│   └── Raw_Responses/           # Untouched raw archives EXP-001 through EXP-008
├── 04_Evaluation/               # Populated in Phase 4A–6A: tools, audit logs, reliability prep, analysis & workbook
│   ├── Tools/
│   │   ├── record_run.py
│   │   ├── record_reliability.py
│   │   ├── validate_response.py
│   │   ├── extract_responses.py
│   │   ├── calculate_metrics.py
│   │   ├── analyse_reliability.py
│   │   └── generate_workbook.py
│   ├── Experiment_Log.csv
│   ├── Experiment_Inclusion.csv
│   ├── Reliability_Log.csv
│   ├── Reliability_Audit.csv
│   ├── Response_Audit.csv
│   ├── Response_Audit_Backup_Before_EXP008_Correction.csv
│   ├── Semantic_Audit.csv
│   ├── Topic_Error_Analysis.csv
│   ├── Revalidation_Log.csv
│   ├── Hallucination_Log.csv
│   ├── SkillSpark_Evaluation.xlsx
│   ├── Experiment_Instructions.md
│   ├── Reliability_Execution_Guide.md
│   ├── Experiment_Methodology.md
│   ├── Experiment_Summary.md
│   ├── Experiment_Issues_Log.md
│   ├── Prompt_Improvement_Analysis.md
│   ├── Preliminary_Analysis.md
│   ├── Experiment_System_Validation.md
│   ├── Phase_4B_Validation.md
│   ├── Phase_5_Validation.md
│   └── Phase_6A_Validation.md
├── 05_Workflow/                 # Populated in Phase 2: problem canvas, workflow maps, contracts, oversight
│   ├── Problem_Canvas.md
│   ├── Workflow_Map.mmd
│   ├── Evaluation_Workflow.mmd
│   ├── Workflow_Explanation.md
│   ├── Interface_Contracts.md
│   ├── Human_Oversight.md
│   └── Phase_2_Validation.md
├── 06_Revision_Pack/            # Empty (reserved for verified revision pack outputs)
├── 07_Documentation/            # Empty (reserved for final project report/slides)
├── 08_Screenshots/              # Empty (reserved for execution screenshots)
├── 09_Demo/                     # Empty (reserved for final demonstration assets)
└── README.md                    # Project overview (updated for Phase 2)
```

> **Note:** Phases 1–5 have populated `01_Dataset/`, `02_Prompt_Library/`, `03_Model_Outputs/`, `04_Evaluation/` (including the 14-sheet `SkillSpark_Evaluation.xlsx` dashboard), `05_Workflow/`, and `08_Screenshots/`. `03_Model_Outputs/Reliability_Runs/`, `06_Revision_Pack/`, `07_Documentation/`, and `09_Demo/` remain reserved for reliability execution and final deliverables.

---

## Dataset Description (`01_Dataset/`)

| File | Format | Purpose | Visibility / Role |
| :--- | :--- | :--- | :--- |
| [Source_Notes.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/01_Dataset/Source_Notes.txt) | Plain Text | 60 uniquely identified synthetic educational lines (20 per topic) | Model input (source corpus) |
| [Source_Notes.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/01_Dataset/Source_Notes.csv) | CSV (UTF-8) | Structured table (`Source_ID`, `Topic`, `Source_Text`) matching TXT | Programmatic processing |
| [Test_Questions.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/01_Dataset/Test_Questions.txt) | Plain Text | 30 fixed benchmark questions (10 per topic, 5 categories shuffled) | Model input (evaluation prompt) |
| [Test_Questions.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/01_Dataset/Test_Questions.csv) | CSV (UTF-8) | Structured table (`Question_ID`, `Topic`, `Question`) matching TXT | Programmatic processing |
| [Test_Input.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/01_Dataset/Test_Input.txt) | Plain Text | Combined copy-paste file with clear delimiters and zero answer leakage | Controlled model testing |
| [Ground_Truth.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/01_Dataset/Ground_Truth.csv) | CSV (UTF-8) | Private reference answer key with source IDs, derivations, and rubric | Evaluator-only (never fed to models) |
| [Dataset_Documentation.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/01_Dataset/Dataset_Documentation.md) | Markdown | Detailed dataset design, methodology, scaling plan, and disclosures | Project documentation |
| [Dataset_Validation_Report.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/01_Dataset/Dataset_Validation_Report.md) | Markdown | Automated & manual validation checks and results | Quality assurance |

---

## Workflow Design & Governance (`05_Workflow/` – Phase 2)

| File | Format | Purpose |
| :--- | :--- | :--- |
| [Problem_Canvas.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/05_Workflow/Problem_Canvas.md) | Markdown | One-page problem canvas covering User, Input, Output, Pain Point, Success Measure, Risk, proposed targets, 8-course scaling, and negative constraint |
| [Workflow_Map.mmd](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/05_Workflow/Workflow_Map.mmd) | Mermaid | Four-stage educational workflow diagram (Stage 1 Notes → Stage 2 Generation → Stage 3 Verification → Stage 4 Revision Pack) with gates, retry caps, and human checkpoints |
| [Evaluation_Workflow.mmd](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/05_Workflow/Evaluation_Workflow.mmd) | Mermaid | Controlled fast vs. reasoning model evaluation diagram with isolated `Ground_Truth.csv`, 6 refusal checks, and 10 reliability runs |
| [Workflow_Explanation.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/05_Workflow/Workflow_Explanation.md) | Markdown | Stage-by-stage technical specification, prompt chaining & grounding concepts, and illustrative `Q22` worked example |
| [Interface_Contracts.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/05_Workflow/Interface_Contracts.md) | Markdown | JSON contracts for `P1`–`P6`, consistent schema, 4 verdicts, standardized refusal message, and `GENERATE`/`TEST`/`DEMO` modes |
| [Human_Oversight.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/05_Workflow/Human_Oversight.md) | Markdown | Human-in-the-Loop (HITL) governance, 4 mandatory checkpoints, teacher checklist, and `NO-GO FOR STUDENT DISTRIBUTION` policy |
| [Phase_2_Validation.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/05_Workflow/Phase_2_Validation.md) | Markdown | Phase 2 validation log, JSON/schema checks, rendering disclosure, and Mermaid Live Editor export guide |

---

## Prompt Library, Master Prompts & Execution (`02_Prompt_Library/` – Phase 3)

| Category / File | Purpose | Link |
| :--- | :--- | :--- |
| **Individual Prompts (`P1`–`P6`)** | Modular 6-building-block prompts aligned with `Interface_Contracts.md` | [Prompt_Library.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Documentation/Prompt_Library.md) |
| **Master Prompts (`V1`–`V3`)** | Single-change controlled versions supporting `TEST`, `GENERATE`, and `DEMO` modes | [Version_History.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Documentation/Version_History.md) |
| **Ready-to-Run (`Test_V1`–`V3`)** | Zero-placeholder copy-paste benchmark files combining `V1`/`V2`/`V3` with `Test_Input.txt` | [Test_V3.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Test_V3.txt) |
| **Ready-to-Run (`Generate_V3`)** | Zero-placeholder practice-question generation prompt with `Source_Notes` only | [Generate_V3.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Generate_V3.txt) |
| **Ready-to-Run (`Demo_V3`)** | Compact 6-question live demo prompt (`Q01`, `Q05`, `Q11`, `Q15`, `Q22`, `Q24`) | [Demo_V3.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Demo_V3.txt) |
| **Execution Guide** | Step-by-step free-tier run instructions, timing, screenshots, and naming scheme | [Execution_Guide.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Documentation/Execution_Guide.md) |
| **Prompt Techniques & Schemas** | Beginner guide to 14 prompt engineering techniques and JSON field contracts | [Prompt_Engineering_Techniques.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Documentation/Prompt_Engineering_Techniques.md) / [JSON_Schemas.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Documentation/JSON_Schemas.md) |
| **Phase 3 Validation Report** | Automated checks confirming 6-block completeness, diffs, and zero leakage | [Prompt_Validation_Report.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Documentation/Prompt_Validation_Report.md) |

---

## Experiment Management & Response Collection (`04_Evaluation/` – Phase 4A)

| File | Purpose | Link |
| :--- | :--- | :--- |
| **Run Recorder** | Archives raw AI text from `Incoming_Response.txt`, validates JSON, prevents overwrites, and logs metadata | [record_run.py](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Tools/record_run.py) |
| **JSON Response Validator** | Checks JSON syntax, `Q01`–`Q30` completeness, wording, verdicts, source IDs, and version-aware citations | [validate_response.py](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Tools/validate_response.py) |
| **Audit Extractor** | Consolidates parsed runs into `Response_Audit.csv` joined with `Ground_Truth.csv`, preserving manual grades | [extract_responses.py](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Tools/extract_responses.py) |
| **Experiment Log** | Run-level metadata, timing, completeness, and file pointer log (`EXP-001`–`EXP-008`) | [Experiment_Log.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Experiment_Log.csv) |
| **Inclusion & Revalidation** | Primary vs. duplicate/supplementary eligibility and `v1.1.0` revalidation records | [Experiment_Inclusion.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Experiment_Inclusion.csv) / [Revalidation_Log.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Revalidation_Log.csv) |
| **Response Audit** | Consolidated 180 active rows (`EXP-001, 002, 004, 005, 006, 008`) + historical backup | [Response_Audit.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Response_Audit.csv) / [Response_Audit_Backup_Before_EXP008_Correction.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Response_Audit_Backup_Before_EXP008_Correction.csv) |
| **Hallucination Log** | Candidate external knowledge leakage (`HAL-001`: `EXP-002` `Q03`) | [Hallucination_Log.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Hallucination_Log.csv) |
| **Methodology, Summary & Issues** | Controlled setup, actual recorded summary table, and evidence audit log | [Experiment_Methodology.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Experiment_Methodology.md) / [Experiment_Summary.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Experiment_Summary.md) / [Experiment_Issues_Log.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Experiment_Issues_Log.md) |
| **Experiment Instructions** | Beginner macOS terminal walkthrough for manual free-tier collection and recording | [Experiment_Instructions.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Experiment_Instructions.md) |
| **Semantic Audit & Metrics** | 180 source-evaluated records (`Pending Human Review`) & 15-metric calculator | [Semantic_Audit.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Semantic_Audit.csv) / [calculate_metrics.py](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Tools/calculate_metrics.py) |
| **Excel Evaluation Workbook** | 22-sheet interactive workbook with KPI cards, 15 charts, reliability & free-tier sheets | [SkillSpark_Evaluation.xlsx](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/SkillSpark_Evaluation.xlsx) / [generate_workbook.py](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Tools/generate_workbook.py) / [workbook_phase6cd.py](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Tools/workbook_phase6cd.py) |
| **Topic & Prompt Analyses** | Business question answer (`STATISTICS` highest non-full rate) & `V1`/`V2`/`V3` deltas | [Topic_Error_Analysis.csv](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Topic_Error_Analysis.csv) / [Prompt_Improvement_Analysis.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Prompt_Improvement_Analysis.md) / [Preliminary_Analysis.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Preliminary_Analysis.md) |
| **Validation Reports** | Validation logs across Phases 4A, 4B, 5, 6A, and 6B–6D | [Experiment_System_Validation.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Experiment_System_Validation.md) / [Phase_4B_Validation.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Phase_4B_Validation.md) / [Phase_5_Validation.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Phase_5_Validation.md) / [Phase_6A_Validation.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Phase_6A_Validation.md) / [Phase_6CD_Validation.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Phase_6CD_Validation.md) |
| **Reliability & Free-Tier Reports (Phase 6B–6D)** | 300-row paid reliability analysis, access-tier audit, 180-row free comparison, preserved Run #1 & final recommendation | [Reliability_Report.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Reliability_Report.md) / [Access_Tier_Audit.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Access_Tier_Audit.md) / [Free_Tier_Compliance_Report.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Free_Tier_Compliance_Report.md) / [Final_Model_Recommendation.md](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Final_Model_Recommendation.md) |
| **Sanitised Submission Screenshots** | 25 PII-redacted UI & tier-verification screenshots (`08_Screenshots/Sanitised_For_Submission/`) | [Sanitised_For_Submission](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/08_Screenshots/Sanitised_For_Submission) |

---

## How the Files Will Be Used in Later Phases

1. **Controlled Model Testing:** Copy or pass `01_Dataset/Test_Input.txt` (alongside Phase 2 system prompts from `02_Prompt_Library/`) into both the fast AI model and the reasoning-oriented AI model. Never provide `Ground_Truth.csv` to the models under test.
2. **Output Archival:** Save raw model responses in `03_Model_Outputs/Fast_Model/`, `03_Model_Outputs/Reasoning_Model/`, and repeated-run consistency logs in `03_Model_Outputs/Reliability_Runs/`.
3. **Blind & Rubric-Based Grading:** Score model outputs against `01_Dataset/Ground_Truth.csv` using the four verdicts (`Correct`, `Partly Correct`, `Wrong`, `Unverifiable`) and store results in `04_Evaluation/`.
4. **Revision Pack Generation:** Compile only source-verified summaries, questions, and answers into `06_Revision_Pack/`.

---

## Future Project Phases

- **Phase 4 – Controlled Model Execution & Evaluation:** Run [Test_V1.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Test_V1.txt), [Test_V2.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Test_V2.txt), and [Test_V3.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Test_V3.txt) on free-tier fast and reasoning models (plus 10 reliability runs) in `03_Model_Outputs/`, then grade raw outputs against isolated `Ground_Truth.csv` in `04_Evaluation/` to answer which topics produce the most incorrect AI answers.
- **Phase 5 – Verified Revision Pack & Final Reporting:** Assemble the teacher-approved revision pack (`06_Revision_Pack/`), final documentation (`07_Documentation/`), screenshots (`08_Screenshots/`), and demo materials (`09_Demo/`).

---

## Responsible AI Principles

- **Strict Grounding (No External Knowledge):** Models must rely solely on the provided source notes and explicitly refuse unsupported queries rather than inventing or importing external facts.
- **AI-Use Transparency:** The Phase 1 synthetic notes and benchmark materials are openly disclosed as AI-assisted.
- **Human-in-the-Loop Governance:** All synthetic educational content is marked **Pending Teacher Review** and is **not** claimed to be teacher-approved.
- **Privacy & Copyright Protection:** Only fictional identifiers and original synthetic examples are used; no real student data or copyrighted textbook passages are included.
- **Experimental Integrity:** No model outputs, accuracy percentages, or execution timings are fabricated prior to running actual experiments.

---

## Current Implementation Status

- **Phase 1 (Dataset & Project Foundation):** **Complete** (`01_Dataset/` — Pending Teacher Review)
- **Phase 2 (Problem Canvas, Workflow Design, Validation Gates & Interface Contracts):** **Complete** (`05_Workflow/` — Diagram `.mmd` sources ready; manual SVG export pending Mermaid Live Editor)
- **Phase 3 (Prompt Library, Master Prompt Versioning & Ready-to-Run Suite):** **Complete** (`02_Prompt_Library/` — Structural validation passed; model execution not yet run)
- **Phase 4A (Experiment Management & Response Collection Utilities):** **Complete** (`04_Evaluation/Tools/`, validator `v1.1.0`)
- **Phase 4B (Experiment Consolidation & Evidence Documentation):** **Complete** (`EXP-001`–`EXP-008` audited; `EXP-003` & `EXP-007` excluded; 180 active rows in `Response_Audit.csv`; semantic scoring pending)
- **Phase 5 (Semantic Evaluation, Analysis & 14-Sheet Excel Dashboard):** **Complete** (`Semantic_Audit.csv`, `calculate_metrics.py`, `SkillSpark_Evaluation.xlsx`, `Preliminary_Analysis.md`; human review pending)
- **Phase 6A (Reliability Testing System Preparation):** **Complete** (`record_reliability.py`, `analyse_reliability.py`, `Reliability_Log.csv`, `Reliability_Audit.csv`, `Reliability_Execution_Guide.md`, updated `10_Reliability` charts; 11/11 isolated utility checks passed; 0 real reliability runs recorded yet)
- **Phase 6B (10 Paid Reliability Runs):** **Complete** (`EXP-009`–`EXP-018` on `Gemini 4 Hydrogen Low + Test_V3`, `Plus` tier, `10/10` runs valid JSON, `300` records, mean `33.16s`)
- **Phase 6C & 6D (Reliability Evaluation, Access-Tier Audit, Free-Tier Comparison & Expanded Dashboard):** **Complete (Halted prior to Free Reliability Runs 2–10 per User Directive)** — `300` Paid Reliability rows evaluated (`100.0%` strict, `84.0%` self-verdict agreement), `180` Verified Free Comparison rows evaluated (`Gemini Free Auto` `93.33%` vs. `ChatGPT Free Think` `96.67%`), preserved Free Reliability Run #1 (`EXP-025`, `93.33%`), `22`-sheet Excel workbook (`15` charts), `25` sanitised screenshots; Free Reliability Runs `2–10` unexecuted.
- **Phases 7, 8 & 9 (Revision Pack, Documentation Suite, Presentation, Viva Demo & Submission Package):** **Complete**
  - [`06_Revision_Pack/`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/06_Revision_Pack): `SkillSpark_Revision_Pack.pdf` (`10` pages), `SkillSpark_Revision_Pack.docx`, `Revision_Verification.xlsx` (`30` source-grounded questions `RS01–RR10`; `PENDING_TEACHER_REVIEW`)
  - [`07_Documentation/`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/07_Documentation): `SkillSpark_Final_Report.pdf` (`3` pages) + `.docx`, `01_Problem_Canvas_and_Workflow.pdf`..`06_Productivity_and_Reflection.pdf`, and `SkillSpark_Presentation.pptx` (`12` slides, `4` native charts)
  - [`09_Demo/`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/09_Demo): `Live_Demo_Guide.md`, `Viva_Questions_and_Answers.pdf` (`5` pages), `Quick_Revision_Cheat_Sheet.pdf` (`2` pages)
  - [`10_Final_Submission/`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/10_Final_Submission) & [`SkillSpark_AI_Sumit_Shingole_Case_77.zip`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark_AI_Sumit_Shingole_Case_77.zip)
- **Publication Status:** **GO FOR CONTROLLED ACADEMIC DEMONSTRATION | NO-GO FOR STUDENT DISTRIBUTION — PENDING TEACHER REVIEW**

