from fastapi import APIRouter, HTTPException

from .config import LLM_ID
from .schemas import Evidence, FactCheckItem, FactCheckResponse, QuestionBody
from .search import search_and_scrape
from .text_utils import pack_evidence
from .llm import judge_with_llm

router = APIRouter()

@router.get("/health")
async def health() -> dict:
    return {"status": "ok", "model": LLM_ID}

@router.post("/factcheck", response_model=FactCheckResponse)
async def factcheck(body: QuestionBody) -> FactCheckResponse:
    claim = body.question
    evidences_raw = await search_and_scrape(claim, body.max_sources)
    if not evidences_raw:
        raise HTTPException(status_code=502, detail="No evidence sources found")

    packed = pack_evidence(evidences_raw)
    llm_judgement = await judge_with_llm(claim, packed)

    evidence_models = [Evidence(title=t, url=u, snippet=s) for (t, u, s) in evidences_raw]
    item = FactCheckItem(
        claim=claim,
        verdict=llm_judgement["verdict"],
        explanation=llm_judgement["explanation"],
        confidence=llm_judgement["confidence"],
        evidence=evidence_models,
    )
    return FactCheckResponse(items=[item])
