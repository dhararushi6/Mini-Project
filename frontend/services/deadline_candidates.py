import re
from datetime import datetime, date


def document_dates(pages):
    """Find numeric dates with their original lines, leaving legal meaning to review."""
    found = []
    for page in pages:
        for line in page.get("text", "").splitlines():
            for match in re.finditer(r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b", line):
                day, month, year = map(int, match.groups())
                try:
                    value = date(year, month, day)
                except ValueError:
                    continue
                found.append((value, page.get("page_number"), line.strip()))
            for match in re.finditer(r"\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b", line, re.IGNORECASE):
                try:
                    value = datetime.strptime(match.group(), "%d %B %Y").date()
                except ValueError:
                    continue
                found.append((value, page.get("page_number"), line.strip()))
    return found


def event_hints(line, issue):
    """Suggest event descriptions from nearby words, never assert the legal trigger."""
    text = line.casefold()
    rules = {
        "Consumer": [
            (("promised", "delivery", "delivered"), "Possible delivery date"),
            (("refund", "refused", "rejected"), "Possible refund or refusal date"),
            (("invoice", "receipt", "paid", "purchase"), "Possible purchase or payment date"),
        ],
        "Homebuyer / builder": [
            (("possession", "handed over", "handover"), "Possible possession date"),
            (("notice", "defect", "repair"), "Possible defect or notice date"),
        ],
        "Tenant / rental": [
            (("notice", "demand", "served"), "Possible notice or demand date"),
            (("rent", "payment", "paid"), "Possible rent or payment date"),
        ],
    }
    return [label for words, label in rules.get(issue, []) if any(word in text for word in words)]
