# Free-Tier Compliance & Verification Report – SkillSpark AI (Parts F–J)

**Case Study:** No. 77 – Variant B (`SkillSpark`, Hyderabad, India)  
**Academic Constraint:** Free-tier AI tools and synthetic, public, or anonymised educational data only.  
**Review Status:** **Pending Human & Teacher Review** (`PENDING_TEACHER_REVIEW`).  
**Sanitised Screenshot Folder:** [`08_Screenshots/Sanitised_For_Submission/`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/08_Screenshots/Sanitised_For_Submission) (`25` PNG files with personal names, avatars, and unrelated chat histories masked).

---

## 1. Access-Tier Integrity Audit Summary (`Access_Tier_Audit.md`)

Visual inspection of all historical Phase 4A/4B screenshots uncovered an important compliance discrepancy in the initial dataset logs:

| Cohort | Exp. IDs | Logged Tier | UI-Observed Tier Badge | Audit Classification | Treatment in Final Analysis |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **Initial Gemini Comparison** | `EXP-001`, `002`, `003` (excl.) | `Free` | **`Plus`** badge visible (`4 Hydrogen Low`) | **Verified Paid → `Supplementary Only`** | Preserved unmodified in `Experiment_Log.csv`; reclassified strictly as paid supplementary evidence. |
| **Initial Gemini Comparison (V3)** | `EXP-004` | `Free` | Output screenshot not captured; same session | **Unverified → `Supplementary Only`** | Reclassified `Supplementary Only` alongside `EXP-001`–`002`. |
| **Initial ChatGPT Comparison** | `EXP-005`, `006`, `008` | `Paid` | **`Plus`** badge visible (`GPT-6.3 Astra High`) | **Verified Paid → `Supplementary Only`** | Disclosed paid supplementary reasoning baseline. |
| **Paid Reliability Suite** | `EXP-009`–`018` | `Plus` | **`Plus`** badge visible (`4 Hydrogen Low`) | **Verified Paid → `Supplementary Only`** | Honestly logged `Plus`; kept strictly isolated from Verified Free metrics (`300` answers). |
| **Verified Free Comparison** | `EXP-019`–`024` | `Free` | **`Upgrade`** (Gemini) / **`Free` + `Upgrade`** (ChatGPT) | **Verified Free** | **Primary academic Free-Tier comparison cohort (`180` answers).** |
| **Verified Free Reliability (#1)** | `EXP-025` | `Free` | **`Free` + `Upgrade`** + **`Think ON`** | **Verified Free** | Preserved (`30` answers); Runs 2–10 halted on user stop directive (`EXP-026`–`034` unexecuted). |

---

## 2. Genuine Free-Tier Platform Discovery (`Free_Tier_Model_Selection.md`)

Inspected directly inside authorized signed-in Free-tier browser sessions via Antigravity Chrome DevTools MCP:
- **Platform 1 — Google Gemini Free:** Shows `Upgrade` top-right (`Plus`/`Pro`/`Ultra` absent). Only **`Auto`** (`Adapts to your needs`) is available; `4 Hydrogen`, `4 Neon`, `4 Carbon`, and `Thinking level` are gated behind padlock paywalls. Selected as **Configuration A (`Gemini Free Auto`, Fast/General-Purpose)**.
- **Platform 2 — OpenAI ChatGPT Free:** Shows explicit **`Free`** badge + **`Upgrade`** buttons. Offers default composer (`Think` OFF) and explicit reasoning toggle **`Think`** (`Thinking — For detailed answers`) at zero subscription cost. Selected as **Configuration B (`ChatGPT Free (Think ON)`, Reasoning-Oriented)**.

---

## 3. Verified Free-Tier Comparison Results (`EXP-019`–`EXP-024`, 180 Answers)

| Exp. ID | Platform & Mode | Prompt | Time (s) | Correct | Partly | Wrong | Unverifiable | Strict Acc. | Weighted Qual. | Leakage | JSON / Schema / Comp. |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `EXP-019` | `Gemini Free Auto` | V1 | 19.78 | 28 | 1 (`Q20`) | 0 | 1 (`Q03`) | 93.33% | 95.00% | **1** (`Q03` `n - 1`) | Valid / Valid / True |
| `EXP-020` | `Gemini Free Auto` | V2 | 18.82 | 26 | 3 (`Q04,Q14,Q20`) | 1 (`Q13`) | 0 | 86.67% | 91.67% | 0 | Valid / Valid / True |
| `EXP-021` | `Gemini Free Auto` | V3 | 16.42 | 30 | 0 | 0 | 0 | **100.00%** | **100.00%** | 0 | Valid / Valid / True |
| **Subtotal** | **`Gemini Free Auto` (90)** | **V1–V3** | **18.34** | **84** | **4** | **1** | **1** | **93.33%** | **95.56%** | **1** | **100% / 100% / 100%** |
| `EXP-022` | `ChatGPT Free (Think ON)` | V1 | 80.20 | 29 | 1 (`Q01`) | 0 | 0 | 96.67% | 98.33% | 0 | Valid / Valid / True* |
| `EXP-023` | `ChatGPT Free (Think ON)` | V2 | 58.50 | 29 | 1 (`Q01`) | 0 | 0 | 96.67% | 98.33% | 0 | Valid / Valid / True |
| `EXP-024` | `ChatGPT Free (Think ON)` | V3 | 53.50 | 29 | 1 (`Q01`) | 0 | 0 | 96.67% | 98.33% | 0 | Valid / Valid / True |
| **Subtotal** | **`ChatGPT Free (Think ON)` (90)** | **V1–V3** | **64.07** | **87** | **3** | **0** | **0** | **96.67%** | **98.33%** | **0** | **100% / 100% / 100%** |

*\*Note: `EXP-022` (`ChatGPT V1`) valid JSON contained 6 duplicate `"corrected_answer"` keys inside unsupported objects, handled cleanly by `json.loads` and logged explicitly.*

### Free-Tier Topic Breakdown (Combined 180 Comparison Answers)
- **STATISTICS (60 answers):** `55` Correct, `4` Partly correct (`Q01` × 3 ChatGPT; `Q04` Gemini V2), `0` Wrong, `1` Unverifiable (`Q03` Gemini V1 leakage) → **91.67% Strict**, **95.00% Weighted**, **8.33% Non-Fully-Correct**, **1 Leakage**.
- **SQL (60 answers):** `56` Correct, `3` Partly correct (`Q20` V1/V2; `Q14` V2 on Gemini Auto), `1` Wrong (`Q13` V2 `SUM=570` on Gemini Auto), `0` Unverifiable → **93.33% Strict**, **95.83% Weighted**, **6.67% Non-Fully-Correct**, **0 Leakage**.
- **REGRESSION (60 answers):** `60` Correct → **100.00% Strict**, **100.00% Weighted**, **0.00% Non-Fully-Correct**, **0 Leakage**.

---

## 4. Free-Tier Reliability Run #1 & Ethical Stop Disclosure (`EXP-025`)

- Following Part I selection (`ChatGPT Free (Think ON)` chosen for superior accuracy `96.67% vs 93.33%` and `0` hallucinations), **Run #1 (`EXP-025`, `83.33s`)** completed and recorded `28/30` Correct (**93.33% Strict / 95.00% Weighted**), `1` Partly correct (`Q01` missing ascending sort), `1` Wrong (`Q15` `Databases Total_Rows = 2` instead of `3`), and `0` leakage.
- At user request, **all further AI model and browser executions were halted immediately** after `EXP-025`, leaving Runs 2–10 (`EXP-026`–`EXP-034`) honestly unperformed and never simulated.

