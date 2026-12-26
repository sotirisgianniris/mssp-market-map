#!/usr/bin/env python3
"""Guard-column validator for the MSSP classification rubric.

Validates classifier outputs against the JSON Schema embedded in 06_json_schema.md
(the machine-checkable companion to 01_output_contract).

Usage:
  python3 validate_output.py output.json            # one JSON object
  python3 validate_output.py outputs.jsonl          # one object per line
  python3 validate_output.py export.csv --column "Classification"
                                                    # a Clay CSV export column
  echo '{...}' | python3 validate_output.py -       # stdin

Exit code 0 = all rows valid; 1 = at least one invalid row (details on stdout).
Requires: pip install jsonschema
"""
import argparse
import csv
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent


def load_schema():
    md = (HERE / "06_json_schema.md").read_text(encoding="utf-8")
    match = re.search(r"```json\n(.*?)\n```", md, re.S)
    if not match:
        sys.exit("could not find the JSON schema block in 06_json_schema.md")
    return json.loads(match.group(1))


def iter_objects(path, column):
    if path == "-":
        yield "stdin", json.loads(sys.stdin.read())
        return
    p = pathlib.Path(path)
    text = p.read_text(encoding="utf-8", errors="replace")
    if p.suffix == ".csv":
        csv.field_size_limit(10**8)
        for i, row in enumerate(csv.DictReader(text.splitlines()), 1):
            raw = (row.get(column) or "").strip()
            label = row.get("Company Name") or f"row {i}"
            if not raw:
                yield label, None
                continue
            try:
                yield label, json.loads(raw)
            except json.JSONDecodeError as e:
                yield label, e
    elif p.suffix == ".jsonl":
        for i, line in enumerate(text.splitlines(), 1):
            if line.strip():
                try:
                    yield f"line {i}", json.loads(line)
                except json.JSONDecodeError as e:
                    yield f"line {i}", e
    else:
        yield p.name, json.loads(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", help="JSON / JSONL / CSV file, or - for stdin")
    ap.add_argument("--column", default="Classification",
                    help="CSV column holding the JSON (default: Classification)")
    args = ap.parse_args()

    try:
        from jsonschema import Draft7Validator
    except ImportError:
        sys.exit("pip install jsonschema")

    validator = Draft7Validator(load_schema())

    ORDER = {
        "services": ["managed_detection_response", "socaas", "siem_management",
                     "endpoint_detection_response", "extended_detection_response",
                     "network_security_monitoring", "incident_response",
                     "vulnerability_management", "cloud_security", "compliance_management",
                     "endpoint_protection", "firewall_management",
                     "identity_access_management", "email_security", "penetration_testing",
                     "security_awareness_training", "threat_intelligence"],
        "industries_served": ["defense_aerospace", "education", "energy_utilities",
                              "financial_services", "government_public_sector",
                              "healthcare", "hospitality", "legal", "manufacturing",
                              "nonprofit", "retail_ecommerce", "technology",
                              "telecommunications", "horizontal"],
        "certifications": ["iso27001", "soc2", "crest", "cyber_essentials",
                           "cyber_essentials_plus", "ncsc_assured", "passi"],
        "customer_size_served": ["startups", "smb", "mid_market", "enterprise"],
    }

    def code_checks(obj):
        """Prose-owned rules enforced in code (01 §6 rules 4/6, 01 §7 ordering)."""
        errs = []
        cs, sv = obj.get("core_service", ""), obj.get("services", [])
        if cs and cs not in sv:
            errs.append(f"core_service {cs!r} not in services")
        if obj.get("ir_retainer") is True and "incident_response" not in sv:
            errs.append("ir_retainer=true without incident_response in services")
        for f, order in ORDER.items():
            vals = obj.get(f, [])
            if isinstance(vals, list) and all(x in order for x in vals):
                if vals != sorted(vals, key=order.index):
                    errs.append(f"{f} not in canonical registry order")
        return errs

    total = valid = 0
    for label, obj in iter_objects(args.path, args.column):
        total += 1
        if obj is None:
            print(f"EMPTY    {label}: no classification present")
            continue
        if isinstance(obj, json.JSONDecodeError):
            print(f"UNPARSEABLE  {label}: {obj}")
            continue
        errors = sorted(validator.iter_errors(obj), key=lambda e: list(e.path))
        extra = code_checks(obj)
        if errors or extra:
            print(f"INVALID  {label}:")
            for e in errors:
                loc = ".".join(str(x) for x in e.path) or "(root)"
                print(f"    {loc}: {e.message[:160]}")
            for msg in extra:
                print(f"    (code-check) {msg}")
        else:
            valid += 1
    print(f"\n{valid}/{total} valid")
    sys.exit(0 if valid == total else 1)


if __name__ == "__main__":
    main()
