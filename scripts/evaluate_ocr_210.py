"""Evaluate OCR on 210 reproducible, synthetic receipts."""
import json
import random
import re
from datetime import date, timedelta
from pathlib import Path

from evaluate_inputs import ROOT, errors, receipt, extract_document


def main():
    rng = random.Random(20261208)
    labels = {"eng": ("Customer Asha", "Date", "Total"),
              "hin": ("ग्राहक आशा", "दिनांक", "कुल राशि"),
              "kan": ("ಗ್ರಾಹಕ ಆಶಾ", "ದಿನಾಂಕ", "ಒಟ್ಟು ಮೊತ್ತ")}
    jobs = []
    for language, words in labels.items():
        for index in range(70):
            dpi = (144, 180, 216)[index % 3]
            day = (date(2020, 1, 1) + timedelta(days=rng.randrange(2500))).strftime("%d/%m/%Y")
            amount = str(rng.randrange(100, 99999))
            reference = f"{words[0]}\n{words[1]} {day}\n{words[2]} {amount}"
            jobs.append((language, index, dpi, day, amount, reference))

    def evaluate(job):
        language, index, dpi, day, amount, reference = job
        ocr_mode = "eng+hin" if language == "hin" else language
        extracted = extract_document("test.png", receipt(reference, dpi), ocr_mode)
        if extracted["warnings"]:
            raise RuntimeError(f"OCR failed for {language} sample {index}: {extracted['warnings']}")
        actual = re.sub(r"^\[Page\s+\d+\]\s*", "", extracted["text"].strip())
        count, total = errors(reference, actual)
        return dict(id=f"{language}-{index:03}", language=language, ocr_mode=ocr_mode, dpi=dpi,
                    reference=reference, actual=actual, expected_date=day, expected_amount=amount,
                    edits=count, characters=total,
                    date_exact=bool(re.search(r"(?<!\d)" + re.escape(day) + r"(?!\d)", actual)),
                    amount_exact=bool(re.search(r"(?<!\d)" + re.escape(amount) + r"(?!\d)", actual)))

    cases = []
    for job in jobs:
        cases.append(evaluate(job))
        if len(cases) % 20 == 0:
            print(f"Evaluated {len(cases)}/{len(jobs)}", flush=True)
    output = ROOT / "data/processed/ocr_checks.json"
    temporary = output.with_suffix(".tmp")
    temporary.write_text(json.dumps(cases, indent=2, ensure_ascii=False), encoding="utf-8")
    temporary.replace(output)
    print(f"Completed {len(cases)} synthetic OCR checks", flush=True)


if __name__ == "__main__":
    main()
