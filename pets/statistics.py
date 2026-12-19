"""US-06: summarize explicit reports by clinic calendar day, not by entry."""
from collections import Counter, defaultdict

from .catalogues import CLINIC_TZ, SYMPTOMS


def symptom_label(code):
    option = next((item for item in SYMPTOMS if item["code"] == code), None)
    if option is None:
        return code.replace("_", " ").capitalize()
    if option["display_name"] == "Other":
        category = option["category"].replace("_", " ").title()
        return f"Other ({category})"
    return option["display_name"]


def aggregate_observations(rows):
    """Rows contain observed_at, observations JSON, normal_no_concerns.

    Each symptom contributes at most one report per clinic-local date.
    A date can contain a normal entry and separate symptomatic entries;
    neither fact implies a diagnosis or describes days without an entry.
    """
    by_day = defaultdict(set)
    observed_days = set()
    normal_days = set()
    for observed_at, symptoms, normal in rows:
        day = observed_at.astimezone(CLINIC_TZ).date().isoformat()
        observed_days.add(day)
        if normal:
            normal_days.add(day)
        for symptom in symptoms:
            by_day[day].add(symptom["symptom_code"])

    frequency = Counter(code for codes in by_day.values() for code in codes)
    return {
        "symptom_frequency": [
            {"symptom_code": code, "display_name": symptom_label(code), "count": count}
            for code, count in sorted(frequency.items(), key=lambda v: (-v[1], v[0]))
        ],
        "symptom_timeline": [
            {"date": day, "symptom_code": code, "display_name": symptom_label(code), "reported_count": 1}
            for day, codes in sorted(by_day.items())
            for code in sorted(codes)
        ],
        "observed_days": sorted(observed_days),
        "normal_days": sorted(normal_days),
    }
