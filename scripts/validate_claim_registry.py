#!/usr/bin/env python3
"""Validate 04-knowledge/quality/claim-registry.yml against the minimal claim schema."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import yaml


BASE = Path(__file__).resolve().parents[1]
CLAIM_TYPES = {
    "factual",
    "interpretive",
    "synthetic",
    "evaluative",
    "contested",
    "historiographic",
}
CLAIM_ID_RE = re.compile(r"^claim-[a-z0-9][a-z0-9-]*$")


def _is_within(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def validate_registry(base: Path = BASE) -> list[str]:
    """Return schema errors; an empty registry is valid."""
    path = base / "04-knowledge" / "quality" / "claim-registry.yml"
    if not path.is_file():
        return [f"missing claim registry: {path.relative_to(base).as_posix()}"]
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    declared = re.search(r"^# total: (\d+)$", text, re.MULTILINE)
    if declared is None:
        errors.append("missing '# total: N' header")
    try:
        data = yaml.safe_load(text) or []
    except yaml.YAMLError as exc:
        return errors + [f"invalid YAML: {exc}"]
    if not isinstance(data, list):
        return errors + ["claim registry must be a YAML list"]
    if declared is not None and int(declared.group(1)) != len(data):
        errors.append(f"total header {declared.group(1)} != entries {len(data)}")
    sources_root = base / "02-sources"
    units_root = base / "04-knowledge" / "units"
    seen_ids: set[str] = set()
    for index, entry in enumerate(data, start=1):
        prefix = f"entry {index}"
        if not isinstance(entry, dict):
            errors.append(f"{prefix}: must be a mapping")
            continue
        claim_id = entry.get("claim_id")
        if not isinstance(claim_id, str) or not CLAIM_ID_RE.match(claim_id):
            errors.append(f"{prefix}: claim_id must match claim-<slug>")
        elif claim_id in seen_ids:
            errors.append(f"{prefix}: duplicate claim_id {claim_id}")
        else:
            seen_ids.add(claim_id)
        for field in ("statement_zh", "statement_en"):
            value = entry.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{prefix}: {field} is required")
        if entry.get("claim_type") not in CLAIM_TYPES:
            errors.append(
                f"{prefix}: claim_type must be one of {sorted(CLAIM_TYPES)}"
            )
        source = entry.get("source")
        discussion_notes = entry.get("discussion_notes", "")
        if "discussion_notes" in entry and not isinstance(discussion_notes, str):
            errors.append(f"{prefix}: discussion_notes must be a string")
            discussion_notes = ""
        if not isinstance(source, dict):
            errors.append(f"{prefix}: source must be a mapping")
            source = {}
        doc_id = source.get("doc_id")
        source_span = source.get("source_span")
        if doc_id:
            if not isinstance(doc_id, str) or not (sources_root / doc_id).is_dir():
                errors.append(f"{prefix}: source.doc_id has no 02-sources directory")
            elif not _is_within(sources_root / doc_id, sources_root):
                errors.append(f"{prefix}: source.doc_id escapes 02-sources")
            if not isinstance(source_span, str) or not source_span.strip():
                errors.append(f"{prefix}: source.source_span is required when doc_id is set")
        elif "needs_evidence" not in discussion_notes:
            errors.append(
                f"{prefix}: source.doc_id missing and discussion_notes lacks needs_evidence"
            )
        supported_by = entry.get("supported_by", [])
        if not isinstance(supported_by, list):
            errors.append(f"{prefix}: supported_by must be a list")
        else:
            for ref in supported_by:
                if not isinstance(ref, str) or not ref.startswith("04-knowledge/units/"):
                    errors.append(f"{prefix}: supported_by must contain KU paths")
                    continue
                target = base / ref
                if not target.is_file():
                    errors.append(f"{prefix}: supported_by target missing: {ref}")
                elif not _is_within(target, units_root):
                    errors.append(f"{prefix}: supported_by escapes 04-knowledge/units")
        supports = entry.get("supports", [])
        if not isinstance(supports, list):
            errors.append(f"{prefix}: supports must be a list")
        else:
            for ref in supports:
                if not isinstance(ref, str) or not ref.strip():
                    errors.append(f"{prefix}: supports must contain evidence/claim IDs")
                elif ref.startswith("04-knowledge/units/"):
                    errors.append(f"{prefix}: supports must not contain KU paths")
        migrated_from = entry.get("migrated_from")
        if migrated_from is not None and not isinstance(migrated_from, str):
            errors.append(f"{prefix}: migrated_from must be a string")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-path", type=Path, default=BASE)
    args = parser.parse_args()
    errors = validate_registry(args.base_path)
    registry = args.base_path / "04-knowledge" / "quality" / "claim-registry.yml"
    total = 0
    if registry.is_file():
        try:
            data = yaml.safe_load(registry.read_text(encoding="utf-8")) or []
            total = len(data) if isinstance(data, list) else 0
        except yaml.YAMLError:
            total = 0
    print(json.dumps({"ok": not errors, "total": total, "errors": errors}, ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
