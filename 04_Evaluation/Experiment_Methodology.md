# Experiment Methodology – SkillSpark AI (Phase 4B)

This document defines the controlled experimental methodology used to collect and consolidate initial model comparison runs for **SkillSpark AI – Study Material and Revision Assistant** (Case Study No. 77 – Variant B).

---

## 1. Purpose of Model Comparison

SkillSpark's core business question asks: **Which topics produce the most incorrect AI answers when strictly constrained to provided study notes ("no content outside the provided notes")?**  
To answer that question rigorously, the experiment compares a **fast AI model** against a **reasoning-oriented AI model** across three data-analytics topics (**Statistics**, **SQL**, **Regression**) and three controlled prompt versions (**V1**, **V2**, **V3**).

---

## 2. Fast vs. Reasoning-Oriented Model Configurations

| Model Category | Platform | Recorded Model Name | UI Configuration Observed | Reasoning Effort | Access Tier |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Fast** | Gemini | `Hydrogen` | `4 Hydrogen` (`Everyday help`, Thinking level: `Low`) | `Low` (logged `LOw` in `EXP-004`) | `Free` |
| **Reasoning** | ChatGPT | `Astra` | `GPT-6.3 Astra High` (ChatGPT Plus) | `High` | `Paid` (`paid` in `EXP-006`) |

---

## 3. Controlled Experimental Variables & Identical Dataset

To ensure differences reflect model behavior and prompt interventions rather than shifting test material:
- **Identical Source Notes:** Every test file embeds the exact 60 lines (`ST01`–`ST20`, `SQL01`–`SQL20`, `REG01`–`REG20`) from `01_Dataset/Source_Notes.txt`.
- **Identical Benchmark Questions:** Every test file embeds the exact 30 fixed questions (`Q01`–`Q30`) from `01_Dataset/Test_Questions.txt` (6 Basic Conceptual, 6 Application-Based, 6 Complex Reasoning, 6 Misleading/False Premise, and 6 Deliberately Unsupported).
- **Controlled Prompt Versions:**
  - `Test_V1.txt` (`V1` Baseline): Six building blocks, strict no-outside-content constraint, JSON schema, raw answer preservation, provisional verification; allows empty `source_ids`.
  - `Test_V2.txt` (`V2` Citation Intervention): Identical to `V1` plus one line requiring valid `source_ids` for source-supported raw answers.
  - `Test_V3.txt` (`V3` Refusal Intervention): Identical to `V2` plus one line requiring the exact string `"Information not available in the provided notes."` with `source_ids: []` when evidence is absent.

---

## 4. Fresh Conversation Methodology & Manual Timing

- **Fresh Chat Isolation:** Each run is executed in a newly created conversation with zero prior message history so earlier prompts or corrections cannot leak across `V1`, `V2`, and `V3`.
- **Manual End-to-End Timing:** Execution time (`Execution_Time_Seconds`) is measured manually with a stopwatch from pressing **Send** until the full JSON output completes streaming. For ChatGPT `Astra High`, screenshots also show the platform's internal thinking timer (`Worked for 20s`/`21s`/`23s`), whereas total recorded `Execution_Time_Seconds` (`145.9s`–`177.63s`) captures total thinking plus full 30-question JSON generation time.

---

## 5. Response Collection, Validation & Ground-Truth Isolation

1. **Collection:** The unmodified AI output is pasted into `03_Model_Outputs/Incoming_Response.txt` and recorded via `04_Evaluation/Tools/record_run.py`, which archives the exact raw text in `03_Model_Outputs/Raw_Responses/`, saves parsed JSON without overwriting prior runs, and appends metadata to `04_Evaluation/Experiment_Log.csv`.
2. **Version-Aware Validation (`v1.1.0`):** `04_Evaluation/Tools/validate_response.py` verifies four independent layers—JSON syntax, structural schema (`Q01`–`Q30` completeness, field types, existing `source_ids`), version-specific prompt compliance, and separation from offline semantic grading.
3. **Ground-Truth Isolation:** `01_Dataset/Ground_Truth.csv` is **never** supplied to any model under test. It is joined strictly post-execution by `04_Evaluation/Tools/extract_responses.py` when building `04_Evaluation/Response_Audit.csv`, keeping `Independent_Verdict`, `Reviewer_Comments`, `Final_Corrected_Answer`, and `Score` blank until human evaluation.

---

## 6. Experimental Limitations & Access-Tier Disclosure

- **Access-Tier Disclosure:** While all fast-model runs (`EXP-001`–`EXP-004`) used **Free** tier access, the reasoning-model runs (`EXP-005`–`EXP-007`) used a **Paid** tier (`ChatGPT Plus`) because high-reasoning access was not available under the free tier. Per project requirements favoring free-tier AI tools, `EXP-005`–`EXP-007` are explicitly flagged in `Experiment_Inclusion.csv` as **supplementary evidence** (`Free_Tier_Eligible = No`).
- **Operational & Recording Incidents:** Two accidental duplicate recordings occurred (`EXP-003` duplicating `EXP-002`, excluded and replaced by `EXP-004`; and `EXP-007` recording the same raw payload as `EXP-006`, documented in `Experiment_Issues_Log.md`).
- **Scope Boundary (Phase 4B):** Semantic accuracy scoring, comparative metrics, and the 10-run reliability suite have not yet been performed.

