from pydantic import BaseModel
from typing import Optional
from enum import Enum

class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class Drug(BaseModel):
    name: str
    dosage: Optional[str] = None
    frequency: Optional[str] = None

class InteractionResult(BaseModel):
    drug1: str
    drug2: str
    severity: Severity
    description: str

class DosageRecommendation(BaseModel):
    drug: str
    recommended_dosage: str
    age_group: str
    notes: Optional[str] = None

class AlternativeSuggestion(BaseModel):
    original_drug: str
    alternative: str
    reason: str
    dosage_recommendation: Optional[str] = None
