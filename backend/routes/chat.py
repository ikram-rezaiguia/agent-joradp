"""Route de chat : expose l'agent JORADP via une API HTTP."""

import sys
import logging
from pathlib import Path
from fastapi import APIRouter, HTTPException

# Chemin absolu vers agent/, pour importer graph.py depuis le backend
AGENT_DIR = Path(__file__).resolve().parent.parent.parent / "agent"
sys.path.append(str(AGENT_DIR))
from graph import ask  # noqa: E402

from schemas import ChatRequest, ChatResponse  # noqa: E402

logger = logging.getLogger("joradp_backend")

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="La question ne peut pas être vide.")

    logger.info(f"Question reçue : {request.question}")

    try:
        result = ask(request.question)
    except Exception as e:
        logger.error(f"Erreur lors du traitement de la question : {e}")
        raise HTTPException(status_code=500, detail=f"Erreur interne : {e}")

    return ChatResponse(
        question=result["question"],
        answer=result["answer"],
        sources=result["sources"],
        trace=result["trace"],
    )