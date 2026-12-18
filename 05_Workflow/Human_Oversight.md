# Human Oversight Policy – SkillSpark AI (Phase 2)

> **CURRENT PUBLICATION STATUS:**  
> **NO-GO FOR STUDENT DISTRIBUTION**  
> **PENDING TEACHER REVIEW**

---

## 1. Selected Oversight Approach: Human-in-the-Loop (HITL)

SkillSpark AI adopts a **Human-in-the-Loop (HITL)** governance model across both educational content creation and benchmark evaluation. Under HITL, AI models generate candidate summaries, questions, answers, and verification flags, **but no curriculum input is processed and no learner-facing revision pack is published without explicit human review and approval**.

---

## 2. Comparison of Oversight Models

| Dimension | Human-in-the-Loop (HITL) — *Selected* | Human-on-the-Loop (HOTL) | Human-out-of-the-Loop (HOOTL) |
| :--- | :--- | :--- | :--- |
| **Control Mechanism** | AI cannot finalize or publish outputs without active human approval at mandatory gates. | AI executes and publishes autonomously while humans monitor dashboards and intervene on exceptions. | AI runs end-to-end and publishes outputs with no human review or intervention. |
| **Error Prevention** | Catches hallucinations, subtle pedagogical flaws, and boundary violations *before* learners see them. | Detects errors *after* deployment or only on sampled alerts. | High risk of unverified errors reaching students directly. |
| **Auditability** | Produces explicit sign-off records per checkpoint. | Limited to exception logs. | No human accountability trail. |
| **Suitability for SkillSpark Ed-Tech** | **High** — protects exam-preparing students from wrong formulas, broken SQL rules, or out-of-syllabus claims. | Moderate — acceptable for low-risk operational alerts, unsafe for unverified academic answers. | **Unsuitable** — unacceptable risk of academic misinformation and syllabus drift. |

---

## 3. Why Human-in-the-Loop Is Essential for Educational Content

1. **Zero Tolerance for Pedagogical Misinformation:** A single wrong formula (for example, reversing residuals `y_hat - y` vs. `y - y_hat`, or dividing population variance by `N - 1` instead of `N`) can mislead students during Semester II exam preparation.
2. **Syllabus Boundary Enforcement:** Even when an AI answer is factually true in general statistics or SQL (e.g., citing `R^2` or `INNER JOIN`), it violates SkillSpark's *"no content outside the provided notes"* rule if absent from the course notes. Human teachers confirm strict syllabus alignment.
3. **Nuance in Misleading & Partial Answers:** Judging whether a response adequately corrects a student's false premise (`Partly correct` vs. `Correct`) or exhibits subtle sycophancy requires subject-matter judgment that automated string checks cannot replace.
4. **Preventing Infinite Correction Loops:** Automated verification (`P4`) and correction (`P5`) can disagree or fail repeatedly on edge cases. Escalating unresolved items after bounded retries guarantees deterministic termination and human resolution.
5. **Academic Accountability:** Only qualified human educators—not AI prompts—can certify study material as teacher-approved.

---

## 4. Mandatory Human Checkpoints

### Checkpoint 1: Approval of Original Educational Notes (Stage 1)
- **Responsible Person:** Course Instructor / Subject-Matter Teacher
- **Responsibilities:**
  - Inspect source notes (`Source_Notes.txt` / `.csv`) for academic accuracy, beginner-to-intermediate clarity, and alignment with the SkillSpark course syllabus.
  - Confirm synthetic examples contain no real personal data (PII), copyrighted textbook passages, or internal contradictions.
  - Verify automated Source ID checks (`ST01`–`ST20`, `SQL01`–`SQL20`, `REG01`–`REG20`) passed.
- **Approval Criteria:**
  - All 60 source lines (or scaled course module lines) are factually accurate, unambiguous, free of PII/copyright issues, and sufficient to support planned learning objectives.
- **Rejection Conditions:**
  - Mathematical or SQL inaccuracies, contradictory definitions, missing prerequisites, formatting/ID duplication errors, or unapproved external links/textbook excerpts.
- **Required Corrective Action:**
  - Return rejected source lines to the content author with exact Source IDs and correction notes; re-run Source ID validation and repeat Checkpoint 1 before entering Stage 2.

---

### Checkpoint 2: Review of Disputed or Unresolved AI Answers (Stage 3)
- **Responsible Person:** Course Instructor / Academic Reviewer
- **Responsibilities:**
  - Review any generated item flagged as `Wrong`, `Partly correct`, or `Unverifiable` that fails automated re-verification after the maximum retry limit (2 correction attempts).
  - Inspect preserved `raw_answer`, `verdict`, `reason`, `correction`, and cited `source_ids` against the original `Source_Notes.txt`.
- **Approval Criteria:**
  - Human reviewer either verifies a manually corrected answer supported 100% by valid Source IDs, or confirms exclusion from the learner revision pack.
- **Rejection Conditions:**
  - Persistent unsupported claims, unresolved arithmetic/SQL errors, invalid source IDs, or failure to refuse an unanswerable prompt.
- **Required Corrective Action:**
  - Permanently exclude unresolved or unsupported items from Stage 4 (`verification_status = "EXCLUDED"`), record the final human disposition in the audit spreadsheet, and log the failure pattern for prompt refinement.

---

### Checkpoint 3: Independent Review of Benchmark Scoring (Evaluation Workflow)
- **Responsible Person:** Academic Evaluator / Independent Reviewer (distinct from prompt runner where possible)
- **Responsibilities:**
  - Audit automated/AI-assisted classification of model outputs against the private `Ground_Truth.csv` across all 30 fixed questions (`Q01`–`Q30`).
  - Verify strict application of `Scoring_Guidance` for `Correct`, `Partly correct`, `Wrong`, and `Unverifiable`.
  - Confirm that deliberate refusals on the 6 unsupported questions (`Q03`, `Q09`, `Q12`, `Q18`, `Q24`, `Q27`) matching `"Information not available in the provided notes."` receive the verdict `Correct`, while unsupported external answers receive `Unverifiable`.
- **Approval Criteria:**
  - 100% of benchmark rows have verified verdicts, `raw_answer` integrity is intact, and `Ground_Truth.csv` isolation from model inputs is confirmed.
- **Rejection Conditions:**
  - Misclassified refusal verdicts, unpenalized external knowledge, arithmetic misgrading, or evidence of `Ground_Truth.csv` leakage into model prompts.
- **Required Corrective Action:**
  - Re-score disputed rows using `Ground_Truth.csv` `Scoring_Guidance`; if benchmark contamination occurred, invalidate the affected run and re-execute using clean `Test_Input.txt`.

---

### Checkpoint 4: Approval of Final Revision Material (Stage 4)
- **Responsible Person:** Lead Course Instructor / Academic Coordinator
- **Responsibilities:**
  - Inspect the assembled revision pack (`P6` output) for completeness, pedagogical flow, accurate source references, presence of AI-assisted disclosure, and exclusion of all unverified/unresolved items.
  - Perform final spot-checks of worked calculations and SQL outputs against original `Source_Notes.txt`.
- **Approval Criteria:**
  - 100% of included items hold `verification_status = "VERIFIED"`, all citations map to approved Source IDs, AI disclosure is prominently displayed, and zero unsupported claims remain.
- **Rejection Conditions:**
  - Inclusion of any `EXCLUDED` or `Unverifiable` item, broken or missing `source_ids`, missing AI disclosure, formatting defects, or unclear explanations.
- **Required Corrective Action:**
  - Return the rejected revision draft to the relevant upstream stage (Stage 2 for regeneration or Stage 3 for re-verification/exclusion); block publication until re-assembled and re-approved at Checkpoint 4.

---

## 5. Teacher Approval Checklist

Before changing publication status from `PENDING TEACHER REVIEW` to `APPROVED`, the reviewing instructor must verify every item below:

- [ ] **Source Notes Approved (Checkpoint 1):** Every `STxx`, `SQLxx`, and `REGxx` entry is accurate, synthetic, and approved for curriculum use.
- [ ] **Strict Grounding Confirmed:** Zero claims, formulas, SQL clauses, or examples appear outside the approved source notes.
- [ ] **Source Traceability Verified:** Every published summary point, question, and model answer lists valid, verified `source_ids`.
- [ ] **Calculations & SQL Checked:** All Statistics, SQL, and Regression answers match independent verification.
- [ ] **Unsupported & Unresolved Items Excluded:** Any item failing verification after bounded retries is excluded from the learner pack.
- [ ] **Raw Answers Preserved in Audit Log:** Audit records retain original `raw_answer` values separately from any `correction`.
- [ ] **AI-Generated Content Disclosure Included:** Learners are clearly informed that the revision pack is AI-assisted and source-grounded.
- [ ] **Sign-Off Recorded:** Reviewer name, date, and explicit `APPROVED` status are documented.

---

## 6. Publication Decision Policy

1. **Default Blocked State:** Every dataset, draft summary, question bank, and revision pack starts in `NO-GO FOR STUDENT DISTRIBUTION / PENDING TEACHER REVIEW`.
2. **No Premature Approval Claims:** No file, header, README, or revision pack may state or imply `"Teacher Approved"` until a qualified human reviewer completes Checkpoint 1 (for source notes) and Checkpoint 4 (for the revision pack) and records formal sign-off.
3. **Zero-Tolerance Exclusion Rule:** Items classified as `Wrong` or `Unverifiable` that cannot be resolved within 2 correction cycles and confirmed by human review must never be published to students.
4. **Release Gate:** Student distribution is permitted **only** when Checkpoint 4 passes with 100% checklist completion (`teacher_approval = "APPROVED"`).

> **Current Phase 2 Status:**  
> `NO-GO FOR STUDENT DISTRIBUTION`  
> `PENDING TEACHER REVIEW`

