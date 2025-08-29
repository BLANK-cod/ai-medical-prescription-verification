from models import AlternativeSuggestion
from typing import Optional

ALTERNATIVE_MEDICATIONS = {
    "warfarin": [
        {"alternative": "apixaban", "reason": "Lower bleeding risk", "dosage": "5 mg twice daily"},
        {"alternative": "rivaroxaban", "reason": "Lower bleeding risk", "dosage": "20 mg once daily"}
    ],
    "simvastatin": [
        {"alternative": "pravastatin", "reason": "Fewer CYP3A4 interactions", "dosage": "40 mg once daily"},
        {"alternative": "rosuvastatin", "reason": "Fewer interactions", "dosage": "10 mg once daily"}
    ],
}

def get_alternative_medications(drug1: str, drug2: str, age: int) -> Optional[AlternativeSuggestion]:
    for d in (drug1, drug2):
        key = d.lower().strip()
        if key in ALTERNATIVE_MEDICATIONS:
            first = ALTERNATIVE_MEDICATIONS[key][0]
            return AlternativeSuggestion(
                original_drug=d,
                alternative=first["alternative"],
                reason=first["reason"],
                dosage_recommendation=first["dosage"]
            )
    return None
