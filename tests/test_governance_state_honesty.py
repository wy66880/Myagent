import json
import tempfile
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch

from scripts import audit_relation_consistency as relation_audit
from scripts import hierarchy_stress_test
from scripts.audit_repo import translation_coverage_gap_count, translation_health_check
from scripts.generate_governance_backlog import gen_p1


def write_work_with_triple_dash_url(root: Path) -> None:
    path = root / "04-knowledge" / "units" / "works" / "example.md"
    path.parent.mkdir(parents=True)
    path.write_text(
        "---\n"
        "title: Example\n"
        "sources:\n"
        "  - url: https://example.test/item---record\n"
        "title_original: Example\n"
        "title_original_language: en\n"
        "title_zh: 示例\n"
        "---\n"
        "body\n",
        encoding="utf-8",
    )


def test_translation_health_ignores_triple_dash_inside_url():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_work_with_triple_dash_url(root)

        health = translation_health_check(root)

    assert health["works"]["coverage"]["title_original"] == "1/1"


def test_partial_translation_coverage_affects_health_and_backlog():
    translation = {"works": {"coverage": {"title_original": "1/2"}}}
    assert translation_coverage_gap_count(translation) == 1

    items = gen_p1({"translation_health": translation})
    assert any(item["id"] == "P1-TRANSLATION-WORKS-TITLE_ORIGINAL" for item in items)


def write_term(
    root: Path,
    *,
    body_fields: dict[str, str] | None = None,
    frontmatter_fields: dict[str, str] | None = None,
) -> None:
    path = root / "04-knowledge" / "units" / "terms" / "example.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["---", "title: Example"]
    for key, value in (frontmatter_fields or {}).items():
        lines.append(f"{key}: {value}")
    lines.extend(["---", "## 知识主体", ""])
    for key, value in (body_fields or {}).items():
        lines.append(f"- **{key}**: {value}")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


CURRENT_TERM_BODY_FIELDS = {
    "term_original": "design [S1，L10]",
    "term_zh": "设计 [S1，L10]",
    "academic_translation_status": "译名取自来源中英对举「设计（design）」[S1，L10]",
}


def test_term_translation_health_reads_body_fields():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_term(root, body_fields=CURRENT_TERM_BODY_FIELDS)

        health = translation_health_check(root)

    assert health["terms"]["coverage"] == {
        "term_original": "1/1",
        "term_zh": "1/1",
        "academic_translation_status": "1/1",
    }
    assert health["terms"]["field_source"] == "body"
    assert health["terms"]["warnings"] == {
        "frontmatter_only": {},
        "body_frontmatter_mismatch": {},
    }


def test_term_translation_health_frontmatter_only_is_reported_not_counted():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_term(
            root,
            frontmatter_fields={
                "term_original": "design",
                "term_zh": "设计",
                "academic_translation_status": "provisional",
            },
        )

        health = translation_health_check(root)

    assert health["terms"]["coverage"]["term_original"] == "0/1"
    assert health["terms"]["warnings"]["frontmatter_only"]["term_original"] == [
        "04-knowledge/units/terms/example.md"
    ]


def test_term_translation_health_body_wins_over_frontmatter_mismatch():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_term(
            root,
            body_fields={"term_original": "design-body", "term_zh": "设计", "academic_translation_status": "provisional"},
            frontmatter_fields={"term_original": "design-front", "term_zh": "设计", "academic_translation_status": "provisional"},
        )

        health = translation_health_check(root)

    assert health["terms"]["coverage"]["term_original"] == "1/1"
    assert health["terms"]["warnings"]["body_frontmatter_mismatch"]["term_original"] == [
        "04-knowledge/units/terms/example.md"
    ]


def test_term_translation_health_missing_body_field_fails():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_term(root)

        health = translation_health_check(root)

    assert health["terms"]["coverage"]["term_original"] == "0/1"
    assert health["terms"]["warnings"]["frontmatter_only"] == {}
    assert health["terms"]["warnings"]["body_frontmatter_mismatch"] == {}


def test_current_term_sample_no_longer_emits_translation_p1():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_term(root, body_fields=CURRENT_TERM_BODY_FIELDS)

        health = translation_health_check(root)

    assert health["terms"]["coverage"] == {
        "term_original": "1/1",
        "term_zh": "1/1",
        "academic_translation_status": "1/1",
    }
    assert translation_coverage_gap_count(health) == 0
    assert gen_p1({
        "translation_health": health,
        "translation_index_integrity": {
            "index_exists": True,
            "expected": 1,
            "indexed": 1,
            "missing": [],
            "stale": [],
            "duplicate": [],
            "declared_total_mismatch": False,
        },
    }) == []


def test_isolated_total_is_not_limited_to_preview_size():
    units = {f"terms/u-{index}.md" for index in range(125)}
    isolated = relation_audit.collect_isolated_units(units, defaultdict(int))
    assert len(isolated) == 125
    assert len(isolated[:100]) == 100


def test_hierarchy_stress_uses_live_version_and_excludes_readme_theme():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        hierarchy = root / "hierarchy"
        themes = root / "themes"
        hierarchy.mkdir()
        themes.mkdir()
        (hierarchy / "index.md").write_text("---\ntitle: 层级知识体系 v6.1\n---\n", encoding="utf-8")
        (themes / "README.md").write_text("navigation", encoding="utf-8")
        (themes / "real-theme.md").write_text(
            "---\nnode_type: theme\ntheme_code: A.1\nprimary_dimension: A\n---\n",
            encoding="utf-8",
        )

        with patch.object(hierarchy_stress_test, "HIERARCHY", hierarchy), patch.object(
            hierarchy_stress_test, "THEMES", themes
        ):
            version = hierarchy_stress_test.hierarchy_version()
            coverage = hierarchy_stress_test.count_theme_coverage()

    assert version == "v6.1"
    assert set(coverage) == {"real-theme"}


def test_hierarchy_backfill_queue_is_explicit_and_non_applying():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        units = root / "units"
        unit = units / "terms" / "example.md"
        unit.parent.mkdir(parents=True)
        unit.write_text("---\ntitle: Example\nprimary_domain: history\n---\n", encoding="utf-8")
        output = root / "queue.jsonl"

        count = hierarchy_stress_test.write_hierarchy_backfill_queue(output, units)
        record = json.loads(output.read_text(encoding="utf-8"))

    assert count == 1
    assert record["missing_fields"] == ["primary_dimension", "primary_theme", "topic_memberships"]
    assert record["status"] == "needs_semantic_hierarchy_assignment"
    assert record["apply_permitted"] is False
