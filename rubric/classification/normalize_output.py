#!/usr/bin/env python3
"""Normalize + validate a Clay MSSP-classification export.

Solves two drift problems:
  1. COLUMN-NAME drift — Clay may title the same field "Use AI Is Mssp",
     "Is Mssp", "use_ai_soc_24x7", etc. This maps any variant back to the
     canonical 19 snake_case field names, and HARD-ERRORS on ambiguous
     collisions (two export columns mapping to one canonical field).
  2. VALUE drift — every assembled row is validated against the FULL guard
     schema from 06_json_schema.md (real Draft-7 validation, including the
     cross-field conditionals), plus the code-enforced rules the schema
     cannot express: core_service ∈ services, ir_retainer ⇒ incident_response,
     and canonical array ordering per 01 §7.

Output: a clean CSV with exactly the canonical columns + `_valid` + `_errors`.
Reports canonical fields missing from the export entirely.

Usage:
  python3 normalize_output.py export.csv                 # -> export.normalized.csv
  python3 normalize_output.py export.csv -o clean.csv
Requires: pip install jsonschema
"""
import argparse
import csv
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
csv.field_size_limit(10**8)

CANONICAL = [
    "is_mssp", "tier", "pure_play", "security_division", "services",
    "core_service", "delivery_model", "ir_retainer", "soc_24x7",
    "compliance_orientation", "client_count_claim", "customer_size_served",
    "industries_served", "platforms", "certifications", "locations_served",
    "web_evidence_status", "classification_confidence", "reasoning_short",
]
BOOL_FIELDS = {"is_mssp", "pure_play", "security_division", "ir_retainer", "soc_24x7"}
ARRAY_FIELDS = {"services", "customer_size_served", "industries_served", "platforms", "certifications"}
MISSING = object()  # sentinel: cell absent/blank — never a substantive value

# Registry orders for canonical array ordering (01 §7; source: 02 §§1,2,4,5)
ORDER = {
    "services": ["managed_detection_response", "socaas", "siem_management",
                 "endpoint_detection_response", "extended_detection_response",
                 "network_security_monitoring", "incident_response",
                 "vulnerability_management", "cloud_security", "compliance_management",
                 "endpoint_protection", "firewall_management", "identity_access_management",
                 "email_security", "penetration_testing", "security_awareness_training",
                 "threat_intelligence"],
    "industries_served": ["defense_aerospace", "education", "energy_utilities",
                          "financial_services", "government_public_sector", "healthcare",
                          "hospitality", "legal", "manufacturing", "nonprofit",
                          "retail_ecommerce", "technology", "telecommunications", "horizontal"],
    "certifications": ["iso27001", "soc2", "crest", "cyber_essentials",
                       "cyber_essentials_plus", "ncsc_assured", "passi"],
    "customer_size_served": ["startups", "smb", "mid_market", "enterprise"],
}


def slug(header: str) -> str:
    """Normalize any column header to a canonical-comparable key."""
    h = re.sub(r"[^a-z0-9]+", "_", header.lower().strip()).strip("_")
    h = re.sub(r"^(use_)?ai_", "", h)       # strip Clay's "Use AI"/"AI" prefixes post-slug
    h = h.replace("soc_24_x_7", "soc_24x7").replace("soc24x7", "soc_24x7")
    return h


def build_header_map(fieldnames):
    """Map export headers -> canonical, detecting collisions loudly."""
    canon_slugs = {slug(c): c for c in CANONICAL}
    sources = {}                                  # canonical -> [source headers]
    for h in fieldnames:
        c = canon_slugs.get(slug(h))
        if c:
            sources.setdefault(c, []).append(h)
    collisions = {c: hs for c, hs in sources.items() if len(hs) > 1}
    if collisions:
        for c, hs in collisions.items():
            print(f"COLLISION: canonical field '{c}' is fed by {len(hs)} export "
                  f"columns: {hs} — refusing to silently pick one.", file=sys.stderr)
        sys.exit(2)
    mapping = {hs[0]: c for c, hs in sources.items()}
    missing = [c for c in CANONICAL if c not in sources]
    return mapping, missing


def coerce(field, raw):
    if raw is None or (isinstance(raw, str) and raw.strip() == ""):
        if field in BOOL_FIELDS:
            return MISSING                        # blank bool is NOT False
        return [] if field in ARRAY_FIELDS else ""
    v = raw.strip()
    if field in BOOL_FIELDS:
        if v.lower() in ("true", "1", "yes"):
            return True
        if v.lower() in ("false", "0", "no"):
            return False
        return v                                  # invalid -> surfaces in validation
    if field in ARRAY_FIELDS:
        if v.startswith("["):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                pass
        return [x.strip() for x in re.split(r"[;,]", v) if x.strip()]
    return v


def load_guard_schema():
    md = (HERE / "06_json_schema.md").read_text(encoding="utf-8")
    m = re.search(r"```json\n(.*?)\n```", md, re.S)
    if not m:
        sys.exit("could not find the schema block in 06_json_schema.md")
    return json.loads(m.group(1))


def code_checks(obj):
    """Rules no schema layer can express (01 §6 rules 4/6 + §7 ordering)."""
    errs = []
    cs, sv = obj.get("core_service", ""), obj.get("services", [])
    if cs and cs not in sv:
        errs.append(f"xfield:core_service_not_in_services({cs!r})")
    if obj.get("ir_retainer") is True and "incident_response" not in sv:
        errs.append("xfield:ir_retainer_without_incident_response")
    for f, order in ORDER.items():
        vals = obj.get(f, [])
        if isinstance(vals, list) and all(x in order for x in vals):
            if vals != sorted(vals, key=order.index):
                errs.append(f"ordering:{f}_not_registry_order")
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("-o", "--out")
    args = ap.parse_args()
    src = pathlib.Path(args.path)
    out = pathlib.Path(args.out) if args.out else src.with_suffix(".normalized.csv")

    try:
        from jsonschema import Draft7Validator
    except ImportError:
        sys.exit("pip install jsonschema")
    validator = Draft7Validator(load_guard_schema())

    rows = list(csv.DictReader(src.open(encoding="utf-8", errors="replace")))
    if not rows:
        sys.exit("no rows")
    mapping, missing = build_header_map(rows[0].keys())
    print("HEADER MAP:")
    for h, c in sorted(mapping.items(), key=lambda x: CANONICAL.index(x[1])):
        print(f"  {h!r:<40} -> {c}")

    id_cols = [c for c in ("Company Name", "Company Domain", "source", "Sources") if c in rows[0]]
    header = id_cols + CANONICAL + ["_valid", "_errors"]

    valid_n = 0
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            obj, errs = {}, []
            for h, canon in mapping.items():
                v = coerce(canon, r.get(h))
                if v is MISSING:
                    errs.append(f"missing_value:{canon}")
                    v = None
                obj[canon] = v
            probe = {k: v for k, v in obj.items() if v is not None}
            errs += [f"schema:{'.'.join(map(str, e.path)) or 'root'}:{e.message[:90]}"
                     for e in validator.iter_errors(probe)] if len(probe) == 19 else \
                    [f"schema:incomplete_row({len(probe)}/19 fields)"] if missing == [] else []
            errs += code_checks(probe)
            if not errs:
                valid_n += 1
            row_out = [r.get(c, "") for c in id_cols]
            for c in CANONICAL:
                v = obj.get(c, "")
                row_out.append(json.dumps(v) if isinstance(v, (list, bool)) else ("" if v is None else v))
            w.writerow(row_out + ["yes" if not errs else "no", "; ".join(errs)])

    print(f"\nrows: {len(rows)}   valid: {valid_n}   invalid: {len(rows)-valid_n}")
    if missing:
        print(f"\n⚠ CANONICAL FIELDS MISSING FROM EXPORT ({len(missing)}): {', '.join(missing)}")
        print("  (map these columns in Clay — schema validation is partial until they exist)")
    print(f"\ncanonical output -> {out}")
    sys.exit(0 if valid_n == len(rows) and not missing else 1)


if __name__ == "__main__":
    main()
