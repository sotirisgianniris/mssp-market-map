---
doc_type: rubric_index
client: anonymized
rubric: mssp_classification
version: "1.3.1"
status: active
last_updated: 2026-07-22
---

# MSSP Classification Rubric (v1.3.1)

Two-phase company classifier for the MSSP TAM (11,599 rows at last measure), run as a
Clay AI agent over LinkedIn + Firecrawl homepage evidence. **Phase 1** is a hard gate (`is_mssp`: does the
company operate ongoing managed security delivery — SOC/MDR/IR — for external clients?).
**Phase 2** (gate-TRUE only) determines pure-play status and the descriptive tag set.
List-agnostic by design: logic is defined by archetype, dataset quirks are quarantined in
04's `known_data_issues`.

## Tier model

| `is_mssp` | `pure_play` | `tier` | Meaning |
| --- | --- | --- | --- |
| true | true | `bullseye` | Security-only MSSP operating managed delivery — the campaign segment |
| true | false | `good` | Broader company (MSP/IT firm/division) genuinely operating managed security |
| false | — | `disqualify` | No managed security delivery (vendor, pentest-only, GRC-only, consultancy, generalist IT, …) |

Operating model: **filter, not delete.** Campaigns filter to `tier ∈ {bullseye, good}`;
FALSE rows remain as a review pool sorted by confidence (`false`+`high` = most-trusted
suppression bucket; `false`+`medium/low` = human glance; `true`+`low` = verify before
outreach). Nothing is auto-deleted — measured false-negative rate on inner-page
operators makes deletion unsafe on a finite TAM.

## Documents (reading order = authority order)

| Authority | File | Role |
| --- | --- | --- |
| A0 | [00_precedence_canon.md](00_precedence_canon.md) | Authority hierarchy, provenance law, language law, determinism, anti-drift |
| A1 | [01_output_contract.md](01_output_contract.md) | The 19-field JSON contract: types, order, false-branch empties, cross-field rules |
| A1c | [06_json_schema.md](06_json_schema.md) | Machine-checkable companion (guard-column validator) |
| A2 | [02_enum_registry.md](02_enum_registry.md) | All vocabularies: 17 services (+ delivery-core subset), 14 industries, platforms seed list, certifications, size bands, statuses |
| A3 | [03_qualification_doctrine.md](03_qualification_doctrine.md) | Step-0 scrape validity, the gate, 11 disqualifiers, pure-play ladder, tier, confidence |
| A4 | [04_field_interpretation_guide.md](04_field_interpretation_guide.md) | The 21 input columns, 3 provenance classes, trust hierarchy, known data issues |
| A5 | [05_runtime_prompt.md](05_runtime_prompt.md) | Paste-ready Clay agent prompt + 7 worked examples + validation rows |

## Two schemas, two jobs (IMPORTANT)

There are **two** JSON-schema artifacts and they are NOT interchangeable:

| File | Role | Where it goes | Shape |
| --- | --- | --- | --- |
| [clay_output_schema.json](clay_output_schema.json) | **Generation schema** — constrains what the model emits | Clay's **structured-output / JSON-schema field** on the AI column | Decoder-safe subset: types + enums only. No `allOf`/`if`/`const`/`pattern`/`contains` (constrained decoders reject those) |
| [06_json_schema.md](06_json_schema.md) | **Guard validator** — checks what the model emitted | Run **after** the model via [validate_output.py](validate_output.py) on a CSV/JSONL export | Full Draft-07 with conditionals: enforces tier-consistency, false-branch empties, delivery-core containment, confidence caps, `client_count_claim` regex |

Putting `06` in Clay's structured-output field **will error** — that's expected; it's a
validator, not a generation schema. Keys are **snake_case** in both (never camelCase — the
prompt, examples, and parsing all depend on snake_case). The generation schema deliberately
can't express cross-field rules (tier↔pure_play, false-branch empties) — that's exactly why
the guard column still runs `06` afterward.

## Clay wiring (summary)

1. Create one **AI agent** column on the TAM table.
2. Prompt = the block in [05_runtime_prompt.md](05_runtime_prompt.md) (18 merge fields,
   one per line, map 1:1 to the export's column names).
3. Attach 00, 01, 02, 03, 04, 06 as agent **knowledge** (PDFs).
4. Paste [clay_output_schema.json](clay_output_schema.json) into the **structured-output /
   JSON-schema field** (NOT `06`).
5. Model: Sonnet-class is sufficient (validated 10/10 verdicts in the 2026-07-22 live
   test); temperature minimum.
6. Parse the JSON into 19 columns; add a **guard column** validating each row against
   `06` (script: [validate_output.py](validate_output.py)) — failures route to human
   review, never silent acceptance.
7. **Normalize every batch export first**: `python3 normalize_output.py export.csv` —
   maps Clay's drifted column titles ("Use AI Is Mssp" etc.) to the canonical 19
   snake_case names, hard-errors on header collisions, and re-validates every row
   against the full guard schema + code-enforced rules. The normalized CSV is the only
   surface downstream joins should consume.
8. `web_evidence_status` doubles as the re-scrape worklist.

## Production rollout protocol

The live pipeline is **two-stage**: the LinkedIn-only pre-filter column (`✅ Is Mssp`)
runs on the full table first; only its TRUE survivors (~12% observed) get Firecrawl
enrichment + this rubric. Then:

1. **Skip formula:** rows with an empty LinkedIn description AND no markdown are
   deterministic (`false`/`low`/INSUFFICIENT per 03 §2.5) — emit them by formula, don't
   spend agent calls (measured: ~1.4% of rows lack a LinkedIn description).
2. **Batch the run** (e.g. 250–500 rows): after each batch check the distribution —
   verdict split, confidence split, `web_evidence_status` split, guard-column failure
   rate. A spike in FALSE+`high` or schema failures = pause and inspect before
   continuing.
3. **Spot-check the review pool:** sample ~20 FALSE+`high` rows from the first batch by
   eye to confirm suppression quality; FALSE+`medium` is the false-negative hunting
   ground (inner-page operators).
4. Re-scrape the `mismatched_entity` / `blocked_or_empty` / `missing` worklist before
   trusting those rows' verdicts.

## Provenance (operator law)

Website-derived columns (homepage markdown + all firecrawl fields) carry **high
provenance** — direct current-site context; the firecrawl fields are LLM summaries *of*
the markdown, so the raw markdown wins within the class. LinkedIn-derived columns are
**lower provenance** (second-hand, often stale). Scrape validity gates the whole website
class — checked first, always. Full law: [00 §4](00_precedence_canon.md) +
[04](04_field_interpretation_guide.md).

## Design provenance

- Doc-stack architecture and evidence discipline follow an earlier classification rubric
  (our reference standard), with its known gaps fixed: the output contract is present,
  authority/signal naming is collision-free, the JSON schema encodes branch rules.
- Gate/tier semantics implement the locked ICP thesis
  and the client's own qualification language from
  the engagement calls (pure-play vs advisors/consultants; compliance-theater exclusion;
  delivery-model proxies).
- Service/industry/platform vocabularies: msspproviders.io nav taxonomy, captured
  verbatim 2026-07-22.

Note on frontmatter: `depends_on` is a **references graph** (cycles allowed — 01 and 02
cite each other); authority ordering lives solely in 00 §3. **Version convention:** each
file's `version` = the pack version at its last change (a file unchanged in a release
keeps its older number); the pack version is this README's.

## Changelog

| Version | Date | Change |
| --- | --- | --- |
| 1.3.1 | 2026-07-22 | Audit-driven hardening: valid-but-silent branch defined, BotD provenance + tagging + confidence unified, boundary tests for acquisition/rebrand/parent, no-bleed field split, examples registry-ordered, validators upgraded (collisions, blank-bools, code-enforced cross-field + ordering), normalize step in rollout |
| 1.3 | 2026-07-22 | Flexibility alignment: G1 benefit-of-the-doubt, breadth-within-security bullseye rule, filter-not-delete, acquisition-bleed hardening, normalize_output.py added |
| 1.2 | 2026-07-22 | Live-test hardening: near-miss confidence rule, provenance floor, multi-tag rule, measured data issues; validator script + production rollout section added |
| 1.1 | 2026-07-22 | Post-verification hardening: 4-agent adversarial pass (45 findings) applied across all docs — guard-schema fix, unified confidence law, step-0 sub-cases, new disqualifier cues, determinism rules |
| 1.0 | 2026-07-22 | Initial 7-doc stack |
