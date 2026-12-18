# Problem Canvas – SkillSpark AI (Case Study No. 77 – Variant B)

> **Status:** Design Phase (Phase 2) — All quantitative targets listed below are **proposed evaluation targets**, not measured experimental results. All existing Phase 1 source notes remain **Pending Teacher Review**.

---

## Core Problem Canvas Summary (Six Mandatory Elements)

| Canvas Element | Summary |
| :--- | :--- |
| **User** | **Primary:** SkillSpark instructors, curriculum reviewers, and academic coordinators across 8 data-analytics courses. **Secondary:** SkillSpark learners (consumers of approved revision packs), academic quality-assurance leads, and B.Tech CSE project evaluators. |
| **Input** | Teacher-approved, source-ID-indexed study notes (`ST01`–`ST20`, `SQL01`–`SQL20`, `REG01`–`REG20` in `01_Dataset/Source_Notes.txt`); fixed benchmark questions (`Q01`–`Q30` in `Test_Questions.txt`) for controlled testing; private `Ground_Truth.csv` reserved strictly for post-generation evaluation. |
| **Output** | Structured, source-referenced topic summaries, practice questions, model answers with preserved raw AI responses, verification audit records (`Correct`, `Partly correct`, `Wrong`, `Unverifiable`), model comparison metrics, and a **teacher-approved verified revision pack**. |
| **Pain Point** | Manual creation and verification of revision sheets across 8 courses is slow and repetitive, whereas ungrounded general-purpose AI assistants frequently hallucinate external formulas, introduce unapproved concepts, accept flawed student premises, and misstate multi-step Statistics, SQL, or Regression calculations. |
| **Success Measure** | **Proposed Targets:** ≥ 90% strict raw-answer accuracy; 100% valid source references for supported published answers; 100% correct refusal behaviour (`"Information not available in the provided notes."`) on deliberately unsupported questions; ≥ 50% reduction in instructor preparation time; 100% mandatory teacher approval prior to publication. |
| **Risk** | Hallucinated or out-of-scope content reaching learners; sycophantic agreement with false-premise queries; silent overwriting of flawed raw AI answers hiding model weaknesses; SQL/arithmetic errors; bias or accidental leakage of `Ground_Truth.csv` into model prompts; over-reliance on AI without human sign-off. |

---

## 1. Project Title
**SkillSpark AI – Study Material and Revision Assistant** (Case Study No. 77 – Variant B)

## 2. Organisation and Business Context
- **Organisation:** SkillSpark (Ed-Tech)
- **Location:** Hyderabad, India
- **Operational Scale:** 8 data-analytics courses
- **Current Pilot Scope:** 3 foundational topics — **Statistics** (`ST01`–`ST20`), **SQL** (`SQL01`–`SQL20`), and **Regression** (`REG01`–`REG20`)

SkillSpark delivers structured data-analytics training and seeks to accelerate study-pack preparation without compromising curriculum fidelity. Because learners rely on revision notes for exam preparation, any AI-generated study material must strictly match taught course boundaries.

## 3. Problem Statement
Instructors at SkillSpark spend substantial manual effort drafting topic summaries, practice questions, and worked solutions across 8 courses. Standard LLM tools speed up drafting but regularly violate syllabus boundaries—injecting unapproved statistical methods (such as sample variance or $R^2$), non-existent SQL joins or window functions, or incorrect arithmetic—making unverified AI output unsafe for student distribution. SkillSpark needs a grounded, auditable workflow and a controlled benchmark to identify which topics produce the highest AI error rates before selecting a model for production use.

## 4. Primary Users
- **Course Instructors & Curriculum Authors:** Supply approved source notes, review AI-generated summaries/questions, resolve flagged answers, and grant final publication sign-off.
- **Academic Quality / Prompt Engineering Team:** Operate the four-stage prompt workflow, maintain `Ground_Truth.csv` isolation, audit verification logs, and compare fast vs. reasoning-oriented AI models.

## 5. Secondary Stakeholders
- **SkillSpark Learners:** End consumers of the final, teacher-approved revision pack (never exposed to unverified raw AI outputs or benchmark keys).
- **Ed-Tech Academic Leadership (Hyderabad):** Use topic-wise error and cost/latency findings to decide how to deploy AI across all 8 courses.
- **B.Tech CSE Examination Evaluators:** Assess methodology rigor, responsible AI governance, and reproducibility of Case Study 77 – Variant B.

## 6. Input
1. **Primary Curriculum Input (`Source_Notes.txt` / `Source_Notes.csv`):** 60 uniquely identified, single-line study statements across Statistics (20), SQL (20), and Regression (20), including synthetic numerical datasets (`A`–`F`, `R1`–`R3`) and the 9-record `Enrollments` SQL table.
2. **Evaluation Benchmark Input (`Test_Input.txt` / `Test_Questions.txt`):** 30 fixed questions (10 per topic, 5 categories shuffled) used exclusively in controlled model testing.
3. **Evaluator-Only Reference (`Ground_Truth.csv`):** Private 30-row answer key containing expected answers, verbatim supporting source text, derivations, and 4-verdict scoring guidance. *Never provided to models under test.*

## 7. Expected Output
- **Stage 1 Output:** Validated, deduplicated, teacher-approved source notes ready for AI processing.
- **Stage 2 Output:** Schema-validated JSON objects containing topic summaries, practice questions, raw model answers, and attached source IDs (`STxx`, `SQLxx`, `REGxx`).
- **Stage 3 Output:** Preserved raw answers paired with verification verdicts (`Correct`, `Partly correct`, `Wrong`, `Unverifiable`), audit spreadsheet logs, and routed corrections (with human escalation after retry limits).
- **Stage 4 Output:** A compiled, AI-disclosed, completeness-checked, teacher-approved learner revision pack containing only verified content—plus, in evaluation mode, a comparative report answering the core business question.

## 8. Current Pain Points
1. **Manual Bottleneck:** Writing summaries, multi-step numerical solutions, and SQL walkthroughs manually across 8 courses consumes high instructor hours.
2. **Hallucination & Scope Creep:** Models import pre-trained concepts (e.g., confidence intervals, `INNER JOIN`, Ridge regularization) absent from course notes.
3. **False-Premise Compliance:** Models often fail to challenge misleading student assumptions (e.g., `Score = NULL`, mode = largest value, or extrapolation reliability).
4. **Lack of Traceability:** Unstructured prose outputs do not link claims to exact syllabus line IDs, making teacher verification slow.
5. **Opaque Model Trade-offs:** Without controlled benchmarking, SkillSpark cannot tell whether a fast model suffices or a reasoning-oriented model is required for calculation-heavy topics.

## 9. Proposed AI Solution
Implement a **four-stage, source-grounded prompt-chaining workflow** backed by strict **JSON interface contracts**, **automated validation gates**, **raw-answer preservation**, and **Human-in-the-Loop (HITL)** checkpoints:
1. Validate and teacher-approve atomic source notes.
2. Chain structured prompts (`P1` Summarisation → `P2` Question Generation → `P3` Answer Generation) while keeping original source notes in context at every step.
3. Run independent source verification (`P4`) and bounded correction (`P5`) against the original notes, preserving raw answers alongside verdicts and escalating unresolved items to human teachers.
4. Assemble only verified items (`P6`), attach AI disclosure, enforce final teacher approval, and publish the revision pack.

In parallel, run a separate **Evaluation Workflow** comparing a fast AI model and a reasoning-oriented AI model on the fixed 30-question benchmark (`Test_Input.txt`) scored against isolated `Ground_Truth.csv`, followed by 10 reliability runs.

## 10. Business Question
**Which topics produce the most incorrect AI answers?**  
Specifically, across **Statistics**, **SQL**, and **Regression**, where do fast vs. reasoning-oriented models fail most often on accuracy, calculation integrity, false-premise correction, and strict refusal of unsupported queries?

## 11. Success Measures (Proposed Targets Only)
> *Note: These are target benchmarks for Phases 3–4; no model runs have been executed yet.*

- **Strict Raw-Answer Accuracy (Proposed Target):** **≥ 90%** strict raw-answer accuracy on supported questions before correction.
- **Source Reference Validity (Proposed Target):** **100%** valid, existing source IDs (`STxx`/`SQLxx`/`REGxx`) for every supported item included in the published revision pack.
- **Unsupported Refusal Discipline (Proposed Target):** **100%** correct refusal behaviour (returning `"Information not available in the provided notes."`) across all 6 deliberately unsupported benchmark questions.
- **Preparation Efficiency (Proposed Target):** **≥ 50%** reduction in instructor preparation time compared to manual drafting from scratch.
- **Governance Gate (Proposed Target):** **100%** mandatory teacher approval prior to student publication (`0` unapproved items published).

## 12. Potential Risks
1. **Hallucination / External Knowledge Injection:** Model introduces formulas or SQL syntax outside the supplied notes.
2. **Calculation & SQL Tracing Errors:** Subtle arithmetic mistakes or misapplication of `NULL` / `GROUP BY` / residual sign rules (`Actual - Predicted`).
3. **Infinite Correction Loops:** Automated correction repeatedly failing verification without resolution.
4. **Evaluation Contamination:** Accidental exposure of `Ground_Truth.csv` or category labels to tested models, invalidating benchmark conclusions.
5. **Rubber-Stamp Review:** Over-trusting AI verification (`P4`) and publishing material without genuine teacher inspection.

## 13. Risk Mitigation
- **Explicit Negative Constraint:** Every prompt mode enforces *"NO CONTENT OUTSIDE THE PROVIDED NOTES"* and mandates the fixed refusal string when evidence is missing.
- **Persistent Source Grounding:** Original `Source_Notes.txt` lines remain attached across summarisation, question generation, answer generation, verification, and correction.
- **Immutable Raw Logs:** `raw_answer` is stored separately from `correction` so accuracy metrics reflect true unassisted model capability.
- **Bounded Retries + Escalation:** Correction retries are capped (maximum 2 attempts) before escalating unresolved items to human review and excluding them from the learner pack.
- **Strict Ground-Truth Isolation:** `Ground_Truth.csv` connects solely to the offline evaluation stage and is never included in `Test_Input.txt`.
- **Mandatory HITL Checkpoints:** Publication is blocked (`NO-GO`) until a human teacher signs off at Checkpoints 1 and 4.

## 14. Project Scope
- **In Scope (Phases 1–5):** Three-topic pilot dataset (60 notes, 30 benchmark questions, 30 ground-truth rows), problem canvas, 4-stage workflow & evaluation workflow design, interface contracts, human-oversight policy, prompt library, controlled comparison of one fast model vs. one reasoning-oriented model (including 10 reliability runs), audit scoring, and a verified revision pack.
- **Out of Scope:** Web frontend, backend APIs, user authentication, live database hosting, production LMS deployment, or ungrounded open-web retrieval.

## 15. Limitations
1. **Pilot Corpus Size:** 60 source lines across 3 topics test strict grounding and reasoning precision, not large-scale multi-document retrieval.
2. **Single-Table SQL Scope:** SQL evaluation covers single-table queries (`Enrollments`); joins, subqueries, and window functions are excluded (used only as refusal tests).
3. **Simple Linear Regression Only:** Multivariate, non-linear, and regularized models are outside the pilot notes.
4. **Pending Teacher Validation:** Phase 1 synthetic notes await formal instructor approval before student-facing use.

## 16. Eight-Course Scalability
The pilot architecture generalizes across all **8 SkillSpark data-analytics courses** via:
- **Course-Prefixed Source IDs:** Extending `STxx`/`SQLxx`/`REGxx` to course-module namespaces (e.g., `C01_ST01`..`C08_VIZ20`).
- **Uniform 5-Category Benchmark Template:** Defining 10 fixed questions per course module (2 conceptual, 2 application, 2 complex reasoning, 2 misleading, 2 unsupported) to track topic-wise error rates platform-wide.
- **Reusable Prompt & JSON Contracts:** Prompt templates (`P1`–`P6`) and JSON validation gates remain course-agnostic because domain facts live strictly in the supplied source notes.

## 17. Special Negative Constraint
> **MANDATORY RULE ACROSS ALL STAGES AND MODES:**  
> **NO CONTENT OUTSIDE THE PROVIDED NOTES.**  
> Every summary point, generated question, model answer, and verification judgment must be grounded strictly in the provided source notes. Whenever required information is absent from the notes, the system must return `"Information not available in the provided notes."` rather than drawing on external knowledge.

