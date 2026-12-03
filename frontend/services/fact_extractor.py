
import re


def extract_facts(text):
    """
    Extract basic information from legal documents.
    All extracted facts must be reviewed and confirmed by the user.
    """

    facts = {
        "names": [],
        "complainants": [],
        "respondents": [],
        "dates": [],
        "amounts": [],
        "emails": [],
        "phone_numbers": []
    }

    # Extract email addresses
    facts["emails"] = list(set(
        re.findall(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',
            text
        )
    ))

    # Extract Indian phone numbers
    facts["phone_numbers"] = list(set(
        re.findall(
            r'(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)',
            text
        )
    ))

    # Extract dates
    date_pattern = (
        r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b'
        r'|\b\d{1,2}\s+'
        r'(?:January|February|March|April|May|June|July|August|'
        r'September|October|November|December)'
        r'\s+\d{4}\b'
    )

    facts["dates"] = list(set(
        re.findall(date_pattern, text, re.IGNORECASE)
    ))

    # Extract monetary amounts
    amount_pattern = r'(?:₹|Rs\.?|INR)\s?[\d,]+(?:\.\d{1,2})?'

    facts["amounts"] = list(set(
        re.findall(amount_pattern, text, re.IGNORECASE)
    ))

    # Extract complainant
    complainant_pattern = (
        r'(?:Complainant|Applicant)\s*:\s*'
        r'([A-Za-z][A-Za-z.\'-]*(?:\s+[A-Za-z][A-Za-z.\'-]*){0,2}?)'
        r'(?=\s*(?:[.,;\n]|$))'
    )

    facts["complainants"] = list(set(
        name.strip(" .,'-")
        for name in re.findall(
            complainant_pattern, text, re.IGNORECASE
        )
    ))

    # Extract respondent
    respondent_pattern = (
        r'(?:Respondent|Opposite Party)\s*:\s*'
        r'([A-Za-z][A-Za-z.\'-]*(?:\s+[A-Za-z][A-Za-z.\'-]*){0,2}?)'
        r'(?=\s*(?:[.,;\n]|$))'
    )

    facts["respondents"] = list(set(
        name.strip(" .,'-")
        for name in re.findall(
            respondent_pattern, text, re.IGNORECASE
        )
    ))

    # Extract names from generic Name: labels
    name_pattern = (
        r'\bName\s*:\s*'
        r'([A-Za-z][A-Za-z.\'-]*(?:\s+[A-Za-z][A-Za-z.\'-]*){0,2}?)'
        r'(?=\s*(?:[.,;\n]|$))'
    )

    generic_names = re.findall(
        name_pattern, text, re.IGNORECASE
    )

    # Maintain a combined names list for compatibility
    facts["names"] = sorted(set(
        name.strip(" .,'-")
        for name in (
            generic_names
            + facts["complainants"]
            + facts["respondents"]
        )
        if name.strip(" .,'-")
    ))

    # Sort results consistently
    for category in facts:
        facts[category].sort()

    return facts
