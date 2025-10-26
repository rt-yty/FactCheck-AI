from typing import List, Literal
from pydantic import BaseModel, Field

class Evidence(BaseModel):
    title: str
    url: str
    snippet: str

class FactCheckItem(BaseModel):
    claim: str
    verdict: Literal["supported", "refuted", "uncertain"]
    explanation: str
    confidence: float = Field(ge=0, le=1)
    evidence: List[Evidence]

class FactCheckResponse(BaseModel):
    items: List[FactCheckItem]

class QuestionBody(BaseModel):
    question: str = Field(min_length=1)
    max_sources: int = Field(default=6, ge=1, le=20)