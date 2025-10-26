from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_core.messages import SystemMessage, HumanMessage

from .config import LLM_ID
from .text_utils import parse_json

_llm = HuggingFaceEndpoint(
    repo_id=LLM_ID,
    temperature=0.2,
    top_p=0.9,
    max_new_tokens=512,
    timeout=60,
)
CHAT = ChatHuggingFace(llm=_llm)

async def judge_with_llm(claim: str, evidence_blocks: str) -> dict:
    sys = SystemMessage(
        content=(
            "Ты — строгий факт-чекер. Читай выдержки из источников и выдай только JSON:\n"
            '{"verdict":"supported|refuted|uncertain","explanation":"кратко","confidence":0..1}'
        )
    )
    usr = HumanMessage(
        content=(
            f"CLAIM:\n{claim}\n\nEVIDENCE:\n{evidence_blocks}\n\n"
            "Только JSON. Никакого текста вне JSON."
        )
    )
    out = (await CHAT.ainvoke([sys, usr])).content
    data = parse_json(out)

    verdict = str(data.get("verdict", "uncertain")).lower()
    if verdict not in {"supported", "refuted", "uncertain"}:
        verdict = "uncertain"

    explanation = str(data.get("explanation", "")).strip()[:800]
    try:
        confidence = float(data.get("confidence", 0.0))
    except Exception:
        confidence = 0.0
    confidence = max(0.0, min(1.0, confidence))
    return {"verdict": verdict, "explanation": explanation, "confidence": confidence}