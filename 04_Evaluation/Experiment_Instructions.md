# Experiment Instructions – SkillSpark AI (Phase 4A)

This step-by-step guide walks you through running external conversational AI experiments manually (free-tier web interfaces, no API keys required) and saving, validating, and organizing raw responses using the Python tools in `04_Evaluation/Tools/`.

**Project Root:** `/Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI`

> **CRITICAL RULE:** **NEVER** open, copy, or paste `01_Dataset/Ground_Truth.csv` into any AI chat window. Only paste files from `02_Prompt_Library/Ready_To_Run/`.

---

## 1. Quick Terminal Setup (macOS)

Open **Terminal** and move to the project root:

```bash
cd /Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI
python3 --version
```

All scripts (`record_run.py`, `validate_response.py`, `extract_responses.py`) resolve paths relative to their own file location, so they work cleanly from the project root or any working directory.

---

## 2. Step-by-Step Guide for Recording Each Run

### Steps 1–2: Open `Test_V1.txt` and Copy Complete Input
1. Open `/Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Test_V1.txt` in TextEdit or VS Code.
2. Select the **entire** file (`Cmd + A`) and copy it (`Cmd + C`). Do not edit any lines.

### Steps 3–4: Start a Fresh AI Conversation and Select Model
1. Open your chosen conversational AI platform (for example, ChatGPT Free or Gemini Free).
2. Click **New Chat** to start a completely fresh conversation with zero prior context.
3. Select your target model configuration (for example, **Fast** model first, or **Reasoning** model). Note the exact model name and reasoning toggle displayed in the UI.

### Steps 5–7: Measure Execution Time
1. Open a stopwatch (macOS Clock app or phone timer).
2. Paste (`Cmd + V`) the prompt into the chat input box.
3. Click **Send** and **start the stopwatch immediately**.
4. Wait without interrupting until the entire response finishes generating, then **stop the stopwatch** and note the elapsed seconds (for example, `24.6`).

### Steps 8–10: Save Response to `Incoming_Response.txt`
1. Use the chat UI's **Copy** button (or select the entire response) to copy the model's exact unmodified output.
2. Open `/Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/03_Model_Outputs/Incoming_Response.txt`.
3. Replace any previous text with the newly copied response (`Cmd + A`, then `Cmd + V`) and **save the file** (`Cmd + S`).

### Steps 11–13: Run `record_run.py` and Inspect Validation Summary
Run the recording utility in Terminal:

```bash
cd /Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI
python3 04_Evaluation/Tools/record_run.py
```

Enter the 11 interactive prompts when asked:
1. **Platform name** (e.g., `ChatGPT` or `Gemini`)
2. **Exact AI model name** (exact name shown in UI)
3. **Reasoning effort or mode** (e.g., `Default`, `Thinking`, `Standard`)
4. **Access tier** (e.g., `Free`)
5. **Model category** (`Fast` or `Reasoning`)
6. **Prompt version** (`V1`, `V2`, or `V3`)
7. **Experiment type** (`Comparison` or `Reliability`)
8. **Run number** (e.g., `1`)
9. **Execution time in seconds** (must be a positive number, e.g., `24.6`)
10. **Screenshot filename** (optional, e.g., `Fast_V1_Run01.png`)
11. **Additional notes** (optional, e.g., `Full response without truncation`)

Inspect the printed **Validation Summary**:
- `record_run.py` automatically archives the untouched raw text into `03_Model_Outputs/Raw_Responses/`, checks JSON and schema rules via `validate_response.py`, saves valid complete JSON into `Fast_Model/`, `Reasoning_Model/`, or `Reliability_Runs/` (or into `Failed_Runs/` if invalid/incomplete), and appends a row to `04_Evaluation/Experiment_Log.csv`.
- **Important:** `record_run.py` intentionally does **not** clear `Incoming_Response.txt`. Clear or overwrite it manually when starting the next run.
- If a run fails JSON or completeness validation, the raw text is already safely preserved—record a new retry run in a fresh chat rather than overwriting the failed run.

### Optional: Standalone Response Validation
You can also validate any saved JSON or raw text file directly at any time:

```bash
python3 04_Evaluation/Tools/validate_response.py 03_Model_Outputs/Fast_Model/Fast_V1_Run01.json --version V1
python3 04_Evaluation/Tools/validate_response.py 03_Model_Outputs/Fast_Model/Fast_V3_Run01.json --version V3
```

### Steps 14–15: Repeat for V2, V3, and the Second Model
1. Open a **fresh chat** and repeat Steps 1–13 using `02_Prompt_Library/Ready_To_Run/Test_V2.txt` (Version `V2`).
2. Open a **fresh chat** and repeat Steps 1–13 using `02_Prompt_Library/Ready_To_Run/Test_V3.txt` (Version `V3`).
3. Switch to your second model category (**Reasoning** vs. **Fast**) and repeat `Test_V1.txt`, `Test_V2.txt`, and `Test_V3.txt` in separate fresh chats.
4. For the **10-run reliability test**, run `Test_V3.txt` 10 separate times in fresh chats with your selected preferred model, setting `Experiment type` to `Reliability` and `Run number` from `1` to `10`.

### Step 16: Extract All Collected Responses
Once all desired runs are logged in `Experiment_Log.csv`, consolidate every question-level answer into `04_Evaluation/Response_Audit.csv`:

```bash
cd /Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI
python3 04_Evaluation/Tools/extract_responses.py
```

- `extract_responses.py` joins `01_Dataset/Ground_Truth.csv` by `Question_ID` and leaves `Independent_Verdict`, `Reviewer_Comments`, `Final_Corrected_Answer`, and `Score` blank for manual offline grading.
- Running `extract_responses.py` again safely appends only new experiments and **preserves** any manual review columns already filled in.

### Step 17: Preserve Screenshots
Capture a macOS screenshot (`Cmd + Shift + 4`) of each completed AI chat window showing the model name and response, and save it in `08_Screenshots/` using matching names (for example, `08_Screenshots/Fast_V1_Run01.png`).

