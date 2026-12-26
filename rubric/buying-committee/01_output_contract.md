---
doc_id: persona_output_contract
title: "Persona / Buying-Committee Rubric — Output Contract + Schemas"
client: anonymized
authority_level: 1
version: "1.2"
status: active
last_updated: 2026-07-24
depends_on:
  - 00_persona_doctrine
governs:
  - 02_runtime_prompt
---

# 01 — Output Contract + Schemas

One JSON object per company. Wins over everything below it on output legality.

---

## 1. Shape

```json
{"roster_confidence": "high",
 "champion_absent": false,
 "people": [
  {"title": "<exact input string>",
   "keep": true,
   "committee_role": "end_user",
   "is_champion": true,
   "icp_match": "within_icp",
   "outreach_priority": 1,
   "reasoning_short": "<one sentence citing the band or presence rule applied>"}
]}
```

One entry per **unique** input title, in order of first appearance. Emit JSON only —
no commentary, no code fences, no extra keys, no nulls.

## 2. Fields

| Field | Type | Legal values | Notes |
| --- | --- | --- | --- |
| `roster_confidence` | enum | `high` / `medium` / `low` | **per company** (top level); quality of the roster read per 00 §7b |
| `champion_absent` | boolean | — | **per company** (top level); `true` only when kept titles exist but none is champion-eligible (00 §4 P4b) — legal zero-champion marker |
| `title` | string | exact input string, unmodified | join key back to people rows |
| `keep` | boolean | — | the verdict |
| `committee_role` | enum | `economic_buyer` / `technical_evaluator` / `end_user` / `finance_procurement` / `""` | `""` iff `keep=false` |
| `is_champion` | boolean | — | exactly one `true` per company when any title is kept; always `false` when `keep=false` |
| `icp_match` | enum | `within_icp` / `fallback_icp` / `""` | `""` iff `keep=false` (00 §6) |
| `outreach_priority` | integer | 1..N dense over kept titles; `0` iff `keep=false` | no ties, no gaps; order per 00 §4 P6 |
| `reasoning_short` | string | one sentence, ≤ 200 chars | must cite the size band, presence rule, or cut category applied |

## 3. Cross-field rules (guard-enforced — see §5)

1. `keep=false` ⟺ `committee_role=""` ⟺ `icp_match=""` ⟺ `outreach_priority=0`;
   and then `is_champion=false`.
2. `keep=true` → `committee_role` and `icp_match` non-empty and `outreach_priority ≥ 1`.
3. Champion count: exactly 1 when `champion_absent=false` and ≥ 1 title is kept;
   exactly 0 when `champion_absent=true` or nothing is kept. `champion_absent=true`
   requires ≥ 1 kept title (all-cut rosters use `false`) and caps
   `roster_confidence` at `medium` (00 §7b).
4. Kept priorities form exactly the set {1..N} for N kept titles (dense, unique).
5. Every output `title` matches an input title exactly; exactly one entry per unique
   input title; no invented or dropped titles.
6. Any `fallback_icp` present → `roster_confidence ≠ high` (00 §7b forced cap).

## 4. Generation schema (paste into Clay's structured-output field)

Decoder-safe subset — types + enums only; the cross-field rules above are enforced by
the validator, not the decoder. **Paste-ready copy:**
[clay_persona_schema.json](clay_persona_schema.json) (byte-identical to the block
below; this §4 block is canonical — regenerate the .json from it on any change).

```json
{
  "type": "object",
  "additionalProperties": false,
  "required": ["roster_confidence", "champion_absent", "people"],
  "properties": {
    "roster_confidence": { "type": "string", "enum": ["high", "medium", "low"] },
    "champion_absent": { "type": "boolean" },
    "people": {
      "type": "array",
      "minItems": 1,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": ["title", "keep", "committee_role", "is_champion", "icp_match", "outreach_priority", "reasoning_short"],
        "properties": {
          "title": { "type": "string", "description": "Exact input title string, unmodified." },
          "keep": { "type": "boolean" },
          "committee_role": { "type": "string", "enum": ["", "economic_buyer", "technical_evaluator", "end_user", "finance_procurement"] },
          "is_champion": { "type": "boolean" },
          "icp_match": { "type": "string", "enum": ["", "within_icp", "fallback_icp"] },
          "outreach_priority": { "type": "integer", "minimum": 0, "description": "1..N dense across kept titles; 0 when keep=false." },
          "reasoning_short": { "type": "string", "maxLength": 200, "description": "One sentence citing the size band, presence rule, or cut category applied." }
        }
      }
    }
  }
}
```

## 5. Guard validation

Run [validate_personas.py](validate_personas.py) on every batch export:

```
python3 validate_personas.py output.json                       # one company object
python3 validate_personas.py outputs.jsonl                     # one object per line
python3 validate_personas.py output.json --titles titles.txt   # + echo/coverage check
```

**Run batches WITH `--titles`** (per-company roster file) — the exact-echo rule (§3.5)
is only fully enforced when the input titles are supplied.

It enforces §3 in code (the decoder cannot), plus schema-shape validation. Exit 0 =
clean; violations print per company. Requires `pip install jsonschema`.

## 6. Changelog

| Version | Date | Change | Triggered by |
| --- | --- | --- | --- |
| 1.2 | 2026-07-24 | champion_absent (top level) + rule-3 rewrite; schema hardening (minItems, minimum, maxLength); reasoning cite-scope; mandatory --titles note | Deep-pass adversarial audit |
| 1.1 | 2026-07-24 | roster_confidence (top level) + cross-field rule 6 | Deep-pass alignment |
| 1.0 | 2026-07-24 | Initial contract + generation schema + guard rules | Rubric upgrade decision |
