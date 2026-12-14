"""Conservative, illustrative date calculation for a limited prototype.

The date of a cause of action and procedural rules require legal assessment.
The calculation is an anniversary, not a determination of the last filing day.
"""

from datetime import date

CONSUMER_RULE = {
    "title": "Consumer Protection Act, 2019, section 69",
    "url": "https://www.indiacode.nic.in/bitstream/123456789/15256/5/A2019-35.pdf#page=28",
    "checked_on": "2026-12-07",
    "summary": (
        "Section 69 refers to a two-year period from accrual of the cause of action "
        "for consumer commission complaints. A commission may consider sufficient "
        "cause for delay, subject to the statutory conditions."
    ),
}

from dateutil.relativedelta import relativedelta

NOTICE_RULES = {
    "Homebuyer / builder": (
        "RERA section 14(3) · Covered defects only",
        "I am checking a defect after possession, not a delayed delivery or refund.",
        "Date possession was handed over", 60,
        "Check whether the defect falls under section 14(3). Keep proof of notice to the promoter. The provision also describes a 30-day rectification period.",
        "https://www.indiacode.nic.in/bitstream/123456789/18875/1/real_estate_act_2016%281%29.pdf#page=15"),
    "Tenant / rental": (
        "Karnataka Rent Act section 27(2)(a) · Rent arrears only",
        "I am checking a demand for rent arrears served by the landlord.",
        "Date the demand was served", 2,
        "Check coverage under section 2, service of the demand, recoverable arrears and the provisos. Keep the notice and proof of payment or tender.",
        "https://www.indiacode.nic.in/bitstream/123456789/7810/1/34_of_2001_%28e%29.pdf#page=26"),
}


def notice_reference(issue, trigger, confirmed, today):
    if issue not in NOTICE_RULES or not confirmed or not trigger or trigger > today:
        return None
    if (today - date(2026, 12, 7)).days > 365:
        return None
    return trigger + relativedelta(months=NOTICE_RULES[issue][3])


def consumer_anniversary(trigger: date | None, *, confirmed: bool, today: date) -> dict:
    """Return an indicative anniversary, or abstain when prerequisites are missing."""
    base = {"rule": CONSUMER_RULE, "status": "unverified", "anniversary": None, "days": None}
    if (today - date.fromisoformat(CONSUMER_RULE["checked_on"])).days > 365:
        return {**base, "reason": "This rule needs a fresh official-source review before calculating."}
    if not confirmed or trigger is None:
        return {**base, "reason": "Confirm a candidate cause-of-action date before calculating."}
    if trigger > today:
        return {**base, "reason": "The selected date is in the future. Check the date."}
    try:
        anniversary = trigger.replace(year=trigger.year + 2)
    except ValueError:
        anniversary = trigger.replace(year=trigger.year + 2, day=28)
    days = (anniversary - today).days
    status = "red" if days <= 30 else "amber" if days <= 90 else "green"
    return {**base, "status": status, "anniversary": anniversary, "days": days,
            "reason": "Indicative anniversary only; it is not a verified last filing date."}
