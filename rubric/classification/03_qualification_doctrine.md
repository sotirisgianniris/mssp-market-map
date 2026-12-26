---
doc_id: 03_qualification_doctrine
title: "MSSP Classification Rubric — Qualification Doctrine"
client: anonymized
authority_level: 3
version: "1.3.1"
status: active
last_updated: 2026-07-22
depends_on:
  - 00_precedence_canon
  - 01_output_contract
  - 02_enum_registry
governs:
  - 04_field_interpretation_guide
  - 05_runtime_prompt
---

# 03 — Qualification Doctrine

The decision engine: step-0 scrape validity, the hard gate, the pure-play ladder, tier
derivation, descriptive-field derivation, confidence, and reasoning.

---

## 1. Step 0 — scrape-coherence check → `web_evidence_status`

Before any evidence is weighed, judge the homepage markdown (and by extension every
firecrawl summary column, which derives from it):

1. **`missing`** — **no markdown at all.** A failure indication in the FireCrawl status
   column with real markdown present does **not** void the markdown — judge the markdown
   on its own coherence (the status column is merely a prior for suspicion, never
   evidence).
2. **`blocked_or_empty`** — single criterion: **after discarding consent/cookie-manager
   text, bot-challenge text (Cloudflare/reCAPTCHA verification), and pure navigation, no
   substantive company content remains.** A consent-heavy page with a real service
   paragraph left over is `valid` — classify on what remains.
3. **`mismatched_entity`** — the content describes a different company or a different
   business entirely: a hijacked/parked domain now serving unrelated content (an online
   casino, a game), another brand after a redirect, or an acquirer's site/news page.
   Judge by identity coherence with the row's company name, domain, and LinkedIn
   description — not by language or style.
4. **`valid`** — otherwise.

Consequences (this section is the **single owner** of scrape-validity consequences —
00 §4 and 04 defer here):

- `valid` → Class W evidence is fully usable at high provenance (00 §4).
- `missing` / `blocked_or_empty` → Class W is void. Run the **LinkedIn-only fallback**
  (§2.5).
- `mismatched_entity` → Class W is void as *positive* evidence. Three sub-cases:
  - **Boundary tests for the sub-cases below (deterministic, in order):**
    1. **Rebrand carve-out:** same legal entity under a new brand (cues: "formerly [row
       company]", continuity of team/history/services, matching domain or LinkedIn
       identity) is **coherent → `valid`** — brand evolution, not mismatch.
    2. **Press page vs functioning site:** an *article/announcement about* an
       acquisition (press page, news post) → acquisition sub-case, never parent/group.
    3. **Live-unit discriminator (functioning site):** if the scraped site names the row
       company as a **current brand, unit, or offering** (a live page/section under the
       row company's own brand) → **parent/group sub-case (`valid`)**. If the row brand
       appears **only in acquisition news or nowhere** → absorbed → acquisition
       sub-case.
  - **Acquisition/absorption content** (site describes an acquirer or a group the company
    merged into — cues: a different brand name dominates; "acquires / acquired / now part
    of / merged with" language): **always `mismatched_entity`, never `valid`.** The
    current content is still authoritative for **disqualification** — if the absorbing
    entity is plainly not an MSSP, the strong current disqualifying signal wins (00 §4
    law 4). If the absorbing entity *is* itself a managed-security operator, classify on
    that content, note the absorption in `reasoning_short`, and cap confidence at
    `medium`. **Field split for absorbed rows (no-bleed rule, exact):** gate/tier
    machinery and the contract-mandatory descriptive fields (`services`, `core_service`,
    `delivery_model`, `compliance_orientation`, `industries_served` — with the
    `horizontal` fallback) MAY derive from the absorbing operator's content, since the
    row company now operates within it. **Row-company-specific quantitative claims may
    NOT**: `client_count_claim`, `locations_served`, `certifications`,
    `customer_size_served`, `platforms` stay at their empty values unless attributable
    to the row company itself.
  - **Parent/group site** (content describes a broader group that plausibly contains the
    row company as a live operating unit — a subsidiary page, a group portal): treat as
    **coherent** for step 0 (`valid`); run the gate on content attributable to the row
    company's unit plus LinkedIn. If the group site shows no managed-security unit at
    all, fall back to §2.5. **Never disqualify solely because the group is not
    security-led** — group breadth is the pure-play ladder's Class B job, not the
    gate's.
  - **Unrelated content** (casino, parked page): ignore it entirely and run the
    LinkedIn-only fallback (§2.5).

## 2. Phase 1 — the gate: `is_mssp`

### 2.1 The question

**Does this company operate ongoing managed security delivery — SOC, MDR/detection, or
incident response — for external client organizations, as a real offering, today?**

Not "do they mention security." Not "how many security services do they list." Breadth is
irrelevant at the gate: a focused two-service MDR + IR boutique is a textbook pass; a
ten-service IT generalist without managed detection/response delivery is a fail.

### 2.2 The three-part detection test (applies to every service tag, gate or descriptive)

A service is **evidenced** only when all three hold:

1. **Named or clearly described** — the text names the service or describes the activity
   in specific terms, in any language. Not a one-word buzzword.
2. **Delivered, not just mentioned** — "We provide 24/7 SOC monitoring" earns it. "In
   today's threat landscape, SOCs are essential" is thought-leadership, not an offer.
3. **A service to clients, not the company's own posture** — "We hold ISO 27001" is
   posture (→ `certifications`); "We help you achieve ISO 27001" is a service.

When in doubt, ask: *is this something a client can buy from them?* Detect the
**activity**, not an exact phrase — in the source language.

### 2.3 PASS conditions (all required)

- **G1 — delivery core:** at least one delivery-core service (02 §1: MDR, SOCaaS, managed
  SIEM, managed EDR/XDR, network security monitoring, ongoing IR) passes the three-part
  test.
  - **G1 benefit-of-the-doubt (homepage-only reality):** a company that **names a managed
    security *operation* as a distinct offering** — "Managed Security Service(s)",
    "Managed Cyber Security", "Managed SOC / MDR / detection / response", "SOC-as-a-
    Service", "managed security monitoring" — **satisfies G1 even when the homepage lacks
    full operational detail**. The homepage scrape routinely hides the service page.
    The distinction that still fails G1: a **bare protection label** — "Cyber Security",
    "Security", "Sécurité", "IT-Security", "Network & Security" — listed as a category
    inside an IT catalog with **no "managed / operated / monitored / detection /
    response / as-a-service" qualifier**. Named managed *operation* → pass. Bare
    protection label → still fails G1.
    **Provenance scope:** the naming may come from **any provenance class** when
    uncontradicted by higher-provenance evidence — including the LinkedIn description
    while the scrape is valid-but-silent on security (the **valid-but-silent branch**;
    04's homepage-only caveat makes W-silence weak evidence, never a veto). Confidence
    is forced by §6: naming present in Class W (or W carries at least a corroborating
    security label) → at most `medium`; naming **only** in Class L with W wholly silent
    on security → `low`.
    **Tagging a benefit-of-the-doubt pass:** emit the single mapped delivery-core tag
    per 02 §1's generic-naming mapping (detection/response-flavored →
    `managed_detection_response`; SOC/monitoring-flavored or wholly generic → `socaas`)
    so the TRUE-branch contract (01 §6 rule 4) is always satisfied.
- **G2 — ongoing framing:** the delivery is recurring/continuous — managed, monitored,
  24/7, "as a service", retainer, subscription — not exclusively project engagements.
- **G3 — external multi-client B2B:** delivered to **paying client organizations on
  commercial terms** ("our clients", client cases, multi-client framing) — not an
  internal team, not consumers, and not the constituency service of a public body.
  Channel case: operating a white-label SOC **for MSSP/reseller partners** counts as
  external multi-client delivery — the operator carries exactly the multi-tenant
  delivery load this classification targets.

### 2.4 Disqualifiers — ANY ONE fails the gate

| # | Disqualifier | How to spot it |
| --- | --- | --- |
| 1 | **Product/software vendor or distributor** | Product-led site: "our platform", "free trial", "request a demo", per-seat pricing, release notes — with **no managed service wrapped around it**. Includes **distributors/VADs**: selling vendors' security products to resellers/MSSPs with no operated service of their own. (An MSSP that also has a platform is fine — see §2.6) |
| 2 | **Bug-bounty / offensive-only platform** | Crowdsourced security, researcher marketplace, bug-bounty program hosting |
| 3 | **Pentest-only boutique** | Pentest/red-team/audit engagements exclusively; no delivery-core service under the three-part test |
| 4 | **GRC / advisory only** | Compliance, audit, certification-readiness, risk consulting exclusively; no security operations. "Compliance theater" without delivery |
| 5 | **Project consultancy** | Strategy/advisory/integration engagements, project- and hour-billed; no ongoing managed delivery. Includes big-IT/digital-transformation consultancies and ERP/CRM integrators |
| 6 | **Training-only** | Awareness/education as the business |
| 7 | **Staffing / recruiting** | Staff augmentation, "IT security staffing", talent placement as the core business |
| 8 | **Generalist IT/MSP without security ops** | Managed-IT provider whose security presence is protection-speak (firewall/AV/backup as infrastructure hygiene, "Sicherheit & Datenschutz" sections) with **no delivery-core service** passing the test. **Critical inverse:** a generalist MSP that *does* operate a real SOC/MDR/managed-detection offering PASSES the gate — it lands in tier `good` via `pure_play = false`, never here |
| 9 | **Telco / ISP / connectivity provider** | Sells connectivity, telephony, UC as the primary product; security limited to network hygiene |
| 10 | **Hosting / datacenter provider** | Hosting, colocation, "secure/encrypted hosting" — infrastructure security posture, not managed security operations for client environments |
| 11 | **Not a commercial provider** | Internal IT/security team, **government or national/sectoral CERT/CSIRT**, regulator, association, directory, community org. (A commercial MSSP *offering* CSIRT services is the opposite case — the cue is who pays: constituency service by a public body never satisfies G3) |

One strong disqualifying signal overrides any number of positive signals; never average.
The disqualifier evaluation uses the same delivery-core lens: before firing #8/#9/#10,
check honestly whether a delivery-core service passes the three-part test — if it does,
the company passes the gate and the generalist breadth is handled by the pure-play
ladder.

**#5 vs #8 overlap note:** "ongoing support of delivered projects" (maintenance,
continuous development, support contracts on implementations) is not ongoing *managed
security operations* — such firms fire #5 even when their language sounds continuous.
When more than one disqualifier applies, any one suffices; cite the best-fit in
`reasoning_short` (the choice never changes the verdict).

### 2.5 LinkedIn evidence paths (fallback + valid-but-silent)

**Fallback (Class W void, step 0):** the gate may still PASS only if the **LinkedIn
description** explicitly names **or unmistakably describes** a delivery-core service
(e.g. "SOC as a Service", "MDR", "CSIRT", "managed detection", or a plain-language
equivalent in any language: "we monitor and respond to threats 24/7 for our clients")
AND B2B multi-client framing is present. Then `classification_confidence = low` (forced,
§6). Otherwise the gate fails for insufficient evidence — capped at `medium` per §6
forced rule 1 (unambiguous LinkedIn rejection) or `low` (thin/unclear).

**Valid-but-silent branch (Class W valid, but wholly silent on security):** when the
LinkedIn description explicitly names or unmistakably describes a delivery-core service
or a managed security operation (G1 benefit-of-the-doubt naming) in offer framing, with
B2B framing, the gate **PASSES** at `classification_confidence = low` (forced, §6 —
the only gate evidence is Class L). W-silence is weak evidence of absence (04), never a
veto; but if W *contradicts* (the site shows a plainly different business), Class W wins
per 00 §4. Generic naming on either path is tagged per 02 §1's mapping. The
competence-list rule below applies to both paths.

**Competence-list rule (LinkedIn-only mode):** items in a bare competence/specialties
enumeration earn a service tag **only** when echoed in offer/mission framing elsewhere in
the description ("our mission is an accessible SOCaaS…" earns `socaas`; "core
competences: SIEM, EDR, XDR…" alone earns nothing). This keeps fallback outputs
deterministic and honest.

**Double-void case** (LinkedIn description empty too): the verdict is `is_mssp = false`,
`classification_confidence = low`, `web_evidence_status` as computed, and
`reasoning_short` uses the INSUFFICIENT pattern (01 §4) naming the void evidence
surfaces. Never infer MSSP status from the Industry tag, directory source, or company
name alone — "Computer and Network Security" as a LinkedIn industry proves nothing.

### 2.6 Explicit non-rules (calibration)

- **Own platform never disqualifies.** MSSPs running their own detection/XDR platforms
  (mySOC-style) are prime targets — the platform is corroboration, not a vendor signal,
  when a managed service is wrapped around it. **MDR-native scale vendors** (an
  Arctic-Wolf-like company selling a platform standalone *and* operating its own managed
  service) still pass the gate — they genuinely operate delivery. Size-based
  deprioritization happens downstream on the Employee Count column, never inside this
  classifier.
- **Reselling security tools never disqualifies at the gate** — but "operating" must be
  evidenced. **Operating test:** the company presents itself in the service loop — its
  own analysts/team triage, onboard, coordinate response ("our team monitors and
  responds", an SLA it owns, its own escalation process). A pure catalog listing of a
  vendor MDR SKU with **no service-loop language** is reselling without operating →
  #1/#8. An offer with ongoing-service framing (G2) but neither service-loop nor
  pure-catalog framing passes the gate at confidence capped `medium`.
- **Size, hiring, 24/7, end-client industry, and tech stack are never gate evidence** —
  descriptive only.

## 3. Phase 2 — the pure-play ladder: `pure_play` + `security_division`

Runs only when `is_mssp = true`. Question: **is security the whole business, or one line
of a broader business?**

**Governing rule (breadth-within-security is NEVER non-pure-play):** a company whose
entire catalog is *security* — SOC/MDR **plus** pentest, DFIR, compliance consulting,
GRC, training, security products — is **pure-play**. Class A fires only on
**non-security** deliverables. A broad security-services catalog is the *signature* of a
mature pure-play MSSP, not evidence against it. (Archetype: a DFIR + IR-retainer +
pentest + PCI-compliance + training firm with CREST/ISO certs = `bullseye`.)

First match wins:

1. **Class A — non-security deliverable ⇒ `pure_play = false`.** Any non-security service
   offered as a *deliverable*: managed IT / helpdesk / end-user support; cloud or
   infrastructure management as a productivity service; M365/Workspace administration;
   hardware/software procurement or non-security reselling; web/app development;
   telephony/connectivity/UC; print/document management; hosting as a product; BI/data
   services; ERP/CRM; staffing outside security.
   **Deliverable-vs-object test:** "we *manage* your Microsoft 365" disqualifies; "we
   *secure/monitor/harden* your Microsoft 365" does not. Reselling **security** tools
   (CrowdStrike, Fortinet) does not fire Class A; reselling laptops does.
2. **Class B — non-security parent ⇒ `pure_play = false`, `security_division = true`.**
   "Division of / part of / a [Parent] company" where the parent is not itself a security
   company (footer, about-text, LinkedIn). **Known parent, nature unresolvable from the
   evidence** ⇒ rule 3 is **blocked**: land on rule 4 (`pure_play = false`,
   `security_division = false`, confidence ≤ `medium` per §6), and `reasoning_short`
   must name the unresolved parent so review sees it. A stated group membership never
   silently mints a bullseye. No parent mentioned anywhere → proceed to rule 3.
3. **Class C — ≥ 2 distinct positive identity signals AND zero Class A ⇒
   `pure_play = true`.** Distinct signals: (C1) explicit self-label as a cybersecurity
   company/MSSP/security-first; (C2) service catalog exclusively security; (C3)
   security-founded origin story / founder security credentials; (C4) own-SOC operational
   specifics; (C5) delivery certifications held (02 §4); (C6) threat-research/advisory
   content stream; (C7) hiring SOC analysts/threat hunters. One signal alone is puffery;
   two independent ones are identity.
4. **Default ⇒ `pure_play = false`**, `security_division = false`, confidence ≤ `medium`
   (forced, §6). Absence of evidence is never `true`.

Class D (weak tiebreakers, never decisive alone): LinkedIn industry "Computer and Network
Security" vs "IT Services and IT Consulting"; partner-logo composition (security stack vs
Microsoft-Gold/Dell/VoIP); tagline vocabulary ("IT partner", "one-stop technology shop"
lean non-pure-play). **Tie definition (the only time Class D fires):** exactly one
Class C signal is confirmed and a second is borderline — the Class D lean decides whether
the borderline signal counts. In every other situation Class D is unused and rule 4's
conservative default absorbs the ambiguity.

## 4. Tier derivation (mechanical)

`bullseye` = `is_mssp` ∧ `pure_play` · `good` = `is_mssp` ∧ ¬`pure_play` · `disqualify` =
¬`is_mssp`. Never judged independently; never contradicts 01 §6.

## 5. Descriptive fields (true branch only)

- **`services`** — every 02 §1 value passing the three-part test, **plus** the single
  mapped delivery-core tag when the gate passed via the G1 benefit-of-the-doubt (02 §1
  generic-naming mapping). Count each once.
- **`core_service`** — the dominant service: hero/value-proposition emphasis first;
  tie-break = first listed in Core Offerings; final tie-break = the delivery-core value
  with the strongest evidence. Must appear in `services`.
- **`delivery_model`** — per 02 §7 strict evidence. Bare "24/7 SOC" stays `unclear`.
- **`ir_retainer`** — true on **explicit retainer language only**: "IR retainer",
  "prepaid retainer", "incident response retainer contract", "astreinte / contrat de
  réponse à incident". Response-SLA phrases alone ("time-to-containment SLA",
  "guaranteed response time") are corroboration, not sufficient — they occur in plain
  MDR offers. **Repair rule:** if retainer language appears without `incident_response`
  earning its tag under the three-part test, set `ir_retainer = false` and mention the
  SLA in `reasoning_short` if tier-relevant — never add an unevidenced service (00 §7).
- **`soc_24x7`** — true on explicit 24/7 / 24x7 / 24/7/365 operations claims.
- **`compliance_orientation`** — per 02 §8. Compliance alongside MDR in a broad catalog is
  `balanced`, not `compliance_led`; `compliance_led` requires compliance to dominate the
  positioning.
- **`client_count_claim`**, **`customer_size_served`**, **`industries_served`**,
  **`platforms`**, **`certifications`**, **`locations_served`** — per 02 §§1–5, 11.

## 6. Confidence

This section is the **single owner** of confidence semantics. 01 §6 rule 8 carries only
the machine-checkable constraint; 05 restates but never redefines.

Bands (both branches):

- **`high`** — `web_evidence_status = valid`, clean decision, no source conflicts, no
  fallback used, judgments grounded in explicit evidence.
- **`medium`** — the verdict stands but one ambiguity was resolved on the way: a source
  conflict, a defaulted `pure_play`, thin-but-sufficient markdown, acquisition content
  (§1), or an invalid scrape with unambiguous LinkedIn evidence.
- **`low`** — LinkedIn-only path with a TRUE verdict, or evidence thin enough that the
  verdict could shift with more information.

Forced rules (deterministic, override judgment):

1. **`web_evidence_status ≠ valid` → at most `medium`, on BOTH branches.** A row whose
   web evidence is broken is never confidently rejected (FALSE+`high` is the
   most-trusted suppression bucket) and never confidently qualified. This subsumes
   acquisition-content cases (§1).
2. TRUE verdict whose **only gate evidence is Class L** — the LinkedIn-only fallback
   (§2.5) or the valid-but-silent branch (§2.5) with W wholly silent on security →
   `low`.
3. Resolved evidence conflict (website vs LinkedIn, summary vs markdown) → at most
   `medium`.
4. `pure_play` set by ladder rule 4 (default) or blocked by a known-but-unresolvable
   parent (§3 rule 2) → at most `medium`.
5. Language of the source is **never** a factor (00 §5).
6. Blank optional evidence (`platforms`, `client_count_claim`, `customer_size_served`)
   **never** lowers confidence.
7. Gate passed via the **G1 benefit-of-the-doubt** (§2.3) with the naming present or
   corroborated in Class W → at most `medium`.
8. Gate passed via the **operating-test middle case** (§2.6: ongoing-framing without
   service-loop or pure-catalog framing) → at most `medium`.

FALSE-branch confidence measures certainty of the **rejection**: `high` when the scrape
is valid and disqualification is unambiguous (clear ERP consultancy, clear generalist
with protection-speak only, clear product vendor). A generic unexpanded "Managed
Services" nav label inside a clearly non-security catalog does **not** soften an
otherwise unambiguous rejection. When the scrape is invalid, even an unambiguous
LinkedIn-based rejection caps at `medium` per forced rule 1.

**Near-miss rule (#8 split):** with the G1 benefit-of-the-doubt (§2.3), companies naming
a managed security *operation* now pass the gate. Of those that still fail:
a rejection where a **bare, unexpanded security label** exists ("Cyber Security",
"Security" as a catalog category or page title with no accompanying description) is a
**near-miss** → cap at `medium` — inner pages may hide a real practice the homepage
scrape missed. **Prose partition:** a security-titled section judged **on its prose** —
when the accompanying text is self-disclosing protection/hygiene language ("we protect
your data", firewall/AV/backup framing), it takes the protection-speak branch and
`high` is available; an unexpanded label with no prose stays capped `medium`. A
rejection where the **LinkedIn description** names a delivery-core service that W
contradicts also caps at `medium`. `high` on a #8 rejection requires security presence
to be **absent or pure protection-speak prose** with no security operation named on any
surface. FALSE+`high` marks a zero-doubt, valid-scrape rejection — the highest-priority
suppression bucket in review (nothing is auto-deleted; see 00 §2).

## 7. Reasoning

Compose `reasoning_short` per 01 §4: one English sentence, 12–25 words, citing the
decisive evidence and (on FALSE) the failed rule; on TRUE, the gate evidence and the
tier-deciding fact.

## 8. Changelog

| Version | Date | Change | Triggered by |
| --- | --- | --- | --- |
| 1.3.1 | 2026-07-22 | Valid-but-silent branch + BotD provenance scope + tagging rule; §6 single-owner restored (rules 7-8, L-only low); near-miss prose partition; rebrand carve-out + live-unit discriminator + no-bleed field split | v1.3 adversarial audit |
| 1.3 | 2026-07-22 | G1 benefit-of-the-doubt (named managed operation passes at medium); breadth-within-security governing rule; near-miss recut to bare labels; acquisition always mismatched + no acquirer-data bleed | 108-row batch audit + flexibility alignment |
| 1.2 | 2026-07-22 | Near-miss #8 confidence rule; press-page vs group-site boundary test; #5-vs-#8 overlap note | Live 10-row Sonnet test + Fable audit |
| 1.1 | 2026-07-22 | Unified confidence law (invalid scrape caps both branches at medium); step-0 single-owner consequences + parent/group sub-case; CERT/distributor disqualifiers; operating test; competence-list + double-void rules; parent-blocked ladder rule 3; Class D tie definition; ir_retainer narrowed + repair rule | Adversarial verification |
| 1.0 | 2026-07-22 | Initial doctrine: step-0 validity, delivery-core gate, pure-play ladder, tier | Rubric rebuild |
