---
doc_id: persona_doctrine
title: "Persona / Buying-Committee Rubric — Doctrine"
client: anonymized
authority_level: 0
version: "1.3"
status: active
last_updated: 2026-07-24
governs:
  - 01_output_contract
  - 02_runtime_prompt
---

# 00 — Persona Doctrine

The decision engine for classifying a company's job-title roster into a buying
committee. One classification call **per company** over the **full roster** — the logic
is relative, so the model must see everything at once.

Authority order: this doctrine owns every decision rule; `01_output_contract` owns what
may be emitted (and wins on output legality); `02_runtime_prompt` executes and defines
nothing. Rules live here once — the prompt only compresses and cites.

---

## 1. Laws

1. **Relative, not absolute.** The committee is defined by (a) company size, (b) what
   titles actually exist, and (c) optional company-rubric context (§7). Ideal-world
   logic says who *should* hold each role; available-world logic says who *can*. When
   the ideal holder is absent, the role falls **down** the ladder to the best available
   title — never sideways to routers.
2. **Language-agnostic.** Titles come in any language (RSSI = CISO; Leiter
   IT-Sicherheit = head of IT security; Geschäftsführer = MD; DSI = IT director;
   responsabile sicurezza = security lead). Judge the **function**, never the English
   string. Language never affects any verdict.
3. **Determinism.** Identical inputs → identical output. Tie-breaks are defined (§8);
   no judgment call is left owner-less.
4. **Classify, don't infer people.** Never assign a role to a title because the role is
   vacant elsewhere; never invent titles; duplicated titles share one verdict.
5. **When in doubt between `end_user` and cut** for a security-adjacent title → keep as
   `end_user`. Cheap to filter later; expensive to lose.

## 2. The ideal ladder (client-specific, best entry point first)

| Level | Titles (function-match, any language) | Why |
| --- | --- | --- |
| L1 | SOC Manager · Head of SOC · SecOps Manager · Head of Security Operations | Runs the operation daily; feels the pain; natural champion and entry point. (Service Delivery Manager is NOT L1 — it is a borderline class, §5b) |
| L2 | Head of Incident Response · IR Manager · DFIR Lead · Head of MDR · Cyber Resilience Manager | Practically the same role as L1 for this product |
| L3 | CISO · CSO · RSSI · Head of Cybersecurity · Security Director | Budget owner when L1/L2 exist; hands-on champion AND buyer when alone ("a lone CISO means a small team") |
| L4 | CTO · Technical Director · Head of IT (security-adjacent = leads infrastructure including security responsibility where no dedicated security org exists) · Security Architect | Technical evaluator; owns tooling where no security org exists. Generic Head of IT is demoted from L4 **only** under tier=good (§7); at 500+ only security-scoped L4 counts (§3) |
| L5 | Founder · CEO · Managing Director · Owner · COO · General Manager | Economic buyer at small companies; at boutiques also the operator |
| L6 | SOC/IR Analysts · Security Engineers · Threat Hunters · Detection Engineers | End users; kept, never priority *targets* (always ranked last per P6) |
| L7 | CFO · Head of Finance · Procurement · Purchasing | Finance gate; kept, low priority (P6 ranks L7 above L6) |

## 3. Size bands

| Employees | Rule |
| --- | --- |
| 1–20 | Founder/MD is economic buyer AND likely end user; L5 is **first-class**, not fallback. Any senior technical title is hands-on |
| 21–100 | L1–L3 own the decision; L5 still signs — keep as economic buyer, priority below the security leaders |
| 101–500 | L1–L3 hierarchy is the committee. Keep L5 **only if no L1–L4 exists** (fallback); otherwise cut generic executives |
| 500+ | Only the security organization matters. **L4 counts only when security-scoped** (Security Architect · security-scoped CTO/CIO · IT leadership explicitly owning security) — generic or account-scoped CTO/CIO are cut with the generic C-suite. Cut generic C-suite even if senior — **unless** the roster contains no L1–L4 at all, then keep the single most relevant executive (a security-less CTO counts here as the P3-style fallback), low priority, and say so in the reasoning |
| blank/0/unknown | **Size-missing rule:** apply presence rules on the roster alone; skip every size-conditioned cut (treat L5 as keepable economic buyer, `within_icp`); `roster_confidence` capped at `medium` (§7b) |

## 4. Presence rules (apply after the size band; first match per rule set)

**Domain:** presence tests (P1–P4) run over **kept, ladder-classified titles only** —
§5-cut titles and §5b borderline-class `end_user` keeps (SDM/consultant/vCISO) never
establish level presence. **The champion always takes priority 1; P6 orders the
remaining kept titles.**

- **P1.** L1/L2 exists → it takes `is_champion=true` and priority 1; any L3 becomes
  `economic_buyer`.
- **P2.** L3 exists, no L1/L2 → the CISO-equivalent is `economic_buyer` AND
  `is_champion=true`, priority 1.
- **P3.** No L1–L3, L4 exists → the CTO-equivalent is `technical_evaluator` and
  `is_champion=true`, priority 1; an L5 (if present and kept per §3) is
  `economic_buyer`.
- **P4.** Only L5 exists → the most senior L5 is `economic_buyer` and
  `is_champion=true`, priority 1 (the lone-COO rule).
- **P4b.** Only L6/L7/borderline titles kept → **no champion**: emit
  `champion_absent = true`, zero champion flags, state it in the top-priority title's
  reasoning, and cap `roster_confidence` at `medium`.
- **P5.** Fallback goes down the ladder only — never to cut categories (§5).
- **P6.** Priorities rank 1..N across kept titles, dense, no ties:
  L1/L2 > L3 > L4 > L5 > L7 > L6; within a level, by first appearance in the input
  array (§8).

## 5. Always cut (keep=false), regardless of roster

Commercial routers (Account/Sales/BD/CS/Partnerships/Marketing/Comms; Service Delivery
Manager only per the §5b trigger) · account-scoped technical roles serving one client
account (Account CTO, Account Chief Technology Officer) · non-buying functions (HR, Recruiting, Legal,
Office/Admin, Facilities, generic IT Support/Helpdesk, non-security Engineering,
non-security Consultants, Interns/Trainees) · board members, investors, advisors ·
generic C-suite at 500+ when a security org exists (§3). Cut = `keep=false`,
`committee_role=""`, `icp_match=""`, `is_champion=false`, `outreach_priority=0`.

## 5b. Borderline classes (recall-leaning — operator decision 2026-07-24)

These rosters belong to **already-qualified security companies**; a wrongly kept person
costs one wasted touch, a wrongly cut person loses the entry point. When ambiguous →
keep. Specifically:

- **Service Delivery Manager (at an MSSP):** delivery is the *product* — default
  **keep as `end_user`**. Cut **only when the SDM title string itself** contains
  Client / Commercial / Account / Sales; roster composition alone never cuts. Never
  champion-eligible.
- **Class-before-ladder (anti-dodge law):** when Client / Commercial / Account / Sales
  *modifies the title's single core function* ("Director, Client Security Management,
  Cyber Services" — one client-scoped delivery function), the title IS this SDM class
  and the trigger cuts it — senior wording (Director / Head of / VP) never promotes it
  to L3. When the commercial term is one component of a genuine multi-function hybrid
  ("VP, Client Success **and** Cyber Operations"), the hybrid rule applies to the
  non-commercial components instead.
- **Service Owner titles (ITIL-style, at an MSP/MSSP):** security-scoped ("Service
  Owner – Security Services", "Service Owner, Cyber Security") → **keep as
  `end_user`**, never champion, L6 slot — same treatment as SDM. Generic-IT-scoped
  ("Service Owner – Backup / Workplace / Cloud") → **cut** as non-security IT.
- **Security Consultant / Cyber Security Consultant (at a security company):**
  practitioner — **keep as `end_user`**.
- **vCISO on the roster:** a person delivering vCISO services to clients —
  **keep as `end_user`**; never champion-eligible (client-facing service role, not the
  internal advocate).
- **Hybrid titles** ("CTO & Co-Founder", "CEO / Head of Security"): classify at the
  **highest ladder level among the components** (CTO&Founder → L4 role
  `technical_evaluator`; CEO/HoS → L3 treatment); note the hybrid in the reasoning.
- **Advisory / board / NED suffixes** ("CISO (Advisory)", "Board Member", "Non-Exec"):
  **cut** — recall-leaning rescues ambiguous *operational* people, never
  non-operational ones.
- **Champion eligibility, enumerated:** SDM / Security-Consultant / vCISO keeps and
  L6/L7 titles are **never** the champion. **Hybrid titles ARE champion-eligible at
  their classified ladder level** (a lone "CTO & Co-Founder" is the champion per P3).
  Champion-eligible set = kept L1–L5 ladder titles, including hybrids classified into
  them.
- **icp_match and priority for borderline keeps:** SDM/consultant/vCISO keeps take
  `within_icp` and rank in the **L6 slot** of the P6 order.

## 6. Committee roles, champion, and ICP match

**Roles (exactly one per kept title):** `economic_buyer` (signs the budget) ·
`technical_evaluator` (stack fit; L4, security architects) · `end_user` (runs the daily
IR/SOC workflows; L1/L2 leaders AND L6) · `finance_procurement` (L7).

**Champion is a boolean overlay, not a fifth role** — exactly **one** champion per
company whenever **at least one champion-eligible title (kept L1–L5, §5b enumeration)**
is kept: the person best positioned to advocate internally (L1/L2 leader by default;
per P2–P4 the CISO, CTO, or founder). When kept titles exist but none is
champion-eligible (only L6/L7/borderline — rule P4b): zero champions and
`champion_absent = true`. L1/L2 leaders carry `end_user` + the champion flag
deliberately — that combination is how this product is bought.

**`icp_match` (per kept title; `""` when cut):**
- `within_icp` — a designed committee member for this size band ("how it should be"):
  L1–L4 always; L5 at 1–100 (the bands designate the founder/MD a member there);
  L6 and L7 always.
- `fallback_icp` — kept only because the roster is thin ("what we have"): any L5 kept
  at 101+ via P3/P4 or the 500+ exception, or any title promoted into a role solely
  because its ideal holder is absent. The lone COO at a 120-person firm is canonical.

## 7. Company-rubric context (OPTIONAL inputs)

When the company classifier's outputs are supplied, they modulate; when blank, §2–§6
operate on size + roster alone. Defined modulations — nothing else:

- **`tier = bullseye` (pure-play MSSP): advisory only** — changes NO keep/role/
  champion/priority mechanics (P1–P6 stand unchanged); it may inform `reasoning_short`
  framing only.
- **`tier = good` (broader business):** (a) generic Head of IT is **demoted from L4
  and cut** as non-security IT leadership (security-scoped IT leadership keeps L4);
  (b) at 21–100, keep L5 only if no L1–L4 exists (one band earlier than baseline);
  at 101+, cut generic execs whenever any L1–L3 exists — the no-L1–L4 fallback of §3
  still applies. **A §7 demotion re-runs the §4 presence rules on the post-demotion
  ladder** (e.g. L4 denied + L5 present → P4 path).
- **`core_service` supplied — champion scope map (within L1/L2 only):**
  `incident_response` → IR/DFIR/MDR-scoped titles outrank; `socaas` /
  `managed_detection_response` / `siem_management` / `network_security_monitoring` /
  `endpoint_detection_response` / `extended_detection_response` → SOC/SecOps-scoped
  titles outrank; any other value → no effect.
- **`security_division`:** DORMANT — defined intent (treat the division as the company;
  group C-suite cut regardless of size) but no runtime input exists yet; do not apply
  until an input field is wired.
- **`tier = disqualify` must never reach this classifier** (pipeline precondition:
  persona classification runs only on `tier ∈ {bullseye, good}` rows). If seen anyway,
  treat tier as absent and note it in the top-priority reasoning.

## 7b. Roster confidence (per company)

One `roster_confidence` value per company — how solid the committee read is:

**Ambiguity tally** — a kept title counts as *ambiguous* only when its **function
required judgment**: unresolvable hybrids, SDM-type titles whose flavor was uncertain,
titles matching no ladder level cleanly. Clean §5b keeps (a plainly-worded consultant/
vCISO/SDM) and compound founder titles ("Co-Founder & CEO") are **defined**
classifications and do NOT count as ambiguous.

- **`high`** — clean reads throughout: employee count present, no fallbacks, zero
  ambiguous parses among the kept.
- **`medium`** — one weakness: any `fallback_icp`, employee count missing,
  `champion_absent = true`, or ambiguous parses ≤ half of the kept set.
- **`low`** — ambiguous parses > half of the kept set, **or** the roster contains only
  1–2 kept titles none of which maps to L1–L5.

**All-cut rosters:** confidence rates the *cut* verdicts — `high` when every cut is a
clean §5 match, `low` when cuts rest on ambiguous parses. **Empty rosters are a wiring
error** — never call the classifier with an empty title array.

Forced caps (deterministic): any `fallback_icp` → at most `medium`; size-missing rule
applied → at most `medium`; `champion_absent = true` → at most `medium`. Confidence
measures **evidence quality of the roster read**, never attractiveness — a `low`
company may still be a great account (thin data).

## 8. Tie-breaks (determinism)

Same ladder level, same rule → rank by **first appearance in the input array**.
Champion ties at any level → the more senior wording — **C-level/Chief/President
(CISO/CSO/RSSI) > EVP/SVP > VP > Head of / Director > Manager > Lead** — then first
appearance. Seniority within L5: Founder/CEO > MD/Owner > COO > GM.

## 9. Changelog

| Version | Date | Change | Triggered by |
| --- | --- | --- | --- |
| 1.3 | 2026-07-24 | Live-test patches: 500+ L4 security-scoped rule, class-before-ladder SDM anti-dodge, Service Owner family named, account-scoped technical cut, §8 scale adds EVP/SVP/VP | Live-roster test (15 companies / 274 titles, Sonnet) |
| 1.2 | 2026-07-24 | Audit fixes: champion_absent state (P4b) + eligibility enumeration (hybrids eligible), presence-rule domain, title-anchored SDM trigger, borderline icp/priority slot, §7 rewritten (bullseye advisory, good landing + re-run, core_service map, division dormant, disqualify precondition), §7b tally/boundary/all-cut, §8 scale extended | Deep-pass adversarial audit (3 agents) |
| 1.1 | 2026-07-24 | Recall-leaning borderline classes (§5b), size-missing rule, per-company roster_confidence (§7b) | Deep-pass alignment (operator decisions) |
| 1.0 | 2026-07-24 | Initial doctrine; supersedes the single-file prompt (v0.2), adds optional company-rubric context + tie-breaks | Rubric upgrade decision |
