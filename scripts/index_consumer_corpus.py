"""Index JSONL chunks produced by build_consumer_corpus.py into local Chroma."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Running a file inside scripts/ makes Python omit the project root from sys.path.
# Add it explicitly so this command works exactly as documented.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.services.rag.models import LegalChunk
from backend.app.services.rag.retriever import CitationAwareRetriever


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        default="data/processed/karnataka_consumer_official_corpus.jsonl",
        help="JSONL file containing LegalChunk records",
    )
    args = parser.parse_args()
    input_path = Path(args.input)
    if not input_path.is_file():
        raise SystemExit(
            f"Corpus not found: {input_path}. Run scripts/build_consumer_corpus.py first."
        )

    chunks: list[LegalChunk] = []
    with input_path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                chunks.append(LegalChunk.model_validate(json.loads(line)))
            except Exception as exc:
                raise SystemExit(f"Invalid official corpus record on line {line_number}: {exc}") from exc

    if not chunks:
        raise SystemExit("Corpus contains no legal chunks.")
    CitationAwareRetriever().index(chunks)
    print(f"Indexed {len(chunks)} official passages from {input_path}")


if __name__ == "__main__":
    main()
