"""Parse and audit applicability-scope sentences for experiment conclusions."""

import argparse
import json
import os
import sys

SLOTS = ("machine", "egress", "target", "window")
_SCOPE = "scope:"

# Sys.path bootstrap for direct script execution from the repository root.
if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def parse_scope(text: str) -> dict:
    """Find a scope sentence and return the four slot values."""
    scope = {slot: None for slot in SLOTS}
    found = False
    for line in text.splitlines():
        lowered = line.lower()
        if _SCOPE not in lowered:
            continue
        body = line[lowered.index(_SCOPE) + len(_SCOPE):]
        body = body.split(". ", 1)[0]
        for part in body.split(";"):
            if "=" not in part:
                continue
            key, value = part.split("=", 1)
            key = key.strip().lower()
            if key not in scope:
                continue
            value = value.strip().rstrip(".").strip()
            scope[key] = value or None
            found = True
        if found:
            break
    return scope


def missing_fields(scope: dict) -> list[str]:
    """Return missing slot names in canonical order."""
    return [slot for slot in SLOTS if not scope.get(slot)]


def check_conclusion(text: str) -> dict:
    """Classify one conclusion as qualified or unqualified."""
    scope = parse_scope(text)
    missing = missing_fields(scope)
    return {
        "verdict": "qualified" if not missing else "unqualified",
        "missing": missing,
        "scope": scope,
    }


def render_scope_tag(scope: dict) -> str:
    """Render a canonical one-line scope sentence."""
    values = [scope.get(slot) or "?" for slot in SLOTS]
    return (
        f"Scope: machine={values[0]}; egress={values[1]}; "
        f"target={values[2]}; window={values[3]}."
    )


def audit(conclusions: list[dict]) -> dict:
    """Count verdicts and collect unqualified ids."""
    qualified = 0
    unqualified_ids = []
    for item in conclusions:
        result = check_conclusion(str(item.get("text", "")))
        if result["verdict"] == "qualified":
            qualified += 1
        else:
            unqualified_ids.append(str(item.get("id", "")))
    return {
        "total": len(conclusions),
        "qualified": qualified,
        "unqualified": len(conclusions) - qualified,
        "unqualified_ids": unqualified_ids,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="conclusion-scope-tag",
        description="Check conclusions for applicability-scope sentences.",
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", metavar="TEXT", help="check one conclusion")
    group.add_argument("--file", metavar="PATH", help="read JSONL conclusions")
    args = parser.parse_args(argv)

    if args.check is not None:
        result = check_conclusion(args.check)
        missing = ", ".join(result["missing"]) or "none"
        print(f"{result['verdict']} (missing: {missing})")
        return 0 if result["verdict"] == "qualified" else 1

    items = []
    with open(args.file, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            items.append({
                "id": str(obj.get("id", "")),
                "text": str(obj.get("text", "")),
            })

    for item in items:
        result = check_conclusion(item["text"])
        missing = ", ".join(result["missing"]) or "none"
        print(f"{item['id']}: {result['verdict']} (missing: {missing})")

    report = audit(items)
    print(
        f"total: {report['total']}, qualified: {report['qualified']}, "
        f"unqualified: {report['unqualified']}"
    )
    return 1 if report["unqualified"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
