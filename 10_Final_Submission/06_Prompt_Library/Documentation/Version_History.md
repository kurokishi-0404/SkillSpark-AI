# Prompt Version History – SkillSpark AI (Phase 3)

This document tracks the controlled prompt versioning experiment across **Master Prompt V1, V2, and V3** for **SkillSpark AI** (Case Study No. 77 – Variant B). Each version introduces **one isolated experimental intervention** while holding all other instructions, examples, JSON schema, and input data completely constant.

> **Experimental Status:** **Pending Testing** — No model comparison runs have been executed yet, and no accuracy improvements are claimed prior to Phase 4 evaluation.

---

## 1. Controlled Version Comparison Table

| Dimension | V1 – Baseline | V2 – Mandatory Source Grounding | V3 – Explicit Refusal Handling |
| :--- | :--- | :--- | :--- |
| **Version** | `V1` ([Master_Prompt_V1.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Master_Prompts/Master_Prompt_V1.txt)) | `V2` ([Master_Prompt_V2.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Master_Prompts/Master_Prompt_V2.txt)) | `V3` ([Master_Prompt_V3.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Master_Prompts/Master_Prompt_V3.txt)) |
| **Single Change Introduced** | Baseline prompt with 6 building blocks, negative grounding constraint, compact JSON, raw preservation, provisional verification, and 3 modes (`source_ids` allowed to remain `[]`). | Added **one line** to `CONSTRAINTS`: *"Require valid supporting source_ids from [APPROVED_NOTES] for each source-supported raw_answer (do not leave source_ids empty when supporting source notes exist)."* | Added **one line** to `CONSTRAINTS`: *"If the supplied notes do not contain sufficient information to answer a question, respond in raw_answer exactly: Information not available in the provided notes. Use an empty source_ids array ([]) when no supporting source exists."* |
| **Reason for Change** | Establish a clean control baseline without explicit per-answer citation enforcement or refusal phrasing. | Test whether requiring explicit source IDs per raw answer forces the model to anchor answers directly to `STxx`/`SQLxx`/`REGxx` lines. | Test whether specifying an exact standardized refusal string and empty citation rule eliminates external-knowledge guessing on the 6 unsupported benchmark questions. |
| **Hypothesis** | Baseline models may answer supported questions reasonably well but may omit citations or answer unsupported questions from pre-trained memory. | Enforcing source-ID citations per answer will reduce unsupported factual claims and improve trace auditability compared to V1. | Adding an explicit refusal target string and `[]` citation rule will substantially improve refusal compliance on unanswerable questions compared to V1 and V2. |
| **Expected Improvement (Hypothesized)** | Reference baseline for raw accuracy, citation rate, and refusal rate. | Higher citation completeness and fewer ungrounded extrapolations on supported and misleading items. | Higher `Correct` refusal rate on deliberately unsupported items and fewer `Unverifiable` hallucinations. |
| **Experimental Variables Held Constant** | Role, Context, Task, JSON Format, formatting example (`EXAMPLE_TOPIC`), 4 verdicts, `raw_answer` preservation, `TEST`/`GENERATE`/`DEMO` modes, and identical 60 notes + 30 questions (`Test_Input.txt`). | Everything from V1 unchanged except the single mandatory-citation line. | Everything from V2 unchanged except the single explicit-refusal line. |
| **Actual Results** | **Pending testing** | **Pending testing** | **Pending testing** |

---

## 2. Exact Line-Level Diffs Between Versions

### V1 → V2 (Single Added Constraint)
```diff
 - In the JSON structure, source_ids may remain an empty array ([]) where necessary.
+- Require valid supporting source_ids from [APPROVED_NOTES] for each source-supported raw_answer (do not leave source_ids empty when supporting source notes exist).
```

### V2 → V3 (Single Added Constraint)
```diff
 - Require valid supporting source_ids from [APPROVED_NOTES] for each source-supported raw_answer (do not leave source_ids empty when supporting source notes exist).
+- If the supplied notes do not contain sufficient information to answer a question, respond in raw_answer exactly: Information not available in the provided notes. Use an empty source_ids array ([]) when no supporting source exists.
```

---

## 3. Ready-to-Run Test Equivalents

| Master Prompt | Ready-to-Run Benchmark File | Operating Mode | Notes & Questions Included |
| :--- | :--- | :--- | :--- |
| `Master_Prompt_V1.txt` | [Test_V1.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Test_V1.txt) | `TEST` | Exact contents of `01_Dataset/Test_Input.txt` (60 notes + 30 questions) |
| `Master_Prompt_V2.txt` | [Test_V2.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Test_V2.txt) | `TEST` | Identical contents of `01_Dataset/Test_Input.txt` |
| `Master_Prompt_V3.txt` | [Test_V3.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Test_V3.txt) | `TEST` | Identical contents of `01_Dataset/Test_Input.txt` |

