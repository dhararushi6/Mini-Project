"""Reproducible synthetic OCR and optional, transcribed speech evaluation."""
from pathlib import Path
import json
import sys
import unicodedata
import re
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.app.services.document_intelligence.extractor import extract_document


def errors(reference, actual, words=False):
    def tokens(text):
        clean = " ".join(unicodedata.normalize("NFC", text).split())
        return clean.split() if words else clean
    a, b = tokens(reference), tokens(actual)
    if not a or max(len(a), len(b)) > 2000:
        raise ValueError("Use a nonempty reference and at most 2000 units per sample.")
    row = list(range(len(b) + 1))
    for i, left in enumerate(a, 1):
        new = [i]
        for j, right in enumerate(b, 1):
            new.append(min(row[j]+1, new[-1]+1, row[j-1]+(left != right)))
        row = new
    return row[-1], len(a)


def receipt(text, size):
    with pymupdf.open() as doc:
        page = doc.new_page(width=490, height=135)
        spare, scale = page.insert_htmlbox(page.rect, "<br>".join(text.splitlines()),
            css="body {padding:12pt;font-size:19pt;line-height:1.6;}")
        if spare < 0 or scale < .95:
            raise ValueError("Receipt overflow")
        return page.get_pixmap(dpi=size).tobytes("png")


def main():
    cases = []
    for language, labels in {"eng": ("Customer Asha", "Date", "Total"),
                             "hin": ("ग्राहक आशा", "दिनांक", "कुल राशि"),
                             "kan": ("ಗ್ರಾಹಕ ಆಶಾ", "ದಿನಾಂಕ", "ಒಟ್ಟು ಮೊತ್ತ")}.items():
        for dpi, day, amount in [(144, "15/11/2025", "2500"), (216, "21/03/2026", "1375")]:
            reference = f"{labels[0]}\n{labels[1]} {day}\n{labels[2]} {amount}"
            actual = extract_document("test.png", receipt(reference, dpi), language)["text"].strip()
            actual = re.sub(r"^\[Page\s+\d+\]\s*", "", actual)
            count, total = errors(reference, actual)
            cases.append(dict(language=language, dpi=dpi, reference=reference, actual=actual,
                              edits=count, characters=total, date_exact=day in actual, amount_exact=amount in actual))
            print(language, dpi, count, total, ascii(actual))
    (ROOT/"data/processed/ocr_checks.json").write_text(json.dumps(cases, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
