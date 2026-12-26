---
doc_id: 02_enum_registry
title: "MSSP Classification Rubric — Enum Registry"
client: anonymized
authority_level: 2
version: "1.3.1"
status: active
last_updated: 2026-07-22
depends_on:
  - 00_precedence_canon
  - 01_output_contract
governs:
  - 03_qualification_doctrine
  - 05_runtime_prompt
locked_registries:
  - services
  - industries_served
  - certifications
  - customer_size_served
  - tier
  - delivery_model
  - compliance_orientation
  - web_evidence_status
  - classification_confidence
guided_freeform:
  - platforms
format_only:
  - client_count_claim
  - locations_served
taxonomy_source: "msspproviders.io nav taxonomy (services, industries, platforms), captured verbatim 2026-07-22"
---

# 02 — Enum Registry

Single authoritative controlled vocabulary for all categorical output fields. No value
outside this registry may appear in a locked field. Global format rules: lowercase ASCII
only; snake_case (underscores, no spaces, hyphens, or slashes); no pluralization or
synonym substitution; **character-for-character match** to the values below. There is no
`other` value in any locked registry — an unmapped item is omitted; the mapped items carry
the classification.

---

## 1. Services — LOCKED, 17 values

Used by `services` (array) and `core_service` (single value drawn from this same
registry; must also appear in `services`). Each value carries the source taxonomy's
definition as its interpretation gloss. **Core = delivery-core**: only these can satisfy
the gate (03 §2). Supporting services are real tags but can never alone make a company an
MSSP.

| Value | Core | Gloss (what maps here) |
| --- | --- | --- |
| `managed_detection_response` | ✅ | Outsourced threat detection, investigation, and response delivered by security analysts monitoring the client's environment. "MDR" |
| `socaas` | ✅ | A fully operated security operations center that monitors, detects, and escalates threats on behalf of clients. "SOC-as-a-Service", "managed SOC", "our SOC monitors" |
| `siem_management` | ✅ | Managed deployment, tuning, and monitoring of SIEM platforms for threat detection. "Managed SIEM", "log management as a service" |
| `endpoint_detection_response` | ✅ | Managed endpoint monitoring that detects, investigates, and contains threats on devices. "Managed EDR" |
| `extended_detection_response` | ✅ | Managed unified detection and response correlating endpoints, network, cloud, and email. "Managed XDR", "open XDR platform operated for clients" |
| `network_security_monitoring` | ✅ | Continuous monitoring of network traffic to detect intrusions and anomalies. "NSM", "supervision sécurité", "Netzwerküberwachung" (security-framed) |
| `incident_response` | ✅ | Expert-led investigation, containment, and recovery for breaches — **as an ongoing service or retainer** (CSIRT, DFIR service, IR retainer, "réponse à incident", "Incident Response 24x7"). A one-off forensic project alone does not qualify as delivery-core |
| `vulnerability_management` | — | Continuous scanning, prioritization, and remediation tracking of vulnerabilities |
| `cloud_security` | — | Protection and compliance monitoring for cloud infrastructure, workloads, and data |
| `compliance_management` | — | Ongoing monitoring, assessment, and reporting for regulatory/industry compliance delivered to clients (ISO 27001 readiness, NIS2/DORA support, vCISO-for-compliance) |
| `endpoint_protection` | — | Managed antivirus/anti-malware and device security controls (distinct from EDR: prevention-grade, not detect-investigate-respond) |
| `firewall_management` | — | Managed configuration, monitoring, and maintenance of firewall infrastructure |
| `identity_access_management` | — | Managed authentication, authorization, and access-governance controls |
| `email_security` | — | Managed filtering and protection against phishing, malware, and BEC |
| `penetration_testing` | — | Authorized simulated attacks to find exploitable vulnerabilities (pentest, red team, "test d'intrusion") |
| `security_awareness_training` | — | Employee security education programs |
| `threat_intelligence` | — | Collection and analysis of threat data delivered as a client-facing service |

Mapping guardrails:

- Apply the three-part detection test (03 §2.2) before earning any tag — **except**
  under the generic managed-security naming rule below, which is a defined
  normalization (00 §7 carve-out).
- Detect the **activity, not the phrase**, in any language: a German site offering
  "24/7 Security Operations Center aus Deutschland" maps to `socaas`; a French
  "SOC managé + réponse à incident" maps to `socaas` + `incident_response`.
- MDR listed implies SIEM/SOAR tooling exists internally — that is **not** evidence for
  `siem_management` (which requires managed-SIEM offered **to clients**).
- Incident handling described **inside** a SOC/MDR offer ("our SOC handles incidents")
  does not earn `incident_response` — that tag requires standalone CSIRT/DFIR/retainer
  framing or IR listed as its own service.
- **Multi-tag rule:** one evidence passage earns multiple service tags only when it
  explicitly matches multiple glosses on **distinct described activities** (a platform
  literally named "mySOC", operated for clients and described as open XDR, earns
  `socaas` + `extended_detection_response`). Otherwise map the passage to its single
  best-fit gloss.
- **Provenance floor:** delivery-core tags require Class W evidence (or the LinkedIn-only
  fallback mode, 03 §2.5). Supporting (non-core) tags MAY rest on uncontradicted Class L
  listings alone (Primary Offerings, LinkedIn description) — consistent with the
  homepage-only caveat.
- **Generic managed-security naming** (gate passed via the G1 benefit-of-the-doubt on
  "Managed Security Services"-class language with no further detail): map to the
  best-fit delivery-core tag — detection/response-flavored language →
  `managed_detection_response`; SOC/monitoring-flavored or wholly generic → `socaas`.
  One tag, deterministic, so the TRUE-branch contract (≥1 delivery-core in `services`)
  is always satisfiable. The naming may come from any provenance class (03 §2.3
  provenance scope; confidence per 03 §6 rules 2/7). **Combined labels** naming two core
  glosses without described activities ("X SOC/MDR") earn the single SOC/monitoring
  best-fit (`socaas`), mirroring the multi-tag rule.
- Generic protection-speak ("Sicherheit & Datenschutz", "we protect your data",
  "security solutions") maps to **nothing**.

## 2. Industries served — LOCKED, 14 values

13 verticals (source taxonomy verbatim, snake_cased) + the structured fallback
`horizontal`.

`defense_aerospace` · `education` · `energy_utilities` · `financial_services` ·
`government_public_sector` · `healthcare` · `hospitality` · `legal` · `manufacturing` ·
`nonprofit` · `retail_ecommerce` · `technology` · `telecommunications` · `horizontal`

Combination rule: **`horizontal` is mutually exclusive — it must appear alone.** A clear
stated focus → list 1–3 specific verticals. Serves everyone, no stated emphasis, or more
than 3 verticals with equal weight → `["horizontal"]` alone. On the true branch this
field is never empty; `horizontal` is the fallback. Rationale: in the source directory
92% of providers claim financial services and 77% claim healthcare — unweighted vertical
lists are noise; only genuine emphasis carries signal. Near-kin mapping: insurance →
`financial_services`; aviation/shipping/logistics → omit (no transportation value);
media → omit; pharma/life-sciences → `healthcare` only when framed as healthcare.

## 3. Platforms — GUIDED-FREEFORM reference list (NOT locked)

**Third-party** security platforms/tools the company **names as text**. The company's
own branded platform is never a `platforms` entry — it is delivery-model (`own_soc`) and
pure-play (C4) evidence instead. This list never goes stale: a clearly-named third-party
security platform absent from it is emitted lowercase snake_case as-is.
**Never drop a clearly-named security tool. Never infer tools that are not named.**
Logos/images are invisible — only text counts. **Security-relevant platforms only**:
general-IT vendor partnerships (Microsoft Gold/Solutions Partner, Dell, HP, Cisco
networking, VMware, Veeam) are NOT platforms — they feed the pure-play ladder as Class D
counter-evidence instead (03 §3).

Reference names by category (canonical spelling):

- **SIEM / analytics:** `splunk`, `microsoft_sentinel`, `ibm_qradar`, `elastic_security`,
  `google_security_operations`, `exabeam`, `sumo_logic`, `logrhythm`, `devo`,
  `securonix`, `rapid7`
- **EDR / XDR / endpoint:** `microsoft_defender`, `crowdstrike_falcon`, `sentinelone`,
  `sophos`, `carbon_black`, `cybereason`, `trellix`, `trend_micro`, `eset_protect`,
  `bitdefender_gravityzone`, `withsecure`, `cisco_xdr`, `stellar_cyber`, `palo_alto_cortex`
- **Network / firewall:** `fortinet`, `palo_alto_networks`, `check_point`,
  `cisco_firepower`, `juniper_srx`, `sonicwall`, `watchguard`, `stormshield`, `zscaler`
- **Identity:** `microsoft_entra_id`, `okta`, `cyberark`, `sailpoint`, `ping_identity`,
  `delinea`
- **Email:** `proofpoint`, `mimecast`, `abnormal_security`, `barracuda`
- **Vulnerability / exposure:** `tenable`, `qualys`
- **Cloud / other:** `wiz`, `darktrace`, `arctic_wolf`

Alias normalization: "Azure Sentinel" → `microsoft_sentinel`; "Defender for
Business/Endpoint/M365 Defender/Defender XDR" → `microsoft_defender`; "Chronicle" →
`google_security_operations`; "Cortex XDR/XSOAR/XSIAM" → `palo_alto_cortex`; "Entra
ID/Azure AD" → `microsoft_entra_id`; "F-Secure" → `withsecure`; "Falcon" →
`crowdstrike_falcon`. Cross-category tools are emitted once, flat. Generic phrases
("industry-leading tools", "best-in-class platforms") are not tools. This list is
extended by editing this document, never by changing the schema.

## 4. Certifications — LOCKED, 7 values

Certifications the company **holds for its own delivery** — never frameworks it helps
clients meet (that is the `compliance_management` service). The test inverts the service
test: "We hold ISO 27001" earns `iso27001`; "We help you achieve ISO 27001" earns the
service, not the certification.

| Value | Meaning |
| --- | --- |
| `iso27001` | ISO/IEC 27001 certified (own ISMS) |
| `soc2` | SOC 2 (any type) attestation for own service delivery |
| `crest` | CREST-accredited (SOC, pentest, or IR) |
| `cyber_essentials` | UK Cyber Essentials |
| `cyber_essentials_plus` | UK Cyber Essentials Plus |
| `ncsc_assured` | UK NCSC Assured Service Provider |
| `passi` | France ANSSI PASSI qualification (also emit for PDIS/PRIS qualification claims) |

Unmapped certifications (ISO 9001, B-Corp, national quality marks) are omitted.

## 5. Customer size served — LOCKED, 4 values (multi-select)

From explicit statements about who they serve, any language:

| Value | Band | Cue examples |
| --- | --- | --- |
| `startups` | 1–50 | "startups", "TPE", "very small businesses" |
| `smb` | 51–200 | "SMEs/SMBs", "PME", "KMU", "MKB", "Mittelstand", "mid-sized businesses" |
| `mid_market` | 201–1000 | "mid-market", "larger SMEs and small corporates", "ETI" |
| `enterprise` | 1000+ | "enterprises", "large accounts", "FTSE/Fortune clients", "grands comptes", "Großunternehmen", "critical infrastructure operators" |

Empty array when nothing is stated. Client logos alone are invisible (text only).

## 6. Tier — LOCKED, 3 values

`bullseye` (gate-true, pure-play) · `good` (gate-true, non-pure-play) · `disqualify`
(gate-false). Fully derived — see 01 §6 rules 1–3 and 03 §4. Never judged independently.

## 7. Delivery model — LOCKED, 3 values

| Value | Strict evidence required |
| --- | --- |
| `own_soc` | The brand/name must denote the **SOC or platform itself** (a mySOC-style named platform, "our [Name] SOC") **PLUS at least one operational specific**: SOC location(s), analyst tiers/shifts, follow-the-sun, sovereignty claims ("SOC aus Deutschland"). A bare possessive ("notre SOC", "unser SOC") or a **branded offer name alone** (a productized "X-SOC offer" pattern) is NOT sufficient — both stay `unclear` |
| `partner_delivered` | Explicit white-label/partner/resell language: "powered by [vendor]", "in partnership with [SOC provider]", reselling a third-party MDR (Sophos MDR, Microsoft-delivered) |
| `unclear` | Everything else — **the expected default**; a bare "24/7 SOC" claim without specifics stays `unclear` |

## 8. Compliance orientation — LOCKED, 3 values

| Value | Meaning |
| --- | --- |
| `operational` | Security operations lead the positioning; compliance absent or clearly secondary |
| `balanced` | Operations and compliance both advertised substantially (typical full-package larger MSSP — this is fine and normal) |
| `compliance_led` | Mechanical test: the Main Value Proposition / hero is compliance-framed **AND** compliance items outnumber operational-security items in Core Offerings. Otherwise `balanced` when both are substantially advertised. (If **no** delivery-core service exists, the gate already failed as GRC-only — this value never rescues it) |

## 9. Web evidence status — LOCKED, 4 values

| Value | Meaning |
| --- | --- |
| `valid` | Markdown present, substantive, and about this company |
| `mismatched_entity` | Content describes a different company or business (hijacked/parked domain, acquirer's site, redirect to another brand) |
| `blocked_or_empty` | After discarding consent/challenge/navigation boilerplate, no substantive company content remains (single criterion — 03 §1) |
| `missing` | No markdown / scrape failed |

## 10. Confidence — LOCKED, 3 values

`high` · `medium` · `low`. Band definitions and forced downgrades: 03 §6.

## 11. Format-only fields (no registry)

- `client_count_claim`: `""` or digits with optional trailing `+`. Emit the stated number
  of **clients served** ("trusted by 200+ organizations" → `"200+"`; "wir betreuen 85
  Kunden" → `"85"`). Explicit numerals about client count only — vague quantities
  ("hundreds of clients") and non-client counts (users, endpoints, projects, domains
  hosted) → `""`.
- `locations_served`: comma-separated, Title Case, English (`"France, Belgium"`,
  `"United Kingdom"`, `"Europe, Middle East"`, `"DACH"`). **Explicit coverage statements
  only** — service-area sentences, "we serve clients across X", and **multi-office
  lists** ("offices in Paris, Madrid, Milan, Munich" → `"France, Spain, Italy,
  Germany"`), which count as coverage. A single HQ address alone does not, and "never
  copy the HQ column" refers to the HQ *input column* — a multi-location list in
  evidence text is legitimate. Demonym self-labels and leadership claims ("European
  leader in cybersecurity", "Swiss provider") are positioning, **not** coverage — they
  earn nothing. `""` when unstated. Never infer coverage from site language.

## 12. Forbidden enum behaviors

The agent must not invent values, mutate strings, substitute synonyms, pluralize, output
natural-language equivalents, or emit non-ASCII in enum-class fields. Any value outside
the locked registries is invalid output.

## 13. Changelog

| Version | Date | Change | Triggered by |
| --- | --- | --- | --- |
| 1.3.1 | 2026-07-22 | Guardrail-1 carve-out; generic-naming provenance scope + combined-label clause | v1.3 adversarial audit |
| 1.3 | 2026-07-22 | Generic managed-security tag-mapping rule | 108-row batch audit + flexibility alignment |
| 1.2 | 2026-07-22 | Multi-tag rule + provenance floor for services; locations office-list reconcile | Live 10-row Sonnet test + Fable audit |
| 1.1 | 2026-07-22 | own_soc tightened (operational specifics required); platforms = third-party only; compliance_led mechanical test; in-offer IR guardrail; locations demonym exclusion; blocked_or_empty gloss aligned to 03 §1 | Adversarial verification |
| 1.0 | 2026-07-22 | Initial registry from msspproviders.io taxonomy + call-derived fields | Rubric rebuild |
