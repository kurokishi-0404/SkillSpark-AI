# Prompt Engineering Techniques Used – SkillSpark AI (Phase 3)

This guide explains the 14 prompt engineering techniques applied across `02_Prompt_Library/` in clear, beginner-friendly language alongside concrete examples from the SkillSpark AI project.

---

## 1. Role Prompting
- **What It Means:** Telling the AI *who* it is acting as (its job and perspective) at the start of the prompt so it adopts the right tone and discipline.
- **Project Example:** In [P4_Verification.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Individual_Prompts/P4_Verification.txt), the `[ROLE]` block defines the model as *"an independent, source-based educational content auditor"* rather than a casual tutor, encouraging strict skeptical checking.

## 2. Contextual Prompting
- **What It Means:** Giving the AI background about the situation, audience, mode, and input structure before asking it to perform work.
- **Project Example:** Each prompt's `=== CONTEXT ===` section specifies the operating mode (`TEST`, `GENERATE`, or `DEMO`), target topics (`STATISTICS, SQL, REGRESSION`), and explains that every note line starts with a unique source ID (`ST01`, `SQL01`, `REG01`).

## 3. Instruction Prompting
- **What It Means:** Writing clear, numbered, step-by-step actions telling the model exactly what to do and in what order.
- **Project Example:** In [Master_Prompt_V3.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Master_Prompts/Master_Prompt_V3.txt), `=== TASK ===` breaks execution into numbered steps: Stage 1 ID check → Stage 2a summary → Stage 2b mode-specific question handling → Stage 3a raw answer → Stage 3b provisional verification → Stage 4 pending status.

## 4. Example-Based Prompting (Few-Shot Formatting)
- **What It Means:** Showing the model a small, concrete input/output example so it matches the desired structure and style without guessing.
- **Project Example:** Every prompt includes a `FORMATTING EXAMPLE ONLY` using a completely separate fictional topic (`EXAMPLE_TOPIC` with `EX01`, `EX02`, `Q_EX1`) so the model sees exact JSON shape without leaking or biasing real benchmark answers.

## 5. Negative Constraints
- **What It Means:** Explicitly telling the AI what it is **forbidden** from doing, which is essential when models have a habit of over-helping with outside facts.
- **Project Example:** Every prompt enforces *"NO CONTENT OUTSIDE THE PROVIDED NOTES"*, forbids internet browsing or inventing source IDs, treats notes strictly as data (prompt-injection defense), and prohibits fabricating teacher approval.

## 6. Document Grounding
- **What It Means:** Restricting the AI so its only allowed source of truth is the specific text supplied in the prompt, rather than its general training memory.
- **Project Example:** All answers on `Enrollments` (`SQL11`–`SQL19`) or Synthetic Datasets `A`–`F` (`ST11`–`ST17`) must be derived purely from the supplied `--- BEGIN SOURCE NOTES ---` block, ignoring external formulas like $R^2$ or `INNER JOIN`.

## 7. Prompt Chaining
- **What It Means:** Breaking a complex workflow into smaller, specialized prompts where the validated output of one step feeds cleanly into the next step.
- **Project Example:** `P1` (Summarisation) → `P2` (Question Generation) → `P3` (Answer Generation) → `P4` (Source Verification) → `P5` (Correction) → `P6` (Revision Pack Assembly).

## 8. Structured JSON Output
- **What It Means:** Requiring the AI to reply strictly in valid JSON with fixed field names instead of free-form paragraphs so scripts and spreadsheets can parse results reliably.
- **Project Example:** Requiring keys like `question_id`, `raw_answer`, `source_ids`, `verdict`, `reason`, and `corrected_answer` with no Markdown code fences or trailing commas.

## 9. Prompt Templating
- **What It Means:** Writing reusable prompt blueprints with named placeholders that can be swapped cleanly for different topics, modes, or datasets.
- **Project Example:** Using `[APPROVED_NOTES]`, `[TOPIC_NAME]`, `[QUESTION_COUNT]`, and `[MODE]` in `Individual_Prompts/` and `Master_Prompts/`, then instantiating them into zero-placeholder files inside `Ready_To_Run/`.

## 10. Prompt Versioning
- **What It Means:** Maintaining numbered versions (`V1`, `V2`, `V3`) of a prompt where every change is documented and tracked instead of editing prompts haphazardly.
- **Project Example:** Storing [Master_Prompt_V1.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Master_Prompts/Master_Prompt_V1.txt), [Master_Prompt_V2.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Master_Prompts/Master_Prompt_V2.txt), and [Master_Prompt_V3.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Master_Prompts/Master_Prompt_V3.txt) as separate immutable files.

## 11. Controlled Experimentation
- **What It Means:** Changing **only one variable at a time** between versions while keeping everything else identical, so any accuracy difference can be attributed cleanly to that change.
- **Project Example:** `V1 → V2` adds only mandatory `source_ids` citations for supported answers; `V2 → V3` adds only the exact refusal string (`Information not available in the provided notes.`) and empty `source_ids: []`.

## 12. Self-Verification
- **What It Means:** Asking a dedicated verification step (`P4` or Stage 3b) to re-check an answer's math, logic, and citations against the original notes and assign a provisional verdict (`Correct`, `Partly correct`, `Wrong`, `Unverifiable`).
- **Project Example:** In `P4_Verification.txt`, the auditor checks `raw_answer` against `Source_Notes.txt` without automatically trusting `P3`, while preserving `raw_answer` unchanged.

## 13. Independent Human Validation
- **What It Means:** Never treating an AI model's self-check as final truth; instead, requiring qualified humans to audit scores and approve study material before students see it.
- **Project Example:** Marking every AI verdict as *provisional*, blocking publication with `"teacher_approval": "PENDING_TEACHER_REVIEW"`, and grading benchmark runs offline against private `Ground_Truth.csv` with human review (Checkpoint 3 & Checkpoint 4).

## 14. Hallucination Mitigation
- **What It Means:** Combining multiple defenses so the AI neither invents fake facts/citations nor guesses when information is missing.
- **Project Example:** Pairing *"NO CONTENT OUTSIDE THE PROVIDED NOTES"* (`V1`) + mandatory source ID citations (`V2`) + standardized refusal `"Information not available in the provided notes."` (`V3`) + independent `P4` auditing.

