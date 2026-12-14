"""Simple keyword suggestions, never an automatic legal classification."""
import re


def spoken_case_details(text: str) -> dict[str, str]:
    """Suggest explicitly stated fields; ambiguous values remain blank."""
    patterns = {
        "guided_name": r"\bmy name is\s+([A-Za-z][A-Za-z .'-]*?)(?=\s+on\s+\d|[,.!?]|$)",
        "guided_opponent": r"\b(?:i paid|paid to|purchased from|bought from)\s+([A-Za-z][A-Za-z &.'-]*?)(?=\s+(?:₹|rs\.?\s*|inr\s*)?\d|\s+for\b|[,.!?]|$)",
        "guided_date": r"\b(?:on\s+)?(\d{1,2}(?:st|nd|rd|th)?\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}|\d{1,2}[/-]\d{1,2}[/-]\d{4})\b",
        "guided_amount": r"(?:₹\s*|\b(?:inr|rs\.?)\s*)(\d[\d,]*(?:\.\d{1,2})?)|\b(\d[\d,]*(?:\.\d{1,2})?)\s*(?:rupees|rs\.?|inr)\b|\b(?:i paid|paid)\s+[A-Za-z][A-Za-z &.'-]*?\s+(\d[\d,]*(?:\.\d{1,2})?)(?=\s|$)",
    }
    found = {}
    for key, pattern in patterns.items():
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            value = next((part for part in match.groups() if part), "").strip()
            if value:
                found[key] = value
    if re.search(r"\brefund\b", text, re.IGNORECASE):
        found["guided_resolution"] = "Refund"
    return found


def suggest_issue(question: str) -> str | None:
    text = question.casefold()
    matches = {
        "Homebuyer / builder": ("builder", "homebuyer", "developer", "possession", "rera", "बिल्डर", "ನಿರ್ಮಾಪಕ"),
        "Tenant / rental": ("tenant", "landlord", "rental", "security deposit", "किरायेदार", "मकान मालिक", "ಬಾಡಿಗೆದಾರ", "ಮನೆಮಾಲೀಕ"),
        "Consumer": ("refund", "defective", "seller", "product", "consumer", "रिफंड", "उपभोक्ता", "ಗ್ರಾಹಕ", "ಮರುಪಾವತಿ"),
    }
    detected = [path for path, words in matches.items() if any(word in text for word in words)]
    return detected[0] if len(detected) == 1 else None
