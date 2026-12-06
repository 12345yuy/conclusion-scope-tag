import unittest

from src.conclusion_scope_tag import (
    audit,
    check_conclusion,
    missing_fields,
    parse_scope,
    render_scope_tag,
)

FULL = (
    "Scope: machine=example-vm; egress=example-egress; "
    "target=example-target; window=2026-12-01..2026-12-07"
)


class ParseScopeTests(unittest.TestCase):
    def test_full_sentence(self):
        self.assertEqual(
            parse_scope(FULL),
            {
                "machine": "example-vm",
                "egress": "example-egress",
                "target": "example-target",
                "window": "2026-12-01..2026-12-07",
            },
        )

    def test_missing_two_slots(self):
        self.assertEqual(
            parse_scope("Scope: machine=example-vm; target=example-target"),
            {
                "machine": "example-vm",
                "egress": None,
                "target": "example-target",
                "window": None,
            },
        )

    def test_embedded_and_case_insensitive(self):
        text = (
            "Result first. scope: MACHINE=example-vm; EGRESS=example-egress; "
            "TARGET=example-target; WINDOW=2026-12-01..2026-12-07. Done."
        )
        self.assertEqual(parse_scope(text)["machine"], "example-vm")
        self.assertEqual(parse_scope(text)["egress"], "example-egress")
        self.assertEqual(parse_scope(text)["window"], "2026-12-01..2026-12-07")


class MissingFieldsTests(unittest.TestCase):
    def test_missing_fields_order(self):
        scope = {
            "machine": "example-vm",
            "egress": "",
            "target": None,
            "window": "2026-12-01..2026-12-07",
        }
        self.assertEqual(missing_fields(scope), ["egress", "target"])

    def test_missing_fields_all_absent(self):
        self.assertEqual(missing_fields({}), list(("machine", "egress", "target", "window")))


class CheckConclusionTests(unittest.TestCase):
    def test_qualified(self):
        result = check_conclusion(FULL)
        self.assertEqual(result["verdict"], "qualified")
        self.assertEqual(result["missing"], [])

    def test_unqualified(self):
        result = check_conclusion("Scope: machine=example-vm; egress=example-egress")
        self.assertEqual(result["verdict"], "unqualified")
        self.assertEqual(result["missing"], ["target", "window"])


class RenderScopeTagTests(unittest.TestCase):
    def test_canonical_with_placeholders(self):
        scope = {
            "machine": "example-vm",
            "egress": None,
            "target": "example-target",
            "window": "",
        }
        self.assertEqual(
            render_scope_tag(scope),
            "Scope: machine=example-vm; egress=?; target=example-target; window=?.",
        )

    def test_canonical_full(self):
        self.assertEqual(render_scope_tag(parse_scope(FULL)), FULL + ".")


class AuditTests(unittest.TestCase):
    def test_counts_and_unqualified_ids(self):
        report = audit([
            {"id": "exp-001", "text": FULL},
            {"id": "exp-002", "text": "Scope: machine=example-vm"},
            {"id": "exp-003", "text": "No scope sentence."},
        ])
        self.assertEqual(
            report,
            {
                "total": 3,
                "qualified": 1,
                "unqualified": 2,
                "unqualified_ids": ["exp-002", "exp-003"],
            },
        )


if __name__ == "__main__":
    unittest.main()
