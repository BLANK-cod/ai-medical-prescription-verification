import re
from typing import List
from models import Drug
from transformers import pipeline
from config import settings

HF_MODEL_CANDIDATES = [
    "d4data/biomedical-ner-all",
    "samrawal/bert-base-uncased_clinical-ner",
    "dslim/bert-base-NER",
]

ner_pipeline = None
for model in HF_MODEL_CANDIDATES:
    try:
        ner_pipeline = pipeline("ner", model=model, aggregation_strategy="simple")
        break
    except Exception:
        continue

DOSAGE_RX = re.compile(
    r'\b(\d+(?:\.\d+)?)\s*(mcg|mg|g|ml|units|tablet(?:s)?|tab(?:s)?|cap(?:s)?|capsule(?:s)?)\b',
    flags=re.IGNORECASE
)
FREQ_RX = re.compile(
    r'\b(?:every|q|q\-)?\s*(\d+)\s*(hour|hr|h|day|d|week|wk|month|mo)s?\b|\bBID|TID|QID|OD|QD|QHS\b',
    flags=re.IGNORECASE
)

COMMON_DRUGS_RX = re.compile(
    r'\b(paracetamol|acetaminophen|ibuprofen|warfarin|aspirin|simvastatin|clarithromycin|lisinopril|'
    r'amlodipine|metformin|insulin|pravastatin|rosuvastatin|apixaban|rivaroxaban)\b',
    flags=re.IGNORECASE
)

def _ibm_watson_drugs(text: str) -> List[str]:
    if not settings.IBM_WATSON_APIKEY or not settings.IBM_WATSON_URL:
        return []
    try:
        from ibm_watson import NaturalLanguageUnderstandingV1
        from ibm_cloud_sdk_core.authenticators import IAMAuthenticator
        nlu = NaturalLanguageUnderstandingV1(
            version=settings.IBM_WATSON_VERSION,
            authenticator=IAMAuthenticator(settings.IBM_WATSON_APIKEY)
        )
        nlu.set_service_url(settings.IBM_WATSON_URL)
        resp = nlu.analyze(
            text=text,
            features={"entities": {"limit": 50, "mentions": True, "model": None}}
        ).get_result()
        drugs = []
        for ent in resp.get("entities", []):
            if str(ent.get("type", "")).lower() in {"drug", "medication", "chemical"}:
                drugs.append(ent.get("text", ""))
        return drugs
    except Exception:
        return []

def extract_drug_info(medical_text: str, use_ibm_watson: bool = False) -> List[Drug]:
    found_names: List[str] = []

    if ner_pipeline:
        try:
            ents = ner_pipeline(medical_text)
            for e in ents:
                label = str(e.get("entity_group", "")).upper()
                if any(k in label for k in ["DRUG", "CHEM", "CHEMICAL", "PHARM", "MED"]):
                    word = e.get("word", "").strip(" #")
                    if word:
                        found_names.append(word)
        except Exception:
            pass

    found_names.extend(m.group(0) for m in COMMON_DRUGS_RX.finditer(medical_text))

    if use_ibm_watson:
        found_names.extend(_ibm_watson_drugs(medical_text))

    seen = set()
    names = []
    for n in found_names:
        key = n.lower()
        if key not in seen:
            seen.add(key)
            names.append(n)

    drugs: List[Drug] = []
    for name in names:
        idx = medical_text.lower().find(name.lower())
        window = medical_text[max(0, idx - 40): idx + 40 + len(name)] if idx != -1 else medical_text
        dosage_match = DOSAGE_RX.search(window)
        freq_match = FREQ_RX.search(window)
        drugs.append(Drug(
            name=name,
            dosage=dosage_match.group(0) if dosage_match else None,
            frequency=freq_match.group(0) if freq_match else None
        ))
    return drugs
