from drug_interaction import check_drug_interactions

def test_interaction_detects_pair():
    res = check_drug_interactions(["Aspirin", "Warfarin"])
    assert any(r.severity.value == "high" for r in res)

def test_interaction_ignores_safe():
    res = check_drug_interactions(["paracetamol", "amlodipine"])
    assert len(res) == 0
