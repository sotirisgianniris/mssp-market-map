---
doc_id: 01_output_contract
title: "MSSP Classification Rubric — Output Contract"
client: anonymized
authority_level: 1
version: "1.3.1"
status: active
last_updated: 2026-07-22
depends_on:
  - 00_precedence_canon
  - 02_enum_registry
governs:
  - 03_qualification_doctrine
  - 05_runtime_prompt
  - 06_json_schema
---

# 01 — Output Contract

The hard output boundary. Every classification call returns exactly one flat JSON object
with these 19 keys, in this order, with these types. `06_json_schema.md` is the
machine-checkable companion; on conflict, this document wins.

---

## 1. Output schema (keys in this exact order)

```json
{
  "is_mssp": false,
  "tier": "",
  "pure_play": false,
  "security_division": false,
  "services": [],
  "core_service": "",
  "delivery_model": "",
  "ir_retainer": false,
  "soc_24x7": false,
  "compliance_orientation": "",
  "client_count_claim": "",
  "customer_size_served": [],
  "industries_served": [],
  "platforms": [],
  "certifications": [],
  "locations_served": "",
  "web_evidence_status": "",
  "classification_confidence": "",
  "reasoning_short": ""
}
```

Emit JSON only. No markdown, no commentary, no code fences, no extra keys, **no nulls**.
(The block above is a **key-order skeleton only** — the empty strings are placeholders,
not legal values for enum fields; the real false-branch object is defined in §5.)

## 2. Field definitions

| # | Field | Type | Values / format | Meaning |
| --- | --- | --- | --- | --- |
| 1 | `is_mssp` | boolean | — | Gate verdict: operates ongoing managed security delivery for external clients (03 §2) |
| 2 | `tier` | string | `bullseye` / `good` / `disqualify` (02 §6) | ICP tier, derived from (`is_mssp`, `pure_play`) — 03 §4 |
| 3 | `pure_play` | boolean | — | Security-only company per the pure-play ladder (03 §3). Default false when the ladder is inconclusive |
| 4 | `security_division` | boolean | — | True only when `pure_play` failed via Class B (division/subsidiary of a non-security parent) |
| 5 | `services` | array of enum | 0–17 values from 02 §1 | Every service evidenced under the three-part detection test, or the generic-pass mapped tag per 02 §1 |
| 6 | `core_service` | string enum | one value from 02 §1, or `""` | The single dominant service; must appear in `services` |
| 7 | `delivery_model` | string enum | `own_soc` / `partner_delivered` / `unclear` (02 §7) | SOC/delivery ownership; strict evidence, `unclear` is the expected default |
| 8 | `ir_retainer` | boolean | — | Explicit IR-retainer / response-SLA language present |
| 9 | `soc_24x7` | boolean | — | Explicit 24/7 (or 24x7, 24/7/365) operations claim present |
| 10 | `compliance_orientation` | string enum | `operational` / `balanced` / `compliance_led` (02 §8) | Where compliance sits in the positioning |
| 11 | `client_count_claim` | string | `""` or digits with optional `+` (`"200+"`, `"85"`) | A stated count of clients served, verbatim-normalized. Explicit numerals only |
| 12 | `customer_size_served` | array of enum | 0–4 values from 02 §5 | Stated end-client size bands |
| 13 | `industries_served` | array of enum | values from 02 §2; `horizontal` mutually exclusive | Stated vertical focus, or `["horizontal"]` |
| 14 | `platforms` | array of string | snake_case, guided-freeform per 02 §3 | Named **security** platforms/tools only |
| 15 | `certifications` | array of enum | values from 02 §4 | Certifications the company **holds** (not ones it helps clients meet) |
| 16 | `locations_served` | string | comma-separated Title Case English, or `""` | Stated market/service coverage (not HQ — HQ already exists as an input column) |
| 17 | `web_evidence_status` | string enum | `valid` / `mismatched_entity` / `blocked_or_empty` / `missing` (02 §9) | Step-0 scrape-coherence result. Always populated |
| 18 | `classification_confidence` | string enum | `high` / `medium` / `low` | Per 03 §6, including forced downgrades |
| 19 | `reasoning_short` | string | one sentence, 12–25 words, max 220 chars | Must cite specific evidence; English; see §4 |

## 3. Boolean semantics (no tri-state)

For `security_division`, `ir_retainer`, `soc_24x7`: **`false` means "not evidenced",
never "evidenced absent."** Absence of a claim is not a claim of absence. Downstream
consumers must read these as claim-flags. `pure_play` is the one judged boolean: it runs
the full ladder in 03 §3 and defaults to `false` (with confidence ≤ `medium`) when the
ladder is inconclusive — a conservative default that keeps the row in the `good` tier
rather than overstating fit.

## 4. `reasoning_short` construction

- One sentence. 12–25 words. Max 220 characters. English, regardless of source language.
- No semicolons, parentheses, em dashes, lists, or line breaks.
- Must name at least one specific data point (a named service, a quoted phrase's meaning,
  a platform, a disqualifier). Generic reasoning fails validation.
- TRUE pattern: company type + gate evidence + the tier-deciding fact.
  Example: `Security-only French MSSP running its own 24x7 SOC with MDR and IR retainer services for finance clients.`
- FALSE pattern: what the company is + which rule failed.
  Examples: `Swiss generalist ITaaS provider with protection language only and no managed detection or response delivery.` /
  `Scraped domain now serves an online casino and LinkedIn describes a project consultancy, failing the gate.`
- INSUFFICIENT pattern (both evidence classes void — 03 §2.5 double-void case): name the
  void surfaces + the fallback that could not run; this pattern is **exempt** from the
  named-data-point requirement because there is no data point to cite.
  Example: `No usable website scrape and an empty LinkedIn description leave no gate evidence, failing the gate for insufficient evidence.`

## 5. False-branch empties (MANDATORY)

When `is_mssp = false`, the output is exactly:

| Field | Value |
| --- | --- |
| `is_mssp` | `false` |
| `tier` | `"disqualify"` |
| `pure_play`, `security_division`, `ir_retainer`, `soc_24x7` | `false` |
| `services`, `customer_size_served`, `industries_served`, `platforms`, `certifications` | `[]` |
| `core_service`, `delivery_model`, `compliance_orientation`, `client_count_claim`, `locations_served` | `""` |
| `web_evidence_status` | computed normally |
| `classification_confidence` | computed per 03 §6 (measures certainty of the **rejection**) |
| `reasoning_short` | FALSE pattern per §4 |

## 6. Cross-field consistency rules

1. `tier = "bullseye"` ⟺ `is_mssp = true` AND `pure_play = true`.
2. `tier = "good"` ⟺ `is_mssp = true` AND `pure_play = false`.
3. `tier = "disqualify"` ⟺ `is_mssp = false`.
4. When `is_mssp = true`: `services` contains ≥ 1 delivery-core value (02 §1) and
   `core_service` is non-empty and appears in `services`.
5. `security_division = true` requires `pure_play = false`.
6. `ir_retainer = true` requires `incident_response` ∈ `services`.
7. `industries_served` containing `horizontal` contains nothing else; on the true branch
   it is never empty (fallback is `["horizontal"]`).
8. When `web_evidence_status ≠ "valid"`: `classification_confidence ≠ "high"` — on
   **both** branches (03 §6 forced rule 1; a row with broken web evidence is never
   confidently rejected or qualified — it routes to review).
9. All array values unique; all enum-class values lowercase ASCII snake_case.

## 7. Validation rules

- All 19 fields present, exact key order, correct types. An illegal enum value is a hard
  error: replace with the closest valid value from 02 and note the substitution pressure
  in `reasoning_short` only if it changed meaning; never invent values.
- Booleans are real JSON booleans, not strings.
- `client_count_claim` matches `^$|^[0-9]+\+?$`.
- `platforms` items match `^[a-z0-9_]+$`.
- **Canonical array ordering** (determinism, 00 §6): emit array values in their
  registry's listed order — `services` per the 02 §1 table, `industries_served` per
  02 §2, `certifications` per 02 §4, `customer_size_served` per 02 §5; `platforms`
  alphabetically.
- Before emitting, re-check §5 and §6. Repair, then emit.

## 8. Changelog

| Version | Date | Change | Triggered by |
| --- | --- | --- | --- |
| 1.3.1 | 2026-07-22 | services definition covers generic-pass mapped tag; skeleton note | v1.3 adversarial audit |
| 1.3 | 2026-07-22 | Rule 8 rationale reworded to routing language | 108-row batch audit + flexibility alignment |
| 1.1 | 2026-07-22 | Rule 8 simplified to both-branch confidence cap; INSUFFICIENT reasoning pattern; canonical array ordering | Adversarial verification |
| 1.0 | 2026-07-22 | Initial contract (19 fields, two-phase gate, tier derivation) | Rubric rebuild |
