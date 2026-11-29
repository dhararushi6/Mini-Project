"""Explainable, rule-based extraction of candidate facts from document text."""

import re
from typing import Any

MONTH = (
    r"January|February|March|April|May|June|July|August|September|October|"
    r"November|December"
)
DATE_PATTERNS = [
    rf"\b\d{{1,2}}[/-]\d{{1,2}}[/-]\d{{2,4}}\b",
    rf"\b\d{{1,2}}\s+(?:{MONTH})\s+\d{{4}}\b",
    rf"\b(?:{MONTH})\s+\d{{1,2}},?\s+\d{{4}}\b",
]


def _first_match(patterns: list[str], text: str) -> str:
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
        if match:
            return (match.group(1) if match.lastindex else match.group(0)).strip(" :#-\t")
    return ""


def _source_page(value: str, pages: list[dict[str, Any]]) -> int | None:
    if not value:
        return None
    for page in pages:
        if value.casefold() in page["text"].casefold():
            return page["page_number"]
    return None


def extract_facts(text: str, pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Extract candidate facts. Values must be checked by the document owner."""
    lower = text.casefold()

    if any(term in lower for term in ("invoice", "receipt", "bill no", "order id")):
        document_type = "Receipt / Invoice"
    elif any(term in lower for term in ("legal notice", "hereby called upon", "notice is hereby")):
        document_type = "Legal Notice"
    elif any(term in lower for term in ("agreement", "whereas", "tenant", "landlord")):
        document_type = "Agreement"
    else:
        document_type = "Unknown"

    candidates: list[tuple[str, str]] = [
        ("Document type", document_type),
        (
            "Customer / complainant",
            _first_match([
                r"(?:customer|buyer|complainant|purchaser)\s*[:\-]\s*([^\n,;]+)"
            ], text),
        ),
        (
            "Seller / opposite party",
            _first_match([
                r"(?:seller|vendor|company|opposite party|service provider)\s*[:\-]\s*([^\n,;]+)"
            ], text),
        ),
        (
            "Order / invoice ID",
            _first_match([
                r"(?:order\s*(?:id|no\.?|number)|invoice\s*(?:no\.?|number))"
                r"\s*[:#\-]?\s*([A-Z0-9][A-Z0-9\-\/]+)"
            ], text),
        ),
        (
            "Phone number",
            _first_match([
                r"(?:phone|mobile|contact)\s*(?:number|no\.?)?\s*[:\-]?"
                r"\s*((?:\+91[\s-]?)?[6-9]\d{9})"
            ], text),
        ),
        ("Email", _first_match([r"\b([A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,})\b"], text)),
    ]

    amounts = re.findall(
        r"(?:₹|INR\s?|Rs\.?\s?)([\d,]+(?:\.\d{1,2})?)",
        text,
        flags=re.IGNORECASE,
    )
    candidates.append(("Amount(s)", ", ".join(dict.fromkeys(amounts))))

    dates: list[str] = []
    for pattern in DATE_PATTERNS:
        dates.extend(re.findall(pattern, text, flags=re.IGNORECASE))
    candidates.append(("Dates mentioned", ", ".join(dict.fromkeys(dates))))

    issue_keywords = {
        "Possible issue: Non-delivery": ("not delivered", "non delivery", "not received", "delivery pending"),
        "Possible issue: Refund": ("refund", "money back", "amount not returned"),
        "Possible issue: Defective product": ("defective", "damaged", "not working", "faulty"),
        "Possible issue: Service": ("service not provided", "deficiency in service", "poor service"),
        "Possible issue: Rental / deposit": ("security deposit", "rental deposit", "landlord", "tenant"),
    }
    detected = [
        label for label, keywords in issue_keywords.items()
        if any(keyword in lower for keyword in keywords)
    ]
    candidates.append(("Possible issue (keyword-based)", "; ".join(detected)))

    return [
        {
            "field": field,
            "value": value,
            "source_page": _source_page(value, pages),
        }
        for field, value in candidates
    ]
