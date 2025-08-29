from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from models import Drug, InteractionResult, DosageRecommendation, AlternativeSuggestion
from drug_interaction import check_drug_interactions
from dosage_recommendation import get_age_specific_dosage
from alternative_medication import get_alternative_medications
from nlp_extraction import extract_drug_info
from config import settings
from fastapi.responses import HTMLResponse

app = FastAPI(title="AI Medical Prescription Verification API")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ALLOW_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request and Response models
class PrescriptionRequest(BaseModel):
    drugs: List[str] = []
    age: int
    medical_text: Optional[str] = None
    use_ibm_watson: bool = False

class VerificationResponse(BaseModel):
    interactions: List[InteractionResult]
    dosage_recommendations: List[DosageRecommendation]
    alternatives: List[AlternativeSuggestion]
    extracted_drugs: List[Drug]

# Root endpoint to avoid 404
@app.get("/", response_class=HTMLResponse)
def root():
    return """
    <html>
        <head><title>AI Medical Prescription Verification</title></head>
        <body>
            <h2>AI Medical Prescription Verification API is running!</h2>
            <p>Use the <a href="/docs">/docs</a> endpoint for API documentation and testing.</p>
        </body>
    </html>
    """

# Health check endpoint
@app.get("/health")
def health():
    return {"status": "ok"}

# Main prescription verification endpoint
@app.post("/verify-prescription", response_model=VerificationResponse)
async def verify_prescription(request: PrescriptionRequest):
    try:
        extracted_drugs: List[Drug] = []
        if request.medical_text:
            extracted_drugs = extract_drug_info(
                request.medical_text,
                use_ibm_watson=request.use_ibm_watson
            )

        provided = [d.strip() for d in request.drugs if d.strip()]
        extracted_names = [d.name for d in extracted_drugs]
        all_drugs = []
        seen = set()
        for name in provided + extracted_names:
            key = name.lower()
            if key not in seen:
                seen.add(key)
                all_drugs.append(name)

        interactions = check_drug_interactions(all_drugs)

        dosage_recommendations: List[DosageRecommendation] = []
        for drug in all_drugs:
            dosage = get_age_specific_dosage(drug, request.age)
            if dosage:
                dosage_recommendations.append(dosage)

        alternatives: List[AlternativeSuggestion] = []
        for interaction in interactions:
            if interaction.severity.value.lower() == "high":
                alt = get_alternative_medications(interaction.drug1, interaction.drug2, request.age)
                if alt:
                    alternatives.append(alt)

        return VerificationResponse(
            interactions=interactions,
            dosage_recommendations=dosage_recommendations,
            alternatives=alternatives,
            extracted_drugs=extracted_drugs,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"{type(e).__name__}: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)
