"""Find useful, reviewable details in text extracted from a document.

These are simple text rules, not an AI model. Every result is only a suggestion:
the person using the app must check it against the original document.
"""

import re
from typing import Any

MONTH_NAMES = (
    "January|February|March|April|May|June|July|August|September|October|"
    "November|December"
)

DATE_PATTERNS = [
    rf"\b\d{{1,2}}[/-]\d{{1,2}}[/-]\d{{2,4}}\b",
    rf"\b\d{{1,2}}\s+(?:{MONTH_NAMES})\s+\d{{4}}\b",
    rf"\b(?:{MONTH_NAMES})\s+\d{{1,2}},?\s+\d{{4}}\b",
]

# These terms are a clue that a line may be a business name.
BUSINESS_WORDS = {
    "electronics", "electricals", "technology", "technologies", "solutions",
    "services", "enterprises", "traders", "trading", "stores", "store",
    "mart", "supermarket", "industries", "industry", "company",
    "corporation", "limited", "ltd", "private", "pvt", "llp", "inc",
    "bank", "hospital", "clinic", "pharmacy", "agency", "motors",
}

# A receipt title should be skipped, not treated as the end of the header.
DOCUMENT_TITLES = {
    "receipt", "sample receipt", "invoice", "tax invoice", "bill",
    "cash memo", "demo document", "original", "duplicate",
}

# Once one of these appears, the business-name part of the header is probably over.
HEADER_DETAIL_WORDS = (
    "customer:", "buyer:", "purchaser:", "seller:", "vendor:",
    "invoice no", "invoice number", "order id", "order no",
    "phone:", "mobile:", "contact:", "email:", "date:",
    "gstin:", "payment:", "subtotal", "total",
)


def _find_label_value(patterns: list[str], text: str) -> str:
    """Return the first value following one of the supplied labels."""
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
        if match:
            return match.group(1).strip(" :#-\t")
    return ""


def _find_business_in_header(text: str) -> str:
    """Look for a likely business name near the top of a receipt or invoice.

    This is deliberately cautious. It skips common document headings and stops
    when it reaches address or transaction details. It does not prove who the
    legal seller is, so the result still needs user confirmation.
    """
    for raw_line in text.splitlines()[:15]:
        line = re.sub(r"^\[Page\s+\d+\]\s*", "", raw_line, flags=re.IGNORECASE).strip()
        if not line:
            continue

        cleaned = re.sub(r"[^a-z0-9 ]", "", line.casefold()).strip()
        if cleaned in DOCUMENT_TITLES:
            continue

        # Address, contact and transaction lines usually come after the shop name.
        if any(word in line.casefold() for word in HEADER_DETAIL_WORDS):
            break
        if re.match(r"^\d+\s+\S+", line):  # e.g. "12 Market Road"
            break
        if "@" in line or re.search(r"\b\d{6}\b", line):
            break

        words = cleaned.split()
        if len(line) > 70 or len(words) < 2:
            continue

        if BUSINESS_WORDS.intersection(words):
            return line

    return ""


def _page_for_value(value: str, pages: list[dict[str, Any]]) -> int | None:
    """Find the page containing a value so the user can check its source."""
    if not value:
        return None

    for page in pages:
        if value.casefold() in page.get("text", "").casefold():
            return page["page_number"]

    return None


def _document_type(text: str) -> str:
    lower_text = text.casefold()

    if any(word in lower_text for word in ("invoice", "receipt", "bill no", "order id")):
        return "Receipt / Invoice"
    if any(word in lower_text for word in ("legal notice", "hereby called upon", "notice is hereby")):
        return "Legal Notice"
    if any(word in lower_text for word in ("agreement", "whereas", "tenant", "landlord")):
        return "Agreement"

    return "Unknown"


def extract_facts(text: str, pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Extract candidate facts and attach a page number where possible."""
    seller = _find_label_value(
        [
            r"(?:seller|vendor|company|opposite party|service provider|merchant|supplier)"
            r"\s*[:\-]\s*([^\n,;]+)"
        ],
        text,
    )

    # Some receipts print the shop name at the top without writing "Seller:".
    if not seller:
        seller = _find_business_in_header(text)

    facts: list[tuple[str, str]] = [
        ("Document type", _document_type(text)),
        (
            "Customer / complainant",
            _find_label_value(
                [r"(?:customer|buyer|complainant|purchaser)\s*[:\-]\s*([^\n,;]+)"],
                text,
            ),
        ),
        ("Seller / opposite party", seller),
        (
            "Order / invoice ID",
            _find_label_value(
                [
                    r"(?:order\s*(?:id|no\.?|number)|invoice\s*(?:no\.?|number))"
                    r"\s*[:#\-]?\s*([A-Z0-9][A-Z0-9\-\/]+)"
                ],
                text,
            ),
        ),
        (
            "Phone number",
            _find_label_value(
                [
                    r"(?:phone|mobile|contact)\s*(?:number|no\.?)?\s*[:\-]?"
                    r"\s*((?:\+91[\s-]?)?[6-9]\d{9})"
                ],
                text,
            ),
        ),
        (
            "Email",
            _find_label_value(
                [r"\b([A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,})\b"],
                text,
            ),
        ),
    ]

    # Keep amounts separate where the document gives them a clear label.
    # This avoids treating every number on a receipt as the final amount paid.
    amount_labels = {
        "Item amount": r"(?:item\s+amount|product\s+amount|item\s+price|product\s+price)",
        "Delivery charge": r"(?:delivery\s+charge|shipping\s+(?:charge|fee)|handling\s+charge)",
        "Subtotal": r"sub\s*total|subtotal",
        "Tax amount": r"(?:tax|gst|cgst|sgst|igst)\s*(?:amount)?",
        "Discount": r"discount",
        "Total paid": r"(?:grand\s+total|total\s+paid|amount\s+paid|final\s+amount|net\s+amount|total)",
    }
    currency_amount = r"(?:₹|INR\s?|Rs\.?\s?)?\s*([\d,]+(?:\.\d{1,2})?)"
    labelled_amounts: dict[str, str] = {}

    for line in text.splitlines():
        for field, label_pattern in amount_labels.items():
            match = re.search(
                rf"\b(?:{label_pattern})\b\s*[:=\-]?\s*{currency_amount}",
                line,
                flags=re.IGNORECASE,
            )
            if match:
                labelled_amounts[field] = match.group(1)
                break

    all_amounts = re.findall(
        r"(?:₹|INR\s?|Rs\.?\s?)([\d,]+(?:\.\d{1,2})?)",
        text,
        flags=re.IGNORECASE,
    )

    for field in amount_labels:
        facts.append((field, labelled_amounts.get(field, "")))

    # Retain the original combined field for compatibility with existing screens.
    # Prefer an explicitly labelled total/amount when one is available.
    summary_amounts = list(dict.fromkeys(all_amounts))
    if not summary_amounts:
        summary_amounts = list(dict.fromkeys(labelled_amounts.values()))
    facts.append(("Amount(s)", ", ".join(value for value in summary_amounts if value)))

    dates: list[str] = []
    for pattern in DATE_PATTERNS:
        dates.extend(re.findall(pattern, text, flags=re.IGNORECASE))
    facts.append(("Dates mentioned", ", ".join(dict.fromkeys(dates))))

    issue_terms = {
        "Possible issue: Non-delivery": (
            "not delivered", "non delivery", "not received", "delivery pending"
        ),
        "Possible issue: Refund": ("refund", "money back", "amount not returned"),
        "Possible issue: Defective product": (
            "defective", "damaged", "not working", "faulty"
        ),
        "Possible issue: Service": (
            "service not provided", "deficiency in service", "poor service"
        ),
        "Possible issue: Rental / deposit": (
            "security deposit", "rental deposit", "landlord", "tenant"
        ),
    }
    lower_text = text.casefold()
    found_issues = [
        label
        for label, terms in issue_terms.items()
        if any(term in lower_text for term in terms)
    ]
    facts.append(("Possible issue (keyword-based)", "; ".join(found_issues)))

    return [
        {
            "field": field,
            "value": value,
            "source_page": _page_for_value(value, pages),
        }
        for field, value in facts
    ]
