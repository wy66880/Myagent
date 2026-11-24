import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import audit_content_quality


UNIT_TEMPLATE = """---
title: 测试对象（Test Object）
name_en: Test Object
type: term
sub_type: test
tags:
- 测试
evidence_status: source_backed
verification_level: L7
---

## 描述

{description}

## 验证状态

- **证据状态**: source_backed
- **验证层级**: L7
"""


class DeterministicContentIntegrityTests(unittest.TestCase):
    def write_unit(self, root: Path, description: str) -> Path:
        path = root / "04-knowledge" / "units" / "terms" / "test-object.md"
        path.parent.mkdir(parents=True)
        path.write_text(UNIT_TEMPLATE.format(description=description), encoding="utf-8")
        return path

    def test_year_without_dashes_is_not_treated_as_low_semantic_density(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            unit = self.write_unit(
                root,
                "该对象于2011年形成，并由来源给出明确名称、媒介和用途。",
            )
            with (
                patch.object(audit_content_quality, "BASE", root),
                patch.object(audit_content_quality, "iter_units", return_value=[unit]),
            ):
                results = audit_content_quality.run_all_checks([unit])
                summary = audit_content_quality.get_content_quality_summary()

        self.assertNotIn("body_quality_issues", results)
        self.assertNotIn("body_quality_issues", summary)
        self.assertEqual(summary["total_findings"], 0)
        self.assertIn("不评估语义细节密度", summary["metric_boundary"])

    def test_deterministic_placeholder_signal_remains_active(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            unit = self.write_unit(root, "待补充")
            with patch.object(audit_content_quality, "BASE", root):
                results = audit_content_quality.run_all_checks([unit])

        self.assertEqual(len(results["placeholder_content"]), 1)

    def write_body(self, root: Path, body: str) -> Path:
        path = root / "04-knowledge" / "units" / "terms" / "synthetic.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "---\ntitle: 测试对象（Test Object）\nname_en: Test Object\ntype: term\n---\n" + body,
            encoding="utf-8",
        )
        return path

    def test_forbidden_section_reports_migration_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            unit = self.write_body(root, "\n## 描述\n\n说明\n\n## 核心内容\n\n内容\n")
            with patch.object(audit_content_quality, "BASE", root):
                findings = audit_content_quality.check_forbidden_sections([unit])

        self.assertEqual(len(findings), 1)
        self.assertIn("## 知识主体", findings[0]["issue"])
        self.assertIsInstance(findings[0]["line"], int)

    def test_current_sections_are_not_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            unit = self.write_body(
                root,
                "\n## 描述\n\n说明\n\n## 知识主体\n\n内容\n\n## 来源语境\n\n语境\n\n## 关系\n\n无。\n",
            )
            with patch.object(audit_content_quality, "BASE", root):
                findings = audit_content_quality.check_forbidden_sections([unit])

        self.assertEqual(findings, [])

    def test_prose_mention_is_not_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            unit = self.write_body(root, "\n## 描述\n\n旧的 ## 核心内容 节已移除。\n")
            with patch.object(audit_content_quality, "BASE", root):
                findings = audit_content_quality.check_forbidden_sections([unit])

        self.assertEqual(findings, [])


if __name__ == "__main__":
    unittest.main()
