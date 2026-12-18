# Execution Guide – SkillSpark AI (Phase 3)

This beginner-friendly walkthrough explains how to run the **Ready-to-Run** prompts fairly in Phase 4 without contaminating the benchmark or losing raw model responses.

> **Recommendation:** Use **free-tier web interfaces** of general-purpose conversational AI tools (for example, ChatGPT free tier or Google Gemini free tier) so no API keys or paid subscriptions are needed.

---

## 1. Before You Start (Strict Isolation Rules)

1. **NEVER open or paste `01_Dataset/Ground_Truth.csv`** into any AI chat window where you are testing a model. `Ground_Truth.csv` is strictly for offline grading after all raw outputs are saved.
2. **Always start a brand-new, empty conversation** for every single prompt run (do not reuse chat history across `V1`, `V2`, `V3`, or across fast vs. reasoning models).
3. Disable optional web-search / browsing toggles if the interface exposes them, since the prompt forbids browsing.

---

## 2. Step-by-Step Execution Procedure

### Step 1: Open the Ready-to-Run File
Navigate to `02_Prompt_Library/Ready_To_Run/` and open the target file in a plain-text editor:
- Baseline test: [Test_V1.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Test_V1.txt)
- Source-citation intervention: [Test_V2.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Test_V2.txt)
- Refusal-handling intervention: [Test_V3.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Test_V3.txt)
- Practice-question generation: [Generate_V3.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Generate_V3.txt)
- Live 6-question demo: [Demo_V3.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Demo_V3.txt)

### Step 2: Copy the Complete Prompt
Select **all** text (`Cmd+A` / `Ctrl+A` then `Cmd+C` / `Ctrl+C`) without editing any source notes, question IDs, or delimiters.

### Step 3: Start a Fresh AI Conversation & Select Model Configuration
Open a new chat session and select **one** free-tier configuration:
- **Fast Model Run:** Select the platform's standard/fast free-tier model (low latency, minimal reasoning).
- **Reasoning Model Run:** Select the platform's reasoning-oriented free-tier mode/model (e.g., "Thinking" / reasoning tier where available on free tier).

### Step 4: Submit Identical Inputs & Measure Execution Time
1. Prepare a stopwatch or phone timer.
2. Paste the copied file into the chat box, press **Send**, and start the timer immediately.
3. Stop the timer as soon as the model finishes generating the entire JSON response.
4. Record in a local log sheet (for Phase 4): exact model name displayed in UI, reasoning toggle/setting, prompt version (`V1`/`V2`/`V3`), run number, date/time, and measured seconds.

### Step 5: Save Raw Responses Using the Standard Naming Scheme
Copy the model's exact response **without editing or fixing typos** and save it in `03_Model_Outputs/`:

- **Fast Model Benchmark Runs:**
  - `03_Model_Outputs/Fast_Model/Fast_V1_Run01.json`
  - `03_Model_Outputs/Fast_Model/Fast_V2_Run01.json`
  - `03_Model_Outputs/Fast_Model/Fast_V3_Run01.json`
- **Reasoning Model Benchmark Runs:**
  - `03_Model_Outputs/Reasoning_Model/Reasoning_V1_Run01.json`
  - `03_Model_Outputs/Reasoning_Model/Reasoning_V2_Run01.json`
  - `03_Model_Outputs/Reasoning_Model/Reasoning_V3_Run01.json`
- **Reliability Runs (10 Repeats of Selected Preferred Model on `Test_V3.txt`):**
  - `03_Model_Outputs/Reliability_Runs/Run_01.json` through `03_Model_Outputs/Reliability_Runs/Run_10.json`

### Step 6: Capture Screenshots
Take a screenshot of each completed run (showing the model selector, timestamp/header, and response start/end) and save it in `08_Screenshots/` with matching names (e.g., `Fast_V3_Run01.png`, `Reasoning_V3_Run01.png`).

---

## 3. Executing V1, V2, and V3 Fairly

1. Run `Test_V1.txt`, `Test_V2.txt`, and `Test_V3.txt` in **separate fresh chats** on the **same day** under the same free-tier model settings so platform updates do not skew comparisons.
2. Never give follow-up hints inside the chat window (e.g., do not say "you forgot Q15" or "check SQL03").
3. Confirm both the fast model and reasoning model receive byte-for-byte identical files (`Test_V1.txt`, `Test_V2.txt`, `Test_V3.txt`).

---

## 4. Handling Incomplete, Truncated, or Malformed Responses

1. **Preserve First:** If a model outputs Markdown fences, prose outside JSON, invalid JSON syntax, or truncates mid-response, **save the exact unmodified raw output first** (e.g., as `Fast_V1_Run01_RAW_FAILED.txt` or inside the `.json` file alongside a failure note in your run log).
2. **Log as a Format/Completeness Failure:** Record the failure in Phase 4 evaluation metrics (truncation or invalid JSON is an important reliability finding).
3. **Optional Clean Retry:** If conducting a separate clean retry to inspect content, start a brand-new chat and save the retry under a distinct suffix (e.g., `_Retry01.json`) rather than overwriting the original failed run.

---

## 5. Conducting the 10-Run Reliability Test

1. After comparing `Fast_Model` vs. `Reasoning_Model` on `Test_V1`, `Test_V2`, and `Test_V3` and choosing the preferred model, open **10 separate fresh conversations** with that preferred model.
2. Paste [Test_V3.txt](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Test_V3.txt) into each of the 10 chats independently.
3. Measure execution time for each run and save the 10 raw JSON responses verbatim as:
   - `03_Model_Outputs/Reliability_Runs/Run_01.json` ... `Run_10.json`
4. In Phase 4, score all 10 runs against `Ground_Truth.csv` to measure answer stability and repeated errors per topic.

