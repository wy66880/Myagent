import json
import tempfile
import unittest
from pathlib import Path

from scripts import other_pool


def make_entry(pool_id: str, cluster_key: str = "cluster-a", groups=("group-a",), **overrides):
    entry = {
        "event": "pooled",
        "schema_version": 1,
        "pool_id": pool_id,
        "recorded_at": "2026-11-23",
        "working_label_zh": "待定对象",
        "why_unclassifiable": "现有正式类型均无法容纳",
        "boundary_tests": [
            {"type": "place", "reason_rejected": "不是地理空间"},
            {"type": "institution", "reason_rejected": "不是组织机构"},
        ],
        "cluster_key": cluster_key,
        "source_refs": [
            {"doc_id": "doc-1", "source_file": "02-sources/doc-1/a.md"},
        ],
        "source_independence_groups": list(groups),
        "raw_record": {"label": pool_id, "note": "complete record"},
    }
    entry.update(overrides)
    return entry


class OtherPoolTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_add_writes_pool_only_and_no_unit_card(self):
        other_pool.add_entry(make_entry("other-1"), self.base)

        self.assertTrue(other_pool.pool_path(self.base).is_file())
        units = self.base / "04-knowledge" / "units"
        self.assertFalse(units.exists() and any(units.rglob("*")))

    def test_entry_must_not_declare_a_ku_type_or_subtype(self):
        with self.assertRaises(other_pool.PoolError):
            other_pool.add_entry(make_entry("other-1", type="place"), self.base)
        with self.assertRaises(other_pool.PoolError):
            other_pool.add_entry(make_entry("other-2", sub_type="candidate"), self.base)

    def test_boundary_tests_are_required(self):
        entry = make_entry("other-1")
        entry["boundary_tests"] = []
        with self.assertRaises(other_pool.PoolError):
            other_pool.add_entry(entry, self.base)

    def test_five_same_cluster_items_trigger_review(self):
        for index in range(5):
            other_pool.add_entry(make_entry(f"other-{index}", cluster_key="cluster-a"), self.base)

        pool, decisions = other_pool.load(self.base)
        results = other_pool.review(pool, decisions)

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["cluster_key"], "cluster-a")
        self.assertEqual(results[0]["item_count"], 5)
        self.assertIn("item_count>=5", results[0]["threshold_reasons"])

    def test_four_same_cluster_items_do_not_trigger(self):
        for index in range(4):
            other_pool.add_entry(make_entry(f"other-{index}", cluster_key="cluster-a"), self.base)

        pool, decisions = other_pool.load(self.base)

        self.assertEqual(other_pool.review(pool, decisions), [])

    def test_three_independent_sources_trigger_review(self):
        other_pool.add_entry(make_entry("other-1", cluster_key="cluster-b", groups=("group-1",)), self.base)
        other_pool.add_entry(make_entry("other-2", cluster_key="cluster-b", groups=("group-2", "group-3")), self.base)

        pool, decisions = other_pool.load(self.base)
        results = other_pool.review(pool, decisions)

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["independent_source_count"], 3)
        self.assertIn("independent_sources>=3", results[0]["threshold_reasons"])

    def test_keep_in_pool_requires_reason_and_stays_active(self):
        other_pool.add_entry(make_entry("other-1"), self.base)

        with self.assertRaises(other_pool.PoolError):
            other_pool.decide(
                {"pool_id": "other-1", "outcome": "keep_in_pool", "rationale": ""},
                self.base,
            )

        other_pool.decide(
            {"pool_id": "other-1", "outcome": "keep_in_pool", "rationale": "证据不足"},
            self.base,
        )
        pool, decisions = other_pool.load(self.base)

        self.assertEqual(len(other_pool.active_entries(pool, decisions)), 1)

    def test_resolving_decision_removes_item_from_review(self):
        for index in range(5):
            other_pool.add_entry(make_entry(f"other-{index}", cluster_key="cluster-a"), self.base)
        for index in range(5):
            other_pool.decide(
                {
                    "pool_id": f"other-{index}",
                    "outcome": "new_type",
                    "rationale": "达到阈值",
                    "proposed_type": "candidate_type",
                },
                self.base,
            )

        pool, decisions = other_pool.load(self.base)

        self.assertEqual(other_pool.review(pool, decisions), [])

    def test_new_subtype_requires_target_and_subtype(self):
        other_pool.add_entry(make_entry("other-1"), self.base)

        with self.assertRaises(other_pool.PoolError):
            other_pool.decide(
                {"pool_id": "other-1", "outcome": "new_subtype", "rationale": "候选"},
                self.base,
            )

    def test_duplicate_pool_id_is_rejected(self):
        other_pool.add_entry(make_entry("other-1"), self.base)

        with self.assertRaises(other_pool.PoolError):
            other_pool.add_entry(make_entry("other-1"), self.base)

    def test_stats_are_not_type_statistics(self):
        other_pool.add_entry(make_entry("other-1"), self.base)
        pool, decisions = other_pool.load(self.base)

        result = other_pool.stats(pool, decisions)

        self.assertFalse(result["counted_in_type_statistics"])
        self.assertEqual(result["pool_entry_count"], 1)
        self.assertEqual(result["active_entry_count"], 1)

    def test_decision_is_append_only(self):
        other_pool.add_entry(make_entry("other-1"), self.base)
        pool_before = other_pool.pool_path(self.base).read_bytes()

        other_pool.decide(
            {"pool_id": "other-1", "outcome": "merge_into_existing", "rationale": "并入", "target_type": "term"},
            self.base,
        )

        self.assertEqual(other_pool.pool_path(self.base).read_bytes(), pool_before)
        decisions = other_pool.read_jsonl(other_pool.decisions_path(self.base))
        self.assertEqual(len(decisions), 1)


if __name__ == "__main__":
    unittest.main()
