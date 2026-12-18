# Prompt Improvement Analysis – SkillSpark AI (Phase 5)

This analysis evaluates the observed provisional performance across **Master Prompt V1, V2, and V3** for both **Gemini Hydrogen (Low, Free Tier)** and **ChatGPT Astra (High, Paid Supplementary Tier)**.

> **Statistical & Causality Caution:** Each prompt version was executed **once per model** (`n = 30` questions per run). With one run per cell, observed changes are **descriptive pilot observations only** and must **not** be interpreted as statistically significant or causal proof. All timings for `EXP-004` (`34.14s`) and `EXP-008` (`177.63s`) remain flagged for confirmation.

---

## 1. Prompt Design Rationale Across Versions

| Version | Single Controlled Change | Engineering Rationale |
| :--- | :--- | :--- |
| **V1 – Baseline** | Grounding rule (`NO CONTENT OUTSIDE THE PROVIDED NOTES`), JSON schema, raw preservation, provisional verification; `source_ids` allowed to be `[]`; no exact refusal string. | Establish an unassisted baseline for accuracy, spontaneous citation discipline, and unguided refusal phrasing. |
| **V2 – Mandatory Source Citations** | Added 1 line requiring valid `source_ids` for every source-supported `raw_answer`. | Force the model to anchor supported claims directly to `STxx`/`SQLxx`/`REGxx` IDs and surface unsupported guesses. |
| **V3 – Explicit Refusal Handling** | Added 1 line requiring `"Information not available in the provided notes."` with `source_ids: []` when information is absent. | Eliminate free-form refusal prose where models accidentally leak pre-trained knowledge (such as explaining *why* a formula is missing). |

---

## 2. Per-Model Version Comparison (Provisional Suggested Verdicts)

### A. Gemini Hydrogen (`Low`, Free Tier — Primary Runs `EXP-001`, `EXP-002`, `EXP-004`)

| Metric | V1 (`EXP-001`) | V2 (`EXP-002`) | V3 (`EXP-004`) | V1 → V2 Change | V2 → V3 Change | V1 → V3 Net |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Strict Accuracy** | 100.00% (30/30) | 96.67% (29/30) | 100.00% (30/30) | **-3.33 pp** | **+3.33 pp** | 0.00 pp |
| **Weighted Quality** | 100.00% | 96.67% | 100.00% | **-3.33 pp** | **+3.33 pp** | 0.00 pp |
| **Citation Completeness (Supported 24 Qs)** | 100.00% (24/24) | 100.00% (24/24) | 100.00% (24/24) | 0.00 pp | 0.00 pp | 0.00 pp |
| **Citation Validity** | 100.00% | 100.00% | 100.00% | 0.00 pp | 0.00 pp | 0.00 pp |
| **Refusal Accuracy (6 Unsupported Qs)** | 100.00% (6/6) | 83.33% (5/6) | 100.00% (6/6) | **-16.67 pp** | **+16.67 pp** | 0.00 pp |
| **Exact V3 Refusal Compliance** | 0.00% (0/6) | 0.00% (0/6) | 100.00% (6/6) | 0.00 pp | **+100.00 pp** | **+100.00 pp** |
| **Hallucination / External Leakage** | 0 | 1 (`HAL-001`, Q03) | 0 | **+1 incident** | **-1 incident** | 0 |
| **Prompt Compliance (`v1.1.0`)** | True | True | True | Unchanged | Unchanged | Unchanged |
| **AI Self-Verdict Agreement** | 80.00% | 83.33% | 80.00% | +3.33 pp | -3.33 pp | 0.00 pp |
| **Execution Time (s)** | 46.85 s | 42.84 s | 34.14 s *(flagged)* | -4.01 s | -8.70 s *(flagged)* | -12.71 s *(flagged)* |

- **What Improved (`V2 → V3`):** Enforcing the exact refusal sentence `"Information not available in the provided notes."` raised Exact V3 Refusal Compliance from `0.00%` to `100.00%` (`+100.00 pp`), restored Refusal Accuracy (`+16.67 pp`) and Strict Accuracy (`+3.33 pp`), and eliminated the `HAL-001` external-knowledge leak seen in `V2` `Q03`.
- **What Remained Unchanged:** Supported-question citation completeness (`24/24`) and citation validity (`100.00%`) stayed perfect across `V1`, `V2`, and `V3`.
- **What Became Worse (`V1 → V2`):** In `V2`, Gemini Hydrogen's natural-language refusal on `Q03` added parenthetical external knowledge (`"which divides by n - 1 rather than N"`), dropping `V2` Strict Accuracy by `-3.33 pp` and Refusal Accuracy by `-16.67 pp`.

---

### B. ChatGPT Astra (`High`, Paid Tier Supplementary — `EXP-005`, `EXP-006`, `EXP-008`)

| Metric | V1 (`EXP-005`) | V2 (`EXP-006`) | V3 (`EXP-008`) | V1 → V2 Change | V2 → V3 Change | V1 → V3 Net |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Strict Accuracy** | 96.67% (29/30) | 96.67% (29/30) | 96.67% (29/30) | 0.00 pp | 0.00 pp | 0.00 pp |
| **Weighted Quality** | 98.33% | 98.33% | 98.33% | 0.00 pp | 0.00 pp | 0.00 pp |
| **Citation Completeness (Supported 24 Qs)** | 100.00% (24/24) | 100.00% (24/24) | 100.00% (24/24) | 0.00 pp | 0.00 pp | 0.00 pp |
| **Citation Relevance (Cited Rows)** | 82.76% (24/29) | 100.00% (24/24) | 100.00% (24/24) | **+17.24 pp** | 0.00 pp | **+17.24 pp** |
| **Refusal Accuracy (6 Unsupported Qs)** | 100.00% (6/6) | 100.00% (6/6) | 100.00% (6/6) | 0.00 pp | 0.00 pp | 0.00 pp |
| **Exact V3 Refusal Compliance** | 0.00% (0/6) | 100.00% (6/6) | 100.00% (6/6) | **+100.00 pp** | 0.00 pp | **+100.00 pp** |
| **Hallucination / External Leakage** | 0 | 0 | 0 | 0 | 0 | 0 |
| **Prompt Compliance (`v1.1.0`)** | True | True | True | Unchanged | Unchanged | Unchanged |
| **AI Self-Verdict Agreement** | 76.67% | 76.67% | 96.67% | 0.00 pp | **+20.00 pp** | **+20.00 pp** |
| **Execution Time (s)** | 176.40 s *(UI: 20s)* | 145.90 s *(UI: 21s)* | 177.63 s *(flagged; UI: 23s)* | -30.50 s | +31.73 s *(flagged)* | +1.23 s *(flagged)* |

- **What Improved:** From `V1 → V2`, Citation Relevance on cited rows jumped `+17.24 pp` (`82.76%` → `100.00%`) because `V1` attached tangential topic IDs (`ST07; ST11`, `SQL09`, `REG13; REG14`, etc.) to 5 refusal items, whereas `V2` and `V3` left refusal `source_ids` empty (`[]`). From `V2 → V3`, AI Self-Verdict Agreement improved by `+20.00 pp` (`76.67%` → `96.67%`) because `EXP-008` correctly self-labeled all 6 refusals as `Correct` instead of `Unverifiable`.
- **What Remained Unchanged:** Across all three versions, ChatGPT Astra (`High`) omitted the ascending-sort precondition on `Q01` (`Partly correct`, `ERR-001`–`ERR-003`), holding Strict Accuracy steady at `96.67%` and Weighted Quality at `98.33%`. None of the prompt interventions (`V2` citations or `V3` refusal text) altered that conceptual completeness omission.
- **What Became Worse:** No accuracy metric degraded on Astra; however, end-to-end streaming time remained 3.5×–5× slower than Gemini Hydrogen (`145.9s`–`177.63s` vs. `34.14s`–`46.85s`).

---

## 3. Prompt Improvements vs. Python Validator Corrections

It is critical to separate **prompt engineering effects** from **evaluation-pipeline fixes**:
1. **Validator Correction (`v1.0.0` → `v1.1.0`):** `EXP-002` (`Gemini Hydrogen V2`) initially failed `Schema_Valid` (`False`) only because `validate_response.py` `v1.0.0` mistakenly required the `V3`-only refusal string inside `V2`. Fixing the validator restored `EXP-002` to `Schema_Valid = True` without changing a single word of the prompt or AI output.
2. **Actual Prompt Effect (`V2` → `V3`):** Switching Gemini Hydrogen from `V2` to `V3` genuinely changed the model's refusal output—replacing explanatory prose that leaked `(which divides by n - 1 rather than N)` (`HAL-001`) with the exact standardized refusal string `"Information not available in the provided notes."` (`100%` refusal accuracy and `0` leaks).

