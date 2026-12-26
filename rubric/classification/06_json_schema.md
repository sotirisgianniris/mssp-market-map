---
doc_id: 06_json_schema
title: "MSSP Classification Rubric — JSON Schema (companion to 01)"
client: anonymized
authority_level: 1
companion_to: 01_output_contract
version: "1.3.1"
status: active
last_updated: 2026-07-22
depends_on:
  - 01_output_contract
  - 02_enum_registry
---

# 06 — JSON Schema

Machine-checkable projection of `01_output_contract`. Authority: carries Tier-1 force for
validation; on any conflict with 01 prose, **01 wins**. Use it as the guard-column
validator in Clay and in any downstream pipeline. Prose-owned rules not encoded here
(same list as the `$comment`): `core_service` ∈ `services`; `ir_retainer` ⇒
`incident_response` ∈ `services`; canonical array ordering (01 §7); alias-level
uniqueness of meaning.

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "$id": "mssp-classification-v1",
  "$comment": "authority=1-companion; version=1.3.1; depends_on=01_output_contract,02_enum_registry; field_count=19; prose-owned rules code-enforced in validate_output.py + normalize_output.py: core_service in services; ir_retainer requires incident_response in services; canonical array ordering per 01 s7; alias-level uniqueness remains prose-only",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "is_mssp", "tier", "pure_play", "security_division", "services", "core_service",
    "delivery_model", "ir_retainer", "soc_24x7", "compliance_orientation",
    "client_count_claim", "customer_size_served", "industries_served", "platforms",
    "certifications", "locations_served", "web_evidence_status",
    "classification_confidence", "reasoning_short"
  ],
  "properties": {
    "is_mssp": { "type": "boolean" },
    "tier": { "type": "string", "enum": ["bullseye", "good", "disqualify"] },
    "pure_play": { "type": "boolean" },
    "security_division": { "type": "boolean" },
    "services": {
      "type": "array",
      "uniqueItems": true,
      "maxItems": 17,
      "items": {
        "type": "string",
        "enum": [
          "managed_detection_response", "socaas", "siem_management",
          "endpoint_detection_response", "extended_detection_response",
          "network_security_monitoring", "incident_response",
          "vulnerability_management", "cloud_security", "compliance_management",
          "endpoint_protection", "firewall_management", "identity_access_management",
          "email_security", "penetration_testing", "security_awareness_training",
          "threat_intelligence"
        ]
      }
    },
    "core_service": {
      "type": "string",
      "enum": [
        "", "managed_detection_response", "socaas", "siem_management",
        "endpoint_detection_response", "extended_detection_response",
        "network_security_monitoring", "incident_response", "vulnerability_management",
        "cloud_security", "compliance_management", "endpoint_protection",
        "firewall_management", "identity_access_management", "email_security",
        "penetration_testing", "security_awareness_training", "threat_intelligence"
      ]
    },
    "delivery_model": {
      "type": "string",
      "enum": ["", "own_soc", "partner_delivered", "unclear"]
    },
    "ir_retainer": { "type": "boolean" },
    "soc_24x7": { "type": "boolean" },
    "compliance_orientation": {
      "type": "string",
      "enum": ["", "operational", "balanced", "compliance_led"]
    },
    "client_count_claim": { "type": "string", "pattern": "^$|^[0-9]+\\+?$" },
    "customer_size_served": {
      "type": "array",
      "uniqueItems": true,
      "maxItems": 4,
      "items": { "type": "string", "enum": ["startups", "smb", "mid_market", "enterprise"] }
    },
    "industries_served": {
      "type": "array",
      "uniqueItems": true,
      "maxItems": 3,
      "oneOf": [
        {
          "minItems": 1,
          "items": {
            "type": "string",
            "enum": [
              "defense_aerospace", "education", "energy_utilities", "financial_services",
              "government_public_sector", "healthcare", "hospitality", "legal",
              "manufacturing", "nonprofit", "retail_ecommerce", "technology",
              "telecommunications"
            ]
          }
        },
        { "const": ["horizontal"] },
        { "const": [] }
      ]
    },
    "platforms": {
      "type": "array",
      "uniqueItems": true,
      "items": { "type": "string", "pattern": "^[a-z0-9_]+$" }
    },
    "certifications": {
      "type": "array",
      "uniqueItems": true,
      "maxItems": 7,
      "items": {
        "type": "string",
        "enum": [
          "iso27001", "soc2", "crest", "cyber_essentials", "cyber_essentials_plus",
          "ncsc_assured", "passi"
        ]
      }
    },
    "locations_served": { "type": "string", "maxLength": 200 },
    "web_evidence_status": {
      "type": "string",
      "enum": ["valid", "mismatched_entity", "blocked_or_empty", "missing"]
    },
    "classification_confidence": { "type": "string", "enum": ["high", "medium", "low"] },
    "reasoning_short": { "type": "string", "minLength": 30, "maxLength": 220 }
  },
  "allOf": [
    {
      "$comment": "false branch: forced empties + tier=disqualify",
      "if": { "properties": { "is_mssp": { "const": false } } },
      "then": {
        "properties": {
          "tier": { "const": "disqualify" },
          "pure_play": { "const": false },
          "security_division": { "const": false },
          "services": { "const": [] },
          "core_service": { "const": "" },
          "delivery_model": { "const": "" },
          "ir_retainer": { "const": false },
          "soc_24x7": { "const": false },
          "compliance_orientation": { "const": "" },
          "client_count_claim": { "const": "" },
          "customer_size_served": { "const": [] },
          "industries_served": { "const": [] },
          "platforms": { "const": [] },
          "certifications": { "const": [] },
          "locations_served": { "const": "" }
        }
      }
    },
    {
      "$comment": "true branch: tier from pure_play; populated services and core_service; non-empty industries",
      "if": { "properties": { "is_mssp": { "const": true } } },
      "then": {
        "properties": {
          "tier": { "enum": ["bullseye", "good"] },
          "services": {
            "minItems": 1,
            "contains": {
              "enum": [
                "managed_detection_response", "socaas", "siem_management",
                "endpoint_detection_response", "extended_detection_response",
                "network_security_monitoring", "incident_response"
              ]
            }
          },
          "core_service": { "minLength": 1 },
          "delivery_model": { "enum": ["own_soc", "partner_delivered", "unclear"] },
          "compliance_orientation": { "enum": ["operational", "balanced", "compliance_led"] },
          "industries_served": { "minItems": 1 }
        }
      }
    },
    {
      "if": { "properties": { "pure_play": { "const": true } } },
      "then": {
        "properties": {
          "tier": { "enum": ["bullseye"] },
          "security_division": { "const": false }
        }
      }
    },
    {
      "if": {
        "properties": {
          "is_mssp": { "const": true },
          "pure_play": { "const": false }
        }
      },
      "then": { "properties": { "tier": { "const": "good" } } }
    },
    {
      "$comment": "forced confidence cap: any invalid scrape blocks high on BOTH branches (01 §6 rule 8)",
      "if": {
        "properties": {
          "web_evidence_status": {
            "enum": ["mismatched_entity", "blocked_or_empty", "missing"]
          }
        }
      },
      "then": {
        "properties": {
          "classification_confidence": { "enum": ["medium", "low"] }
        }
      }
    }
  ]
}
```

## Notes

- `industries_served` `maxItems: 3` encodes the 1–3-verticals rule. The first `oneOf` arm
  carries `minItems: 1` so the false-branch `[]` matches **only** the `const: []` arm and
  `["horizontal"]` matches only its own arm — exactly-one semantics hold for all three
  shapes (empirically validated against the 05 worked examples).
- The true branch requires `services` to **contain at least one delivery-core value**
  (`contains`), enforcing 01 §6 rule 4 mechanically.
- The final conditional enforces 01 §6 rule 8: any non-`valid` `web_evidence_status`
  blocks `high` confidence on both branches.
- `platforms` is deliberately pattern-only (guided-freeform per 02 §3) — no enum, so the
  reference list in 02 can grow without schema changes.
- The `allOf` conditionals encode the false-branch empties and tier derivation
  machine-checkably — validate every agent output against this schema in the guard
  column; any failure is a hard error routed to human review, never silently accepted.
- The prose-owned rules (`core_service` ∈ `services`; `ir_retainer` ⇒
  `incident_response` ∈ `services`; canonical array ordering per 01 §7) are
  **code-enforced** in [validate_output.py](validate_output.py) and
  [normalize_output.py](normalize_output.py) — every rule in the contract has an
  executable owner.
- The generation schema (`clay_output_schema.json`) deliberately omits `pattern` and
  all cross-field constraints for decoder compatibility; this guard layer owns them.

## Changelog

| Version | Date | Change | Triggered by |
| --- | --- | --- | --- |
| 1.3.1 | 2026-07-22 | Notes: prose-owned rules now code-enforced in validators; generation-schema gap documented | v1.3 adversarial audit |
| 1.1 | 2026-07-22 | Fixed oneOf rejecting false-branch `[]` (critical); encoded delivery-core `contains` + invalid-scrape confidence cap; reconciled prose-owned rule list | Adversarial verification |
| 1.0 | 2026-07-22 | Initial schema, 19 fields + conditional branch rules | Rubric rebuild |
