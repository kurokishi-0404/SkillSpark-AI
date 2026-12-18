# JSON Schemas – SkillSpark AI (Phase 3)

This document defines the exact JSON input/output formats, field types, and validation rules for all **Individual Prompts (`P1`–`P6`)** and **Master Prompts (`V1`–`V3`)**.

---

## 1. Global JSON Rules

1. Responses must be **strictly valid RFC 8259 JSON** (no Markdown ` ```json ` fences, no preamble/postscript text, and no trailing commas).
2. `verdict` must match one of four exact strings: `"Correct"`, `"Partly correct"`, `"Wrong"`, `"Unverifiable"`.
3. `raw_answer` must never be overwritten once generated; corrections live strictly in `corrected_answer` (or `correction` in `P4`).
4. When a question cannot be answered from the supplied notes (in `P3` and `Master_Prompt_V3`), `raw_answer` must equal `"Information not available in the provided notes."` and `source_ids` must be `[]`.
5. `teacher_approval` must never claim approval in automated outputs (`"PENDING"` in `P6`, `"PENDING_TEACHER_REVIEW"` in Master Prompts).

---

## 2. Individual Prompt Schemas (`P1`–`P6`)

### `P1` – Summarisation Output
| Field | Type | Constraints |
| :--- | :--- | :--- |
| `prompt_id` | `string` | Constant `"P1"` |
| `mode` | `string` | `"GENERATE"` \| `"TEST"` \| `"DEMO"` |
| `topic` | `string` | `"STATISTICS"` \| `"SQL"` \| `"REGRESSION"` |
| `summary` | `array<object>` | Each element: `{"point": string, "source_ids": array<string>}` |
| `missing_info_flagged` | `boolean` | `true` if input notes had gaps, else `false` |
| `validation_gate_passed` | `boolean` | `true` if all summary claims exist in notes |

### `P2` – Question Generation Output
| Field | Type | Constraints |
| :--- | :--- | :--- |
| `prompt_id` | `string` | Constant `"P2"` |
| `mode` | `string` | `"GENERATE"` |
| `topic` | `string` | `"STATISTICS"` \| `"SQL"` \| `"REGRESSION"` |
| `questions` | `array<object>` | Each element: `{"question_id": string, "question": string, "category": "Basic Conceptual" \| "Application-Based" \| "Complex Reasoning", "difficulty": "Easy" \| "Medium" \| "Hard", "target_source_ids": array<string>}` (unique IDs, no duplicates, no unsupported questions) |

### `P3` – Answer Generation Output
| Field | Type | Constraints |
| :--- | :--- | :--- |
| `prompt_id` | `string` | Constant `"P3"` |
| `mode` | `string` | `"GENERATE"` \| `"TEST"` \| `"DEMO"` |
| `topic` | `string` | `"STATISTICS"` \| `"SQL"` \| `"REGRESSION"` |
| `items` | `array<object>` | Each element: `{"question_id": string, "question": string, "raw_answer": string, "source_ids": array<string>}` |

### `P4` – Source Verification Output
| Field | Type | Constraints |
| :--- | :--- | :--- |
| `prompt_id` | `string` | Constant `"P4"` |
| `topic` | `string` | `"STATISTICS"` \| `"SQL"` \| `"REGRESSION"` |
| `provisional_notice` | `string` | States AI verification is provisional and subject to independent human evaluation |
| `verification_results` | `array<object>` | Each element: `{"question_id": string, "question": string, "raw_answer": string, "source_ids": array<string>, "verdict": "Correct" \| "Partly correct" \| "Wrong" \| "Unverifiable", "reason": string, "correction": string \| null, "verification_status": "VERIFIED" \| "PENDING"}` |

### `P5` – Correction Output
| Field | Type | Constraints |
| :--- | :--- | :--- |
| `prompt_id` | `string` | Constant `"P5"` |
| `topic` | `string` | `"STATISTICS"` \| `"SQL"` \| `"REGRESSION"` |
| `corrected_items` | `array<object>` | Each element: `{"question_id": string, "raw_answer": string (unchanged), "corrected_answer": string, "source_ids": array<string>, "correction_justification": string, "retry_count": integer (1..2), "verification_status": "PENDING" \| "ESCALATED"}` |

### `P6` – Revision Pack Assembly Output
| Field | Type | Constraints |
| :--- | :--- | :--- |
| `prompt_id` | `string` | Constant `"P6"` |
| `topic` | `string` | `"STATISTICS"` \| `"SQL"` \| `"REGRESSION"` |
| `summary` | `array<object>` | Verified summary bullets (`{"point": string, "source_ids": array<string>}`) |
| `verified_items` | `array<object>` | Only verified, answerable items: `{"question_id": string, "question": string, "published_answer": string, "source_ids": array<string>, "verification_status": "VERIFIED"}` |
| `excluded_question_ids` | `array<string>` | IDs of excluded errors and benchmark refusals |
| `ai_disclosure` | `string` | Clear AI-generated content disclosure |
| `teacher_approval` | `string` | Must equal `"PENDING"` |

---

## 3. Master Prompt Compact Schema (`V1`, `V2`, `V3`)

### Normal Execution Response
| Field Path | Type | Description |
| :--- | :--- | :--- |
| `notice` | `string` | `"Provisional AI output and self-verification; subject to independent human evaluation. Pending teacher review."` |
| `mode` | `string` | `"TEST"` \| `"GENERATE"` \| `"DEMO"` |
| `topics` | `array<object>` | One object per topic (`STATISTICS`, `SQL`, `REGRESSION`) |
| `topics[].topic` | `string` | Topic name |
| `topics[].summary` | `array<object>` | `{"point": string, "source_ids": array<string>}` |
| `topics[].items` | `array<object>` | Question/answer/audit records |
| `topics[].items[].question_id` | `string` | Unique question ID (`Q01`–`Q30` in `TEST`, 6 fixed IDs in `DEMO`, `GEN-*` in `GENERATE`) |
| `topics[].items[].question` | `string` | Exact question wording |
| `topics[].items[].raw_answer` | `string` | Preserved initial model response |
| `topics[].items[].source_ids` | `array<string>` | Cited Source IDs (`[]` when unsupported or V1 optional) |
| `topics[].items[].verdict` | `string` | `"Correct"` \| `"Partly correct"` \| `"Wrong"` \| `"Unverifiable"` |
| `topics[].items[].reason` | `string` | Concise provisional audit justification |
| `topics[].items[].corrected_answer` | `string \| null` | `null` when `verdict == "Correct"`; separate grounded correction otherwise |
| `teacher_approval` | `string` | Must equal `"PENDING_TEACHER_REVIEW"` |

### Input Error Response (Missing Notes or Duplicate Source IDs)
```json
{
  "error": "string",
  "duplicate_or_missing_ids": ["string"],
  "teacher_approval": "PENDING_TEACHER_REVIEW"
}
```

