"""Compare Hindi OCR modes on the synthetic cases from the saved run."""
import json
import re
from pathlib import Path
from evaluate_inputs import ROOT, receipt, extract_document

cases = [x for x in json.loads((ROOT / "data/processed/ocr_checks.json").read_text(encoding="utf-8")) if x["language"] == "hin"]
results = []
for index, case in enumerate(cases):
    outputs = {}
    image = receipt(case["reference"], case["dpi"])
    for mode in ("hin", "eng+hin"):
        result = extract_document("receipt.png", image, mode)
        if result["warnings"]:
            raise RuntimeError(result["warnings"])
        outputs[mode] = result["text"]
    def exact(mode, value):
        return bool(re.search(r"(?<!\d)" + re.escape(value) + r"(?!\d)", outputs[mode]))
    results.append({"id": case["id"], "baseline_date": exact("hin", case["expected_date"]),
                    "baseline_amount": exact("hin", case["expected_amount"]),
                    "mixed_date": exact("eng+hin", case["expected_date"]),
                    "mixed_amount": exact("eng+hin", case["expected_amount"]), "mixed_actual": outputs["eng+hin"]})
    if (index + 1) % 20 == 0:
        print(f"Compared {index + 1}/{len(cases)}", flush=True)
path = ROOT / "data/processed/ocr_hindi_comparison.json"
path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print({k: sum(x[k] for x in results) for k in ("baseline_date", "baseline_amount", "mixed_date", "mixed_amount")}, flush=True)
