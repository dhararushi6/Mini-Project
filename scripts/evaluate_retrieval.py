"""Run the small demo retrieval benchmark; this does not measure legal accuracy."""
from __future__ import annotations

import json
import os
import sys
import tempfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv
from backend.app.services.rag.retriever import CitationAwareRetriever


def search_batch(retriever, questions):
    """Group identical filters and preserve the same candidate filtering as search(limit=3)."""
    groups = defaultdict(list)
    for index, case in enumerate(questions):
        groups[(case["state"], case["domain"])].append((index, case))
    results = [None] * len(questions)
    for (state, domain), group in groups.items():
        response = retriever.collection.query(
            query_texts=[case["query"] for _, case in group], n_results=12,
            where={"$and": [{"state": {"$eq": state}}, {"domain": {"$eq": domain}}]},
            include=["documents", "metadatas"])
        for (index, _), ids, docs, metadata in zip(group, response["ids"], response["documents"], response["metadatas"]):
            results[index] = [identifier for identifier, text, meta in zip(ids, docs, metadata)
                              if text and meta and meta.get("source_url")][:3]
    if any(row is None for row in results):
        raise RuntimeError("The index returned an incomplete batch.")
    return results


def main() -> None:
    load_dotenv(ROOT / ".env")
    questions = [json.loads(line) for line in (ROOT / "data/evaluation/demo_retrieval_questions.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    alternatives = json.loads((ROOT / "data/evaluation/retrieval_alternatives.json").read_text(encoding="utf-8"))
    retriever = CitationAwareRetriever()
    rows = []
    for case, ids in zip(questions, search_batch(retriever, questions)):
        accepted = [case["expected_chunk_id"], *alternatives.get(case["id"], [])]
        rows.append({"id": case["id"], "query": case["query"], "language": case["language"], "domain": case["domain"], "expected": case["expected_chunk_id"],
                     "retrieved": ids, "hit": case["expected_chunk_id"] in ids,
                     "top1_hit": bool(ids and ids[0] == case["expected_chunk_id"]),
                     "accepted_ids": accepted, "accepted_top1": bool(ids and ids[0] in accepted)})
    grouped = defaultdict(list)
    domains = defaultdict(list)
    for row in rows:
        grouped[row["language"]].append(row["hit"])
        domains[row["domain"]].append(row["hit"])
    result = {"measured_at": datetime.now(timezone.utc).isoformat(), "metric": "Recall@3 (one expected chunk per question)",
              "model": retriever.embedding_model, "sample_size": len(rows),
              "hits": sum(row["hit"] for row in rows),
              "top1_hits": sum(row["top1_hit"] for row in rows),
              "by_language": {key: {"hits": sum(hits), "total": len(hits)} for key, hits in grouped.items()},
              "by_domain": {key: {"hits": sum(hits), "total": len(hits)} for key, hits in domains.items()},
              "cases": rows}
    path = ROOT / "data/processed/demo_retrieval_evaluation.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, suffix=".tmp", delete=False) as handle:
        temporary = Path(handle.name)
        handle.write(json.dumps(result, indent=2))
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
