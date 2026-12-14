"""Build a review worksheet, not a signed or officially accepted form."""

FORM_SECTIONS = (
    ("Complainant name", "complainant"),
    ("Complainant address", "complainant_address"),
    ("Complainant address for notices", "complainant_service_address"),
    ("Respondent name", "respondent"),
    ("Respondent address", "respondent_address"),
    ("Respondent address for notices", "respondent_service_address"),
    ("Project name and registration details", "project"),
    ("Why this authority may have jurisdiction", "jurisdiction"),
    ("Facts and grounds", "facts"),
    ("Relief or compensation requested", "relief"),
    ("Interim request and reasons, if any", "interim"),
    ("Related pending proceedings", "pending"),
    ("Documents to enclose", "documents"),
)


def build_worksheet(form: str, values: dict[str, str]) -> tuple[str, list[str]]:
    if form not in {"N", "O"}:
        raise ValueError("A form choice is required.")
    lines = [f"Karnataka RERA Form {form} preparation worksheet",
             "Draft for review only. This is not an official form or a filing."]
    missing = []
    for label, key in FORM_SECTIONS:
        value = values.get(key, "").strip()
        if not value:
            missing.append(label)
        lines.append(f"\n{label}: {value or '[not supplied - review whether needed]'}")
    lines.append("\nAny declaration, signature, fee, current form and forum must be checked and completed by the user.")
    return "\n".join(lines), missing
