"""Summarize reviewer-supplied labels without making claims of independence."""
from __future__ import annotations

import json


def summarize_reviews(content: str) -> dict:
    records = []
    seen = set()
    for line_number, line in enumerate(content.splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Line {line_number}: invalid JSON.") from exc
        if not isinstance(record, dict) or not all(isinstance(record.get(key), str) and record[key].strip() for key in ("id", "reviewer", "language")):
            raise ValueError(f"Line {line_number}: id, reviewer and language are required strings.")
        identity = (record["id"], record["reviewer"])
        if identity in seen:
            raise ValueError(f"Line {line_number}: duplicate id and reviewer.")
        seen.add(identity)
        for field in ("claim_supported", "meaning_preserved"):
            if field not in record or (record[field] is not None and type(record[field]) is not bool):
                raise ValueError(f"Line {line_number}: {field} must be true, false or null.")
        records.append(record)
    if not records:
        raise ValueError("No review records found.")
    result = {"records": len(records)}
    for field in ("claim_supported", "meaning_preserved"):
        labels = [record[field] for record in records if record[field] is not None]
        result[field] = {"positive": sum(labels), "assessed": len(labels)}
    return result
