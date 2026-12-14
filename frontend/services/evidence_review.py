"""Conservative prompts for reviewing possible evidence inconsistencies."""

import re
from decimal import Decimal
from datetime import datetime


def source_lines(value, pages):
    if not value.strip():
        return []
    return [f"Page {p.get('page_number') or 1}, line {n}: {line.strip()}"
            for p in pages for n, line in enumerate(p["text"].splitlines(), 1)
            if value.casefold() in line.casefold()][:5]


def compare_case(case, evidence):
    differences = []
    for key, label in (("name", "Customer / complainant"), ("opponent", "Seller / opposite party"),
                       ("amount", "Total paid"), ("date", "Dates mentioned")):
        def normalize(value):
            value = " ".join(value.casefold().split())
            if key == "amount":
                amount = re.sub(r"^(?:inr|rs\.?|₹)\s*", "", value).replace(",", "")
                if re.fullmatch(r"\d+(?:\.\d+)?", amount):
                    return Decimal(amount)
            if key == "date":
                for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%d %B %Y"):
                    try:
                        return datetime.strptime(value, fmt).date()
                    except ValueError:
                        continue
            return value
        values = [f for f in evidence if f["field"] == label]
        for fact in values:
            if case.get(key) and normalize(case[key]) != normalize(fact["value"]):
                differences.append(f"Check {label} in {fact['filename']}. You entered {case[key]} and confirmed {fact['value']}. Do these describe the same event or party?")
    return differences


def possible_conflicts(evidence: list[dict]) -> list[str]:
    """Flag differing values only for fields that may identify the same entity.

    Differences are questions for the user, not findings of contradiction.
    Dates and amounts are excluded because a case can legitimately have many.
    """
    fields = ("Customer / complainant", "Seller / opposite party", "Order / invoice ID")
    warnings = []
    for field in fields:
        entries = [item for item in evidence if item.get("field") == field and item.get("value", "").strip()]
        values = {re.sub(r"\s+", " ", item["value"].strip()).casefold() for item in entries}
        if len(values) > 1:
            warnings.append(f"Different values were confirmed for {field}. Check whether they refer to the same person or transaction.")
    return warnings


def missing_evidence_prompts(case: dict, evidence: list[dict]) -> list[str]:
    """Suggest review questions without asserting which evidence is legally required."""
    prompts = []
    if not case.get("opponent", "").strip():
        prompts.append("Who is the other party? Check the name against any receipt or agreement.")
    if not case.get("date", "").strip():
        prompts.append("When did the relevant events happen? Consider checking receipts and correspondence.")
    if not case.get("resolution", "").strip():
        prompts.append("What outcome are you seeking?")
    if not evidence:
        prompts.append("Do you have receipts, agreements or correspondence to review? You can continue without them.")
    return prompts
