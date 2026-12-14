"""Shared workspace choices and their display labels."""

from frontend.translations import TRANSLATIONS


NAVIGATION = [
    "Overview",
    "Guided help",
    "Legal Assistant",
    "Document Intelligence",
    "Complaint Studio",
    "Deadline Guard",
    "Accuracy Meter",
]


def navigation_labels(language: str) -> dict[str, str]:
    t = TRANSLATIONS[language]
    return {
        "Overview": t["overview"],
        "Guided help": {"English": "Guided help", "Hindi": "मार्गदर्शित सहायता", "Kannada": "ಮಾರ್ಗದರ್ಶಿತ ಸಹಾಯ"}[language],
        "Legal Assistant": t["assistant"],
        "Document Intelligence": t["documents"],
        "Complaint Studio": t["complaint"],
        "Deadline Guard": {"English": "Deadline Guard", "Hindi": "समय सीमा जांच", "Kannada": "ಗಡುವು ಪರಿಶೀಲನೆ"}[language],
        "Accuracy Meter": {"English": "Testing results", "Hindi": "परीक्षण परिणाम", "Kannada": "ಪರೀಕ್ಷಾ ಫಲಿತಾಂಶಗಳು"}[language],
    }
