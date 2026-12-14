"""Build a reproducible 200-300 chunk corpus from official consumer-law PDFs."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from collections import defaultdict
from io import BytesIO
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

from pypdf import PdfReader

SOURCES = [
    {
        "id": "consumer_protection_act_2019",
        "title": "Consumer Protection Act, 2019",
        "url": "https://upload.indiacode.nic.in/showfile?actid=AC_RJ_83_1093_00002_00002_1651215224689&filename=consumer_protection_act_2019.pdf&type=actfile",
        "act_name": "Consumer Protection Act, 2019",
    },
    {
        "id": "consumer_commission_and_general_rules_2020",
        "title": "Consumer Protection Consumer Disputes Redressal Commissions Rules and General Rules, 2020",
        "url": "https://consumeraffairs.nic.in/sites/default/files/Consumer%20Commission%20Rules%20%26%20General%20Rules.pdf",
        "act_name": "Consumer Protection Rules, 2020",
    },
    {
        "id": "consumer_ecommerce_rules_2020",
        "title": "Consumer Protection E-Commerce Rules, 2020",
        "url": "https://consumeraffairs.nic.in/sites/default/files/E%20commerce%20rules.pdf",
        "act_name": "Consumer Protection E-Commerce Rules, 2020",
    },
    {
        "id": "consumer_mediation_rules_2020",
        "title": "Consumer Protection Mediation Rules, 2020",
        "url": "https://consumeraffairs.nic.in/sites/default/files/Mediation%20Rules.pdf",
        "act_name": "Consumer Protection Mediation Rules, 2020",
    },
    {
        "id": "consumer_ecommerce_amendment_2021",
        "title": "Consumer Protection E-Commerce Amendment Rules, 2021",
        "url": "https://consumeraffairs.nic.in/sites/default/files/Consumer%20Protection%20%28E-Commerce%29%20%28Amendment%29%20Rules%2C%202021.pdf",
        "act_name": "Consumer Protection E-Commerce Amendment Rules, 2021",
    },
]


def download(url: str, cache_path: Path, attempts: int = 1, timeout: int = 15) -> bytes:
    """Download an official PDF with retries and a local cache for reruns."""
    if cache_path.is_file() and cache_path.stat().st_size > 0:
        print(f"Using cached source: {cache_path}")
        return cache_path.read_bytes()

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    request = Request(url, headers={"User-Agent": "RegionalLegalRAG/0.1 educational project"})
    for attempt in range(1, attempts + 1):
        try:
            with urlopen(request, timeout=timeout) as response:
                payload = response.read()
            if not payload:
                raise OSError("The source returned an empty response.")
            temporary_path = cache_path.with_suffix(cache_path.suffix + ".part")
            temporary_path.write_bytes(payload)
            temporary_path.replace(cache_path)
            return payload
        except (URLError, TimeoutError, OSError) as exc:
            if attempt == attempts:
                raise RuntimeError(
                    f"Could not download {url} after {attempts} attempts: {exc}"
                ) from exc
            delay = min(5 * (2 ** (attempt - 1)), 30)
            print(
                f"Download attempt {attempt}/{attempts} failed for {url}: {exc}. "
                f"Retrying in {delay}s..."
            )
            time.sleep(delay)
    raise RuntimeError(f"Could not download {url}.")


def normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def looks_english(text: str) -> bool:
    letters = sum(ch.isascii() and ch.isalpha() for ch in text)
    return len(text) >= 180 and letters / max(len(text), 1) >= 0.35


def section_hint(text: str) -> str | None:
    match = re.match(r"^(\d{1,3}[A-Z]?)\.\s+([^\.]{3,100})", text)
    return f"Section {match.group(1)} - {match.group(2).strip()}" if match else None


def make_chunks(page_text: str, size: int = 800, overlap: int = 120) -> list[str]:
    text = normalise(page_text)
    if not looks_english(text):
        return []
    chunks = []
    cursor = 0
    while cursor < len(text):
        end = min(len(text), cursor + size)
        if end < len(text):
            boundary = text.rfind(". ", cursor + size // 2, end)
            if boundary > cursor:
                end = boundary + 1
        part = text[cursor:end].strip()
        if looks_english(part):
            chunks.append(part)
        if end >= len(text):
            break
        cursor = max(end - overlap, cursor + 1)
    return chunks


def extract_candidates(cache_dir: Path = Path("data/raw")) -> list[dict]:
    candidates: list[dict] = []
    for source in SOURCES:
        payload = download(source["url"], cache_dir / f"{source['id']}.pdf")
        source_hash = hashlib.sha256(payload).hexdigest()
        reader = PdfReader(BytesIO(payload))
        for page_number, page in enumerate(reader.pages, start=1):
            for chunk_index, text in enumerate(make_chunks(page.extract_text() or ""), start=1):
                record_id = f"{source['id']}-p{page_number}-c{chunk_index}"
                candidates.append({
                    "id": record_id,
                    "text": text,
                    "source_title": source["title"],
                    "source_url": source["url"],
                    "act_name": source["act_name"],
                    "section": section_hint(text),
                    "state": "Karnataka",
                    "domain": "consumer",
                    "legal_scope": "central law applicable in Karnataka",
                    "page_number": page_number,
                    "source_sha256": source_hash,
                    "text_kind": "extracted",
                })
    return candidates


def balanced_sample(candidates: list[dict], target: int) -> list[dict]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for item in candidates:
        grouped[item["source_title"]].append(item)
    chosen: list[dict] = []
    while len(chosen) < target and any(grouped.values()):
        for key in list(grouped):
            if grouped[key] and len(chosen) < target:
                chosen.append(grouped[key].pop(0))
    return chosen


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/processed/karnataka_consumer_official_corpus.jsonl")
    parser.add_argument("--target", type=int, default=250, choices=range(200, 301))
    parser.add_argument("--cache-dir", default="data/raw")
    parser.add_argument(
        "--refresh-official",
        action="store_true",
        help="Download the full corpus from official government PDF sources.",
    )
    parser.add_argument(
        "--demo-corpus",
        default="data/seed/official_consumer_demo_corpus.jsonl",
        help="Verified official-source corpus used when an online refresh is not requested.",
    )
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    demo_corpus = Path(args.demo_corpus)
    if not demo_corpus.is_file():
        raise RuntimeError(f"Demo corpus not found: {demo_corpus}.")

    def write_demo_corpus(reason: str | None = None) -> None:
        records = [json.loads(line) for line in demo_corpus.read_text(encoding="utf-8").splitlines() if line.strip()]
        for record in records:
            record["text_kind"] = "summary"
        output.write_text("".join(json.dumps(record, ensure_ascii=False) + "\n" for record in records), encoding="utf-8")
        count = len(records)
        if reason:
            print(f"Official PDF refresh is unavailable ({reason}). Using the local demo corpus instead.")
        print(f"Wrote {count} source-linked demo summaries to {output}. They are not verbatim legal passages.")

    # The normal first-run path stays usable when government PDF hosts are unavailable.
    if not args.refresh_official:
        write_demo_corpus()
        return

    try:
        records = balanced_sample(extract_candidates(Path(args.cache_dir)), args.target)
        if len(records) < args.target:
            raise RuntimeError(
                f"Only extracted {len(records)} eligible English chunks; cannot meet target {args.target}."
            )
    except (RuntimeError, OSError, ValueError) as exc:
        raise SystemExit(f"Official refresh failed; existing output was not replaced: {exc}") from exc

    with output.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"Wrote {len(records)} citable chunks to {output}")


if __name__ == "__main__":
    main()
