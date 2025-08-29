from models import DosageRecommendation
from typing import Optional

DRUG_ALIASES = {
    "acetaminophen": "paracetamol",
}

DRUG_DOSAGES = {
    "paracetamol": {
        "adult": "500–1000 mg every 4–6 h (max 4,000 mg/day)",
        "child": "10–15 mg/kg every 4–6 h (max 75 mg/kg/day)",
        "elderly": "500 mg every 6 h (max 2,000 mg/day)"
    },
    "ibuprofen": {
        "adult": "200–400 mg every 6–8 h (max 1,200 mg/day OTC)",
        "child": "5–10 mg/kg every 6–8 h (max 40 mg/kg/day)",
        "elderly": "200 mg every 8 h (max 600 mg/day)"
    },
}

def canonical(name: str) -> str:
    n = name.lower().strip()
    return DRUG_ALIASES.get(n, n)

def get_age_specific_dosage(drug: str, age: int) -> Optional[DosageRecommendation]:
    key = canonical(drug)
    if key not in DRUG_DOSAGES:
        return None
    age_group = "child" if age < 12 else ("elderly" if age > 65 else "adult")
    dosage = DRUG_DOSAGES[key].get(age_group)
    if not dosage:
        return None
    return DosageRecommendation(
        drug=drug,
        recommended_dosage=dosage,
        age_group=age_group,
        notes=f"Recommended dosage for {age_group}s"
    )
