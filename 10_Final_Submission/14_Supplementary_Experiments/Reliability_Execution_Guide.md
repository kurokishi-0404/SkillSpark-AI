# SkillSpark AI – Reliability Execution Guide (Phase 6A)

## 1. Objective & Selected Test Configuration

This guide explains how to manually execute, capture, validate, and record **10 independent reliability runs** (30 fixed benchmark questions per run; 300 planned answer records total) without altering or contaminating the 180-record Phase 5 model comparison dataset.

| Parameter | Fixed Value |
| :--- | :--- |
| **Platform** | `Gemini` |
| **Model** | `Hydrogen` |
| **Reasoning Effort** | `Low` |
| **Access Tier** | `Free` |
| **Model Category** | `Fast` |
| **Prompt Version** | `V3` |
| **Experiment Type** | `Reliability` |
| **Input Prompt File** | [`02_Prompt_Library/Ready_To_Run/Test_V3.txt`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Test_V3.txt) |
| **Incoming Paste File** | [`03_Model_Outputs/Incoming_Response.txt`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/03_Model_Outputs/Incoming_Response.txt) |
| **Expected Experiment ID Range** | Starting at `EXP-009` (auto-assigned sequentially) |
| **Planned Run Numbers** | `1` through `10` |

> [!IMPORTANT]
> Never generate synthetic responses or reuse a previous chat window. Each of the 10 runs must be an independent execution in a **brand-new conversation** using the exact contents of `Test_V3.txt`.

---

## 2. One-Time Preparation Before Run 1

Open **Terminal** on macOS and move to the project root:

```bash
cd /Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI
```

Verify that no reliability runs have been recorded yet and copy `Test_V3.txt` cleanly to the macOS clipboard (optional shortcut):

```bash
pbcopy < 02_Prompt_Library/Ready_To_Run/Test_V3.txt
```

---

## 3. Step-by-Step Procedure for Each Reliability Run (Runs 1–10)

Follow these 11 steps strictly in order for every single run:

1. **Open a fresh Gemini conversation:** Start a brand-new chat session (do not use previous context, memory, or follow-up turns).
2. **Select `Hydrogen` (`Low`):** Confirm the model selector shows Gemini `Hydrogen` with `Low` reasoning effort on the `Free` tier.
3. **Paste the identical `Test_V3.txt` prompt:** Paste the full contents of [`Test_V3.txt`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/02_Prompt_Library/Ready_To_Run/Test_V3.txt) without modifying any instructions, notes, or questions.
4. **Start the stopwatch at submission:** Start an external stopwatch immediately when you submit the prompt.
5. **Stop timing when output completes:** Stop the stopwatch as soon as the final closing brace `}` of the JSON response finishes rendering. Record seconds to 2 decimal places (e.g., `41.85`).
6. **Capture a screenshot:** Take a screenshot showing the model badge, completed output, and timestamp/context if visible. Save it under `08_Screenshots/` (for example, `08_Screenshots/Reliability_Run01.png`).
7. **Replace `Incoming_Response.txt`:** Copy the **entire** raw AI response, open [`03_Model_Outputs/Incoming_Response.txt`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/03_Model_Outputs/Incoming_Response.txt), select all (`Command + A`), delete old contents, and paste (`Command + V`) the new response.
8. **Save the file (`Command + S`):** Press `Command + S` (`Cmd + S`) in your editor and confirm the unsaved indicator disappears. Without saving, `record_reliability.py` will detect either a stale file timestamp or a duplicate SHA-256 hash.
9. **Run `record_reliability.py`:** Execute the simplified reliability recording utility in Terminal:

   ```bash
   python3 04_Evaluation/Tools/record_reliability.py
   ```

10. **Provide run metadata when prompted:**
    - Review the auto-filled defaults (`Gemini`, `Hydrogen`, `Low`, `Free`, `Fast`, `V3`, `Reliability`, auto-detected Run Number `1..10`).
    - Enter **Execution time in seconds** (positive number, e.g., `41.85`).
    - Enter **Screenshot filename** (optional, e.g., `Reliability_Run01.png`).
    - Enter **Additional notes** (optional, e.g., `"Smooth run, no rate limit"`).
    - Confirm **Fresh execution (`yes`/`no`)**: type `yes` only if this run actually came from a newly opened Gemini conversation.
11. **Confirm the validation summary:** Check the printed report:
    - Unique Experiment ID assigned (e.g., `EXP-009`)
    - Run Number (`1`–`10`)
    - JSON Validity (`True` / `False`)
    - Schema Validity (`True` / `False`)
    - Questions Received (`30/30`)
    - V3 Prompt Compliance & Exact Refusal issues (if any)
    - Saved paths (`03_Model_Outputs/Raw_Responses/` and `03_Model_Outputs/Reliability_Runs/` or `03_Model_Outputs/Failed_Runs/`)

---

## 4. Handling Special Situations

### A. Duplicate SHA-256 Response Warning
`record_reliability.py` hashes `Incoming_Response.txt` with SHA-256 and compares it against every existing raw response in `03_Model_Outputs/Raw_Responses/`.
- **If you forgot to paste/save the new response:** Answer `no` at the confirmation prompt, paste the actual new response into `Incoming_Response.txt`, press `Command + S`, and re-run `record_reliability.py`.
- **If two distinct live Gemini runs genuinely returned byte-for-byte identical JSON:** Confirm visually in the Gemini tab that the output truly came from the new fresh chat, then type `yes` at the override prompt and record a short explanation in `Notes` (e.g., `"Confirmed genuine identical output across fresh runs"`).

### B. Stale `Incoming_Response.txt` Timestamp Warning
Before reading `Incoming_Response.txt`, `record_reliability.py` compares the file modification timestamp (`mtime`) against the latest logged `Timestamp` in [`Experiment_Log.csv`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Experiment_Log.csv).
- If `Incoming_Response.txt` has **not** been modified since the previous experiment was recorded, the script blocks recording by default and warns you to check whether you saved (`Command + S`) the new output.
- Do not bypass this warning unless you intentionally pasted the new file before the prior entry's timestamp or verified the exact contents.

### C. Failed, Truncated, or Invalid JSON Executions
- If the AI response is truncated, missing questions, or malformed JSON, **still record it** using `record_reliability.py` (do not silently throw away failures, because reliability includes JSON and completeness failure rates).
- `record_reliability.py` automatically preserves the exact raw text in `03_Model_Outputs/Raw_Responses/`, saves the failed JSON record in `03_Model_Outputs/Failed_Runs/`, and logs `JSON_Valid = False` or `Questions_Received < 30` in `Experiment_Log.csv` and [`Reliability_Log.csv`](file:///Users/sumitshingole/SkillSpark_workflow/SkillSpark-AI/04_Evaluation/Reliability_Log.csv).
- Afterwards, if you run a replacement attempt, note `"Retry after failed attempt EXP-NNN"` in `Notes`.

### D. Rate Limits, Timeouts, or Quotas
- Free-tier Gemini accounts may throttle long prompts or consecutive runs. Wait 2–5 minutes between runs if needed.
- If a run hits a mid-generation rate-limit interruption, capture what happened, record the incomplete run if output was produced (or log the reason in `Notes` on the next clean attempt), and never stitch two partial outputs together into one JSON response.

---

## 5. Inspecting Progress & Regenerating the Workbook (After Runs)

After completing some or all runs (partial counts such as 3 of 10 runs are handled safely without treating missing runs as 0):

1. **Extract valid reliability answers into `Reliability_Audit.csv` and print live reliability stats:**

   ```bash
   python3 04_Evaluation/Tools/analyse_reliability.py --extract
   ```

2. **Print current reliability summary without modifying CSVs:**

   ```bash
   python3 04_Evaluation/Tools/analyse_reliability.py
   ```

3. **Refresh the Excel workbook (`10_Reliability` tab & charts):**

   ```bash
   python3 04_Evaluation/Tools/generate_workbook.py
   ```

   > [!NOTE]
   > If `SkillSpark_Evaluation.xlsx` contains manual human review edits, `generate_workbook.py` automatically writes a timestamped backup under `04_Evaluation/Backups/` before regenerating the workbook, and preserves all manual entries. Use `--sync-csv` beforehand if you want Excel edits on `05_Answer_Audit` written back to `Semantic_Audit.csv`.

