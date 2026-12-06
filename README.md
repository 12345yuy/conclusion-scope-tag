# conclusion-scope-tag

## Purpose

Every experiment conclusion must carry an applicability-scope sentence naming
the machine, egress, target, and time window. A conclusion without that
sentence is **UNQUALIFIED**. This repository is a small, standard-library-only
shell that parses scope sentences, checks conclusions, and audits a list. It is
not a complete product: it does not store data, verify identifier truth, use
the network, or read the clock.

## Where the idea comes from

This is distilled from a real 2026-11-30 working rule: every experiment
conclusion filed in shared knowledge must carry one applicability-scope
sentence naming machine, egress, target and time window, and a conclusion
missing it is unqualified. This repository records only the experience and the
shape, with example placeholders. It contains no real data, no real hostnames,
IPs, accounts, or credentials.

## Design notes

- Canonical shape:
  `Scope: machine=...; egress=...; target=...; window=...`
- The parser is line-oriented and accepts keys case-insensitively.
- Missing or empty slots become `None` and are reported.
- A conclusion is `qualified` only when all four slots are present.
- Canonical rendering uses `?` for missing values.
- Pure functions do no IO and never read the clock; the CLI does IO in `main`.
- `audit` counts verdicts and preserves unqualified ids in input order.
- Only placeholder values belong in this repository.

## Usage

Check one conclusion:

```sh
python -m src.conclusion_scope_tag --check "Scope: machine=example-vm; egress=example-egress; target=example-target; window=2026-12-01..2026-12-07"
```

Audit a JSONL file of conclusions (`{"id": "...", "text": "..."}` per line):

```sh
python -m src.conclusion_scope_tag --file conclusions.jsonl
```

Exit code is 1 when any conclusion is unqualified, otherwise 0.

## Tests

```sh
python -m unittest discover -s test
```

The tests cover only the pure functions: scope parsing, missing-field order,
verdicts, canonical rendering, and audit counts.

## License

MIT – see the `LICENSE` file for details.

