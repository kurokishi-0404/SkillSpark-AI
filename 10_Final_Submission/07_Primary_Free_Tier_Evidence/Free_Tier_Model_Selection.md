# Free-Tier Model Selection & Part I Selection Decision – SkillSpark AI (Parts G & I)

**Discovery Method:** Automated inspection via Antigravity Chrome DevTools MCP across authorized signed-in **Free-tier** sessions on `https://gemini.google.com/` and `https://chatgpt.com/`.  
**Privacy Note:** Personal account names and emails are intentionally excluded; tier verification relies on visible Free/Upgrade UI badges and preserved screenshots.

---

## 1. Platform Discovery Summary (Part G)

### A. Google Gemini Free
- **Observed Tier Indicators:** `Upgrade` button displayed in top-right; no `Plus`, `Pro`, or `Ultra` badge at bottom-left.
- **Selectable Modes:** Only **`Auto`** (`Adapts to your needs`) is unlocked and selectable.
- **Gated / Paywalled Options:** `Everyday help (4 Hydrogen)`, `Deeper analysis (4 Neon)`, and `Code and complex work (4 Carbon)` all show padlock icons and trigger an upgrade paywall modal. No `Thinking level` (`Low`/`Medium`/`High`) submenu exists on the Free tier.
- **Compliance Note:** Displayed mode is recorded strictly as **`Auto`**; it is **not** relabeled as `Hydrogen Low` without UI evidence.
- **Evidence Screenshot:** [`Free_Tier_Gemini_Auto_Discovery.png`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/08_Screenshots/Free_Tier_Gemini_Auto_Discovery.png)

### B. ChatGPT Free
- **Observed Tier Indicators:** Explicit **`Free`** label plus **`Upgrade`** button in bottom-left sidebar and top-right header. No paid `Chat`/`Work` switcher or `GPT-6.x` model dropdown exists on Free tier.
- **Selectable Modes:**
  1. Default ChatGPT Free composer (`Think` OFF — fast/general-purpose default).
  2. Explicit reasoning toggle **`Think`** (also listed under `+` menu as **`Thinking — For detailed answers`**), selectable on/off at zero subscription cost.
- **Compliance Note:** Because no explicit model version badge (e.g. `GPT-6.x`) is shown on ChatGPT Free, the configuration is recorded strictly by its displayed mode (**`ChatGPT Free (Think)`**, with `Think ON`).
- **Evidence Screenshot:** [`Free_Tier_ChatGPT_Think_Discovery.png`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/08_Screenshots/Free_Tier_ChatGPT_Think_Discovery.png)

---

## 2. Selected Configurations for Controlled Free-Tier Comparison (Part H)

| Role | Configuration Name | Platform | Displayed Model / Mode | Reasoning Setting | Access Tier |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **Configuration A (Fast / General-Purpose)** | `Gemini Free Auto` | Google Gemini | `Auto` (`Adapts to your needs`) | Default / Automatic | **Verified Free** |
| **Configuration B (Reasoning-Oriented)** | `ChatGPT Free Think` | OpenAI ChatGPT | `ChatGPT Free (Think)` | **`Think` ON** (`For detailed answers`) | **Verified Free** |

---

## 3. Part I Comparison Results & Free-Tier Reliability Model Selection (180 Answers)

All 6 planned Free-Tier Comparison cells (`EXP-019`–`EXP-024`, `6 × 30 = 180` answers) completed with `100%` valid JSON and `30/30` question completeness:

| Configuration | Exp. IDs | Correct (90) | Partly Correct | Wrong | Unverifiable | Strict Accuracy | Weighted Quality | Ext. Leakage | Exact V3 Refusal (`Test_V3`) | Mean Time (s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Gemini Free Auto`** | `EXP-019`–`021` | `84` | `4` | `1` (`Q13` V2) | `1` (`Q03` V1) | **93.33%** | **95.56%** | **1** (`Q03` V1 `n - 1`) | **6 / 6 (100%)** (`16.42s`) | **18.34s** |
| **`ChatGPT Free (Think ON)`** | `EXP-022`–`024` | `87` | `3` (`Q01` × 3) | **0** | **0** | **96.67%** | **98.33%** | **0** | **6 / 6 (100%)** (`53.50s`) | **64.07s** |

### Selection Decision for Part J (10-Run Free-Tier Reliability Suite)
- **Selected Configuration:** **`ChatGPT Free (Think ON)`** with **`Test_V3.txt`** (`Access_Tier = Free`).
- **Decision Rationale (Accuracy & Grounding Prioritised):**
  1. **Higher overall accuracy & quality:** `96.67%` strict / `98.33%` weighted vs. `Gemini Free Auto`'s `93.33%` strict / `95.56%` weighted (`+3.33 pp` strict, `+2.78 pp` weighted across 90 evaluated answers each).
  2. **Stronger source grounding & zero arithmetic errors:** `ChatGPT Free (Think ON)` produced **0 Wrong answers** and **0 External Knowledge Leakage incidents**, whereas `Gemini Free Auto` exhibited both an external knowledge leakage (`dividing by n - 1` on `Q03` in `V1`) and unstable SQL arithmetic on `V2` (`SUM(Score) = 570` error on `Q13`/`Q14`, distinct count error on `Q20`, missing calculation on `Q04`).
  3. **Speed & trade-offs:** `Gemini Free Auto` is ~3.5× faster (`18.34s` mean vs. `64.07s`) and achieved `100.00%` (`16.42s`) once `V3` prompt constraints were active; however, per the pre-committed selection rubric prioritizing **accuracy and source grounding** over speed, **`ChatGPT Free (Think ON)`** is chosen for the Part J reliability test (while testing whether ChatGPT Free sustains 10 Think-enabled runs without hitting free-tier quota caps).
