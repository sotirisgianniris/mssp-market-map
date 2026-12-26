#!/usr/bin/env python3
"""Guard validator for persona/buying-committee classification outputs.

Enforces the cross-field rules of 01_output_contract §3 — the rules the generation
schema cannot express — plus schema-shape validation.

Usage:
  python3 validate_personas.py output.json                      # one company object
  python3 validate_personas.py outputs.jsonl                    # one object per line
  python3 validate_personas.py output.json --titles titles.txt  # + echo/coverage check
  echo '{...}' | python3 validate_personas.py -

Exit 0 = all clean; 1 = violations (printed per company).
Requires: pip install jsonschema
"""
import argparse
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
ROLES = {"economic_buyer", "technical_evaluator", "end_user", "finance_procurement"}


def load_schema():
    md = (HERE / "01_output_contract.md").read_text(encoding="utf-8")
    blocks = re.findall(r"```json\n(.*?)\n```", md, re.S)
    for b in blocks:
        obj = json.loads(b)
        if obj.get("type") == "object" and "people" in obj.get("properties", {}):
            return obj
    sys.exit("could not find the generation schema in 01_output_contract.md")


def check(obj, input_titles=None):
    """Return list of violation strings for one company object."""
    errs = []
    people = obj.get("people", [])
    kept = [p for p in people if p.get("keep") is True]
    cut = [p for p in people if p.get("keep") is False]

    # rule 1+2: field coupling to keep
    for p in cut:
        if p.get("committee_role") != "" or p.get("icp_match") != "":
            errs.append(f"cut title {p.get('title')!r} has non-empty role/icp_match")
        if p.get("is_champion") is True:
            errs.append(f"cut title {p.get('title')!r} is champion")
        if p.get("outreach_priority") != 0:
            errs.append(f"cut title {p.get('title')!r} has priority != 0")
    for p in kept:
        if p.get("committee_role") not in ROLES:
            errs.append(f"kept title {p.get('title')!r} has illegal role {p.get('committee_role')!r}")
        if p.get("icp_match") not in ("within_icp", "fallback_icp"):
            errs.append(f"kept title {p.get('title')!r} has illegal icp_match {p.get('icp_match')!r}")

    # rule 3: champion count vs champion_absent
    champs = [p for p in people if p.get("is_champion") is True]
    ca = obj.get("champion_absent")
    if kept:
        want = 0 if ca is True else 1
        if len(champs) != want:
            errs.append(f"champion count = {len(champs)} (champion_absent={ca} requires {want})")
        if ca is True and obj.get("roster_confidence") == "high":
            errs.append("champion_absent=true requires roster_confidence <= medium")
    else:
        if champs:
            errs.append("champion set but nothing kept")
        if ca is True:
            errs.append("champion_absent=true with an all-cut roster (must be false)")
    if not people:
        errs.append("people is empty — the roster must never be empty (wiring precondition)")

    # rule 4: dense unique priorities 1..N (guard against non-int before sorting)
    raw_prios = [p.get("outreach_priority") for p in kept]
    bad = [x for x in raw_prios if not isinstance(x, int)]
    if bad:
        errs.append(f"non-integer priorities among kept: {bad[:5]}")
    else:
        prios = sorted(raw_prios)
        if prios != list(range(1, len(kept) + 1)):
            errs.append(f"kept priorities {prios} are not dense 1..{len(kept)}")

    # reasoning length (contract <=200 chars)
    for p in people:
        r = p.get("reasoning_short") or ""
        if len(r) > 200:
            errs.append(f"reasoning_short over 200 chars for {p.get('title')!r} ({len(r)})")

    # rule 6: fallback_icp caps roster_confidence
    rc = obj.get("roster_confidence")
    if rc == "high" and any(p.get("icp_match") == "fallback_icp" for p in kept):
        errs.append("roster_confidence=high despite fallback_icp present (00 §7b cap)")

    # rule 5: title echo / coverage
    out_titles = [p.get("title") for p in people]
    if len(out_titles) != len(set(out_titles)):
        errs.append("duplicate titles in output (one entry per unique title)")
    if input_titles is not None:
        inset = list(dict.fromkeys(input_titles))  # unique, order-preserving
        missing = [t for t in inset if t not in out_titles]
        invented = [t for t in out_titles if t not in inset]
        if missing:
            errs.append(f"input titles missing from output: {missing[:5]}")
        if invented:
            errs.append(f"output contains invented titles: {invented[:5]}")
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", help="JSON / JSONL file, or - for stdin")
    ap.add_argument("--titles", help="optional file with one input title per line (echo check)")
    args = ap.parse_args()

    try:
        from jsonschema import Draft7Validator
    except ImportError:
        sys.exit("pip install jsonschema")
    validator = Draft7Validator(load_schema())

    input_titles = None
    if args.titles:
        input_titles = [l.rstrip("\n") for l in open(args.titles, encoding="utf-8") if l.strip()]

    raw = sys.stdin.read() if args.path == "-" else pathlib.Path(args.path).read_text(encoding="utf-8")
    objs = []
    if args.path.endswith(".jsonl"):
        for i, l in enumerate(raw.splitlines(), 1):
            if not l.strip():
                continue
            try:
                objs.append((f"line {i}", json.loads(l)))
            except json.JSONDecodeError as e:
                objs.append((f"line {i}", e))
    else:
        label = pathlib.Path(args.path).name if args.path != "-" else "stdin"
        try:
            objs.append((label, json.loads(raw)))
        except json.JSONDecodeError as e:
            objs.append((label, e))

    total = clean = 0
    for label, obj in objs:
        total += 1
        if isinstance(obj, Exception):
            print(f"INVALID  {label}: unparseable JSON (possibly truncated output) — {obj}")
            continue
        errs = [f"schema:{'.'.join(map(str, e.path)) or 'root'}: {e.message[:100]}"
                for e in validator.iter_errors(obj)]
        errs += check(obj, input_titles)
        if errs:
            print(f"INVALID  {label}:")
            for e in errs:
                print(f"    {e}")
        else:
            clean += 1
    print(f"\n{clean}/{total} clean")
    sys.exit(0 if clean == total else 1)


if __name__ == "__main__":
    main()
