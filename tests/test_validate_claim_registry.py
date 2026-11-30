import tempfile
import unittest
from pathlib import Path

import yaml

from scripts import validate_claim_registry


def entry() -> dict:
    return {
        "claim_id": "claim-example",
        "statement_zh": "示例断言",
        "statement_en": "Example claim",
        "claim_type": "historiographic",
        "source": {
            "doc_id": "web-2026-test",
            "source_span": "L1-L2",
        },
        "supported_by": ["04-knowledge/units/terms/example.md"],
        "supports": [],
        "migrated_from": "ch2-cand-054",
        "discussion_notes": "",
    }


class ClaimRegistrySchemaTests(unittest.TestCase):
    def make_root(self, entries: list[dict], total: int | None = None) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "04-knowledge" / "quality").mkdir(parents=True)
        (root / "04-knowledge" / "units" / "terms").mkdir(parents=True)
        (root / "04-knowledge" / "units" / "terms" / "example.md").write_text(
            "# Example\n", encoding="utf-8"
        )
        (root / "02-sources" / "web-2026-test").mkdir(parents=True)
        header = len(entries) if total is None else total
        text = f"# total: {header}\n" + yaml.safe_dump(
            entries, allow_unicode=True, sort_keys=False
        )
        (root / "04-knowledge" / "quality" / "claim-registry.yml").write_text(
            text, encoding="utf-8"
        )
        return root

    def test_empty_registry_is_valid(self):
        root = self.make_root([])

        self.assertEqual(validate_claim_registry.validate_registry(root), [])

    def test_valid_entry_is_valid(self):
        root = self.make_root([entry()])

        self.assertEqual(validate_claim_registry.validate_registry(root), [])

    def test_statement_fields_are_required(self):
        item = entry()
        item.pop("statement_zh")
        item["statement_en"] = ""

        errors = validate_claim_registry.validate_registry(self.make_root([item]))

        self.assertTrue(any("statement_zh" in error for error in errors))
        self.assertTrue(any("statement_en" in error for error in errors))

    def test_claim_scope_names_are_not_claim_types(self):
        for invalid_type in ("source_claim", "historiographic_claim"):
            item = entry()
            item["claim_type"] = invalid_type

            errors = validate_claim_registry.validate_registry(self.make_root([item]))

            self.assertTrue(any("claim_type" in error for error in errors))

            item["claim_type"] = "historiographic"
            self.assertEqual(
                validate_claim_registry.validate_registry(self.make_root([item])), []
            )

    def test_claim_id_format_and_uniqueness(self):
        invalid = entry()
        invalid["claim_id"] = "example"
        self.assertTrue(
            any(
                "claim_id" in error
                for error in validate_claim_registry.validate_registry(
                    self.make_root([invalid])
                )
            )
        )

        duplicate = entry()
        second = entry()
        second["statement_zh"] = "第二条"
        errors = validate_claim_registry.validate_registry(
            self.make_root([duplicate, second])
        )
        self.assertTrue(any("duplicate claim_id" in error for error in errors))

    def test_missing_doc_id_requires_needs_evidence_note(self):
        item = entry()
        item["source"] = {"doc_id": "", "source_span": ""}
        item["discussion_notes"] = ""
        errors = validate_claim_registry.validate_registry(self.make_root([item]))
        self.assertTrue(any("needs_evidence" in error for error in errors))

        item["discussion_notes"] = "needs_evidence: awaiting source binding"
        self.assertEqual(
            validate_claim_registry.validate_registry(self.make_root([item])), []
        )

    def test_supported_by_must_be_existing_ku_path(self):
        item = entry()
        item["supported_by"] = ["04-knowledge/units/terms/missing.md"]
        errors = validate_claim_registry.validate_registry(self.make_root([item]))
        self.assertTrue(any("supported_by target missing" in error for error in errors))

        item["supported_by"] = ["04-knowledge/quality/claim-registry.yml"]
        errors = validate_claim_registry.validate_registry(self.make_root([item]))
        self.assertTrue(any("supported_by must contain KU paths" in error for error in errors))

    def test_supports_must_not_contain_ku_path(self):
        item = entry()
        item["supports"] = ["04-knowledge/units/terms/example.md"]
        errors = validate_claim_registry.validate_registry(self.make_root([item]))
        self.assertTrue(any("supports must not contain KU paths" in error for error in errors))

        item["supports"] = ["claim-example"]
        self.assertEqual(
            validate_claim_registry.validate_registry(self.make_root([item])), []
        )

    def test_total_header_must_match_and_exist(self):
        root = self.make_root([entry()], total=2)
        self.assertTrue(
            any(
                "total header" in error
                for error in validate_claim_registry.validate_registry(root)
            )
        )

        missing = self.make_root([])
        (missing / "04-knowledge" / "quality" / "claim-registry.yml").write_text(
            "[]\n", encoding="utf-8"
        )
        self.assertTrue(
            any(
                "missing '# total" in error
                for error in validate_claim_registry.validate_registry(missing)
            )
        )


if __name__ == "__main__":
    unittest.main()
