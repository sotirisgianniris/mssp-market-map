---
doc_type: rubric_index
client: anonymized
rubric: persona_buying_committee
version: "1.3"
status: active
last_updated: 2026-07-24
---

# Persona / Buying-Committee Rubric (v1.3)

Classifies a company's full job-title roster into a buying committee — **relative** to
company size and roster composition, with optional company-rubric context. One AI call
per company; join back to people rows by title string.

| File | Role |
| --- | --- |
| [00_persona_doctrine.md](00_persona_doctrine.md) | The decision engine: ladder, size bands, presence rules, roles/champion/icp_match, tie-breaks |
| [01_output_contract.md](01_output_contract.md) | Output shape, cross-field rules, generation schema, guard rules |
| [02_runtime_prompt.md](02_runtime_prompt.md) | Paste-ready Clay prompt + worked examples + wiring |
| [validate_personas.py](validate_personas.py) | Guard validator (cross-field rules the decoder can't enforce) |

**Pipeline precondition:** persona classification runs ONLY on company-rubric
survivors (`tier ∈ {bullseye, good}`) — never on disqualified rows, never with an
empty roster.

Companion to [../classification/](../classification/) (the company rubric). All docs at v1.3: three-agent
adversarial audit (41 findings) + live-roster test on 15 real companies / 274 titles
(4 doctrine patches), both 2026-07-24.
