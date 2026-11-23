#!/usr/bin/env python3
"""Accumulation pool for objects that cannot fit the current KU type set.

The pool is not a type and not a subtype. It never writes KU cards, never
modifies the taxonomy, and never contributes to type statistics. It appends
complete pool records and type-emergence decisions only.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any

BASE = Path(__file__).resolve().parents[1]
SCHEMA_VERSION = 1
OUTCOMES = ("new_type", "new_subtype", "merge_into_existing", "keep_in_pool")
RESOLVING_OUTCOMES = {"new_type", "new_subtype", "merge_into_existing"}
MIN_ITEMS = 5
MIN_INDEPENDENT_SOURCES = 3


class PoolError(ValueError):
    """Raised when a pool record or decision violates the contract."""


def taxonomy_dir(base: Path = BASE) -> Path:
    return base / "04-knowledge" / "structure" / "taxonomy"


def pool_path(base: Path = BASE) -> Path:
    return taxonomy_dir(base) / "other-pool.jsonl"


def decisions_path(base: Path = BASE) -> Path:
    return taxonomy_dir(base) / "other-pool-decisions.jsonl"


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise PoolError(f"{field} must be a non-empty string")
    return value.strip()


def _date(value: Any, field: str) -> str:
    text = _text(value, field)
    try:
        date.fromisoformat(text)
    except ValueError as exc:
        raise PoolError(f"{field} must be YYYY-MM-DD") from exc
    return text


def _list(value: Any, field: str, minimum: int = 1) -> list[Any]:
    if not isinstance(value, list) or len(value) < minimum:
        raise PoolError(f"{field} must be a list with at least {minimum} item(s)")
    return value


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    records: list[dict[str, Any]] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError as exc:
            raise PoolError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
        if not isinstance(value, dict):
            raise PoolError(f"{path}:{line_number}: record must be a JSON object")
        records.append(value)
    return records


def append_jsonl(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


def validate_pool_entry(entry: dict[str, Any]) -> None:
    if not isinstance(entry, dict):
        raise PoolError("pool entry must be a JSON object")
    if entry.get("event") != "pooled":
        raise PoolError("pool entry event must be 'pooled'")
    if entry.get("schema_version", SCHEMA_VERSION) != SCHEMA_VERSION:
        raise PoolError(f"unsupported schema_version: {entry.get('schema_version')}")
    if "type" in entry:
        raise PoolError("pool entries must not declare a KU type; use boundary_tests")
    if "sub_type" in entry:
        raise PoolError("pool entries must not declare a sub_type; other is not a subtype")
    _text(entry.get("pool_id"), "pool_id")
    _date(entry.get("recorded_at"), "recorded_at")
    zh = entry.get("working_label_zh")
    en = entry.get("working_label_en")
    if not ((isinstance(zh, str) and zh.strip()) or (isinstance(en, str) and en.strip())):
        raise PoolError("working_label_zh or working_label_en is required")
    _text(entry.get("why_unclassifiable"), "why_unclassifiable")
    boundary_tests = _list(entry.get("boundary_tests"), "boundary_tests")
    for index, test in enumerate(boundary_tests):
        if not isinstance(test, dict):
            raise PoolError(f"boundary_tests[{index}] must be an object")
        _text(test.get("type"), f"boundary_tests[{index}].type")
        _text(test.get("reason_rejected"), f"boundary_tests[{index}].reason_rejected")
    _text(entry.get("cluster_key"), "cluster_key")
    source_refs = _list(entry.get("source_refs"), "source_refs")
    for index, source in enumerate(source_refs):
        if not isinstance(source, dict):
            raise PoolError(f"source_refs[{index}] must be an object")
        if not any(
            isinstance(source.get(key), str) and source[key].strip()
            for key in ("doc_id", "source_file")
        ):
            raise PoolError(f"source_refs[{index}] requires doc_id or source_file")
    groups = _list(entry.get("source_independence_groups"), "source_independence_groups")
    for index, group in enumerate(groups):
        _text(group, f"source_independence_groups[{index}]")
    raw_record = entry.get("raw_record")
    if not isinstance(raw_record, dict) or not raw_record:
        raise PoolError("raw_record must be a non-empty object")


def validate_decision(decision: dict[str, Any], pool_ids: set[str]) -> None:
    if not isinstance(decision, dict):
        raise PoolError("decision must be a JSON object")
    if decision.get("event") != "decided":
        raise PoolError("decision event must be 'decided'")
    if decision.get("schema_version", SCHEMA_VERSION) != SCHEMA_VERSION:
        raise PoolError(f"unsupported schema_version: {decision.get('schema_version')}")
    pool_id = _text(decision.get("pool_id"), "pool_id")
    if pool_id not in pool_ids:
        raise PoolError(f"unknown pool_id: {pool_id}")
    _date(decision.get("decided_at"), "decided_at")
    outcome = decision.get("outcome")
    if outcome not in OUTCOMES:
        raise PoolError(f"outcome must be one of: {', '.join(OUTCOMES)}")
    _text(decision.get("rationale"), "rationale")
    if outcome == "new_type":
        _text(decision.get("proposed_type"), "proposed_type")
    elif outcome == "new_subtype":
        _text(decision.get("target_type"), "target_type")
        _text(decision.get("proposed_subtype"), "proposed_subtype")
    elif outcome == "merge_into_existing":
        _text(decision.get("target_type"), "target_type")
    elif outcome == "keep_in_pool":
        next_review = decision.get("next_review")
        if next_review is not None:
            _text(next_review, "next_review")


def load(base: Path = BASE) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    pool = read_jsonl(pool_path(base))
    decisions = read_jsonl(decisions_path(base))
    ids = [entry["pool_id"] for entry in pool if isinstance(entry.get("pool_id"), str)]
    if len(ids) != len(set(ids)):
        raise PoolError("duplicate pool_id in pool ledger")
    for entry in pool:
        validate_pool_entry(entry)
    pool_ids = set(ids)
    for decision in decisions:
        validate_decision(decision, pool_ids)
    return pool, decisions


def latest_decisions(decisions: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    latest: dict[str, dict[str, Any]] = {}
    for decision in decisions:
        latest[decision["pool_id"]] = decision
    return latest


def active_entries(
    pool: list[dict[str, Any]],
    decisions: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    latest = latest_decisions(decisions)
    return [
        entry
        for entry in pool
        if latest.get(entry["pool_id"], {}).get("outcome") not in RESOLVING_OUTCOMES
    ]


def review(
    pool: list[dict[str, Any]],
    decisions: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    active = active_entries(pool, decisions)
    clusters: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for entry in active:
        clusters[entry["cluster_key"]].append(entry)
    results: list[dict[str, Any]] = []
    for cluster_key in sorted(clusters):
        entries = clusters[cluster_key]
        pool_ids = {entry["pool_id"] for entry in entries}
        groups = sorted(
            {
                group
                for entry in entries
                for group in entry["source_independence_groups"]
            }
        )
        reasons: list[str] = []
        if len(entries) >= MIN_ITEMS:
            reasons.append(f"item_count>={MIN_ITEMS}")
        if len(groups) >= MIN_INDEPENDENT_SOURCES:
            reasons.append(f"independent_sources>={MIN_INDEPENDENT_SOURCES}")
        if not reasons:
            continue
        cluster_decisions = [
            decision for decision in decisions if decision["pool_id"] in pool_ids
        ]
        results.append(
            {
                "cluster_key": cluster_key,
                "item_count": len(entries),
                "independent_source_count": len(groups),
                "source_independence_groups": groups,
                "threshold_met": True,
                "threshold_reasons": reasons,
                "pool_ids": sorted(pool_ids),
                "last_decision": cluster_decisions[-1] if cluster_decisions else None,
                "next_action": "type_emergence_judgment",
            }
        )
    return results


def stats(
    pool: list[dict[str, Any]],
    decisions: list[dict[str, Any]],
) -> dict[str, Any]:
    active = active_entries(pool, decisions)
    clusters = {entry["cluster_key"] for entry in active}
    by_outcome: dict[str, int] = defaultdict(int)
    for decision in decisions:
        by_outcome[decision["outcome"]] += 1
    return {
        "schema_version": SCHEMA_VERSION,
        "counted_in_type_statistics": False,
        "pool_entry_count": len(pool),
        "active_entry_count": len(active),
        "resolved_entry_count": len(pool) - len(active),
        "active_cluster_count": len(clusters),
        "threshold_met_cluster_count": len(review(pool, decisions)),
        "decisions_by_outcome": dict(sorted(by_outcome.items())),
    }


def add_entry(
    entry: dict[str, Any],
    base: Path = BASE,
    allow_duplicate: bool = False,
) -> dict[str, Any]:
    pool, _ = load(base)
    record = dict(entry)
    record.setdefault("event", "pooled")
    record.setdefault("schema_version", SCHEMA_VERSION)
    record.setdefault("recorded_at", date.today().isoformat())
    if not record.get("pool_id"):
        prefix = f"other-{date.today().strftime('%Y%m%d')}-"
        existing = {item["pool_id"] for item in pool}
        sequence = 1
        while f"{prefix}{sequence:04d}" in existing:
            sequence += 1
        record["pool_id"] = f"{prefix}{sequence:04d}"
    validate_pool_entry(record)
    if not allow_duplicate and any(item["pool_id"] == record["pool_id"] for item in pool):
        raise PoolError(f"duplicate pool_id: {record['pool_id']}")
    append_jsonl(pool_path(base), record)
    return record


def decide(decision: dict[str, Any], base: Path = BASE) -> dict[str, Any]:
    pool, decisions = load(base)
    record = dict(decision)
    record.setdefault("event", "decided")
    record.setdefault("schema_version", SCHEMA_VERSION)
    record.setdefault("decided_at", date.today().isoformat())
    validate_decision(record, {entry["pool_id"] for entry in pool})
    previous = latest_decisions(decisions).get(record["pool_id"])
    if previous and previous["outcome"] in RESOLVING_OUTCOMES:
        raise PoolError(f"pool_id already resolved: {record['pool_id']}")
    append_jsonl(decisions_path(base), record)
    return record


def _read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PoolError(f"cannot read {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise PoolError(f"{path}: expected a JSON object")
    return value


def _write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Other pool for unclassifiable KU candidates.")
    parser.add_argument("--base-path", type=Path, default=BASE)
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="append a pooled record")
    add.add_argument("--input", type=Path, required=True)
    decide_parser = commands.add_parser("decide", help="append a type-emergence decision")
    decide_parser.add_argument("--input", type=Path, required=True)
    review_parser = commands.add_parser("review", help="report clusters that meet the threshold")
    review_parser.add_argument("--output", type=Path)
    commands.add_parser("stats", help="report pool statistics; never type statistics")
    commands.add_parser("validate", help="validate pool and decision ledgers")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        if args.command == "add":
            record = add_entry(_read_json(args.input), args.base_path)
            print(json.dumps(record, ensure_ascii=False, indent=2))
        elif args.command == "decide":
            record = decide(_read_json(args.input), args.base_path)
            print(json.dumps(record, ensure_ascii=False, indent=2))
        elif args.command == "review":
            pool, decisions = load(args.base_path)
            results = review(pool, decisions)
            if args.output:
                _write_jsonl(args.output, results)
            print(json.dumps(results, ensure_ascii=False, indent=2))
        elif args.command == "stats":
            pool, decisions = load(args.base_path)
            print(json.dumps(stats(pool, decisions), ensure_ascii=False, indent=2))
        elif args.command == "validate":
            pool, decisions = load(args.base_path)
            print(json.dumps({"ok": True, "pool_entries": len(pool), "decisions": len(decisions)}, ensure_ascii=False, indent=2))
    except PoolError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
