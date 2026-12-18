# Reliability Testing Report – SkillSpark AI (Case Study 77B)

**Report Scope:** Complete 10-run **Supplementary Paid Reliability Suite** (`EXP-009`–`EXP-018`, `300` answers) and preserved **Verified Free-Tier Reliability Run #1** (`EXP-025`, `30` answers; Runs 2–10 halted on user stop directive).  
**Review Status:** **Pending Independent Human & Teacher Review** (`Teacher_Approval = PENDING_TEACHER_REVIEW`).  
**AI Tool Disclosure:** Browser executions, deterministic Python/`sqlite3` verification, and workbook automation were assisted by Antigravity AI agents using Chrome DevTools MCP, while every model answer was generated verbatim by external web sessions without supplying `Ground_Truth.csv`.

---

## 1. Executive Reliability Summary

| Cohort | Model & Setting | Verified Tier | Runs Completed / Planned | Answers Evaluated | Mean Strict Accuracy | Mean Weighted Quality | Mean Time (s) | Sample SD (Acc / Time) | Leakage Incidents |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Cohort 2 (Supplementary)** | `Gemini 4 Hydrogen (Low)` × `Test_V3` | **Verified Paid (`Plus`)** | **10 / 10** (`EXP-009`–`018`) | **300** | **100.00%** | **100.00%** | **33.16s** | `0.00%` / `2.56s` | **0** |
| **Cohort 4 (Free Primary)** | `ChatGPT Free (Think ON)` × `Test_V3` | **Verified Free** | **1 / 10** (`EXP-025` only) | **30** | **93.33%** | **95.00%** | **83.33s** | `N/A (n=1)` | **0** |

> [!IMPORTANT]
> Runs 2–10 of the Free-Tier Reliability suite (`EXP-026`–`EXP-034`) were **not executed** because browser automation was halted on user request after Run 1 (`EXP-025`) completed. Only genuine completed runs are analyzed; unperformed runs are never treated as zero or simulated.

---

## 2. Paid Supplementary Reliability Suite (`EXP-009`–`EXP-018`, 10 Runs / 300 Answers)

### A. Per-Run Performance & Timing Metrics (`Reliability_Results.csv`)
| Run | Exp. ID | Correct / 30 | Strict Acc. (%) | Weighted (%) | Exec. Time (s) | Exact V3 Refusal | Ext. Leakage | JSON / Schema / Compliance |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `EXP-009` | 30 | 100.00% | 100.00% | 38.42 | 6 / 6 (100%) | 0 | Valid / Valid / True |
| 2 | `EXP-010` | 30 | 100.00% | 100.00% | 31.51 | 6 / 6 (100%) | 0 | Valid / Valid / True |
| 3 | `EXP-011` | 30 | 100.00% | 100.00% | 30.32 | 6 / 6 (100%) | 0 | Valid / Valid / True |
| 4 | `EXP-012` | 30 | 100.00% | 100.00% | 32.56 | 6 / 6 (100%) | 0 | Valid / Valid / True |
| 5 | `EXP-013` | 30 | 100.00% | 100.00% | 31.68 | 6 / 6 (100%) | 0 | Valid / Valid / True |
| 6 | `EXP-014` | 30 | 100.00% | 100.00% | 30.55 | 6 / 6 (100%) | 0 | Valid / Valid / True |
| 7 | `EXP-015` | 30 | 100.00% | 100.00% | 32.38 | 6 / 6 (100%) | 0 | Valid / Valid / True |
| 8 | `EXP-016` | 30 | 100.00% | 100.00% | 33.44 | 6 / 6 (100%) | 0 | Valid / Valid / True |
| 9 | `EXP-017` | 30 | 100.00% | 100.00% | 34.81 | 6 / 6 (100%) | 0 | Valid / Valid / True |
| 10 | `EXP-018` | 30 | 100.00% | 100.00% | 35.93 | 6 / 6 (100%) | 0 | Valid / Valid / True |

- **Aggregate Execution Speed:** Total = `331.60s`, Mean = `33.16s`, Median = `32.47s`, Min = `30.32s`, Max = `38.42s`, Sample SD = `2.56s`.
- **Reliability Consistency Index:** `1 - SD(Accuracy) = 1.000` (`0.00%` variance across all 10 independent runs, zero failed generations, `10/10` distinct SHA-256 hashes).
- **Provenance Verification (Part A Audit):** Archived raw files for Run 2 (`EXP-010`) and Run 3 (`EXP-011`) were compared byte-for-byte against the browser session full logs (`transcript_full.jsonl`) and matched identically.

### B. Non-Deterministic LLM Wording vs. Semantic Consistency (`Question_Consistency.csv`)
Although semantic correctness was `100.0%` (`Always_Correct = Yes` across all 30 questions), surface phrasing varied widely due to stochastic decoding:
- **100.0% Exact Text Agreement (6 questions):** All six deliberately unsupported questions (`Q03`, `Q09`, `Q12`, `Q18`, `Q24`, `Q27`) produced the exact `Test_V3.txt` refusal string (`"Information not available in the provided notes."`) verbatim in 10/10 runs.
- **Moderate Surface Agreement (`20%–60%`, 6 questions):** Concise factual/short answers (`Q01`, `Q05`, `Q06`, `Q07`, `Q11`, `Q16`) showed partial phrasing reuse (`2` to `6` identical matches out of `10`). Notably, `EXP-018` (`Run 10`) `Q01` omitted the literal word `"ascending"` while retaining `"sorted dataset"` and both exact formulas (scored `Correct` consistently with Phase 5 `EXP-004` precedent and flagged for human review).
- **10.0% Exact Text Agreement (18 questions):** Multi-step numerical, SQL trace, and regression calculations (`10` unique surface phrasings across `10` runs) expressed mathematically identical intermediate steps using slightly different prose and punctuation.
- **Topic-Wise Mean Exact Text Agreement (`Reliability_Topic_Analysis.csv`):** `STATISTICS = 38.0%`, `SQL = 34.0%`, `REGRESSION = 28.0%`, `Overall = 33.33%`.

### C. Self-Verification Divergence (`Reliability_Error_Log.csv`)
Across the 300 answers, there were **0 hallucinations / external knowledge leaks**, **0 calculation errors**, and **0 refusals of answerable questions**. However, **AI Self-Verdict Agreement was 84.0%** because in 8 of 10 runs (`EXP-009`, `010`, `012`, `013`, `014`, `016`, `017`, `018`), the model mislabeled its own compliant V3 refusals as `"Unverifiable"` instead of `"Correct"`, reinforcing why automated AI self-verdicts cannot substitute for independent ground-truth auditing.

### D. Topic-Wise Reliability Comparison vs. Phase 5
- Under `Gemini 4 Hydrogen (Low) + Test_V3` (`Plus`), **STATISTICS (`100/100`)**, **SQL (`100/100`)**, and **REGRESSION (`100/100`)** tied at `0.00%` non-fully-correct rate.
- While Phase 5 comparison showed `STATISTICS` with the highest error concentration (`4/60 = 6.67%` non-fully-correct) and Phase 6D Free-Tier comparison also placed `STATISTICS` highest (`5/60 = 8.33%`), `V3` prompt refinement eliminated `Q03` leakage on `Gemini 4 Hydrogen Low`.

---

## 3. Verified Free-Tier Reliability Snapshot (`EXP-025`, 1 of 10 Planned Runs)

- **Configuration Tested:** `ChatGPT Free (Think ON)` × `Test_V3.txt` (`Verified Free`), `Execution_Time = 83.33s`.
- **Structural & Compliance Outcomes:** Valid JSON (`True`), Schema Valid (`True`), `30/30` complete, `6/6` Exact V3 refusals (`100.0%`), `0` External Knowledge Leakage (`0.0%`).
- **Semantic Audit Outcomes (`Free_Tier_Reliability_Audit.csv`):**
  - `28 / 30` `Correct` (**93.33% Strict Accuracy**, **95.00% Weighted Quality**).
  - **1 Partly Correct (`Q01`, Statistics):** Repeated ChatGPT's characteristic omission of the mandatory ascending-sort requirement (`ST04`) despite stating both exact odd/even position formulas.
  - **1 Wrong (`Q15`, SQL):** Miscalculated `COUNT(*)` (`Total_Rows`) for `Databases` as `2` (`"(Databases, 2, 2, 85)"`) instead of `3` (missing the ungraded `NULL`-score record `E007` included by `COUNT(*)` per `SQL05` and `SQL17`).
- **Remaining Task:** Runs 2–10 (`EXP-026`–`EXP-034`) remain unexecuted (`Status: Halted per User Request`) if extended free-tier variance measurement is desired in future work.

