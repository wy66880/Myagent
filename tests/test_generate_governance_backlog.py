import unittest

from scripts.generate_governance_backlog import gen_completed, gen_p0, gen_p1, gen_p2_content, gen_p2_runtime, generate_md


def drift_health(*details):
    return {
        "rule_drift": {"findings": len(details), "details": list(details)},
        "translation_index_integrity": {
            "index_exists": True,
            "expected": 0,
            "indexed": 0,
            "missing": [],
            "stale": [],
            "duplicate": [],
            "declared_total_mismatch": False,
        },
    }


class GovernanceBacklogTranslationIndexTests(unittest.TestCase):
    def test_retired_semantic_density_proxy_does_not_create_backlog(self):
        health = {"content_quality": {"body_quality_issues": 22}}

        self.assertEqual(gen_p2_content(health), [])

    def test_completed_signals_do_not_count_as_active_items(self):
        health = {
            "summary": {"deprecated_type_drift": 0},
            "content_quality": {"total_findings": 0},
        }

        self.assertEqual(gen_p0(health), [])
        self.assertEqual(gen_p2_content(health), [])
        completed_ids = {item["id"] for item in gen_completed(health)}
        self.assertIn("C-SCHEMA", completed_ids)
        self.assertIn("C-CONTENT", completed_ids)

    def test_translation_index_drift_routes_to_p1(self):
        items = gen_p1(
            {
                "translation_index_integrity": {
                    "index_exists": True,
                    "expected": 2,
                    "indexed": 1,
                    "declared_total": 1,
                    "missing": ["persons/missing"],
                    "stale": [],
                    "duplicate": [],
                    "declared_total_mismatch": True,
                }
            }
        )

        self.assertIn("P1-TRANSLATION-INDEX-DRIFT", [item["id"] for item in items])

    def test_failed_rule_audit_is_not_reported_as_negative_drift(self):
        items = gen_p0({"rule_drift": {"findings": -1, "error": "import failed"}})

        self.assertEqual(items[0]["id"], "P0-RULE-AUDIT")
        self.assertEqual(items[0]["scope"], "import failed")

    def test_runtime_retention_gaps_route_to_p2(self):
        items = gen_p2_runtime(
            {
                "runtime_artifact_retention": {
                    "review_required": 2,
                    "ephemeral_residue": 1,
                }
            }
        )

        self.assertEqual(
            [entry["id"] for entry in items],
            ["P2-RUNTIME-R2-PROVENANCE", "P2-RUNTIME-EPHEMERAL"],
        )

    def test_backlog_dates_come_from_health_snapshot(self):
        markdown = generate_md(
            {
                "timestamp": "2020-01-02T03:04:05",
                "structural_health": {"total": 130, "max_score": 130},
                "summary": {"total_units": 1, "hierarchy_version": "v6.1"},
                "rule_authority": {
                    "legacy_references": 0,
                    "claude_settings_exists": False,
                    "claude_active_skills_exists": False,
                },
                "verification_semantic_issues": {},
                "verification_state_conflicts": [],
                "required_field_missing": {},
                "body_only_field_issues": [],
                "chunk_meta": {"chunk_meta_missing": 0},
                "verification_schema": {"missing_evidence_status": {"count": 0}},
                "dataflow_issues": [],
            }
        )

        self.assertIn("Snapshot: 2020-01-02 03:04", markdown)
        self.assertIn("| 2020-01-02 | completed |", markdown)

    def test_zero_rule_drift_creates_no_p0_or_rule_items(self):
        health = drift_health()

        self.assertEqual(gen_p0(health), [])
        self.assertEqual(gen_p1(health), [])
        self.assertEqual(gen_p2_runtime(health), [])
        markdown = generate_md(health)
        self.assertNotIn("P0-RULE-DRIFT", markdown)
        self.assertNotIn("## Rule drift details", markdown)

    def test_output_registration_drift_is_p2_not_p0(self):
        health = drift_health({"issue": "output_artifact_unregistered", "path": "05-outputs/example.png"})

        self.assertEqual(gen_p0(health), [])
        self.assertEqual(gen_p1(health), [])
        self.assertEqual(
            [entry["id"] for entry in gen_p2_runtime(health)],
            ["P2-RULE-DRIFT-OUTPUT_ARTIFACT_UNREGISTERED"],
        )

    def test_active_reference_drift_is_p1_not_p0(self):
        health = drift_health(
            {"issue": "active_reference_target_missing", "file": "AGENTS.md", "path": "missing.md"}
        )

        self.assertEqual(gen_p0(health), [])
        self.assertEqual(
            [entry["id"] for entry in gen_p1(health)],
            ["P1-RULE-DRIFT-ACTIVE_REFERENCE_TARGET_MISSING"],
        )
        self.assertEqual(gen_p2_runtime(health), [])

    def test_multiple_rule_drift_classes_are_split_not_collapsed(self):
        health = drift_health(
            {"issue": "active_reference_to_missing_script", "file": "AGENTS.md", "path": "scripts/missing.py"},
            {"issue": "active_reference_target_missing", "file": "AGENTS.md", "path": "missing.md"},
            {"issue": "output_artifact_unregistered", "path": "05-outputs/example.png"},
        )

        p0_ids = [entry["id"] for entry in gen_p0(health)]
        p1_ids = [entry["id"] for entry in gen_p1(health)]
        p2_ids = [entry["id"] for entry in gen_p2_runtime(health)]

        self.assertEqual(p0_ids, ["P0-RULE-DRIFT-ACTIVE_REFERENCE_TO_MISSING_SCRIPT"])
        self.assertEqual(p1_ids, ["P1-RULE-DRIFT-ACTIVE_REFERENCE_TARGET_MISSING"])
        self.assertEqual(p2_ids, ["P2-RULE-DRIFT-OUTPUT_ARTIFACT_UNREGISTERED"])
        self.assertNotIn("P0-RULE-DRIFT", p0_ids + p1_ids + p2_ids)

    def test_rule_drift_details_remain_in_backlog(self):
        health = drift_health(
            {"issue": "active_reference_target_missing", "file": "AGENTS.md", "path": "missing.md"}
        )

        markdown = generate_md(health)

        self.assertIn("## Rule drift details", markdown)
        self.assertIn("active_reference_target_missing", markdown)
        self.assertIn("AGENTS.md", markdown)
        self.assertIn("missing.md", markdown)

    def test_current_empty_rule_drift_state_does_not_regress(self):
        health = {
            **drift_health(),
            "structural_health": {"total": 122, "max_score": 130},
            "summary": {"total_units": 53},
        }

        markdown = generate_md(health)

        self.assertIn("## System defects - P0\n\nNo active items.", markdown)
        self.assertNotIn("P0-RULE-DRIFT", markdown)


if __name__ == "__main__":
    unittest.main()
