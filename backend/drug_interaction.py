from models import InteractionResult, Severity
from typing import List

DRUG_INTERACTIONS = {
    tuple(sorted(("warfarin", "aspirin"))): (Severity.HIGH, "Increased risk of bleeding"),
    tuple(sorted(("simvastatin", "clarithromycin"))): (Severity.HIGH, "Increased risk of muscle toxicity"),
    tuple(sorted(("lisinopril", "ibuprofen"))): (Severity.MEDIUM, "Reduced antihypertensive effect"),
}

def check_drug_interactions(drugs: List[str]) -> List[InteractionResult]:
    interactions = []
    norm = [(d, d.lower().strip()) for d in drugs]
    n = len(norm)
    for i in range(n):
        for j in range(i + 1, n):
            d1_disp, d1 = norm[i]
            d2_disp, d2 = norm[j]
            key = tuple(sorted((d1, d2)))
            if key in DRUG_INTERACTIONS:
                sev, desc = DRUG_INTERACTIONS[key]
                interactions.append(InteractionResult(
                    drug1=d1_disp,
                    drug2=d2_disp,
                    severity=sev,
                    description=desc
                ))
    return interactions
