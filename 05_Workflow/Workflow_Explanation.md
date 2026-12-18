# Workflow Explanation – SkillSpark AI (Phase 2)

This document explains the four-stage educational workflow mapped in [Workflow_Map.mmd](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/05_Workflow/Workflow_Map.mmd) and its design principles for **SkillSpark AI – Study Material and Revision Assistant** (Case Study No. 77 – Variant B).

---

## 1. Summary Table Mapping the Four Stages

| Stage | Primary Purpose | Core Input | Primary Output | Validation Gate | Human Checkpoint |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Stage 1: Approved Course Notes** | Ingest, validate, and teacher-approve atomic source statements | Raw/draft `Source_Notes.txt` (`ST01`–`REG20`) | Approved Source Notes Store | Source ID format, completeness (60 IDs), uniqueness | **Checkpoint 1:** Teacher review & approval of source notes |
| **Stage 2: AI Content Generation** | Generate topic summaries, practice questions, and source-cited raw answers (`P1`–`P3`) | Approved Source Notes Store | Schema-valid JSON (`summary`, `question`, `raw_answer`, `source_ids`) | Grounding check, question uniqueness/relevance, JSON schema validation | None during automated chaining (gated by Stage 1 & Stage 3) |
| **Stage 3: Source Verification** | Verify raw answers against original notes, log verdicts, and run bounded correction (`P4`–`P5`) | Stage 2 JSON + Original Approved Source Notes | Audit spreadsheet records + `VERIFIED` or `EXCLUDED` status | Source ID existence, arithmetic/SQL check, unsupported-claim scan, retry cap ($\le 2$) | **Checkpoint 2:** Human escalation for unresolved/disputed items |
| **Stage 4: Revision Pack** | Assemble verified material with AI disclosure and secure publication sign-off (`P6`) | Verified items from Stage 3 | Teacher-approved learner Revision Pack | Completeness check (no `EXCLUDED`/`Unverifiable` items, disclosure present) | **Checkpoint 4:** Mandatory teacher approval before publication |

*(Note: **Checkpoint 3** operates in the separate [Evaluation_Workflow.mmd](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/05_Workflow/Evaluation_Workflow.mmd) to verify model benchmark scoring against isolated `Ground_Truth.csv`.)*

---

## 2. Detailed Stage-by-Stage Breakdown

### Stage 1 – Approved Course Notes
- **Stage Name:** Stage 1 – Approved Course Notes
- **Purpose:** Guarantee that downstream AI prompts operate only on clean, uniquely indexed, teacher-approved curriculum statements.
- **Input:** Draft study notes formatted as one statement per line with prefixed IDs (`ST01`–`ST20`, `SQL01`–`SQL20`, `REG01`–`REG20`).
- **Processing:** Parse topic headers and line prefixes, verify sequential ID structure, detect missing or duplicate IDs, and route clean notes to teacher review.
- **Output:** Verified, teacher-approved `Approved Source Notes Store`.
- **Validation Gate:** Automated check confirming 0 missing IDs, 0 duplicate IDs, valid formatting, and explicit teacher sign-off (`Notes Approved? = Yes`).
- **Failure Condition:** Missing or duplicated Source IDs, malformed lines, factual errors, copyright/PII concerns, or teacher rejection.
- **Corrective Action:** Return rejected notes to the content author with exact line/ID feedback; fix and re-run Stage 1 validation before entering Stage 2.
- **Human Involvement:** **Mandatory (Checkpoint 1)** — A human subject-matter teacher inspects educational accuracy and syllabus scope. *(Currently, Phase 1 notes remain `PENDING TEACHER REVIEW`.)*
- **Justification:** Downstream grounding cannot compensate for flawed source notes ("garbage in, garbage out"). Locking clean, approved notes at Stage 1 prevents error propagation across all subsequent prompts.

---

### Stage 2 – AI Content Generation
- **Stage Name:** Stage 2 – AI Content Generation
- **Purpose:** Produce structured topic summaries (`P1`), practice questions (`P2`), and model answers with explicit source references (`P3`) strictly from the approved notes.
- **Input:** Approved Source Notes Store from Stage 1 (retained in full across `P1`, `P2`, and `P3`).
- **Processing:**
  1. `P1` generates a concise topic-wise summary citing source IDs.
  2. `P2` generates practice questions (in `GENERATE` mode) or loads fixed benchmark/demo questions (in `TEST`/`DEMO` modes).
  3. `P3` generates `raw_answer` for each question and attaches supporting `source_ids`—or outputs `"Information not available in the provided notes."` if unsupported.
- **Output:** Structured JSON records containing `topic`, `question_id`, `question`, `summary`, `raw_answer`, and `source_ids`.
- **Validation Gate:** Three sequential gates: (a) summary grounded in notes, (b) question count/relevance/uniqueness check, and (c) strict JSON schema & required-field validation.
- **Failure Condition:** Unsupported claims in summary, duplicate or off-topic questions, missing JSON keys, malformed JSON, or missing `source_ids` on non-refusal answers.
- **Corrective Action:** Automatically trigger prompt regeneration (`Regenerate Summary`, `Regenerate Questions`, or `Repair JSON Schema`) before forwarding to Stage 3.
- **Human Involvement:** None inside the generation loop; quality is enforced through Stage 1 approved inputs, schema gates, and Stage 3 verification.
- **Justification:** Decomposing generation into `P1` → `P2` → `P3` reduces single-prompt cognitive load, isolates failures to a specific sub-step, and produces machine-readable JSON for reliable automated auditing.

---

### Stage 3 – Source Verification
- **Stage Name:** Stage 3 – Source Verification
- **Purpose:** Independently audit every raw AI answer against the original notes, detect hallucinations or calculation errors, preserve original responses, and isolate or correct defective items.
- **Input:** Stage 2 JSON outputs + Original Approved Source Notes Store.
- **Processing:**
  1. Archive `raw_answer` immutably before any correction occurs.
  2. Run `P4` to compare `raw_answer` against original notes, verify cited `source_ids`, check Statistics/Regression arithmetic and SQL logic, and detect unsupported claims.
  3. Classify each answer into exactly one verdict: `Correct`, `Partly correct`, `Wrong`, or `Unverifiable`.
  4. Record verdicts in the audit spreadsheet.
  5. Route flagged (`Partly correct`, `Wrong`, `Unverifiable`) answers to `P5` for bounded correction (`Retries <= 2`) and re-verification; escalate items still failing after 2 retries to human review; exclude unresolved or unsupported items.
- **Output:** Complete audit log + verified items (`verification_status = "VERIFIED"`) and excluded items (`verification_status = "EXCLUDED"`).
- **Validation Gate:** Source ID existence check, calculation/SQL verification, unsupported-claim detection, and retry limit gate (`Retries <= 2`).
- **Failure Condition:** Non-existent `source_ids`, arithmetic/SQL error, external knowledge injection, wrong verdict on refusal, or exceeding 2 correction attempts without passing verification.
- **Corrective Action:** Run `P5` correction and re-verify via `P4` (up to 2 retries); if unresolved, escalate to **Checkpoint 2** human review; if still unresolved or unsupported, exclude from Stage 4.
- **Human Involvement:** **Mandatory Escalation (Checkpoint 2)** — Human teacher adjudicates disputed or repeatedly failing answers and confirms exclusion of unsupported items.
- **Justification:** Self-verification inside the original generation prompt is unreliable. Separating `P4` verification from `P3` generation, preserving `raw_answer`, and capping retries prevents silent error masking and infinite loops.

---

### Stage 4 – Revision Pack
- **Stage Name:** Stage 4 – Revision Pack
- **Purpose:** Compile only verified summaries, practice questions, model answers, and source references into a transparent, teacher-approved student revision pack.
- **Input:** Only `VERIFIED` outputs from Stage 3 (excluding all `EXCLUDED` / `Unverifiable` / unresolved items).
- **Processing:** Run `P6` to assemble verified summaries, questions, answers, and `source_ids`; attach explicit AI-generated content disclosure; verify pack completeness; route to final human teacher approval.
- **Output:** Teacher-approved learner Revision Pack (`teacher_approval = "APPROVED"`).
- **Validation Gate:** Automated completeness check (`Final Completeness Valid?`) followed by mandatory **Checkpoint 4** teacher approval (`Teacher Approved? = Yes`).
- **Failure Condition:** Missing topic sections, missing `source_ids`, missing AI disclosure, leakage of `EXCLUDED` items, or teacher rejection.
- **Corrective Action:** Fix missing assembly fields locally, or return rejected material to Stage 2 (regeneration) or Stage 3 (re-verification/exclusion). Block publication until approved.
- **Human Involvement:** **Mandatory Final Gate (Checkpoint 4)** — Lead instructor executes the Teacher Approval Checklist and signs off before student release.
- **Justification:** Final human sign-off guarantees academic accountability, transparent AI disclosure, and zero unverified material reaching SkillSpark learners.

---

## 3. Core Architectural & Prompt Engineering Concepts

- **Prompt Chaining:** Splitting the pipeline into focused stages (`P1` → `P2` → `P3` → `P4` → `P5` → `P6`) ensures each prompt performs one well-scoped task validated by an explicit gate before passing structured JSON downstream.
- **Document Grounding:** Every prompt receives the authoritative `Source_Notes.txt` entries as its sole factual universe, restricting reasoning to explicit definitions, rules, and synthetic tables in the text.
- **Source Traceability:** Attaching exact `source_ids` (`STxx`, `SQLxx`, `REGxx`) to every summary bullet and answer enables instant line-level auditing by automated scripts and human reviewers.
- **Hallucination Prevention:** Combining strict grounding instructions, a dedicated `P4` claim-verification pass, and deliberate refusal benchmarks suppresses fabricated facts and out-of-syllabus formulas.
- **Negative Constraints:** Every mode enforces *"NO CONTENT OUTSIDE THE PROVIDED NOTES"* and mandates the fixed refusal string `"Information not available in the provided notes."` whenever evidence is missing.
- **Structured JSON Output:** Deterministic schemas enforce consistent keys (`topic`, `question_id`, `raw_answer`, `source_ids`, `verdict`, etc.), enabling programmatic validation and spreadsheet logging.
- **Error Handling:** Schema failures trigger immediate format repair; content failures trigger bounded `P5` correction (`Retries <= 2`); persistent failures escalate to human review or exclusion—preventing infinite loops.
- **Human-in-the-Loop (HITL):** Teachers control both entry (Checkpoint 1: note approval) and exit (Checkpoint 4: revision pack approval), plus escalation (Checkpoint 2) and benchmark audit (Checkpoint 3).
- **Raw Answer Preservation:** `raw_answer` is archived untouched before `P5` runs so future evaluation (Phase 4) measures true model accuracy rather than post-correction scores.
- **Why Original Notes Must Remain Available Throughout the Chain:** If `P2`, `P3`, `P4`, or `P5` relied only on `P1`'s summary instead of the original `Source_Notes.txt`, compression loss would omit exact numbers (e.g., `Enrollments` rows `SQL11`–`SQL19` or Dataset R1 pairs in `REG14`), causing downstream hallucinations and false verification. Keeping the original notes attached at every stage eliminates telephone-game drift.

---

## 4. Illustrative Worked Example (Not an Experimental Result)

> **Disclaimer:** This worked example is **illustrative only** to demonstrate data flow across Stages 1–4 using actual Phase 1 dataset entries (`Q22` and `REG08`–`REG14`). It does **not** represent an executed AI model run.

1. **Stage 1 (Approved Source Notes Input):**  
   Selected source lines from `Source_Notes.txt`:
   - `REG08`: *"To compute a prediction from a fitted linear regression equation, substitute the given input value x into y_hat = b0 + b1 * x."*
   - `REG09`: *"For each observation i, the actual value y_i is the observed outcome, y_hat_i is the model prediction, and the residual e_i is defined as Actual minus Predicted: e_i = y_i - y_hat_i."*
   - `REG11`: *"Mean Absolute Error (MAE) measures average prediction error magnitude using MAE = (1 / n) * sum(|y_i - y_hat_i|) = (1 / n) * sum(|e_i|)."*
   - `REG12`: *"Mean Squared Error (MSE) measures average squared prediction error using MSE = (1 / n) * sum((y_i - y_hat_i)^2) = (1 / n) * sum(e_i^2), penalizing larger errors more heavily than MAE."*
   - `REG13`: *"Synthetic Regression Example 1 predicts quiz score (y, out of 100) from weekly study hours (x) using y_hat = 30 + 6 * x, fitted to training data covering x from 1 to 10 hours."*
   - `REG14`: *"Synthetic Dataset R1 provides 4 observed (x, y) pairs for Example 1: (2, 44), (4, 50), (6, 68), and (8, 78)."*

2. **Stage 2 (Question & Raw Answer Generation with Source References):**  
   - **Question (`Q22`):** *"Using Synthetic Regression Example 1 (y_hat = 30 + 6 * x) and Synthetic Dataset R1 ((2, 44), (4, 50), (6, 68), (8, 78)), calculate the predicted value and residual for each point, then compute the Mean Absolute Error (MAE) and Mean Squared Error (MSE)."*
   - **Illustrative `raw_answer`:** *"Predictions: x=2 -> 42, x=4 -> 54, x=6 -> 66, x=8 -> 78. Residuals (y - y_hat): +2, -4, +2, 0. MAE = (2+4+2+0)/4 = 2. MSE = (4+16+4+0)/4 = 6."*
   - **Attached `source_ids`:** `["REG08", "REG09", "REG11", "REG12", "REG13", "REG14"]`

3. **Stage 3 (Source Verification & Audit Record):**  
   - `raw_answer` is archived intact.
   - `P4` confirms all 6 cited `source_ids` exist in `Source_Notes.txt`, confirms `e_i = y_i - y_hat_i` (`REG09`) matches `44-42=+2`, `50-54=-4`, `68-66=+2`, `78-78=0`, confirms `MAE = 2` and `MSE = 6`, and finds zero external formulas (no $R^2$ or RMSE added).
   - **Audit Verdict:** `verdict = "Correct"`, `verification_status = "VERIFIED"`, `correction = null` (no retry needed).

4. **Stage 4 (Revision Pack Assembly):**  
   - `P6` includes the verified Regression summary, `Q22`, the verified model answer, source citations (`REG08`, `REG09`, `REG11`–`REG14`), and an AI-assisted disclosure banner.
   - Publication remains blocked until a human teacher completes **Checkpoint 4** (`teacher_approval = "APPROVED"`).

